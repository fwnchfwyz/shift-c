# Shift+C (CPEN60 final project)

Week 14: ProgramRecord, hash table with bucket lists, array record store, sample account list.
Week 15: list and filter, hash table view, log in, role access, and the text menu
(with a banner, a masked password prompt, and an aligned program table).
Week 16: test report runner (TC-01 to TC-17), complexity check, review corrections, and documents.

## Run
    python --version            # should be 3.11 or newer
    python -m unittest -v       # all checks (Weeks 14 to 16)
    python run_trace.py         # compare with the operation trace in the proposal (steps 0 to 11)
    python test_plan.py         # runs TC-01 to TC-17, prints the results, writes reports/test_results.csv
    python complexity_check.py  # probe counts vs the expected complexity, writes reports/complexity_results.csv
    python main.py              # the Shift+C program (run it in the VS Code terminal)

The program starts with 5 sample programs: BSCPE, BSIT, BSCS (Full), BSECE, and BSEE.
Sample logins (dummy data):  student  251010123 / pass2026     staff  STAFF-01 / staff2026
Type 0 as the user ID to exit.
The password shows * while you type (Windows terminal). In other places it is hidden completely.

## Files
- models.py      ProgramRecord, Account, classify (status rule), Success / Error / Message
- hash_table.py  hash_index (ASCII sum MOD 7) and the HashTable class (separate chaining)
- tracker.py     SlotTracker: add, search, update, remove, list_programs, view_hash_table
- accounts.py    AccountBook: add_account, find_account, log_in
- access.py      open_menu and is_allowed (Staff and Student menus)
- main.py        the text menu (ShiftCApp)
- ui.py          banner, dividers, aligned table, and the masked password prompt
- sample_data.py Starting programs (5 sample programs), test samples S-1 to S-8, and the sample accounts
- run_trace.py   Prints the operation trace
- test_plan.py   Runs the 17 test cases of the proposal and records the results
- complexity_check.py  Counts probes and array reads to check the Big-O claims
- reports/       test_results.csv and complexity_results.csv (created by the two scripts)
- tests/         test_week14.py, test_week15.py, test_ui.py, test_startup_data.py, test_menu_actions.py, and test_week16.py
