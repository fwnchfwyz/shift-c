# Console formatting helpers for banners, tables, and masked password input

import getpass
import sys

WIDTH = 46


def divider(char="-"):
    return char * WIDTH


def banner_lines():
    return [
        divider("="),
        "   SHIFT+C  |  CEIT Slot Tracker",
        "   Cavite State University",
        divider("="),
    ]


def menu_header_lines(account):
    return [
        divider("-"),
        " Welcome, %s (%s)" % (account.user_name, account.user_id),
        " Role: %s" % account.role,
        divider("-"),
    ]


def table_lines(records):
    # Format program records into aligned columns
    headers = ("CODE", "PROGRAM", "TOTAL", "TAKEN", "LEFT", "STATUS")
    code_w = max([len(headers[0])] + [len(r.program_code) for r in records])
    name_w = max([len(headers[1])] + [len(r.program_name) for r in records])
    stat_w = max([len(headers[5])] + [len(r.status) for r in records])

    def row(code, name, total, taken, left, status):
        return "%s  %s  %s  %s  %s  %s" % (
            code.ljust(code_w), name.ljust(name_w), str(total).rjust(5),
            str(taken).rjust(5), str(left).rjust(5), status.ljust(stat_w))

    header = row(*headers)
    lines = [header, "-" * len(header)]
    for r in records:
        lines.append(row(r.program_code, r.program_name, r.total_slots,
                         r.slots_taken, r.remaining_slots, r.status))
    return lines


def masked_input(prompt="Password: "):
    # Mask typed password characters with * on Windows console; fallback to getpass elsewhere
    if sys.platform == "win32" and sys.stdin.isatty():
        import msvcrt
        sys.stdout.write(prompt)
        sys.stdout.flush()
        chars = []
        while True:
            ch = msvcrt.getwch()
            if ch in ("\r", "\n"):
                sys.stdout.write("\n")
                sys.stdout.flush()
                return "".join(chars)
            if ch == "\x03":
                raise KeyboardInterrupt
            if ch in ("\x00", "\xe0"):
                msvcrt.getwch()
                continue
            if ch == "\b":
                if chars:
                    chars.pop()
                    sys.stdout.write("\b \b")
                    sys.stdout.flush()
                continue
            chars.append(ch)
            sys.stdout.write("*")
            sys.stdout.flush()
    return getpass.getpass(prompt)
