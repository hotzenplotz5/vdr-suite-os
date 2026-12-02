# Architecture – OS.0

## Scope and decisions

Target Ubuntu Server 26.04 LTS amd64 first; not a new Linux distribution or a replacement for VDR-Suite. Native VDR remains authoritative for devices, recordings, channels and timers. Suite owns its existing control plane and media contracts. OS owns packaging composition, host provisioning, configuration, updates and recovery.

Use Ansible as the proposed shared provisioning engine (evaluate existing yaVDR roles before copying); standard Ubuntu APT source setup followed by the profile package and a future Ubuntu Subiquity/autoinstall ISO use the same package-managed provisioning; no dedicated bootstrap script. No full yaVDR installation as a hidden prerequisite. No second application backend, new media API or installer-specific fork.

## Composition

Ubuntu signed archives + approved Seahawk VDR PPA + Suite PPA -> resolved APT package set -> common provisioning -> HTPC or server profile -> first-run Suite setup. ISO additionally provisions the system disk; online provisioning never repartitions. Record package origin/version/ABI; prefer coherent tested snapshots for releases. Verify signed repository metadata and keys; do not use apt-key or insecure repositories.

Development packages: vdr-suite-os-common, vdr-suite-os-htpc, vdr-suite-os-server and vdr-suite-os-config (package-owned configuration foundation). A metapackage expresses package requirements, not destructive or interactive configuration. Roles handle services, hardware, local display session and onboarding. Choose exactly one suitable primary output plugin for HTPC. Server avoids display stacks. Start with Intel VAAPI, HDMI, DVB-C and IR; AMD/NVIDIA follow evidence, not guesses.

## Data and operations

Separate system and media storage. Discover devices read-only and use stable identifiers for existing mounts. Never autoformat secondary disks, existing recordings or media; ISO disk selection must be explicit. Preserve existing configs and users; report conflicts before changing affected resources. Use least necessary changes, no broad chmod/chown, no blanket firewall changes. No default internet exposure of private VDR/agent ports. Use supported Suite enrollment and addon activation rather than rewriting the Suite DB or inventing approvals. Do not start shrink or imports automatically.

Updates via APT; track tested VDR ABI + plugin combinations and package origins. Recovery, backups of configuration and rollback strategy are planned before public release; do not promise arbitrary downgrade safety. No unattended major distribution upgrades by this project.

## Upstream references

- [VDR-Suite packaging](https://github.com/hotzenplotz5/vdr-suite/blob/main/debian/control)
- [Suite media architecture](https://github.com/hotzenplotz5/vdr-suite/blob/main/docs/adr/ADR-0053-client-playback-engine-media-adaptation-strategy.md)
- [yaVDR Ansible](https://github.com/yavdr/yavdr-ansible) – evaluate roles for reuse and licenses; no code imported in OS.0.
- [Ubuntu autoinstall](https://canonical-subiquity.readthedocs-hosted.com/en/latest/intro-to-autoinstall.html) – proposed ISO mechanism.

## Full appliance and yaVDR interoperability (maintainer direction, 2026-12-02)

Ship all released, supported Suite add-ons in both profiles by default, including Media Tools and Image Gallery, and Music once packaged/released. Track every new addon release for inclusion; no arbitrary minimal edition. Use existing activation and configuration paths and no automatic media jobs. Native MP3/Image/HbbTV are part of the complete HTPC target, subject to actual packages and redistribution. Server remains headless, not a reduced Suite application.

vaapivideo + SuiteOSD is the first Intel HTPC output target: maintainer reports this combination already running on their system. Exact package versions and OS-specific repeatable acceptance remain outstanding. Keep softhddevice as a compatible alternative where appropriate. No forced Xorg stack for the native profile.

Maintain a common package-managed VDR foundation compatible with yaVDR-Ansible where verified, not a fork or second VDR instance. Support reversible configuration ownership handover for the host/frontend layer, with independent Suite service retention. See [yaVDR compatibility](yavdr-compatibility.md) for shared conventions, conflict audit and migration test plan.

The first config package contains a read-only host status command. Do not put an entire disruptive Ansible playbook into a dpkg maintainer script; implement bounded idempotent provisioning with an appropriate post-install/first-run lifecycle, preserving existing VDR state and avoiding package-manager reentrancy. No release claims until actual installation and configuration are tested.
