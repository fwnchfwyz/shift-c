"""Program list: the array record store plus the hash table (FR-1 to FR-4).

global_array keeps ProgramRecord objects in order of entry; a removed record leaves None.
The hash table maps a program code to the position of its record in global_array.
Messages and rules follow the pseudocode in Section 10 of the proposal.
"""

from models import ProgramRecord, Success, Error
from hash_table import HashTable


def _is_whole_number(x):
    return isinstance(x, int) and not isinstance(x, bool)


class SlotTracker:
    def __init__(self):
        self.hash_table = HashTable()
        self.global_array = []
        self.count = 0

    @property
    def last_probes(self):
        return self.hash_table.last_probes

    # FR-1: add a program (hash insert with chaining)
    def add_program(self, code, name, total_slots, slots_taken):
        # Step 1: clean and validate the inputs
        code = (code or "").strip().upper()
        name = (name or "").strip()
        if code == "" or name == "":
            return Error("Required field missing")
        if not _is_whole_number(total_slots) or not _is_whole_number(slots_taken):
            return Error("Slots must be whole numbers")
        if total_slots < 1 or slots_taken < 0 or slots_taken > total_slots:
            return Error("Invalid slot values")
        # Step 2: hash and duplicate check
        if self.hash_table.contains(code):
            return Error("Duplicate program code")
        # Step 3: create the record, append it to the array, add an entry to the bucket
        record = ProgramRecord(code, name, total_slots, slots_taken)
        position = len(self.global_array)
        self.global_array.append(record)
        self.hash_table.insert(code, position)
        self.count = self.count + 1
        return Success(record)

    # Hash search: returns the array position, or -1 (the probe count is saved)
    def hash_search(self, code):
        return self.hash_table.search(code)

    # FR-3: search a program by its code
    def find_program(self, code):
        code = (code or "").strip().upper()
        if code == "":
            return Error("Program code required")
        position = self.hash_search(code)
        if position == -1:
            return Error("Program not found")
        return Success(self.global_array[position])

    # FR-2: update the slots taken of a program
    def update_slots_taken(self, code, new_taken):
        code = (code or "").strip().upper()
        if code == "":
            return Error("Program code required")
        if not _is_whole_number(new_taken):
            return Error("Slots must be a whole number")
        position = self.hash_search(code)
        if position == -1:
            return Error("Program not found")
        record = self.global_array[position]
        if new_taken < 0 or new_taken > record.total_slots:
            return Error("Slots taken out of range")
        record.set_slots_taken(new_taken)
        return Success(record)

    # FR-4: remove a program (the array position is left empty, other indexes stay valid)
    def remove_program(self, code):
        code = (code or "").strip().upper()
        if code == "":
            return Error("Program code required")
        position = self.hash_search(code)
        if position == -1:
            return Error("Program not found")
        record = self.global_array[position]
        self.hash_table.delete(code)
        self.global_array[position] = None
        self.count = self.count - 1
        return Success(record)
