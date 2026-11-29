# Main console menu for Shift+C (run with: python main.py)

from tracker import SlotTracker
from accounts import AccountBook
from access import open_menu, is_allowed
from sample_data import load_starting_programs, load_sample_accounts
from ui import banner_lines, menu_header_lines, table_lines, divider, masked_input


def to_int(text):
    # Parse strict whole numbers (digits only, optional leading minus sign)
    s = text.strip()
    digits = s[1:] if s.startswith("-") else s
    if digits != "" and all(ch in "0123456789" for ch in digits):
        return int(s)
    return text


class ShiftCApp:
    def __init__(self, input_fn=input, output_fn=print, password_fn=None):
        self.ask = input_fn
        self.say = output_fn
        self.ask_password = password_fn or (masked_input if input_fn is input else input_fn)
        self.tracker = SlotTracker()
        self.book = AccountBook()
        load_starting_programs(self.tracker)
        load_sample_accounts(self.book)

    # Login prompt (FR-9)
    def login(self):
        self.say("   Log in with your user ID and password.")
        self.say("   (Type 0 as the user ID to exit)")
        while True:
            self.say("")
            user_id = self.ask("   User ID : ")
            if user_id.strip() == "0":
                return None
            password = self.ask_password("   Password: ")
            result = self.book.log_in(user_id, password)
            if result.ok:
                return result.value
            self.say("Login error: " + result.message)
            self.say("Please try again.")

    # Role menu loop (FR-10)
    def session(self, account):
        options = open_menu(account)
        self.say("")
        while True:
            for line in menu_header_lines(account):
                self.say(line)
            for number, name in enumerate(options, start=1):
                self.say("   %d. %s" % (number, name))
            self.say("   %d. Log out" % (len(options) + 1))
            self.say(divider("-"))
            choice = self.ask(" Choose: ").strip()
            self.say("")
            if choice == str(len(options) + 1):
                return
            if not choice.isdigit() or not 1 <= int(choice) <= len(options):
                self.say("Invalid choice")
                continue
            self.do_action(account.role, options[int(choice) - 1])
            self.say("")

    def do_action(self, role, action):
        if not is_allowed(role, action):
            self.say("Access denied for the %s role" % role)
            return False
        if action == "Add":
            self.add()
        elif action == "Update":
            self.update()
        elif action == "Remove":
            self.remove()
        elif action == "Search":
            self.search()
        elif action == "List":
            self.list_all()
        elif action == "View hash table":
            self.view_table()
        return True

    # Menu handlers (FR-1 to FR-8)
    def show(self, result, ok_message):
        if result.ok:
            self.say(ok_message)
            for line in table_lines([result.value]):
                self.say(line)
        else:
            self.say("Error: " + result.message)

    def add(self):
        code = self.ask("Program code: ")
        name = self.ask("Program name: ")
        total = to_int(self.ask("Total slots: "))
        taken = to_int(self.ask("Slots taken: "))
        self.show(self.tracker.add_program(code, name, total, taken), "Program added.")

    def update(self):
        code = self.ask("Program code: ")
        taken = to_int(self.ask("New slots taken: "))
        self.show(self.tracker.update_slots_taken(code, taken), "Program updated.")

    def remove(self):
        code = self.ask("Program code to remove: ")
        self.show(self.tracker.remove_program(code), "Program removed.")

    def search(self):
        code = self.ask("Program code: ")
        self.show(self.tracker.find_program(code), "Program found.")

    def list_all(self):
        choice = self.ask("1. All programs   2. Available programs only: ").strip()
        if choice not in ("1", "2"):
            self.say("Invalid choice")
            return
        result = self.tracker.list_programs(available_only=(choice == "2"))
        if result.value is None:
            self.say(result.message)
            return
        items, best = result.value
        for line in table_lines(items):
            self.say(line)
        self.say("Most remaining slots: %s (%d)" % (best.program_code, best.remaining_slots))

    def view_table(self):
        for line in self.tracker.view_hash_table():
            self.say(line)

    def run(self):
        for line in banner_lines():
            self.say(line)
        self.say("CEIT Slot Tracker System Initialized.")
        self.say("")
        while True:
            account = self.login()
            if account is None:
                self.say("Goodbye.")
                return
            self.session(account)


if __name__ == "__main__":
    ShiftCApp().run()
