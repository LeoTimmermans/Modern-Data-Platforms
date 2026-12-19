#!/usr/bin/env python3
"""Maak AI-vriendelijke boekbestanden na een volledige Quarto HTML-render.

Schrijft in de uitvoermap:
- ``llms-full.txt``  : de volledige boektekst in hoofdstukvolgorde;
- ``llms.txt``       : een index met de echte hoofdstuktitels.

Deze namen volgen de llms.txt-conventie (llms.txt + llms-full.txt) zodat
agenten de volledige tekst automatisch kunnen vinden. Bij een mislukking
worden eerder geschreven versies verwijderd, zodat er nooit een verouderde
"volledige" tekst gepubliceerd kan worden.

Gebruik:
    python maak_ai_versie.py [projectroot]

Vereist ``llms-txt: true`` in de boekconfiguratie en een volledige render,
zodat Quarto per hoofdstuk een ``<naam>.llms.md`` heeft aangemaakt.
"""
from __future__ import annotations

import datetime as dt
import os
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("Installeer PyYAML met: python -m pip install pyyaml")

DEFAULT_ROOT = Path(__file__).resolve().parent
FULL_NAME = "llms-full.txt"
INDEX_NAME = "llms.txt"
FIRST_HEADING = re.compile(r"^#\s+(.+)$", re.MULTILINE)


def chapters_from(items):
    """Lees hoofdstukken, parts en appendices recursief in opgegeven volgorde."""
    for item in items or []:
        if isinstance(item, str):
            if item.endswith((".qmd", ".md")):
                yield item
        elif isinstance(item, dict):
            for key in ("part", "chapter"):
                value = item.get(key)
                if isinstance(value, str) and value.endswith((".qmd", ".md")):
                    yield value
            for key in ("chapters", "appendices", "parts"):
                yield from chapters_from(item.get(key, []))


def site_url_from(config: dict) -> str:
    """Geef de geconfigureerde site-URL (zonder slash) of een lege string."""
    for section in ("website", "book", "project"):
        url = (config.get(section) or {}).get("site-url")
        if url:
            return str(url).rstrip("/")
    return ""


def chapter_title(text: str, fallback: str) -> str:
    """Neem de eerste H1-kop als titel, met de bestandsnaam als terughik."""
    match = FIRST_HEADING.search(text)
    return match.group(1).strip() if match else fallback


def label_from(name: str) -> str:
    """Leesbaar label uit een bestandsnaam, als er geen titel is."""
    stem = Path(name).stem.removesuffix(".llms")
    return stem.replace("-", " ").replace("_", " ")


def link(name: str, base_url: str) -> str:
    """Maak een (absolute) URL voor een bestand in de uitvoermap."""
    path = Path(name).as_posix()
    return f"{base_url}/{path}" if base_url else path


def remove_stale_outputs(output: Path) -> None:
    """Verwijder verouderde AI-uitvoer zodat die niet (opnieuw) gepubliceerd wordt."""
    for name in (FULL_NAME, INDEX_NAME):
        target = output / name
        if target.exists():
            target.unlink()
            print(f"Verouderd bestand verwijderd: {target}", file=sys.stderr)


def main() -> int:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_ROOT
    config = yaml.safe_load((root / "_quarto.yml").read_text(encoding="utf-8")) or {}
    book = config.get("book", {})
    output_name = (
        os.environ.get("QUARTO_PROJECT_OUTPUT_DIR")
        or config.get("project", {}).get("output-dir", "_book")
    )
    output = root / output_name
    if not output.is_dir():
        sys.exit(f"Uitvoermap bestaat niet: {output}")

    chapter_names = list(dict.fromkeys(chapters_from(book.get("chapters", []))))
    chapter_names += [
        name for name in chapters_from(book.get("appendices", []))
        if name not in chapter_names
    ]
    if not chapter_names:
        sys.exit("Geen hoofdstukken gevonden in _quarto.yml")

    entries = []
    missing = []
    for name in chapter_names:
        source = Path(name)
        target = output / source.with_suffix(".llms.md")
        text = target.read_text(encoding="utf-8-sig").strip() if target.is_file() else ""
        if not text:
            missing.append(str(target.relative_to(output)))
            continue
        title = chapter_title(text, label_from(name))
        entries.append((target.relative_to(output).as_posix(), title, text))

    if missing:
        print("Ontbrekende of lege Markdown-hoofdstukken:", file=sys.stderr)
        for name in missing:
            print(f"  - {name}", file=sys.stderr)
        remove_stale_outputs(output)
        sys.exit(
            "Geen complete AI-versie gemaakt. Controleer llms-txt: true en "
            "render het volledige boek."
        )

    title = str(book.get("title", "Boek"))
    subtitle = str(book.get("subtitle", ""))
    author = book.get("author", "")
    if isinstance(author, list):
        author = ", ".join(str(x) for x in author)
    generated = dt.datetime.now(dt.UTC).strftime("%Y-%m-%d")

    header = [f"# {title}"]
    if subtitle:
        header.append(f"**{subtitle}**")
    if author:
        header.append(f"Auteur: {author}")
    header.append(
        "Dit document bevat de volledige boektekst in hoofdstukvolgorde "
        f"(laatst gegenereerd: {generated})."
    )
    # Elk hoofdstuk begint met een eigen H1-kop; de bronopmerking houdt de
    # herkomst herkenbaar zonder in gerenderde markdown op te vallen.
    sections = [
        "\n\n---\n\n".join([f"<!-- Bron: {name} -->", text])
        for name, _, text in entries
    ]
    complete = "\n\n".join(header) + "\n\n---\n\n" + "\n\n---\n\n".join(sections) + "\n"
    (output / FULL_NAME).write_text(complete, encoding="utf-8")

    base_url = site_url_from(config)
    index = [
        f"# {title}",
        "",
        f"> {subtitle}" if subtitle else "> Volledige boekpublicatie",
        "",
        "## Volledige boektekst",
        "",
        f"- [Lees het volledige boek]({link(FULL_NAME, base_url)})",
        "",
        "## Hoofdstukken",
        "",
    ]
    for name, chapter, _ in entries:
        index.append(f"- [{chapter}]({link(name, base_url)})")
    (output / INDEX_NAME).write_text("\n".join(index) + "\n", encoding="utf-8")

    print(
        f"AI-versie gereed: {len(entries)} hoofdstukken, "
        f"{output / FULL_NAME} en {output / INDEX_NAME}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
