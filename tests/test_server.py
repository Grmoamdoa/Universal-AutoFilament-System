"""Focused tests for the local saved-project pilot service."""

import http.client
import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import server


class RemoteHandler(server.Handler):
    """Exercise the phone authentication branch over loopback in tests."""

    @property
    def local(self):
        return False


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), RemoteHandler)
        self.pilot = server.Pilot(self.root / "data", self.httpd.server_port, lan=False)
        self.httpd.pilot = self.pilot
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self._cleanup)
        self.inspect_patch = mock.patch("server.inspect_project", side_effect=self._inspect)
        self.prepare_patch = mock.patch("server.prepare_project", side_effect=self._prepare)
        self.inspect_mock = self.inspect_patch.start()
        self.prepare_mock = self.prepare_patch.start()
        self.addCleanup(self.inspect_patch.stop)
        self.addCleanup(self.prepare_patch.stop)

    def _cleanup(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=2)
        self.temp.cleanup()

    @staticmethod
    def _inspect(path):
        return {"sha256": "project-hash", "supported_native_project": True,
                "filament_slots": [{"slot": 0}, {"slot": 1}]}

    @staticmethod
    def _prepare(source, destination, preset, color, slot=0, expected_sha256=None):
        Path(destination).write_bytes(b"prepared-copy")
        return {"status": "prepared", "requires_reslice": True}

    def request(self, method, path, payload=None, *, host=None, origin=None, body=None, cookie=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port, timeout=3)
        data = body if body is not None else (json.dumps(payload).encode() if payload is not None else None)
        headers = {"Host": host or f"127.0.0.1:{self.httpd.server_port}"}
        if cookie:
            headers['Cookie'] = cookie
        if data is not None:
            headers["Content-Type"] = "application/json"
            headers["Content-Length"] = str(len(data))
        if origin is not None:
            headers["Origin"] = origin
        conn.request(method, path, body=data, headers=headers)
        response = conn.getresponse()
        raw = response.read()
        result = (response.status, response.getheaders(), raw)
        conn.close()
        return result

    def register(self, name="sample.3mf", content=b"source"):
        return self.pilot.register(name, content, "x2d")

    def payload(self, request_id="request-0001", **updates):
        project = self.pilot.state()["targets"][0]["project"]
        data = {"request_id": request_id, "spool_id": "demo-petg-001", "spool_revision": 1,
                "target_id": "x2d", "slot": 0, "project_id": project["id"],
                "project_sha256": project["sha256"]}
        data.update(updates)
        return data

    def test_stale_project_is_rejected_without_preparing(self):
        self.register()
        stale = self.payload()
        self.register("replacement.3mf", b"replacement")
        with self.assertRaisesRegex(server.Problem, "project changed"):
            self.pilot.prepare(stale)
        self.prepare_mock.assert_not_called()

    def test_identical_request_is_idempotent_and_conflicting_body_is_rejected(self):
        self.register()
        payload = self.payload()
        first = self.pilot.prepare(payload)
        second = self.pilot.prepare(payload)
        self.assertEqual(first, second)
        self.assertEqual(self.prepare_mock.call_count, 1)
        changed = dict(payload, spool_id="demo-pla-001")
        with self.assertRaisesRegex(server.Problem, "already used") as caught:
            self.pilot.prepare(changed)
        self.assertEqual(caught.exception.status, 409)
        self.assertEqual(self.prepare_mock.call_count, 1)

    def test_prepared_copy_does_not_claim_to_be_applied(self):
        self.register()
        job = self.pilot.prepare(self.payload())
        self.assertEqual(job["status"], "prepared")
        self.assertNotIn("applied", job["status"])

    def test_online_product_record_has_a_label_and_explicit_uncalibrated_mapping(self):
        self.register()
        spool = next(s for s in self.pilot.state()['spools'] if s.get('test_record'))
        self.assertFalse(spool['physical_spool_registered'])
        self.assertEqual(spool['material'], 'TPU')
        self.assertEqual(spool['color_name'], 'Black')
        self.assertIn('B0DZCD4Z9M', spool['source_url'])
        _, headers, _ = self.request('POST', '/api/pair', {'code': self.pilot.pair_code},
                                     origin=f'http://127.0.0.1:{self.httpd.server_port}')
        cookie = next(v.split(';')[0] for k, v in headers if k.lower() == 'set-cookie')
        status, _, svg = self.request('GET', f"/qr/{spool['id']}.svg", cookie=cookie)
        self.assertEqual(status, 200)
        self.assertIn(b'<svg', svg)
        job = self.pilot.prepare(self.payload(spool_id=spool['id']))
        self.assertEqual(self.prepare_mock.call_args.args[2], spool['preset_name'])
        self.assertIn('uncalibrated', job['profile_status'])

    def test_paired_phone_can_edit_a_spool_without_changing_its_qr(self):
        origin = f'http://127.0.0.1:{self.httpd.server_port}'
        payload = {'request_id': 'create-from-phone-0001', 'name': '<b>QA spool</b>',
                   'material': 'PLA', 'color': '#22AA66', 'test_record': True,
                   'preset_name': 'Bambu PLA Basic @BBL X2D 0.4 nozzle'}
        status, _, _ = self.request('POST', '/api/spools', payload, origin=origin)
        self.assertEqual(status, 401)
        _, headers, _ = self.request('POST', '/api/pair', {'code': self.pilot.pair_code}, origin=origin)
        cookie = next(v.split(';')[0] for k, v in headers if k.lower() == 'set-cookie')
        status, _, body = self.request('POST', '/api/spools', payload, origin=origin, cookie=cookie)
        self.assertEqual(status, 200)
        spool = json.loads(body)['spool']
        _, _, qr_before = self.request('GET', f"/qr/{spool['id']}.svg", cookie=cookie)
        status, _, label = self.request('GET', f"/labels?spool_id={spool['id']}", cookie=cookie)
        self.assertEqual(status, 200)
        self.assertIn(b'&lt;b&gt;QA spool&lt;/b&gt;', label)
        self.assertNotIn(b'<b>QA spool</b>', label)
        status, _, body = self.request('POST', f"/api/spools/{spool['id']}",
                                       dict(payload, revision=spool['revision'], name='Edited QA spool'),
                                       origin=origin, cookie=cookie)
        self.assertEqual(status, 200)
        updated = json.loads(body)['spool']
        self.assertEqual(updated['id'], spool['id'])
        self.assertGreater(updated['revision'], spool['revision'])
        _, _, qr_after = self.request('GET', f"/qr/{spool['id']}.svg", cookie=cookie)
        self.assertEqual(qr_after, qr_before)

    def test_missing_orca_binary_reports_open_error_and_keeps_prepared_job(self):
        self.register()
        job = self.pilot.prepare(self.payload())
        with mock.patch.object(server, "BIN", self.root / "missing-orca"):
            with self.assertRaisesRegex(server.Problem, "was not found") as caught:
                self.pilot.open_job(job["id"])
        self.assertEqual(caught.exception.status, 503)
        self.assertEqual(self.pilot.job(job["id"])["status"], "prepared")

    def test_new_pilot_config_opens_complete_projects_in_its_own_data(self):
        self.register()
        job = self.pilot.prepare(self.payload())
        binary = self.root / 'orca'
        binary.touch()
        with mock.patch.object(server, 'BIN', binary), \
             mock.patch.object(server.shutil, 'copy2'), \
             mock.patch.object(server.shutil, 'copytree'), \
             mock.patch.object(server.subprocess, 'Popen') as launch:
            launch.return_value.wait.return_value = 255
            result = self.pilot.open_job(job['id'])
        config_path = self.pilot.data / 'orca-config/OrcaSlicer.conf'
        config = json.loads(config_path.read_text())
        self.assertEqual(config['app']['project_load_behaviour'], 'load_all')
        command = launch.call_args.args[0]
        self.assertEqual(command[1:3], ['--datadir', str(config_path.parent)])
        self.assertEqual(result['status'], 'open_requested')

    def test_geometry_import_preference_blocks_handoff(self):
        self.register()
        job = self.pilot.prepare(self.payload())
        config_path = self.pilot.data / 'orca-config/OrcaSlicer.conf'
        config_path.parent.mkdir()
        config_path.write_text(json.dumps({'app': {'project_load_behaviour': 'ask_when_relevant'}}))
        binary = self.root / 'orca'
        binary.touch()
        with mock.patch.object(server, 'BIN', binary), \
             mock.patch.object(server.subprocess, 'Popen') as launch:
            with self.assertRaisesRegex(server.Problem, 'Load All') as caught:
                self.pilot.open_job(job['id'])
        self.assertEqual(caught.exception.status, 409)
        launch.assert_not_called()
        self.assertEqual(self.pilot.job(job['id'])['status'], 'prepared')

    def test_open_retry_is_explicit_and_does_not_claim_application(self):
        self.register()
        job = self.pilot.prepare(self.payload())
        config_path = self.pilot.data / 'orca-config/OrcaSlicer.conf'
        config_path.parent.mkdir()
        config_path.write_text(json.dumps({'app': {'project_load_behaviour': 'load_all'}}))
        binary = self.root / 'orca'
        binary.touch()
        with mock.patch.object(server, 'BIN', binary), \
             mock.patch.object(server.subprocess, 'Popen') as launch:
            launch.return_value.wait.return_value = 255
            self.pilot.open_job(job['id'])
            self.pilot.open_job(job['id'])
            self.assertEqual(launch.call_count, 1)
            retried = self.pilot.open_job(job['id'], retry=True)
            self.assertEqual(launch.call_count, 2)
        self.assertEqual(retried['status'], 'open_requested')

    def test_host_header_is_validated(self):
        status, _, body = self.request("GET", "/api/state", host="evil.example")
        self.assertEqual(status, 403)
        self.assertIn(b"local address", body)

    def test_mutation_requires_matching_origin(self):
        host = f"127.0.0.1:{self.httpd.server_port}"
        status, _, body = self.request("POST", "/api/pair", {"code": "bad"}, host=host,
                                       origin="http://evil.example")
        self.assertEqual(status, 403)
        self.assertIn(b"local app page", body)

    def test_unauthenticated_state_is_redacted_and_protected_action_denied(self):
        status, _, body = self.request("GET", "/api/state")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"authenticated": False})
        status, _, body = self.request("POST", "/api/prepare", {"request_id": "request-0001"},
                                       origin=f"http://127.0.0.1:{self.httpd.server_port}")
        self.assertEqual(status, 401)
        self.assertIn(b"Pair this phone", body)

    def test_pairing_attempts_are_limited(self):
        origin = f"http://127.0.0.1:{self.httpd.server_port}"
        statuses = []
        for _ in range(11):
            status, _, _ = self.request("POST", "/api/pair", {"code": "wrong"}, origin=origin)
            statuses.append(status)
        self.assertEqual(statuses[:10], [401] * 10)
        self.assertEqual(statuses[10], 429)

    def test_pairing_valid_code_sets_http_only_session_cookie(self):
        origin = f"http://127.0.0.1:{self.httpd.server_port}"
        status, headers, body = self.request("POST", "/api/pair", {"code": self.pilot.pair_code.lower()},
                                             origin=origin)
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"ok": True})
        cookie = dict(headers)["Set-Cookie"]
        self.assertIn("HttpOnly", cookie)
        self.assertIn("SameSite=Strict", cookie)
        token = cookie.split("=", 1)[1].split(";", 1)[0]
        self.assertIn(token, self.pilot.sessions)


if __name__ == "__main__":
    unittest.main()
