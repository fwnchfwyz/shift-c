"""Prints the operation trace of Section 12.1 (steps 0 to 11) so you can compare it with the paper.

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

items, best = t.list_programs(available_only=True).value
print("Step 7: LIST (available only) ->", [(x.program_code, x.remaining_slots, x.status) for x in items],
      "| most remaining:", best.program_code)

book = AccountBook()
load_sample_accounts(book)
print("\n--- Log in (steps 8 to 11) ---")
for step, (uid, pw) in enumerate([("251010123", "pass2026"), ("251010123", "abc123"),
                                  ("251010213", "pass2026"), ("STAFF-01", "staff2026")], start=8):
    r = book.log_in(uid, pw)
    print("Step %d: LOG IN %s (hash %d, bucket %d, %d probe) ->" % (
        step, uid, hash_index(uid), hash_index(uid), book.last_probes), r)
