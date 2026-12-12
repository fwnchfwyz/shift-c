Shift+C: CEIT Program Slot Tracker

CPEN60 Data Structures and Algorithm Analysis Final Project
BSCpE 2-1 — Group 6
Members: Kurt S. Alcantara, Royce Edrien L. Alcaraz, Kjaree Reign L. Pega
Instructor: Joven R. Ramos

About the Project

Shift+C is a Python 3 prototype for checking available shifting slots in CEIT programs at Cavite State University. It uses a custom 7-bucket separate-chaining hash table for fast lookups by program code or user ID, paired with a linear array to keep programs in order of entry and find available slots.

Requirements

• Python 3.11 or higher (uses standard libraries only; no extra installations needed)

How to Run

1. Extract the .zip folder and open it in VS Code or a terminal.
2. Desktop Window Mode (GUI):
	• Double-click Run shift+C.bat or shift+c.py, or run:
bash
python shift+c.py
Use code with caution.
3. Console Menu Mode (CLI):
	• Double-click Run shift+C with cmd.bat, or run:
bash
python shift+c.py --cli
Use code with caution.

	• You can also run python main.py in the terminal. Enter 0 at the login prompt to exit.

Demo Accounts

The program starts with 5 sample CEIT programs (BSCPE, BSIT, BSCS, BSECE, BSEE) and 2 demo accounts:
• Student: 251010123 / pass2026 (Search, View All, and Available-Only Filter)
• Staff: STAFF-01 / staff2026 (Add, Update, Remove, Search, View All, and View Hash Table)
• Registration: Click Register in the window to create a temporary student account using any 9-digit ID that does not start with 0.

Running the Tests and Scripts

Run these commands from the project folder in the VS Code terminal:
• python test_plan.py — Runs the 17 test cases (TC-01 to TC-17) and saves results to reports/test_results.csv
• python -m unittest discover -s tests — Runs all 71 unit tests
• python complexity_check.py — Runs the probe count benchmark and saves to reports/complexity_results.csv
• python run_trace.py — Prints the step-by-step manual operation trace
• python optimization_check.py — Verifies the before-and-after optimization changes

Files

• models.py — ProgramRecord, Account, classify() status rules (Open, Few Slots, Full), and result helpers
• hash_table.py — hash_index (ASCII sum MOD 7) and the HashTable class with separate chaining
• tracker.py — SlotTracker operations (add_program, find_program, update_slots_taken, remove_program, list_programs, view_hash_table)
• accounts.py — AccountBook (add_account, find_account, log_in)
• access.py — Role-based menu permissions (open_menu, is_allowed)
• gui.py & gui_controller.py — Tkinter desktop window and event controller
• main.py & ui.py — Console menu interface and table formatting
• sample_data.py — Preloaded 5 CEIT programs and 2 demo accounts
• shift+c.py — Single-file version of the program
• tests/ — Automated unit test files
• reports/ — CSV output files for test results and benchmarks

Notes and Limitations

• All records and newly registered accounts are stored in memory (RAM) only and reset when the program closes.
• Preloaded numbers and accounts are dummy data for testing and are not connected to official CvSU records.