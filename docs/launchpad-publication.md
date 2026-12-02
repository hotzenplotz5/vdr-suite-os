# Launchpad publication plan

2026-12-02 — maintainers' direction: distribute the complete VDR-Suite OS bundle as APT packages. Publication status is not independently verified; no upload or build was triggered in this change.

Target archive: ppa:hotzenplotz5/vdr-suite; first release series resolute, amd64, VDR 2.8.3 ABI. Use Seahawk's resolute-main and vdr-2.8.3 archives for existing compatible packages; verify build-dependency resolution in Launchpad as well as install-time APT resolution. Do not copy or republish packages unnecessarily.

| Binary package / group | Source repository | Evidence and publication work |
|---|---|---|
| vdr-suite-daemon, vdr-suite-backend-agent, vdr-plugin-suitebridge | hotzenplotz5/vdr-suite | root debian/control declares them; check existing builds/publication and ABI |
| vdr-suite-addon-media-tools, vdr-suite-addon-image | hotzenplotz5/vdr-suite | declared; check published versions and complete installation set |
| Music addon | hotzenplotz5/vdr-suite | modules/music/addon.json declares vdr-suite-addon-music (scaffold); absent from root debian/control at a967ff4; finalize runtime packaging before adding dependency |
| vdr-plugin-suiteosd | hotzenplotz5/vdr-plugin-suiteosd | installed 0.9.29~dev; select tested release and verify publication |
| vdr-plugin-mp3 | hotzenplotz5/vdr-plugin-mp3 | installed 0.10.5+git20261201172629.622e53b0a2b2-1~resolute1; verify existing archive build and origin before reupload |
| vdr-plugin-image-next | hotzenplotz5/vdr-plugin-image-nex | installed 0.7.0~rc1-1; retain fork, identify exact tested packaging branch and publishable source |
| vdr-plugin-web | hotzenplotz5/vdr-plugin-web | installed patched 0.0.1+git20261126-b621852-1yavdr1+vdrsuite2; coordinate compatible HbbTV set |
| cefbrowser, remotetranscode | respective hotzenplotz5 forks | locally built and installed; public PPA publication previously deferred pending upstream feedback; respect this decision until maintainer explicitly revises it; verify CEF redistribution notices and build resources |
| patched osdteletext / restfulapi | existing upstream or fork as appropriate | audit which patches are required and whether already shipped by Seahawk; no redundant package by default |
| vdr-suite-os-common, vdr-suite-os-htpc, vdr-suite-os-server, vdr-suite-os-config | hotzenplotz5/vdr-suite-os | UNRELEASED draft manifests; dependency closure and configuration pending |

## Workflow

1. Query existing Launchpad publications and builds for target series, or capture package-specific APT policy on the reference host/test VM. A locally installed .deb does not prove PPA availability; cached indexes do not prove current publication.
2. Select exact source ref and version for each missing package, review relevant repository rules, packaging and upstream licensing. Preserve original names, ABI dependency substvars and maintainer attribution.
3. Build source packages with the correct target distribution and unique versions, using the existing authorized publishing workflow. Check Launchpad build dependencies (including Seahawk archives), actual build logs and resulting binaries. Do not upload duplicates or distribute local binaries as a substitute for source publication.
4. Verify signed archive metadata and candidate origins; simulate both profiles in a clean Resolute environment and test installed features. Include every released supported Suite addon in both profiles; no silent omission for unavailable packages.
5. Publish the OS metapackages only once their dependency lists reflect the resolved package set. Installer and ISO use the same APT-managed set.

Track package state as unknown / source ready / uploaded / building / published / installation verified, with links and exact versions as evidence. Current table is a work inventory, not a claim that packages are absent or a permission to publish HbbTV against the earlier decision. No Kodi or VNSI default. No changes to productive yaVDR.
