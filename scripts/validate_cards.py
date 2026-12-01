"""Validate all rendered SVG cards and README.md references."""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "cards"
README_PATH = ROOT / "README.md"
CONTRIB_PATH = ROOT / "data" / "contributions.json"


def main() -> None:
    cards = sorted(CARDS_DIR.glob("*.svg"))
    assert len(cards) == 16, f"Expected 16 SVG cards, found {len(cards)}"

    for card in cards:
        raw = card.read_text(encoding="utf-8")
        ET.fromstring(raw)
        assert "<script" not in raw.lower(), f"Disallowed <script> tag found in {card.name}"
        assert "prefers-reduced-motion" in raw, f"Missing prefers-reduced-motion rule in {card.name}"

    readme = README_PATH.read_text(encoding="utf-8")
    refs = re.findall(r"\./cards/([a-z0-9_]+\.svg)", readme)
    missing = [r for r in refs if not (CARDS_DIR / r).exists()]
    assert not missing, f"README references missing SVG files: {missing}"
    assert len(refs) == 16, f"Expected 16 card references in README.md, found {len(refs)}"

    contrib = json.loads(CONTRIB_PATH.read_text(encoding="utf-8"))
    print(
        f"PASS: {len(cards)} well-formed SVGs (0 JS, prefers-reduced-motion OK), "
        f"{len(refs)} README links verified. "
        f"Busiest month: {contrib['busiest_month']['label']} ({contrib['busiest_month']['count']})."
    )


if __name__ == "__main__":
    main()
