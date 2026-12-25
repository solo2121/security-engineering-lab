#!/usr/bin/env python3
"""Generate the AD base lab, VLAN lab and DevOps lab topology diagrams as SVG.

* labs/security/active-directory/base/diagrams/ad-pentest-topology.svg
* labs/security/active-directory/vlan-segmented/diagrams/vlan-topology.svg
* labs/infrastructure/devops-linux-lab/diagrams/devops-topology.svg

They use the look of the architecture diagrams (scripts/generate_architecture_diagram.py).
Standard library only. Edit the data below, run the script and commit the SVGs.
``--check`` exits 1 when the committed SVGs differ from what this script produces.
tests/python/test_lab_diagrams.py runs that check and compares the drawn VLANs, VMs,
IPs, sizes and service names with the labs' Ruby files and READMEs, so a diagram cannot
drift from the lab unnoticed.

    python3 scripts/generate_lab_diagrams.py            # write the SVGs
    python3 scripts/generate_lab_diagrams.py --check    # verify only
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_architecture_diagram import (  # noqa: E402
    AMBER,
    BLUE,
    GREEN,
    LINE,
    MONO,
    MUTED,
    PANEL,
    RED,
    TEXT,
    Canvas,
    flow_chips,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
AD_SVG = PROJECT_ROOT / "labs/security/active-directory/base/diagrams/ad-pentest-topology.svg"
VLAN_SVG = PROJECT_ROOT / "labs/security/active-directory/vlan-segmented/diagrams/vlan-topology.svg"
DEVOPS_SVG = PROJECT_ROOT / "labs/infrastructure/devops-linux-lab/diagrams/devops-topology.svg"

PURPLE = "#a78bfa"
CARD = "#0e1628"

# --- AD base lab data (checked against vagrant/constants.rb, vagrant/profiles.rb and vagrant/machines/) ---
AD_SUBNET = "172.28.128.0/24"
AD_PREFIX = "172.28.128."
# (panel, accent colour, VMs); a VM is (name, last octet, guest OS, role, memory in MB, vCPUs).
AD_PANELS = (
    ("ATTACKER", RED, (("kali", 10, "linux", "Attacker system", 4096, 2),)),
    (
        "ACTIVE DIRECTORY",
        AMBER,
        (
            ("dc01", 21, "windows", "Domain controller", 4096, 2),
            ("db01", 23, "windows", "Simulated SQL / SMB target", 4096, 2),
            ("ca01-esc", 25, "windows", "Certificate authority (AD CS)", 4096, 2),
        ),
    ),
    (
        "DOMAIN MEMBERS",
        BLUE,
        (
            ("win10", 30, "windows", "Domain workstation", 2048, 2),
            ("win11", 31, "windows", "Windows 11 workstation", 4096, 2),
            ("linux01", 72, "linux", "Linux domain member", 1024, 1),
            ("print01", 73, "windows", "Print server", 2048, 2),
        ),
    ),
    (
        "LAB TARGETS",
        PURPLE,
        (
            ("llm01", 60, "linux", "LLM / AI platform", 4096, 4),
            ("juice-shop", 15, "linux", "OWASP Juice Shop", 2048, 2),
            ("cloud-pentest", 80, "linux", "LocalStack AWS lab", 2048, 2),
        ),
    ),
)
AD_ALWAYS = ("kali", "dc01")  # created by every profile
AD_DEFAULT = ("db01", "ca01-esc", "win10", "linux01")  # the default "ad" profile adds these

# --- VLAN lab data (checked against vagrant/network.rb and vagrant/vm_config.rb) ---
# (VLAN id, name, colour), in the order the columns are drawn.
VLANS = (
    (99, "Attacker", PURPLE),
    (10, "Management / AD", AMBER),
    (20, "Workstations", BLUE),
    (30, "Servers", GREEN),
    (40, "DMZ", RED),
)
# (VLAN id, hostname, host number, guest OS, role). The IP is 172.28.<VLAN>.<host number>.
VLAN_VMS = (
    (99, "kali", 10, "linux", "Red-team host"),
    (10, "dc01", 21, "windows", "Domain controller"),
    (10, "db01", 23, "windows", "SQL Server"),
    (10, "ca01-esc", 25, "windows", "AD CS (ESC attacks)"),
    (20, "win10", 30, "windows", "Windows 10 workstation"),
    (20, "win11", 31, "windows", "Windows 11 (optional)"),
    (30, "llm01", 60, "linux", "LLM security lab"),
    (30, "linux01", 72, "linux", "Linux server (polkit)"),
    (30, "print01", 73, "windows", "Print server"),
    (30, "cloud-pentest", 80, "linux", "Cloud lab (LocalStack)"),
    (40, "juice-shop", 15, "linux", "OWASP Juice Shop"),
)
VLAN_SUBNET = "172.28.{vlan}.0/24"

# --- DevOps lab data (checked against vagrant/cluster.rb, vagrant/network.rb and the README) ---
# (name, last octet of the IP, memory in MB, vCPUs)
DEVOPS_VMS = (
    ("devops-1", 114, 8192, 4),
    ("worker-1", 11, 2048, 2),
    ("worker-2", 12, 2048, 2),
    ("kind-lab", 40, 4096, 2),
    ("k3d-lab", 41, 4096, 2),
    ("ubuntu-lab", 20, 2048, 2),
    ("rocky-lab", 21, 2048, 2),
    ("alma-lab", 22, 2048, 2),
    ("suse-lab", 23, 2048, 2),
    ("node1", 30, 1024, 1),
    ("node2", 31, 1024, 1),
    ("cicd-server", 50, 4096, 2),
)
PLATFORM_SERVICES = (
    "Harbor",
    "Argo CD",
    "Prometheus",
    "Grafana",
    "Loki",
    "Falco",
    "Kyverno",
    "cert-manager",
    "Ingress NGINX",
)
CICD_SERVICES = ("Gitea", "Jenkins", "SonarQube", "Vault", "ZAP", "Gitleaks", "Trivy")
PRACTICE_DISKS = 3


def _vm(name: str) -> tuple[str, int, int, int]:
    return next(vm for vm in DEVOPS_VMS if vm[0] == name)


def _spec(name: str) -> str:
    _, octet, memory, cpus = _vm(name)
    return f".{octet}  ·  {memory // 1024} GB  ·  {cpus} vCPU"


# --- AD base lab diagram -----------------------------------------------------
AD_DESC = (
    "Network topology of the Active Directory pentest lab. Eleven VMs share one isolated network, "
    "172.28.128.0/24 (lab.local), with static IPs. The attacker kali is at .10. The Active Directory VMs are "
    "dc01 (.21), db01 (.23) and ca01-esc (.25). The domain members are win10 (.30), win11 (.31), linux01 (.72) and print01 (.73). "
    "The lab targets are llm01 (.60), juice-shop (.15) and cloud-pentest (.80). kali and dc01 "
    "start in every profile, the default ad profile adds db01, ca01-esc, win10 and linux01, and the rest are optional; win11 is created with LAB_WINDOWS=11 or both."
)


def _gb(memory_mb: int) -> str:
    return f"{memory_mb // 1024} GB" if memory_mb >= 1024 else f"{memory_mb} MB"


def build_ad() -> str:
    width, height = 1200, 704
    c = Canvas(width, height, "Active Directory Pentest Lab network topology", AD_DESC)
    c.text(600, 36, "NETWORK TOPOLOGY", 13, RED, 700, "middle", spacing="2.4")
    c.text(600, 78, "Active Directory Pentest Lab", 34, TEXT, 700, "middle")
    c.text(600, 106, "One isolated network  ·  11 VMs  ·  the default profile starts 6", 15, MUTED, 400, "middle")

    c.rect(40, 128, 1120, 34, PANEL, RED, 1.2, 17, stroke_opacity=0.7)
    c.text(
        600,
        150,
        f"Lab network {AD_SUBNET}  ·  lab.local  ·  static IPs, no DHCP, isolated from the internet",
        12.5,
        TEXT,
        600,
        "middle",
    )

    col_w, gap, x0, panel_y = 268, 16, 40, 196
    card_h, step = 82, 92
    panel_h = 52 + 4 * step
    for i, (label, accent, vms) in enumerate(AD_PANELS):
        x = x0 + i * (col_w + gap)
        c.line(x + col_w / 2, 162, x + col_w / 2, panel_y - 2, arrow=True)
        c.rect(x, panel_y, col_w, panel_h, PANEL, accent, 1.6, 14, stroke_opacity=0.85)
        count = f"{len(vms)} VM{'S' if len(vms) > 1 else ''}"
        c.text(x + 18, panel_y + 28, f"{label}  ·  {count}", 11.5, accent, 700, spacing="1.3")
        for j, (name, octet, guest, role, memory, cpus) in enumerate(vms):
            y = panel_y + 44 + j * step
            c.rect(x + 12, y, col_w - 24, card_h, CARD, LINE, 1.2, 10)
            c.text(x + 26, y + 25, name, 15, TEXT, 700)
            c.text(x + col_w - 26, y + 24, guest.upper(), 9.5, MUTED, 700, "end", spacing="1")
            c.text(
                x + 26, y + 45, f"{AD_PREFIX}{octet}  ·  {_gb(memory)}  ·  {cpus} vCPU", 11.5, MUTED, 400, family=MONO
            )
            c.text(x + 26, y + 65, role, 12, TEXT)
            if name in AD_ALWAYS:
                c.text(x + col_w - 26, y + 65, "ALWAYS", 9.5, accent, 700, "end", spacing="1")
            elif name not in AD_DEFAULT:
                c.text(x + col_w - 26, y + 65, "OPTIONAL", 9.5, accent, 700, "end", spacing="1")

    foot = panel_y + panel_h + 26
    c.text(
        600,
        foot,
        "ALWAYS starts in every profile. The default ad profile adds db01, ca01-esc, win10 and linux01. "
        "OPTIONAL: LAB_PROFILE=web, cloud, llm or full; win11: LAB_WINDOWS=11 or both.",
        12,
        MUTED,
        400,
        "middle",
    )
    c.text(
        600,
        foot + 20,
        "Each VM also has a NAT interface for provisioning and package updates; the Windows VMs have its gateway "
        "disabled. Intentionally vulnerable: run only on isolated systems you are authorized to test.",
        12,
        MUTED,
        400,
        "middle",
    )
    return c.render()


# --- VLAN diagram -----------------------------------------------------------
VLAN_DESC = (
    "Network topology of the segmented Active Directory pentest lab. An OPNsense firewall is the gateway "
    "(.1) of five isolated VLANs, 172.28.10.0/24 to 172.28.99.0/24, and routes and filters traffic between "
    "them. The attacker VLAN 99 holds kali. VLAN 10 holds the domain controller dc01, db01 and the "
    "certificate authority ca01-esc. VLAN 20 holds win10 and, optionally, win11. VLAN 30 holds llm01, linux01, print01 and "
    "cloud-pentest. The DMZ, VLAN 40, holds juice-shop. Twelve VMs in total."
)


def build_vlan() -> str:
    width, height = 1200, 722
    c = Canvas(width, height, "AD Pentest Lab: VLAN Edition network topology", VLAN_DESC)
    c.text(600, 36, "NETWORK TOPOLOGY", 13, AMBER, 700, "middle", spacing="2.4")
    c.text(600, 78, "AD Pentest Lab: VLAN Edition", 34, TEXT, 700, "middle")
    c.text(600, 106, "OPNsense routes and filters traffic between five VLANs  ·  12 VMs", 15, MUTED, 400, "middle")

    # Firewall
    c.rect(410, 128, 380, 78, PANEL, AMBER, 1.6, 14, stroke_opacity=0.85)
    c.text(430, 153, "FIREWALL AND ROUTER", 11.5, MUTED, 700, spacing="1.3")
    c.text(430, 178, "opnsense", 19, TEXT, 700)
    c.text(430, 197, "Gateway .1 on every VLAN  ·  172.28.10.1 on VLAN 10", 12, MUTED)

    col_w, gap, x0, panel_y = 211, 16, 40, 252
    xs = [x0 + i * (col_w + gap) for i in range(len(VLANS))]
    rail_y = 234
    c.path(f"M600 206 V{rail_y}")
    c.path(f"M{xs[0] + col_w / 2:g} {rail_y} H{xs[-1] + col_w / 2:g}")
    for x in xs:
        c.line(x + col_w / 2, rail_y, x + col_w / 2, panel_y - 2, arrow=True)

    card_h, step, cards_y = 66, 74, panel_y + 82
    panel_h = 82 + 4 * step + 4
    for x, (vlan, name, accent) in zip(xs, VLANS):
        c.rect(x, panel_y, col_w, panel_h, PANEL, accent, 1.6, 14, stroke_opacity=0.85)
        c.text(x + 18, panel_y + 30, f"VLAN {vlan}", 18, accent, 700)
        c.text(x + 18, panel_y + 51, name, 13, TEXT, 600)
        c.text(x + 18, panel_y + 70, VLAN_SUBNET.format(vlan=vlan), 12, MUTED, 400, family=MONO)
        vms = [vm for vm in VLAN_VMS if vm[0] == vlan]
        for i, (_, host, number, guest, role) in enumerate(vms):
            y = cards_y + i * step
            c.rect(x + 12, y, col_w - 24, card_h, CARD, LINE, 1.2, 10)
            c.text(x + 24, y + 23, host, 14, TEXT, 700)
            c.text(x + col_w - 24, y + 22, guest.upper(), 9.5, MUTED, 700, "end", spacing="1")
            c.text(x + 24, y + 41, f"172.28.{vlan}.{number}", 11.5, MUTED, 400, family=MONO)
            c.text(x + 24, y + 58, role, 12, TEXT)

    foot = panel_y + panel_h + 24
    c.text(
        600,
        foot,
        "VLANs are isolated at layer 2 and routed by OPNsense. libvirt uses bridges, "
        "VirtualBox uses internal networks.",
        12,
        MUTED,
        400,
        "middle",
    )
    c.text(
        600,
        foot + 20,
        "kali has a second interface at 192.168.100.180. Intentionally vulnerable: "
        "run only on isolated systems you are authorized to test.",
        12,
        MUTED,
        400,
        "middle",
    )
    return c.render()


# --- DevOps diagram ---------------------------------------------------------
DEVOPS_DESC = (
    "Topology of the DevOps lab: twelve VMs on one lab network (NETWORK_BASE, 192.168.121.0/24 by default on "
    "libvirt and 192.168.56.0/24 on VirtualBox). A k3s cluster of devops-1 (control plane with Harbor, Argo CD, "
    "Prometheus, Grafana, Loki, Falco, Kyverno, cert-manager and Ingress NGINX), worker-1 and worker-2. The Kind and "
    "K3d clusters on kind-lab and k3d-lab. A cicd-server VM with Gitea, Jenkins, SonarQube, Vault, OWASP ZAP, "
    "Gitleaks and Trivy. Four Linux practice VMs (Ubuntu, Rocky, Alma and openSUSE) with three practice disks "
    "each, and two Ansible nodes."
)


def _panel(c: Canvas, x: float, y: float, w: float, h: float, label: str, accent: str) -> None:
    c.rect(x, y, w, h, PANEL, accent, 1.6, 14, stroke_opacity=0.85)
    c.text(x + 18, y + 26, label, 11.5, accent, 700, spacing="1.3")


def _vm_card(c: Canvas, x: float, y: float, w: float, h: float, name: str, lines: tuple[str, ...]) -> None:
    c.rect(x, y, w, h, CARD, LINE, 1.2, 10)
    c.text(x + 14, y + 26, name, 15, TEXT, 700)
    c.text(x + 14, y + 46, _spec(name), 11.5, MUTED, 400, family=MONO)
    for i, line in enumerate(lines):
        c.text(x + 14, y + 66 + i * 18, line, 12, TEXT)


def build_devops() -> str:
    width, height = 1200, 818
    c = Canvas(width, height, "DevOps Linux Lab topology", DEVOPS_DESC)
    c.text(600, 36, "TOPOLOGY", 13, BLUE, 700, "middle", spacing="2.4")
    c.text(600, 78, "DevOps / DevSecOps Lab", 34, TEXT, 700, "middle")
    c.text(600, 106, "12 VMs  ·  k3s, Kind, K3d, CI/CD, Linux practice and Ansible", 15, MUTED, 400, "middle")

    c.rect(40, 128, 1120, 34, PANEL, BLUE, 1.2, 17, stroke_opacity=0.7)
    c.text(
        600,
        150,
        "One lab network (NETWORK_BASE)  ·  192.168.121.0/24 on libvirt, 192.168.56.0/24 on VirtualBox by default",
        12.5,
        TEXT,
        600,
        "middle",
    )

    # k3s cluster
    y = 184
    _panel(c, 40, y, 1120, 208, "K3S CLUSTER  ·  3 VMS", BLUE)
    _vm_card(c, 56, y + 40, 540, 154, "devops-1", ("k3s control plane and platform services",))
    flow_chips(c, 70, y + 40 + 84, 512, PLATFORM_SERVICES, BLUE, ())
    for i, name in enumerate(("worker-1", "worker-2")):
        _vm_card(c, 56 + 552 + i * 274, y + 40, 262, 154, name, ("k3s agent",))

    # Kind and K3d, CI/CD
    y = 412
    _panel(c, 40, y, 520, 168, "CONTAINER CLUSTERS  ·  2 VMS", GREEN)
    _vm_card(c, 56, y + 40, 238, 114, "kind-lab", ("Kind: Kubernetes in Docker", "1 control plane, 2 workers"))
    _vm_card(c, 306, y + 40, 238, 114, "k3d-lab", ("K3d: k3s in Docker", "1 server, 2 agents"))
    _panel(c, 580, y, 580, 168, "CI/CD SERVER  ·  1 VM", AMBER)
    _vm_card(c, 596, y + 40, 548, 114, "cicd-server", ("DevSecOps pipeline stack",))
    flow_chips(c, 610, y + 40 + 78, 520, CICD_SERVICES, AMBER, ())

    # Linux practice and Ansible
    y = 600
    _panel(c, 40, y, 720, 160, "LINUX PRACTICE  ·  4 VMS", RED)
    practice = (
        ("ubuntu-lab", "Ubuntu 24.04"),
        ("rocky-lab", "Rocky Linux 10"),
        ("alma-lab", "AlmaLinux 10"),
        ("suse-lab", "openSUSE Leap 15.6"),
    )
    for i, (name, os_name) in enumerate(practice):
        _vm_card(c, 56 + i * 175, y + 40, 163, 104, name, (os_name, f"{PRACTICE_DISKS} practice disks"))
    _panel(c, 780, y, 380, 160, "ANSIBLE  ·  2 VMS", "#a78bfa")
    for i, name in enumerate(("node1", "node2")):
        _vm_card(c, 796 + i * 180, y + 40, 168, 104, name, ("Ubuntu 24.04", "Ansible managed node"))

    c.text(
        600,
        788,
        "Provisioned by Vagrant with shell and Ansible. Terraform and OpenTofu are part of the stack. "
        "Forwarded ports bind to 127.0.0.1 only.",
        12,
        MUTED,
        400,
        "middle",
    )
    return c.render()


def render_all() -> dict[Path, str]:
    """Output path -> SVG text for every diagram this script owns."""
    return {AD_SVG: build_ad(), VLAN_SVG: build_vlan(), DEVOPS_SVG: build_devops()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate the AD base, VLAN and DevOps lab topology SVG diagrams.")
    parser.add_argument("--check", action="store_true", help="Do not write; exit 1 if the SVGs on disk differ.")
    args = parser.parse_args(argv)

    stale = []
    for target, svg in render_all().items():
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != svg:
                stale.append(str(target.relative_to(PROJECT_ROOT)))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(svg, encoding="utf-8")
            print(f"Wrote {target.relative_to(PROJECT_ROOT)}")
    if stale:
        print(f"Out of date: {', '.join(stale)}. Run scripts/generate_lab_diagrams.py and commit the result.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
