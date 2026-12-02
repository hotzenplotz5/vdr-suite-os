# OS.2 / OS.6 – Shared setup foundation

Development version 0.1~dev4. The eventual online installation and ISO should invoke the same package-managed setup, not separate implementations.

vdr-suite-os-setup combines status, hardware discovery, native VDR path inspection and (HTPC only) TV plugin configuration. It selects a unique installed profile package automatically, or accepts an explicit --profile htpc/server for inspection. It does not infer a fresh host from metapackage presence. When both profiles are installed, explicit selection avoids guessing; no package is purged.

Inspection is the default. On an explicitly designated test host with the selected profile installed, --apply invokes the existing bounded default-media creation followed by native TV plugin configuration for HTPC. Server never calls TV helpers. Existing media entries remain untouched, no recording path created, no explicit service restart, no automatic addon activation, no storage or account migration. The helper executables are located relative to the installed command, and their JSON results are retained. Missing plugin configuration and helper failures are reported before or during operations. Partial changes are reported, not rolled back or called full readiness. The status implemented-steps-completed refers only to the currently implemented operations.

## APT lifecycle still to implement

Do not invoke disruptive host configuration in dpkg postinst merely because package dependencies are now present: existing yaVDR and fresh hosts can both have VDR installed by the time the metapackage is configured. Next implement a package-managed first-run lifecycle with explicit profile ownership and actual fresh/install vs migration evidence, bounded service setup, and safe retries. No nested package manager calls. Preserve native service configuration and existing Suite enrollment and authorization. Determine actual daemon/agent installation and activation contracts before implementing those steps. The first boot, active skin/Home, audio, remote, HbbTV and complete addon readiness are not established by this command.

The command and tests are a concrete orchestration layer for later automatic installation; no maintainer script or boot service currently calls it. Test in disposable VMs only, not the productive system.

Development 0.1~dev5 adds Suite package/unit diagnostics to both profiles and delegates the final explicit setup step to the existing Suite first-run service when applicable. It never directly enables an unenrolled Agent, creates credentials or modifies addon intent. A successful unit invocation is not readiness. See [Suite integration](suite-integration.md). The OS APT lifecycle itself remains pending.

Development 0.1~dev6 adds profile postinst/postrm hooks and vdr-suite-os-first-boot@.service. Initial profile install enables the corresponding instance for the next boot. It does not start during the dpkg transaction. The boot command automatically inspects and creates only missing standard media directories when no classic yaVDR marker exists; on classic yaVDR it inspects only. Native output ownership is not inferred, no explicit TV apply or service restart occurs. The report is saved privately under /var/lib/vdr-suite-os. This supersedes the earlier statement that no boot service calls setup. See [first boot](first-boot.md).
