#!/usr/bin/env python3
"""The box catalogs in boxes/ must match what labs/boxes.rb downloads."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _linux_boxes() -> set[str]:
    text = (ROOT / "labs" / "boxes.rb").read_text(encoding="utf-8")
    block = re.search(r"OWN_LINUX_BOXES = \{(.*?)\}", text, re.S).group(1)
    return set(re.findall(r"=> '([\w.-]+)'", block))


def test_every_linux_box_has_a_catalog_and_template():
    names = _linux_boxes()
    assert names == {p.stem for p in (ROOT / "boxes").glob("*.json")}
    for name in names:
        assert (ROOT / "tools" / "packer" / name / f"{name}.pkr.hcl").is_file()


def test_catalogs_are_complete():
    for path in (ROOT / "boxes").glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["name"] == f"solo2121/{path.stem}"
        for version in data["versions"]:
            for provider in version["providers"]:
                assert provider["url"].endswith(f"/{path.stem}-libvirt.box")
                assert re.fullmatch(r"[0-9a-f]{64}", provider["checksum"])


def test_no_windows_box_is_published():
    assert not list((ROOT / "boxes").glob("windows*"))


def test_catalogs_are_read_from_the_repository():
    # A raw.githubusercontent.com catalog is served as text/plain, and Vagrant
    # then tries to unpack it as if it were the box.
    text = (ROOT / "labs" / "boxes.rb").read_text(encoding="utf-8")
    assert "https://raw.githubusercontent.com" not in text
    assert "file://" in text
