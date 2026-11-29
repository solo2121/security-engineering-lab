#!/usr/bin/env python3
"""The attack guides' Detection Map must point at headings that exist."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DETECTION = ROOT / "docs" / "guides" / "security" / "detection-and-blue-team.md"
GUIDES = [
    ROOT / "labs/security/active-directory/base/docs/attack-guide.md",
    ROOT / "labs/security/active-directory/vlan-segmented/docs/attack-guide.md",
]
ROW = re.compile(
    r"^\| \[(?P<attack>[^\]]+)\]\(#(?P<a>[^)]+)\) \| (?P<ev>[^|]+) \| \[(?P<det>[^\]]+)\]\((?P<path>[^#)]+)#(?P<d>[^)]+)\) \|$"
)


def slugs(path: Path) -> set[str]:
    """GitHub heading anchors, including the -1, -2 suffix on repeats."""
    seen: dict[str, int] = {}
    out = set()
    in_code = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            in_code = not in_code
        match = None if in_code else re.match(r"^#{1,6}\s+(.*?)\s*$", line)
        if not match:
            continue
        slug = re.sub(r"[^\w\- ]", "", match.group(1).lower()).replace(" ", "-")
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        out.add(slug if count == 0 else f"{slug}-{count}")
    return out


def _rows(guide: Path) -> list[re.Match]:
    text = guide.read_text(encoding="utf-8")
    assert "## Detection Map" in text, f"{guide.name} has no Detection Map"
    section = text.split("## Detection Map", 1)[1].split("\n## ", 1)[0]
    return [m for m in (ROW.match(line) for line in section.splitlines()) if m]


def test_every_guide_has_a_detection_map_with_rows():
    for guide in GUIDES:
        assert len(_rows(guide)) >= 10, guide


def test_attack_links_resolve_inside_the_guide():
    for guide in GUIDES:
        anchors = slugs(guide)
        for row in _rows(guide):
            assert row["a"] in anchors, f"{guide.name}: #{row['a']} is not a heading"


def test_detection_links_resolve_in_the_detection_guide():
    anchors = slugs(DETECTION)
    for guide in GUIDES:
        for row in _rows(guide):
            target = (guide.parent / row["path"]).resolve()
            assert target == DETECTION.resolve(), f"{guide.name}: {row['path']} is not the detection guide"
            assert row["d"] in anchors, f"{guide.name}: detection anchor #{row['d']} does not exist"


def test_table_is_complete_rows_only():
    # A malformed row (wrong column count) would silently drop out of the checks above.
    for guide in GUIDES:
        text = guide.read_text(encoding="utf-8")
        section = text.split("## Detection Map", 1)[1].split("\n## ", 1)[0]
        table_lines = [ln for ln in section.splitlines() if ln.startswith("| [")]
        assert len(table_lines) == len(_rows(guide)), f"{guide.name} has a malformed Detection Map row"
