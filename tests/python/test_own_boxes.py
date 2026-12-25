#!/usr/bin/env python3
"""The box catalogs in boxes/ must match what labs/boxes.rb downloads."""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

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


def _ruby(tmp_path, code):
    return subprocess.run(
        ["ruby", "-e", f"load ARGV[0]; {code}", str(ROOT / "labs" / "boxes.rb")],
        env={"PATH": os.environ["PATH"], "VAGRANT_HOME": str(tmp_path)},
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def _add(tmp_path, owner, provider):
    box = tmp_path / "boxes" / f"{owner}-VAGRANTSLASH-windows-10" / "0" / "amd64" / provider
    box.mkdir(parents=True)
    (box / "metadata.json").write_text("{}")


@pytest.mark.skipif(shutil.which("ruby") is None, reason="needs ruby")
@pytest.mark.parametrize(
    ("added", "expected"),
    [
        ([], "local/windows-10"),
        ([("local", "libvirt")], "local/windows-10"),
        ([("solo2121", "libvirt")], "solo2121/windows-10"),
        ([("solo2121", "virtualbox")], "local/windows-10"),
        ([("solo2121", "libvirt"), ("local", "libvirt")], "local/windows-10"),
    ],
)
def test_windows_box_is_the_one_you_built(tmp_path, added, expected):
    for owner, provider in added:
        _add(tmp_path, owner, provider)
    assert _ruby(tmp_path, 'print own_windows_box("windows-10")') == expected


@pytest.mark.skipif(shutil.which("ruby") is None, reason="needs ruby")
def test_missing_windows_box_points_to_tools_packer(tmp_path):
    code = (
        'B = Struct.new(:box, :box_url); v = Struct.new(:vm).new(B.new("local/windows-10")); '
        "set_own_box_url(v); print v.vm.box_url"
    )
    assert _ruby(tmp_path, code).endswith("/tools/packer/windows-10/output/windows-10-libvirt.box")
    _add(tmp_path, "local", "libvirt")
    assert _ruby(tmp_path, code) == ""


def test_labs_need_no_third_party_windows_box():
    for path in (ROOT / "labs").rglob("*.rb"):
        assert "peru/windows" not in path.read_text(encoding="utf-8"), path


@pytest.mark.skipif(shutil.which("ruby") is None, reason="needs ruby")
@pytest.mark.parametrize(
    ("choice", "expected"),
    [(None, "dc,win10"), ("11", "dc,win11"), ("both", "dc,win10,win11")],
)
def test_lab_windows_picks_the_workstations(tmp_path, choice, expected):
    env = {"PATH": os.environ["PATH"], "VAGRANT_HOME": str(tmp_path)}
    if choice:
        env["LAB_WINDOWS"] = choice
    out = subprocess.run(
        [
            "ruby",
            "-e",
            'load ARGV[0]; print workstations(%w[dc win10], win10: "win10", win11: "win11").join(",")',
            str(ROOT / "labs" / "boxes.rb"),
        ],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert out == expected
