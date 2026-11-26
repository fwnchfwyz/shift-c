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

# Valid accounts loaded at startup (S-9 and S-10)
# (user ID, user name, role, password)
SAMPLE_ACCOUNTS = [
    ("251010123", "Sample Student A", "Student", "pass2026"),  # S-9
    ("STAFF-01", "Sample Staff", "Staff", "staff2026"),        # S-10
]

# Sample login attempts from Section 12 (S-9 to S-13)
# (sample ID, user ID, password, should_succeed)
SAMPLE_LOGINS = [
    ("S-9", "251010123", "pass2026", True),    # valid student login
    ("S-10", "STAFF-01", "staff2026", True),   # valid staff login
    ("S-11", "251010123", "abc123", False),    # wrong password
    ("S-12", "251010213", "pass2026", False),  # unknown ID (collides in bucket 6 with 251010123)
    ("S-13", "", "pass2026", False),           # blank user ID
]


def load_sample_programs(tracker):
    """Try every sample program in order (S-1 to S-8) and return the results by sample ID."""
    results = []
    for sample_id, code, name, total, taken in SAMPLE_PROGRAMS:
        results.append((sample_id, tracker.add_program(code, name, total, taken)))
    return results


def load_sample_accounts(book):
    """Load the initial valid sample accounts (S-9 and S-10) into the account hash table."""
    for user_id, name, role, password in SAMPLE_ACCOUNTS:
        book.add_account(user_id, name, role, password)
