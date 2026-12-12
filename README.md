Shift+C: CEIT Program Slot Tracker

CPEN60 Data Structures & Algorithms Prototype
Section & Group: BSCpE 2-1, Group 6 (Alcantara, Kurt S.; Alcaraz, Royce Edrien L.; Pega, Kjaree Reign L.)
Institution: Cavite State University (CvSU) – College of Engineering and Information Technology (CEIT)

Overview

Shift+C is a Python 3 data-structure and algorithm prototype that centralizes program slot availability for shifting students in CEIT. It pairs a custom 7-bucket separate-chaining hash table (HashTable) with an index-based linear array (global_array) using zero third-party packages.

Prerequisites

• Python 3.11+ (with standard tkinter support enabled; no pip packages required)
• Visual Studio Code (with the official Python extension installed)

How to Run in VS Code

1. Extract & Open the Project Folder:
	• Extract the .zip archive completely.
	• Open VS Code, go to File > Open Folder..., and select the extracted shift+c project folder.
2. Open the Integrated Terminal:
	• Press Ctrl + ` (or go to Terminal > New Terminal).
3. Launch the Application:
	• Desktop Window Mode (GUI — Recommended):bash
python shift+c.py
Use code with caution.
(Alternatively, run python main.py for the modular entry point.)
	• Console Menu Mode (CLI — Alternative):bash
python shift+c.py --cli
Use code with caution.
(Enter 0 at the login prompt to exit.)

Demo Accounts & Sample Registration

Use either built-in demo account below, or click Register in the GUI to create a temporary student session:

Account Type	User / Student ID	Password	Access Scope
Demo Student
	251010123	pass2026	Read-only student dashboard (Search, View All, Available-Only Filter)
Demo Staff
	STAFF-01	staff2026	Full administrative access (Add, Update, Remove, View Hash Table)
Sample Registration
	251010999	test1234	Use any dummy 9-digit ID (not starting with 0) and dummy name


Running Tests & Verification Scripts in VS Code

From the VS Code integrated terminal inside the root project folder, run:
• Functional Test Cases (TC-01 to TC-17):bash
python test_plan.py
Use code with caution.
• Full Automated Unit Test Suite (71 checks):bash
python -m unittest discover -s tests
Use code with caution.
• Empirical Probe Complexity Benchmark:bash
python complexity_check.py
Use code with caution.
• Manual Step Execution Trace:bash
python run_trace.py
Use code with caution.

Project Structure

Show Code
Download diagram SVG

Core Functions & Input Rules

• Student Registration ID: Must be exactly 9 digits (0–9 only), cannot start with 0, and cannot duplicate an existing ID.
• Program Codes & User IDs: Automatically trimmed of extra spaces and converted to uppercase (e.g., bscpe → BSCPE).
• Slot Numbers: Must be whole integers (Total Slots >= 1 and 0 <= Slots Taken <= Total Slots).
• Automatic Status Labels:
	• Open: More than 5 remaining slots
	• Few Slots: 1 to 5 remaining slots
	• Full: 0 remaining slots (hidden when Available only is enabled)

Prototype Limitations

• In-Memory Storage Only: All data resides in volatile RAM during runtime and resets when the application closes.
• Dummy Data Only: Preloaded with 5 sample CEIT programs (BSCPE, BSIT, BSCS, BSECE, BSEE) and 2 demo accounts; does not connect to official CvSU registrar databases.
• Single-User Local Session: Runs locally on one machine without networked syncing.