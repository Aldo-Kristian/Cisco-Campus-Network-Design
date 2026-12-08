#!/usr/bin/env python3
"""Print sentence and paragraph metrics for the report prose.

The audit is descriptive, not a gate: it reports the distribution, the longest
sentences, repeated openings, and repeated transition phrases so a human can
edit the text.
"""

from __future__ import annotations

import argparse
import re
import statistics
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

REPORT_DIR = Path(__file__).resolve().parent.parent
WORD_RE = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ]+(?:[-’'][0-9A-Za-zÀ-ÖØ-öø-ÿ]+)*")
CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]*\)")
FOOTNOTE_DEF_RE = re.compile(r"^\[\^[^\]]+\]:.*$", re.MULTILINE)
FOOTNOTE_REF_RE = re.compile(r"\[\^[^\]]+\]")

ABBREVIATIONS = [
    "S.Kom.",
    "M.Sc.",
    "M.MSI.",
    "M.Si.",
    "S.T.",
    "dkk.",
    "dll.",
    "dsb.",
    "mis.",
    "hlm.",
    "vol.",
    "no.",
    "Gbr.",
    "Tbl.",
]
ABBREVIATION_TOKEN = "ABBRTOKEN"

TRANSITIONS = [
    "selain itu",
    "di sisi lain",
    "oleh karena itu",
    "dengan demikian",
    "pada dasarnya",
    "secara umum",
    "hal ini",
    "dalam hal ini",
    "sebagai contoh",
    "sementara itu",
    "namun",
    "tetapi",
    "jadi",
    "akhirnya",
]


@dataclass
class Metrics:
    path: str
    paragraphs: list[str] = field(default_factory=list)
    sentences: list[str] = field(default_factory=list)

    @property
    def words(self) -> int:
        return sum(len(WORD_RE.findall(paragraph)) for paragraph in self.paragraphs)

    @property
    def sentence_lengths(self) -> list[int]:
        return [len(WORD_RE.findall(sentence)) for sentence in self.sentences]

    @property
    def paragraph_lengths(self) -> list[int]:
        return [len(WORD_RE.findall(paragraph)) for paragraph in self.paragraphs]


def read_prose(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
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
            kept.append("")
            continue
        if stripped.startswith("#"):
            continue
        if stripped.startswith("|"):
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


def paragraphs(text: str) -> list[str]:
    blocks: list[str] = []
    for block in re.split(r"\n\s*\n", text):
        block = re.sub(r"\s+", " ", block).strip()
        if len(WORD_RE.findall(block)) >= 3:
            blocks.append(block)
    return blocks


def split_sentences(paragraph: str) -> list[str]:
    text = paragraph
    for abbreviation in ABBREVIATIONS:
        text = re.sub(
            re.escape(abbreviation),
            abbreviation.replace(".", ABBREVIATION_TOKEN),
            text,
            flags=re.IGNORECASE,
        )
    text = re.sub(r"\b(\d+)\.(\d+)\b", rf"\1{ABBREVIATION_TOKEN}\2", text)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-ÖØ-Þ“\"'(])", text)
    sentences: list[str] = []
    for part in parts:
        restored = part.replace(ABBREVIATION_TOKEN, ".")
        restored = restored.strip()
        if len(WORD_RE.findall(restored)) >= 2:
            sentences.append(restored)
    return sentences


def analyze(path: Path) -> Metrics:
    text = read_prose(path)
    metrics = Metrics(str(path))
    for paragraph in paragraphs(text):
        metrics.paragraphs.append(paragraph)
        metrics.sentences.extend(split_sentences(paragraph))
    return metrics


def percentile(values: list[int], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round(fraction * (len(ordered) - 1))))
    return float(ordered[index])


def render(metrics: Metrics) -> str:
    sentence_lengths = metrics.sentence_lengths
    paragraph_lengths = metrics.paragraph_lengths
    lines = [f"== prose_audit.py: {metrics.path} =="]

    lines.append(f"Kata            : {metrics.words}")
    lines.append(f"Paragraf        : {len(metrics.paragraphs)}")
    lines.append(f"Kalimat         : {len(metrics.sentences)}")

    if sentence_lengths:
        mean = statistics.mean(sentence_lengths)
        lines.append(f"Rata-rata kalimat: {mean:.1f} kata")
        lines.append(
            "Median / p90 / maks: "
            f"{statistics.median(sentence_lengths):.1f} / "
            f"{percentile(sentence_lengths, 0.9):.1f} / "
            f"{max(sentence_lengths)}"
        )
        if len(sentence_lengths) > 1:
            lines.append(
                f"Simpangan baku   : {statistics.pstdev(sentence_lengths):.1f}"
            )
        long_30 = sum(length > 30 for length in sentence_lengths)
        long_40 = sum(length > 40 for length in sentence_lengths)
        lines.append(
            f"Kalimat >30 kata : {long_30} ({long_30 / len(sentence_lengths):.0%})"
        )
        lines.append(
            f"Kalimat >40 kata : {long_40} ({long_40 / len(sentence_lengths):.0%})"
        )

        buckets = [(1, 10), (11, 20), (21, 30), (31, 40), (41, 50), (51, 10**9)]
        lines.append("Sebaran panjang kalimat:")
        for low, high in buckets:
            count = sum(low <= length <= high for length in sentence_lengths)
            label = f"{low}-{high}" if high < 10**9 else f"{low}+"
            lines.append(f"  {label:>7} kata: {count}")

        longest = sorted(zip(sentence_lengths, metrics.sentences), reverse=True)[:5]
        lines.append("Kalimat terpanjang:")
        for length, sentence in longest:
            preview = sentence if len(sentence) <= 90 else sentence[:87] + "..."
            lines.append(f"  {length:>3} kata: {preview}")

    if paragraph_lengths:
        lines.append(
            "Panjang paragraf (rata/median/maks): "
            f"{statistics.mean(paragraph_lengths):.1f} / "
            f"{statistics.median(paragraph_lengths):.1f} / "
            f"{max(paragraph_lengths)}"
        )
        over = sum(length > 120 for length in paragraph_lengths)
        lines.append(f"Paragraf >120 kata: {over}")

    openings = Counter(
        " ".join(WORD_RE.findall(sentence)[:2]).lower()
        for sentence in metrics.sentences
        if len(WORD_RE.findall(sentence)) >= 2
    )
    repeated = [(opening, count) for opening, count in openings.items() if count >= 3]
    repeated.sort(key=lambda item: (-item[1], item[0]))
    if repeated:
        lines.append("Pembuka kalimat berulang:")
        for opening, count in repeated[:10]:
            lines.append(f"  {count}x {opening}")
    else:
        lines.append("Pembuka kalimat berulang: tidak ada (ambang 3)")

    starts = Counter()
    for sentence in metrics.sentences:
        lowered = sentence.lower()
        for transition in TRANSITIONS:
            if lowered.startswith(transition):
                starts[transition] += 1
                break
    if starts:
        lines.append("Frasa transisi di awal kalimat:")
        for phrase, count in starts.most_common():
            lines.append(f"  {count}x {phrase}")

    em_dashes = sum(sentence.count("—") for sentence in metrics.sentences)
    lines.append(f"Em dash         : {em_dashes}")

    return "\n".join(lines) + "\n"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help="Markdown/Quarto files (default: chapters/*.qmd)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    paths = args.paths or sorted((REPORT_DIR / "chapters").glob("*.qmd"))
    if not paths:
        print("Tidak ada berkas untuk diaudit.", file=sys.stderr)
        return 1

    missing = [path for path in paths if not path.is_file()]
    if missing:
        for path in missing:
            print(f"Berkas tidak ditemukan: {path}", file=sys.stderr)
        return 1

    metrics = [analyze(path) for path in paths]
    for index, item in enumerate(metrics):
        if index:
            print()
        print(render(item).rstrip())

    if len(metrics) > 1:
        combined = Metrics("gabungan")
        for item in metrics:
            combined.paragraphs.extend(item.paragraphs)
            combined.sentences.extend(item.sentences)
        print()
        print(render(combined).rstrip())

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
