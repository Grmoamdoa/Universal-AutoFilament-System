#!/usr/bin/env python3
"""Local saved-project pilot. No printer connection or print-start commands."""
from __future__ import annotations

import argparse
import collections
import hashlib
import html
import io
import json
import re
import secrets
import shutil
import socket
import sqlite3
import subprocess
import threading
import time
import uuid
from contextlib import contextmanager
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import segno

from autofilament.orca_adapter import inspect_project, prepare_project
from autofilament.catalog import SPOOLS, PROFILES, with_profile_details
from autofilament.spools import validate_spool

ROOT = Path(__file__).resolve().parent
APP = Path('/Applications/OrcaSlicer.app')
BIN = APP / 'Contents/MacOS/OrcaSlicer'
MAX_UPLOAD = 128 * 1024 * 1024


class Problem(Exception):
    def __init__(self, message, status=400):
        self.status = status
        super().__init__(message)


def local_address():
    # UDP connect chooses a local route without sending any packet.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        try:
            sock.connect(('192.0.2.1', 9))
            return sock.getsockname()[0]
        except OSError:
            return '127.0.0.1'


class Pilot:
    def __init__(self, data_dir: Path, port: int, lan: bool):
        self.data = data_dir.resolve()
        for folder in ('projects', 'outputs', 'logs'):
            (self.data / folder).mkdir(parents=True, exist_ok=True)
        self.db_path = self.data / 'pilot.sqlite3'
        self.lock = threading.RLock()
        self.pair_code = secrets.token_hex(4).upper()
        self.sessions = set()
        self.pair_attempts = collections.defaultdict(collections.deque)
        self.address = local_address() if lan else '127.0.0.1'
        self.port = port
        self.base_url = f'http://{self.address}:{port}'
        self.hosts = {f'127.0.0.1:{port}', f'localhost:{port}', f'{self.address}:{port}'}
        self.processes = []
        with self.db() as db:
            db.execute('CREATE TABLE IF NOT EXISTS targets (id TEXT PRIMARY KEY, project TEXT)')
            db.execute("INSERT OR IGNORE INTO targets VALUES ('x2d', NULL)")
            db.execute('CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, request_id TEXT UNIQUE, fingerprint TEXT, data TEXT)')
            db.execute('CREATE TABLE IF NOT EXISTS spools (id TEXT PRIMARY KEY, revision INTEGER NOT NULL, data TEXT NOT NULL, create_request_id TEXT UNIQUE, create_fingerprint TEXT)')
            for seed in SPOOLS:
                spool = dict(seed, revision=1, archived=False)
                for key, default in [('brand', ''), ('material_variant', ''), ('color_name', ''),
                                     ('diameter_mm', 1.75), ('nominal_weight_g', 1000), ('source_url', '')]:
                    spool.setdefault(key, default)
                spool.setdefault('test_record', True)
                spool.setdefault('physical_spool_registered', False)
                spool = with_profile_details(spool)
                db.execute('INSERT OR IGNORE INTO spools VALUES (?, ?, ?, NULL, NULL)',
                           (spool['id'], 1, json.dumps(spool)))
            # Older jobs predate editable records. Freeze their original fixed
            # catalog identity before any record can be edited through the API.
            for job_id, encoded in db.execute('SELECT id, data FROM jobs').fetchall():
                job = json.loads(encoded)
                if 'spool_snapshot' not in job:
                    row = db.execute('SELECT data FROM spools WHERE id=?', (job['spool_id'],)).fetchone()
                    if row:
                        job['spool_snapshot'] = json.loads(row[0])
                        db.execute('UPDATE jobs SET data=? WHERE id=?', (json.dumps(job), job_id))

    @contextmanager
    def db(self):
        connection = sqlite3.connect(self.db_path)
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def state(self):
        with self.lock, self.db() as db:
            row = db.execute("SELECT project FROM targets WHERE id='x2d'").fetchone()
            project = json.loads(row[0]) if row and row[0] else None
            if project:
                project = {k: v for k, v in project.items() if k != 'path'}
            jobs = [json.loads(row[0]) for row in db.execute('SELECT data FROM jobs ORDER BY rowid DESC LIMIT 20')]
            spools = [with_profile_details(json.loads(row[0])) for row in db.execute('SELECT data FROM spools ORDER BY rowid')]
        return {'authenticated': True, 'prototype': True, 'spools': spools, 'profiles': PROFILES,
                'targets': [{'id': 'x2d', 'name': 'X2D · first pilot', 'project': project}],
                'jobs': [{k: v for k, v in job.items() if k not in ('output_path', 'report')} for job in jobs],
                'lan_url': self.base_url, 'lan_enabled': self.address != '127.0.0.1'}

    def spool(self, spool_id, db=None):
        if db is None:
            with self.db() as connection:
                return self.spool(spool_id, connection)
        row = db.execute('SELECT data FROM spools WHERE id=?', (spool_id,)).fetchone()
        if not row:
            raise Problem('Unknown spool.', 404)
        return with_profile_details(json.loads(row[0]))

    def create_spool(self, payload):
        try:
            details = validate_spool(payload)
        except ValueError as exc:
            raise Problem(str(exc)) from exc
        request_id = payload.get('request_id')
        if not isinstance(request_id, str) or not 8 <= len(request_id) <= 100:
            raise Problem('A request identifier is required.')
        fingerprint = hashlib.sha256(json.dumps(details, sort_keys=True).encode()).hexdigest()
        with self.lock, self.db() as db:
            old = db.execute('SELECT id, create_fingerprint FROM spools WHERE create_request_id=?', (request_id,)).fetchone()
            if old:
                if old[1] != fingerprint:
                    raise Problem('This request identifier was already used for another spool.', 409)
                return self.spool(old[0], db)
            now = int(time.time())
            spool = with_profile_details(dict(details, id='spool-' + uuid.uuid4().hex, revision=1,
                                              archived=False, demo=False, created_at=now, updated_at=now))
            db.execute('INSERT INTO spools VALUES (?, ?, ?, ?, ?)',
                       (spool['id'], spool['revision'], json.dumps(spool), request_id, fingerprint))
            return spool

    @staticmethod
    def require_spool_revision(spool, payload):
        revision = payload.get('revision')
        if type(revision) is not int:
            raise Problem('The current spool revision is required.')
        if revision != spool['revision']:
            raise Problem('This spool changed in another page. Refresh its record before saving.', 409)

    def update_spool(self, spool_id, payload):
        try:
            details = validate_spool(payload)
        except ValueError as exc:
            raise Problem(str(exc)) from exc
        with self.lock, self.db() as db:
            old = self.spool(spool_id, db)
            self.require_spool_revision(old, payload)
            if 'material_variant' not in payload and details['material'] == old['material']:
                details['material_variant'] = old.get('material_variant', '')
            spool = with_profile_details(dict(old, **details, revision=old['revision'] + 1,
                                              updated_at=int(time.time())))
            db.execute('UPDATE spools SET revision=?, data=? WHERE id=?',
                       (spool['revision'], json.dumps(spool), spool_id))
            return spool

    def archive_spool(self, spool_id, payload):
        if not isinstance(payload, dict) or set(payload) - {'revision', 'archived'}:
            raise Problem('Expected a spool revision and archive choice.')
        if type(payload.get('archived')) is not bool:
            raise Problem('Archived must be true or false.')
        with self.lock, self.db() as db:
            spool = self.spool(spool_id, db)
            self.require_spool_revision(spool, payload)
            spool.update(archived=payload['archived'], revision=spool['revision'] + 1,
                         updated_at=int(time.time()))
            db.execute('UPDATE spools SET revision=?, data=? WHERE id=?',
                       (spool['revision'], json.dumps(spool), spool_id))
            return spool

    def register(self, name, content, target_id):
        if target_id != 'x2d':
            raise Problem('Unknown destination.', 404)
        if not name.lower().endswith('.3mf'):
            raise Problem('Choose a saved, unsliced Orca .3mf project.')
        project_id = uuid.uuid4().hex
        path = self.data / 'projects' / f'{project_id}.3mf'
        path.write_bytes(content)
        try:
            info = inspect_project(path)
            if not info.get('supported_native_project'):
                raise Problem('Use an unsliced project saved by Orca 2.4.2 for the factory X2D 0.4 mm profile, with its two material entries.')
        except Exception:
            path.unlink(missing_ok=True)
            raise
        project = dict(info, id=project_id, name=Path(name).name[:120], path=str(path),
                       sha256=hashlib.sha256(content).hexdigest())
        # Public slot list has stable zero-based indices for explicit routing.
        if 'slots' not in project:
            project['slots'] = project.get('filament_slots', [])
        with self.lock, self.db() as db:
            db.execute("UPDATE targets SET project=? WHERE id='x2d'", (json.dumps(project),))
        return self.state()

    def prepare(self, payload):
        if not isinstance(payload, dict):
            raise Problem('Expected an object describing the selection.')
        request_id = payload.get('request_id')
        if not isinstance(request_id, str) or not 8 <= len(request_id) <= 100:
            raise Problem('A request identifier is required.')
        fingerprint = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        if payload.get('target_id') != 'x2d' or type(payload.get('slot', 0)) is not int or payload.get('slot', 0) != 0:
            raise Problem('This pilot changes material 1 on the X2D destination only.')
        with self.lock, self.db() as db:
            old = db.execute('SELECT fingerprint, data FROM jobs WHERE request_id=?', (request_id,)).fetchone()
            if old:
                if old[0] != fingerprint:
                    raise Problem('This request identifier was already used for another selection.', 409)
                return json.loads(old[1])
            spool = self.spool(payload.get('spool_id'), db)
            if spool.get('archived'):
                raise Problem('This spool is archived. Restore it before preparing a project.', 409)
            revision = payload.get('spool_revision')
            if type(revision) is not int or revision != spool['revision']:
                raise Problem('The selected spool changed. Refresh and choose it again.', 409)
            if not spool.get('preset_name'):
                raise Problem('This spool has no preset mapped. Edit its record and choose a supported mapping.', 409)
            row = db.execute("SELECT project FROM targets WHERE id='x2d'").fetchone()
            if not row or not row[0]:
                raise Problem('Register a saved project on the Mac first.', 409)
            project = json.loads(row[0])
            if project['id'] != payload.get('project_id') or project['sha256'] != payload.get('project_sha256'):
                raise Problem('The destination project changed. Refresh and choose it again.', 409)
            job_id = uuid.uuid4().hex
            stem = re.sub(r'[^A-Za-z0-9_-]+', '-', Path(project['name']).stem).strip('-')[:60] or 'saved-project'
            material_slug = re.sub(r'[^A-Za-z0-9_-]+', '-', spool['material'])[:32]
            output_name = f"{stem}-{material_slug}-{job_id[:6]}.3mf"
            output = self.data / 'outputs' / output_name
            report = prepare_project(Path(project['path']), output, spool['preset_name'], spool['color'],
                                     slot=0, expected_sha256=project['sha256'])
            job = {'id': job_id, 'spool_id': spool['id'], 'target_id': 'x2d', 'slot': 0,
                   'project_id': project['id'], 'project_name': project['name'],
                   'status': 'prepared', 'output_name': output_name, 'output_path': str(output),
                   'profile_status': spool.get('profile_status', 'Factory preset'),
                   'spool_snapshot': spool,
                   'created_at': int(time.time()), 'report': report}
            db.execute('INSERT INTO jobs VALUES (?, ?, ?, ?)', (job_id, request_id, fingerprint, json.dumps(job)))
            return job

    def job(self, job_id):
        with self.db() as db:
            row = db.execute('SELECT data FROM jobs WHERE id=?', (job_id,)).fetchone()
        if not row:
            raise Problem('Unknown prepared copy.', 404)
        return json.loads(row[0])

    def change_job(self, job):
        with self.db() as db:
            db.execute('UPDATE jobs SET data=? WHERE id=?', (json.dumps(job), job['id']))

    def open_job(self, job_id, *, retry=False):
        with self.lock:
            job = self.job(job_id)
            if job['status'] in ('open_requested', 'confirmed') and not retry:
                return job
            if not BIN.is_file():
                raise Problem('OrcaSlicer was not found in Applications.', 503)
            cfg = self.data / 'orca-config'
            if not (cfg / 'OrcaSlicer.conf').exists():
                resources = APP / 'Contents/Resources/profiles'
                (cfg / 'system').mkdir(parents=True, exist_ok=True)
                shutil.copy2(resources / 'BBL.json', cfg / 'system/BBL.json')
                shutil.copytree(resources / 'BBL', cfg / 'system/BBL', dirs_exist_ok=True)
                config = {'firstguide': {'finish': True},
                          'app': {'single_instance': True, 'project_load_behaviour': 'load_all'},
                          'models': [{'model': 'Bambu Lab X2D', 'vendor': 'BBL', 'nozzle_diameter': '0.4'}],
                          'filaments': [p['name'] for p in PROFILES]}
                (cfg / 'OrcaSlicer.conf').write_text(json.dumps(config, indent=2))
            # Forwarded files follow Orca's 3MF load preference. Its ordinary
            # default can import only geometry into an existing project.
            # Keep this policy inside our app-owned Orca data directory.
            try:
                config = json.loads((cfg / 'OrcaSlicer.conf').read_text())
                load_all = config.get('app', {}).get('project_load_behaviour') == 'load_all'
            except (OSError, ValueError, AttributeError):
                load_all = False
            if not load_all:
                raise Problem('In the pilot Orca window, set Preferences → General → Project → Load behaviour to Load All, then retry opening the copy.', 409)
            log_path = self.data / 'logs' / f'{job_id}.log'
            with log_path.open('ab') as log:
                proc = subprocess.Popen([str(BIN), '--datadir', str(cfg), job['output_path']],
                                        stdout=log, stderr=subprocess.STDOUT)
            self.processes.append(proc)
            # This is an OS launch request, not confirmation of visible application.
            job['status'] = 'open_requested'
            self.change_job(job)
            threading.Thread(target=self.observe_launch, args=(proc, job_id), daemon=True).start()
            return job

    def observe_launch(self, proc, job_id):
        code = proc.wait()
        if code not in (0, 255):
            with self.lock:
                job = self.job(job_id)
                if job['status'] == 'open_requested':
                    job.update(status='open_failed', error=f'Orca exited with code {code}. The saved copy is still available.')
                    self.change_job(job)


class Handler(BaseHTTPRequestHandler):
    server_version = 'AutoFilamentPilot/0.1'

    @property
    def pilot(self):
        return self.server.pilot

    @property
    def local(self):
        return self.client_address[0] in ('127.0.0.1', '::1')

    def authenticated(self):
        if self.local:
            return True
        try:
            jar = cookies.SimpleCookie(self.headers.get('Cookie', ''))
            return jar['autofilament'].value in self.pilot.sessions
        except (KeyError, cookies.CookieError):
            return False

    def reply(self, data, status=200, mime='application/json', extra=None):
        content = json.dumps(data).encode() if mime == 'application/json' else data
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; script-src 'self'; frame-ancestors 'none'")
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(content)

    def guard(self, *, mutate=False):
        host = self.headers.get('Host', '')
        if host not in self.pilot.hosts:
            raise Problem('Use the local address shown by the Mac service.', 403)
        if mutate:
            origin = self.headers.get('Origin')
            if origin != f'http://{host}':
                raise Problem('This action must come from the local app page.', 403)

    def body(self, limit=65536):
        try:
            size = int(self.headers.get('Content-Length', '0'))
        except ValueError:
            raise Problem('Invalid request size.')
        if size < 1 or size > limit:
            raise Problem('The request is empty or too large.', 413)
        return self.rfile.read(size)

    def do_GET(self):
        try:
            self.guard()
            path = urlsplit(self.path).path
            if path == '/api/state':
                return self.reply(self.pilot.state() if self.authenticated() else {'authenticated': False})
            static = {'/': ('index.html', 'text/html; charset=utf-8'),
                      '/app.js': ('app.js', 'text/javascript; charset=utf-8'),
                      '/style.css': ('style.css', 'text/css; charset=utf-8'),
                      '/web/app.js': ('app.js', 'text/javascript; charset=utf-8'),
                      '/web/style.css': ('style.css', 'text/css; charset=utf-8')}
            if path.startswith('/s/'):
                static[path] = static['/']
            if path in static:
                filename, mime = static[path]
                return self.reply((ROOT / 'web' / filename).read_bytes(), mime=mime)
            if not self.authenticated():
                raise Problem('Pair this phone with the Mac first.', 401)
            if path == '/labels':
                return self.labels(parse_qs(urlsplit(self.path).query).get('spool_id', [None])[0])
            if path.startswith('/qr/') and path.endswith('.svg'):
                spool_id = path[4:-4]
                self.pilot.spool(spool_id)
                buf = io.BytesIO()
                segno.make(f'{self.pilot.base_url}/s/{spool_id}', micro=False, error='m').save(buf, kind='svg', scale=5)
                return self.reply(buf.getvalue(), mime='image/svg+xml')
            parts = path.strip('/').split('/')
            if len(parts) == 4 and parts[:2] == ['api', 'jobs'] and parts[3] == 'download':
                job = self.pilot.job(parts[2])
                return self.reply(Path(job['output_path']).read_bytes(), mime='application/vnd.ms-package.3dmanufacturing-3dmodel+xml',
                                  extra={'Content-Disposition': f'attachment; filename="{job["output_name"]}"'})
            raise Problem('Page not found.', 404)
        except (Problem, ValueError, RuntimeError) as exc:
            self.reply({'error': str(exc)}, getattr(exc, 'status', 400))
        except Exception:
            self.reply({'error': 'The local service could not complete that request. Check the Mac terminal.'}, 500)
            raise

    def do_POST(self):
        try:
            self.guard(mutate=True)
            url = urlsplit(self.path)
            if url.path == '/api/pair':
                attempts = self.pilot.pair_attempts[self.client_address[0]]
                while attempts and attempts[0] < time.monotonic() - 60:
                    attempts.popleft()
                if len(attempts) >= 10:
                    raise Problem('Too many attempts. Wait one minute.', 429)
                attempts.append(time.monotonic())
                payload = json.loads(self.body())
                if not isinstance(payload, dict):
                    raise Problem('Expected a pairing code.')
                if not secrets.compare_digest(str(payload.get('code', '')).upper().strip(), self.pilot.pair_code):
                    raise Problem('That pairing code does not match the Mac.', 401)
                token = secrets.token_urlsafe(32)
                self.pilot.sessions.add(token)
                return self.reply({'ok': True}, extra={'Set-Cookie': f'autofilament={token}; HttpOnly; SameSite=Strict; Path=/'})
            if not self.authenticated():
                raise Problem('Pair this phone with the Mac first.', 401)
            if url.path == '/api/projects':
                if not self.local:
                    raise Problem('Register the saved project from the Mac browser.', 403)
                args = parse_qs(url.query)
                name = args.get('name', ['project.3mf'])[0]
                target = args.get('target_id', ['x2d'])[0]
                return self.reply(self.pilot.register(name, self.body(MAX_UPLOAD), target))
            payload = json.loads(self.body())
            if not isinstance(payload, dict):
                raise Problem('Expected an object describing the action.')
            parts = url.path.strip('/').split('/')
            if url.path == '/api/spools':
                return self.reply({'spool': self.pilot.create_spool(payload)})
            if len(parts) in (3, 4) and parts[:2] == ['api', 'spools']:
                if len(parts) == 3:
                    spool = self.pilot.update_spool(parts[2], payload)
                elif parts[3] == 'archive':
                    spool = self.pilot.archive_spool(parts[2], payload)
                else:
                    raise Problem('Action not found.', 404)
                return self.reply({'spool': spool})
            if url.path == '/api/prepare':
                job = self.pilot.prepare(payload)
            else:
                parts = url.path.strip('/').split('/')
                if len(parts) != 4 or parts[:2] != ['api', 'jobs']:
                    raise Problem('Action not found.', 404)
                if parts[3] == 'open':
                    if type(payload.get('retry', False)) is not bool:
                        raise Problem('Retry must be true or false.')
                    job = self.pilot.open_job(parts[2], retry=payload.get('retry', False))
                elif parts[3] == 'confirm':
                    with self.pilot.lock:
                        job = self.pilot.job(parts[2])
                        if job['status'] != 'open_requested':
                            raise Problem('Request opening the copy before confirming it.', 409)
                        job['status'] = 'confirmed'
                        self.pilot.change_job(job)
                else:
                    raise Problem('Action not found.', 404)
            return self.reply({k: v for k, v in job.items() if k not in ('output_path', 'report')})
        except (Problem, ValueError, RuntimeError) as exc:
            self.reply({'error': str(exc)}, getattr(exc, 'status', 400))
        except Exception:
            self.reply({'error': 'The local service could not complete that request. Check the Mac terminal.'}, 500)
            raise

    def labels(self, spool_id=None):
        spools = ([self.pilot.spool(spool_id)] if spool_id else
                  [s for s in self.pilot.state()['spools'] if not s.get('archived')])
        cards = ''.join(f'<article><img src="/qr/{s["id"]}.svg" alt="QR code for {html.escape(s["name"])}">'
                        f'<h2>{html.escape(s["name"])}</h2><p>{html.escape(s["material"])} · {s["id"]}</p>'
                        f'<small>{"Archived record" if s.get("archived") else "Test record · no physical spool" if s.get("test_record") else "Spool record"} · AutoFilament pilot</small></article>' for s in spools)
        body = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                '<title>Spool labels · AutoFilament</title><style>body{font:16px system-ui;margin:32px;color:#173e32}main{display:flex;gap:20px;flex-wrap:wrap}article{border:1px dashed #777;padding:16px;width:230px;text-align:center;break-inside:avoid}img{width:180px;height:180px}h2{font-size:18px}p{overflow-wrap:anywhere;font-size:13px}small{font-size:11px}@media print{nav{display:none}body{margin:0}article{width:55mm;padding:3mm}img{width:38mm;height:38mm}}</style>'
                f'<nav><a href="/">Back to app</a><p>Print using your browser’s Print command. These labels point to <strong>{html.escape(self.pilot.base_url)}</strong>. '
                'The Mac service must be running. Reprint if its network address changes.</p></nav><main>' + cards + '</main></html>')
        self.reply(body.encode(), mime='text/html; charset=utf-8')

    def log_message(self, fmt, *args):
        # No pairing codes, cookies, project filenames, or scan query strings in logs.
        print(f'{self.client_address[0]} {self.command} {urlsplit(self.path).path} {args[1] if len(args) > 1 else ""}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lan', action='store_true', help='Allow a paired iPhone on the same trusted local network.')
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--data-dir', type=Path, default=ROOT / '.local/pilot')
    args = parser.parse_args()
    pilot = Pilot(args.data_dir, args.port, args.lan)
    server = ThreadingHTTPServer(('0.0.0.0' if args.lan else '127.0.0.1', args.port), Handler)
    server.pilot = pilot
    print(f'Mac: http://127.0.0.1:{args.port}\nPhone: {pilot.base_url}\nPairing code: {pilot.pair_code}\nKeep this terminal running. Ctrl+C stops the service.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
