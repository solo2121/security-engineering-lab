#!/usr/bin/env python3
"""Tests for the Windows hardening lab's split Vagrantfile (vagrant/*.rb)."""

import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[2] / "labs" / "security" / "windows-hardening"
VAGRANTFILE = LAB / "Vagrantfile"
MACHINES = {"dc01-hardened": "define_dc01_hardened", "win-member": "define_win_member"}


def _required() -> list[str]:
    text = VAGRANTFILE.read_text(encoding="utf-8")
    return re.findall(r"""^require_relative\s+['"]([\w./-]+)['"]""", text, re.M)


def _target(rel: str) -> Path:
    return (LAB / (rel + ".rb")).resolve()


def test_every_required_file_exists():
    required = _required()
    assert required
    for rel in required:
        assert _target(rel).is_file(), f"{rel}.rb is required but missing"


def test_no_orphan_files_under_vagrant_dir():
    on_disk = {p.resolve() for p in (LAB / "vagrant").rglob("*.rb")}
    assert on_disk == {_target(rel) for rel in _required() if rel.startswith("vagrant/")}


def test_each_machine_has_a_function_and_the_vagrantfile_calls_it():
    text = VAGRANTFILE.read_text(encoding="utf-8")
    for stem, fn in MACHINES.items():
        machine = (LAB / "vagrant" / "machines" / f"{stem}.rb").read_text(encoding="utf-8")
        assert re.search(rf"^def {fn}\(config\)", machine, re.M)
        assert f"{fn}(config)" in text
    assert {p.stem for p in (LAB / "vagrant" / "machines").glob("*.rb")} == set(MACHINES)


def test_vagrantfile_only_configures_and_delegates():
    text = VAGRANTFILE.read_text(encoding="utf-8")
    assert "def " not in text, "helpers belong under vagrant/"
    assert "<<-" not in text, "provisioner scripts belong in the machine files"


def test_load_order_puts_dependencies_first():
    required = _required()
    for earlier, later in [
        ("vagrant/provider", "vagrant/vm_settings"),
        ("vagrant/domain", "vagrant/vm_settings"),
        ("vagrant/vm_settings", "vagrant/profiles"),
        ("vagrant/profiles", "vagrant/settings"),
        ("vagrant/defaults", "vagrant/providers"),
        ("vagrant/providers", "vagrant/machines/dc01-hardened"),
        ("vagrant/windows", "vagrant/machines/dc01-hardened"),
    ]:
        assert required.index(earlier) < required.index(later), f"{earlier} must load before {later}"


def test_advanced_helper_is_loaded_before_it_is_used():
    text = (LAB / "vagrant" / "vm_settings.rb").read_text(encoding="utf-8")
    assert "require_relative '../provision/advanced/vagrant_advanced'" in text
    assert text.index("require_relative") < text.index("AdvancedControls.enabled?")
    assert (LAB / "provision" / "advanced" / "vagrant_advanced.rb").is_file()
