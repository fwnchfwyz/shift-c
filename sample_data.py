"""Sample data from Section 12 of the proposal (dummy values, not official CvSU data)."""

# (sample ID, program code, program name, total slots, slots taken)
SAMPLE_PROGRAMS = [
    ("S-1", "BSCPE", "BS Computer Engineering", 40, 32),
    ("S-2", "BSIT", "BS Information Technology", 50, 47),
    ("S-3", "BSCS", "BS Computer Science", 30, 30),
    ("S-4", "BSECE", "BS Electronics Engineering", 35, 30),
    ("S-5", "BSCPE", "BS Computer Engineering", 40, 10),      # duplicate code: must be rejected
    ("S-6", "BSEE", "BS Electrical Engineering", 25, 30),     # slots taken > total: must be rejected
    ("S-7", "", "BS Civil Engineering", 20, 5),               # blank code: must be rejected
    ("S-8", "BSIE", "BS Industrial Engineering", "forty", 5), # not a number: must be rejected
]

# (user ID, user name, role, password)
SAMPLE_ACCOUNTS = [
    ("251010123", "Sample Student A", "Student", "pass2026"),
    ("251010567", "Sample Student B", "Student", "pass2026"),
    ("STAFF-01", "Sample Staff", "Staff", "staff2026"),
]


def load_sample_programs(tracker):
    """Try every sample program in order (S-1 to S-8) and return the results by sample ID."""
    results = []
    for sample_id, code, name, total, taken in SAMPLE_PROGRAMS:
        results.append((sample_id, tracker.add_program(code, name, total, taken)))
    return results


def load_sample_accounts(book):
    for user_id, name, role, password in SAMPLE_ACCOUNTS:
        book.add_account(user_id, name, role, password)
