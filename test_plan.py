"""Runs the 17 test cases of the proposal (Section 13) against the real code and records the results.

Run:  python test_plan.py
It prints a result for every test case, writes reports/test_results.csv, and exits with an error code
if any test case fails. Each test case follows the procedure written in the proposal.
"""

import csv
import os
import sys

from tracker import SlotTracker
from accounts import AccountBook
from access import open_menu
from sample_data import load_sample_accounts
from main import ShiftCApp


def tracker_with(*programs):
    t = SlotTracker()
    for code, name, total, taken in programs:
        t.add_program(code, name, total, taken)
    return t


def accounts():
    book = AccountBook()
    load_sample_accounts(book)
    return book


# ---------------------------------------------------------------- test cases
def tc01():
    t = SlotTracker()
    r = t.add_program("BSCPE", "BS Computer Engineering", 40, 32)                      # S-1
    if not r.ok:
        return False, "Error: " + r.message
    rec = r.value
    actual = "Record stored; remaining %d; status %s; record count %d" % (rec.remaining_slots, rec.status, t.count)
    return (rec.remaining_slots, rec.status, t.count) == (8, "Open", 1), actual


def tc02():
    t = tracker_with(("BSCPE", "BS Computer Engineering", 40, 32))
    r = t.add_program("BSCPE", "BS Computer Engineering", 40, 10)                      # S-5
    kept = t.global_array[0].slots_taken
    actual = "%s; record count %d; existing record still has %d taken" % (
        'Error "%s"' % r.message if not r.ok else "Added", t.count, kept)
    return (not r.ok and r.message == "Duplicate program code" and t.count == 1 and kept == 32), actual


def tc03():
    t = SlotTracker()
    r = t.add_program("", "BS Civil Engineering", 20, 5)                               # S-7
    actual = 'Error "%s"; record count %d' % (r.message, t.count)
    return (not r.ok and r.message == "Required field missing" and t.count == 0), actual


def tc04():
    t = SlotTracker()
    r1 = t.add_program("BSEE", "BS Electrical Engineering", 25, 30)                    # S-6
    r2 = t.add_program("BSIE", "BS Industrial Engineering", "forty", 5)                # S-8
    actual = 'BSEE: Error "%s"; BSIE: Error "%s"; record count %d' % (r1.message, r2.message, t.count)
    return (not r1.ok and not r2.ok and t.count == 0 and r1.message == "Invalid slot values"
            and r2.message == "Slots must be whole numbers"), actual


def tc05():
    t = tracker_with(("BSCS", "BS Computer Science", 30, 28))
    r = t.update_slots_taken("BSCS", 30)
    rec = r.value
    actual = "Remaining %d; status %s" % (rec.remaining_slots, rec.status)
    return r.ok and (rec.remaining_slots, rec.status) == (0, "Full"), actual


def tc06():
    t = tracker_with(("BSIT", "BS Information Technology", 50, 47))
    r1 = t.update_slots_taken("BSIT", 51)
    r2 = t.update_slots_taken("BSIT", -1)
    kept = t.find_program("BSIT").value.slots_taken
    actual = 'Both rejected ("%s" and "%s"); BSIT still has %d taken' % (r1.message, r2.message, kept)
    return (not r1.ok and not r2.ok and r1.message == r2.message == "Slots taken out of range" and kept == 47), actual


def tc07():
    t = tracker_with(("BSIT", "BS Information Technology", 50, 47))
    r1 = t.find_program("BSIT")
    r2 = t.find_program("XYZ")
    actual = "BSIT: total %d, taken %d, remaining %d, %s; XYZ: %s" % (
        r1.value.total_slots, r1.value.slots_taken, r1.value.remaining_slots, r1.value.status, r2.message)
    return (r1.ok and r1.value.remaining_slots == 3 and not r2.ok and r2.message == "Program not found"), actual


def tc08():
    t = tracker_with(("BSIT", "BS Information Technology", 50, 47), ("BSCS", "BS Computer Science", 30, 28))
    same_bucket = [e.code for e in t.hash_table.table[5]] == ["BSIT", "BSCS"]
    t.remove_program("BSCS")
    r_it = t.find_program("BSIT")
    r_cs = t.find_program("BSCS")
    listed = [r.program_code for r in t.list_programs().value[0]]
    actual = "Same bucket before removal: %s; after removing BSCS: BSIT %s, BSCS '%s', list = %s" % (
        same_bucket, "found" if r_it.ok else "NOT found", r_cs.message, listed)
    return (same_bucket and r_it.ok and not r_cs.ok and r_cs.message == "Program not found"
            and listed == ["BSIT"]), actual


def tc09():
    t = tracker_with(("BSCPE", "BS Computer Engineering", 40, 32), ("BSIT", "BS Information Technology", 50, 47),
                     ("BSCS", "BS Computer Science", 30, 30), ("BSECE", "BS Electronics Engineering", 35, 30))
    items, best = t.list_programs().value
    got = [(r.program_code, r.remaining_slots, r.status) for r in items]
    expected = [("BSCPE", 8, "Open"), ("BSIT", 3, "Few Slots"), ("BSCS", 0, "Full"), ("BSECE", 5, "Few Slots")]
    return got == expected, "Listed in order of entry: " + ", ".join("%s %d %s" % g for g in got)


def tc10():
    r = SlotTracker().list_programs()
    return (r.ok and r.value is None and r.message == "No programs to display"), 'Message "%s"' % r.message


def tc11():
    t = tracker_with(("BSCPE", "BS Computer Engineering", 40, 32), ("BSECE", "BS Electronics Engineering", 35, 30),
                     ("BSIT", "BS Information Technology", 50, 47), ("BSCS", "BS Computer Science", 30, 30),
                     ("BSEE", "BS Electrical Engineering", 25, 19))
    items, best = t.list_programs(available_only=True).value
    status = {r.program_code: r.status for r in items}
    actual = "Shown: %s; BSCS hidden: %s; BSECE %s; BSIT %s; BSEE (6 remaining) %s; most remaining: %s" % (
        ", ".join(status), "BSCS" not in status, status.get("BSECE"), status.get("BSIT"), status.get("BSEE"),
        best.program_code)
    return ("BSCS" not in status and status["BSECE"] == "Few Slots" and status["BSIT"] == "Few Slots"
            and status["BSEE"] == "Open" and best.program_code == "BSCPE"), actual


def tc12():
    t = tracker_with(("BSIT", "BS Information Technology", 50, 47), ("BSCS", "BS Computer Science", 30, 28))
    view = t.view_hash_table()
    t.hash_search("BSIT")
    probes = t.last_probes
    bucket5 = [line for line in view if line.startswith("Bucket 5")][0]
    load = [line for line in view if line.startswith("Load factor")][0]
    actual = "%s; %s; probe count of the search %d" % (bucket5, load, probes)
    return (bucket5 == "Bucket 5: [BSIT -> 0, BSCS -> 1]" and "2 records / 7 buckets" in load and probes == 1), actual


def tc13():
    book = accounts()
    r = book.log_in("251010123", "pass2026")
    if not r.ok:
        return False, "Error: " + r.message
    a = r.value
    menu = open_menu(a)
    actual = "Shown: %s, %s, %s; menu: %s" % (a.user_name, a.user_id, a.role, ", ".join(menu))
    return (a.role == "Student" and menu == ["Search", "List"]), actual


def tc14():
    book = accounts()
    r = book.log_in("STAFF-01", "staff2026")
    if not r.ok:
        return False, "Error: " + r.message
    menu = open_menu(r.value)
    actual = "Role %s; menu: %s" % (r.value.role, ", ".join(menu))
    return (r.value.role == "Staff" and menu == ["Add", "Update", "Remove", "Search", "List", "View hash table"]), actual


def tc15():
    r = accounts().log_in("251010123", "abc123")
    return (not r.ok and r.message == "Invalid user ID or password"), 'Error "%s"; no menu opens' % r.message


def tc16():
    book = accounts()
    r1 = book.log_in("2026-9999", "pass2026")
    probes = book.last_probes
    r2 = book.log_in("", "pass2026")
    actual = 'Unknown ID: Error "%s" (bucket 6, %d probe); blank ID: Error "%s"' % (r1.message, probes, r2.message)
    return (not r1.ok and r1.message == "Invalid user ID or password" and probes == 1
            and not r2.ok and r2.message == "User ID and password required"), actual


def tc17():
    app = ShiftCApp(input_fn=lambda prompt="": "0", output_fn=lambda *a: None)
    book = accounts()
    student = book.log_in("251010123", "pass2026").value
    before = app.tracker.count
    results = {action: app.do_action("Student", action) for action in ("Add", "Update", "Remove", "View hash table")}
    menu = open_menu(student)
    actual = "Student menu: %s; staff functions refused: %s; record count unchanged: %s" % (
        ", ".join(menu), not any(results.values()), app.tracker.count == before)
    return (menu == ["Search", "List"] and not any(results.values()) and app.tracker.count == before), actual


# TC id, requirement, test type, test procedure, expected result, function
TESTS = [
    ("TC-01", "FR-1, FR-7", "Valid", "Add BSCPE, BS Computer Engineering, 40 total slots, 32 taken (S-1).",
     "Record stored; remaining 8; status Open; record count 1.", tc01),
    ("TC-02", "FR-1", "Duplicate", "Add BSCPE again (S-5).",
     'Error "Duplicate program code"; record count and the existing record unchanged.', tc02),
    ("TC-03", "FR-1", "Missing", "Add a record with a blank program code (S-7).",
     'Error "Required field missing"; record not stored.', tc03),
    ("TC-04", "FR-1", "Invalid", 'Add BSEE with 25 total and 30 taken (S-6); add BSIE with total slots "forty" (S-8).',
     "Both rejected with an error message; neither record is stored.", tc04),
    ("TC-05", "FR-2, FR-7", "Boundary", "Update BSCS (30 total, 28 taken) to 30 taken.",
     "Remaining 0; status Full.", tc05),
    ("TC-06", "FR-2", "Invalid, boundary", "Update BSIT (50 total) to 51 taken, then to -1 taken.",
     'Both rejected with "Slots taken out of range"; BSIT still has 47 taken.', tc06),
    ("TC-07", "FR-3", "Valid, not found", "Search BSIT, then search XYZ.",
     'BSIT details shown; "Program not found" for XYZ.', tc07),
    ("TC-08", "FR-4, FR-3", "Collision", "With BSCS and BSIT in the same bucket, remove BSCS, then search BSIT and BSCS.",
     'BSIT is still found (bucket list intact); BSCS gives "Program not found" and is absent from all lists.', tc08),
    ("TC-09", "FR-5", "Valid", "Add BSCPE, BSIT, BSCS, and BSECE in that order; list all programs.",
     "All four programs listed in order of entry, each with the correct remaining slots and status.", tc09),
    ("TC-10", "FR-5", "Empty", "List programs when no record exists.",
     'Message "No programs to display".', tc10),
    ("TC-11", "FR-6, FR-7", "Boundary",
     "Choose the available-programs view with BSCPE (8 remaining), BSECE (5), BSIT (3), BSCS (0), and a program with 6 remaining.",
     "BSCS hidden; BSECE and BSIT labeled Few Slots; the program with 6 remaining labeled Open; BSCPE identified as having the most remaining slots.", tc11),
    ("TC-12", "FR-8", "Collision, capacity", "After adding BSIT and BSCS, view the hash table, then search BSIT.",
     "Bucket 5 shows BSIT, BSCS; load factor = records divided by 7; probe count of the search is 1.", tc12),
    ("TC-13", "FR-9, FR-10", "Valid", "Log in with 251010123 and its password (S-9).",
     "Name, ID, and role Student are shown; the Student menu offers only search and list.", tc13),
    ("TC-14", "FR-9, FR-10", "Valid", "Log in with STAFF-01 and its password (S-10).",
     "Role Staff is shown; the Staff menu offers add, update, remove, search, list, and view hash table.", tc14),
    ("TC-15", "FR-9", "Invalid", "Log in with 251010123 and a wrong password (S-11).",
     'Error "Invalid user ID or password"; no menu opens.', tc15),
    ("TC-16", "FR-9", "Invalid, missing, collision", "Log in with the unknown ID 2026-9999 (S-12) and with a blank user ID (S-13).",
     "Both are rejected with an error; the unknown ID is searched in bucket 6 (1 probe) and not found.", tc16),
    ("TC-17", "FR-10", "Access control", "Log in as a student and look for the add, update, remove, and hash table view functions.",
     "These functions are not offered to the student, and the program records stay unchanged.", tc17),
]


def run_all():
    """Run every test case. Returns a list of (id, requirement, type, procedure, expected, actual, passed)."""
    rows = []
    for tc_id, req, kind, procedure, expected, func in TESTS:
        try:
            passed, actual = func()
        except Exception as error:                      # a crash is a failed test, not a stop
            passed, actual = False, "Exception: %r" % (error,)
        rows.append((tc_id, req, kind, procedure, expected, actual, passed))
    return rows


def save_csv(rows, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Test ID", "Requirement", "Type", "Procedure", "Expected result", "Actual result", "Result"])
        for tc_id, req, kind, procedure, expected, actual, passed in rows:
            w.writerow([tc_id, req, kind, procedure, expected, actual, "PASS" if passed else "FAIL"])


def main():
    rows = run_all()
    print("Shift+C test plan (Section 13): %d test cases\n" % len(rows))
    for tc_id, req, kind, procedure, expected, actual, passed in rows:
        print("%s  %-4s  %-11s  %s" % (tc_id, "PASS" if passed else "FAIL", req, kind))
        print("        Procedure: " + procedure)
        print("        Expected : " + expected)
        print("        Actual   : " + actual)
    passed_count = sum(1 for r in rows if r[6])
    print("\nResult: %d of %d test cases passed." % (passed_count, len(rows)))
    save_csv(rows, os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports", "test_results.csv"))
    print("Saved: reports/test_results.csv")
    return 0 if passed_count == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
