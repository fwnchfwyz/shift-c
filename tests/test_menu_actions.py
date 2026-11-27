"""Every Staff menu option runs the right action (menu numbers: 1 Add, 2 Update, 3 Remove, 4 Search,
5 List, 6 View hash table, 7 Log out)."""

import unittest

from main import ShiftCApp


def run_staff(*menu_inputs):
    """Log in as staff, type the menu inputs, log out, and exit. Returns the app and its output lines."""
    inputs = iter(["STAFF-01", "staff2026"] + list(menu_inputs) + ["7", "0"])
    out = []
    app = ShiftCApp(input_fn=lambda prompt="": next(inputs),
                    output_fn=lambda *a: out.append(" ".join(str(x) for x in a)))
    app.run()
    return app, out


class TestStaffMenuActions(unittest.TestCase):
    def test_update(self):
        app, out = run_staff("2", "BSIT", "50")
        record = app.tracker.find_program("BSIT").value
        self.assertEqual((record.slots_taken, record.remaining_slots, record.status), (50, 0, "Full"))
        self.assertIn("Program updated.", out)

    def test_remove(self):
        app, out = run_staff("3", "BSEE")
        self.assertIn("Program removed.", out)
        self.assertFalse(app.tracker.find_program("BSEE").ok)
        self.assertEqual(app.tracker.count, 4)

    def test_search(self):
        app, out = run_staff("4", "BSCPE")
        self.assertIn("Program found.", out)
        self.assertTrue(any(line.startswith("BSCPE") for line in out))

    def test_search_not_found(self):
        app, out = run_staff("4", "XYZ")
        self.assertIn("Error: Program not found", out)

    def test_list_all_and_most_remaining(self):
        app, out = run_staff("5", "1")
        self.assertTrue(any(line.startswith("BSCS") for line in out))          # all programs, including Full
        self.assertIn("Most remaining slots: BSCPE (8)", out)

    def test_view_hash_table(self):
        app, out = run_staff("6")
        self.assertIn("Bucket 5: [BSIT -> 1, BSCS -> 2]", out)
        self.assertIn("Load factor: 5 records / 7 buckets = 0.71", out)

    def test_update_error_is_shown(self):
        app, out = run_staff("2", "BSIT", "51")
        self.assertIn("Error: Slots taken out of range", out)
        self.assertEqual(app.tracker.find_program("BSIT").value.slots_taken, 47)


if __name__ == "__main__":
    unittest.main()
