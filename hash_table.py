# Separate-chaining hash table (M = 7 buckets, no built-in dict)

M = 7


def hash_index(code, buckets=M):
    # Compute bucket index using sum of ASCII values modulo M
    total = 0
    for ch in code:
        total = total + ord(ch)
    return total % buckets


class Entry:
    # Stores key and its corresponding index in the record array
    def __init__(self, code, position):
        self.code = code
        self.position = position

    def __repr__(self):
        return "%s -> %d" % (self.code, self.position)


class HashTable:
    def __init__(self, buckets=M):
        self.buckets = buckets
        self.table = [[] for _ in range(buckets)]
        self.last_probes = 0

    def contains(self, code):
        # Check if key already exists in its bucket
        i = hash_index(code, self.buckets)
        for entry in self.table[i]:
            if entry.code == code:
                return True
        return False

    def insert(self, code, position):
        # Insert new entry if key is not a duplicate
        if self.contains(code):
            return False
        i = hash_index(code, self.buckets)
        self.table[i].append(Entry(code, position))
        return True

    def search(self, code):
        # Look up key and return array index (-1 if missing), recording probes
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
        # Remove entry from its bucket chain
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
        # Format all buckets and their entries for display (FR-8)
        lines = []
        for i in range(self.buckets):
            entries = ", ".join(repr(e) for e in self.table[i])
            lines.append("Bucket %d: [%s]" % (i, entries))
        return lines
