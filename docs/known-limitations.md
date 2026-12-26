# Known limitations

## Platform and resources

- Full-profile deployments need about 40 GB (Active Directory) to 48 GB (Segmented AD, DevOps/DevSecOps) of suggested host RAM and 80 GB to 200 GB or more of free disk, depending on the lab. See [Resource planning and profiles](../README.md#resource-planning-and-profiles) for the per-profile figures.
- KVM/QEMU with libvirt requires a compatible Linux host.
- VirtualBox support targets compatible Intel/AMD x86_64 hosts.
- Apple Silicon / ARM64 hosts have no currently supported deployment path.
- The project is designed primarily for a single-host laboratory architecture.

## Lab-specific limitations

- Outbound internet access is not blocked on every guest. See [Repository-wide assumptions](architecture/threat-model.md#repository-wide-assumptions).
- Windows-based labs use Microsoft evaluation media; users are responsible for complying with applicable Microsoft licensing terms.
- The Windows Server Hardening Lab is an experimental `v0.1.0` MVP with less real-world testing than the other labs.
- The Windows Server Hardening Lab does not yet cover AD CS hardening. LAPS, Sysmon with Windows Event Forwarding, and Credential Guard are available as opt-in, experimental controls (`HARDENING_ADVANCED=1`); see its [advanced controls guide](../labs/security/windows-hardening/docs/advanced-controls.md). See its [hardening guide](../labs/security/windows-hardening/docs/hardening-guide.md) for the complete list of known gaps.
- The LLM lab's prompt-injection filter is heuristic, and the offline mock model is deliberately gullible, so results with a real model (Ollama) will differ. The audit log and pending approvals are in memory, API keys are static, and the helpdesk agent runs against a snapshot of the lab's directory, not a live domain controller. See the [LLM lab README](../labs/security/active-directory/base/llm-lab/README.md) and its threat model.
- Ollama support is covered only by unit tests against a stubbed server; no real model runs in CI. CI builds and boots the LLM lab container, but a full `vagrant up llm01` is not run there.

## Dependencies and validation

- The labs don't download Windows boxes on libvirt: you build them with `tools/packer` first (see [Windows boxes](guides/windows-boxes.md)). There is no Windows template for VirtualBox. There, Server 2022 VMs default to `gusztavvargadr/windows-server-2022-standard`, which I have not tested with these labs, and Windows 11 needs a box you supply (`WIN11_BOX`). The VLAN lab's OPNsense router needs libvirt. The weekly box check reports the VirtualBox builds as best effort.
- My `solo2121/` boxes are built for libvirt only. On VirtualBox the labs use public boxes, and some of those downloads may stop working when HashiCorp closes its box service on 2026-12-31. Libvirt is the path I support. See [after December 31](guides/own-boxes.md#after-december-31-2026).
- `solo2121/kali-rolling` has no desktop, and the lab downloads its tools on the first boot.
- Third-party Vagrant boxes may change independently. A weekly job (`box-availability.yml`) checks that every box the labs use is still published and opens an issue if one disappears; it cannot tell you whether a box still provisions correctly.
- Rocky Linux 10 and AlmaLinux 10 (the `rocky-lab` and `alma-lab` guests in the DevOps lab) need a CPU with x86-64-v3 support. On older hosts use `ALMA_BOX=almalinux/10-x86_64_v2` for AlmaLinux; Rocky publishes no v2 image. The `solo2121/` boxes for both need x86-64-v3 too.
- CI validates repository quality and selected provider workflows but does not fully deploy every environment on every push. The one exception is the LLM lab container, which CI builds, boots with the compose hardening and smoke-tests on every push. No VM is booted in CI.
