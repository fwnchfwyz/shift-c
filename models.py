"""Data records for Shift+C: ProgramRecord, Account, the status rule, and Success/Error results.

Field names follow Section 8.1 of the proposal.
"""

FEW_LIMIT = 5                      # largest remaining-slot count labeled "Few Slots"
ROLES = ("Student", "Staff")


def clean_text(value):
    """Typed text without leading and trailing spaces. Anything that is not text counts as empty."""
    return value.strip() if isinstance(value, str) else ""


def classify(remaining):
    """Status rule: Full = 0 remaining, Few Slots = 1 to FEW_LIMIT, Open = more than FEW_LIMIT."""
    if remaining == 0:
        return "Full"
    elif remaining <= FEW_LIMIT:
        return "Few Slots"
    else:
        return "Open"


class ProgramRecord:
    """One CEIT program. remaining_slots and status are computed, never typed in."""

    def __init__(self, program_code, program_name, total_slots, slots_taken):
        self.program_code = program_code
        self.program_name = program_name
        self.total_slots = total_slots
        self.slots_taken = slots_taken
        self.remaining_slots = total_slots - slots_taken
        self.status = classify(self.remaining_slots)

    def set_slots_taken(self, new_taken):
        """Update slots taken, then recompute the remaining slots and the status."""
        self.slots_taken = new_taken
        self.remaining_slots = self.total_slots - new_taken
        self.status = classify(self.remaining_slots)

    def __repr__(self):
        return "%s | %s | total %d | taken %d | remaining %d | %s" % (
            self.program_code, self.program_name, self.total_slots,
            self.slots_taken, self.remaining_slots, self.status)


class Account:
    """One sample account (sample data only; the password is plain text in this prototype)."""

    def __init__(self, user_id, user_name, role, password):
        self.user_id = user_id
        self.user_name = user_name
        self.role = role
        self.password = password

    def __repr__(self):
        return "%s | %s | %s" % (self.user_id, self.user_name, self.role)


class Result:
    """Return value of an operation: ok is True for Success(...) and False for Error(...)."""

    def __init__(self, ok, value=None, message=""):
        self.ok = ok
        self.value = value
        self.message = message

    def __repr__(self):
        return "Success(%r)" % (self.value,) if self.ok else "Error(%r)" % (self.message,)


def Success(value=None):
    return Result(True, value)


def Error(message):
    return Result(False, None, message)


def Message(text):
    """An informational result (for example "No programs to display")."""
    return Result(True, None, text)
