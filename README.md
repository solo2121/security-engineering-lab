<div align="center">

# Security Engineering Lab

**A collection of Vagrant labs I built to practice security engineering, Linux administration, and DevSecOps.**

I use these labs to work through Active Directory attacks and defenses, VLAN segmentation, LLM security, Kubernetes, and Windows hardening. They run as virtual machines, mainly on KVM/QEMU with libvirt. VirtualBox works for the Linux VMs on x86_64 hosts; the Windows VMs are mostly libvirt only (see the platform table).

The project is built with Vagrant, Ansible, Bash, and Python. GitHub Actions runs the automated checks whenever I push a change.

[![CI](https://github.com/solo2121/security-engineering-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/solo2121/security-engineering-lab/actions/workflows/ci.yml)
[![CodeQL](https://github.com/solo2121/security-engineering-lab/actions/workflows/codeql.yml/badge.svg)](https://github.com/solo2121/security-engineering-lab/actions/workflows/codeql.yml)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
![Primary Provider](https://img.shields.io/badge/primary%20provider-KVM%2FQEMU%20%2B%20libvirt-8A2BE2)
![Alternative Provider](https://img.shields.io/badge/alternative%20provider-VirtualBox-183A61)
![Scope](https://img.shields.io/badge/scope-authorized%20%7C%20isolated%20research-red)

[Choose a lab](#choose-your-starting-point) · [Quick start](#quick-start) · [LLM lab without a VM](#try-the-llm-lab-without-a-vm) · [VM requirements](#resource-planning-and-profiles) · [Learning path](./docs/project/learning-path.md) · [Architecture](./docs/architecture/architecture.md) · [Documentation](./docs/README.md)

<img src="./assets/demos/dc01-02-ad-promotion-success.gif" alt="Active Directory promotion completing successfully on dc01, followed by a reboot" width="760">

<sub>This is a recording of the domain controller being promoted and rebooting after I ran <code>vagrant up</code> in the Active Directory lab.</sub>

</div>

> [!CAUTION]
> These labs include intentionally vulnerable systems and configurations for security testing. Run them only on an isolated host and virtual network. The lab networks must not have a route to production, personal, or public networks. Read the [Security Scope](./docs/security-scope.md) and [Emergency Isolation Runbook](./docs/architecture/emergency-isolation-runbook.md) before starting.

> [!IMPORTANT]
> **Supported hosts:** Linux with KVM/QEMU and libvirt is the main setup. VirtualBox is maintained for Intel/AMD x86_64 hosts running Linux, macOS, or Windows, but only the Linux VMs have boxes for it (see the platform table), and some of those public downloads may stop working when [HashiCorp closes its box service](docs/guides/own-boxes.md#after-december-31-2026) on 2026-12-31. **Apple Silicon (ARM64) is not supported.** See [Apple Silicon status](#apple-silicon-status).

**Maintained by:** Miguel A. Carlo ([@solo2121](https://github.com/solo2121)) · **Status:** Active development · [Roadmap](./docs/project/roadmap.md) · [CHANGELOG](./CHANGELOG.md)

---

## Choose your starting point

| If you want to... | Start here | Guest VMs |
|---|---|---:|
| Learn common Active Directory attack paths and test defenses | [Active Directory Security Lab](./labs/security/active-directory/base/) | 6 by default, up to 10 |
| Practice lateral movement, VLAN routing, and network restrictions | [Segmented Active Directory Lab](./labs/security/active-directory/vlan-segmented/) | 3, 7 or 11, chosen by host RAM |
| Test attacks against an LLM application and try its defenses (OWASP Top 10 for LLM Applications, 2026) | [LLM lab](./labs/security/active-directory/base/llm-lab/README.md), part of the AD lab | 1 extra VM (`llm01`) |
| Set up Kubernetes, GitOps, monitoring, and runtime security tools | [DevOps/DevSecOps Platform Lab](./labs/infrastructure/devops-linux-lab/) | 2 by default, up to 11 |
| Work through Windows hardening controls and see which attacks they address | [Windows Server Hardening Lab](./labs/security/windows-hardening/) (experimental) | 1 or 2 |

New here? Follow the [Learning Path](./docs/project/learning-path.md).

### What you'll find in each lab

- **Active Directory Security Lab.** A Windows domain environment for working with domain services, Kerberos, LDAP, AD Certificate Services, credential access, privilege escalation, post-compromise analysis, and detection concepts. There are also optional targets for cloud, web, and legacy-CVE practice.

- **LLM lab** (runs on the `llm01` VM). This lab covers ten OWASP LLM risks. Each one includes an attack, a defense, and a way to verify the result. It also includes a two-tenant RAG pipeline, an agent that works with the lab's own Active Directory, and an optional local model through Ollama. During provisioning, the VM installs Docker, builds the image, and starts the application. It is set to start again whenever the VM boots.

  ```bash
  LAB_PROFILE=llm vagrant up llm01
  ```

- **Segmented Active Directory Lab.** This uses the same domain environment, but puts it behind an OPNsense firewall and splits the network into five VLANs. You can see what changes when systems are separated instead of sitting on one flat network.

- **DevOps/DevSecOps Platform Lab.** A K3s cluster with Harbor, Argo CD, Prometheus, Grafana, Loki, Falco, and Kyverno. It also includes Kind and K3d clusters, a CI/CD server, and Linux practice nodes running Ubuntu, Rocky, and Alma.

- **Windows Server Hardening Lab.** A CIS-inspired baseline. Each control is documented alongside the attack technique it is meant to address. This lab is Experimental (`v0.1.0`), so start with the AD lab first.

---

## Quick start

```bash
# From the repository root
git clone https://github.com/solo2121/security-engineering-lab.git
cd security-engineering-lab

# Check the host, provider, plugins, RAM, and disk
./scripts/check-prerequisites.sh --all

# Move into the lab you want to run
cd labs/security/active-directory/base

# Start the lab with libvirt
vagrant up --provider=libvirt

# Or use VirtualBox on a supported Intel/AMD x86_64 host
# vagrant up --provider=virtualbox

vagrant status
```

The Active Directory, Segmented Active Directory, and DevOps labs include an interactive manager:

```bash
python3 scripts/vagrant_manager.py
```

The Windows Hardening lab uses regular Vagrant commands. For commands I use regularly, see [Common workflows](./docs/guides/workflows/common-workflows.md).

> [!TIP]
> When `vagrant up` finishes, the VMs have been created, but that doesn't necessarily mean every service is ready. Before starting an exercise, run the health checks described in that lab's README. Check domain controller readiness in the AD labs, VLAN routing in the segmented lab, Kubernetes nodes and API readiness in the DevOps lab, and the baseline controls in the hardening lab.

More setup help: [Installation Guide](./docs/setup/installation.md) · [Quickstart Examples](./docs/setup/quickstart-examples.md) · [Troubleshooting](./docs/setup/troubleshooting.md)

---

### Boxes

On libvirt the labs use my own boxes, all named `solo2121/<name>` and built with
the [Packer templates](tools/packer/README.md) in this repository:

| Box | How you get it |
|---|---|
| `solo2121/ubuntu-2404`, `solo2121/rocky-10`, `solo2121/almalinux-10`, `solo2121/kali-rolling`, `solo2121/opnsense` | Downloaded on the first `vagrant up` |
| `solo2121/windows-11`, `solo2121/windows-server-2022` | You [build them yourself](docs/guides/windows-boxes.md) |

VirtualBox uses public boxes, so read [what changes after December 31, 2026](docs/guides/own-boxes.md#after-december-31-2026). See also [using my own boxes](docs/guides/own-boxes.md).

## Try the LLM lab without a VM

With only Docker installed, you can run the LLM lab on your own machine:

```bash
cd labs/security/active-directory/base/llm-lab
cp .env.example .env    # replace every CHANGE_ME key first
docker compose --profile lab up -d --build
```

The secure version is on `http://127.0.0.1:8000` and the vulnerable one, for practicing attacks, is on `http://127.0.0.1:8001`. Stop it with `docker compose --profile lab down -v`. See the [LLM lab guide](./labs/security/active-directory/base/llm-lab/README.md).

---

## Resource planning and profiles

Each lab has profiles that control which VMs are started. This lets you run a smaller setup when your host has limited resources, or bring up more machines when you need them.

Set the profile before running Vagrant:

```bash
LAB_PROFILE=<name> vagrant up
```

**Guest RAM** is the total memory assigned to the VMs. **Suggested host RAM** includes extra memory for the host operating system, virtualization provider, and normal overhead.

| Lab | Profile | Guest VMs | Guest RAM | Suggested host RAM | Free disk |
|---|---|---:|---:|---:|---:|
| [Active Directory](./labs/security/active-directory/base/) | `minimal` | 3 | ~12 GB | 16 GB | 200 GB+ |
| | `ad` (default) | 6 | ~21 GB | 24 GB+ | 200 GB+ |
| | `full` | 10 | ~31 GB | 40 GB+ | 200 GB+ |
| [Segmented AD](./labs/security/active-directory/vlan-segmented/) | `minimal` | 3 | 10 GB | 16 GB | 80 GB+ |
| | `ad` | 7 | 23 GB | 32 GB+ | 80 GB+ |
| | `full` | 11 | 37 GB | 48 GB+ | 80 GB+ |
| [DevOps/DevSecOps](./labs/infrastructure/devops-linux-lab/) | `minimal` (default) | 2 | 10 GB | 16 GB | 200 GB+ |
| | `full` | 11 | ~32 GB | 48 GB+ | 200 GB+ |
| [Windows Hardening](./labs/security/windows-hardening/) | default | 1 | 4 GB | 8 GB | 60 GB+ |
| | `full` | 2 | 6 to 8 GB | 16 GB | 100 GB+ |

> [!NOTE]
> If you don't set `LAB_PROFILE`, the segmented lab chooses one based on the host's RAM: `minimal` below 20 GB, `ad` from 20 GB, and `full` from 40 GB. These are profile selection points, not minimum requirements. A 32 GB host can run `ad`, but it may not have much room left for other work. A 24 GB host will not run that profile comfortably.
>
> The AD lab also has `web`, `cloud`, and `llm` profiles. The segmented lab has `cloud` and `llm` profiles as well. Check the README for each lab for the exact VM and disk requirements.

On a small machine, see [Minimal Resource Deployment](./docs/guides/optimization/minimal-resource-deployment.md).

---

## Supported virtualization platforms

| Lab | Linux x86_64 + libvirt | Intel/AMD x86_64 + VirtualBox | Apple Silicon (ARM64) |
|---|:---:|:---:|:---:|
| Active Directory Security Lab | Supported | Partial ¹ | Not supported |
| Segmented Active Directory Lab | Supported | Partial ¹ | Not supported |
| DevOps/DevSecOps Platform Lab | Supported | Supported | Not supported |
| Windows Server Hardening Lab (experimental) | Supported | Untested ¹ | Not supported |

¹ My boxes are built for libvirt only. With VirtualBox the Linux VMs use public boxes, and the Windows Server 2022 VMs use `gusztavvargadr/windows-server-2022-standard`, which I have not tested with these labs. Windows 11 needs a box you supply.

The labs don't download Windows boxes. Build yours first with [`tools/packer`](./tools/packer/); see [Windows boxes](./docs/guides/windows-boxes.md).

When I mark a platform as **Supported**, it means I maintain that workflow and have run it on a reference host. It does not guarantee that every kernel, provider release, plugin version, or third-party box revision will behave exactly the same way. Host requirements and Vagrant plugins are listed in [Platform support](./docs/setup/platform-support.md).

### Apple Silicon status

The labs rely on x86_64 Windows guests and x86_64 Vagrant boxes that have not been validated on ARM64. Because of that, there is no supported deployment path for Apple Silicon right now.

A **DevSecOps Lite (ARM64)** profile is planned, but it is not available to deploy yet.

---

## Last checked

On 2026-12-26 I started these on libvirt with my `solo2121/` boxes:

- DevOps lab: the Ubuntu, Rocky, and Alma practice VMs
- Active Directory lab: `kali` and `dc01`
- Segmented lab: the OPNsense router
- The Windows 11 box

I haven't done a full deployment of every profile with these boxes, or tried them on VirtualBox.

---

## Lab demonstrations

**DevOps/DevSecOps lab:** K3s starting up, images being loaded into Harbor for an air-gapped setup, and security-test scenarios.

| 1. K3s readiness | 2. Harbor image seeding | 3. Security-test scenarios |
|---|---|---|
| ![K3s node Ready and kubectl API ready, with Ingress NGINX installing via Helm](./assets/demos/devops1-01-k3s-ready-ingress.gif) | ![Container images being pulled, tagged and pushed into the air-gapped Harbor registry](./assets/demos/devops1-02-harbor-seeding.gif) | ![Authorized DevSecOps security-test scenarios deploying, ending with Harbor login succeeding](./assets/demos/devops1-03-attack-vectors.gif) |

<details>
<summary><b>Active Directory lab</b>: provider detection, AD promotion, and health checks</summary>

| 1. Provider detection | 2. AD promotion | 3. Health check |
|---|---|---|
| ![vagrant_manager.py detecting the libvirt provider and listing available lab VMs](./assets/demos/dc01-01-boot-provider-detect.gif) | ![Active Directory promotion completing successfully on dc01, followed by a reboot](./assets/demos/dc01-02-ad-promotion-success.gif) | ![Post-boot health check passing and the interactive lab manager menu](./assets/demos/dc01-03-healthcheck-manager.gif) |

</details>

<details>
<summary><b>Segmented Active Directory lab</b>: OPNsense startup, configuration reload, and VLAN layout</summary>

| 1. OPNsense startup | 2. Configuration reload | 3. VLAN layout |
|---|---|---|
| ![Pentest VLAN Lab Manager bringing the OPNsense VM up under the libvirt provider](./assets/demos/opnsense-01-lab-manager-start.gif) | ![OPNsense reloading after configuration and coming back with Machine booted and ready](./assets/demos/opnsense-02-reload-success.gif) | ![OPNsense console showing the complete WAN, LAN and VLAN interface assignments](./assets/demos/opnsense-03-vlan-topology.gif) |

</details>

Full, unedited recordings:

- [Active Directory lab](https://github.com/solo2121/security-engineering-lab/releases/download/media-v1/dc01.webm)
- [DevOps lab](https://github.com/solo2121/security-engineering-lab/releases/download/media-v1/devops1.webm)
- [Segmented AD lab](https://github.com/solo2121/security-engineering-lab/releases/download/media-v1/opnsense-vlan.webm)

The videos are attached to a release so they don't make a normal repository clone larger.

---

## How the labs are put together

[![Architecture overview: a Linux, macOS or Windows host runs KVM/libvirt or VirtualBox under Vagrant, which deploys four independent labs: Active Directory Pentest, Active Directory VLAN Edition with OPNsense, DevOps/DevSecOps, and the experimental Windows Server Hardening lab.](./assets/diagrams/architecture-overview.svg)](./assets/diagrams/architecture-detail.svg)

*Select the diagram to open the detailed view, including each lab's VMs, tools, and `LAB_PROFILE` options.*

Each lab has its own Vagrant configuration and provisioning files:

- **Active Directory labs:** Vagrant files are in `vagrant/`, with one file per VM. Shell and PowerShell provisioning scripts are in `provision/`.
- **DevOps/DevSecOps lab:** Uses Vagrant, shell provisioners, and Ansible, and installs Terraform and OpenTofu inside the VMs.
- **Windows Hardening lab:** Vagrant files are in `vagrant/`, with one file per VM under `vagrant/machines/`. The AD promotion and hardening baseline PowerShell are still inline in `vagrant/machines/dc01-hardened.rb`. Optional advanced controls are in `provision/advanced/`.

For more detail, see [Provisioning Philosophy](./docs/architecture/architecture.md#provisioning-philosophy), [Architecture Overview](./docs/architecture/architecture.md), [Threat Model](./docs/architecture/threat-model.md), and [Security Scope](./docs/security-scope.md).

### Automated checks

| Check | What it covers | Runs |
|---|---|---|
| CI | black, ruff and mypy, pytest with a 70% product-code coverage floor, Bats, ShellCheck, Bandit on `tools/lib`, secret scanning, `vagrant validate`, documentation and reference checks | Pushes and pull requests to `main` |
| CodeQL | Static analysis of the Python code | Pushes, pull requests, and weekly |
| LLM lab container | Image build, boot, smoke test, and secure-default checks | Pushes and pull requests to `main` |
| Box availability | Checks that the boxes the labs use can still be downloaded | Weekly |
| Full VM deployment | Runs `vagrant up` for a lab on a real host | Locally by the maintainer, not in CI |

A passing CI run does not mean every VM has been started and tested. CI checks the items listed above, but full lab deployments are still tested on a real host. Each lab README explains its requirements and known issues.

---

## Documentation

| Document | What it's for |
|---|---|
| [Documentation Index](./docs/README.md) | Links to the project documentation, grouped by topic |
| [Learning Path](./docs/project/learning-path.md) | A suggested order for working through the labs |
| [Installation Guide](./docs/setup/installation.md) | Host and provider setup |
| [Common workflows](./docs/guides/workflows/common-workflows.md) | Vagrant commands, snapshots, and the lab manager |
| [Lab Reset and Cleanup](./docs/guides/workflows/lab-reset-and-cleanup.md) | Reverting snapshots, rebuilding, and removing labs |
| [Architecture](./docs/architecture/architecture.md) · [Threat Model](./docs/architecture/threat-model.md) | How the labs are organized and where the trust boundaries are |
| [Known limitations](./docs/known-limitations.md) | Current platform, lab, and testing limitations |
| [Portfolio](./docs/project/portfolio.md) · [Roadmap](./docs/project/roadmap.md) | Skills covered by the project and planned work |

---

## Development and contributing

To install the development dependencies and set up the pre-commit hooks:

```bash
python3 -m pip install -r requirements-dev.txt
pre-commit install
```

Run the project checks with:

```bash
make lint test validate security docs-refs
```

Use `make help` to see the available targets.

To contribute, open an issue before a large change. Keep pull requests focused, update the documentation when behavior changes, and add tests where needed. Run the checks above before submitting your work.

Please don't commit credentials, private keys, or details about your host. For ARM64-related changes, include compatibility evidence and be clear about anything that still does not work.

More information: [Development](./docs/development.md) · [CONTRIBUTING.md](./CONTRIBUTING.md)

---

## Using the labs safely

These environments are for learning and authorized testing. Keep them on isolated lab networks, and test only systems you own or have explicit permission to assess. Do not use the labs to attack external systems.

Before deploying anything, read the [Security Scope](./docs/security-scope.md), [Threat Model](./docs/architecture/threat-model.md), and [SECURITY.md](SECURITY.md).

---

## Known limitations

- Full-profile deployments can need 32 GB or more of host RAM and around 200 GB of free disk. The exact amount depends on the lab and provider.
- Libvirt requires a Linux host. VirtualBox is for Intel/AMD x86_64 hosts. Apple Silicon is not supported.
- The Windows labs use Microsoft evaluation media. You are responsible for following Microsoft's license terms. With VirtualBox, the Windows Server 2022 VMs use a different box that has not been tested with these labs. The other Windows VMs need a box you provide. See the note under [Supported virtualization platforms](#supported-virtualization-platforms).
- The Windows Server Hardening Lab is an experimental `v0.1.0` MVP.
- The LLM lab's injection filter uses heuristics. Its offline mock model is deliberately gullible, so results will differ when using a real model. Ollama support has only been tested against a stub server.
- CI starts the LLM lab container, but it does not start the VMs or deploy every lab on every push.
- Third-party Vagrant boxes, which VirtualBox users depend on, can change or disappear independently of this repository.

The [Known limitations](./docs/known-limitations.md) page has the full list.

---

## License

Released under the [MIT License](./LICENSE).

Copyright © 2023–2026 Miguel A. Carlo.

To cite this project, use GitHub's **Cite this repository** button or the [`CITATION.cff`](./CITATION.cff) file.
