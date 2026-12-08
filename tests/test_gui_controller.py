import unittest

from gui_controller import GuiController


class GuiControllerTests(unittest.TestCase):
    def setUp(self):
        self.ctl = GuiController()
        self.staff = self.ctl.log_in("STAFF-01", "staff2026").value
        self.student = self.ctl.log_in("251010123", "pass2026").value

    def test_login_ok_and_wrong_password(self):
        self.assertEqual(self.staff.role, "Staff")
        self.assertEqual(self.student.role, "Student")
        bad = self.ctl.log_in("STAFF-01", "abc123")
        self.assertFalse(bad.ok)
        self.assertEqual(bad.message, "Invalid user ID or password")

    def test_register_creates_student_only(self):
        result = self.ctl.register("202600002", "New Student", "mypass", "mypass")
        self.assertTrue(result.ok)
        self.assertEqual(result.value.role, "Student")
        logged = self.ctl.log_in("202600002", "mypass")
        self.assertTrue(logged.ok)
        self.assertEqual(self.ctl.actions_for(logged.value), ["Search", "List"])

    def test_register_student_id_rule(self):
        bad = "Student ID must be exactly 9 digits and cannot start with 0"
        for sid in ("12345678", "1234567890", "012345678", "12345678a", "1234-5678", "12345 678",
                    "\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669", "2026-0001"):
            self.assertEqual(self.ctl.register(sid, "A", "x1", "x1").message, bad, sid)
           
        self.assertTrue(self.ctl.register("999999999", "A", "x1", "x1").ok)

    def test_register_other_errors(self):
        self.assertEqual(self.ctl.register("202600003", "A", "x1", "x2").message, "Passwords do not match")
        self.assertEqual(self.ctl.register("", "A", "x1", "x1").message, "Required field missing")
        self.assertEqual(self.ctl.register("202600003", "", "x1", "x1").message, "Required field missing")
        self.assertEqual(self.ctl.register("202600003", "A", "", "").message, "Required field missing")

    def test_register_each_id_only_once(self):
        self.assertTrue(self.ctl.register("202600004", "A", "x1", "x1").ok)
        self.assertEqual(self.ctl.register("202600004", "B", "y2", "y2").message, "Duplicate user ID")
   

    def test_menus_by_role(self):
        self.assertEqual(self.ctl.actions_for(self.staff),
                         ["Add", "Update", "Remove", "Search", "List", "View hash table"])
        self.assertEqual(self.ctl.actions_for(self.student), ["Search", "List"])

    def test_add_typed_text_and_errors(self):
        self.assertTrue(self.ctl.add(self.staff, "bsie", "BS Industrial Engineering", "30", "10").ok)
        self.assertEqual(self.ctl.add(self.staff, "BSIE", "x", "30", "10").message, "Duplicate program code")
        self.assertEqual(self.ctl.add(self.staff, "", "x", "30", "10").message, "Required field missing")
        self.assertEqual(self.ctl.add(self.staff, "NEW", "x", "forty", "10").message,
                         "Slots must be whole numbers")
        self.assertEqual(self.ctl.add(self.staff, "NEW", "x", "25", "30").message, "Invalid slot values")

    def test_update_and_remove(self):
        self.assertEqual(self.ctl.update(self.staff, "BSIT", "51").message, "Slots taken out of range")
        self.assertEqual(self.ctl.update(self.staff, "BSIT", "-1").message, "Slots taken out of range")
        result = self.ctl.update(self.staff, "BSIT", "50")
        self.assertEqual(result.value.status, "Full")
        self.assertTrue(self.ctl.remove(self.staff, "BSCS").ok)
        self.assertEqual(self.ctl.search(self.staff, "BSCS").message, "Program not found")
        self.assertTrue(self.ctl.search(self.staff, "BSIT").ok)

    def test_student_cannot_use_staff_actions(self):
        for result in (self.ctl.add(self.student, "ZZ", "x", "10", "1"),
                       self.ctl.update(self.student, "BSIT", "10"),
                       self.ctl.remove(self.student, "BSIT")):
            self.assertFalse(result.ok)
            self.assertEqual(result.message, "Access denied for the Student role")
        self.assertEqual(self.ctl.hash_lines(self.student), ["Access denied for the Student role"])
        self.assertEqual(self.ctl.tracker.count, 5)
        self.assertEqual(self.ctl.tracker.find_program("BSIT").value.slots_taken, 47)

    def test_list_all_available_and_best(self):
        items, best, message = self.ctl.list_view(self.student, False)
        self.assertEqual([r.program_code for r in items], ["BSCPE", "BSIT", "BSCS", "BSECE", "BSEE"])
        self.assertEqual(best.program_code, "BSCPE")
        items, best, message = self.ctl.list_view(self.student, True)
        self.assertNotIn("BSCS", [r.program_code for r in items])

    def test_empty_list_message(self):
        for code in ("BSCPE", "BSIT", "BSCS", "BSECE", "BSEE"):
            self.ctl.remove(self.staff, code)
        items, best, message = self.ctl.list_view(self.staff, False)
        self.assertEqual((items, best, message), ([], None, "No programs to display"))

    def test_hash_lines_for_staff(self):
        lines = self.ctl.hash_lines(self.staff)
        self.assertEqual(len(lines), 9)
        self.assertTrue(lines[7].startswith("Load factor"))


if __name__ == "__main__":
    unittest.main()
