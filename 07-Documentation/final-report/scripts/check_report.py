#!/usr/bin/env python3
"""Check the Jaringan Terapan report sources for structure and claim hygiene.

Draft mode checks the sections that exist while the report is being written.
Final mode adds the whole-report checks: placeholders, empty headings, total
word count, and appendix references.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

REPORT_DIR = Path(__file__).resolve().parent.parent
CHAPTERS_DIR = REPORT_DIR / "chapters"
APPENDICES_DIR = REPORT_DIR / "appendices"

BAB1_HEADINGS = [
    "1.1 Latar Belakang",
    "1.2 Kebutuhan Bisnis dan Pengguna Akhir",
    "1.3 Kapasitas",
    "1.4 Pemilihan Perangkat",
    "1.5 Rumusan Masalah",
    "1.6 Pertanyaan Penelitian",
    "1.7 Tujuan dan Manfaat",
    "1.8 Ruang Lingkup",
    "1.9 Sistematika Penulisan",
]

REQUIRED_CHAPTER_FILES = [
    "01-bab1.qmd",
    "02-bab2.qmd",
    "03-bab3.qmd",
    "04-bab4.qmd",
    "05-bab5.qmd",
]

FORBIDDEN_CLAIMS = [
    (r"\bVerified\b", "klaim 'Verified'"),
    (r"\bberhasil\s+diuji\b", "klaim 'berhasil diuji'"),
    (r"\blulus\s+pengujian\b", "klaim 'lulus pengujian'"),
    (r"\bterbukti\b", "klaim 'terbukti'"),
    (r"\bberhasil\b(?!\s+diuji)", "klaim keberhasilan"),
]

LEGACY_LABELS = ["3TIMA-WLC", "3TIMA-Corporate", "3TIMA-Guest"]

PLACEHOLDER_PATTERN = re.compile(
    r"\b(?:TODO|FIXME|TBD)\b|Placeholder|lorem ipsum", re.IGNORECASE
)

HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t]*$", re.MULTILINE)
EMPTY_HEADING_RE = re.compile(r"^#{1,6}[ \t]*$", re.MULTILINE)
FOOTNOTE_DEF_RE = re.compile(r"^\[\^[^\]]+\]:.*$", re.MULTILINE)
CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]*\)")
FOOTNOTE_REF_RE = re.compile(r"\[\^[^\]]+\]")
WORD_RE = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ]+(?:[-’'][0-9A-Za-zÀ-ÖØ-öø-ÿ]+)*")

CLAUSE_SPLIT_RE = re.compile(
    r"[.;:!?]|\b(?:tetapi|namun|melainkan|sedangkan)\b", re.IGNORECASE
)
LEGACY_NOTE_RE = re.compile(
    r"pemetaan\s+label\s+lama|dipetakan\s+dari\s+label\s+lama", re.IGNORECASE
)


@dataclass
class Result:
    name: str
    status: str
    detail: str = ""


@dataclass
class Report:
    mode: str
    results: list[Result] = field(default_factory=list)

    def add(self, name: str, ok: bool, detail: str = "") -> None:
        self.results.append(Result(name, "PASS" if ok else "FAIL", detail))

    def info(self, name: str, detail: str) -> None:
        self.results.append(Result(name, "INFO", detail))

    @property
    def failures(self) -> list[Result]:
        return [result for result in self.results if result.status == "FAIL"]

    def render(self) -> str:
        lines = [f"== check_report.py ({self.mode}) =="]
        for result in self.results:
            line = f"[{result.status}] {result.name}"
            if result.detail:
                line += f": {result.detail}"
            lines.append(line)
        failed = len(self.failures)
        passed = sum(result.status == "PASS" for result in self.results)
        lines.append("")
        lines.append(
            f"Ringkasan: {passed} lulus, {failed} gagal, "
            f"{len(self.results) - passed - failed} info"
        )
        return "\n".join(lines)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def chapter_files() -> list[Path]:
    if not CHAPTERS_DIR.is_dir():
        return []
    return sorted(CHAPTERS_DIR.glob("*.qmd"))


def combined_source() -> tuple[str, dict[str, str]]:
    sources: dict[str, str] = {}
    parts: list[str] = []
    for path in chapter_files():
        text = read(path)
        sources[path.name] = text
        parts.append(text)
    return "\n\n".join(parts), sources


def hygiene_sources(sources: dict[str, str]) -> dict[str, str]:
    merged = dict(sources)
    if APPENDICES_DIR.is_dir():
        for path in sorted(APPENDICES_DIR.glob("*.qmd")):
            merged[f"appendices/{path.name}"] = read(path)
    return merged


def headings(text: str) -> list[tuple[int, str, int, int]]:
    result: list[tuple[int, str, int, int]] = []
    for match in HEADING_RE.finditer(text):
        result.append(
            (len(match.group(1)), match.group(2).strip(), match.start(), match.end())
        )
    return result


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def matches_heading(title: str, prefix: str) -> bool:
    wanted = normalize(prefix)
    return re.match(rf"{re.escape(wanted)}(?=\b|$)", normalize(title)) is not None


def has_heading(text: str, prefix: str) -> bool:
    for _, title, _, _ in headings(text):
        if matches_heading(title, prefix):
            return True
    return False


def section_body(text: str, prefix: str) -> str | None:
    found = headings(text)
    for index, (level, title, _, end) in enumerate(found):
        if not matches_heading(title, prefix):
            continue
        finish = len(text)
        for next_level, _, next_start, _ in found[index + 1 :]:
            if next_level <= level:
                finish = next_start
                break
        return text[end:finish]
    return None


def prose_text(text: str) -> str:
    text = CODE_FENCE_RE.sub(" ", text)
    text = HTML_COMMENT_RE.sub(" ", text)
    text = FOOTNOTE_DEF_RE.sub(" ", text)
    text = IMAGE_RE.sub(" ", text)
    text = LINK_RE.sub(r"\1", text)
    text = FOOTNOTE_REF_RE.sub(" ", text)

    kept: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            continue
        if stripped.startswith("|"):
            continue
        if stripped.startswith(":"):
            # Pandoc table caption lines are titles, not narrative prose.
            continue
        if re.fullmatch(r"[-*_]{3,}", stripped):
            continue
        if stripped.startswith(">"):
            stripped = stripped.lstrip("> ").strip()
        stripped = re.sub(r"^[-*+]\s+", "", stripped)
        stripped = re.sub(r"^\d+[.)]\s+", "", stripped)
        kept.append(stripped)
    text = "\n".join(kept)
    text = re.sub(r"[*_`~]", "", text)
    return text


def word_count(text: str) -> int:
    return len(WORD_RE.findall(prose_text(text)))


def is_negated(line: str, match_start: int) -> bool:
    clause = CLAUSE_SPLIT_RE.split(line[:match_start])[-1]
    if re.search(r"bukan\s+hanya", clause, re.IGNORECASE):
        return False
    if re.search(r"tidak\s+dapat\s+dipungkiri", clause, re.IGNORECASE):
        return False
    return (
        re.search(
            r"\b(?:tidak|belum|bukan|tanpa)\b[^.;:!?]{0,25}$",
            clause,
            re.IGNORECASE,
        )
        is not None
    )


def find_forbidden_claims(sources: dict[str, str]) -> list[str]:
    findings: list[str] = []
    for name, text in sources.items():
        for lineno, line in enumerate(text.splitlines(), start=1):
            for pattern, label in FORBIDDEN_CLAIMS:
                for match in re.finditer(pattern, line, re.IGNORECASE):
                    if is_negated(line, match.start()):
                        continue
                    snippet = line.strip()
                    if len(snippet) > 110:
                        snippet = snippet[:107] + "..."
                    findings.append(f"{name}:{lineno}: {label}: {snippet}")
    return findings


def find_legacy_labels(sources: dict[str, str]) -> list[str]:
    findings: list[str] = []
    for name, text in sources.items():
        for lineno, line in enumerate(text.splitlines(), start=1):
            if LEGACY_NOTE_RE.search(line):
                continue
            for label in LEGACY_LABELS:
                if label in line:
                    snippet = line.strip()
                    if len(snippet) > 110:
                        snippet = snippet[:107] + "..."
                    findings.append(f"{name}:{lineno}: {label}: {snippet}")
    return findings


def find_placeholders(sources: dict[str, str]) -> list[str]:
    findings: list[str] = []
    for name, text in sources.items():
        for lineno, line in enumerate(text.splitlines(), start=1):
            if PLACEHOLDER_PATTERN.search(line):
                findings.append(f"{name}:{lineno}: {line.strip()}")
    return findings


def find_empty_headings(sources: dict[str, str]) -> list[str]:
    findings: list[str] = []
    for name, text in sources.items():
        for match in EMPTY_HEADING_RE.finditer(text):
            lineno = text[: match.start()].count("\n") + 1
            findings.append(f"{name}:{lineno}")
    return findings


def find_unresolved_appendices(sources: dict[str, str]) -> list[str]:
    references: set[str] = set()
    for text in sources.values():
        for match in re.finditer(r"\bLampiran\s+([A-Za-z0-9]+)\b", text, re.IGNORECASE):
            references.add(match.group(1))

    if not references:
        return []

    appendix_text = ""
    if APPENDICES_DIR.is_dir():
        for path in sorted(APPENDICES_DIR.glob("*.qmd")):
            appendix_text += "\n" + read(path)

    unresolved: list[str] = []
    for reference in sorted(references):
        pattern = re.compile(
            rf"^#+\s+Lampiran\s+{re.escape(reference)}\b|"
            rf"Lampiran\s+{re.escape(reference)}\s*:",
            re.IGNORECASE | re.MULTILINE,
        )
        if not pattern.search(appendix_text):
            unresolved.append(f"Lampiran {reference}")
    return unresolved


def check_common(report: Report, sources: dict[str, str], draft: bool) -> None:
    bab1_text = sources.get("01-bab1.qmd", "")

    for heading in ["BAB I"] + BAB1_HEADINGS:
        present = has_heading(bab1_text, heading)
        report.add(
            f"Judul '{heading}'",
            present,
            "" if present else "belum ada di sumber",
        )

    for heading in BAB1_HEADINGS[:2]:
        body = section_body(bab1_text, heading)
        count = word_count(body or "")
        report.add(
            f"Isi '{heading}'",
            count >= 80,
            f"{count} kata" if count else "bagian kosong",
        )

    context_words = word_count(section_body(bab1_text, "1.1 Latar Belakang") or "")
    context_words += word_count(
        section_body(bab1_text, "1.2 Kebutuhan Bisnis dan Pengguna Akhir") or ""
    )
    context_ok = 1200 <= context_words <= 2000
    report.add(
        "Jumlah kata 1.1-1.2 (target 1.200-2.000)",
        context_ok,
        f"{context_words} kata",
    )

    bab1_words = word_count(bab1_text)
    report.add(
        "Jumlah kata BAB I (target 1.800-3.000)",
        1800 <= bab1_words <= 3000,
        f"{bab1_words} kata",
    )

    scan = hygiene_sources(sources)

    claims = find_forbidden_claims(scan)
    report.add(
        "Larangan klaim hasil Packet Tracer",
        not claims,
        "; ".join(claims) if claims else "tidak ada klaim terlarang",
    )

    legacy = find_legacy_labels(scan)
    report.add(
        "Larangan label kosmetik lama",
        not legacy,
        "; ".join(legacy) if legacy else "tidak ada label lama",
    )

    placeholders = find_placeholders(scan)
    if draft and placeholders:
        report.info(
            "Placeholder/TODO (wajib hilang pada --final)", "; ".join(placeholders)
        )

    empty = find_empty_headings(scan)
    if draft and empty:
        report.info("Judul kosong (wajib hilang pada --final)", "; ".join(empty))


def check_final(report: Report, sources: dict[str, str], all_text: str) -> None:
    check_common(report, sources, draft=False)

    missing_files = [
        name
        for name in REQUIRED_CHAPTER_FILES
        if name not in sources or not read(CHAPTERS_DIR / name).strip()
    ]
    report.add(
        "Berkas bab BAB I-V",
        not missing_files,
        ", ".join(missing_files) if missing_files else "semua bab tersedia",
    )

    scan = hygiene_sources(sources)
    placeholders = find_placeholders(scan)
    report.add(
        "Tidak ada TODO/placeholder",
        not placeholders,
        "; ".join(placeholders) if placeholders else "bersih",
    )

    empty = find_empty_headings(scan)
    report.add(
        "Tidak ada judul kosong",
        not empty,
        "; ".join(empty) if empty else "bersih",
    )

    total_words = word_count(all_text)
    report.add(
        "Jumlah kata laporan (target 6.000-12.000)",
        6000 <= total_words <= 12000,
        f"{total_words} kata",
    )

    unresolved = find_unresolved_appendices(sources)
    report.add(
        "Semua rujukan Lampiran terselesaikan",
        not unresolved,
        ", ".join(unresolved) if unresolved else "semua rujukan ditemukan",
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--draft", action="store_true", help="check sections in progress"
    )
    group.add_argument("--final", action="store_true", help="check the complete report")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    all_text, sources = combined_source()

    if not sources:
        print(f"FAIL: tidak ada berkas bab di {CHAPTERS_DIR}", file=sys.stderr)
        return 1

    mode = "draft" if args.draft else "final"
    report = Report(mode)
    if args.draft:
        check_common(report, sources, draft=True)
    else:
        check_final(report, sources, all_text)

    print(report.render())
    return 0 if not report.failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
