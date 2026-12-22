"""Regression tests for check_report_en.py."""

import tempfile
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

    def test_building_ssid_passes_but_bare_label_fails(self) -> None:
        errors = self.scan("Kampus-Mahasiswa-F1 and Kampus-Mahasiswa-F4.")
        self.assertEqual(errors, [])
        for line in ("F1", "F4"):
            with self.subTest(line=line):
                errors = self.scan(line)
                self.assertTrue(
                    any("old faculty label" in error for error in errors),
                    msg=f"expected an old faculty label in {errors!r}",
                )


class FigureCountTest(unittest.TestCase):
    def scan(self, count: int) -> list[str]:
        errors: list[str] = []
        lines = [r"\topologyfigure{path}{caption}{label}{source}"] * count
        checker.check_figure_count(make_records(*lines), errors)
        return errors

    def test_three_figures_accepted(self) -> None:
        self.assertEqual(self.scan(3), [])

    def test_other_figure_counts_rejected(self) -> None:
        for count in (0, 1, 2, 4):
            with self.subTest(count=count):
                errors = self.scan(count)
                self.assertTrue(
                    any("expected exactly 3 figures" in error for error in errors),
                    msg=f"expected a figure-count error for {count}, got {errors!r}",
                )


class PageRangeTest(unittest.TestCase):
    def test_bounds_are_ten_to_seventeen(self) -> None:
        self.assertEqual((checker.MIN_PAGES, checker.MAX_PAGES), (10, 17))

    def test_page_range_accepts_and_rejects(self) -> None:
        for pages in (10, 14, 17):
            with self.subTest(pages=pages):
                self.assertIsNone(checker.page_count_error(pages))
        for pages in (9, 18):
            with self.subTest(pages=pages):
                self.assertIsNotNone(checker.page_count_error(pages))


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

    def test_current_ssids_pass(self) -> None:
        errors = self.scan(
            "The laptop joins Kampus-Mahasiswa.",
            "A guest on Kampus-Tamu reaches the public portal.",
            "Kampus-Staf and Kampus-Asrama are current SSIDs.",
        )
        self.assertEqual(errors, [])

    def test_historical_city_prefixed_ssids_fail(self) -> None:
        for ssid in (
            "Batam-Mahasiswa",
            "Tanjungpinang-Mahasiswa",
            "Batam-Staf",
            "Tanjungpinang-Staf",
            "Batam-Tamu",
            "Tanjungpinang-Tamu",
            "Batam-Asrama",
            "Tanjungpinang-Asrama",
        ):
            with self.subTest(ssid=ssid):
                errors = self.scan(f"The laptop joins {ssid}.")
                expected = f"forbidden string {ssid!r}"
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


class FaultEvidenceTest(unittest.TestCase):
    def test_repository_fault_evidence_exists(self) -> None:
        self.assertEqual(checker.missing_fault_evidence(), [])

    def test_missing_fault_evidence_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "screenshots").mkdir()
            missing = checker.missing_fault_evidence(root)
            self.assertEqual(len(missing), 20)


if __name__ == "__main__":
    unittest.main()
