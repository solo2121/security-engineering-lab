#!/usr/bin/env python3
"""Keep the VLAN and DevOps topology SVGs in step with scripts/generate_lab_diagrams.py and the labs.

Protected:

* the SVGs committed in the lab directories match what the generator produces,
* the SVGs are well-formed, self-contained and carry a title and description,
* the VLANs, VMs, IPs, sizes and service names drawn match the Vagrant files and the README.
"""

import importlib.util
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "scripts" / "generate_lab_diagrams.py"
AD_DIR = PROJECT_ROOT / "labs/security/active-directory/base"
VLAN_DIR = PROJECT_ROOT / "labs/security/active-directory/vlan-segmented/vagrant"
DEVOPS_DIR = PROJECT_ROOT / "labs/infrastructure/devops-linux-lab"
SVG_NS = "{http://www.w3.org/2000/svg}"


def _load():
    spec = importlib.util.spec_from_file_location("generate_lab_diagrams", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["generate_lab_diagrams"] = module
    spec.loader.exec_module(module)
    return module


gen = _load()


def test_committed_svgs_match_the_generator():
    for path, svg in gen.render_all().items():
        assert path.is_file(), f"{path} is missing; run scripts/generate_lab_diagrams.py"
        assert path.read_text(encoding="utf-8") == svg, f"{path.name} is out of date"
    assert gen.main(["--check"]) == 0


def test_check_mode_fails_on_a_stale_copy(tmp_path, monkeypatch):
    stale = tmp_path / "x.svg"
    stale.write_text("<svg/>")
    monkeypatch.setattr(gen, "render_all", lambda: {stale: gen.build_devops()})
    monkeypatch.setattr(gen, "PROJECT_ROOT", tmp_path)
    assert gen.main(["--check"]) == 1


def test_svgs_are_well_formed_accessible_and_self_contained():
    for path in gen.render_all():
        text = path.read_text(encoding="utf-8")
        root = ET.fromstring(text)
        assert root.tag == f"{SVG_NS}svg"
        assert root.find(f"{SVG_NS}title") is not None and (root.find(f"{SVG_NS}title").text or "").strip()
        assert root.find(f"{SVG_NS}desc") is not None and len((root.find(f"{SVG_NS}desc").text or "")) > 80
        assert root.get("role") == "img"
        assert "<script" not in text and "http://" not in text.replace("http://www.w3.org/2000/svg", "")
        assert "href=" not in text and "<image" not in text


def test_each_readme_embeds_its_svg_and_the_pngs_are_gone():
    vlan_readme = (VLAN_DIR.parent / "README.md").read_text(encoding="utf-8")
    devops_readme = (DEVOPS_DIR / "README.md").read_text(encoding="utf-8")
    assert "diagrams/vlan-topology.svg" in vlan_readme
    assert "diagrams/devops-topology.svg" in devops_readme
    ad_readme = (AD_DIR / "README.md").read_text(encoding="utf-8")
    ad_guide = (AD_DIR / "docs" / "attack-guide.md").read_text(encoding="utf-8")
    assert "diagrams/ad-pentest-topology.svg" in ad_readme and "diagrams/ad-pentest-topology.svg" in ad_guide
    pngs = (
        AD_DIR / "diagrams" / "ad-pentest-topology.png",
        VLAN_DIR.parent / "diagrams" / "vlan-topology.png",
        DEVOPS_DIR / "diagrams" / "devops-topology.png",
    )
    for png in pngs:
        assert not png.exists(), f"{png.name} should be replaced by the SVG"


# --- AD base lab ---------------------------------------------------------------
def _ad_table(name):
    text = (AD_DIR / "vagrant/constants.rb").read_text(encoding="utf-8")
    body = (
        text.split(f"{name} = {{", 1)[1].split("}.freeze", 1)[0]
        if "}.freeze" in text
        else text.split(f"{name} = {{", 1)[1].split("\n}", 1)[0]
    )
    rows = re.findall(r"(\w+):\s*ENV\.fetch\('\w+',\s*'?([^',)]+)'?\)", body)
    return {key.replace("_", "-"): value for key, value in rows}


def _ad_drawn():
    return {vm[0]: vm for _, _, vms in gen.AD_PANELS for vm in vms}


def test_ad_vms_match_constants_rb():
    ips, memory, cpus = _ad_table("VM_IPS"), _ad_table("VM_MEMORY"), _ad_table("VM_CPUS")
    assert len(ips) == 11, "expected 11 VMs; the parse is broken"
    drawn = _ad_drawn()
    assert set(drawn) == set(ips) == set(memory) == set(cpus)
    for name, (_, octet, _, _, mem, cpu) in drawn.items():
        assert ips[name] == f"{gen.AD_PREFIX}{octet}", name
        assert int(memory[name]) == mem and int(cpus[name]) == cpu, name


def test_ad_subnet_and_guest_os_match_the_vagrant_files():
    constants = (AD_DIR / "vagrant/constants.rb").read_text(encoding="utf-8")
    assert f"'LAB_SUBNET', '{gen.AD_SUBNET}'" in constants
    for name, (_, _, guest, _, _, _) in _ad_drawn().items():
        machine = (AD_DIR / "vagrant/machines" / f"{name}.rb").read_text(encoding="utf-8")
        box = re.search(r"vm\.vm\.box = (.+)", machine).group(1)
        is_windows = "windows" in box or re.match(r"WIN\d+_BOX\b", box) is not None
        assert is_windows == (guest == "windows"), name


def test_ad_profiles_match_profiles_rb():
    text = (AD_DIR / "vagrant/profiles.rb").read_text(encoding="utf-8")
    profiles = {k: v.split() for k, v in re.findall(r"'(\w+)'\s*=>\s*%w\[([^\]]*)\]", text)}
    assert "kali" in text and "always created" in text
    assert tuple(profiles["ad"]) == gen.AD_DEFAULT
    everything = {"kali", "dc01", "win11", *profiles["full"], *gen.AD_DEFAULT}
    assert everything == set(_ad_drawn())
    assert set(gen.AD_ALWAYS) == {"kali", "dc01"}


def test_ad_diagram_says_eleven_vms_and_six_by_default():
    text = gen.AD_SVG.read_text(encoding="utf-8")
    assert len(_ad_drawn()) == 11 and "11 VMs" in text
    assert len(gen.AD_ALWAYS) + len(gen.AD_DEFAULT) == 6 and "starts 6" in text
    assert not {"exch01", "sp01", "pnpt-internal"} & set(_ad_drawn())


# --- VLAN lab ----------------------------------------------------------------
def _ruby_vlans():
    """{vlan_id: subnet}; the libvirt and VirtualBox blocks must agree."""
    text = (VLAN_DIR / "network.rb").read_text(encoding="utf-8")
    rows = re.findall(r'(\d+)\s*=>\s*\{[^}]*?subnet:\s*"([^"]+)",\s*gateway:\s*"([^"]+)"', text)
    result = {}
    for vlan, subnet, gateway in rows:
        previous = result.setdefault(int(vlan), (subnet, gateway))
        assert previous == (subnet, gateway), f"VLAN {vlan} differs between providers"
        assert gateway == subnet.replace(".0/24", ".1")
    return {vlan: subnet for vlan, (subnet, _) in result.items()}


def _ruby_vlan_vms():
    text = (VLAN_DIR / "vm_config.rb").read_text(encoding="utf-8")
    pattern = r"hostname:\s*'([^']+)',\s*guest:\s*:(\w+),\s*vlan:\s*(\d+),\s*host_number:\s*(\d+)"
    return {
        host.split(".")[0]: (int(vlan), int(number), guest)
        for host, guest, vlan, number in re.findall(pattern, text)
        if not host.startswith("opnsense")
    }


def test_vlans_match_network_rb():
    ruby = _ruby_vlans()
    assert ruby, "no VLANs parsed from network.rb; the test is broken"
    drawn = {vlan: gen.VLAN_SUBNET.format(vlan=vlan) for vlan, _, _ in gen.VLANS}
    assert drawn == ruby


def test_vlan_vms_match_vm_config_rb():
    ruby = _ruby_vlan_vms()
    assert len(ruby) == 11, "expected 11 VMs behind the firewall; the parse is broken"
    drawn = {name: (vlan, number, guest) for vlan, name, number, guest, _ in gen.VLAN_VMS}
    assert drawn == ruby


def test_vlan_diagram_says_twelve_vms_and_the_firewall_gateway():
    text = gen.VLAN_SVG.read_text(encoding="utf-8")
    assert "12 VMs" in text and len(gen.VLAN_VMS) + 1 == 12
    config = (VLAN_DIR / "vm_config.rb").read_text(encoding="utf-8")
    assert re.search(r"hostname: 'opnsense'.*?vlan: 10, host_number: 1,", config, re.S)
    assert "172.28.10.1" in text
    nat = re.search(r"nat_ip: '([\d.]+)'", config).group(1)
    assert nat in text


# --- DevOps lab --------------------------------------------------------------
def test_devops_vms_match_cluster_rb():
    text = (DEVOPS_DIR / "vagrant/cluster.rb").read_text(encoding="utf-8")
    pattern = r'"([\w-]+)"\s*=>\s*\{[^}]*?ip:\s*(?:(MASTER_IP)|vm_ip\((\d+)\)),\s*memory:\s*(\d+),\s*cpus:\s*(\d+)'
    master = re.search(
        r"MASTER_IP = ENV\['MASTER_IP'\] \|\| vm_ip\((\d+)\)", (DEVOPS_DIR / "vagrant/network.rb").read_text()
    )
    ruby = {
        name: (int(master.group(1)) if is_master else int(octet), int(memory), int(cpus))
        for name, is_master, octet, memory, cpus in re.findall(pattern, text)
    }
    assert len(ruby) == 12, "expected 12 VMs; the parse is broken"
    assert {name: (octet, memory, cpus) for name, octet, memory, cpus in gen.DEVOPS_VMS} == ruby


def test_default_networks_match_network_rb():
    text = (DEVOPS_DIR / "vagrant/network.rb").read_text(encoding="utf-8")
    svg = gen.DEVOPS_SVG.read_text(encoding="utf-8")
    for subnet in ("192.168.121.0/24", "192.168.56.0/24"):
        assert subnet in text and subnet in svg


def test_devops_services_are_in_the_readme():
    readme = (DEVOPS_DIR / "README.md").read_text(encoding="utf-8").lower()
    aliases = {"zap": "owasp zap", "cert-manager": "cert-manager", "ingress nginx": "ingress nginx"}
    for service in (*gen.PLATFORM_SERVICES, *gen.CICD_SERVICES):
        assert aliases.get(service.lower(), service.lower()) in readme, f"{service} is not in the DevOps README"


def test_practice_vms_get_the_drawn_number_of_disks():
    providers = (DEVOPS_DIR / "vagrant/providers.rb").read_text(encoding="utf-8")
    body = providers.split("def attach_libvirt_disks", 1)[1].split("\nend", 1)[0]
    assert body.count("lv.storage") == gen.PRACTICE_DISKS


def test_practice_and_ansible_roles_match_the_drawn_vms():
    text = (DEVOPS_DIR / "vagrant/cluster.rb").read_text(encoding="utf-8")
    roles = dict(re.findall(r'"([\w-]+)"\s*=>\s*\{[^}]*?role:\s*"(\w+)"', text))
    drawn = {name for name, *_ in gen.DEVOPS_VMS}
    assert drawn == set(roles)
    svg = gen.DEVOPS_SVG.read_text(encoding="utf-8")
    for label, role, count in (("LINUX PRACTICE", "lab", 4), ("ANSIBLE", "ansible", 2), ("K3S CLUSTER", "master", 1)):
        assert f"{label}" in svg
        assert sum(1 for r in roles.values() if r == role) == count
