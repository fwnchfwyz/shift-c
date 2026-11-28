"""Sample account list in a second hash table, keyed by user ID.

Week 14 builds the list and the lookup. Log in and role access come in Week 15.
"""

from models import Account, ROLES, Success, Error, clean_text
from hash_table import HashTable


class AccountBook:
    def __init__(self):
        self.hash_table = HashTable()
        self.accounts = []

    @property
    def last_probes(self):
        return self.hash_table.last_probes

    def add_account(self, user_id, user_name, role, password):
        user_id = clean_text(user_id).upper()
        if user_id == "" or clean_text(user_name) == "" or (not isinstance(password, str) or password == ""):
            return Error("Required field missing")
        if role not in ROLES:
            return Error("Role must be Student or Staff")
        if self.hash_table.contains(user_id):
            return Error("Duplicate user ID")
        account = Account(user_id, user_name, role, password)
        position = len(self.accounts)
        self.accounts.append(account)
        self.hash_table.insert(user_id, position)
        return Success(account)

    def find_account(self, user_id):
        """Return the Account for a user ID, or None if it is not in the list."""
        user_id = clean_text(user_id).upper()
        if user_id == "":
            return None
        position = self.hash_table.search(user_id)
        if position == -1:
            return None
        return self.accounts[position]

    # FR-9: log in with a user ID and password
    def log_in(self, user_id, password):
        """Success(account) when the ID exists and the password matches; the same error otherwise."""
        user_id = clean_text(user_id).upper()
        if user_id == "" or (not isinstance(password, str) or password == ""):
            return Error("User ID and password required")
        account = self.find_account(user_id)
        if account is None or account.password != password:
            return Error("Invalid user ID or password")
        return Success(account)
