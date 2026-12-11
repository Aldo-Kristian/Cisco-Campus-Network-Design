"""Regression tests for the campus-name rule in check_report_en.py."""

import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_report_en as checker


def make_records(*lines: str) -> list[tuple[Path, int, str]]:
    return [
        (Path("fixture.tex"), number, checker.strip_comment(line))
        for number, line in enumerate(lines, start=1)
    ]


class ForbiddenCodeTest(unittest.TestCase):
    def scan(self, *lines: str) -> list[str]:
        errors: list[str] = []
        checker.check_forbidden_codes(make_records(*lines), errors)
        return errors

    def test_bare_and_hyphenated_v_codes_fail(self) -> None:
        for line in ("V21", "V-21", "FR-3", "V6-16"):
            with self.subTest(line=line):
                errors = self.scan(line)
                self.assertTrue(
                    any("forbidden code" in error for error in errors),
                    msg=f"expected a forbidden code in {errors!r}",
                )

    def test_current_interface_names_pass(self) -> None:
        errors = self.scan("F0/1 and VLAN 95 are current names.")
        self.assertEqual(errors, [])


class CampusNameTest(unittest.TestCase):
    def scan(self, *lines: str) -> list[str]:
        errors: list[str] = []
        checker.check_forbidden_strings(make_records(*lines), errors)
        return errors

    def test_current_campus_names_pass(self) -> None:
        errors = self.scan(
            "Kampus Batam and Kampus Tanjungpinang host the two sites.",
            "Batam and Tanjungpinang are used in tables.",
            "Campus Batam is not an old campus letter.",
            "The Kampus Asrama SSID is current.",
        )
        self.assertEqual(errors, [])

    def test_old_campus_letters_fail(self) -> None:
        cases = {
            "Kampus A": "forbidden campus name 'Kampus A'",
            "Kampus B": "forbidden campus name 'Kampus B'",
            "Campus A": "forbidden campus name 'Campus A'",
            "Campus B": "forbidden campus name 'Campus B'",
        }
        for line, expected in cases.items():
            with self.subTest(line=line):
                errors = self.scan(line)
                self.assertTrue(
                    any(expected in error for error in errors),
                    msg=f"expected {expected!r} in {errors!r}",
                )

    def test_report_sources_pass_forbidden_checks(self) -> None:
        records = checker.read_records(checker.source_files())
        errors: list[str] = []
        checker.check_forbidden_strings(records, errors)
        checker.check_forbidden_codes(records, errors)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
