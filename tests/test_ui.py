"""Checks for the screen layout (banner, aligned table) and the masked password prompt."""

import io
import sys
import types
import unittest
from unittest import mock

import ui
from models import ProgramRecord
from tracker import SlotTracker


class TestTable(unittest.TestCase):
    def setUp(self):
        t = SlotTracker()
        t.add_program("BSCPE", "BS Computer Engineering", 40, 32)
        t.add_program("BSIT", "BS Information Technology", 50, 47)
        t.add_program("BSCS", "BS Computer Science", 30, 30)
        self.records = [r for r in t.global_array if r]

    def test_all_lines_have_the_same_width(self):
        lines = ui.table_lines(self.records)
        self.assertEqual(len({len(line) for line in lines}), 1)

    def test_header_divider_and_rows(self):
        lines = ui.table_lines(self.records)
        self.assertTrue(lines[0].startswith("CODE"))
        self.assertEqual(set(lines[1]), {"-"})
        self.assertEqual(len(lines), 2 + len(self.records))
        self.assertTrue(lines[2].startswith("BSCPE"))
        self.assertIn("Open", lines[2])
        self.assertIn("Full", lines[4])

    def test_long_values_still_align(self):
        long = ProgramRecord("BSABCDEFGH", "A Very Long Program Name For Testing", 120, 7)
        lines = ui.table_lines([long] + self.records)
        self.assertEqual(len({len(line) for line in lines}), 1)


class TestBanner(unittest.TestCase):
    def test_banner(self):
        lines = ui.banner_lines()
        self.assertTrue(any("SHIFT+C" in line for line in lines))
        self.assertEqual(len(lines[0]), ui.WIDTH)
        self.assertEqual(len(lines[-1]), ui.WIDTH)


class TestMaskedInput(unittest.TestCase):
    def test_windows_terminal_shows_stars_and_handles_backspace(self):
        keys = iter(["a", "b", "\b", "c", "\xe0", "H", "\r"])     # type a b, backspace, c, an arrow key, Enter
        fake_msvcrt = types.SimpleNamespace(getwch=lambda: next(keys))
        fake_stdin = types.SimpleNamespace(isatty=lambda: True)
        out = io.StringIO()
        with mock.patch.dict(sys.modules, {"msvcrt": fake_msvcrt}), \
                mock.patch.object(ui.sys, "platform", "win32"), \
                mock.patch.object(ui.sys, "stdin", fake_stdin), \
                mock.patch.object(ui.sys, "stdout", out):
            password = ui.masked_input("Password: ")
        self.assertEqual(password, "ac")
        self.assertEqual(out.getvalue(), "Password: **\b \b*\n")

    def test_ctrl_c_raises(self):
        keys = iter(["\x03"])
        fake_msvcrt = types.SimpleNamespace(getwch=lambda: next(keys))
        fake_stdin = types.SimpleNamespace(isatty=lambda: True)
        with mock.patch.dict(sys.modules, {"msvcrt": fake_msvcrt}), \
                mock.patch.object(ui.sys, "platform", "win32"), \
                mock.patch.object(ui.sys, "stdin", fake_stdin), \
                mock.patch.object(ui.sys, "stdout", io.StringIO()):
            with self.assertRaises(KeyboardInterrupt):
                ui.masked_input()

    def test_other_systems_use_getpass(self):
        with mock.patch.object(ui.sys, "platform", "linux"), \
                mock.patch.object(ui.getpass, "getpass", return_value="secret") as gp:
            self.assertEqual(ui.masked_input("Password: "), "secret")
            gp.assert_called_once_with("Password: ")


if __name__ == "__main__":
    unittest.main()
