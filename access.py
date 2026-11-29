# Role-based menu options and permission checks (FR-10)

STAFF_MENU = ["Add", "Update", "Remove", "Search", "List", "View hash table"]
STUDENT_MENU = ["Search", "List"]


def open_menu(account):
    if account.role == "Staff":
        return list(STAFF_MENU)
    elif account.role == "Student":
        return list(STUDENT_MENU)
    return []


def is_allowed(role, action):
    if role == "Staff":
        return action in STAFF_MENU
    if role == "Student":
        return action in STUDENT_MENU
    return False
