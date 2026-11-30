# System Administration Tooling

This directory contains Linux administration scripts for maintenance, monitoring, hardening, Git workflow support, and general workstation and server utilities. The scripts are designed to demonstrate practical day-2 operations skills alongside the larger lab environments in this repository.

---

## Directory Map

| Directory | Contents |
|-----------|----------|
| [`monitoring/`](monitoring/) | System monitoring, security monitoring, and log analysis scripts |
| [`system-hardening/`](system-hardening/) | Linux audit, user audit, network audit, ClamAV, and rootkit scan helpers |
| [`utilities/`](utilities/) | Timeshift, UFW, BIND, Git, Kubernetes and memory-cleanup helpers |

---

## Tool Reference

Each script is interactive or prints its own usage. Read it before running it; the descriptions below come from the script headers.

| Script | What it does |
|--------|--------------|
| [`monitoring/system-monitor.sh`](monitoring/system-monitor.sh) | Interactive monitoring: open ports, process resource use, network connections, CPU, memory, disk and load |
| [`monitoring/sec-monitor.sh`](monitoring/sec-monitor.sh) | Reviews listening sockets, outbound connections, suspicious processes, temporary files and security signals, with allowlists for desktop use |
| [`monitoring/log-analyzer.sh`](monitoring/log-analyzer.sh) | Interactive log triage for system, auth, kernel and web logs, with filtering and live views |
| [`system-hardening/linaudit.sh`](system-hardening/linaudit.sh) | Full Linux audit: security checks, suspicious files and processes, open ports and password policy, with a terminal summary and a detailed report |
| [`system-hardening/user-audit.sh`](system-hardening/user-audit.sh) | Reviews login-capable accounts, UID 0 accounts, sudo privileges, password aging, locked accounts and shells |
| [`system-hardening/network-audit.sh`](system-hardening/network-audit.sh) | Reviews interfaces, routing, listening sockets, exposed services, firewall status and DNS settings |
| [`system-hardening/clam-scan.sh`](system-hardening/clam-scan.sh) | ClamAV manager: signature updates, quick and custom scans, quarantine and scan statistics |
| [`system-hardening/rootkit-scan.sh`](system-hardening/rootkit-scan.sh) | Coordinates `chkrootkit` and `rkhunter` scans, log review and reports |
| [`system-hardening/sec-mon.py`](system-hardening/sec-mon.py) | Real-time monitor of open ports, listening services and CPU, memory and disk use, with logging (`sudo python3 sec-mon.py -i 30 --logfile <file> -v`) |
| [`utilities/ufw-manager.sh`](utilities/ufw-manager.sh) | Menu-driven UFW: status, rules, logging, enable and disable (needs `ufw` and root) |
| [`utilities/bind-manager.sh`](utilities/bind-manager.sh) | BIND administration: install, base configuration, zones, records, validation, status and logging |
| [`utilities/timeshift-manager.sh`](utilities/timeshift-manager.sh) | Timeshift snapshots: create, list, delete, restore and log |
| [`utilities/kube-manager.sh`](utilities/kube-manager.sh) | Kubernetes administration utility (needs Bash 5+, `kubectl` and `jq`) |
| [`utilities/git-management.sh`](utilities/git-management.sh) | Interactive Git helper for status, branches, commits, remotes and sync |
| [`utilities/free_mem.sh`](utilities/free_mem.sh) | Shows memory pressure and safely clears the page cache, dentries and inodes when appropriate |

---

## Portfolio Highlights

- Bash and Python scripts for common Linux administration workflows.
- Security-focused audit and hardening helpers.
- Monitoring scripts that support log review and host-health awareness.
- Practical utilities that reflect real workstation and server maintenance tasks.

---

## Example Usage

Review scripts before running them, then execute them from the repository root or the script directory as appropriate:

```bash
cd sysadmin/monitoring
./system-monitor.sh
```

```bash
cd sysadmin/system-hardening
./network-audit.sh
```

Some scripts may require elevated privileges because they inspect logs, packages, firewall state, users, or system services.

---

## Operating Guidelines

- Run audit scripts before making hardening changes so you have a baseline.
- Use least privilege where possible; only use `sudo` when a script requires it.
- Read script output before applying any remediation steps.
- Test changes in a VM before applying them to a production workstation or server.
- Keep backups before making firewall, user, or package-management changes.

---

## Related Documentation

- [`../../docs/setup/installation.md`](../../docs/setup/installation.md)
- [`../../docs/setup/troubleshooting.md`](../../docs/setup/troubleshooting.md)
- [`../../docs/guides/workflows/workflows.md`](../../docs/guides/workflows/workflows.md)
- [`../../docs/security-scope.md`](../../docs/security-scope.md)
