# Scripts

Repository-wide helper scripts. These operate on the repo as a whole (host
readiness, structure/documentation health) rather than on a single lab —
lab-specific scripts live alongside each lab under `labs/*/scripts/`.

---

## Directory Map

| Script | Purpose |
|--------|---------|
| [`check-prerequisites.sh`](check-prerequisites.sh) | Diagnoses whether a host is ready to deploy the labs (virtualization, KVM, libvirt, Vagrant, plugins, disk/RAM, network). Read-only — it never installs anything, only reports PASS/WARN/FAIL with a fix command for each failure. |
| [`validate_lab.py`](validate_lab.py) | Safe, read-only repository health check — verifies structure, required files, Vagrantfile syntax, and documentation consistency. Never starts VMs or touches the network. |
| [`check_doc_references.py`](check_doc_references.py) | Scans doc-index bullets/tables (e.g. `` - **`docs/foo.md`** – ... ``) for backtick-quoted filenames that don't resolve to a real file. Catches drift that `markdown-link-check` can't, since it only checks real `[text](path)` links, not plain filename references. |
| [`check_box_availability.py`](check_box_availability.py) | Asks Vagrant Cloud (and the Rocky download server) whether every box listed in [`box_manifest.json`](box_manifest.json) still exists for the providers and pinned versions the labs need. A missing box fails; a network error only warns. Runs weekly in `.github/workflows/box-availability.yml`. Needs network access. |
| [`box_manifest.json`](box_manifest.json) | The list of boxes and direct downloads the labs use. A test fails if it drifts from the Vagrantfiles, so update it when you add or change a box. |
| [`check_own_urls.py`](check_own_urls.py) | Fails when a markdown file links to a release or release asset of this repository that returns 404 (for example the `media-v1` recordings). Runs in the doc-links CI job. Needs network access. |
| [`generate_lab_diagrams.py`](generate_lab_diagrams.py) | Writes the AD base, VLAN and DevOps lab topology diagrams (`ad-pentest-topology.svg`, `vlan-topology.svg`, `devops-topology.svg`) next to each lab's README. Standard library only. `--check` fails if the committed SVGs are out of date; `tests/python/test_lab_diagrams.py` runs that check and compares the VLANs, VMs, IPs, sizes and services with the labs' Ruby files and README. |
| [`generate_architecture_diagram.py`](generate_architecture_diagram.py) | Writes `assets/diagrams/architecture-overview.svg` (README) and `architecture-detail.svg` (architecture doc). Standard library only. `--check` fails if the committed SVGs are out of date; `tests/python/test_architecture_diagram.py` runs that check and compares the VM and profile counts with the labs' Vagrant files. |

---

## Usage

```bash
# Check host readiness before deploying any lab
./scripts/check-prerequisites.sh

# Also check plugins needed for the AD Pentest Lab / VLAN Lab
./scripts/check-prerequisites.sh --lab1
./scripts/check-prerequisites.sh --lab2
./scripts/check-prerequisites.sh --all

# Validate repository structure and docs
python3 scripts/validate_lab.py
python3 scripts/validate_lab.py --verbose
python3 scripts/validate_lab.py --skip-vagrant   # CI without libvirt

# Catch dangling filenames in doc-index bullets/tables
python3 scripts/check_doc_references.py
python3 scripts/check_doc_references.py --verbose

# Check that every Vagrant box the labs download is still published (network)
python3 scripts/check_box_availability.py
python3 scripts/check_box_availability.py --strict   # also fail on network errors

# Check links to this repo's own releases (network)
python3 scripts/check_own_urls.py
```

These are also wrapped as `make prereq`, `make validate-repo`, `make docs-refs`,
`make box-check` and `make own-urls` — see the [`Makefile`](../Makefile) for the
full list of developer targets.

---

## Related Documentation

- [`../docs/setup/installation.md`](../docs/setup/installation.md)
- [`../docs/setup/troubleshooting.md`](../docs/setup/troubleshooting.md)
- [`../docs/dependencies.md`](../docs/dependencies.md)
- [`../CONTRIBUTING.md`](../CONTRIBUTING.md)
