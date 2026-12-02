# Daily source-package recipes for the VDR-Suite PPA

Maintainer decision, 2026-12-02: enable Launchpad daily builds for the existing plugin forks. First target is Resolute amd64 and the reference VDR 2.8.3 ABI. No new GitHub branches, PPA, installation on the productive host, or changes to the existing Suite core recipe's on-demand schedule.

The three .recipe files are **templates**, not already-created Launchpad recipes. Import the corresponding GitHub repository into the maintainer's Launchpad account. Use the actual imported Git repository URL from Launchpad in the second line if it differs from the proposed personal repository URL. Select the existing branch specified in the template. In Create packaging recipe set owner hotzenplotz5, archive ppa:hotzenplotz5/vdr-suite, series Resolute, Build daily checked. Inspect existing recipes before creating duplicates. Request the initial build explicitly and check publication before treating the binary as available.

| Package | GitHub repository | Branch | Current changelog baseline |
|---|---|---|---|
| vdr-plugin-image-next | hotzenplotz5/vdr-plugin-image-nex | fix/skindesigner-grid-20261125 | 0.7.0~rc1-1 |
| vdr-plugin-suiteosd | hotzenplotz5/vdr-plugin-suiteosd | main | 0.9.29~dev |
| vdr-plugin-web | hotzenplotz5/vdr-plugin-web | work/vdr-suite-hbbtv-runtime-v1 | 0.0.1+git20261126-b621852-1yavdr1+vdrsuite3 |

Version scheme: append +daily{time}+r{revno} to the source changelog version, preserving Debian epoch, upstream version and revision. UTC build time takes precedence over first-parent revision count. This supports a later build of the same revision and successive normal fast-forward development commits. The same source/version in the same time slot must not be reuploaded. A future changelog must not lower the base relative to published packages. Launchpad may append a distribution-specific suffix. Compare the actual result against the existing PPA and installed versions; a newer timestamp cannot compensate for a lower base version. For example image-next 0.7.0~rc1-1+daily202612022000+r123 is greater than 0.7.0~rc1-1, and a later daily timestamp is greater again; 0.7.0-1 is greater than both. SuiteOSD's native version remains without a Debian revision separator. Do not use the Git hash alone for ordering.

Launchpad checks for changed source daily, not on every GitHub push immediately. Use Request build(s) after the mirror is current for urgent updates. Launchpad daily builds are not gated on GitHub Actions; they are experimental PPA updates, not a stable release channel. No changes to the established VDR-Suite core source archive route in this work.

## MP3

Existing master has packaging/prepare-debian.py and a partial packaging/debian overlay, not a complete root debian/ directory. The helper pins the original yaVDR packaging tarball, exports an exact Git revision, applies FHS defaults, and produces a version already based on commit UTC seconds and SHA. Preserve this process and both mp3 and mplayer binaries. Before enabling Launchpad recipes, make the complete self-contained reviewed packaging available in the existing fork (including helpers, copyright and conffiles); a simple nest-part of the current overlay is insufficient. Verify against the same actual Resolute VDR ABI, rather than blindly accepting the current MP3 CI's 2.8.4 assumption. Do not fetch a mutable template during a Launchpad binary build.

## HbbTV

The web recipe uses the existing patched branch, not upstream master. CEF browser and remotetranscode already have packaging/rellla-fixes branches; the publication guide records unresolved upstream redistribution permission and CEF notices. Keep the full HbbTV target. Do not activate public daily recipes for these two until the source and bundled binary rights are established and CEF source/build limits are resolved. Existing source-package build instructions still apply.

## Verification

The separate Fork daily packaging preview workflow checks signed real APT sources, prints candidate policies for all required fork and Suite packages, exercises the recipe using the GitHub source URL in a disposable Resolute environment and attempts actual VDR 2.8.3 ABI binary builds for the three templates. It is not a publication workflow, requires no signing key or Launchpad write token, and does not change or block existing OS fixture CI. A failed source or ABI build is a result to fix, not a reason to fabricate package availability.

References: https://ubuntu.com/docs/launchpad/user/how-to/source-package-recipe/ and https://ubuntu.com/docs/launchpad/user/explanation/packaging/packaging/.
