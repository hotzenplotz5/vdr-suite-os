# Roadmap

| Phase | Deliverable | State |
|---|---|---|
| OS.0 | Architecture, rules, source dependency audit, initial profile inventory | in progress; source baseline documented, package closure outstanding |
| OS.1 | Signed package sources, resolved inventory and metapackages | in progress; draft Debian metapackages and resolver added; real closure and priority publication work pending (MP3, Image Next, full HbbTV, SuiteOSD and other missing own packages) |
| OS.2 | APT-based online installation and shared idempotent provisioning | in progress; profile postinst schedules first-boot baseline; full automatic provisioning pending |
| OS.3 | Intel reference hardware discovery, media storage and drivers | in progress; read-only hardware inventory implemented |
| OS.4 | Native vaapivideo output, SuiteOSD, HDMI/audio and remote | in progress; HTPC-only automatic pre-VDR preparation, additive plugins, device groups and IRMP/eventlircd and conservative HDMI audio configuration and native Home startup request; physical runtime pending |
| OS.5 | Full released add-on bundle and supported first-run activation | in progress; existing Suite service integration and package diagnostics; runtime acceptance pending |
| OS.6 | Guided initial configuration and diagnostics | in progress; package-triggered first-boot baseline, shared setup and explicit TLS site configuration |
| OS.7 | VM install, upgrade, rerun and failure tests; real hardware acceptance | in progress; APT fixture install/remove/reinstall and repaired dev10-to-dev12 upgrade verified; both isolated QEMU boot profiles verified at a0518dd; real multimedia acceptance pending |
| OS.8 | Bootable ISO using the same provisioning and explicit disk selection | in progress; both standalone ISO builds and four BIOS/UEFI boots verified; combined media builds and four firmware/profile boots verified; full installer fixture passed in both profiles; interactive acceptance pending |
| OS.9 | Update/recovery, yaVDR-Ansible migration in both directions and supported release matrix | in progress; read-only inventory and scoped private configuration/SQLite backup and verified selective offline recovery/apply and read-only profile transition/APT planning and explicit metapackage transition implemented; live restore and ownership handover pending |
| OS.10 | First public release, documentation and reproducible evidence | planned |

Independent slices can proceed in parallel where dependencies allow. No production installation. No claim that a roadmap milestone is complete solely because it is documented. Avoid artificial gates; report actual evidence and unresolved issues.

Cross-cutting: yaVDR interoperability is part of OS.0/OS.1 layout and package decisions, OS.2 provisioning ownership, OS.7 migration testing and OS.9 supported migration/recovery. Do not defer compatibility design until after the ISO.
