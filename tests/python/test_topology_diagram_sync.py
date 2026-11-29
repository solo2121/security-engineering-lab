#!/usr/bin/env python3
"""Keep scripts/generate_topology_diagram.py in step with the VLAN lab's Ruby sources.

The diagram script holds a hand-maintained copy of the VLAN subnets and VM
placement. This test reads both sides as text (no Graphviz, no Ruby needed)
and fails when they drift: a moved VM, a changed subnet, a wrong OS icon.
"""

import ast
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "scripts" / "generate_topology_diagram.py"
VAGRANT = PROJECT_ROOT / "labs/security/active-directory/vlan-segmented/vagrant"


def _script_constants():
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in ("VLAN_CONFIG", "LAB_VMS"):
                found[node.targets[0].id] = ast.literal_eval(node.value)
    return found["VLAN_CONFIG"], found["LAB_VMS"]


def _ruby_vlans():
    """{vlan_id: (subnet, gateway)}; the libvirt and VirtualBox blocks must agree."""
    text = (VAGRANT / "network.rb").read_text(encoding="utf-8")
    rows = re.findall(r'(\d+)\s*=>\s*\{[^}]*?subnet:\s*"([^"]+)",\s*gateway:\s*"([^"]+)"', text)
    result = {}
    for vlan, subnet, gateway in rows:
        previous = result.setdefault(int(vlan), (subnet, gateway))
        assert previous == (subnet, gateway), f"VLAN {vlan} differs between providers"
    return result


def _ruby_vms():
    """{hostname: (vlan, ip, os)} for every VM except the OPNsense firewall."""
    text = (VAGRANT / "vm_config.rb").read_text(encoding="utf-8")
    vms = {}
    pattern = r"hostname:\s*'([^']+)',\s*guest:\s*:(\w+),\s*vlan:\s*(\d+),\s*host_number:\s*(\d+)"
    for hostname, guest, vlan, number in re.findall(pattern, text):
        name = hostname.split(".")[0]
        if name == "opnsense":
            continue
        vms[name] = (int(vlan), f"172.28.{vlan}.{number}", guest)
    return vms


def test_vlan_subnets_and_gateways_match():
    vlan_config, _ = _script_constants()
    ruby = _ruby_vlans()
    assert ruby, "no VLANs parsed from network.rb; the test is broken"
    assert set(vlan_config) == set(ruby)
    for vlan_id, cfg in vlan_config.items():
        assert (cfg["subnet"], cfg["gateway"]) == ruby[vlan_id], f"VLAN {vlan_id} drifted"


def test_vm_placement_ip_and_os_match():
    _, lab_vms = _script_constants()
    drawn = {name: (vlan, ip, os_) for vlan, vms in lab_vms.items() for name, ip, os_ in vms}
    ruby = _ruby_vms()
    assert ruby, "no VMs parsed from vm_config.rb; the test is broken"
    assert drawn == ruby
