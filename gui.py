"""Optional window interface for Shift+C (tkinter, built into Python). Run with:  python gui.py

It uses the same SlotTracker, AccountBook, and role rules as main.py (through gui_controller.py).
main.py (the text menu) still works and is the fallback.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from gui_controller import GuiController

STATUS_COLORS = {"Open": "#1b7f3b", "Few Slots": "#c76a00", "Full": "#b00020"}
PRIVACY_NOTICE = (
    "PRIVACY NOTICE\n\n"
    "What is collected: your Student ID, full name, and a password.\n"
    "Why: only to let you log in and give you Student access (Search and List).\n"
    "Where it is kept: in the computer's memory while Shift+C is running. Nothing is saved "
    "to a file, sent over the internet, or shared with anyone. It is erased when the program closes.\n"
    "Your password is not encrypted in this prototype, so please use a dummy password, "
    "not one you use anywhere else.\n"
    "Registering is optional and only for trying out the application."
)
ERROR_COLOR = "#b00020"
OK_COLOR = "#1b7f3b"


class ShiftCWindow:
    def __init__(self, root):
        self.root = root
        self.ctl = GuiController()
        self.account = None
        root.title("Shift+C | CEIT Slot Tracker - Cavite State University")
        root.geometry("860x540")
        root.minsize(760, 480)
        self.container = ttk.Frame(root, padding=12)
        self.container.pack(fill="both", expand=True)
        self.show_login()

    def clear(self):
        for child in self.container.winfo_children():
            child.destroy()

    # ------------------------------------------------------------ login (FR-9)
    def show_login(self):
        self.account = None
        self.clear()
        box = ttk.Frame(self.container)
        box.place(relx=0.5, rely=0.45, anchor="center")
        ttk.Label(box, text="SHIFT+C", font=("Segoe UI", 24, "bold")).grid(row=0, column=0, columnspan=2)
        ttk.Label(box, text="CEIT Slot Tracker | Cavite State University").grid(
            row=1, column=0, columnspan=2, pady=(0, 14))
        ttk.Label(box, text="Student ID").grid(row=2, column=0, sticky="e", padx=6, pady=4)
        ttk.Label(box, text="Password").grid(row=3, column=0, sticky="e", padx=6, pady=4)
        self.user_entry = ttk.Entry(box, width=28)
        self.pass_entry = ttk.Entry(box, width=28, show="*")
        self.user_entry.grid(row=2, column=1, pady=4)
        self.pass_entry.grid(row=3, column=1, pady=4)
        self.login_msg = tk.Label(box, text="", fg=ERROR_COLOR)
        self.login_msg.grid(row=4, column=0, columnspan=2, pady=4)
        buttons = ttk.Frame(box)
        buttons.grid(row=5, column=0, columnspan=2, pady=6)
        ttk.Button(buttons, text="Log in", command=self.do_login).pack(side="left", padx=4)
        ttk.Button(buttons, text="Register", command=self.open_register).pack(side="left", padx=4)
        ttk.Button(buttons, text="Exit", command=self.root.destroy).pack(side="left", padx=4)
        self.user_entry.bind("<Return>", lambda e: self.pass_entry.focus())
        self.pass_entry.bind("<Return>", lambda e: self.do_login())
        self.user_entry.focus()

    def do_login(self):
        result = self.ctl.log_in(self.user_entry.get(), self.pass_entry.get())
        if result.ok:
            self.account = result.value
            self.show_main()
        else:
            self.login_msg.config(text="Login error: " + result.message, fg=ERROR_COLOR)
            self.pass_entry.delete(0, "end")

    def open_register(self):
        """Sign-up form for students who want to try the app (always a Student account)."""
        win = tk.Toplevel(self.root)
        win.title("Register as a student")
        win.transient(self.root)
        win.resizable(False, False)
        entries = []
        for row, (label, masked) in enumerate((("Student ID", False), ("Full name", False),
                                               ("Password", True), ("Confirm password", True))):
            ttk.Label(win, text=label).grid(row=row, column=0, sticky="e", padx=8, pady=4)
            entry = ttk.Entry(win, width=30, show="*" if masked else "")
            entry.grid(row=row, column=1, padx=8, pady=4)
            entries.append(entry)
        ttk.Label(win, text="Student ID: exactly 9 digits, cannot start with 0").grid(
            row=4, column=0, columnspan=2, padx=8)
        ttk.Label(win, text=PRIVACY_NOTICE, wraplength=380, justify="left").grid(
            row=5, column=0, columnspan=2, padx=12, pady=(8, 4), sticky="w")
        agreed = tk.BooleanVar(win, value=False)
        ttk.Checkbutton(win, text="I have read and agree to the privacy notice", variable=agreed).grid(
            row=6, column=0, columnspan=2, padx=12, sticky="w")
        error = tk.Label(win, text="", fg=ERROR_COLOR)
        error.grid(row=7, column=0, columnspan=2)

        def save():
            if not agreed.get():
                error.config(text="Error: You must agree to the privacy notice to register")
                return
            result = self.ctl.register(*[e.get() for e in entries])
            if result.ok:
                win.destroy()
                self.user_entry.delete(0, "end")
                self.user_entry.insert(0, result.value.user_id)
                self.pass_entry.delete(0, "end")
                self.login_msg.config(text="Registered. You can now log in.", fg=OK_COLOR)
                self.pass_entry.focus()
            else:
                error.config(text="Error: " + result.message)

        buttons = ttk.Frame(win)
        buttons.grid(row=8, column=0, columnspan=2, pady=8)
        ttk.Button(buttons, text="Register", command=save).pack(side="left", padx=4)
        ttk.Button(buttons, text="Cancel", command=win.destroy).pack(side="left", padx=4)
        win.bind("<Return>", lambda e: save())
        entries[0].focus()
        win.grab_set()

    # ------------------------------------------------------------ main window (FR-10)
    def show_main(self):
        self.clear()
        account = self.account
        actions = self.ctl.actions_for(account)

        top = ttk.Frame(self.container)
        top.pack(fill="x")
        ttk.Label(top, text="Welcome, %s (%s)   |   Role: %s" % (
            account.user_name, account.user_id, account.role),
            font=("Segoe UI", 11, "bold")).pack(side="left")
        ttk.Button(top, text="Log out", command=self.show_login).pack(side="right")

        bar = ttk.Frame(self.container)
        bar.pack(fill="x", pady=(10, 4))
        ttk.Label(bar, text="Program code:").pack(side="left")
        self.search_entry = ttk.Entry(bar, width=16)
        self.search_entry.pack(side="left", padx=6)
        self.search_entry.bind("<Return>", lambda e: self.do_search())
        ttk.Button(bar, text="Search", command=self.do_search).pack(side="left")
        ttk.Button(bar, text="Show all", command=self.show_list).pack(side="left", padx=4)
        self.avail_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(bar, text="Available only (Open / Few Slots)", variable=self.avail_var,
                        command=self.show_list).pack(side="left", padx=10)

        columns = ("code", "name", "total", "taken", "left", "status")
        self.tree = ttk.Treeview(self.container, columns=columns, show="headings", height=10,
                                 selectmode="browse")
        for key, title, width, anchor in (
                ("code", "CODE", 90, "w"), ("name", "PROGRAM", 270, "w"), ("total", "TOTAL", 70, "e"),
                ("taken", "TAKEN", 70, "e"), ("left", "LEFT", 70, "e"), ("status", "STATUS", 110, "w")):
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, anchor=anchor)
        for status, color in STATUS_COLORS.items():
            self.tree.tag_configure(status, foreground=color)
        self.tree.pack(fill="both", expand=True)

        self.best_label = ttk.Label(self.container, text="", font=("Segoe UI", 10, "bold"))
        self.best_label.pack(anchor="w", pady=(6, 0))
        self.msg_label = tk.Label(self.container, text="", anchor="w")
        self.msg_label.pack(fill="x")

        staff_actions = [a for a in actions if a not in ("Search", "List")]
        if staff_actions:
            row = ttk.Frame(self.container)
            row.pack(fill="x", pady=(6, 0))
            commands = {"Add": self.open_add, "Update": self.open_update,
                        "Remove": self.open_remove, "View hash table": self.open_hash_view}
            for name in staff_actions:
                ttk.Button(row, text=name, command=commands[name]).pack(side="left", padx=(0, 6))

        self.show_list()

    # ------------------------------------------------------------ helpers
    def set_message(self, text, error=False):
        self.msg_label.config(text=text, fg=ERROR_COLOR if error else OK_COLOR)

    def fill_table(self, records):
        self.tree.delete(*self.tree.get_children())
        for r in records:
            self.tree.insert("", "end", values=(r.program_code, r.program_name, r.total_slots,
                                                r.slots_taken, r.remaining_slots, r.status),
                             tags=(r.status,))

    def selected_code(self):
        chosen = self.tree.selection()
        if chosen:
            return str(self.tree.item(chosen[0], "values")[0])
        return self.search_entry.get().strip()

    # ------------------------------------------------------------ list and search (FR-3, FR-5, FR-6)
    def show_list(self):
        records, best, message = self.ctl.list_view(self.account, self.avail_var.get())
        self.fill_table(records)
        if best is not None:
            self.best_label.config(text="Most remaining slots: %s (%d)" % (
                best.program_code, best.remaining_slots))
            self.set_message("")
        else:
            self.best_label.config(text="")
            self.set_message(message, error=False)

    def do_search(self):
        result = self.ctl.search(self.account, self.search_entry.get())
        if result.ok:
            self.fill_table([result.value])
            self.best_label.config(text="")
            self.set_message("Program found.")
        else:
            self.set_message("Error: " + result.message, error=True)

    # ------------------------------------------------------------ forms (FR-1, FR-2, FR-4)
    def open_form(self, title, fields, submit, done_text):
        """fields: list of (label, initial text). submit(*texts) returns a Result."""
        win = tk.Toplevel(self.root)
        win.title(title)
        win.transient(self.root)
        win.resizable(False, False)
        entries = []
        for row, (label, initial) in enumerate(fields):
            ttk.Label(win, text=label).grid(row=row, column=0, sticky="e", padx=8, pady=4)
            entry = ttk.Entry(win, width=34)
            entry.grid(row=row, column=1, padx=8, pady=4)
            entry.insert(0, initial)
            entries.append(entry)
        error = tk.Label(win, text="", fg=ERROR_COLOR)
        error.grid(row=len(fields), column=0, columnspan=2)

        def save():
            result = submit(*[e.get() for e in entries])
            if result.ok:
                win.destroy()
                self.show_list()
                self.set_message("%s (%s)" % (done_text, result.value.program_code))
            else:
                error.config(text="Error: " + result.message)

        buttons = ttk.Frame(win)
        buttons.grid(row=len(fields) + 1, column=0, columnspan=2, pady=8)
        ttk.Button(buttons, text="Save", command=save).pack(side="left", padx=4)
        ttk.Button(buttons, text="Cancel", command=win.destroy).pack(side="left", padx=4)
        win.bind("<Return>", lambda e: save())
        entries[0].focus()
        win.grab_set()

    def open_add(self):
        self.open_form("Add program",
                       [("Program code", ""), ("Program name", ""), ("Total slots", ""), ("Slots taken", "")],
                       lambda c, n, t, k: self.ctl.add(self.account, c, n, t, k), "Program added.")

    def open_update(self):
        self.open_form("Update slots taken",
                       [("Program code", self.selected_code()), ("New slots taken", "")],
                       lambda c, k: self.ctl.update(self.account, c, k), "Program updated.")

    def open_remove(self):
        def submit(code):
            if not messagebox.askyesno("Remove program", "Remove %s?" % code.strip().upper(),
                                       parent=self.root):
                from models import Error
                return Error("Removal cancelled")
            return self.ctl.remove(self.account, code)
        self.open_form("Remove program", [("Program code", self.selected_code())], submit,
                       "Program removed.")

    # ------------------------------------------------------------ hash table view (FR-8)
    def open_hash_view(self):
        win = tk.Toplevel(self.root)
        win.title("Hash table (7 buckets, separate chaining)")
        text = tk.Text(win, width=60, height=12, font=("Consolas", 11))
        text.pack(padx=10, pady=10)
        text.insert("1.0", "\n".join(self.ctl.hash_lines(self.account)))
        text.config(state="disabled")
        ttk.Button(win, text="Close", command=win.destroy).pack(pady=(0, 10))


def main():
    root = tk.Tk()
    ShiftCWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
