"""Persistence and selection safeguards for the editable spool catalog."""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import server


class SpoolStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.data = Path(self.temp.name) / "data"
        self.pilot = server.Pilot(self.data, 0, lan=False)
        self.addCleanup(self.temp.cleanup)

    @staticmethod
    def spool_payload(**updates):
        value = {
            "request_id": "spool-create-0001",
            "name": "My PLA",
            "brand": "Example",
            "material": "PLA",
            "color": "#123ABC",
            "color_name": "Blue",
            "diameter_mm": 1.75,
            "nominal_weight_g": 1000,
            "source_url": "https://example.com/spool",
            "test_record": False,
            "preset_name": "Bambu PLA Basic @BBL X2D 0.4 nozzle",
        }
        value.update(updates)
        return value

    def find(self, spool_id):
        return next(spool for spool in self.pilot.state()["spools"] if spool["id"] == spool_id)

    @staticmethod
    def editable(spool, **updates):
        fields = ("name", "brand", "material", "color", "color_name", "diameter_mm",
                  "nominal_weight_g", "source_url", "test_record", "preset_name")
        value = {field: spool[field] for field in fields}
        value["revision"] = spool["revision"]
        value.update(updates)
        return value

    def test_seeded_catalog_is_initialized_once_and_edits_survive_restart(self):
        seeded = self.find("demo-pla-001")
        changed = self.pilot.update_spool(
            seeded["id"], self.editable(seeded, name="Renamed sample")
        )
        restarted = server.Pilot(self.data, 0, lan=False)
        loaded = next(spool for spool in restarted.state()["spools"] if spool["id"] == seeded["id"])
        self.assertEqual(loaded["name"], "Renamed sample")
        self.assertEqual(loaded["revision"], changed["revision"])

    def test_stale_update_is_rejected_and_does_not_change_current_record(self):
        original = self.find("demo-pla-001")
        update = self.editable(original, name="Current name")
        current = self.pilot.update_spool(original["id"], update)
        stale = self.editable(original, name="Stale overwrite")
        with self.assertRaises(server.Problem) as caught:
            self.pilot.update_spool(original["id"], stale)
        self.assertEqual(caught.exception.status, 409)
        self.assertEqual(self.find(original["id"])["name"], current["name"])

    def test_seeded_archive_is_persistent_and_remains_in_state(self):
        original = self.find("demo-petg-001")
        archived = self.pilot.archive_spool(original["id"], {
            "revision": original["revision"], "archived": True,
        })
        restarted = server.Pilot(self.data, 0, lan=False)
        retained = next(s for s in restarted.state()["spools"] if s["id"] == original["id"])
        self.assertTrue(archived["archived"])
        self.assertTrue(retained["archived"])
        self.assertEqual(retained["revision"], archived["revision"])

    def test_create_is_idempotent_for_same_request_and_rejects_conflicting_reuse(self):
        payload = self.spool_payload()
        first = self.pilot.create_spool(payload)
        again = self.pilot.create_spool(dict(payload))
        self.assertEqual(again["id"], first["id"])
        self.assertEqual(again["revision"], first["revision"])
        with self.assertRaises(server.Problem) as caught:
            self.pilot.create_spool(dict(payload, name="Different body"))
        self.assertEqual(caught.exception.status, 409)

    def test_invalid_source_scheme_and_unmatched_profile_are_rejected(self):
        for url in ("javascript:alert(1)", "https://user@example.com/x"):
            with self.subTest(url=url), self.assertRaises(server.Problem):
                self.pilot.create_spool(self.spool_payload(request_id="url-case-0001", source_url=url))
        with self.assertRaises(server.Problem):
            self.pilot.create_spool(self.spool_payload(
                request_id="profile-case-0001", material="PETG", preset_name="Bambu PLA Basic @BBL X2D 0.4 nozzle"
            ))
        with self.assertRaises(server.Problem):
            self.pilot.create_spool(self.spool_payload(
                request_id="unknown-profile-001", preset_name="Unlisted PLA preset"
            ))
        with self.assertRaises(server.Problem):
            self.pilot.create_spool(self.spool_payload(
                request_id="nan-weight-0001", nominal_weight_g=float("nan")
            ))

    def test_pla_cf_mapping_remains_distinct_from_plain_pla(self):
        preset = 'Generic PLA-CF @BBL X2D 0.4 nozzle'
        spool = self.pilot.create_spool(self.spool_payload(
            request_id='pla-cf-create-0001', name='CF software test',
            material='PLA-CF', preset_name=preset, test_record=True,
        ))
        self.assertEqual(spool['material'], 'PLA-CF')
        self.assertEqual(spool['preset_name'], preset)
        for mismatch in ({'material': 'PLA'}, {'diameter_mm': 2.85},
                         {'preset_name': 'Bambu PLA Basic @BBL X2D 0.4 nozzle'}):
            with self.subTest(mismatch=mismatch), self.assertRaises(server.Problem):
                self.pilot.update_spool(spool['id'], self.editable(spool, **mismatch))
        self.assertEqual(self.find(spool['id'])['revision'], spool['revision'])

    def test_revision_and_boolean_types_are_strict(self):
        with self.assertRaises(server.Problem):
            self.pilot.create_spool(self.spool_payload(request_id="bool-case-0001", test_record="false"))
        original = self.find("demo-pla-001")
        bad_revision = self.editable(original, revision=True, name="No change")
        with self.assertRaises(server.Problem):
            self.pilot.update_spool(original["id"], bad_revision)
        self.assertNotEqual(self.find(original["id"])["name"], "No change")

    def test_prepare_requires_current_revision_and_job_keeps_spool_snapshot(self):
        spool = self.find("demo-pla-001")
        with mock.patch("server.inspect_project", return_value={
            "sha256": "project-hash", "supported_native_project": True,
            "filament_slots": [{"slot": 0}],
        }), mock.patch("server.prepare_project", side_effect=self._prepare):
            self.pilot.register("sample.3mf", b"source", "x2d")
            project = self.pilot.state()["targets"][0]["project"]
            payload = {
                "request_id": "prepare-spool-0001", "spool_id": spool["id"],
                "spool_revision": spool["revision"], "target_id": "x2d", "slot": 0,
                "project_id": project["id"], "project_sha256": project["sha256"],
            }
            job = self.pilot.prepare(payload)
            self.assertEqual(job["spool_snapshot"]["name"], spool["name"])
            edited = self.editable(spool, name="Later name")
            self.pilot.update_spool(spool["id"], edited)
            historical = self.pilot.job(job["id"])
            self.assertEqual(historical["spool_snapshot"]["name"], spool["name"])

            # The exact earlier request remains idempotent even after the
            # current spool changes; its saved copy keeps the original snapshot.
            self.assertEqual(self.pilot.prepare(payload), job)

            stale_payload = dict(payload, request_id="prepare-spool-0002")
            with self.assertRaises(server.Problem) as caught:
                self.pilot.prepare(stale_payload)
            self.assertEqual(caught.exception.status, 409)

            archived = self.find(spool["id"])
            self.pilot.archive_spool(archived["id"], {
                "revision": archived["revision"], "archived": True,
            })
            archived_payload = dict(payload, request_id="prepare-archived-001",
                                    spool_revision=archived["revision"] + 1)
            with self.assertRaises(server.Problem) as caught:
                self.pilot.prepare(archived_payload)
            self.assertEqual(caught.exception.status, 409)

            unmapped = self.pilot.create_spool(self.spool_payload(
                request_id="create-unmapped-001", name="Unmapped PLA", preset_name=None,
            ))
            unmapped_payload = dict(payload, request_id="prepare-unmapped-001",
                                    spool_id=unmapped["id"], spool_revision=unmapped["revision"])
            with self.assertRaises(server.Problem) as caught:
                self.pilot.prepare(unmapped_payload)
            self.assertEqual(caught.exception.status, 409)

    @staticmethod
    def _prepare(source, destination, preset, color, slot=0, expected_sha256=None):
        Path(destination).write_bytes(b"prepared-copy")
        return {"status": "prepared"}


if __name__ == "__main__":
    unittest.main()
