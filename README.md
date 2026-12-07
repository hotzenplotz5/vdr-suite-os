# VDR-Suite OS

An Ubuntu-based VDR-Suite appliance with native television output, web frontend and integrated add-ons. One provisioning system for an existing Ubuntu Server installation and a future bootable installation ISO.

## Status

Early development (OS.1/OS.2 foundation). No supported installer, ISO or production deployment is available yet. First target: Ubuntu 26.04 LTS (resolute), amd64, VDR 2.8.4. The development installer uses Seahawk resolute-main and vdr-2.8.4 plus VDR-Suite daily; server inventory APT simulation passed, HTPC and metapackage publication remain incomplete.

## Profiles

- **HTPC:** VDR, SuiteOSD, vaapivideo as the first Intel output target, web frontend, remote control and integrated media features.
- **Server:** VDR and Suite web/backend services, without local TV output or a desktop stack.

Both profiles deliver the complete set of released, supported VDR-Suite add-ons by default, not a reduced edition or an optional shopping list. Activation and initial configuration use existing Suite flows; installation must not start media jobs automatically. Unreleased or not yet distributable components are tracked explicitly. The HTPC profile additionally includes native TV features such as MP3, Image and HbbTV once compatible packages are distributable.

Compatibility with yaVDR-Ansible is an explicit design goal: retain the common Ubuntu/VDR package and data conventions, and support switching to classic yaVDR without reinstalling Ubuntu or moving recordings, subject to tested package compatibility. This migration is not implemented yet.

## Development

- [Architecture](docs/architecture.md)
- [Dependency audit](docs/dependency-audit.md)
- [Reference package selection](docs/reference-package-audit.md)
- [Launchpad publication plan](docs/launchpad-publication.md)
- [yaVDR compatibility and migration](docs/yavdr-compatibility.md)
- [Hardware and remote audit](docs/hardware-remote-audit.md)
- [Roadmap](docs/roadmap.md)
- [Acceptance and test plan](docs/testing.md)
- [Package inventory](profiles/packages.json)
- [Repository rules](AGENTS.md)

VDR-Suite OS integrates rather than replaces [VDR-Suite](https://github.com/hotzenplotz5/vdr-suite), VDR and distribution packages. See [LICENSE](LICENSE) for this repository; upstream components retain their own licenses.

## Development: package audit

The read-only `python3 tools/audit_packages.py --profile htpc` (or `--profile server`) reports package candidates and APT simulation on a prepared Ubuntu 26.04 amd64 test VM. See [package resolution](docs/package-resolution.md). It is not an installer.

## Planned installation (not yet available)

On supported Ubuntu 26.04, after configuring the three signed PPAs using Ubuntu's normal add-apt-repository tool, the target is `apt install vdr-suite-os-htpc` or `apt install vdr-suite-os-server`. No custom bootstrap, Git checkout or compiler is required for end users. Draft Debian manifests are in debian/; they are UNRELEASED and include dependencies not yet proven available. See [Debian packages](docs/debian-packages.md).

The development config package includes read-only commands vdr-suite-os-status and vdr-suite-os-hardware (see [hardware discovery](docs/hardware-discovery.md)). No automatic host changes yet.

Development configuration inspection: vdr-suite-os-configure; see [configuration foundation](docs/configuration-foundation.md). It is read-only by default and includes an explicitly requested directory creation operation for missing standard media paths only.

Native HTPC diagnostics and explicit plugin configuration: vdr-suite-os-tv (see [native TV output](docs/native-tv-output.md)). Not yet automatically executed on installation.

Shared development setup command: vdr-suite-os-setup --profile htpc (or server) combines the existing diagnostics. Explicit --apply runs only implemented steps on a prepared test system with the corresponding metapackage installed. See [shared setup](docs/shared-setup.md); automatic APT lifecycle and full readiness remain pending.

Development 0.1~dev5 integrates the existing Suite first-run service and provides package/unit inventory via vdr-suite-os-suite. See [Suite integration](docs/suite-integration.md). No duplicate enrollment or addon activation implementation.

Development 0.1~dev6 includes the [first-boot baseline](docs/first-boot.md), scheduled by initial profile package installation. Full unattended appliance provisioning remains under development.

Development HTTPS site integration: [web access](docs/web-access.md). The OS uses the installed VDR-Suite nginx snippet and existing TLS credentials; it does not overwrite existing nginx sites.

Development 0.1~dev8 adds [native HTPC preparation before VDR starts](docs/native-prepare.md), preserving existing output choices and using a one-time completion report.

Development 0.1~dev9 adds [IRMP/eventlircd remote preparation](docs/remote-prepare.md) before VDR starts, using existing input services and preserving configured routes.

Development 0.1~dev10 adds [conservative HDMI audio preparation](docs/av-prepare.md) in the existing vaapivideo configuration before VDR starts.

Development 0.1~dev11 adds [native SuiteOSD Home startup](docs/home-startup.md) for the prepared HTPC profile using VDR's existing menu dispatch.

OS.7: [isolated APT fixture installation tests](docs/fixture-install.md) exercise package transactions independently of Launchpad. Fixture packages are never release artifacts.

OS.7 now includes [bootable QEMU fixtures](docs/fixture-vm.md) for actual systemd ordering on Ubuntu 26.04; no release ISO or real multimedia runtime is implied.

OS.8: [interactive installer ISO development](docs/installer-iso.md) reuses the real metapackages through Subiquity, with separate HTPC/server media variants and operator-controlled storage/identity.

The combined development ISO provides HTPC and server choices in one GRUB menu, retaining original Ubuntu entries and interactive storage selection. See [installer ISO](docs/installer-iso.md).
