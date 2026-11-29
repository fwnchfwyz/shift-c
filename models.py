# Data models and status rules for Shift+C

FEW_LIMIT = 5
ROLES = ("Student", "Staff")


def clean_text(value):
    # Trim spaces; treat non-string values as empty
    return value.strip() if isinstance(value, str) else ""


def classify(remaining):
    # Classify program status based on remaining slots
    if remaining == 0:
        return "Full"
    elif remaining <= FEW_LIMIT:
        return "Few Slots"
    else:
        return "Open"


class ProgramRecord:
    def __init__(self, program_code, program_name, total_slots, slots_taken):
        self.program_code = program_code
        self.program_name = program_name
        self.total_slots = total_slots
        self.slots_taken = slots_taken
        self.remaining_slots = total_slots - slots_taken
        self.status = classify(self.remaining_slots)

    def set_slots_taken(self, new_taken):
        # Update taken slots and recalculate remaining slots and status
        self.slots_taken = new_taken
        self.remaining_slots = self.total_slots - new_taken
        self.status = classify(self.remaining_slots)

    def __repr__(self):
        return "%s | %s | total %d | taken %d | remaining %d | %s" % (
            self.program_code, self.program_name, self.total_slots,
            self.slots_taken, self.remaining_slots, self.status)


class Account:
    def __init__(self, user_id, user_name, role, password):
        self.user_id = user_id
        self.user_name = user_name
        self.role = role
        self.password = password

    def __repr__(self):
        return "%s | %s | %s" % (self.user_id, self.user_name, self.role)


class Result:
    # Standard return wrapper for operation success or error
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
    return Result(True, None, text)
