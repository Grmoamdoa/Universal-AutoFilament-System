import json
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path
from unittest import mock

from autofilament import AdapterError, inspect_project, prepare_project


PLA_NAME = "Bambu PLA Basic @BBL X2D 0.4 nozzle"
PETG_NAME = "Bambu PETG HF @BBL X2D 0.4 nozzle"
PLA_CF_NAME = "Generic PLA-CF @BBL X2D 0.4 nozzle"


def _profile(name, inherits=None, **values):
    result = {"type": "filament", "name": name}
    if inherits:
        result["inherits"] = inherits
    result.update(values)
    return result


class OrcaAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.profiles = self.root / "profiles"
        bbl = self.profiles / "BBL" / "filament"
        library = self.profiles / "OrcaFilamentLibrary" / "filament" / "base"
        bbl.mkdir(parents=True)
        library.mkdir(parents=True)
        (library / "fdm_filament_pla.json").write_text(json.dumps(_profile(
            "fdm_filament_pla", filament_type=["PLA"], filament_vendor=["Generic"],
            filament_density=["1.24"], filament_cost=["20"],
        )))
        (bbl / "Bambu PLA Basic @base.json").write_text(json.dumps(_profile(
            "Bambu PLA Basic @base", "fdm_filament_pla", filament_id="GFA00",
            filament_vendor=["Bambu Lab"], filament_density=["1.26"],
        )))
        (bbl / "Bambu PLA Basic @BBL X2D 0.4 nozzle.json").write_text(json.dumps(_profile(
            PLA_NAME, "Bambu PLA Basic @base", compatible_printers=["Bambu Lab X2D 0.4 nozzle"],
            nozzle_temperature=["220", "220"], filament_flow_ratio=["0.98"],
        )))
        (bbl / "Bambu PETG HF @base.json").write_text(json.dumps(_profile(
            "Bambu PETG HF @base", "fdm_filament_pla", filament_id="GFG02",
            filament_type=["PETG"], filament_vendor=["Bambu Lab"], filament_density=["1.28"],
        )))
        (bbl / "Bambu PETG HF @BBL X2D 0.4 nozzle.json").write_text(json.dumps(_profile(
            PETG_NAME, "Bambu PETG HF @base", compatible_printers=["Bambu Lab X2D 0.4 nozzle"],
            nozzle_temperature=["245", "245"], filament_flow_ratio=["0.95"],
        )))
        (bbl / "Generic TPU @BBL X2D 0.4 nozzle.json").write_text(json.dumps(_profile(
            "Generic TPU @BBL X2D 0.4 nozzle", "fdm_filament_pla", filament_type=["TPU"],
            compatible_printers=["Bambu Lab X2D 0.4 nozzle"],
            nozzle_temperature=["240"] * 4, filament_flow_ratio=["1"] * 4,
        )))
        (bbl / "Generic PLA-CF @base.json").write_text(json.dumps(_profile(
            "Generic PLA-CF @base", "fdm_filament_pla", filament_id="GFL98",
            filament_type=["PLA-CF"],
        )))
        (bbl / "Generic PLA-CF @BBL X2D 0.4 nozzle.json").write_text(json.dumps(_profile(
            PLA_CF_NAME, "Generic PLA-CF @base", compatible_printers=["Bambu Lab X2D 0.4 nozzle"],
            nozzle_temperature=["220"] * 4, filament_flow_ratio=["0.95"] * 4,
        )))
        self.patch = mock.patch("autofilament.orca_adapter.ORCA_PROFILES_DIR", self.profiles)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        import plistlib
        self.info_plist = self.root / "Info.plist"
        self.info_plist.write_bytes(plistlib.dumps({"CFBundleShortVersionString": "2.4.2"}))
        self.version_patch = mock.patch("autofilament.orca_adapter.ORCA_INFO_PLIST", self.info_plist)
        self.version_patch.start()
        self.addCleanup(self.version_patch.stop)
        self.source = self.root / "native.3mf"
        self._write_project(self.source)

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def project_settings():
        return {
            "from": "project",
            "printer_model": "Bambu Lab X2D",
            "printer_settings_id": "Bambu Lab X2D 0.4 nozzle",
            "nozzle_diameter": ["0.4", "0.4"],
            "filament_settings_id": [PLA_NAME, PLA_NAME],
            "filament_ids": ["GFA00", "GFA00"],
            "filament_colour": ["#F2754E"],
            "filament_type": ["PLA", "PLA"],
            "filament_vendor": ["Bambu Lab", "Bambu Lab"],
            "filament_density": ["1.26", "1.26"],
            "filament_cost": ["24.99", "24.99"],
            "nozzle_temperature": ["220", "220", "220", "220"],
            "filament_flow_ratio": ["0.98", "0.98", "0.98", "0.98"],
            "machine_start_gcode": "G28\nM83\n",
            "machine_end_gcode": "M104 S0\nG92 E0\n",
            "different_settings_to_system": ["layer_height", "", "", ""],
            "layer_height": "0.21",
        }

    def _write_project(self, path, *, settings=None, extra_members=None, duplicate=False):
        settings = settings or self.project_settings()
        slice_info = (
            '<config><header>'
            '<header_item key="X-BBL-Client-Type" value="slicer"/>'
            '<header_item key="OrcaSlicer-Version" value="2.4.2"/>'
            '</header></config>'
        ).encode()
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("Metadata/project_settings.config", json.dumps(settings).encode())
            archive.writestr("Metadata/slice_info.config", slice_info)
            archive.writestr("3D/3dmodel.model", b"model-bytes")
            for name, content in (extra_members or {}).items():
                archive.writestr(name, content)
            if duplicate:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    archive.writestr("3D/3dmodel.model", b"duplicate")

    def test_inspect_and_prepare_changes_only_requested_slot_material(self):
        original_hash = inspect_project(self.source)["sha256"]
        metadata = inspect_project(self.source)
        self.assertTrue(metadata["supported_native_project"])
        self.assertEqual(metadata["printer_model"], "Bambu Lab X2D")
        self.assertEqual(len(metadata["filament_slots"]), 2)

        output = self.root / "prepared.3mf"
        report = prepare_project(self.source, output, PETG_NAME, "#11aa33", slot=0, expected_sha256=original_hash)
        self.assertTrue(report["untouched_slots_preserved"])
        self.assertTrue(report["unchanged_nonmaterial_settings"])
        self.assertTrue(report["other_archive_members_preserved"])
        self.assertTrue(report["requires_reslice"])

        with zipfile.ZipFile(self.source) as before, zipfile.ZipFile(output) as after:
            old = json.loads(before.read("Metadata/project_settings.config"))
            new = json.loads(after.read("Metadata/project_settings.config"))
            self.assertEqual(new["filament_settings_id"], [PETG_NAME, PLA_NAME])
            self.assertEqual(new["filament_ids"], ["GFG02", "GFA00"])
            self.assertEqual(new["filament_colour"], ["#11AA33", "#F2754E"])
            self.assertEqual(new["filament_type"], ["PETG", "PLA"])
            self.assertEqual(new["nozzle_temperature"], ["245", "245", "220", "220"])
            self.assertEqual(new["filament_flow_ratio"], ["0.95", "0.95", "0.98", "0.98"])
            for key in old:
                if key not in {"filament_settings_id", "filament_ids", "filament_colour", "filament_type", "filament_vendor", "filament_density", "filament_cost", "nozzle_temperature", "filament_flow_ratio"}:
                    self.assertEqual(new[key], old[key], key)
            self.assertEqual(before.read("3D/3dmodel.model"), after.read("3D/3dmodel.model"))
        self.assertEqual(inspect_project(self.source)["sha256"], original_hash)

    def test_slot_color_update_does_not_mutate_input_object(self):
        from autofilament.orca_adapter import _apply_profile, _set_slot_color

        original = self.project_settings()
        before = json.loads(json.dumps(original))
        profile = {
            "filament_type": ["PETG"],
            "filament_vendor": ["Bambu Lab"],
            "filament_flow_ratio": ["0.95"],
        }
        updated, _ = _apply_profile(original, profile, 0, 2)
        _set_slot_color(updated, 0, 2, "#11AA33")
        self.assertEqual(original, before)

    def test_pla_cf_inheritance_and_four_variant_values_preserve_other_material(self):
        settings = self.project_settings()
        settings['nozzle_temperature'] = ['210'] * 4 + ['225'] * 4
        settings['filament_flow_ratio'] = ['1.01'] * 4 + ['0.99'] * 4
        self._write_project(self.source, settings=settings)
        original_hash = inspect_project(self.source)['sha256']
        output = self.root / 'pla-cf.3mf'
        report = prepare_project(self.source, output, PLA_CF_NAME, '#1B26C0', expected_sha256=original_hash)
        with zipfile.ZipFile(self.source) as before, zipfile.ZipFile(output) as after:
            result = json.loads(after.read('Metadata/project_settings.config'))
            self.assertEqual(result['filament_settings_id'], [PLA_CF_NAME, PLA_NAME])
            self.assertEqual(result['filament_ids'], ['GFL98', 'GFA00'])
            self.assertEqual(result['filament_type'], ['PLA-CF', 'PLA'])
            self.assertEqual(result['filament_vendor'], ['Generic', 'Bambu Lab'])
            self.assertEqual(result['filament_colour'], ['#1B26C0', '#F2754E'])
            self.assertEqual(result['nozzle_temperature'], ['220'] * 4 + ['225'] * 4)
            self.assertEqual(result['filament_flow_ratio'], ['0.95'] * 4 + ['0.99'] * 4)
            self.assertEqual(result['machine_start_gcode'], settings['machine_start_gcode'])
            self.assertEqual(result['layer_height'], settings['layer_height'])
            for name in before.namelist():
                if name != 'Metadata/project_settings.config':
                    self.assertEqual(after.read(name), before.read(name), name)
        self.assertEqual(inspect_project(self.source)['sha256'], original_hash)
        self.assertTrue(report['untouched_slots_preserved'])
        self.assertTrue(report['unchanged_nonmaterial_settings'])
        self.assertTrue(report['requires_reslice'])

    def test_manufacturer_test_mapping_preserves_other_slot_and_process(self):
        from autofilament.catalog import TEST_PROFILES

        name = next(iter(TEST_PROFILES))
        settings = self.project_settings()
        settings['nozzle_temperature'] = ['220'] * 8
        settings['filament_flow_ratio'] = ['0.98'] * 8
        self._write_project(self.source, settings=settings)
        output = self.root / 'air.3mf'
        report = prepare_project(self.source, output, name, '#202020')
        with zipfile.ZipFile(output) as archive:
            result = json.loads(archive.read('Metadata/project_settings.config'))
        self.assertEqual(result['filament_settings_id'], [name, PLA_NAME])
        self.assertEqual(result['filament_type'], ['TPU', 'PLA'])
        self.assertEqual(result['filament_vendor'], ['Siraya Tech', 'Bambu Lab'])
        self.assertEqual(result['nozzle_temperature'], ['260', '240', '240', '240'] + ['220'] * 4)
        self.assertEqual(result['filament_flow_ratio'], ['0.57', '1', '1', '1'] + ['0.98'] * 4)
        self.assertEqual(result['machine_start_gcode'], settings['machine_start_gcode'])
        self.assertEqual(result['layer_height'], '0.21')
        self.assertTrue(report['untouched_slots_preserved'])

    def test_test_mapping_cannot_override_machine_settings(self):
        from autofilament.catalog import TEST_PROFILES

        name = next(iter(TEST_PROFILES))
        test = json.loads(json.dumps(TEST_PROFILES[name]))
        test['overrides']['machine_start_gcode'] = ['G28']
        with mock.patch.dict(TEST_PROFILES, {name: test}):
            with self.assertRaisesRegex(AdapterError, 'unsupported material overrides'):
                prepare_project(self.source, self.root / 'bad-test.3mf', name, '#202020')
        self.assertFalse((self.root / 'bad-test.3mf').exists())

    def test_stale_hash_and_destination_collision_fail_without_writing(self):
        destination = self.root / "stale.3mf"
        with self.assertRaisesRegex(AdapterError, "changed since inspection"):
            prepare_project(self.source, destination, PETG_NAME, "#123456", expected_sha256="0" * 64)
        self.assertFalse(destination.exists())

        destination.write_bytes(b"keep me")
        with self.assertRaisesRegex(AdapterError, "already exists"):
            prepare_project(self.source, destination, PETG_NAME, "#123456")
        self.assertEqual(destination.read_bytes(), b"keep me")

    def test_rejects_unsupported_version_bad_slot_and_non_whitelisted_material(self):
        bad_version = self.root / "bad-version.3mf"
        with zipfile.ZipFile(self.source) as source, zipfile.ZipFile(bad_version, "w") as target:
            for info in source.infolist():
                body = source.read(info.filename)
                if info.filename == "Metadata/slice_info.config":
                    body = body.replace(b'value="2.4.2"', b'value="2.4.1"')
                target.writestr(info, body)
        with self.assertRaisesRegex(AdapterError, "native OrcaSlicer"):
            prepare_project(bad_version, self.root / "bad-version-out.3mf", PETG_NAME, "#123456")
        with self.assertRaisesRegex(AdapterError, "slot must be"):
            prepare_project(self.source, self.root / "bad-slot.3mf", PETG_NAME, "#123456", slot=2)
        with self.assertRaisesRegex(AdapterError, "not whitelisted"):
            prepare_project(self.source, self.root / "bad-material.3mf", "My custom PETG", "#123456")
        with self.assertRaisesRegex(AdapterError, "Color must"):
            prepare_project(self.source, self.root / "bad-color.3mf", PETG_NAME, "red")

    def test_rejects_duplicate_members_and_gcode_archives(self):
        duplicate = self.root / "duplicate.3mf"
        self._write_project(duplicate, duplicate=True)
        with self.assertRaisesRegex(AdapterError, "duplicate member"):
            inspect_project(duplicate)

        sliced = self.root / "sliced.3mf"
        self._write_project(sliced, extra_members={"Metadata/plate_1.gcode": b"G1 X1"})
        with self.assertRaisesRegex(AdapterError, "G-code"):
            prepare_project(sliced, self.root / "sliced-out.3mf", PETG_NAME, "#123456")

    def test_rejects_material_array_that_cannot_be_partitioned(self):
        settings = self.project_settings()
        settings["nozzle_temperature"] = ["220", "220", "220"]
        malformed = self.root / "malformed.3mf"
        self._write_project(malformed, settings=settings)
        with self.assertRaisesRegex(AdapterError, "not an array evenly partitioned"):
            prepare_project(malformed, self.root / "malformed-out.3mf", PETG_NAME, "#123456")


if __name__ == "__main__":
    unittest.main()
