# Security Tooling

This directory contains standalone security scripts and experiments for authorized lab use. The tools support reconnaissance, network analysis, detection engineering, wireless lab practice, and intentionally vulnerable security-testing workflows.

Use these tools only on systems and lab networks you own or are explicitly authorized to test. For project-wide boundaries, read [`../../docs/security-scope.md`](../../docs/security-scope.md).

---

## Directory Map

| Directory | Contents |
|-----------|----------|
| [`audit/`](audit/) | Cisco switch audit tooling (SSH/Telnet credential checks, reporting) |
| [`network/`](network/) | Firewall scan wrapper, Scapy port scanner, tcpdump wrapper, and Ettercap menu |
| [`exploitation/`](exploitation/) | Educational exploit script covering SQLi, XSS, directory bruteforce, and SSRF testing |
| [`reconnaissance/`](reconnaissance/) | Amass, nmap, and port-scanning helpers |
| [`wireless/`](wireless/) | Wireless lab tooling, including evil-twin experimentation |

---

## Tool Reference

The descriptions come from the script headers and function names. Check each script before execution.

| Script | What it does |
|--------|--------------|
| [`audit/cisco-switch-audit.py`](audit/cisco-switch-audit.py) | Scans for Cisco switches, tests SSH and Telnet credentials, and writes a report |
| [`exploitation/exploit.py`](exploitation/exploit.py) | Menu-driven helper for payload generation and testing (SQLi, XSS, directory bruteforce, SSRF). Asks for an authorization acknowledgement at startup |
| [`network/firewall-scan.sh`](network/firewall-scan.sh) | Runs several Nmap techniques (SYN, ACK, FIN, NULL, Xmas, Window, service and OS detection, evasion attempts) to map open ports and firewall rules |
| [`network/scapy-port-scan.py`](network/scapy-port-scan.py) | Scapy port scanner with SYN, connect, FIN, Xmas, NULL and UDP scans and evasion options (decoys, fragmentation, source port, timing) |
| [`network/tcpdump-wrapper.py`](network/tcpdump-wrapper.py) | Interactive `tcpdump` wrapper: choose the interface, filters, packet count and save location |
| [`network/ettercap-menu.py`](network/ettercap-menu.py) | Interactive menu for Ettercap (discovery, ARP poisoning, capture and protocol analysis) with safety checks |
| [`reconnaissance/port-scanner.py`](reconnaissance/port-scanner.py) | Async TCP connect scanner with banner grabbing, service identification and JSON output. `--syn` and `--udp` fall back to TCP connect and say so |
| [`reconnaissance/nmap-menu.py`](reconnaissance/nmap-menu.py) | Interactive Nmap menu with target validation, decoy and spoof options, and firewall-evasion, complete and custom scans |
| [`reconnaissance/enum4linux-menu.py`](reconnaissance/enum4linux-menu.py) | Interactive wrapper for `enum4linux` SMB enumeration |
| [`reconnaissance/amass-scan.sh`](reconnaissance/amass-scan.sh) | Automates OWASP Amass domain enumeration with several scan types |
| [`wireless/evil-twin.py`](wireless/evil-twin.py) | Example evil-twin helper with explicit subprocess cleanup, for authorized wireless labs |

---

## Portfolio Highlights

- Python and Bash tooling for practical security operations.
- Clear separation between reconnaissance, detection, testing, and wireless experiments.
- Lab-oriented scripts that support controlled attack-and-defense learning.
- Integration with the larger lab environments under [`../../labs/security/`](../../labs/security/).

---

## Example Usage

Run scripts from their own directories so relative paths and output files stay predictable:

```bash
cd security/reconnaissance
python3 port-scanner.py
```

```bash
cd security/network
./firewall-scan.sh
```

Check each script before execution and confirm the target is within your authorized lab scope.

---

## Safety Rules

- Do not scan public IP ranges without written authorization.
- Do not run credential, exploit, wireless, or packet-capture tooling on networks you do not control.
- `exploitation/exploit.py` asks for an authorization acknowledgement at startup. Type the phrase when prompted, or set `EXPLOIT_LAB_ACK=I_AM_AUTHORIZED` for scripted runs inside your lab.
- Keep testing inside isolated VMs or lab VLANs.
- Treat generated output as sensitive until reviewed.
- Prefer defense, validation, and remediation notes alongside offensive findings.

---

## Related Labs

- [`../../labs/security/active-directory/base/`](../../labs/security/active-directory/base/)
- [`../../labs/security/active-directory/vlan-segmented/`](../../labs/security/active-directory/vlan-segmented/)
- [`../../docs/security-scope.md`](../../docs/security-scope.md)
