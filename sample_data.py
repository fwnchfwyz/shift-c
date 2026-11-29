# Sample datasets for Shift+C testing and startup initialization

# (sample ID, program code, program name, total slots, slots taken)
SAMPLE_PROGRAMS = [
    ("S-1", "BSCPE", "BS Computer Engineering", 40, 32),
    ("S-2", "BSIT", "BS Information Technology", 50, 47),
    ("S-3", "BSCS", "BS Computer Science", 30, 30),
    ("S-4", "BSECE", "BS Electronics Engineering", 35, 30),
    ("S-5", "BSCPE", "BS Computer Engineering", 40, 10),      # duplicate code
    ("S-6", "BSEE", "BS Electrical Engineering", 25, 30),     # taken > total
    ("S-7", "", "BS Civil Engineering", 20, 5),               # blank code
    ("S-8", "BSIE", "BS Industrial Engineering", "forty", 5), # invalid slot type
]

# Preloaded programs at app startup
STARTING_PROGRAMS = [
    ("BSCPE", "BS Computer Engineering", 40, 32),      # 8 remaining, Open
    ("BSIT", "BS Information Technology", 50, 47),     # 3 remaining, Few Slots
    ("BSCS", "BS Computer Science", 30, 30),           # 0 remaining, Full
    ("BSECE", "BS Electronics Engineering", 35, 30),   # 5 remaining, Few Slots
    ("BSEE", "BS Electrical Engineering", 25, 19),     # 6 remaining, Open
]

# (user ID, user name, role, password)
SAMPLE_ACCOUNTS = [
    ("251010123", "Sample Student A", "Student", "pass2026"),
    ("STAFF-01", "Sample Staff", "Staff", "staff2026"),
]


def load_sample_programs(tracker):
    # Run S-1 through S-8 and collect results by sample ID
    results = []
    for sample_id, code, name, total, taken in SAMPLE_PROGRAMS:
        results.append((sample_id, tracker.add_program(code, name, total, taken)))
    return results


def load_sample_accounts(book):
    for user_id, name, role, password in SAMPLE_ACCOUNTS:
        book.add_account(user_id, name, role, password)


def load_starting_programs(tracker):
    for code, name, total, taken in STARTING_PROGRAMS:
        tracker.add_program(code, name, total, taken)
