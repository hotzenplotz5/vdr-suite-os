# Daily source-package recipes for the VDR-Suite PPA

Maintainer decision, 2026-12-03: all own VDR-Suite packages, plugins, and released addons belong in the existing ppa:hotzenplotz5/vdr-suite-daily archive, with changed-source daily builds. Keep the existing vdr-suite archive separate. First target is Resolute amd64 and the reference VDR 2.8.4 ABI. No new GitHub branches or installation on the productive host. This supersedes the earlier fork-only/on-demand policy for the daily archive.

The three .recipe files are **templates**, not already-created Launchpad recipes. Import the corresponding GitHub repository into the maintainer's Launchpad account. Web's exact Launchpad repository URL lp:~hotzenplotz5/vdr-suite/+git/vdr-plugin-web was supplied by the maintainer; the remaining URLs are proposed import destinations under the same VDR-Suite project, not verified existing imports. For each missing import use Code > Import Git repository, owner hotzenplotz5, project vdr-suite, repository name as in the template, source GitHub URL https://github.com/hotzenplotz5/<repository>.git. Wait for successful import and verify the selected branch. Select the existing branch specified in the template. In Create packaging recipe set owner hotzenplotz5, archive ppa:hotzenplotz5/vdr-suite-daily, series Resolute, Build daily checked. Inspect existing recipes before creating duplicates. Request the initial build explicitly and check publication before treating the binary as available.

| Package | GitHub repository | Branch | Current changelog baseline |
|---|---|---|---|
| vdr-plugin-image-next | hotzenplotz5/vdr-plugin-image-nex | master | 0.7.0~rc1-1 |
| vdr-plugin-suiteosd | hotzenplotz5/vdr-plugin-suiteosd | main | 0.9.29~dev |
| vdr-plugin-web | hotzenplotz5/vdr-plugin-web | work/vdr-suite-hbbtv-runtime-v1 | 0.0.1+git20261204-160-4c530c7-1yavdr1+vdrsuite5 |

Version scheme: append +daily3+{time}+r{revno}+g{git-commit} to the source changelog version, preserving Debian epoch, upstream version and revision. UTC build time takes precedence over first-parent revision count. This supports a later build of the same revision and successive normal fast-forward development commits. The same source/version in the same time slot must not be reuploaded. A future changelog must not lower the base relative to published packages. Launchpad may append a distribution-specific suffix. Compare the actual result against the existing PPA and installed versions; a newer timestamp cannot compensate for a lower base version. For example image-next 0.7.0~rc1-1+daily3+202612022000+r123+gabcdef0 is greater than 0.7.0~rc1-1, and a later daily timestamp is greater again; 0.7.0-1 is greater than both. SuiteOSD's native version remains without a Debian revision separator. Do not use the Git hash alone for ordering.

Launchpad checks for changed source daily, not on every GitHub push immediately. Use Request build(s) after the mirror is current for urgent updates. Launchpad daily builds are not gated on GitHub Actions; they are experimental PPA updates, not a stable release channel. The existing main archive is not modified. The Suite core daily recipe must resolve the known git archive commit marker issue before it can reliably build from Launchpad exports.

## Suite core and OS

The existing Suite core source produces daemon, backend agent, suitebridge, media-tools and image addon together. Do not create individual recipes for those binary packages. Music addon joins when declared by debian/control. Core Launchpad recipes previously failed on missing actual commit identity in the exported source; use its established signed source route until the recipe export problem is solved. Do not fake the commit marker. OS main produces all four OS packages in one recipe, after real dependency closure. Keep all packages in the daily target archive; no new archive is needed.

## MP3

Existing master has packaging/prepare-debian.py and a partial packaging/debian overlay, not a complete root debian/ directory. The helper pins the original yaVDR packaging tarball, exports an exact Git revision, applies FHS defaults, and produces a version already based on commit UTC seconds and SHA. Preserve this process and both mp3 and mplayer binaries. Before enabling Launchpad recipes, make the complete self-contained reviewed packaging available in the existing fork (including helpers, copyright and conffiles); a simple nest-part of the current overlay is insufficient. Verify against the same actual Resolute VDR ABI, rather than blindly accepting the current MP3 CI's 2.8.4 assumption. Do not fetch a mutable template during a Launchpad binary build.

## HbbTV

The web recipe uses the existing patched branch, not upstream master. CEF browser and remotetranscode already have packaging/rellla-fixes branches; the publication guide records unresolved upstream redistribution permission and CEF notices. Keep the full HbbTV target. Do not activate public daily recipes for these two until the source and bundled binary rights are established and CEF source/build limits are resolved. Existing source-package build instructions still apply.

## Verification

The separate Fork daily packaging preview workflow checks signed real APT sources, prints candidate policies for all required fork and Suite packages, exercises the recipe using the GitHub source URL in a disposable Resolute environment and attempts actual VDR 2.8.4 ABI binary builds for the three templates and the existing MP3/MPlayer recipe scheme. It is not a publication workflow, requires no signing key or Launchpad write token, and does not change or block existing OS fixture CI. A failed source or ABI build is a result to fix, not a reason to fabricate package availability.

References: https://ubuntu.com/docs/launchpad/user/how-to/source-package-recipe/ and https://ubuntu.com/docs/launchpad/user/explanation/packaging/packaging/.

2026-12-03: Image Next master now contains the complete 0.7.0-rc1 modernization (fast-forward ab2af716; CI 3/3); master push CI enabled in bd5de606. Use master for the daily recipe, not the historical feature branch. Physical-device stable-release acceptance remains pending.

2026-12-07: signed audit run 47873277183 verified the 2.8.4 source and server inventory simulation; current MP3/MPlayer, Image Next and Suitebridge publications already use that ABI. MP3 root packaging and daily publication now exist, superseding the earlier MP3 section; do not duplicate the recipe. HTPC dependencies and corrected web publication remain pending.
