"""Scan .qmd hoofdstukbestanden op restanten van de oude slide-stijl.

Rapporteert per bestand:
- koppen (##/###/####) met te weinig inhoud eronder (minder dan twee blokken
  EN minder dan ~120 tekens gewone tekst),
- `` ```text ``-pseudo-blokken,
- ``---``-scheiders die niet op een sectiegrens staan.

De score is een vuistregel, geen wet: koppen die als "dun" worden gemarkeerd
verdienen een blik, niet automatisch een verwijdering.

Gebruik:
    uv run scripts/check_book_style.py [bestand.qmd ...]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

HEADING = re.compile(r"^(#{1,6})\s+(.+)$")
MIN_BLOCKS = 2  # minimaal aantal blokken (alinea's, lijsten, code) onder een kop
MIN_CHARS = 120  # minimaal aantal tekens gewone tekst onder een kop

EXCLUDE = {"index.qmd", "11_colofoon.qmd"}


def analyse_slice(lines: list[str]) -> tuple[int, int]:
    """Geef (aantal blokken, aantal tekens gewone tekst) voor een stuk inhoud."""
    blocks = 0
    chars = 0
    in_fence = False
    current_block: list[str] = []

    def flush() -> None:
        nonlocal blocks, chars
        text = " ".join(current_block).strip()
        if text:
            blocks += 1
            chars += len(text)
        current_block.clear()

    for raw in lines:
        stripped = raw.strip()
        if stripped.startswith("```"):
            flush()
            if in_fence:
                in_fence = False
            else:
                in_fence = True
                blocks += 1  # een codeblok telt als blok
            continue
        if in_fence:
            continue
        if stripped == "---":
            flush()
            continue
        if not stripped:
            flush()
            continue
        current_block.append(stripped)
    flush()

    return blocks, chars


def parse(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()

    # YAML-frontmatter overslaan: de eerste twee ``---``-regels zijn delimiters.
    start = 1
    if lines and lines[0].strip() == "---":
        try:
            start = 1 + next(
                i for i, l in enumerate(lines[1:], start=1) if l.strip() == "---"
            )
        except StopIteration:
            start = len(lines)

    thin_headings: list[tuple[int, str]] = []
    text_blocks = 0
    bad_separators = 0

    in_fence = False
    heading_stack: list[tuple[int, int, str]] = []  # (level, regel, titel)
    section_content: dict[int, list[str]] = {}

    def close_headings(upto_level: int) -> None:
        while heading_stack and heading_stack[-1][0] >= upto_level:
            level, start, title = heading_stack.pop()
            content = section_content.pop(start, [])
            blocks, chars = analyse_slice(content)
            if blocks < MIN_BLOCKS and chars < MIN_CHARS:
                thin_headings.append((start, f"{'#' * level} {title}"))

    for i, raw in enumerate(lines[start:], start=start + 1):
        stripped = raw.strip()

        if stripped.startswith("```"):
            if not in_fence:
                if stripped[3:].strip() == "text":
                    text_blocks += 1
            in_fence = not in_fence
        if in_fence:
            if heading_stack:
                section_content.setdefault(heading_stack[-1][1], []).append(raw)
            continue

        m = HEADING.match(stripped)
        if m:
            level = len(m.group(1))
            close_headings(level)
            heading_stack.append((level, i, m.group(2)))
            continue

        if stripped == "---":
            # Een scheider hoort direct gevolgd te worden door een kop (of het
            # einde van het bestand); alles daartussen is een slide-scheider.
            nxt = next((l.strip() for l in lines[i:] if l.strip()), "")
            if not nxt.startswith("#"):
                bad_separators += 1
            continue

        if heading_stack:
            section_content.setdefault(heading_stack[-1][1], []).append(stripped)

    close_headings(1)

    return {
        "thin_headings": thin_headings,
        "text_blocks": text_blocks,
        "bad_separators": bad_separators,
    }


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    if argv:
        files = [Path(a) for a in argv]
    else:
        # Alle .qmd in de root, behalve index en colofoon.
        files = sorted(
            p
            for p in ROOT.glob("*.qmd")
            if p.name not in EXCLUDE
        )

    rows = []
    for path in files:
        result = parse(path)
        score = (
            len(result["thin_headings"]) * 2
            + result["text_blocks"] * 2
            + result["bad_separators"]
        )
        rows.append((score, path.name, result))

    rows.sort(key=lambda r: (-r[0], r[1]))

    total_thin = sum(len(r[2]["thin_headings"]) for r in rows)
    total_text = sum(r[2]["text_blocks"] for r in rows)
    total_sep = sum(r[2]["bad_separators"] for r in rows)

    print(f"{'Bestand':<55} {'Score':>5} {'Koppen':>6} {'text':>5} {'---':>4}")
    print("-" * 78)
    for score, name, result in rows:
        if score == 0:
            continue
        print(
            f"{name:<55} {score:>5} {len(result['thin_headings']):>6}"
            f" {result['text_blocks']:>5} {result['bad_separators']:>4}"
        )
    print("-" * 78)
    print(
        f"Totaal: {total_thin} dunne koppen, {total_text} text-blokken,"
        f" {total_sep} losse scheiders in {len(rows)} bestanden."
    )
    print("Bestanden met score 0 zijn niet opgenomen in de lijst.")
    print()
    print("Details (alleen bestanden met een score > 0):")
    print()
    for score, name, result in rows:
        if score == 0:
            continue
        print(f"{name}  (score {score})")
        for line_no, title in result["thin_headings"]:
            print(f"   regel {line_no:>4}: {title[:60]}")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))