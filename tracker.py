# Program list using a linear array and separate-chaining hash table (FR-1 to FR-8)

from models import ProgramRecord, Success, Error, Message, clean_text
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

    # FR-1: add a new program
    def add_program(self, code, name, total_slots, slots_taken):
        code = clean_text(code).upper()
        name = clean_text(name)
        if code == "" or name == "":
            return Error("Required field missing")
        if not _is_whole_number(total_slots) or not _is_whole_number(slots_taken):
            return Error("Slots must be whole numbers")
        if total_slots < 1 or slots_taken < 0 or slots_taken > total_slots:
            return Error("Invalid slot values")
        if self.hash_table.contains(code):
            return Error("Duplicate program code")

        record = ProgramRecord(code, name, total_slots, slots_taken)
        position = len(self.global_array)
        self.global_array.append(record)
        self.hash_table.insert(code, position)
        self.count = self.count + 1
        return Success(record)

    def hash_search(self, code):
        return self.hash_table.search(code)

    # FR-3: search program by code
    def find_program(self, code):
        code = clean_text(code).upper()
        if code == "":
            return Error("Program code required")
        position = self.hash_search(code)
        if position == -1:
            return Error("Program not found")
        return Success(self.global_array[position])

    # FR-2: update slots taken
    def update_slots_taken(self, code, new_taken):
        code = clean_text(code).upper()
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

    # FR-4: remove program (leave None so existing array indices stay valid)
    def remove_program(self, code):
        code = clean_text(code).upper()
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

    # FR-5 and FR-6: traverse array, optionally hide Full programs, and track most remaining slots
    def list_programs(self, available_only=False):
        items = []
        best = None
        for position in range(len(self.global_array)):
            record = self.global_array[position]
            if record is not None:
                if available_only is False or record.status != "Full":
                    items.append(record)
                    if best is None or record.remaining_slots > best.remaining_slots:
                        best = record
        if len(items) == 0:
            return Message("No programs to display")
        return Success((items, best))

    # FR-8: display buckets, load factor, and last search probe count
    def view_hash_table(self):
        lines = self.hash_table.bucket_view()
        lines.append("Load factor: %d records / %d buckets = %.2f" % (
            self.hash_table.entry_count(), self.hash_table.buckets, self.hash_table.load_factor()))
        lines.append("Entries examined by the last search: %d" % self.hash_table.last_probes)
        return lines
    