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
| cefbrowser, remotetranscode | respective hotzenplotz5 forks | locally built and installed; maintainer now explicitly requests publication of full HbbTV environment; public redistribution remains pending upstream license clarification and CEF notices; verify build resources |
| patched osdteletext / restfulapi | existing upstream or fork as appropriate | audit which patches are required and whether already shipped by Seahawk; no redundant package by default |
| vdr-suite-os-common, vdr-suite-os-htpc, vdr-suite-os-server, vdr-suite-os-config | hotzenplotz5/vdr-suite-os | UNRELEASED draft manifests; dependency closure and configuration pending |

## Workflow

1. Query existing Launchpad publications and builds for target series, or capture package-specific APT policy on the reference host/test VM. A locally installed .deb does not prove PPA availability; cached indexes do not prove current publication.
2. Select exact source ref and version for each missing package, review relevant repository rules, packaging and upstream licensing. Preserve original names, ABI dependency substvars and maintainer attribution.
3. Build source packages with the correct target distribution and unique versions, using the existing authorized publishing workflow. Check Launchpad build dependencies (including Seahawk archives), actual build logs and resulting binaries. Do not upload duplicates or distribute local binaries as a substitute for source publication.
4. Verify signed archive metadata and candidate origins; simulate both profiles in a clean Resolute environment and test installed features. Include every released supported Suite addon in both profiles; no silent omission for unavailable packages.
5. Publish the OS metapackages only once their dependency lists reflect the resolved package set. Installer and ISO use the same APT-managed set.

Track package state as unknown / source ready / uploaded / building / published / installation verified, with links and exact versions as evidence. Current table is a work inventory, not a claim that packages are absent. The maintainer explicitly includes MP3, Image Next and the complete HbbTV stack in the publication objective; this does not establish third-party redistribution rights. No Kodi or VNSI default. No changes to productive yaVDR.


## Priority publication workstream (2026-12-02)

Publish all missing own plugins and addons before the complete OS release; in particular MP3, Image Next and all three HbbTV components. This is part of OS.1, alongside OS configuration work, not a deferred ISO task. Preserve the existing forks and the full HTPC dependency list.

Latest checked GitHub source snapshots (candidate refs, not proven installed versions or selected releases):

| Component | Ref | Finding |
|---|---|---|
| MP3 | [master 9e84f05](https://github.com/hotzenplotz5/vdr-plugin-mp3/tree/9e84f05a35a3fad755007648c66959285196fd18) | Existing Ubuntu source-package staging and rebuild/install CI; Seahawk workflow explicitly expects VDR 2.8.4, whereas OS draft targets 2.8.3. Resolve coherent ABI across all plugins before selecting the publication build. |
| Image Next | [master 9da2b4a](https://github.com/hotzenplotz5/vdr-plugin-image-nex/tree/9da2b4a72005ed6b1c75b215979d7b25b310f392) | Existing debian/control still depends on libskindesignerapi-dev and cdbs. Reconcile previously tested modernization revision and packaging; do not assume master is the tested runtime. Retain the fork. |
| HbbTV VDR plugin | [work/vdr-suite-hbbtv-runtime-v1 479a6c7](https://github.com/hotzenplotz5/vdr-plugin-web/tree/479a6c7971235d5566c9009237f0bb74dccfc2fa) | Debian source package declares VDR ABI dependencies. Verify against tested compatible runtime set and signed archive. |
| CEF browser | [packaging/rellla-fixes faa6396](https://github.com/hotzenplotz5/cefbrowser/tree/faa6396331fd68e88cc7b5cb6ecd4c370d5473ac) | Debian packaging exists; depends on vdr-plugin-web; bundles CEF 126. Review redistribution rights, notices, provenance and Launchpad source/build size constraints. |
| Remote transcoder | [packaging/rellla-fixes 73f75bb](https://github.com/hotzenplotz5/remotetranscode/tree/73f75bb79e5e9d8f58fa30c0285a7923251b6294) | Debian packaging exists; depends on ffmpeg, vdr-plugin-web and cefbrowser. Verify same Thrift/socket contract and redistribution rights. |
| SuiteOSD | [main 3bf8e03](https://github.com/hotzenplotz5/vdr-plugin-suiteosd/tree/3bf8e03132593622174e0c403a7f784e6f92e889) | Debian packaging exists; publication not verified, select tested ABI-compatible release. |

HbbTV source and runtime must be coherent. The reviewed [Suite HbbTV installation guide at a967ff4](https://github.com/hotzenplotz5/vdr-suite/blob/a967ff4a60dfed771e0c730b340bb262a9a209fa/docs/hbbtv-installation.md) explicitly records that the original cefbrowser and remotetranscode projects lack an unambiguous project-wide redistribution license. Clarify the permission before public source or binary uploads; a maintainer decision to include the feature cannot grant upstream rights. Do not silently drop HbbTV. Prepare compatible source packages using existing packaging branches; after rights are established, publish web, cefbrowser, remotetranscode in dependency order and verify the actual published versions. No license changes to upstream or invented licensing.

Launchpad package page, API archive and Resolute binary index were retried on 2026-12-02; none was accessible from the current web environment. No claim of missing or published packages from that failure. No upload performed. Verify existing archive publications before new uploads, using the authorized existing publishing workflow and actual source/binary build logs. Do not switch OS to 2.8.4 just to satisfy the MP3 workflow until the entire package set has been checked.

## Daily fork builds — maintainer decision 2026-12-02

Use automatic changed-source daily builds in the existing PPA for the fork packages; request immediate builds when needed. This changes the earlier publication workstream for the forks, not the existing VDR-Suite core recipe schedule. See [recipe templates and versioning](../packaging/launchpad/README.md). Initial templates cover Image Next, SuiteOSD and web. MP3 requires complete recipe-compatible packaging, CEF and remote still require redistribution clarification. New preview CI checks real signed APT policy and attempts actual source/binary builds; it neither uploads nor creates Launchpad recipes. Launchpad web/API and authenticated browser access were unavailable in this session. Recipe import, activation, real build and publication have not been performed.

## Current target superseding earlier archive references (2026-12-03)

Maintainer selects existing ppa:hotzenplotz5/vdr-suite-daily for all own packages and automatic changed-source daily builds, including core and OS. Preserve separate ppa:hotzenplotz5/vdr-suite. Maintainer supplied actual web import URL lp:~hotzenplotz5/vdr-suite/+git/vdr-plugin-web and reports edited recipe saved; remaining recipe imports are not verified. All recipes target Resolute, daily archive and changelog-based version +daily3+{time}+r{revno}+g{git-commit}. Configure both Seahawk PPA build dependencies. Current core recipe export still needs real SHA provenance, MP3 requires full packaging, CEF/remote need self-contained source and redistribution rights. Preview run 46954679947 reached signed VDR candidate 2.8.3-0yavdr0~resolute; image/web failed on missing pristine-tar and SuiteOSD on unmet source-build dependencies. Correct preview setup and test against daily archive. No actual Launchpad publication or automatic recipe activation by this commit.

Image Next: maintainer approved fast-forward of master to ab2af716995fdbd862769403c7b239aecef136e4 (three CI jobs successful), then CI push trigger for master added at bd5de6063334824505cf15710fb3b9c720b3f5e0. Daily recipe now follows master. No Launchpad build or publication verified by this change.

## Recovery of packaging work (2026-12-07)

The 2026-12-03 preview run [47065779326](https://github.com/hotzenplotz5/vdr-suite-os/actions/runs/47065779326) passed the Image Next and SuiteOSD source/binary preview jobs. The web job reached the `git-build-recipe` fallback from quilt to native source format, but failed because the `quilt` executable was absent. Commit [7b51fc3](https://github.com/hotzenplotz5/vdr-suite-os/commit/7b51fc39df17d6018b8962bdd2f7402279f18132) installs that build-environment dependency; [47857385398](https://github.com/hotzenplotz5/vdr-suite-os/actions/runs/47857385398) is the corresponding retest, not yet complete at documentation time. The existing 2.8.3 reference is intentionally unchanged for this isolated repair.

MP3 master now has root `debian/control`, `debian/rules`, `debian/copyright`, `debian/changelog` (0.10.5+snapshot) and native source format; both MP3 and MPlayer binary packages are declared. The earlier missing-root-packaging description is obsolete. Native source format was checked at [abcb481](https://github.com/hotzenplotz5/vdr-plugin-mp3/tree/abcb481af20d4c488c8663f84558c5fab0fe5919); the standalone baseline workflow [47520574511](https://github.com/hotzenplotz5/vdr-plugin-mp3/actions/runs/47520574511) passed, but that is not proof of daily recipe publication or full package closure. Next verify actual recipe output, both binaries and their VDR ABI against the selected reference family. Suite core's current main debian/control still does not declare the Music addon binary.

The maintainer's reported reference system has moved to VDR 2.8.4. Resolve the matching signed APT sources and full profile dependency closure in isolation before changing the OS package-source contract. Launchpad archive, API and index requests were inaccessible during this check; the actual current archive publication and the relationship between the documented daily PPA and the separately mentioned vdr-saber archive remain unverified. Keep the existing documented publication target unchanged until resolved. No Launchpad writes, production deployment, or new branch.

### Verified preview and signed APT evidence (2026-12-07)

[Run 47857385398](https://github.com/hotzenplotz5/vdr-suite-os/actions/runs/47857385398) completed all three source and binary preview jobs successfully at OS commit 7b51fc3. Signed Resolute APT selected `vdr-dev=2.8.3-0yavdr0~resolute`; all three generated plugin binaries declare `vdr-abi-2.8.3-0yavdr`. The exact generated source versions were Image Next `0.7.0~rc1-1+daily3+202612071545+r383+g920af81`, SuiteOSD `0.9.29~dev+daily3+202612071546+r315+g6f8f39b`, and web `0.0.1+git20261126-b621852-1yavdr1+vdrsuite4+daily3+202612071544+r160+g4c530c7`. These are preview builds, not uploads.

The same run's refreshed signed APT indexes show published binaries in `ppa:hotzenplotz5/vdr-suite-daily`: Image Next `0.7.0~rc1-1+daily3+202612050943+r383+g920af81~ubuntu26.04.1`, MP3 `0.10.5+snapshot+daily3+202612051446+r429+gabcb481~ubuntu26.04.1`, the web fork `0.0.1+git20261126-b621852-1yavdr1+vdrsuite4+daily3+202612050526+r160+g4c530c7~ubuntu26.04.1`, and the five existing Suite core binaries at `0.14.1-1~exp2~daily2+202612062202+r3714+gfc6d44950~ubuntu26.04.1`. MP3 already has a published daily version; do not create a duplicate Launchpad recipe. Its actual dependency metadata and MPlayer binary still need checking. The web fork is published but APT prefers Seahawk's `0.0.1+git20261130-199-9793ee3-0yavdr0~resolute` at equal priority because its upstream version is newer. A daily suffix cannot fix that ordering. Review the fork baseline and upstream changes before adjusting its source version or selecting an explicit development package origin. No global pinning, version epoch, or forced downgrade introduced. SuiteOSD, CEF, remote and Music did not appear in the printed policy entries; this is not complete independent archive verification. Full profile closure and VDR 2.8.4 remain open.

### Version ordering repair and expanded resolution audit (2026-12-07)

The existing web integration branch `work/vdr-suite-hbbtv-runtime-v1` now has packaging-only commit [9021dcf](https://github.com/hotzenplotz5/vdr-plugin-web/commit/9021dcf0194b6655c18deac85ef00f9be50256be). Its new changelog baseline `0.0.1+git20261204-160-4c530c7-1yavdr1+vdrsuite5` describes the actual 2026-12-04 Suite fork snapshot (not a claimed upstream merge); local `dpkg --compare-versions` confirmed it is greater than both observed Seahawk and previously published Suite builds. The existing daily recipe may append its normal suffix. No epoch, global APT pin, change to runtime code or new Launchpad recipe. Actual publication and candidate selection still require verification.

OS commit [f041d20](https://github.com/hotzenplotz5/vdr-suite-os/commit/f041d201fcf9573e4e84278b5a503e997936989a) expands the existing non-release packaging preview to build the already-published MP3 recipe scheme locally and inspect both MP3 and MPlayer binary ABI dependencies. It also runs separate read-only full-profile APT resolution audits in disposable Resolute containers: the established 2.8.3 sources and candidate `seahawk1986-hotmail/vdr-2.8.4` source, never both VDR archives in the same container. The latter source's Resolute publication is not yet verified; direct Launchpad access failed. Both audits record actual signed-index refresh, VDR and vdr-dev candidates, per-package policy and dependency metadata, missing packages and solver exit status; an audit job completing is not a passing install simulation. It also checks published MPlayer, Music and OS metapackages. No change to production or installer source defaults, no new mandatory CI gate, no duplicate daily recipe, and no new publication claimed. Retest pending.
