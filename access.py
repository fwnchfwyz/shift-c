"""Role access (FR-10): the account decides which menu opens."""

STAFF_MENU = ["Add", "Update", "Remove", "Search", "List", "View hash table"]
STUDENT_MENU = ["Search", "List"]


def open_menu(account):
    """Return the menu options for the role of the account."""
    if account.role == "Staff":
        return list(STAFF_MENU)
    elif account.role == "Student":
        return list(STUDENT_MENU)
    return []


def is_allowed(role, action):
    """True when the role may use the action (Staff: all six; Student: Search and List only)."""
    if role == "Staff":
        return action in STAFF_MENU
    if role == "Student":
        return action in STUDENT_MENU
    return False
