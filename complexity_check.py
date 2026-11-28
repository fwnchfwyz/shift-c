"""Operation counts compared with the expected complexity (Section 9.1 of the proposal).

Run:  python complexity_check.py
It counts the entries examined (probes) by hash searches and the array positions read by the listing,
prints the results, and writes reports/complexity_results.csv. The random program codes use a fixed
seed, so the numbers are the same every time.
"""

import csv
import os
import random

from hash_table import HashTable, hash_index, M
from tracker import SlotTracker

SEED = 2026
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
SIZES = [5, 10, 50, 100, 500, 1000, 5000]


def random_code(rng):
    return "".join(rng.choice(LETTERS) for _ in range(5))


def unique_codes(n, rng, bucket=None, buckets=M):
    """n distinct random codes. With bucket given, every code hashes to that bucket."""
    codes = []
    seen = set()
    while len(codes) < n:
        code = random_code(rng)
        if code in seen:
            continue
        if bucket is not None and hash_index(code, buckets) != bucket:
            continue
        seen.add(code)
        codes.append(code)
    return codes


def probe_experiment(n, buckets, rng):
    """Insert n codes, then search every one (found) and 200 new codes (not found)."""
    table = HashTable(buckets)
    codes = unique_codes(n, rng, buckets=buckets)
    scanned = 0
    for position, code in enumerate(codes):
        scanned += len(table.table[hash_index(code, buckets)])      # entries scanned by the duplicate check
        table.insert(code, position)
    found = []
    for code in codes:
        table.search(code)
        found.append(table.last_probes)
    others = [c for c in unique_codes(200, rng, buckets=buckets) if c not in set(codes)]
    missing = []
    for code in others:
        table.search(code)
        missing.append(table.last_probes)
    return {
        "n": n, "buckets": buckets, "load": n / buckets,
        "avg_found": sum(found) / len(found), "max_found": max(found),
        "avg_missing": sum(missing) / len(missing),
        "avg_insert_scan": scanned / n,
    }


def worst_case(n, rng):
    """All n codes share one bucket: the last one inserted needs n probes."""
    table = HashTable()
    codes = unique_codes(n, rng, bucket=3)
    for position, code in enumerate(codes):
        table.insert(code, position)
    table.search(codes[-1])
    last = table.last_probes
    total = 0
    for code in codes:
        table.search(code)
        total += table.last_probes
    return {"n": n, "probes_last": last, "avg": total / n}


class CountingList(list):
    """A list that counts how many times an element is read by index."""
    reads = 0

    def __getitem__(self, index):
        self.reads += 1
        return super().__getitem__(index)


def listing_reads(n, rng):
    t = SlotTracker()
    t.global_array = CountingList()
    for code in unique_codes(n, rng):
        t.add_program(code, "Program " + code, 100, 10)
    t.global_array.reads = 0
    t.list_programs()
    return t.global_array.reads


def run_all():
    rng = random.Random(SEED)
    fixed = [probe_experiment(n, M, rng) for n in SIZES]
    scaled = [probe_experiment(n, max(M, n), rng) for n in SIZES]
    worst = [worst_case(n, rng) for n in (5, 10, 50, 100, 500)]
    listing = [(n, listing_reads(n, rng)) for n in (5, 10, 100, 1000, 5000)]
    return fixed, scaled, worst, listing


def print_report(fixed, scaled, worst, listing):
    print("Shift+C complexity check (seed %d)\n" % SEED)
    print("A. Search with the proposal's design: 7 buckets, random 5-letter codes")
    print("     n  load n/7  avg probes (found)  max  avg probes (not found)  theory 1+load/2")
    for r in fixed:
        print("%6d  %8.2f  %18.2f  %3d  %22.2f  %15.2f" % (
            r["n"], r["load"], r["avg_found"], r["max_found"], r["avg_missing"], 1 + r["load"] / 2))
    print("\nB. Same search if the table had as many buckets as programs (buckets = n)")
    print("     n  buckets  load  avg probes (found)  max  avg probes (not found)")
    for r in scaled:
        print("%6d  %7d  %4.2f  %18.2f  %3d  %22.2f" % (
            r["n"], r["buckets"], r["load"], r["avg_found"], r["max_found"], r["avg_missing"]))
    print("\nC. Worst case: every code in the same bucket")
    print("     n  probes for the last code  average probes")
    for r in worst:
        print("%6d  %24d  %14.1f" % (r["n"], r["probes_last"], r["avg"]))
    print("\nD. Listing programs: array positions read for one list_programs call")
    print("     n  positions read")
    for n, reads in listing:
        print("%6d  %14d" % (n, reads))


def save_csv(fixed, scaled, worst, listing, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Experiment", "n", "Buckets", "Load factor", "Avg probes (found)", "Max probes (found)",
                    "Avg probes (not found)", "Other"])
        for r in fixed:
            w.writerow(["A: 7 buckets", r["n"], r["buckets"], round(r["load"], 2), round(r["avg_found"], 2),
                        r["max_found"], round(r["avg_missing"], 2), ""])
        for r in scaled:
            w.writerow(["B: buckets = n", r["n"], r["buckets"], round(r["load"], 2), round(r["avg_found"], 2),
                        r["max_found"], round(r["avg_missing"], 2), ""])
        for r in worst:
            w.writerow(["C: worst case", r["n"], M, round(r["n"] / M, 2), round(r["avg"], 1), r["probes_last"], "",
                        "all codes in one bucket"])
        for n, reads in listing:
            w.writerow(["D: listing", n, "", "", "", "", "", "positions read = %d" % reads])


def main():
    results = run_all()
    print_report(*results)
    save_csv(*results, os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports", "complexity_results.csv"))
    print("\nSaved: reports/complexity_results.csv")


if __name__ == "__main__":
    main()
