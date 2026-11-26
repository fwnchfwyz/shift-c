# Shift+C (CPEN60 final project)

Week 14: ProgramRecord, hash table with bucket lists (insert, search, delete), array record store,
and the sample account list in a second hash table.

## Run
    python --version            # should be 3.11 or newer
    python -m unittest -v       # all Week 14 checks
    python run_trace.py         # compare with the operation trace in the proposal

## Files
- models.py      ProgramRecord, Account, classify (status rule), Success / Error
- hash_table.py  hash_index (ASCII sum MOD 7) and the HashTable class (separate chaining)
- tracker.py     SlotTracker: add_program, hash_search, find_program, update_slots_taken, remove_program
- accounts.py    AccountBook: add_account, find_account (log in is Week 15)
- sample_data.py Sample programs S-1 to S-8 and the sample accounts
- tests/test_week14.py   Checks taken from the proposal (TC-01 to TC-08, sample data, accounts)

Week 15 adds list_programs, the hash table view, log in, role access, and the text menu (main.py).
