import copy
from datetime import datetime, time, timedelta
from pathlib import Path
import tempfile
import unittest

import network_journey as nj


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.now = datetime(2027, 1, 4, 12, tzinfo=nj.DHAKA)

    def record(self, identity="lab-1", ready=True):
        folder = self.root / identity
        folder.mkdir()
        # Synthetic fixtures are only test data, never delivered as lab evidence.
        (folder / "test-output.txt").write_text("synthetic unit-test observation", encoding="utf-8")
        data = copy.deepcopy(nj.TEMPLATE)
        data.update(id=identity, title="Synthetic unit test", environment="test fixture", date="2027-01-03", what_done=["Recorded a synthetic test"], lesson="Test fixture only", next_step="Run a real lab", evidence=["test-output.txt"], verified_by_learner=ready, ready_to_publish=ready)
        data["tests"] = [{"command": "synthetic-command", "expected": "fixture", "observed": "fixture", "passed": True}]
        path = folder / "record.json"
        nj.write_json(path, data)
        return path, data

    def bundle(self, identity="lab-1", ready=True):
        path, _ = self.record(identity, ready)
        output = path.parent / "prepared"
        nj.build(path, output, self.now)
        return output

    def test_ready_requires_real_nonempty_files_and_observed_results(self):
        path, data = self.record()
        for evidence in ([], ["missing.png"]):
            data["evidence"] = evidence
            nj.write_json(path, data)
            with self.assertRaises(nj.JourneyError):
                nj.build(path, path.parent / "prepared", self.now)
        data["evidence"] = ["test-output.txt"]
        data["tests"][0]["observed"] = ""
        nj.write_json(path, data)
        with self.assertRaises(nj.JourneyError):
            nj.build(path, path.parent / "prepared", self.now)
        data["tests"][0]["observed"] = "fixture"
        (path.parent / "test-output.txt").write_bytes(b"")
        nj.write_json(path, data)
        with self.assertRaises(nj.JourneyError):
            nj.build(path, path.parent / "prepared", self.now)

    def test_unverified_draft_is_labelled_and_skipped(self):
        bundle = self.bundle(ready=False)
        self.assertIn("DRAFT", (bundle / "linkedin-draft.txt").read_text(encoding="utf-8"))
        queue = nj.plan([bundle], "2027-01-04", self.root / "queue.json", now=self.now)
        self.assertEqual([], queue["items"])

    def test_unverified_or_future_record_cannot_be_ready(self):
        path, data = self.record()
        for change in ({"verified_by_learner": False}, {"date": "2027-01-05"}):
            invalid = dict(data, **change)
            nj.write_json(path, invalid)
            with self.assertRaises(nj.JourneyError):
                nj.build(path, path.parent / "prepared", self.now)

    def test_ready_length_limit_is_checked_before_artifact_writes(self):
        path, data = self.record()
        base = path.parent / "base"
        nj.build(path, base, self.now)
        length = len((base / "linkedin-draft.txt").read_text(encoding="utf-8"))
        data["lesson"] += "x" * (3000 - length)
        nj.write_json(path, data)
        boundary = path.parent / "boundary"
        nj.build(path, boundary, self.now)
        self.assertEqual(3000, len((boundary / "linkedin-draft.txt").read_text(encoding="utf-8")))
        data["lesson"] += "x"
        nj.write_json(path, data)
        rejected = path.parent / "must-not-be-created"
        with self.assertRaisesRegex(nj.JourneyError, "3001 characters.*3000.*Shorten"):
            nj.build(path, rejected, self.now)
        self.assertFalse(rejected.exists())

    def test_oversized_draft_warns_and_stays_unready(self):
        path, data = self.record(ready=False)
        data["lesson"] = "x" * 3001
        nj.write_json(path, data)
        output = path.parent / "prepared"
        result = nj.build(path, output, self.now)
        self.assertEqual("draft", result["status"])
        self.assertTrue(result["warnings"])
        self.assertIn("LENGTH WARNING", (output / "linkedin-draft.txt").read_text(encoding="utf-8"))

    def test_existing_file_cannot_be_used_as_output_folder(self):
        path, _ = self.record()
        output = path.parent / "keep-this.txt"
        output.write_text("Keep the original contents.", encoding="utf-8")
        with self.assertRaisesRegex(nj.JourneyError, "Output path is a file.*folder"):
            nj.build(path, output, self.now)
        self.assertEqual("Keep the original contents.", output.read_text(encoding="utf-8"))

    def test_source_evidence_or_generated_text_edit_invalidates_bundle(self):
        for identity, target in (("source", "record.json"), ("evidence", "test-output.txt"), ("artifact", "prepared/linkedin-draft.txt")):
            bundle = self.bundle(identity)
            path = bundle.parent / target
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaises(nj.JourneyError):
                nj.validate_bundle(bundle, self.now)

    def test_past_start_rejected_and_completion_day_not_scheduled(self):
        bundle = self.bundle()
        with self.assertRaises(nj.JourneyError):
            nj.plan([bundle], "2027-01-03", self.root / "queue.json", now=self.now)
        now = datetime(2027, 1, 3, 23, tzinfo=nj.DHAKA)
        queue = nj.plan([bundle], "2027-01-03", self.root / "queue.json", seed=2, now=now)
        slot = datetime.fromisoformat(queue["items"][0]["scheduled_at"])
        self.assertGreater(slot, now)
        self.assertGreater(slot.date().isoformat(), "2027-01-03")

    def test_schedule_cap_gap_and_repeat_are_persistent(self):
        bundles = [self.bundle(f"lab-{i:02d}") for i in range(12)]
        path = self.root / "queue.json"
        queue = nj.plan(bundles, "2027-01-04", path, seed=15, now=self.now)
        before = path.read_bytes()
        slots = [datetime.fromisoformat(x["scheduled_at"]) for x in queue["items"]]
        self.assertEqual(12, len(slots))
        self.assertTrue(all(b - a >= timedelta(hours=48) for a, b in zip(slots, slots[1:])))
        for slot in slots:
            self.assertGreater(slot, self.now)
            self.assertEqual(timedelta(hours=6), slot.utcoffset())
            self.assertTrue(time(19) <= slot.time() <= time(21))
            self.assertLessEqual(sum(s.isocalendar()[:2] == slot.isocalendar()[:2] for s in slots), 2)
        self.assertGreater(len({s.strftime("%H:%M") for s in slots}), 1)
        nj.plan(bundles, "2027-01-05", path, seed=999, now=self.now)
        self.assertEqual(before, path.read_bytes())
        source = bundles[0].parent / "test-output.txt"
        source.write_text("changed", encoding="utf-8")
        with self.assertRaises(nj.JourneyError):
            nj.plan(bundles, "2027-01-04", path, now=self.now)


if __name__ == "__main__":
    unittest.main()
