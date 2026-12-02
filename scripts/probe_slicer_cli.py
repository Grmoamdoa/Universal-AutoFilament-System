#!/usr/bin/env python3
"""Bounded headless CLI probe for exporting two material variants into 3MF.

All generated inputs, configs, logs, and outputs stay under
.local/slicer-spike/cli-proof. This does not launch the GUI or contact a printer.
"""

from __future__ import annotations

import json
import hashlib
import plistlib
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


PROJECT = Path(__file__).resolve().parents[1]
OUT = PROJECT / ".local/slicer-spike/cli-proof"
APP = Path("/Applications/OrcaSlicer.app")
BIN = APP / "Contents/MacOS/OrcaSlicer"
RES = APP / "Contents/Resources/profiles/BBL"
MACHINE = "Bambu Lab X2D 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL X2D"
FILAMENTS = {
    "pla": "Bambu PLA Basic @BBL X2D 0.4 nozzle",
    "petg": "Bambu PETG HF @BBL X2D 0.4 nozzle",
}


def log(msg: str) -> None:
    print(msg, flush=True)


def resolve_profile(category: str, name: str) -> dict:
    folder = RES / category
    path = folder / f"{name}.json"
    if not path.is_file():
        raise FileNotFoundError(path)
    chain: list[dict] = []
    seen: set[str] = set()
    while True:
        key = path.stem
        if key in seen:
            raise RuntimeError(f"profile inheritance cycle at {key}")
        seen.add(key)
        data = json.loads(path.read_text())
        chain.append(data)
        parent = data.get("inherits")
        if not parent:
            break
        path = folder / f"{parent}.json"
        if not path.is_file():
            raise FileNotFoundError(f"missing inherited profile: {path}")
    merged: dict = {}
    for part in reversed(chain):
        merged.update(part)
    # Preserve the selected leaf's identity so Orca sees the requested preset.
    merged["name"] = name
    merged["preset_name"] = name
    merged["inherits"] = chain[0].get("inherits", "")
    return merged


def write_cube_stl(path: Path) -> None:
    # A self-authored 20 mm cube: 12 triangles, no external model input.
    verts = [
        (0, 0, 0), (20, 0, 0), (20, 20, 0), (0, 20, 0),
        (0, 0, 20), (20, 0, 20), (20, 20, 20), (0, 20, 20),
    ]
    faces = [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),
             (1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
    def normal(a, b, c):
        u = tuple(b[i]-a[i] for i in range(3))
        v = tuple(c[i]-a[i] for i in range(3))
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        mag = sum(x*x for x in n) ** .5 or 1
        return tuple(x/mag for x in n)
    lines = ["solid probe_cube"]
    for ia, ib, ic in faces:
        a, b, c = verts[ia], verts[ib], verts[ic]
        n = normal(a, b, c)
        lines.append(" facet normal %g %g %g" % n)
        lines.append("  outer loop")
        for p in (a, b, c): lines.append("   vertex %g %g %g" % p)
        lines += ["  endloop", " endfacet"]
    lines.append("endsolid probe_cube")
    path.write_text("\n".join(lines) + "\n")


def run_variant(label: str, filament_name: str, shared: dict, input_model: Path, *, initial: bool) -> dict:
    fil_path = OUT / f"{label}-filament.json"
    fil_path.write_text(json.dumps(resolve_profile("filament", filament_name), indent=2))
    out3mf = OUT / f"{label}.3mf"
    cmd = [str(BIN), "--datadir", str(OUT / "isolated-datadir")]
    if initial:
        cmd += ["--load-settings", f"{shared['machine']};{shared['process']}",
                "--curr-bed-type", "Textured PEI Plate"]
    # Reopened projects keep their existing machine/process/plate settings.
    cmd += ["--load-filaments", str(fil_path), "--slice", "0",
            "--export-3mf", str(out3mf), str(input_model)]
    result = subprocess.run(cmd, cwd=OUT, capture_output=True, text=True, timeout=120)
    (OUT / f"{label}.stdout.log").write_text(result.stdout)
    (OUT / f"{label}.stderr.log").write_text(result.stderr)
    info = {"label": label, "filament": filament_name, "input_project": str(input_model), "command": cmd,
            "exit_code": result.returncode, "output_exists": out3mf.is_file()}
    if result.returncode != 0 or not out3mf.is_file():
        info["failure"] = "headless CLI export did not produce a 3MF"
        return info
    info.update(inspect_3mf(out3mf))
    return info


def inspect_3mf(path: Path) -> dict:
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        geometry_members = sorted(n for n in names if n.endswith('.model'))
        if not geometry_members:
            raise RuntimeError(f'no model XML found in {path.name}')
        settings_name = 'Metadata/project_settings.config'
        if settings_name not in names:
            raise RuntimeError(f'no project settings found in {path.name}')
        meshes = []
        vertex_coordinates = []
        placements = []
        vertices = triangles = 0
        for member in geometry_members:
            root = ET.fromstring(zf.read(member))
            for el in root.iter():
                tag = el.tag.rsplit('}', 1)[-1]
                if tag == 'vertex':
                    vertices += 1
                    vertex_coordinates.append(tuple(float(el.attrib[k]) for k in ('x', 'y', 'z')))
                if tag == 'triangle': triangles += 1
                if tag == 'mesh':
                    meshes.append([member, ET.tostring(el, encoding='unicode')])
                if tag in ('item', 'component'):
                    attrs = {k: v for k, v in el.attrib.items()
                             if k.rsplit('}', 1)[-1] in ('objectid', 'transform', 'path', 'printable')}
                    placements.append([member, tag, attrs])
        settings = json.loads(zf.read(settings_name))
        # This probe owns one cube with one component and one build item. Orca
        # may shift translation between those transforms when re-exporting.
        # Compare their effective placement rather than raw XML decomposition.
        if sorted(p[1] for p in placements) != ['component', 'item']:
            raise RuntimeError('unexpected fixture topology; cannot verify world placement')
        translation = [0.0, 0.0, 0.0]
        for _, _, attrs in placements:
            values = [float(x) for x in attrs.get('transform', '1 0 0 0 1 0 0 0 1 0 0 0').split()]
            if len(values) != 12 or values[:9] != [1, 0, 0, 0, 1, 0, 0, 0, 1]:
                raise RuntimeError('probe supports translation-only cube placements')
            translation = [translation[i] + values[9 + i] for i in range(3)]
        world_vertices = sorted(tuple(round(p[i] + translation[i], 8) for i in range(3))
                                for p in vertex_coordinates)
        material_keys = ('nozzle_temperature', 'nozzle_temperature_initial_layer',
                         'filament_type', 'filament_settings_id', 'filament_vendor')
        project_keys = ('printer_model', 'printer_settings_id', 'print_settings_id',
                        'curr_bed_type', 'layer_height', 'sparse_infill_density', 'wall_loops')
        gcode = [n for n in names if n.endswith('.gcode')]
        return {
            'three_mf_bytes': path.stat().st_size,
            'geometry_members': geometry_members,
            'vertex_count': vertices,
            'triangle_count': triangles,
            'mesh_sha256': hashlib.sha256(json.dumps(meshes, sort_keys=True).encode()).hexdigest(),
            'placements': placements,
            'world_vertices_sha256': hashlib.sha256(json.dumps(world_vertices).encode()).hexdigest(),
            'settings_member': settings_name,
            'material_evidence': {k: settings[k] for k in material_keys if k in settings},
            'project_evidence': {k: settings.get(k) for k in project_keys},
            'gcode_bytes': sum(len(zf.read(n)) for n in gcode),
        }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    report_path = OUT / "report.json"
    report = {"scope": "headless CLI prepared-project feasibility only",
              "app": str(BIN), "generated_inputs": [], "variants": [],
              "live_gui_selection_tested": False}
    try:
        if not BIN.is_file(): raise FileNotFoundError(BIN)
        app_info = plistlib.loads((APP / "Contents/Info.plist").read_bytes())
        report["app_version"] = app_info.get("CFBundleShortVersionString")
        # Use the package's exact BBL preset files and resolve their inheritance
        # into self-contained config files under this probe output directory.
        machine_path = OUT / "machine.json"
        process_path = OUT / "process.json"
        machine_path.write_text(json.dumps(resolve_profile("machine", MACHINE), indent=2))
        process = resolve_profile("process", PROCESS)
        # Nondefault sentinels establish preservation across the material change.
        process["sparse_infill_density"] = "17%"
        process["wall_loops"] = "3"
        process_path.write_text(json.dumps(process, indent=2))
        stl_path = OUT / "probe-cube.stl"
        write_cube_stl(stl_path)
        report["generated_inputs"] = [str(machine_path), str(process_path), str(stl_path)]
        shared = {"machine": str(machine_path), "process": str(process_path), "stl": stl_path}
        log(f"Stage 1: exporting the cube project with {FILAMENTS['pla']}")
        result = run_variant("pla", FILAMENTS["pla"], shared, stl_path, initial=True)
        report["variants"].append(result)
        if result.get("failure"):
            report["failure"] = result["failure"]
        else:
            log(f"Stage 2: reopening PLA project with {FILAMENTS['petg']} and re-exporting")
            result = run_variant("petg", FILAMENTS["petg"], shared, OUT / "pla.3mf", initial=False)
            report["variants"].append(result)
            if result.get("failure"):
                report["failure"] = result["failure"]
        if len(report["variants"]) == 2:
            a, b = report["variants"]
            report["same_geometry_counts"] = (a.get("vertex_count"), a.get("triangle_count")) == (b.get("vertex_count"), b.get("triangle_count"))
            report["same_mesh"] = bool(a.get("mesh_sha256")) and a.get("mesh_sha256") == b.get("mesh_sha256")
            report["same_placements"] = a.get("placements") == b.get("placements")
            report["same_world_geometry"] = bool(a.get("world_vertices_sha256")) and a.get("world_vertices_sha256") == b.get("world_vertices_sha256")
            report["same_project_settings"] = a.get("project_evidence") == b.get("project_evidence")
            report["nondefault_process_preserved"] = all(
                v.get("project_evidence", {}).get("sparse_infill_density") == "17%" and
                v.get("project_evidence", {}).get("wall_loops") == "3" for v in (a, b))
            report["distinct_material_evidence"] = a.get("material_evidence") != b.get("material_evidence")
            report["expected_materials"] = all(
                v.get("material_evidence", {}).get("filament_type") == [kind] and
                v.get("material_evidence", {}).get("filament_settings_id") == [FILAMENTS[v["label"]]]
                for v, kind in ((a, "PLA"), (b, "PETG")))
            report["both_sliced"] = all(v.get("exit_code") == 0 and v.get("gcode_bytes", 0) > 0 for v in (a, b))
            checks = ("same_geometry_counts", "same_mesh", "same_world_geometry", "same_project_settings",
                      "nondefault_process_preserved", "distinct_material_evidence", "expected_materials", "both_sliced")
            report["result"] = "passed" if not report.get("failure") and all(report[k] for k in checks) else "inconclusive"
    except Exception as exc:
        report["failure"] = f"{type(exc).__name__}: {exc}"
    report_path.write_text(json.dumps(report, indent=2))
    log(f"Report: {report_path}")
    log(f"Result: {report.get('result', 'failed')}; failure: {report.get('failure', 'none')}")
    return 0 if report.get("result") == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
