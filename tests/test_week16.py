"""Week 16 checks: the 17-test-case runner, the complexity experiments, and the review corrections."""

import random
import unittest

import complexity_check as cc
import test_plan
from accounts import AccountBook
from main import ShiftCApp, to_int
from tracker import SlotTracker


class TestTestPlanRunner(unittest.TestCase):
    def test_all_17_test_cases_pass(self):
        rows = test_plan.run_all()
        self.assertEqual(len(rows), 17)
        failed = [r[0] for r in rows if not r[6]]
        self.assertEqual(failed, [], "failed test cases: %s" % failed)

    def test_ids_are_in_order(self):
        self.assertEqual([r[0] for r in test_plan.run_all()], ["TC-%02d" % i for i in range(1, 18)])


class TestComplexity(unittest.TestCase):
    def test_worst_case_needs_n_probes(self):
        for n in (5, 50):
            r = cc.worst_case(n, random.Random(1))
            self.assertEqual(r["probes_last"], n)
            self.assertAlmostEqual(r["avg"], (n + 1) / 2)

    def test_listing_reads_every_position_once(self):
        for n in (5, 100, 1000):
            self.assertEqual(cc.listing_reads(n, random.Random(1)), n)

    def test_small_data_needs_few_probes(self):
        for n in (5, 10):
            r = cc.probe_experiment(n, cc.M, random.Random(2026))
            self.assertLessEqual(r["avg_found"], 2.5)
            self.assertLessEqual(r["max_found"], 4)

    def test_fixed_buckets_grow_with_n(self):
        small = cc.probe_experiment(50, cc.M, random.Random(2026))["avg_found"]
        large = cc.probe_experiment(500, cc.M, random.Random(2026))["avg_found"]
        self.assertGreater(large, 5 * small)                  # about n/14 probes: grows with n when buckets stay at 7

    def test_found_search_matches_theory_roughly(self):
        r = cc.probe_experiment(500, cc.M, random.Random(2026))
        self.assertAlmostEqual(r["avg_found"], 1 + r["load"] / 2, delta=0.15 * (1 + r["load"] / 2))


class TestCorrections(unittest.TestCase):
    def test_to_int_accepts_only_whole_numbers(self):
        self.assertEqual(to_int("12"), 12)
        self.assertEqual(to_int("  7 "), 7)
        self.assertEqual(to_int("-1"), -1)
        self.assertEqual(to_int("0"), 0)
        for bad in ("1_0", "5.0", "+5", "forty", "", " ", "-", "--3", "\u0663"):
            self.assertEqual(to_int(bad), bad, repr(bad))      # returned unchanged, so the system rejects it

    def test_underscore_number_is_rejected_by_the_menu(self):
        inputs = iter(["STAFF-01", "staff2026", "1", "BSME", "BS Mechanical Engineering", "1_0", "5", "7", "0"])
        out = []
        app = ShiftCApp(input_fn=lambda prompt="": next(inputs), output_fn=lambda *a: out.append(" ".join(map(str, a))))
        app.run()
        self.assertIn("Error: Slots must be whole numbers", out)
        self.assertFalse(app.tracker.find_program("BSME").ok)

    def test_non_text_input_does_not_crash(self):
        t = SlotTracker()
        self.assertEqual(t.add_program(123, "Name", 10, 1).message, "Required field missing")
        self.assertEqual(t.add_program("ABC", None, 10, 1).message, "Required field missing")
        self.assertEqual(t.find_program(None).message, "Program code required")
        self.assertEqual(t.update_slots_taken(None, 5).message, "Program code required")
        self.assertEqual(t.remove_program(7).message, "Program code required")
        book = AccountBook()
        self.assertEqual(book.log_in(None, None).message, "User ID and password required")
        self.assertIsNone(book.find_account(None))

    def test_list_submenu_rejects_an_invalid_choice(self):
        inputs = iter(["STAFF-01", "staff2026", "5", "3", "7", "0"])
        out = []
        app = ShiftCApp(input_fn=lambda prompt="": next(inputs), output_fn=lambda *a: out.append(" ".join(map(str, a))))
        app.run()
        self.assertIn("Invalid choice", out)
        self.assertFalse(any(line.startswith("Most remaining slots") for line in out))


if __name__ == "__main__":
    unittest.main()
