"""Hash table with separate chaining, built by hand (no Python dict).

M = 7 buckets. Each bucket is a list of entries (code, array position).
The hash index is the sum of the ASCII codes of the code, MOD M.
The same class is used for the program list (key: program code) and the account list (key: user ID).
"""

M = 7                               # number of buckets


def hash_index(code, buckets=M):
    """Convert a key into a bucket number using ASCII summation."""
    total = 0
    for ch in code:
        total = total + ord(ch)
    return total % buckets          # an index from 0 to buckets - 1


class Entry:
    """One entry of a bucket list: the key and the position of its record in the array."""

    def __init__(self, code, position):
        self.code = code
        self.position = position

    def __repr__(self):
        return "%s -> %d" % (self.code, self.position)


class HashTable:
    def __init__(self, buckets=M):
        self.buckets = buckets
        self.table = [[] for _ in range(buckets)]    # one empty list (bucket) per hash index
        self.last_probes = 0                         # entries examined by the last search

    def contains(self, code):
        """Duplicate check: scan the bucket list of the code (does not change last_probes)."""
        i = hash_index(code, self.buckets)
        for entry in self.table[i]:
            if entry.code == code:
                return True
        return False

    def insert(self, code, position):
        """Add an entry (code, position) to the bucket list. Returns False for a duplicate code."""
        if self.contains(code):
            return False
        i = hash_index(code, self.buckets)
        self.table[i].append(Entry(code, position))
        return True

    def search(self, code):
        """Return the array position of the code, or -1 if not found. Counts the entries examined."""
        probes = 0
        i = hash_index(code, self.buckets)
        for entry in self.table[i]:
            probes = probes + 1
            if entry.code == code:
                self.last_probes = probes
                return entry.position
        self.last_probes = probes
        return -1

    def delete(self, code):
        """Remove the entry of the code from its bucket list. Returns False if it is not there."""
        i = hash_index(code, self.buckets)
        for k in range(len(self.table[i])):
            if self.table[i][k].code == code:
                self.table[i].pop(k)
                return True
        return False

    def entry_count(self):
        total = 0
        for bucket in self.table:
            total = total + len(bucket)
        return total

    def load_factor(self):
        return self.entry_count() / self.buckets

    def bucket_view(self):
        """Text lines for showing every bucket and its entries (used by FR-8 in Week 15)."""
        lines = []
        for i in range(self.buckets):
            entries = ", ".join(repr(e) for e in self.table[i])
            lines.append("Bucket %d: [%s]" % (i, entries))
        return lines
