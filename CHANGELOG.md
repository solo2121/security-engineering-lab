# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

- Finished the VLAN lab's attack guide. Sections 8-15 (Modern AD Attacks, Lateral Movement
  Across VLANs, Domain Compromise, Cloud Attacks, LLM Security Testing, Web Application Attacks,
  Post-Exploitation and Persistence, Lab Reset) were a stub; they're now written out in full,
  with an Attack Path Summary and extended Detection Map to match.
- The DevOps lab no longer installs Harbor with a placeholder password. Without `HARBOR_PASS`,
  setup stops and says what to run.
- Renamed the DevOps lab's control plane VM from `devops-1` to `control-1`. Destroy the old VMs
  before you update, then create them again.
- Added a start-to-finish DevOps lab exercise: build an image, deploy it with Argo CD, block a
  privileged change with Kyverno and catch a shell with Falco.
- Fixed a Kyverno example in the lab guide that used `kubectl run --limits`, which no longer exists.
- The DevOps lab VMs that grow their root disk now grow it to 40 GB, not 64 GB. Existing VMs
  don't change.
- Ruff now also runs the bugbear (`B`) rules and no longer ignores bare `except`.
- Fixed Falco crash-looping on the DevOps lab. It now installs chart 9.2.2 with the `modern_ebpf`
  driver instead of compiling a kernel module, and the Falco exercises match its rules.
- CI now checks the PowerShell scripts: syntax errors fail the build, and PSScriptAnalyzer findings
  are reported.
- Fixed a syntax error that stopped the VLAN lab's `dc-phase5` (users and groups) from running.
- Fixed the DevOps lab's `validate-lab.sh`, which stopped after its first check. It now runs the
  cluster checks on `devops-1`.
- Fixed DevOps workers being unable to pull from Harbor (`x509: certificate signed by unknown
  authority`). They now trust Harbor's CA, and `devops-1` verifies it too.
- Fixed DevOps workers failing to join a rebuilt cluster because the token from the old one was kept.
- The DevOps lab's workers and Ansible nodes now keep the box's 30 GB disk. Existing VMs don't change.
- `vagrant up` now explains how to build a Windows box that's missing, instead of failing with a
  download error.
- `linux01`, `llm01`, `cloud-pentest` and `juice-shop` now run Ubuntu 24.04 from `solo2121/ubuntu-2404`.
  `UBUNTU2204_BOX` is now `UBUNTU2404_BOX`. Destroy and recreate those VMs to move them.
- Fixed `cloud-pentest` setup: use Ubuntu's Compose package, install the AWS tools in a virtual
  environment, and pin LocalStack to 4.4.0, since `latest` needs an account.
- Fixed the DevOps lab's root disk growth, which failed with `vda: does not exist`.
- Ready for HashiCorp's box service closing on 2026-12-31: AlmaLinux boxes on VirtualBox come from
  AlmaLinux's catalog, the guides use the `solo2121/` Ubuntu box, and `docs/guides/own-boxes.md`
  says what VirtualBox users should save.

### Fixed

- Checked the documentation against the labs. Rewrote the workflow guides, which used VM names, paths and commands that did not exist, and corrected outdated box names, versions and addresses.
- Removed the old change history and notes about retired machines from the lab READMEs and guides.
- Removed old change history from the Vagrantfile headers and the DevOps lab README.
- CI now fails on Bandit findings in `tools/lib`, and the root README links to the Docker-only LLM lab.

---

## [3.0.0] - 2026-12-26 — Repository release

### Lab managers

- Both AD lab managers can start any VM, not only those in the current profile. "Halt All" stops every VM.
- `publish.sh` uploads only the boxes you have built.

### Boxes and platforms

- On libvirt the labs now use the `solo2121/` boxes by default; `LAB_BOXES` is gone.
- Removed openSUSE (`suse-lab`). The DevOps lab has 11 VMs.
- `build.sh` adds boxes as `solo2121/<name>`; `use-local-boxes.sh` is gone.
- On Kali the AD labs install `kali-linux-headless`, and the DevOps cluster VMs grow their disk to 64 GB.

### Breaking

- **Windows 11 replaces Windows 10.** The workstation in the Active Directory and segmented labs
  is now `win11`, with the same IP address, 4 GB of RAM and your own `windows-11` box. The
  Windows 10 template is gone. If you have a `win10` VM, destroy it before updating. The
  `LAB_WINDOWS` choice is gone too.

- **Windows boxes are yours to build.** The labs no longer download the `peru/windows-*-eval`
  boxes. Build `windows-server-2022` and `windows-11` with `tools/packer` first. `DB01` and
  `print01` in the segmented lab now use Server 2022. See `docs/guides/windows-boxes.md`.

### Removed

- Metasploitable2 is gone from the Active Directory lab and the segmented lab. It was
  the oldest machine in both and needed a third-party box. If you still have the VM, run
  `LAB_PROFILE=full vagrant destroy metasploitable2` before updating. The base lab now has up to 10 VMs
  and the segmented lab 11.

### Added

- **Own Vagrant boxes.** The labs run on boxes built from the templates in `tools/packer`. The
  weekly box check also watches the released box files, and `publish.sh` won't overwrite a released
  box unless told to.

### Changed

- **The four Linux practice VMs boot clean.** `ubuntu-lab`, `rocky-lab` and `alma-lab` skip the lab
  tooling by default and keep their three practice disks, for Linux+, LFCS and RHCSA study; `LINUX_LAB_EXTRAS=true`
  restores the old setup. All Linux VMs, in the DevOps lab and the AD labs, also install `bash-completion`.
- **AD base lab topology diagram is SVG, generated and checked.** `ad-pentest-topology.svg` replaces the PNG, which
  still drew `exch01` and `sp01` (removed in v1.11), said "13+ components" and listed 6 workstations and servers. It
  comes from `scripts/generate_lab_diagrams.py`, and `tests/python/test_lab_diagrams.py` checks the VMs, IPs, memory,
  vCPUs and profile membership against `vagrant/constants.rb` and `vagrant/profiles.rb`.
- **VLAN and DevOps topology diagrams are SVG, generated and checked.** `vlan-topology.svg` and
  `devops-topology.svg` replace the two 1.4 MB PNGs and use the style of the architecture diagrams. The DevOps PNG
  had drifted from the lab (separate GitLab, Nexus and PostgreSQL hosts that do not exist, wrong IPs, no `kind-lab`,
  `k3d-lab` or `cicd-server`, and "no internet access"). `scripts/generate_lab_diagrams.py` draws both, and
  `tests/python/test_lab_diagrams.py` fails if the VLANs, VM names, IPs, sizes or services stop matching the Vagrant
  files and README. It replaces `scripts/generate_topology_diagram.py`, its Graphviz CI job and
  `test_topology_diagram_sync.py`.

- **Architecture diagrams are generated SVGs.** `assets/diagrams/architecture-overview.svg` (about 10 KB, sized for
  the README) and `architecture-detail.svg` (for `docs/architecture/architecture.md`) replace the 3.3 MB PNG. They
  come from `scripts/generate_architecture_diagram.py`, and a test fails if they drift from the script or from the labs'
  VM and profile counts. They now show the macOS and Windows VirtualBox hosts, OPNsense in the VLAN lab, the LLM lab,
  the experimental Windows Hardening lab and the isolation and authorized-use rule, and no longer say
  "Enterprise-Ready". The README embed has a descriptive alt text and links to the detailed view.
- **Documentation audit.** `scripts/README.md` now covers the box availability check, the box manifest, the
  own-release link check and the topology generator, and `make box-check` and `make own-urls` wrap the two
  network checks. `tests/README.md` lists what each Python test file protects. `CONTRIBUTING.md` names the
  checks that actually block CI (`black`, `ruff`, `mypy` on `tools/lib`) and links the documentation request
  template. `release-process.md` records that the two historical markers were deleted and `v2.0.0` and `media-v1`
  exist, and adds the new checks and `CITATION.cff` to the release checklist. `CITATION.cff` has `version` and
  `date-released`, and the README points to it. The learning path no longer says the labs are libvirt-only.
  The known-limitations and platform-support docs state the x86-64-v3 CPU requirement of the Rocky and Alma 10
  guests and the weekly box check. The DevOps lab README says Rocky and Alma 10 were boot-tested on both
  providers.
- **Two detection entries corrected.** Pass-the-Hash from Kali shows as a Type 3 NTLM logon (Type 9 is the
  Windows-side Mimikatz case), and a silver ticket leaves no service ticket request on the DC at all, so the rule
  now looks for a Kerberos logon on the service host with no matching 4769.
- **The Windows hardening lab Vagrantfile is split.** The 518-line file is now a short Vagrantfile (banner,
  `require_relative` list and the `Vagrant.configure` block) plus `vagrant/*.rb` (provider, domain, VM
  settings, profiles, settings, defaults, provider and Windows helpers) and one file per VM under
  `vagrant/machines/`. A trace of every call it makes is byte-identical before and after in 66 scenarios (both
  providers, `minimal`, `full` and an invalid profile, GUI, `--provider` on the command line, advanced controls,
  Credential Guard, environment overrides, bad domain and subnet values, missing plugins), including every
  PowerShell provisioner string. See [`vagrant/README.md`](labs/security/windows-hardening/vagrant/README.md).

### Fixed

- **Isolation runbook covers VirtualBox.** `docs/architecture/emergency-isolation-runbook.md` only had libvirt
  commands, although VirtualBox is a supported provider. It now has a VirtualBox section (`VBoxManage` and
  `vagrant halt`) for cutting the network, stopping VMs and restoring snapshots.
- **SECURITY.md** lists the DevOps, Windows Hardening and VLAN lab credentials and intentional weaknesses as
  out of scope, adds a short "What Is in Scope" section (isolation escapes, host-affecting scripts, committed
  secrets, supply-chain weaknesses) and links the isolation runbook.
- **Code of Conduct** no longer tells people to report conduct concerns in a public GitHub issue.
- **DevOps lab Jenkins port.** Jenkins is forwarded to host port `18080` (`JENKINS_HOST_PORT`), not `8080`. The
  lab README and lab guide now say so, the stale "host port 8080 conflict" known issue is replaced by a note on
  the actual host ports, and the troubleshooting row no longer tells readers to edit `JENKINS_PORT`, which is
  the guest port.
- **Host RAM and disk figures agree.** The VLAN lab README, the VLAN requirements page, the AD base hardware
  table, `docs/setup/installation.md` and `docs/known-limitations.md` now match the root README's resource
  table and the `min_ram` / `recommended_ram` values in the Vagrantfiles. The VLAN profile table no longer
  mixes minimum and suggested RAM in one column.
- **Dangling credentials reference.** `labs/security/README.md` listed a `docs/lab-credentials.md` for the VLAN
  lab that does not exist; it now points to the Credentials Reference section of that lab's attack guide.
- **Safety notice added** to the Windows Hardening and DevOps lab READMEs (isolated, authorized use only; no
  secrets committed; DevOps port forwards are bound to `127.0.0.1`).
- **VLAN Vagrantfile banner** says KVM/libvirt and VirtualBox, matching the unified file.
- **CONTRIBUTING** lists every Make target.
- **Provider support is stated honestly.** The `peru/windows-*-eval` boxes (every Windows VM, and the whole Windows
  Server Hardening Lab) and `deargle/metasploitable2` are published for libvirt only, and the VLAN lab's OPNsense
  router needs `harmonnine/opnsense-kvm`. The provider matrix, the known limitations, the Windows Hardening README
  and both AD READMEs now say so, and `scripts/box_manifest.json` requires libvirt and treats VirtualBox as best
  effort (`optional_providers`), so the weekly box check stops failing on builds that were never published.
  `ubuntu/jammy64` and `deargle/metasploitable2` are pinned to the newest published versions.
- **VirtualBox gets a Windows Server 2022 box.** On VirtualBox the Server 2022 VMs in the AD, VLAN and Windows
  Hardening labs default to `gusztavvargadr/windows-server-2022-standard` (listed for both libvirt and VirtualBox);
  libvirt still uses the `peru` box. `WIN2022_BOX`, `WIN2019_BOX`, `WIN10_BOX` and `METASPLOITABLE2_BOX` override the
  Windows and `metasploitable2` boxes in any lab. `juice-shop` uses `generic/ubuntu2204` on libvirt, because
  `ubuntu/jammy64` has no libvirt build. The new box is untested with these labs, and Windows 10, Windows Server 2019,
  `metasploitable2` and the OPNsense router still have no VirtualBox box.
- **Setup guide no longer points to a `virtualbox/` folder.** Each lab has one `Vagrantfile` that supports both
  providers; `docs/setup/installation.md` said otherwise.
- **Docker is installed on `kind-lab`, `k3d-lab` and `cicd-server`.** The base box has no Docker, so the Kind and
  K3d scripts failed. A new `provision/common/enable-docker.sh` installs it when it is missing.
- **LLM lab CI pins `opentelemetry-api`.** Release 1.46.0 broke FastAPI (every request returned 500, so the
  container never became healthy); the lab's `requirements.txt` pins the package (now 1.46.1) until a FastAPI
  release makes the pin unnecessary.
- **CI runs the VirtualBox Vagrantfile check on Ubuntu 24.04.** `ubuntu-latest` is Ubuntu 26.04, which Oracle's
  `virtualbox-7.1` package does not install on. The Oracle key download now falls back to the keyserver quickly and
  checks the fingerprint.
- **Attack automation script no longer lists removed VMs.** `lab_attack_automation.py` still carried `exch01`,
  `sp01` and `pnpt-internal` (removed in v1.11) in its config, default addresses, host list and hostname pattern; the
  pattern now names the VMs that exist. An old `lab_config.json` that still has those keys keeps working.
- **Deployment workflow guide matches the labs.** `docs/guides/workflows/lab-deployment-workflow.md` used
  `ubuntu/jammy64` (no libvirt build) for the DevOps lab, the old `k3s-cp`, `k3s-w1` and `k3s-w2` VM names,
  `EXCH01`, and 14 AD VMs, and started VMs with a `VAGRANT_VMS` variable that nothing reads. It now uses
  `bento/ubuntu-24.04`, `devops-1`, `worker-1` and `worker-2`, 11 AD VMs, and `vagrant up <vm>` with
  `LAB_PROFILE=full` for the optional VMs.
- **Quickstart examples use a box that exists for both providers.** They used `ubuntu/jammy64`, which has no libvirt
  build, and labelled the VirtualBox example `virtualbox/Vagrantfile`; they now use `generic/ubuntu2204` and
  `Vagrantfile`.
- **Test and asset docs are current.** `tests/README.md` lists `test_architecture_diagram.py` and
  `test_windows_isolation.py`, `docs/development.md` explains the box manifest fields, and `assets/README.md`
  prefers generated SVG diagrams.

---

## [2.0.0] - 2026-11-29 — Repository release

Repository release `v2.0.0`. Lab revisions in this release, from each lab's Vagrantfile header: DevOps / DevSecOps 8.2.0, Active Directory base 1.15, Active Directory VLAN 2.1.6, Windows hardening 0.1.0. Previous repository release: `v1.1`.

### Added

- **Weekly Vagrant box availability check.** `scripts/box_manifest.json` lists every box and direct
  download the labs use; `scripts/check_box_availability.py` and the new `box-availability.yml`
  workflow ask Vagrant Cloud and the Rocky download server every Monday whether each one (and each
  required provider build, at the pinned version where there is one) still exists. A missing box fails
  the run; a network error only warns, unless every lookup fails (then the check itself is broken and the
  run fails). A failing run opens or updates one tracking issue and closes it when the check passes again.
  A test keeps the manifest in step with the Vagrantfiles.
- **Blocking check of the repo's own release links.** `scripts/check_own_urls.py` runs in the
  doc-links CI job and fails on a 404 for any `releases/download` or `releases/tag` link to this repo.
  `releases/latest/download` links are covered too. Third-party link checking stays informational.

- **`CITATION.cff` and a CodeQL badge.** GitHub now shows a "Cite this repository" entry, and the README shows the CodeQL status next to CI.
- **CI boots the LLM lab container.** A new `llm-lab-docker` job validates `docker-compose.yml`
  with every profile, builds the image, starts the vulnerable lab and the secure default with the
  compose hardening (read-only root, no capabilities), runs the smoke test, and checks that the
  secure default refuses requests without a key and mounts no vulnerable scenario.
- **llm01 starts by itself.** `vagrant up llm01` now installs Docker, builds the lab
  image, starts it at every boot, and waits for `/health` before it reports success. It
  falls back to the Python service if Docker cannot be set up. Fresh random API keys are
  generated per VM. Egress isolation now also covers containers (a `DOCKER-USER` rule)
  and is reapplied on every boot. `sudo llm01-ollama enable` adds the real local model on
  request.
- **Per-risk challenges for the LLM lab.** Ten challenges, one per OWASP 2026
  risk, in lab mode: attack the vulnerable twin, verify it worked, then run a
  defense-check that replays the attack against the secure policy on
  throwaway data. Per-instance flags, progressive hints, new `/lab/chat` and
  `/lab/render` endpoints, and 41 tests that also prove each check fails when
  its control is switched off.
- **Helpdesk agent on the lab's Active Directory.** A snapshot of the users and
  groups that dc01 creates (no passwords) drives an agent with a strict tool
  registry, protected accounts, human approval for high-impact actions, a step
  budget, undo and audit (`/secure/agent`), plus a vulnerable twin
  (`/lab/agent`) where text hidden in a directory field hijacks it. New
  `helpdesk` role, an AD snapshot exporter with a drift test, and 26 tests.
- **Real local model for the LLM lab.** The gateway and the RAG embedder can
  use Ollama (`LLM_LAB_PROVIDER=ollama`): allowlisted host, timeouts, clean
  502s on failure, an admin provider check, and a one-shot `ollama-pull`
  Compose service because the model server runs on an internal-only network.
  Tested against a fake local Ollama server, not yet against a live model.
- **Two-tenant RAG in the LLM lab.** An embedded SQLite store with offline
  embeddings, ingestion with provenance, quarantine and versioned rollback,
  tenant-filtered retrieval, grounded answers with checked citations
  (`/secure/rag`), and a deliberately vulnerable twin at `/lab/rag` (global
  index, no validation) so cross-tenant leaks and indirect prompt injection
  are real. New `editor` role, synthetic seed data, 23 tests, and a generated
  test matrix with a drift test.
- **Secure baseline for the LLM lab.** `llm-lab` now starts in `secure` mode by
  default and serves an authenticated `/secure` API: deny-by-default roles,
  per-user rate limits and token budgets, prompt-injection scoring, PII and
  credential redaction, a pluggable gateway (offline mock or local Ollama) and a
  tamper-evident audit log. The vulnerable scenarios are unchanged and are
  mounted with `LLM_LAB_MODE=lab`, which the `llm01` systemd unit now sets.
  Adds a Dockerfile, a hardened `docker-compose.yml`, `.env.example`, 32 tests,
  and `docs/` (architecture, threat model, OWASP 2026 coverage, test matrix,
  runbook, roadmap). `GET /owasp/categories` now also returns the OWASP Top 10
  for LLM Applications 2026 mapping.
- **Authorization acknowledgement for
  `tools/security/exploitation/exploit.py`.** The helper now asks the operator
  to type an explicit authorization phrase at startup and refuses to run
  non-interactively unless `EXPLOIT_LAB_ACK=I_AM_AUTHORIZED` is set. Covered
  by `tests/python/test_exploit_guard.py`, which is skipped when `requests` is
  not installed. See `tools/security/README.md`.
- **Opt-in advanced controls for `windows-hardening`: Windows LAPS, Sysmon
  with Windows Event Forwarding, and Credential Guard.** Set
  `HARDENING_ADVANCED=1` to prepare AD for Windows LAPS (schema, OU, GPO) and
  move `win-member` into the managed OU, install Sysmon with the
  SwiftOnSecurity baseline (bundled fallback) on both VMs, and forward events
  to a WEF collector on `win-member`. `HARDENING_CREDENTIAL_GUARD=1`
  additionally attempts Credential Guard/VBS on `win-member`, but only after
  a preflight (member server, UEFI, Secure Boot, nested virtualization) and
  it reports `SKIP` or `FAIL` instead of claiming protection it cannot
  verify. Off by default, so existing behavior is unchanged. Experimental:
  statically validated only. See
  `labs/security/windows-hardening/docs/advanced-controls.md`.
- **`KALI_BOX` / `KALI_BOX_VERSION` environment variables for
  `active-directory/base` and `active-directory/vlan-segmented`.** The
  attacker VM (still named `kali`) can now run an alternate
  Debian-based pentesting distribution instead of Kali Linux — for
  example Parrot Security — by overriding these two variables at
  `vagrant up` time. Defaults are unchanged (`kalilinux/rolling`,
  `2026.1.0`); no VM names, hostnames, IPs, or provisioning logic
  changed. This is an opt-in, unverified alternative — only the Kali
  default is covered by this repo's tests and Kali-specific guides.
  Both labs' `scripts/vagrant_manager.py` gained matching `--kali-box`
  / `--kali-box-version` CLI flags (set the same env vars for the
  subprocess) plus a new interactive menu option — `9` in
  `active-directory/base`, `[K]` in `active-directory/vlan-segmented`
  — that prompts to switch between Kali, Parrot, or a custom box, and
  both now display the active attacker box in their banner and menu
  title when overridden.
- **Provider-aware `vagrant_manager.py` for `active-directory/base` and
  `active-directory/vlan-segmented`.** Both managers gained a
  `resolve_provider()` helper (CLI `--provider` flag → `VAGRANT_DEFAULT_PROVIDER`
  → OS-based default), matching the pattern already used by
  `devops-linux-lab`'s manager and the Vagrantfiles' own
  `current_provider()` logic. `--provider` is now passed explicitly to
  `vagrant up`/`reload`, and the resolved provider is shown in the
  startup banner and interactive menu title. The VLAN lab's manager
  previously hardcoded `VAGRANT_DEFAULT_PROVIDER=libvirt` in
  `build_vagrant_environment()`, silently ignoring any VirtualBox
  selection made at the Vagrantfile level; this is fixed.
- `docs/architecture/emergency-isolation-runbook.md` — home-lab runbook for
  the scenario where a lab VM, network, or bridge is suspected of reaching
  the real internet or a trusted network unexpectedly: containment,
  evidence preservation, credential rotation, destroy-vs-restore guidance,
  and a reconnection checklist. Linked from `docs/README.md` and
  cross-referenced from `docs/security-scope.md`'s Lab Isolation
  Requirements section. Not a substitute for an enterprise incident-response
  plan.
- `SECURITY.md` — `## Repository-Level Controls (GitHub Settings)` section,
  distinguishing controls verifiable from this repository's own content
  (Dependabot config, SHA-pinned Actions, `detect-secrets` baseline) from
  controls that live in GitHub repository settings and can't be confirmed
  by reading the repository (branch protection/rulesets, secret scanning
  and push protection, Dependabot alerts, code scanning, Actions
  permissions). Doesn't claim any of the settings-based controls are
  currently enabled — only names them as items to verify directly in
  GitHub.
- `scripts/check_doc_references.py` (+ `tests/python/test_check_doc_references.py`) — scans doc-index bullets/tables (e.g. `` - **`docs/foo.md`** – ... ``) for backtick-quoted filenames that don't resolve to a real file on disk. `markdown-link-check` only validates real `[text](path)` Markdown links, so a plain-text filename reference like the stale `docs/network-map.md` in `labs/security/README.md` could go unnoticed indefinitely; this closes that gap. Wired into `make docs-refs`, a new blocking step in the `check-doc-links` CI job (it's local and deterministic, unlike the informational `markdown-link-check` step), and a new local pre-commit hook.
- `## Provisioning Philosophy` section in `docs/architecture/architecture.md` — states explicitly why each lab uses a single Vagrantfile with inline shell provisioners instead of Ansible roles (single-host lab, fewer dependencies to install, provisioning logic co-located with what it provisions), and links to the roadmap item that would revisit this if the labs grow enough to justify it.
- `scripts/README.md` — index for `check-prerequisites.sh` and `validate_lab.py`, matching the README convention already used by `assets/`, `docs/`, `labs/`, `tests/`, and `tools/`. Linked from the root `README.md` documentation hub table.
- `## Lab Documentation` section in each lab's `README.md` (`labs/infrastructure/devops-linux-lab/`, `labs/security/ad-pentest/`, `labs/security/ad-pentest-vlan/`), linking to every file under that lab's own `docs/`. Previously `devops-linux-lab/docs/*.md` (6 files) and `ad-pentest/docs/attack-guide.md` + `docs/lab-credentials.md` were not linked from their lab README at all, and `ad-pentest-vlan/docs/*.md` only appeared inside an ASCII directory tree rather than as clickable links.
- `quickstart-examples.md` entry in `docs/setup/README.md` — the file was already linked from `docs/README.md` and `docs/architecture/architecture.md`, but missing from its own section's index.
- **CI:** Added caching for apt packages and Vagrant plugins to the `validate-vagrantfiles` job, significantly reducing its runtime.
- `tests/python/` — pytest unit tests for Python tooling logic (argument parsing, data structures).
- `tests/bash/` — bats unit tests for Bash script helper functions and configuration tables.
- `run-tests` CI job running pytest and bats on every push/PR.
- `check-doc-links` CI job that scans all markdown files for broken links and reports findings; informational only, does not fail the build (external link rot and rate limits are expected).
- `.pre-commit-config.yaml` — shellcheck, flake8, detect-secrets, and markdown-link-check hooks for local commit-time validation. Unlike the CI job, the local `markdown-link-check` hook blocks the commit so broken internal links are caught before they're pushed.
- `.secrets.baseline` — audited baseline of intentional lab credentials (AD pentest creds, Vagrantfile test passwords, LocalStack fake AWS key) so `detect-secrets` only flags genuinely new findings.

### Changed

- **Leftovers from the documentation audit.** Removed the outdated `vagrant-manager.sh` from the VLAN
  lab (the Python manager replaced it, and the docs that still named it now point to
  `vagrant_manager.py`). The AD base attack guide says "unreleased", like its Vagrantfile. The workflows
  guide now says its example scripts are illustrative, uses the real `pre-commit` setup instead of a
  `scripts/pre-commit.sh` that does not exist, and has working links to the setup and architecture docs
  and the license.
- **Topology diagram is checked against the lab.** A new test compares the VLAN subnets and the VM
  placement, IPs and operating systems in `scripts/generate_topology_diagram.py` with the VLAN lab's
  Ruby sources. It found one real mistake already: `print01` was drawn as a Linux host, but it is
  Windows Server 2019.
- **Coverage now measures product code.** The old `--cov=.` run counted the test files, which read as
  83% while product code was at 68%. Scope and floor now live in `pyproject.toml`
  (`[tool.coverage.*]`), shared by CI, `make coverage` and local runs; new tests for the two new
  scripts bring product code to 74% and the floor is 70%. CI also writes a coverage table to the job summary.
- **Linux practice VMs say when the Ansible key is missing.** `rocky-lab`, `alma-lab` and the other lab VMs wait 60 seconds for `ansible_key.pub`, which `devops-1` creates. If it never appears they now print a warning with the fix (start `devops-1`, then `vagrant rsync <vm> && vagrant provision <vm>`) instead of finishing silently.
- **Documentation brought in line with the code.** Lab version numbers now agree (base v1.15, segmented v2.1.6) in the lab READMEs, the attack guides and `labs/security/README.md`; the segmented README shows the new `vagrant/` folder and changelog entry; the base README has a v1.15 entry; the `rocky-lab` and `alma-lab` box overrides are documented; the LLM lab README links its architecture, threat model, test matrix and runbook.
- **rocky-lab and alma-lab move to release 10.** The DevOps lab now uses the official `almalinux/10` box and the official Rocky 10 images downloaded from `dl.rockylinux.org` (one per provider, stored as the box `rocky10`; the `rockylinux/10` Vagrant Cloud entry pointed to a deleted image and `bento/rockylinux-10.1` has no libvirt build). `ROCKY_BOX` and `ALMA_BOX` override them, for example `ROCKY_BOX=bento/rockylinux-9.6` or `ALMA_BOX=almalinux/9`; `ROCKY_BOX_URL` sets another image location. The common dnf setup installs `htop` separately so a missing EPEL does not stop provisioning. Boot-tested on both libvirt and VirtualBox. The 10 series needs an x86-64-v3 CPU; on a host without it, `ALMA_BOX=almalinux/10-x86_64_v2` runs AlmaLinux (Rocky publishes no v2 image).
- **The DevOps lab Vagrantfile is split.** The 788-line file is now a short Vagrantfile (banner, `require_relative` list and the `Vagrant.configure` block) plus `vagrant/*.rb` and one file per role under `vagrant/roles/`. A trace of every call it makes is identical before and after across 72 environment scenarios (both providers, four profiles, command-line variants, network and Harbor-password overrides) and the five Harbor password prompts run in a real terminal. See [`vagrant/README.md`](labs/infrastructure/devops-linux-lab/vagrant/README.md).
- **The base lab Vagrantfile is split.** The 962-line file is now a 114-line Vagrantfile plus `vagrant/*.rb` (constants, profiles, provider and Windows helpers, plugin checks) and one file per VM under `vagrant/machines/`, loaded in the original order. Behavior is unchanged: a trace of every call the Vagrantfile makes is identical before and after for all six profiles, both providers, and several environment and plugin variants. `vagrant_manager.py` now reads the files the Vagrantfile loads. See [`vagrant/README.md`](labs/security/active-directory/base/vagrant/README.md).
- **The segmented AD lab Vagrantfile is split.** The 966-line file is now a short Vagrantfile plus `vagrant/*.rb` (domain, provisioning loader, host detection, profiles, VM table, VLAN network, pre-flight, providers, Windows and Linux helpers) and one file per VM under `vagrant/roles/`. A trace of every call it makes is identical before and after across 72 scenarios (both providers, all five profiles plus auto-detect, GUI, credential, `--provider` and missing-plugin variants). It now loads the base lab's `provider_detect.rb` instead of keeping its own copy. See [`vagrant/README.md`](labs/security/active-directory/vlan-segmented/vagrant/README.md).
- **Root README shortened from 710 to about 395 lines.** Provider and Apple Silicon details, prerequisites, the full command list, the repository structure, the development quickstart and the known limitations moved to `docs/` (`setup/platform-support.md`, `guides/workflows/common-workflows.md`, `development.md`, `known-limitations.md`); the README keeps a short version of each and the same anchors. The skills table moved to the portfolio, and a stray closing code fence at the end of the README is gone.
- **One llm01 provisioner for both labs.** The segmented lab now provisions `llm01` with the
  base lab's script instead of its own older copy, so the DNS wait, the Docker auto-start and
  the egress rules apply to both. The segmented lab keeps egress open to `172.28.0.0/16`.
- **Python linters block the build.** The code is formatted with black, and ruff, black
  `--check` and mypy on `tools/lib` now fail CI instead of only reporting.
- **Demo recordings moved to a release.** The three full `.webm` recordings (about 94 MB)
  are GitHub Release assets (`media-v1`) instead of files in Git. CI fails on tracked
  files over 10 MB.
- **DevOps/DevSecOps lab: provisioning scripts moved out of the Vagrantfile.**
  The 14 inline shell heredocs (common setup, K3s + Harbor master, enterprise
  tools, DevSecOps attack vectors, worker join, Kind, K3d, Ansible nodes,
  CI/CD server) now live under `labs/infrastructure/devops-linux-lab/provision/`
  and are loaded by the same `render_provision` helper. The old and new
  Vagrantfile render identical scripts for both providers, all three profiles
  and awkward Harbor passwords (spaces, quotes, `$`, backtick, `;`). The
  Vagrantfile shrank from about 2,950 to about 790 lines, the scripts are now
  covered by the existing `shellcheck` gate, and `.secrets.baseline` follows
  the fake lab credentials to their new files.

- **Active Directory VLAN-segmented lab: provisioning scripts moved out of the
  Vagrantfile.** Same change as the base lab: the 24 inline PowerShell/shell
  heredocs (OPNsense, DC01 phases, member servers, Linux VMs) now live under
  `labs/security/active-directory/vlan-segmented/provision/` and are loaded by
  the same `render_provision` helper. The old and new Vagrantfile render the
  same scripts for both providers and all five profiles; the one intended
  difference is that two OPNsense scripts lost an indented `#!/bin/sh` line
  that never acted as a shebang. The Vagrantfile shrank from about 2,470 to
  about 960 lines; `.secrets.baseline` follows the fake lab credentials to
  their new files. The libvirt network XML templates stay in the Vagrantfile.

- **Active Directory base lab: provisioning scripts moved out of the
  Vagrantfile.** The 25 inline PowerShell/shell heredocs now live as files
  under `labs/security/active-directory/base/provision/`, loaded by a small
  `render_provision` helper that fills `@@NAME@@` placeholders. The scripts
  the guests receive are unchanged for both providers (checked by rendering
  the old and new Vagrantfile and comparing every provisioner). The
  Vagrantfile shrank from about 2,630 to about 960 lines, the shell scripts
  are now covered by the existing `shellcheck` gate, and `.secrets.baseline`
  follows the intentionally fake lab credentials to their new files. Docs
  updated accordingly (root README, architecture, threat model, lab README).

- **Pinned the Helm and k3d installer scripts in `devops-linux-lab`.** Both
  scripts were previously piped to a shell straight from the upstream `main`
  branch. The Helm installer is now fetched from a release tag
  (`HELM_VERSION` in the Vagrantfile and `devops_tools_helm_version` in the
  Ansible role, currently `v3.22.1`) and told to install that version, and the
  k3d installer is fetched from the tag matching `K3D_VERSION` /
  `devops_tools_k3d_version`.
- **Simplified `.gitleaks.toml`.** The regex allowlist entries matched nothing
  in the tree or in history and were removed. The file now states that
  detect-secrets is the enforced scanner and that gitleaks is optional.
- **Replaced the Stripe-format bait value in the DevOps lab's seeded
  `.env.production`** with a clearly fake value that does not match the live
  key format, so scanners and the detect-secrets baseline gate stop flagging
  it.
- **Aligned supported-environment wording** in `SECURITY.md`, `README.md`, and
  `docs/setup/installation.md`: Ubuntu 22.04 LTS, Ubuntu 24.04 LTS, and
  Debian 12 are the tested distributions; other distributions are not
  officially supported.
- **Corrected `docs/project/portfolio.md`.** Added the Windows hardening and
  LLM labs to the lab table, fixed the role mapping for `tools/security/audit/`
  (which only contains the Cisco switch audit script), removed a bullet that
  no lab content supports, and added an evidence section.
- **Unified `Vagrantfile` architecture for `active-directory/base` and
  `active-directory/vlan-segmented`.** Both labs previously shipped two
  provider-specific Vagrantfiles (`Vagrantfile` for libvirt,
  `virtualbox/Vagrantfile` for VirtualBox) with duplicated VM
  definitions and provisioning logic. Each lab now has a single
  `Vagrantfile` with `config.vm.provider` blocks for both libvirt and
  VirtualBox, selected via `--provider` or `VAGRANT_DEFAULT_PROVIDER`
  (same convention as `devops-linux-lab`, which was already unified).
  No VM names, IPs, profiles, or provisioning logic changed for
  `active-directory/base`.
  For `active-directory/vlan-segmented`, the two source Vagrantfiles had
  functionally diverged before this merge — the VirtualBox variant had
  accumulated a fuller LLM01 OWASP Top-10 module, a Terraform
  state-file secrets-exposure scenario for `cloud-pentest`, and an
  LDIF-based AD CS template-creation technique that the libvirt variant
  never received. The unified Vagrantfile runs that fuller content
  under both providers; the libvirt-only VM_CONFIG box_version pinning
  (silently missing from the old VirtualBox file) was also restored for
  both providers, and OPNsense's box name is now provider-conditional
  (`harmonnine/opnsense-kvm` vs. `harmonnine/opnsense` — different
  builds per hypervisor).
  Both obsolete `virtualbox/Vagrantfile`s were removed, along with every
  reference to them in `Makefile`, `.github/workflows/ci.yml`,
  `tests/python/test_validate_lab.py`, `.secrets.baseline`
  (regenerated), and README/docs repository-wide.
- Root `README.md` gained a table of contents, a dedicated
  **Prerequisites** section, a **Quick start** section (clone → validate
  host → `vagrant up`), a **Common workflows** section (rebuild,
  snapshot, `vagrant_manager.py` usage, attack-simulation pointers), and
  a **Troubleshooting** section — previously this content only existed
  scattered across `docs/setup/*.md` with no root-level summary or
  entry point. Also fixed two lines left over from before the
  Vagrantfile unification above that still described "a VirtualBox-compatible
  `Vagrantfile`" as a separate per-provider file.
- Fixed four broken relative links found in a repository-wide audit:
  two `../../../LICENSE` links in `active-directory/base/README.md` and
  `active-directory/vlan-segmented/README.md` were one directory level
  too shallow (both files are four levels below the repo root, not
  three); a `../../infrastructure/devops-linux-lab/` link in the
  VLAN lab's README was similarly one level too shallow; and
  `vlan-segmented/docs/requirements.md`'s link to
  `docs/setup/troubleshooting.md` was one level too shallow.
- **Documentation sync for the `active-directory/` rename and `LAB_PROFILE`
  rollout.** `labs/security/ad-pentest/` and `labs/security/ad-pentest-vlan/`
  were renamed to `labs/security/active-directory/base/` and
  `labs/security/active-directory/vlan-segmented/` in a prior commit, and the
  base lab's `Vagrantfile`/`scripts/vagrant_manager.py` gained `LAB_PROFILE`
  support (default `ad` profile: 6 VMs; `LAB_PROFILE=full`: all 11) with an
  assisted profile-switch prompt for VMs outside the active profile. Neither
  change had been propagated through the rest of the repository's
  documentation. Updated every stale `ad-pentest`/`ad-pentest-vlan` path
  reference to `active-directory/base`/`active-directory/vlan-segmented`
  across `README.md`, `SECURITY.md`, `CONTRIBUTING.md`,
  `.github/ISSUE_TEMPLATE/*.md`, `docs/**/*.md`,
  `labs/security/README.md`, `labs/security/requirements.txt`,
  `labs/infrastructure/devops-linux-lab/README.md`,
  `tools/security/README.md`, and the base/vlan-segmented labs' own
  remaining internal references. Also fixed a broken `cd
  labs/security/ad-pentest` in `labs/security/active-directory/base/README.md`'s
  Attack Automation section (missed by the prior Quick Start fix) and
  updated its stale "Version 1.12 Highlights" heading to v1.13.
- `docs/setup/installation.md` — the "easier option" manager-script snippet
  told readers to run `./scripts/vagrant-manager.sh` for any of the three
  labs, but that script was removed from the base Active Directory lab
  (`scripts/vagrant_manager.py` is now its only supported manager) and is
  discouraged in favor of `vagrant_manager.py` for the VLAN lab as well.
  Updated the snippet and surrounding text accordingly.
- `labs/security/README.md` — the "Available Labs" table and every
  Quick Start / Common Workflows command still referenced the pre-rename
  `ad-pentest`/`ad-pentest-vlan` paths and the removed
  `./scripts/vagrant-manager.sh`. Updated paths, switched commands to
  `python3 scripts/vagrant_manager.py`, refreshed the base lab's version
  (`v1.12` → `v1.13`), and noted that both labs are now `LAB_PROFILE`-scoped
  rather than always creating every listed host.
- Root `README.md`'s repository-structure tree listed `scripts/bootstrap/`,
  `scripts/utilities/`, `examples/configs/`, and `examples/templates/`,
  none of which exist on disk, and didn't show the `active-directory/base/`
  and `active-directory/vlan-segmented/` split under
  `labs/security/active-directory/`. Corrected the tree to match the actual
  layout.
- `examples/README.md` described `configs/` and `templates/`
  subdirectories that don't exist yet. Reworded to describe the directory's
  actual (currently empty) state instead of implying that content is
  already there.
- `docs/setup/installation.md` — the "Recommended host resources" section
  now gives concrete minimum/recommended RAM and disk figures per lab
  (sourced from `minimal-resource-deployment.md` and
  `labs/security/ad-pentest-vlan/README.md`'s profile table) instead of
  only qualitative descriptions ("high", "moderate to high") behind a
  link. The full VM-by-VM breakdown still lives in
  `minimal-resource-deployment.md`, linked at the end of the section.
- `docs/guides/infrastructure/kubernetes-security-hardening.md`,
  `docs/guides/infrastructure/complete-devops-platform-guide.md`, and
  `docs/guides/security/llm-security-compliance-lab.md` — the kubescape,
  k3d, and Ollama install commands were previously a bare `curl | bash` /
  `curl | sh` with an inspect-first comment above them (see the prior
  `Fixed` entry below). Replaced with an actual download → inspect (`less`)
  → execute → clean-up sequence, so the inspection step is something the
  reader does, not just something the doc suggests. URLs, curl flags, and
  the original shell interpreter (`bash` or `sh`) are unchanged in all
  three. `docs/guides/security/ad-mitre-log-source-playbook.md`'s LinPEAS
  line was intentionally left as a one-liner — see the `CONTRIBUTING.md`-
  adjacent rationale in the audit response for why (it's a technique
  reference/cheat-sheet entry alongside other one-line fetch-and-run
  examples like the PowerUp `IEX` download-cradle immediately below it,
  not a one-time setup step; expanding only that one line would break the
  format without a corresponding safety benefit for an already-compromised
  lab target).
- `tools/sysadmin/utilities/git-management.sh` — consolidated four separate
  `set -o errexit` / `set -o errtrace` / `set -o nounset` / `set -o
  pipefail` lines into `set -Eeuo pipefail`, matching the single-line style
  already used by 11 other scripts in `tools/` and `labs/*/scripts/`. Same
  options, same behavior (including `errtrace`, which this script's `trap
  ... ERR` handler depends on) — purely a style consolidation.
- `.github/workflows/ci.yml` — pinned `actions/checkout` and `actions/setup-python` from the mutable `@v7` tag to the exact commit SHA that tag currently resolves to (`actions/checkout@3d3c42e...` = v7.0.1, `actions/setup-python@5fda3b9...` = v7.0.0), with a version comment on each line. Tags are mutable and can be force-moved; a pinned SHA can't change without a new commit. `dependabot.yml` already watches the `github-actions` ecosystem, so it will open PRs to bump the pin on new releases.
- `.github/workflows/ci.yml` / `Makefile` — the Python coverage step was informational only (`|| true`, couldn't fail the build). Changed to `--cov-fail-under=80`, an enforced minimum. Current coverage is 85%, so this has headroom for normal work while still catching a real regression.
- `tools/security/reconnaissance/amass-scan.sh` — added `set -Eeuo pipefail` to match the strict-mode convention used by every other script in `tools/`. This required initializing `DOMAIN=""` and `OUTPUT_DIR=""` up front, since both were previously read (`[ -z "$DOMAIN" ]`) before ever being assigned a default — harmless without `-u`, but would have aborted with "unbound variable" the moment strict mode was turned on.
- `tools/security/reconnaissance/amass-scan.sh` — fixed a pre-existing bug where every error path (`Domain argument is required`, `Unknown option`, `Too many arguments`) exited with status `0` instead of `1`. All three called `show_help()`, which unconditionally did `exit 0` internally, so the `exit 1` written right after each call was dead code. Moved the `exit 0` out of `show_help()` and into the one call site that legitimately wants it (`-h`/`--help`). Verified `--help` (0), no-args (1), `-s` with no value (1), too many args (1), and an unknown flag (1) all now return the correct exit code.
- `assets/README.md` now documents the expected purpose of each asset category (diagrams, screenshots, icons, banners, logos) so contributors know where new asset types belong before adding a subfolder.

### Fixed

- **README Quick start `git clone` command.** The command contained Markdown
  link syntax inside the code block, so copying it into a shell failed with a
  syntax error. It is now a plain `git clone <url>` command.
- **Duplicate README heading.** The two "Segmented Active Directory lab"
  headings differed only by letter case, which forced a fragile `-1` anchor in
  the table of contents. The demo heading now reads "Segmented Active Directory
  lab (OPNsense deployment)" and the table of contents links were updated.
- `devops-linux-lab` — provisioning a VM that does not use Harbor (for
  example `ubuntu-lab`, `rocky-lab`, `alma-lab`, `suse-lab`, workers, Ansible
  nodes, Kind/K3d) no longer asks for the Harbor admin password. The
  `[U]`, `[R]` and `[P]` actions in `scripts/vagrant_manager.py` and the
  password prompt in the `Vagrantfile` now apply only to `devops-1` (which
  installs Harbor) and `cicd-server` (which logs in to it), via a shared
  `HARBOR_VMS` list in both files. Commands with no explicit VM still prompt.
- `docs/README.md` — `guides/security/domain-compromise-walkthrough.md` was
  a real, linked-to file (from `docs/project/learning-path.md`) but was
  missing from the Security guides table in the docs index. Added.
- Root `README.md` — the repository structure tree showed `workflows/` as a
  direct child of `docs/`, but it actually lives at
  `docs/guides/workflows/`; the tree also omitted `docs/project/` and
  `docs/setup/`, and omitted `tools/lib/` under `tools/`. Corrected the
  tree to match the actual layout, and added a `Documentation Index` entry
  to the Documentation hub table linking to `docs/README.md`. Also added
  `make docs-refs` to the Development quickstart snippet and a pointer to
  `make help` for the remaining targets (`make format`, `make typecheck`,
  `make coverage`, `make validate-repo`, `make docs`, `make prereq`), none
  of which were previously mentioned outside the Makefile itself.
- `CONTRIBUTING.md` referenced `pylint` as the required Python linter in three places (Local Setup command, Code Standards, PR Checklist), but CI, the `Makefile`, and `.pre-commit-config.yaml` all actually enforce `flake8`. Updated the doc to match what's enforced.
- `requirements-dev.txt` was almost entirely unpinned and missing a trailing newline. Added `>=` version floors for every entry (`flake8`/`detect-secrets` pinned to match the exact versions already used in `.pre-commit-config.yaml`; the rest floored at current stable releases), and added the missing trailing newline.
- Added a one-line reminder to inspect the script before piping to a shell above each `curl | bash` / `curl | sh` install command in `docs/guides/infrastructure/kubernetes-security-hardening.md`, `docs/guides/infrastructure/complete-devops-platform-guide.md`, `docs/guides/security/ad-mitre-log-source-playbook.md`, and `docs/guides/security/llm-security-compliance-lab.md`. Commands themselves are unchanged.
- `pyproject.toml` — `ruff`, `black`, and `mypy` were configured against `target-version = "py311"` / `python_version = "3.11"`, while `docs/dependencies.md` documents "Required: Python 3.12+" and CI installs Python 3.12 in every job. Bumped all three tool configs to target 3.12 to match what's actually required and installed, rather than leaving the linting/type-checking config silently out of sync with the documented minimum version.
- `.secrets.baseline` was stale: it still listed findings under old filenames (`docs/guides/infrastructure/Complete-DevOps-Platform-Guide.md`, `labs/security/ad-pentest/docs/ATTACK_GUIDE.md`, `labs/security/ad-pentest/docs/LAB_CREDENTIALS.md`, `labs/security/ad-pentest-vlan/docs/ATTACK_GUIDE.md`) from before those files were renamed to kebab-case, and had no entries for the current filenames or for `docs/guides/security/domain-compromise-walkthrough.md` / `labs/infrastructure/devops-linux-lab/Vagrantfile`. This meant `detect-secrets` (in both the pre-commit hook and the CI `security` job) would treat the already-known, already-reviewed lab credentials in those files as brand-new findings the next time anyone touched them. Regenerated the baseline with `detect-secrets scan --baseline .secrets.baseline`.
- Removed a stale `docs/archive/` exclude filter from `.secrets.baseline` and `.pre-commit-config.yaml` (`detect-secrets` hook); `docs/archive/` was deleted in a prior commit and the filter matched nothing.
- `SECURITY.md` referenced the old filename `LAB_CREDENTIALS.md`; updated to link the current `labs/security/ad-pentest/docs/lab-credentials.md`.
- Removed the "Reference archive" section from `docs/README.md` and the `docs/archive/` entry from the repository structure tree in the root `README.md`; both pointed at `docs/archive/`, which was deleted in a prior commit but never unlinked from the index.
- Fixed an undefined `counter` variable in `tools/sysadmin/utilities/timeshift-manager.sh` (`delete_snapshot`/`restore_snapshot`) that caused the script to abort under `set -u` when selecting a snapshot to delete or restore; now derived from `${#snapshot_array[@]}`.
- Broken relative links in `docs/architecture/architecture.md`, `docs/workflows/WORKFLOWS.md`, `docs/guides/infrastructure/proxmox-host-setup.md`, and `labs/security/ad-pentest/README.md` left over from the docs reorganization.
- Removed unresolved git merge-conflict markers (`<<<<<<<`/`=======`/`>>>>>>>`) that had been committed into `labs/security/ad-pentest/docs/attack-guide.md` and `docs/guides/security/domain-compromise-walkthrough.md`, along with the stale `exch01`/`sp01`/`pnpt-internal` content on the losing side of each conflict.
- Removed leftover editorial placeholder text from `labs/security/ad-pentest-vlan/docs/attack-guide.md`.
- Synced `labs/infrastructure/devops-linux-lab/README.md`, `docs/lab-guide.md`, `labs/security/ad-pentest/README.md` (+ `docs/attack-guide.md`, `docs/lab-credentials.md`), `labs/security/ad-pentest-vlan/README.md` (+ `docs/attack-guide.md`), `labs/security/README.md`, and the top-level `README.md` with the current state of all three Vagrantfiles.

### Planned

- Additional AD CS attack scenarios.
- Ansible role automation for the DevOps lab.

---

## [8.2.0] - 2026-07-31 — DevOps / DevSecOps Lab

### Added
- Integrated CI/CD server (`cicd-server`) running Gitea, Jenkins, SonarQube, HashiCorp Vault, and OWASP ZAP for a complete DevSecOps pipeline.
- Gitleaks and Trivy CLI tools on `cicd-server` for automated secret and container image scanning.
- Sample Jenkins pipeline (`DevSecOps-Pipeline.groovy`) and sample Flask app, wired to Gitea checkout, Gitleaks, Trivy, and a Harbor push.
- Port forwarding for Gitea (3000), Jenkins (8080), Jenkins agent (50000), SonarQube (9000), Vault (8200), and ZAP (8090).

### Known Issues
- `devops-1`'s Ingress NGINX forward (guest `80`) and Jenkins on `cicd-server` both default to host port `8080`. Running both VMs together (e.g. `LAB_PROFILE=full`) fails with a Vagrant port-collision error. Workaround: don't start both at once, or change `JENKINS_PORT` in the Vagrantfile before `vagrant up`.

---

## [1.12] - 2026-07-31 — AD Pentest Lab

### Fixed
- Moved plugin validation inside the `Vagrant.configure` block to prevent false-positive failures.
- Added error handling for a missing or unloadable `config.rb`.
- Fixed `vagrant-hostmanager` alias syntax (aliases are now a proper array of strings).
- `configure_windows_comm` now accepts `boot_timeout` and `winrm_timeout` parameters; DC01 keeps extended 7200s timeouts for AD promotion while other Windows VMs use the 3600s default.
- Added CPU/memory validation with warnings for out-of-range values.
- Fixed duplicate `/etc/hosts` entries on `kali` and `linux01`.
- Added SSH key management for `linux01`, `metasploitable2`, and `juice-shop`.
- Juice Shop's Docker container now runs with `--restart=always` and pulls the image explicitly before first run.
- Polkit CVE-2021-3560 provisioning on `linux01` no longer aborts if the service restart fails.

---

## [2.1.5] - 2026-07-31 — AD Pentest VLAN Lab

### Fixed
- Added named WinRM timeout constants; `DC01` keeps extended timeouts (10800s boot, 7200s communication) for AD promotion, while other Windows VMs use 7200s / 3600s defaults.
- `configure_windows_comm` now accepts optional `boot_timeout` / `winrm_timeout` parameters instead of hardcoding DC01-specific values inline.
- Plugin installation now fails loudly if `vagrant plugin install` does not succeed, instead of continuing silently.
- Resolved an undefined variable (`ca01_ip` → `vm_ip`) in the `CA01-ESC` DNS record that could cause DNS registration to silently no-op.

---

## [2.2.0] - 2026-07-14 — AD Pentest VLAN Lab

### Changed
- Vagrantfile header now documents OPNsense (`harmonnine/opnsense-kvm`) as
  the intended firewall/router for VLAN segmentation, replacing the
  earlier planned-but-never-implemented pfSense reference. VM definition,
  interface mapping, DHCP, and firewall provisioning are not yet
  implemented — lab topology and VM count (14) are unchanged from v2.1.3.

---

## [2.1.3] - 2026-07-08 — AD Pentest VLAN Lab

### Fixed
- Static IP configuration now uses 5-method adapter detection (target IP,
  lab subnet match, adapter name, non-NAT exclusion, and a debug fallback),
  plus disabled Duplicate Address Detection and set `SkipAsSource=false`.
- Windows Defender disabled via a registry-only approach (silent, reliable).
- AD promotion (`Install-ADDSForest`) now uses explicit named parameters.
- Domain DN and DNS A records hardcoded as literals to avoid Ruby
  interpolation edge cases.
- Silenced a harmless `Set-NetConnectionProfile` error on domain-joined VMs.
- Pinned exact box versions for `metasploitable2` and `juice-shop`.

---

## [1.10.0] - 2026-07-07 — AD Pentest Lab (Enterprise Edition)

### Changed
- Centralized all VM constants (IPs, memory, etc.) in the Vagrantfile.
- Created a reusable domain-join function, removing 300+ lines of duplication.
- Added vagrant-hostmanager integration.
- Pinned all Ubuntu box versions.
- Added health checks and debug mode.
- Reduced LLM01 RAM to 4GB (was 8GB).
- Added external config support (`config.rb`).
- Improved error handling in all PowerShell scripts.
- Added provisioning checkpoints.

### Fixed
- Static IP configuration now uses 5-method adapter detection.
- Windows Defender disabled via registry-only approach.
- AD promotion now uses explicit parameters.
- Domain DN hardcoded for correct PowerShell interpolation.
- DNS records hardcoded with IP addresses.
- Silenced a harmless `Set-NetConnectionProfile` error.

---

## [1.9.0] - 2026-07-03 — AD Pentest Lab (Enterprise Edition)

### Added
- Modern Active Directory attack vectors and expanded AD CS attack paths (ESC1–ESC9).
- Enhanced Linux, Windows, Cloud, and LLM/AI attack scenarios.

### Fixed
- CA01 vs `ca01-esc` inconsistency across the lab: only `ca01-esc` (172.28.128.25, CA name `LAB-ESC-CA`) is actually provisioned; docs, configs, and attack commands previously referenced a nonexistent `CA01` host at `.24`.
- Removed stale `/etc/hosts` entries in the Vagrantfile pointing to the phantom `CA01` host.
- Corrected resource budget calculation that double-counted a nonexistent VM (VM count 15 → 14, ~47.5GB → ~43.5GB).
- Removed unsupported `after` blocks in the Vagrantfile to restore `vagrant validate` functionality.
- Fixed the machine inventory table and network diagram in the lab README, the wrong IP in the attack guide's network map, and the ESC1/ESC8 example commands in the AD MITRE log-source playbook that referenced the wrong CA name and hostname.
- Applied additional stability, security, and provisioning fixes; improved documentation and overall lab reliability.

---

## [8.1.0] - 2026-07-03 — DevOps / DevSecOps Lab

### Added
- Automated DevSecOps attack scenarios and intentionally vulnerable deployments.
- Backdoored image build and Harbor push scenario.
- Terraform state file with intentionally leaked secrets for Infrastructure as Code (IaC) security practice.
- Indirect prompt injection (RAG) scenario for AI/LLM security testing.

---

## [2.1.2] - 2026-06-20 — AD Pentest VLAN Lab

### Fixed
- Dynamic Linux interface detection, removing hardcoded `eth1`.
- Production-grade Windows static IP configuration, preventing provisioning hangs.
- Domain join hostname rename checks to prevent duplicate joins.
- Improved DC readiness detection with a ping check before domain join.
- Windows Defender disabled via a dedicated function.
- Domain name defined as a literal in PowerShell blocks to prevent Ruby interpolation issues.
- Correct RAM calculation banner now accounts for all VMs.
- Vagrant plugin check for `vagrant-reload` now shows a clear error message.
- Libvirt default prefix cleared to prevent VM name collisions.

---

## [8.0.0] - 2026-06-19 — DevOps / DevSecOps Lab

### Added
- OpenTofu v1.8.0 installed alongside Terraform.
- Kind lab VM with a fully automated multi-node Kubernetes-in-Docker cluster: 1 control plane and 2 workers.
- K3d lab VM with a fully automated K3s-in-Docker cluster: 1 server and 2 agents.
- Interactive Harbor password prompt using `io/console`, removing hardcoded credentials.
- Environment-based password handling using `HARBOR_PASS`.
- Dynamic architecture detection for binary downloads (`amd64` / `arm64`).
- `scripts/vagrant-manager.sh` for interactive management of all VMs by group.
- `scripts/validate-lab.sh` for automated health checks across all lab services.
- Pre-configured `kubectl` aliases on Kind and K3d VMs.

### Fixed
- Argo CD CRD deletion now uses `--wait=false` to prevent finalizer hangs.
- Kyverno now uses 3 retries with full namespace cleanup between attempts.
- Docker daemon is reconfigured after Harbor install to trust the registry before seeding.
- Worker provisioner no longer uses the invalid `--flannel-backend` flag.
- Terraform download now uses dynamic architecture detection instead of hardcoded `amd64`.

---

## [2.1.1] - 2026-06-18 — AD Pentest VLAN Lab

### Added
- ZeroLogon (`CVE-2020-1472`) attack path.
- PetitPotam (`CVE-2021-36942`) NTLM relay coercion.
- NoPac (`CVE-2021-42287`) SAM account name spoofing.
- Resource-Based Constrained Delegation (`RBCD`) misconfiguration.
- Enhanced PrintNightmare (`CVE-2021-1675` / `CVE-2021-34527`).
- AD CS ESC9 — No Security Extension.
- Shadow Credentials attack path.
- Auto-generated attack cheat sheet on the Kali VM at `/root/attacks/README.txt`.

---

## [1.8.0] - 2026-06-17 — AD Pentest Lab (Flat Network)

### Added
- NoPac (`CVE-2021-42287`) SAM account name spoofing attack path.
- Resource-Based Constrained Delegation (`RBCD`) misconfiguration.
- AD CS ESC9 — No Security Extension certificate template.
- LLMNR/NBNS poisoning enabled by default for Responder practice.
- Additional Kerberoastable service accounts.
- Automated plugin check and install for `vagrant-reload` and `vagrant-libvirt`.

---

## [2.1.0] - 2026-06-16 — AD Pentest VLAN Lab

### Added
- Enterprise VLAN segmentation across 5 subnets: Management, Workstations, Servers, DMZ, and Attacker.
- 14-VM enterprise topology with Windows Server 2022 DC, CA, Exchange, SharePoint, SQL Server, and Print Server.
- LocalStack AWS attack simulation with S3, IAM, and EC2.
- 15 LLM security research endpoints for prompt injection, RAG poisoning, and token abuse.
- OWASP Juice Shop and Metasploitable2 legacy targets.
- VLAN setup and validation scripts: `setup-vlans.sh`, `test-vlans.sh`.
- Network architecture diagram in Mermaid.
- Vagrant plugin check with automatic install on first run.

### Fixed
- DC readiness detection before domain join.
- Worker node join sequencing.
- Shell variable expansion in Python heredoc blocks.

---

## [7.1.1] - 2026-06-16 — DevOps / DevSecOps Lab

### Fixed
- Python heredoc quoting updated to prevent shell variable expansion (`<<'PYEOF'`).
- Variables are now passed as environment variables into Python generation blocks.
- `registries.yaml` generation syntax errors corrected.

---

## [1.7.0] - 2026-06-15 — AD Pentest Lab (Flat Network)

### Added
- Windows Server 2022 Domain Controller with full AD CS attack paths from ESC1 to ESC9.
- Kali Linux attacker VM with automated tooling.
- Dynamic domain DN construction from `DOMAIN_NAME`.
- Memory warning banner at `vagrant up` time.
- Plugin auto-install for `vagrant-reload` and `vagrant-libvirt`.
- Service accounts, delegation paths, and intentional ACL misconfigurations.
- `LAB_CREDENTIALS.md` with full account inventory.
- `ATTACK_CHAIN.md` documenting ESC8 → NTLM relay → domain compromise path.

### Fixed
- Improved DC provisioning reliability with retry logic.
- Domain join sequencing with proper readiness checks.

---

## [7.1.0] - 2026-06-15 — DevOps / DevSecOps Lab

### Changed
- Python is now used to generate `registries.yaml` for Harbor registry configuration.

---

## Initial Public Release - 2026-06-13

_Predates repository tagging. This is not a Git tag._

### Added
- Repository structure with `labs/`, `security/`, `sysadmin/`, and `docs/`.
- Security tooling for audit, exploitation, network, reconnaissance, and wireless.
- Sysadmin scripts for automation, monitoring, system hardening, and utilities.
- Documentation for architecture, guides, workflows, and archive.
- `requirements-dev.txt` for contributor Python dependencies.
- MIT License, Code of Conduct, Security Policy, and Contributing guidelines.

---

## [7.0.0] - 2026-05-29 — DevOps / DevSecOps Lab

### Added
- k3s Kubernetes cluster with 1 control plane and 2 workers.
- Harbor container registry with airgap image seeding of 40+ images.
- Argo CD GitOps platform v7.7.5.
- Prometheus, Grafana, and Loki observability stack.
- Falco runtime security.
- Kyverno policy enforcement.
- Cert-Manager TLS automation.
- Terraform v1.9.8 with bash completion.
- Multi-profile deployment: `minimal`, `dev`, `full`.
- Zero-cache Harbor mode (`CACHE_MODE=zero`).
- Dynamic libvirt network auto-detection.
- Linux practice nodes: Ubuntu 24.04, Rocky Linux 10, AlmaLinux 10, openSUSE Leap 15.6.
- Ansible management nodes.
- Day-2 tools: k9s, kubectx, kubens, stern.
- Idempotency markers for all provisioners to support safe re-runs.
- Per-tool installation markers for granular retry.

---

## Versioning Policy

Repository releases use [Semantic Versioning](https://semver.org/spec/v2.0.0.html) in the form `vMAJOR.MINOR.PATCH` and are published as annotated Git tags. Versioning continues from the existing `v1.1` tag. See [docs/project/release-process.md](docs/project/release-process.md).

Version numbers on entries dated before the first repository tag are **lab revisions** for a single lab. They are not Git tags.

- **MAJOR** — Incompatible changes to lab architecture or workflow.
- **MINOR** — New VMs, tools, or features added.
- **PATCH** — Bug fixes and provisioning reliability improvements.

---

## Reporting Changes

To report a bug, request a feature, or suggest improvements:

1. Check [GitHub Issues](https://github.com/solo2121/security-engineering-lab/issues).
2. If it is not already reported, create a new issue with reproduction steps and environment details.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on contributing changes.

---

## License

[MIT License](https://github.com/solo2121/security-engineering-lab/blob/main/LICENSE)

Copyright (c) 2023–2026 Miguel A. Carlo
