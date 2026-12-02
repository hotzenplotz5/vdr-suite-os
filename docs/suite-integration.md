# OS.5 – Integrate existing Suite lifecycle

Source baseline: [VDR-Suite main a967ff4a60dfed771e0c730b340bb262a9a209fa](https://github.com/hotzenplotz5/vdr-suite/tree/a967ff4a60dfed771e0c730b340bb262a9a209fa). Read-only source review: debian/control, daemon and agent postinst/install manifests, systemd units, daemon defaults, nginx snippet, autostart manpage and Python implementation, distribution first-run documentation and addon metadata. Earlier installation documentation contains historical statements that daemon does not auto-start; current actual daemon postinst starts only on new installation and preserves upgrade policy. Agent postinst revisits the shared first-run if daemon already active. The daemon Wants first-run service and path unit; the oneshot calls the packaged --auto-first-run helper. Use these contracts, not an OS-owned enrollment implementation.

## Implemented

vdr-suite-os-suite reports dpkg status/version of core, bridge, agent, image and Media Tools, and the declared but not yet packaged Music candidate. It reads non-secret systemd LoadState/ActiveState/Result fields, presence of the packaged nginx snippet, and the existing helper --setup-status classification. It does not expose identity contents, raw helper output, configuration secrets, journal or database data. Package installation is not activation; local backend identity presence is not authenticated readback.

The shared setup includes this diagnostic for both profiles. Explicit --apply delegates via systemctl start vdr-suite-first-run.service when the unit and running VDR/daemon are present and the existing helper reports a setup/enrollment state. Existing identity is preserved, unavailable prerequisites defer; actual unit failure is reported, not rolled back. The normal daemon-owned first-run path remains authoritative. No Agent direct enable, forced daemon/VDR restart, second database, new privilege or enrollment rule. The existing helper owns all identity and channel readback decisions. A zero exit from the oneshot can be a deferred result; inspect Suite health in its existing UI. Nothing is automatically triggered by the OS metapackage yet.

## Remaining integration

- Existing first administrator flow in browser; no default password or automatic account creation.
- Existing nginx snippet is intended inside a configured server block, not active on installation by itself. Plan actual secure local browser route and preserve existing host configuration; no invented hostname, public exposure or blind overwrite. Loopback daemon port is not a substitute for configured public origin.
- Media Tools and Image Gallery are common package dependencies. Existing administrator activation and backend approval remain owned by Suite. No automatic media jobs. Music manifest identifies vdr-suite-addon-music but is scaffold metadata, not an actual runtime Debian package in this reviewed control file. Add to both profiles when packaged/released. No other add-on excluded.
- Recheck package ownership and install-time ABI/availability; test actual local onboarding and browser access in a disposable Resolute environment. No claim that diagnostics prove backend readiness or add-on activation. No changes to VDR-Suite source or production host.

Development 0.1~dev7 adds a separate nginx TLS site configurator using the original installed snippet, existing certificate/key and a literal listening address. See [web access](web-access.md). No credentials or proxy internals are changed.
