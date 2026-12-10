"""Regression tests for the campus-name rule in check_report_en.py."""

import unittest
from pathlib import Path

import check_report_en as checker


def make_records(*lines: str) -> list[tuple[Path, int, str]]:
    return [
        (Path("fixture.tex"), number, checker.strip_comment(line))
        for number, line in enumerate(lines, start=1)
    ]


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
