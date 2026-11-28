"""Week 15 checks: list and filter (TC-09 to TC-11), hash table view (TC-12), log in and role access (TC-13 to TC-17).

Run from the project folder with:  python -m unittest -v
"""

import unittest

from tracker import SlotTracker
from accounts import AccountBook
from access import open_menu, is_allowed, STAFF_MENU, STUDENT_MENU
from sample_data import load_sample_accounts
from main import ShiftCApp


def tracker_with(*programs):
    t = SlotTracker()
    for code, name, total, taken in programs:
        t.add_program(code, name, total, taken)
    return t


class TestListPrograms(unittest.TestCase):
    def test_tc09_list_all_in_order_of_entry(self):                       # TC-09
        t = tracker_with(("BSCPE", "BS Computer Engineering", 40, 32),
                         ("BSIT", "BS Information Technology", 50, 47),
                         ("BSCS", "BS Computer Science", 30, 30),
                         ("BSECE", "BS Electronics Engineering", 35, 30))
        items, best = t.list_programs().value
        self.assertEqual([r.program_code for r in items], ["BSCPE", "BSIT", "BSCS", "BSECE"])
        self.assertEqual([r.remaining_slots for r in items], [8, 3, 0, 5])
        self.assertEqual([r.status for r in items], ["Open", "Few Slots", "Full", "Few Slots"])

    def test_tc10_empty(self):                                            # TC-10
        r = SlotTracker().list_programs()
        self.assertTrue(r.ok)
        self.assertIsNone(r.value)
        self.assertEqual(r.message, "No programs to display")

    def test_tc11_available_view_and_most_remaining(self):               # TC-11
        t = tracker_with(("BSCPE", "BS Computer Engineering", 40, 32),    # 8 remaining
                         ("BSECE", "BS Electronics Engineering", 35, 30), # 5 remaining
                         ("BSIT", "BS Information Technology", 50, 47),   # 3 remaining
                         ("BSCS", "BS Computer Science", 30, 30),         # 0 remaining (Full)
                         ("BSEE", "BS Electrical Engineering", 25, 19))   # 6 remaining
        items, best = t.list_programs(available_only=True).value
        codes = [r.program_code for r in items]
        self.assertNotIn("BSCS", codes)
        status = {r.program_code: r.status for r in items}
        self.assertEqual(status["BSECE"], "Few Slots")
        self.assertEqual(status["BSIT"], "Few Slots")
        self.assertEqual(status["BSEE"], "Open")
        self.assertEqual(best.program_code, "BSCPE")

    def test_tie_keeps_the_earlier_program(self):
        t = tracker_with(("AAA", "First", 20, 10), ("BBB", "Second", 30, 20))   # both 10 remaining
        items, best = t.list_programs().value
        self.assertEqual(best.program_code, "AAA")

    def test_removed_programs_are_skipped(self):
        t = tracker_with(("BSCPE", "BS Computer Engineering", 40, 32), ("BSIT", "BS Information Technology", 50, 47))
        t.remove_program("BSCPE")
        items, best = t.list_programs().value
        self.assertEqual([r.program_code for r in items], ["BSIT"])
        self.assertEqual(best.program_code, "BSIT")

    def test_all_full_available_view_is_empty(self):
        t = tracker_with(("BSCS", "BS Computer Science", 30, 30))
        self.assertEqual(t.list_programs(available_only=True).message, "No programs to display")


class TestHashTableView(unittest.TestCase):
    def test_tc12_view(self):                                             # TC-12
        t = tracker_with(("BSIT", "BS Information Technology", 50, 47), ("BSCS", "BS Computer Science", 30, 28))
        t.find_program("BSIT")
        view = t.view_hash_table()
        self.assertIn("Bucket 5: [BSIT -> 0, BSCS -> 1]", view)
        self.assertIn("Load factor: 2 records / 7 buckets = 0.29", view)
        self.assertIn("Entries examined by the last search: 1", view)


class TestLoginAndRoles(unittest.TestCase):
    def setUp(self):
        self.book = AccountBook()
        load_sample_accounts(self.book)

    def test_tc13_student_login(self):                                    # TC-13
        r = self.book.log_in("251010123", "pass2026")
        self.assertTrue(r.ok)
        self.assertEqual((r.value.user_name, r.value.user_id, r.value.role), ("Sample Student A", "251010123", "Student"))
        self.assertEqual(open_menu(r.value), ["Search", "List"])

    def test_tc14_staff_login(self):                                      # TC-14
        r = self.book.log_in("staff-01", "staff2026")                     # lowercase ID is accepted
        self.assertTrue(r.ok)
        self.assertEqual(r.value.role, "Staff")
        self.assertEqual(open_menu(r.value), ["Add", "Update", "Remove", "Search", "List", "View hash table"])

    def test_tc15_wrong_password(self):                                   # TC-15
        r = self.book.log_in("251010123", "abc123")
        self.assertFalse(r.ok)
        self.assertEqual(r.message, "Invalid user ID or password")

    def test_tc16_unknown_and_blank_id(self):                             # TC-16
        r = self.book.log_in("251010213", "pass2026")
        self.assertEqual(r.message, "Invalid user ID or password")
        self.assertEqual(self.book.last_probes, 1)                        # same bucket (6) as 251010123
        r = self.book.log_in("", "pass2026")
        self.assertEqual(r.message, "User ID and password required")
        r = self.book.log_in("251010123", "")
        self.assertEqual(r.message, "User ID and password required")

    def test_tc17_role_access_rules(self):                                # TC-17
        for action in ("Add", "Update", "Remove", "View hash table"):
            self.assertFalse(is_allowed("Student", action), action)
        for action in STUDENT_MENU:
            self.assertTrue(is_allowed("Student", action), action)
        for action in STAFF_MENU:
            self.assertTrue(is_allowed("Staff", action), action)


def make_app(inputs):
    it = iter(inputs)
    out = []
    app = ShiftCApp(input_fn=lambda prompt="": next(it),
                    output_fn=lambda *a: out.append(" ".join(str(x) for x in a)))
    return app, out


class TestMenuSessions(unittest.TestCase):
    def test_student_lists_available_programs(self):
        app, out = make_app(["251010123", "pass2026", "2", "2", "3", "0"])   # List, available only, log out, exit
        app.run()
        text = "\n".join(out)
        self.assertIn("Welcome, Sample Student A (251010123)", text)
        self.assertIn("Role: Student", text)
        self.assertIn("Most remaining slots: BSCPE (8)", text)
        self.assertFalse(any(line.startswith("BSCS") for line in out))      # Full program is hidden
        self.assertIn("Goodbye.", text)

    def test_login_retry_after_wrong_password(self):
        app, out = make_app(["251010123", "bad", "251010123", "pass2026", "3", "0"])
        app.run()
        self.assertIn("Login error: Invalid user ID or password", out)
        self.assertIn("Please try again.", out)
        self.assertIn("Welcome, Sample Student A (251010123)", "\n".join(out))

    def test_staff_adds_a_program(self):
        app, out = make_app(["STAFF-01", "staff2026", "1", "BSME", "BS Mechanical Engineering", "30", "24", "7", "0"])
        app.run()
        r = app.tracker.find_program("BSME")
        self.assertTrue(r.ok)
        self.assertEqual((r.value.remaining_slots, r.value.status), (6, "Open"))

    def test_staff_bad_input_is_rejected(self):
        app, out = make_app(["STAFF-01", "staff2026", "1", "BSIE", "BS Industrial Engineering", "forty", "5", "7", "0"])
        app.run()
        self.assertIn("Error: Slots must be whole numbers", out)
        self.assertFalse(app.tracker.find_program("BSIE").ok)

    def test_student_cannot_use_staff_functions(self):
        app, out = make_app(["251010123", "pass2026", "5", "3", "0"])        # option 5 does not exist for a student
        app.run()
        self.assertIn("Invalid choice", out)
        before = app.tracker.count
        self.assertFalse(app.do_action("Student", "Add"))
        self.assertEqual(app.tracker.count, before)
        self.assertIn("Access denied for the Student role", out)


if __name__ == "__main__":
    unittest.main()
