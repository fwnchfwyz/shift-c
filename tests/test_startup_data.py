"""Checks for the programs loaded when Shift+C starts (Section 5: about 5 to 10 sample programs)."""

import unittest

from tracker import SlotTracker
from sample_data import STARTING_PROGRAMS, load_starting_programs
from main import ShiftCApp


class TestStartingPrograms(unittest.TestCase):
    def setUp(self):
        self.t = SlotTracker()
        load_starting_programs(self.t)

    def test_count_is_within_the_scope(self):
        self.assertTrue(5 <= self.t.count <= 10)
        self.assertEqual(self.t.count, len(STARTING_PROGRAMS))

    def test_the_five_programs_named_in_the_proposal(self):
        for code in ("BSCPE", "BSIT", "BSCS", "BSECE", "BSEE"):
            self.assertTrue(self.t.find_program(code).ok, code)

    def test_status_of_each_program(self):
        expected = {"BSCPE": (8, "Open"), "BSIT": (3, "Few Slots"), "BSCS": (0, "Full"),
                    "BSECE": (5, "Few Slots"), "BSEE": (6, "Open")}
        for code, (remaining, status) in expected.items():
            r = self.t.find_program(code).value
            self.assertEqual((r.remaining_slots, r.status), (remaining, status), code)

    def test_available_view_hides_only_the_full_program(self):
        items, best = self.t.list_programs(available_only=True).value
        self.assertEqual([r.program_code for r in items], ["BSCPE", "BSIT", "BSECE", "BSEE"])
        self.assertEqual(best.program_code, "BSCPE")

    def test_hash_table_matches_tc12_on_bucket_5(self):
        view = self.t.view_hash_table()
        self.assertIn("Bucket 5: [BSIT -> 1, BSCS -> 2]", view)
        self.assertIn("Load factor: 5 records / 7 buckets = 0.71", view)

    def test_tc04_on_the_starting_data(self):
        r1 = self.t.add_program("BSEE", "BS Electrical Engineering", 25, 30)   # S-6
        r2 = self.t.add_program("BSIE", "BS Industrial Engineering", "forty", 5)  # S-8
        self.assertEqual(r1.message, "Invalid slot values")
        self.assertEqual(r2.message, "Slots must be whole numbers")
        self.assertEqual(self.t.find_program("BSEE").value.slots_taken, 19)    # the existing record is unchanged
        self.assertFalse(self.t.find_program("BSIE").ok)
        self.assertEqual(self.t.count, 5)

    def test_tc02_duplicate_on_the_starting_data(self):
        r = self.t.add_program("BSCPE", "BS Computer Engineering", 40, 10)     # S-5
        self.assertEqual(r.message, "Duplicate program code")
        self.assertEqual(self.t.count, 5)

    def test_app_starts_with_the_starting_programs(self):
        app = ShiftCApp(input_fn=lambda prompt="": "0", output_fn=lambda *a: None)
        self.assertEqual(app.tracker.count, 5)


if __name__ == "__main__":
    unittest.main()
