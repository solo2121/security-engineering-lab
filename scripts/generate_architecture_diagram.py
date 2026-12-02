#!/usr/bin/env python3
"""Generate the architecture diagrams in assets/diagrams/ as SVG.

Two diagrams come from the same data:

* architecture-overview.svg - the README diagram. Large text, one card per lab,
  readable at the width GitHub gives a README image.
* architecture-detail.svg   - the full picture for docs/architecture/architecture.md.
  Adds each lab's VMs or tooling, its LAB_PROFILE options and the shared practices.

Standard library only, so it runs anywhere Python 3 does. Edit the data below,
run the script and commit the SVGs. ``--check`` exits 1 when the committed SVGs
differ from what this script produces, and tests/python/test_architecture_diagram.py
runs the same comparison, so the diagrams cannot drift from this file.

    python3 scripts/generate_architecture_diagram.py            # write the SVGs
    python3 scripts/generate_architecture_diagram.py --check    # verify only

The lab facts (VM counts, profile names) are checked against the Vagrant
profile files by tests/python/test_architecture_diagram.py.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "assets" / "diagrams"

# --- Palette and type -------------------------------------------------------
BG = "#0b1220"
PANEL = "#111a2e"
TEXT = "#e6edf7"
MUTED = "#9fb0c8"
LINE = "#2a3a58"
BLUE = "#4c9aff"
AMBER = "#f5a524"
ROSE = "#ff5c8a"
GREEN = "#3ddc97"
RED = "#ff7b7b"
FONT = "'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


# --- Data -------------------------------------------------------------------
@dataclass(frozen=True)
class Lab:
    tag: str
    title: tuple[str, str]  # two lines, so every card lines up
    detail_title: str
    path: str
    accent: str
    summary: tuple[str, ...]  # overview card text
    detail_summary: tuple[str, ...]  # detail card text
    vm_count: int
    vm_label: str  # "Up to 11 VMs"
    profile_note: str  # overview footer, second line
    status: str | None
    # (section label, chips, chips drawn emphasised)
    sections: tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...]
    profiles: str  # detail footer


LABS: tuple[Lab, ...] = (
    Lab(
        tag="LAB 1",
        title=("Active Directory", "Pentest Lab"),
        detail_title="Active Directory Pentest Lab",
        path="labs/security/active-directory/base",
        accent=BLUE,
        summary=("Attack paths and detection", "in an Active Directory domain", "with cloud, web and LLM targets"),
        detail_summary=(
            "Attack paths, post-exploitation and",
            "detection in an Active Directory domain,",
            "with optional cloud, web and LLM targets.",
        ),
        vm_count=11,
        vm_label="Up to 11 VMs",
        profile_note="6 profiles, default: ad",
        status=None,
        sections=(
            (
                "VIRTUAL MACHINES · 11 IN TOTAL",
                (
                    "DC01",
                    "kali",
                    "WIN10",
                    "CA01-ESC (AD CS)",
                    "DB01",
                    "linux01",
                    "print01",
                    "llm01 (LLM lab)",
                    "cloud-pentest (LocalStack)",
                    "metasploitable2",
                    "juice-shop",
                ),
                ("DC01", "kali"),
            ),
        ),
        profiles="minimal, ad (default), web, cloud, llm, full",
    ),
    Lab(
        tag="LAB 2",
        title=("AD Pentest Lab:", "VLAN Edition"),
        detail_title="AD Pentest Lab: VLAN Edition",
        path="labs/security/active-directory/vlan-segmented",
        accent=AMBER,
        summary=("The same AD domain behind", "an OPNsense firewall, with", "VLAN segmentation"),
        detail_summary=(
            "The AD environment behind an OPNsense",
            "firewall, with VLAN segmentation, controlled",
            "routing and lateral-movement limits.",
        ),
        vm_count=12,
        vm_label="Up to 12 VMs",
        profile_note="5 profiles, default by host RAM",
        status=None,
        sections=(
            (
                "VIRTUAL MACHINES · 12 IN TOTAL",
                (
                    "opnsense (firewall)",
                    "DC01",
                    "kali",
                    "WIN10",
                    "CA01-ESC",
                    "DB01",
                    "linux01",
                    "print01",
                    "llm01",
                    "cloud-pentest",
                    "metasploitable2",
                    "juice-shop",
                ),
                ("opnsense (firewall)",),
            ),
        ),
        profiles="minimal, ad, cloud, llm, full",
    ),
    Lab(
        tag="LAB 3",
        title=("DevOps /", "DevSecOps Lab"),
        detail_title="DevOps / DevSecOps Lab",
        path="labs/infrastructure/devops-linux-lab",
        accent=ROSE,
        summary=("Kubernetes, GitOps,", "observability and runtime", "security on a k3s cluster"),
        detail_summary=(
            "Kubernetes platform engineering: GitOps,",
            "registry, observability, runtime security",
            "and CI/CD on a k3s cluster.",
        ),
        vm_count=12,
        vm_label="Up to 12 VMs",
        profile_note="3 profiles: minimal, dev, full",
        status=None,
        sections=(
            (
                "PLATFORM AND TOOLING · UP TO 12 VMS",
                (
                    "k3s",
                    "Harbor",
                    "Argo CD",
                    "Prometheus",
                    "Grafana",
                    "Loki",
                    "Falco",
                    "Kyverno",
                    "cert-manager",
                    "Gitea",
                    "Jenkins",
                    "SonarQube",
                    "Vault",
                    "ZAP",
                    "Trivy",
                    "Kind",
                    "K3d",
                ),
                (),
            ),
        ),
        profiles="minimal, dev, full",
    ),
    Lab(
        tag="LAB 4",
        title=("Windows Server", "Hardening Lab"),
        detail_title="Windows Server Hardening Lab",
        path="labs/security/windows-hardening",
        accent=GREEN,
        summary=("CIS-inspired Windows Server", "baseline, with each control", "mapped to the attack it stops"),
        detail_summary=(
            "A CIS-inspired baseline for a Windows Server",
            "2022 domain controller, with each control",
            "mapped to the attack it stops.",
        ),
        vm_count=2,
        vm_label="2 VMs",
        profile_note="Default or full profile",
        status="Experimental · v0.1.0",
        sections=(
            ("VIRTUAL MACHINES · 2", ("dc01-hardened", "win-member"), ()),
            (
                "CONTROLS VERIFIED",
                ("LLMNR / NetBIOS disabled", "SMB signing required", "NTLMv1 / LM refused", "Print Spooler disabled"),
                (),
            ),
        ),
        profiles="default: dc01-hardened; full adds win-member",
    ),
)

SAFETY_HEADLINE = "Intentionally vulnerable. Run only on isolated systems you own or are authorized to test."
ARM_NOTE = "Apple Silicon (ARM64) is not supported"

PANELS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    (
        RED,
        "Isolation and safe use",
        (
            "Intentionally vulnerable: test only what you are authorized to",
            "Run on isolated host-only networks, never on production",
            "DevOps lab forwards its ports on 127.0.0.1 only",
            "Never commit secrets, keys or host-specific details",
        ),
    ),
    (
        BLUE,
        "Automation",
        (
            "Vagrant: modular, profile-driven files for each lab",
            "Shell and PowerShell provisioners",
            "Ansible roles and Terraform/OpenTofu (DevOps lab)",
            "Python helpers such as vagrant_manager.py",
        ),
    ),
    (
        GREEN,
        "Continuous integration (GitHub Actions)",
        (
            "Shell, Python and Ansible linting, plus unit tests",
            "Vagrantfile validation for libvirt and VirtualBox",
            "Secret scanning (detect-secrets) and CodeQL",
            "Doc link checks. CI does not boot every VM",
        ),
    ),
)


# --- Drawing helpers --------------------------------------------------------
class Canvas:
    """Collects SVG elements; every coordinate is explicit so output is stable."""

    def __init__(self, width: int, height: int, title: str, desc: str) -> None:
        self.width = width
        self.height = height
        self.parts: list[str] = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}" role="img" aria-labelledby="t d" font-family="{FONT}">',
            f'<title id="t">{escape(title)}</title>',
            f'<desc id="d">{escape(desc)}</desc>',
            '<defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{MUTED}"/></marker></defs>',
            f'<rect width="{width}" height="{height}" fill="{BG}"/>',
        ]

    def text(
        self,
        x: float,
        y: float,
        value: str,
        size: float = 13,
        fill: str = TEXT,
        weight: int = 400,
        anchor: str = "start",
        family: str | None = None,
        spacing: str | None = None,
    ) -> None:
        extra = (f' font-family="{family}"' if family else "") + (f' letter-spacing="{spacing}"' if spacing else "")
        self.parts.append(
            f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{extra}>{escape(value)}</text>'
        )

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: str = PANEL,
        stroke: str = LINE,
        stroke_width: float = 1.2,
        radius: float = 12,
        fill_opacity: float | None = None,
        stroke_opacity: float | None = None,
    ) -> None:
        fo = f' fill-opacity="{fill_opacity:g}"' if fill_opacity is not None else ""
        so = f' stroke-opacity="{stroke_opacity:g}"' if stroke_opacity is not None else ""
        self.parts.append(
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{radius:g}" fill="{fill}"{fo} '
            f'stroke="{stroke}"{so} stroke-width="{stroke_width:g}"/>'
        )

    def line(self, x1: float, y1: float, x2: float, y2: float, arrow: bool = False, color: str = LINE) -> None:
        marker = ' marker-end="url(#ar)"' if arrow else ""
        self.parts.append(
            f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{color}" stroke-width="1.6"{marker}/>'
        )

    def path(self, d: str) -> None:
        self.parts.append(f'<path d="{d}" stroke="{LINE}" stroke-width="1.6" fill="none"/>')

    def circle(self, x: float, y: float, r: float, fill: str) -> None:
        self.parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"/>')

    def render(self) -> str:
        return "\n".join([*self.parts, "</svg>"]) + "\n"


def chip_width(label: str) -> float:
    return len(label) * 6.9 + 18


def draw_chip(c: Canvas, x: float, y: float, label: str, accent: str, strong: bool) -> None:
    c.rect(
        x,
        y,
        chip_width(label),
        24,
        accent,
        accent,
        1,
        6,
        fill_opacity=0.30 if strong else 0.13,
        stroke_opacity=0.75 if strong else 0.45,
    )
    c.text(x + 9, y + 16, label, 12, TEXT, 600 if strong else 400)


def flow_chips(
    c: Canvas, x0: float, y0: float, max_width: float, labels: tuple[str, ...], accent: str, strong: tuple[str, ...]
) -> float:
    """Lay chips out left to right, wrapping at max_width. Returns the bottom edge."""
    x, y = x0, y0
    for label in labels:
        width = chip_width(label)
        if x + width > x0 + max_width:
            x, y = x0, y + 32
        draw_chip(c, x, y, label, accent, label in strong)
        x += width + 8
    return y + 24


def draw_tag(c: Canvas, x: float, y: float, lab: Lab, card_width: float, size: float = 13) -> None:
    c.rect(x + 18, y + 16, 62, 26, lab.accent, lab.accent, 1, 6)
    c.text(x + 49, y + 34, lab.tag, size, BG, 800, "middle", spacing="0.8")
    if lab.status:
        width = len(lab.status) * 6.6 + 18
        c.rect(x + card_width - 18 - width, y + 16, width, 26, "none", MUTED, 1.2, 13)
        c.text(x + card_width - 18 - width / 2, y + 33, lab.status, 12, TEXT, 600, "middle")


# --- Diagrams ---------------------------------------------------------------
OVERVIEW_DESC = (
    "A host machine (x86_64 Linux, macOS or Windows) runs KVM with libvirt or VirtualBox. Vagrant, driven by "
    "the LAB_PROFILE setting, deploys four independent labs: Active Directory Pentest, Active Directory Pentest "
    "VLAN Edition with an OPNsense firewall, DevOps/DevSecOps on k3s, and the experimental Windows Server "
    "Hardening lab. The labs are intentionally vulnerable and must run only on isolated systems you are "
    "authorized to test. Apple Silicon is not supported."
)
DETAIL_DESC = (
    "A host machine (x86_64 Linux, macOS or Windows) runs KVM/QEMU with libvirt or VirtualBox. Vagrant and shell, "
    "PowerShell, Ansible and Terraform/OpenTofu provisioners deploy four independent labs, each shown with its "
    "path, virtual machines or tooling and LAB_PROFILE options. Shared practices: isolated and authorized use "
    "only, automation, and continuous integration checks."
)


def build_overview() -> str:
    c = Canvas(1200, 640, "Security Engineering Lab architecture overview", OVERVIEW_DESC)
    c.text(600, 36, "ARCHITECTURE OVERVIEW", 13, BLUE, 700, "middle", spacing="2.4")
    c.text(600, 80, "Security Engineering Lab", 38, TEXT, 700, "middle")
    c.text(600, 110, "Modular  ·  Isolated  ·  Reproducible", 16, MUTED, 400, "middle", spacing="1")

    steps = (
        ("HOST", "Your x86_64 host", "Linux, macOS or Windows"),
        ("HYPERVISOR", "KVM or VirtualBox", "KVM with libvirt is primary"),
        ("VAGRANT", "Declarative VMs", "LAB_PROFILE picks the VMs"),
        ("LABS", "Four independent labs", "Deploy any one on its own"),
    )
    box_w, gap, box_y, box_h = 250, 40, 134, 86
    for i, (label, title, sub) in enumerate(steps):
        x = 40 + i * (box_w + gap)
        c.rect(x, box_y, box_w, box_h)
        c.text(x + 18, box_y + 26, label, 12, MUTED, 700, spacing="1.4")
        c.text(x + 18, box_y + 53, title, 17, TEXT, 600)
        c.text(x + 18, box_y + 75, sub, 14, MUTED)
        if i < len(steps) - 1:
            c.line(x + box_w + 6, box_y + box_h / 2, x + box_w + gap - 6, box_y + box_h / 2, arrow=True, color=MUTED)

    card_w, card_gap, card_y, card_h = 265, 20, 268, 292
    xs = [40 + i * (card_w + card_gap) for i in range(len(LABS))]
    rail_y = 244
    last_x = xs[-1] + card_w / 2
    c.path(f"M{last_x:g} {box_y + box_h} V{rail_y}")
    c.path(f"M{xs[0] + card_w / 2:g} {rail_y} H{last_x:g}")
    for x in xs:
        c.line(x + card_w / 2, rail_y, x + card_w / 2, card_y - 2, arrow=True)
    c.rect(600 - 138, rail_y - 15, 276, 30, BG, LINE, 1.2, 15)
    c.text(600, rail_y + 5, "Independent lab environments", 14, TEXT, 600, "middle")

    for x, lab in zip(xs, LABS):
        c.rect(x, card_y, card_w, card_h, PANEL, lab.accent, 1.6, 14, stroke_opacity=0.85)
        draw_tag(c, x, card_y, lab, card_w)
        c.text(x + 18, card_y + 76, lab.title[0], 20, TEXT, 700)
        c.text(x + 18, card_y + 100, lab.title[1], 20, TEXT, 700)
        for j, line in enumerate(lab.summary):
            c.text(x + 18, card_y + 138 + j * 21, line, 14, MUTED)
        divider = card_y + 214
        c.line(x + 18, divider, x + card_w - 18, divider)
        c.text(x + 18, divider + 30, lab.vm_label, 17, lab.accent, 700)
        c.text(x + 18, divider + 54, lab.profile_note, 13.5, MUTED)

    band_y, band_h = 584, 44
    c.rect(40, band_y, 1120, band_h, PANEL, LINE, 1.2, 12)
    c.rect(40, band_y, 5, band_h, RED, RED, 0, 0)
    c.text(62, band_y + 28, SAFETY_HEADLINE, 15, TEXT, 600)
    c.text(1142, band_y + 28, ARM_NOTE, 13, MUTED, 400, "end")
    return c.render()


def build_detail() -> str:
    c = Canvas(1600, 1030, "Security Engineering Lab architecture detail", DETAIL_DESC)
    c.text(800, 60, "Security Engineering Lab", 40, TEXT, 700, "middle")
    c.text(800, 92, "Architecture detail", 21, BLUE, 600, "middle")
    c.text(800, 118, "Modular  ·  Isolated  ·  Reproducible", 15, MUTED, 400, "middle", spacing="1")

    steps = (
        ("HOST MACHINE", "x86_64 host", ("Linux, macOS or Windows", "Linux with KVM is primary")),
        ("HYPERVISOR (CHOOSE ONE)", "KVM/QEMU + libvirt", ("or VirtualBox",)),
        ("VAGRANT", "Declarative provisioning", ("LAB_PROFILE selects the VMs to start",)),
        ("PROVISIONING", "Shell, PowerShell, Ansible", ("Terraform/OpenTofu (DevOps lab)",)),
        ("LABS", "Four independent labs", ("Deploy any one on its own",)),
    )
    px, pw, pg, py, ph = 40, 275, 36, 142, 104
    for i, (label, title, lines) in enumerate(steps):
        x = px + i * (pw + pg)
        c.rect(x, py, pw, ph)
        c.text(x + 18, py + 26, label, 11, MUTED, 700, spacing="1.2")
        c.text(x + 18, py + 55, title, 17, TEXT, 600)
        for j, line in enumerate(lines):
            c.text(x + 18, py + 78 + j * 18, line, 13, MUTED)
        if i < len(steps) - 1:
            c.line(x + pw + 6, py + ph / 2, x + pw + pg - 6, py + ph / 2, arrow=True, color=MUTED)

    card_w, card_gap, card_y, card_h = 365, 20, 304, 452
    xs = [40 + i * (card_w + card_gap) for i in range(len(LABS))]
    rail_y = 272
    last_box_x = px + 4 * (pw + pg) + pw / 2
    c.path(f"M{last_box_x:g} {py + ph} V{rail_y}")
    c.path(f"M{xs[0] + card_w / 2:g} {rail_y} H{last_box_x:g}")
    for x in xs:
        c.line(x + card_w / 2, rail_y, x + card_w / 2, card_y - 2, arrow=True)
    c.rect(800 - 132, rail_y - 14, 264, 28, BG, LINE, 1.2, 14)
    c.text(800, rail_y + 5, "Independent lab environments", 13, TEXT, 600, "middle")

    for x, lab in zip(xs, LABS):
        c.rect(x, card_y, card_w, card_h, PANEL, lab.accent, 1.6, 14, stroke_opacity=0.85)
        draw_tag(c, x, card_y, lab, card_w)
        c.text(x + 18, card_y + 76, lab.detail_title, 18, TEXT, 700)
        c.text(x + 18, card_y + 98, lab.path, 11, MUTED, 400, family=MONO)
        for j, line in enumerate(lab.detail_summary):
            c.text(x + 18, card_y + 128 + j * 19, line, 13, TEXT)
        y = card_y + 200
        for label, chips, strong in lab.sections:
            c.text(x + 18, y + 8, label, 10.5, MUTED, 700, spacing="1.1")
            y = flow_chips(c, x + 18, y + 20, card_w - 36, chips, lab.accent, strong) + 20
        footer = card_y + card_h - 50
        c.line(x + 18, footer, x + card_w - 18, footer)
        c.text(x + 18, footer + 20, "LAB_PROFILE", 10.5, MUTED, 700, spacing="1.1")
        c.text(x + 18, footer + 38, lab.profiles, 11, TEXT, 400, family=MONO)

    panel_y, panel_h, panel_w, panel_gap = 780, 186, 493, 20
    for i, (accent, title, items) in enumerate(PANELS):
        x = 40 + i * (panel_w + panel_gap)
        c.rect(x, panel_y, panel_w, panel_h, PANEL, LINE, 1.2, 14)
        c.rect(x, panel_y, 5, panel_h, accent, accent, 0, 0)
        c.text(x + 24, panel_y + 32, title, 15, TEXT, 700)
        for j, item in enumerate(items):
            c.circle(x + 28, panel_y + 58 + j * 30, 2.6, accent)
            c.text(x + 40, panel_y + 62 + j * 30, item, 13, TEXT)

    c.text(
        800,
        1002,
        "Apple Silicon (ARM64) hosts are not supported. See the README for resource requirements and provider "
        "support per lab.",
        12,
        MUTED,
        400,
        "middle",
    )
    return c.render()


def render_all() -> dict[str, str]:
    """File name -> SVG text for every diagram this script owns."""
    return {
        "architecture-overview.svg": build_overview(),
        "architecture-detail.svg": build_detail(),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate the architecture SVG diagrams.")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR, help="Where to write the SVGs.")
    parser.add_argument("--check", action="store_true", help="Do not write; exit 1 if the SVGs on disk differ.")
    args = parser.parse_args(argv)

    stale = []
    for name, svg in render_all().items():
        target = args.output_dir / name
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != svg:
                stale.append(name)
        else:
            args.output_dir.mkdir(parents=True, exist_ok=True)
            target.write_text(svg, encoding="utf-8")
            print(f"Wrote {target}")
    if stale:
        print(f"Out of date: {', '.join(stale)}. Run scripts/generate_architecture_diagram.py and commit the result.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
