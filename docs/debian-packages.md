# Debian package foundation (OS.1 / OS.2)

Development version 0.1~dev1, UNRELEASED. The following is the target UX, **not an installation instruction for production**.

After adding the signed Ubuntu-compatible Seahawk resolute-main, Seahawk vdr-2.8.3 and Suite PPAs with normal Ubuntu tools, install the complete profile using apt install vdr-suite-os-htpc or apt install vdr-suite-os-server. No custom bootstrap script. ISO uses the same package composition.

- vdr-suite-os-common: shared dependencies including all currently declared Suite addons; EPG/artwork, recording marks, shutdown/wakeup candidates included for testing.
- vdr-suite-os-htpc: common plus vaapivideo, SuiteOSD, MP3, Image Next and the complete HbbTV runtime target.
- vdr-suite-os-server: common, no explicit TV output stack.
- vdr-suite-os-config: package-owned configuration resources and vdr-suite-os-status (read-only host/profile inventory). No service changes, device grabs, storage mutation or automatic activation yet.

The strict draft dependency list intentionally exposes missing components rather than silently installing a reduced appliance. APT availability, actual ABI and installation closure must still be verified. The maintainer explicitly requests full HbbTV publication; upstream redistribution permission for cefbrowser/remotetranscode still needs clarification (see launchpad-publication.md). Music addon binary name remains pending until upstream packaging exists. Alternative output and remote stack will be resolved in the hardware work; the current HTPC target is Intel vaapivideo.

Build in an isolated packaging environment with debhelper:
    dpkg-buildpackage -us -uc -b

This builds local .deb files without fetching or installing runtime dependencies. CI performs offline unit tests and inspects the actual package metadata and contents. Do not equate this with a working Resolute installation.

Future configuration work: detect existing VDR and data paths, configure fresh hosts idempotently, use native package configuration and bounded systemd/first-run actions rather than a nested apt invocation from postinst; preserve yaVDR interoperability. APT transaction alone must not trigger arbitrary destructive changes or automatic media jobs. No host configuration or migration implemented in this slice.

The config package now also installs vdr-suite-os-hardware, a read-only sysfs/devfs/procfs inventory with explicit HTPC/server suggestions. It recognizes Intel/AMD/NVIDIA PCI GPU families, DRM nodes and display connector status/modes, local DVB frontend nodes, IRMP USB IDs, Linux input events and ALSA cards/PCM. It does not configure or open devices, infer hardware functionality, or select a remote route automatically. See [hardware discovery](hardware-discovery.md).

Development 0.1~dev2 adds vdr-suite-os-configure, which reports path observations from native VDR conf.d and explicit running VDR path flags. An explicit --create-default-media option creates only absent /srv/audio, /srv/picture and /srv/video as the package-created vdr user, preserving all existing entries. This option is not called by dpkg or a service yet. No recording paths, service state or plugin configuration are modified. See [configuration foundation](configuration-foundation.md).

Development 0.1~dev3 adds Intel driver/diagnostic dependencies to the HTPC manifest and vdr-suite-os-tv for read-only inspection and explicit native plugin configuration. No automatic apply or restart yet; see [native TV output](native-tv-output.md).

Development 0.1~dev4 packages vdr-suite-os-setup. The shared command detects the installed profile package or accepts an explicit profile for inspection, combines status/hardware/path/TV reports, and explicitly runs existing media and HTPC plugin configuration steps with --apply. Server never invokes TV configuration. Partial failures are reported. Not yet invoked by APT or at boot; see [shared setup](shared-setup.md).
