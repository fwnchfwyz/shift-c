"""Week 14 checks: hash function, bucket lists, add / search / update / remove, and sample accounts.

Expected values come from the proposal (Sections 7, 12, 12.1, and 13).
Run from the project folder with:  python -m unittest -v
"""

import unittest

from hash_table import HashTable, hash_index
from models import classify
from tracker import SlotTracker
from accounts import AccountBook
from sample_data import load_sample_programs, load_sample_accounts


class TestHashIndex(unittest.TestCase):
    def test_program_codes(self):
        expected = {"BSCPE": 1, "BSIT": 5, "BSCS": 5, "BSECE": 4, "BSEE": 0}
        for code, bucket in expected.items():
            self.assertEqual(hash_index(code), bucket, code)

    def test_account_ids(self):
        expected = {"251010123": 6, "2026-9999": 6, "STAFF-01": 3}
        for user_id, bucket in expected.items():
            self.assertEqual(hash_index(user_id), bucket, user_id)


class TestClassify(unittest.TestCase):
    def test_status_rules(self):
        self.assertEqual(classify(0), "Full")
        self.assertEqual(classify(1), "Few Slots")
        self.assertEqual(classify(5), "Few Slots")
        self.assertEqual(classify(6), "Open")
        self.assertEqual(classify(40), "Open")


class TestHashTable(unittest.TestCase):
    def test_collision_keeps_both_in_bucket_5(self):
        h = HashTable()
        h.insert("BSIT", 1)
        h.insert("BSCS", 2)
        self.assertEqual([e.code for e in h.table[5]], ["BSIT", "BSCS"])

    def test_search_counts_probes(self):
        h = HashTable()
        h.insert("BSIT", 1)
        h.insert("BSCS", 2)
        self.assertEqual(h.search("BSIT"), 1)
        self.assertEqual(h.last_probes, 1)
        self.assertEqual(h.search("BSCS"), 2)
        self.assertEqual(h.last_probes, 2)
        self.assertEqual(h.search("XYZ"), -1)

    def test_delete_keeps_others(self):
        h = HashTable()
        h.insert("BSIT", 1)
        h.insert("BSCS", 2)
        self.assertTrue(h.delete("BSCS"))
        self.assertEqual(h.search("BSIT"), 1)
        self.assertEqual(h.search("BSCS"), -1)
        self.assertFalse(h.delete("BSCS"))

    def test_load_factor(self):
        h = HashTable()
        h.insert("BSIT", 0)
        h.insert("BSCS", 1)
        self.assertAlmostEqual(h.load_factor(), 2 / 7)


class TestAddProgram(unittest.TestCase):
    def setUp(self):
        self.t = SlotTracker()

    def test_tc01_valid(self):                                   # TC-01 (S-1)
        r = self.t.add_program("BSCPE", "BS Computer Engineering", 40, 32)
        self.assertTrue(r.ok)
        self.assertEqual(r.value.remaining_slots, 8)
        self.assertEqual(r.value.status, "Open")
        self.assertEqual(self.t.count, 1)

    def test_tc02_duplicate(self):                               # TC-02 (S-5)
        self.t.add_program("BSCPE", "BS Computer Engineering", 40, 32)
        r = self.t.add_program("BSCPE", "BS Computer Engineering", 40, 10)
        self.assertFalse(r.ok)
        self.assertEqual(r.message, "Duplicate program code")
        self.assertEqual(self.t.count, 1)
        self.assertEqual(self.t.global_array[0].slots_taken, 32)

    def test_tc03_blank_code(self):                              # TC-03 (S-7)
        r = self.t.add_program("", "BS Civil Engineering", 20, 5)
        self.assertEqual(r.message, "Required field missing")
        self.assertEqual(self.t.count, 0)

    def test_tc04_invalid(self):                                 # TC-04 (S-6, S-8)
        r1 = self.t.add_program("BSEE", "BS Electrical Engineering", 25, 30)
        r2 = self.t.add_program("BSIE", "BS Industrial Engineering", "forty", 5)
        self.assertEqual(r1.message, "Invalid slot values")
        self.assertEqual(r2.message, "Slots must be whole numbers")
        self.assertEqual(self.t.count, 0)

    def test_lowercase_code_is_uppercased(self):
        self.t.add_program("bscpe", "BS Computer Engineering", 40, 32)
        self.assertTrue(self.t.find_program("BSCPE").ok)


class TestUpdateSearchRemove(unittest.TestCase):
    def setUp(self):
        self.t = SlotTracker()
        self.t.add_program("BSCPE", "BS Computer Engineering", 40, 32)
        self.t.add_program("BSIT", "BS Information Technology", 50, 47)
        self.t.add_program("BSCS", "BS Computer Science", 30, 28)

    def test_trace_steps(self):                                  # steps 3 to 6 of the trace
        self.assertEqual(self.t.global_array[2].remaining_slots, 2)
        r = self.t.update_slots_taken("BSCS", 30)
        self.assertEqual(self.t.last_probes, 2)                  # BSIT (no match), then BSCS
        self.assertEqual((r.value.remaining_slots, r.value.status), (0, "Full"))
        r = self.t.find_program("BSIT")
        self.assertEqual(self.t.last_probes, 1)
        self.assertEqual((r.value.slots_taken, r.value.remaining_slots, r.value.status), (47, 3, "Few Slots"))

    def test_tc05_boundary(self):                                # TC-05
        r = self.t.update_slots_taken("BSCS", 30)
        self.assertEqual((r.value.remaining_slots, r.value.status), (0, "Full"))

    def test_tc06_out_of_range(self):                            # TC-06
        for bad in (51, -1):
            r = self.t.update_slots_taken("BSIT", bad)
            self.assertEqual(r.message, "Slots taken out of range")
        self.assertEqual(self.t.find_program("BSIT").value.slots_taken, 47)

    def test_tc07_search(self):                                  # TC-07
        self.assertTrue(self.t.find_program("BSIT").ok)
        self.assertEqual(self.t.find_program("XYZ").message, "Program not found")

    def test_tc08_remove_keeps_bucket_intact(self):              # TC-08
        self.assertTrue(self.t.remove_program("BSCS").ok)
        self.assertTrue(self.t.find_program("BSIT").ok)
        self.assertEqual(self.t.find_program("BSCS").message, "Program not found")
        self.assertIsNone(self.t.global_array[2])               # empty position, indexes stay valid
        self.assertEqual(self.t.count, 2)


class TestSampleData(unittest.TestCase):
    def test_samples_s1_to_s8(self):
        t = SlotTracker()
        results = dict(load_sample_programs(t))
        for ok_id in ("S-1", "S-2", "S-3", "S-4"):
            self.assertTrue(results[ok_id].ok, ok_id)
        for bad_id in ("S-5", "S-6", "S-7", "S-8"):
            self.assertFalse(results[bad_id].ok, bad_id)
        self.assertEqual(t.find_program("BSECE").value.status, "Few Slots")     # remaining 5
        self.assertEqual(t.find_program("BSCS").value.status, "Full")           # remaining 0


class TestAccounts(unittest.TestCase):
    def setUp(self):
        self.book = AccountBook()
        load_sample_accounts(self.book)

    def test_lookup(self):
        a = self.book.find_account("251010123")
        self.assertEqual((a.user_name, a.role), ("Sample Student A", "Student"))
        self.assertEqual(self.book.find_account("STAFF-01").role, "Staff")

    def test_unknown_id_same_bucket(self):
        self.assertIsNone(self.book.find_account("2026-9999"))   # hashes to bucket 6 like 251010123
        self.assertEqual(self.book.last_probes, 1)
        self.assertIsNone(self.book.find_account(""))

    def test_duplicate_and_bad_role(self):
        self.assertFalse(self.book.add_account("STAFF-01", "Other", "Staff", "x").ok)
        self.assertFalse(self.book.add_account("NEW-01", "New", "Admin", "x").ok)


if __name__ == "__main__":
    unittest.main()
