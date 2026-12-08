"""Thin controller between the Shift+C window (gui.py) and the existing logic.

It has no tkinter code, so it can be tested without opening a window. All rules (validation,
error messages, role access) still come from tracker.py, accounts.py, and access.py.
"""

from tracker import SlotTracker
from accounts import AccountBook
from access import open_menu, is_allowed
from models import Error, clean_text
from sample_data import load_starting_programs, load_sample_accounts
from main import to_int


def is_valid_student_id(text):
    """True for exactly 9 digits (0-9 only) that do not start with 0."""
    if len(text) != 9 or text[0] == "0":
        return False
    for ch in text:
        if ch not in "0123456789":
            return False
    return True


class GuiController:
    def __init__(self):
        self.tracker = SlotTracker()
        self.book = AccountBook()
        load_starting_programs(self.tracker)    
        load_sample_accounts(self.book)

    # ---- log in (FR-9) and role menu (FR-10) ----
    def log_in(self, user_id, password):
        return self.book.log_in(user_id, password)

    def register(self, user_id, user_name, password, confirm):
        """Create a Student account so a student can try the app. The role is always Student.

        Input rule: the Student ID is exactly 9 digits and cannot start with 0.
        Each ID can be registered only once (checked by AccountBook through the hash table).
        """
        student_id = user_id                   
        if user_id.strip() == "" or user_name.strip() == "" or password == "":
            return Error("Required field missing")
        if not is_valid_student_id(student_id):
            return Error("Student ID must be exactly 9 digits and cannot start with 0")
        if password != confirm:
            return Error("Passwords do not match")
        return self.book.add_account(student_id, user_name, "Student", password)

    def actions_for(self, account):
        return open_menu(account)

    def _denied(self, account, action):
        """An Error when the role may not use the action, otherwise None."""
        if not is_allowed(account.role, action):
            return Error("Access denied for the %s role" % account.role)
        return None

    # ---- actions (FR-1 to FR-8) ----
    def add(self, account, code, name, total_text, taken_text):
        denied = self._denied(account, "Add")
        if denied:
            return denied
        return self.tracker.add_program(code, name, to_int(total_text), to_int(taken_text))

    def update(self, account, code, taken_text):
        denied = self._denied(account, "Update")
        if denied:
            return denied
        return self.tracker.update_slots_taken(code, to_int(taken_text))

    def remove(self, account, code):
        denied = self._denied(account, "Remove")
        if denied:
            return denied
        return self.tracker.remove_program(code)

    def search(self, account, code):
        denied = self._denied(account, "Search")
        if denied:
            return denied
        return self.tracker.find_program(code)

    def list_view(self, account, available_only=False):
        """Returns (records, best, message). records is empty when there is nothing to show."""
        denied = self._denied(account, "List")
        if denied:
            return [], None, denied.message
        result = self.tracker.list_programs(available_only=available_only)
        if result.value is None:
            return [], None, result.message
        items, best = result.value
        return items, best, ""

    def hash_lines(self, account):
        denied = self._denied(account, "View hash table")
        if denied:
            return [denied.message]
        return self.tracker.view_hash_table()
