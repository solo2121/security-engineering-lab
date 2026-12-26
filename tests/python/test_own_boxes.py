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
    block = re.search(r"OWN_LINUX_BOXES = %w\[(.*?)\]", text, re.S).group(1)
    return set(block.split())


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
    box = tmp_path / "boxes" / f"{owner}-VAGRANTSLASH-windows-11" / "0" / "amd64" / provider
    box.mkdir(parents=True)
    (box / "metadata.json").write_text("{}")


_URL = (
    "B = Struct.new(:box, :box_url); v = Struct.new(:vm).new(B.new(ARGV[1])); " "set_own_box_url(v); print v.vm.box_url"
)


def _url(tmp_path, box):
    return subprocess.run(
        ["ruby", "-e", f"load ARGV[0]; {_URL}", str(ROOT / "labs" / "boxes.rb"), box],
        env={"PATH": os.environ["PATH"], "VAGRANT_HOME": str(tmp_path)},
        capture_output=True,
        text=True,
        check=True,
    ).stdout


@pytest.mark.skipif(shutil.which("ruby") is None, reason="needs ruby")
@pytest.mark.parametrize(
    ("provider", "expected"),
    [("libvirt", "solo2121/rocky-10"), ("virtualbox", "other/box")],
)
def test_own_boxes_are_the_libvirt_default(tmp_path, provider, expected):
    code = f'PROVIDER = :{provider}; print own_box("rocky-10", "other/box")'
    assert _ruby(tmp_path, code) == expected


@pytest.mark.skipif(shutil.which("ruby") is None, reason="needs ruby")
def test_linux_boxes_come_from_the_catalogs(tmp_path):
    assert _url(tmp_path, "solo2121/rocky-10").endswith("/boxes/rocky-10.json")
    assert _url(tmp_path, "bento/ubuntu-24.04") == ""


@pytest.mark.skipif(shutil.which("ruby") is None, reason="needs ruby")
def test_missing_windows_box_points_to_tools_packer(tmp_path):
    built = "/tools/packer/windows-11/output/windows-11-libvirt.box"
    assert _url(tmp_path, "solo2121/windows-11").endswith(built)
    _add(tmp_path, "solo2121", "virtualbox")
    assert _url(tmp_path, "solo2121/windows-11").endswith(built)
    _add(tmp_path, "solo2121", "libvirt")
    assert _url(tmp_path, "solo2121/windows-11") == ""


def test_labs_need_no_third_party_windows_box():
    for path in (ROOT / "labs").rglob("*.rb"):
        assert "peru/windows" not in path.read_text(encoding="utf-8"), path


def test_build_script_uses_the_solo2121_names():
    text = (ROOT / "tools" / "packer" / "build.sh").read_text(encoding="utf-8")
    assert '--name "solo2121/$b"' in text
    assert "local/$" not in text


@pytest.mark.parametrize("lab", ["base", "vlan-segmented"])
def test_lab_managers_offer_every_vm(lab):
    path = ROOT / "labs" / "security" / "active-directory" / lab / "scripts" / "vagrant_manager.py"
    text = path.read_text(encoding="utf-8")
    assert 'FULL_PROFILE = "full"' in text
    assert "excluded" not in text.lower()
