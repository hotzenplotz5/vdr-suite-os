# Test and acceptance plan

No runtime tests have been executed in OS.0. Use disposable Ubuntu 26.04 amd64 VMs for installation and recovery; separately designated Intel HTPC (reference: UHD 770) for HDMI/DVB-C/IR. Never run on productive yaVDR.

| Test | Expected evidence |
|---|---|
| Signed source and APT simulation | resolved versions, origins, VDR ABI, no unexplained removal/conflict |
| Fresh server install | service health, Web UI and supported onboarding; no graphical stack requested by profile |
| Fresh HTPC install | native picture/sound and SuiteOSD on real hardware |
| Re-run provisioning | no unintended changes, preserved credentials and data |
| Upgrade and failure | package compatibility, classified failure, preserved configuration and recovery |
| Storage protection | separate pre-populated media disk remains byte/metadata intact; explicit system disk selection in ISO |
| DVB and remote | tuning, recording, channel switching, IR input and resource release |
| Streamdev absent | Web and supported TV live playback, repeated channel changes, parallel sessions, stop/disconnect; test HbbTV independently |
| Media Tools, Image Gallery, MP3 and later Music | actual playback/browse/import as applicable; no automatic jobs or fake activation |
| HbbTV | compatible package versions, actual menu and playback, return to SuiteOSD |
| ISO vs online | equivalent resulting profile, package origins, config and service topology |

Record exact commit, package versions, VM image/hardware, redacted logs and pass/fail/not-run. CI checks cannot substitute for physical TV/DVB tests.

## Interoperability acceptance

Use disposable VM snapshots and later designated hardware. Validate Suite OS -> classic yaVDR, classic yaVDR -> Suite OS, and a second round trip with one VDR instance. Verify channels, timers, recording paths and content, remote mappings, Suite addon config and database, package origins/ABI, ownership, output and input services, nginx route coexistence, and rollback after partial failure. Confirm all released supported Suite add-ons are installed in both profiles. No migration or runtime tests performed yet.

Development package build: CI builds four architecture-independent .deb files and inspects metadata and contents. It does not install their unresolved external dependencies. The status command is read-only. Package build success is not a complete appliance install or target Resolute acceptance.

Hardware inventory tests use synthetic sysfs/devfs/procfs fixtures for Gemini Lake Intel, DVB, HDMI, IRMP, missing hardware, headless and non-Intel detection. Packaged diagnostic commands are executed in CI; hardware facts from the runner are not physical HTPC validation.

Configuration fixtures test custom yaVDR recording paths, multiple conflicting observations, explicit runtime flags, missing configuration, existing media data/symlinks and idempotent directory creation in temporary directories. The extracted config command runs in read-only mode in CI. No write operation is run against the CI host or productive yaVDR.

Native TV configuration tests use simulated vdrctl output and commands, including image_next and static osdteletext, missing plugins, alternate output, failure and idempotence. The extracted command runs read-only in CI. Actual vdrctl package integration, device access and TV runtime remain untested.

Shared setup tests use simulated helper results to exercise profile selection, headless isolation, read-only inspection, operation ordering, missing plugins and partial failures. CI executes the extracted setup command for both profiles in inspection mode. No full dependency installation, host writes or real first boot are tested by these checks.

Suite integration fixtures cover installed vs absent packages, first-run delegation, existing identity, missing services/helper, failure and readback. The extracted diagnostic runs in CI without Suite runtime dependencies; actual onboarding and browser/add-on readiness require an isolated installed system.

First-boot fixtures cover profile inference, classic yaVDR preservation, additive media-only operation, failure, atomic report replacement and maintainer-script scheduling. CI inspects the actual packaged unit and validates maintainer shell syntax. No actual profile installation or systemd boot execution is claimed.

Web configuration fixtures exercise independent site creation, existing-site preservation, IPv6, invalid parameters, nginx validation/reload failures and rollback. The extracted diagnostic runs in CI. Fixtures do not prove actual nginx HTTPS transport or Suite browser login; those are separate runtime tests.

Native preparation tests cover group append/readback, additive TV mode, existing yaVDR and output preservation, non-Intel detection, retry after failure and completion marker. CI extracts the HTPC-only unit/drop-in and executes the diagnostic mode, not the privileged apply path. A real package install/boot and VDR device access remain unverified.

Remote fixtures use a real temporary Unix socket plus mocked package and service observations; cover existing LIRC settings, input plugins, conflicting services, classic yaVDR, headless profile, missing IRMP, absent socket, preserved key mappings and rerun. CI inspects the packaged unit and executes read-only mode; no real key event or service lifecycle acceptance.

AV fixtures test unique stable ALSA selection, multiple displays/PCMs/GPUs, invalid ELD, existing arguments, duplicate sections, preserved symlink and other sections, classic yaVDR, server and user removal. CI executes read-only diagnostics and inspects the packaged unit. No real playback or VPP test is claimed.

Home startup tests exercise the native profile selection, preservation of classic yaVDR, SVDRP response parsing, exact loopback native command, uncertain/rejected responses without repeated calls, and unit ordering. Real VDR menu dispatch and TV visibility require actual integration testing. CI extracts the unit and runs the read-only helper.

OS.7 adds an isolated APT fixture-install workflow: real built OS packages, empty explicitly versioned external multimedia dependency fixtures in an ephemeral local archive, Ubuntu 26.04 container, real APT/dpkg maintainer scripts, initial profile selection, unit links, installed first-boot command, data preservation, removal/purge/reinstall. No systemd PID 1 or real multimedia packages; not a VM boot test, upgrade test or runtime proof. See [fixture installation](fixture-install.md).

The fixture matrix additionally includes a real OS-package upgrade from the exact previous dev10 source to dev11, including preservation of a disabled first-boot unit. This is not a multimedia dependency upgrade test.

The first real APT fixture matrix (46827135428, 9681d77) failed at profile postinst, not during compilation: deb-systemd-helper could not read the instantiated first-boot unit. dev12 ships the missing concrete units and tests parity; the historical upgrade fixture explicitly repairs the older package if that known error occurs. Retest results must be verified before claiming success.

At 2003e161c5abe4505f12a53da209f7d8b5ac13d8, run 46828130248 built four dev12 packages and passed 93 unit tests. Run 46828130243 passed three fixture scenarios (HTPC fresh, server fresh, HTPC classic); upgrade failed after historical recovery because the fixture called deb-systemd-helper outside dpkg. Replace only the test's operator simulation with offline systemctl enable/disable. Retest pending.

Exact head 4e7eee75a76e64909e322e08e96a85a45e38efd0: Debian run 46829660248 passed 93 tests and four packages; APT fixture run 46829660296 passed all four scenarios, including historical repair and disabled instance preservation. New [VM boot fixtures](fixture-vm.md) exercise real systemd PID 1 on Ubuntu 26.04 with empty dependency packages and explicitly labelled service stand-ins; their results are pending.

OS.8 adds four installer-renderer tests and a separate development ISO remaster workflow, with signed Ubuntu source verification and config/media-manifest readback. No fixture dependency is included in release-oriented installer media. Real installer boot and storage-selection acceptance pending. See [installer ISO](installer-iso.md).

VM run 46831212252 at a0518dd01b329d1f699d8503680ae3c49f179737 passed both profiles with verified signed Ubuntu cloud image and real systemd ordering. At 107aba11e238b12413571e9af84f690f6691e8c8 Debian run 46831867665 passed 97 tests and four packages; APT run 46831867815 passed all four scenarios. Installer run 46831867970 failed when appending to the read-only extracted md5sum.txt. The remaster fix creates a separate writable manifest; retest pending.

At 2a830a1, installer run 46832459223 verified both remasters; Debian run 46832459095 passed 97 unit tests and four builds, APT run 46832458864 passed all four scenarios. Add four boot-harness unit tests and four QEMU installer-media smoke combinations (HTPC/server x BIOS/UEFI). Actual read-only ISO boot and language-selection screen required. The test stops before installation and does not establish schema consumption or real dependency installation. New results pending.

ISO boot run 46834849680 (f6177e7) failed after both BIOS guests visibly reached the Subiquity serial mode chooser, because the harness did not accept the serial mode. Replace file-only capture with a bidirectional QEMU UART, acknowledge the observed chooser exactly once, and retain the real language-selection requirement. Independent BIOS/UEFI matrix jobs prevent a BIOS failure from skipping UEFI. Three new regression tests. Retest pending.

At 04482f7, Debian run 46838412367 passed 104 tests and APT run 46838412536 passed all four scenarios. Installer run 46838412411 passed three of four firmware/profile combinations with the actual language-selection screen; HTPC UEFI failed at the pre-kernel GRUB prompt handshake. The harness now switches to serial-only output and retries only this pre-kernel handshake in fresh UEFI VMs, with bounded attempts and different initial delays. Four new regression tests, no change to installer media or acceptance. Retest pending.

At 468bdc0 all four standalone installer boots passed (46841842912), with bounded UEFI handshake retries; 108 unit tests and four packages passed (46841842900), four APT scenarios passed (46841842832). Combined media renderer, manifest update, GRUB syntax/readback validation and selected profile boot tests added. Five new unit tests; combined runtime evidence pending.

At 44a0786, APT run 46844199421 passed all four scenarios. Debian run 46844199044 and ISO run 46844199046 failed in the same three combined unit tests due to a Python module basename collision during unittest discovery. Load the actual boot harness via importlib from tools/test_installer_boot.py with a distinct module name, and assert its source path. No test removed or skipped. Retest pending.

At ec01340, all four combined ISO boot jobs passed (46845652736), 114 unit tests and four packages passed (46845652781), four APT scenarios passed (46845652627). Added a separate full Subiquity fixture install and installed-system boot with a writable secondary media disk and full-disk SHA256 comparison; three new unit tests. No production config changes; actual test results pending.

At 92ed963cf46b162701396dbbd233c0b349c7049a, Debian 46848006959 passed 117 tests and four packages, APT 46848006983 passed all four scenarios, ISO 46848006970 passed all four boots, and full installer fixture 46848006868 passed both profiles including boot from installed system and identical whole secondary disk hashes after installation and boot. OS.9 initial read-only migration inventory adds five tests covering ABI metadata, unknown state, symlinks, coexistence, custom configuration path and credential/content exclusion; no actual migration yet.

OS.9 adds scoped private backup with six-state metadata (present/missing/skipped/failed and explicit database status), symlink preservation and SQLite online snapshot integrity check. Five unit tests exercise scope/privacy, committed WAL data, existing destination, source overlap and explicit custom native config path. No production operation; restoration and actual handover pending.
