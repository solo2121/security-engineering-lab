#!/usr/bin/env python3
"""Keep the architecture SVGs in step with scripts/generate_architecture_diagram.py and the labs.

Three things are protected:

* the SVGs committed in assets/diagrams/ match what the generator produces,
* the SVGs are well-formed, self-contained and carry a title and description,
* the VM and profile counts drawn on the lab cards match the Vagrant profile files.
"""

import importlib.util
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "scripts" / "generate_architecture_diagram.py"
DIAGRAMS = PROJECT_ROOT / "assets" / "diagrams"
SVG_NS = "{http://www.w3.org/2000/svg}"


def _load():
    spec = importlib.util.spec_from_file_location("generate_architecture_diagram", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["generate_architecture_diagram"] = module
    spec.loader.exec_module(module)
    return module


gad = _load()


def _lab(path_suffix):
    return next(lab for lab in gad.LABS if lab.path.endswith(path_suffix))


def test_committed_svgs_match_the_generator():
    for name, svg in gad.render_all().items():
        on_disk = (DIAGRAMS / name).read_text(encoding="utf-8")
        assert on_disk == svg, f"{name} is out of date. Run: python3 scripts/generate_architecture_diagram.py"


def test_check_mode_passes_on_the_repo_and_fails_on_a_stale_copy(tmp_path):
    assert gad.main(["--check"]) == 0
    assert gad.main(["--check", "--output-dir", str(tmp_path)]) == 1  # nothing written there yet
    assert gad.main(["--output-dir", str(tmp_path)]) == 0
    assert gad.main(["--check", "--output-dir", str(tmp_path)]) == 0
    (tmp_path / "architecture-overview.svg").write_text("<svg/>", encoding="utf-8")
    assert gad.main(["--check", "--output-dir", str(tmp_path)]) == 1


def test_svgs_are_well_formed_accessible_and_self_contained():
    for name, svg in gad.render_all().items():
        root = ET.fromstring(svg)
        assert root.tag == f"{SVG_NS}svg", name
        assert root.get("role") == "img", name
        assert (root.findtext(f"{SVG_NS}title") or "").strip(), f"{name} needs a <title>"
        assert len((root.findtext(f"{SVG_NS}desc") or "").strip()) > 80, f"{name} needs a real <desc>"
        assert root.find(f".//{SVG_NS}script") is None, name
        assert "href" not in svg and "http://" not in svg.replace("http://www.w3.org/2000/svg", ""), name


def test_every_lab_is_on_both_diagrams():
    overview = gad.render_all()["architecture-overview.svg"]
    for lab in gad.LABS:
        assert lab.tag in overview
        assert lab.title[0] in overview and lab.title[1] in overview
    detail = gad.render_all()["architecture-detail.svg"]
    for lab in gad.LABS:
        assert lab.path in detail
        assert lab.detail_title in detail


def test_base_lab_vm_and_profile_counts():
    text = (PROJECT_ROOT / "labs/security/active-directory/base/vagrant/profiles.rb").read_text(encoding="utf-8")
    profiles = re.findall(r"^\s*'(\w+)'\s*=>\s*%w\[([^\]]*)\]", text, re.M)
    full = dict(profiles)["full"].split()
    lab = _lab("active-directory/base")
    assert lab.vm_count == len(full) + 3, "DC01, kali, the full profile and win11 (LAB_WINDOWS=both)"
    assert lab.profile_note.startswith(f"{len(profiles)} profiles")
    default = re.search(r"DEFAULT_LAB_PROFILE = '(\w+)'", text).group(1)
    assert f"default: {default}" in lab.profile_note
    assert f"{lab.vm_count} IN TOTAL" in lab.sections[0][0]


def test_vlan_lab_vm_and_profile_counts():
    text = (PROJECT_ROOT / "labs/security/active-directory/vlan-segmented/vagrant/profiles.rb").read_text(
        encoding="utf-8"
    )
    profiles = re.findall(r"^  '(\w+)' => \{", text, re.M)
    full_block = re.search(r"'full' => \{.*?vms:\s*%w\[([^\]]*)\]", text, re.S)
    lab = _lab("vlan-segmented")
    assert lab.vm_count == len(full_block.group(1).split()) + 1  # WIN11 with LAB_WINDOWS=both
    assert lab.profile_note.startswith(f"{len(profiles)} profiles")
    assert "opnsense" in full_block.group(1).split()
    assert f"{lab.vm_count} IN TOTAL" in lab.sections[0][0]


def test_devops_lab_vm_count_and_profiles():
    readme = (PROJECT_ROOT / "labs/infrastructure/devops-linux-lab/README.md").read_text(encoding="utf-8")
    match = re.search(r"\|\s*`full`\s*\|\s*All (\d+) VMs\s*\|", readme)
    lab = _lab("devops-linux-lab")
    assert lab.vm_count == int(match.group(1))
    for profile in re.findall(r"^\| `(minimal|dev|full)` \|", readme, re.M):
        assert profile in lab.profile_note


def test_windows_hardening_lab_vm_count_and_status():
    machines = list((PROJECT_ROOT / "labs/security/windows-hardening/vagrant/machines").glob("*.rb"))
    lab = _lab("windows-hardening")
    assert lab.vm_count == len(machines)
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    version = re.search(r"Experimental \(`(v[\d.]+)`\)", readme).group(1)
    assert lab.status == f"Experimental · {version}"


def test_overview_states_the_safety_boundary():
    overview = gad.render_all()["architecture-overview.svg"]
    assert "Intentionally vulnerable" in overview
    assert "authorized" in overview
    assert "Apple Silicon" in overview
