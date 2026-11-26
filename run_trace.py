"""Prints the Week 14 operation trace (steps 0 to 6 of Section 12.1) so you can compare it with the paper.

Run:  python run_trace.py
"""

from tracker import SlotTracker
from accounts import AccountBook
from hash_table import hash_index
from sample_data import load_sample_accounts


def show(t, title):
    print("\n--- %s ---" % title)
    for line in t.hash_table.bucket_view():
        print("  ", line)
    print("   Array:", [r.program_code if r else None for r in t.global_array], "| count =", t.count)


t = SlotTracker()
show(t, "Step 0: initial state")

for step, (code, name, total, taken) in enumerate([
        ("BSCPE", "BS Computer Engineering", 40, 32),
        ("BSIT", "BS Information Technology", 50, 47),
        ("BSCS", "BS Computer Science", 30, 28),
        ("BSCPE", "BS Computer Engineering", 40, 10)], start=1):
    r = t.add_program(code, name, total, taken)
    print("\nStep %d: ADD %s (hash %d) ->" % (step, code, hash_index(code)), r)
    show(t, "state")

r = t.update_slots_taken("BSCS", 30)
print("\nStep 5: UPDATE BSCS to 30 taken ->", r, "| probes:", t.last_probes)
r = t.find_program("BSIT")
print("Step 6: SEARCH BSIT ->", r, "| probes:", t.last_probes)

print("\n--- Sample accounts (lookup only; log in comes in Week 15) ---")
book = AccountBook()
load_sample_accounts(book)
for uid in ("251010123", "251010567", "STAFF-01"):
    a = book.find_account(uid)
    print("%s -> bucket %d | probes %d | %s" % (uid, hash_index(uid), book.last_probes, a))
