# VDR-Suite OS

An Ubuntu-based VDR-Suite appliance with native television output, web frontend and integrated add-ons. One provisioning system for an existing Ubuntu Server installation and a future bootable installation ISO.

## Status

Early development (OS.0). No supported installer, ISO or production deployment is available yet. First target: Ubuntu 26.04 LTS (resolute), amd64.

## Profiles

- **HTPC:** VDR, SuiteOSD, a suitable local output plugin, web frontend, remote control and integrated media features.
- **Server:** VDR and Suite web/backend services, without local TV output or a desktop stack.

Both profiles are intended to install the supported Suite add-ons by default; activation uses existing Suite configuration and authorization flows. HbbTV and hardware-specific packages depend on verified packaging and capabilities.

## Development

- [Architecture](docs/architecture.md)
- [Dependency audit](docs/dependency-audit.md)
- [Roadmap](docs/roadmap.md)
- [Acceptance and test plan](docs/testing.md)
- [Package inventory](profiles/packages.json)
- [Repository rules](AGENTS.md)

VDR-Suite OS integrates rather than replaces [VDR-Suite](https://github.com/hotzenplotz5/vdr-suite), VDR and distribution packages. See [LICENSE](LICENSE) for this repository; upstream components retain their own licenses.
