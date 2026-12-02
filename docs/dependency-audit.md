# Dependency audit – initial source evidence

Date: 2026-12-02. Source snapshot: VDR-Suite main [d07bf9a514f0a8c34a80d50e7fa4b5059cca665e](https://github.com/hotzenplotz5/vdr-suite/tree/d07bf9a514f0a8c34a80d50e7fa4b5059cca665e). Source declaration is not proof of published packages or runtime acceptance.

| Component | Evidence/status | Intended profile |
|---|---|---|
| vdr-suite-daemon (bundles web app) | declared in debian/control | both |
| vdr-suite-backend-agent | declared; supported local enrollment to verify | both |
| vdr-plugin-suitebridge | declared; VDR ABI dependency | both |
| vdr-suite-addon-media-tools | declared; ffmpeg and vdr; inactive until configured | both |
| vdr-suite-addon-image | declared; daemon version dependency; ffmpeg recommended; inactive until configured | both |
| vdr-plugin-suiteosd | repository exists; package and ABI to verify | HTPC |
| vdr-plugin-mp3 | own repository exists; package/name, native integration and licensing to verify | HTPC |
| vdr-plugin-image | upstream/fork source and package selection unresolved; do not confuse native plugin with Image Gallery addon | HTPC candidate |
| Music addon | addons/music exists in Suite source tree; no binary package declared in audited root debian/control | planned, both |
| vdr, output plugin (softhddevice candidate) | Seahawk PPA candidates; actual resolute versions/origins/ABI unresolved | VDR both; output HTPC |
| epgsearch, tvscraper, osdteletext, restfulapi | candidate plugin dependencies; map actual Suite features and native replacements before making mandatory | feature-specific |
| streamdev-server | optional candidate only; native Live provider source evidence below | as needed |
| vdr-plugin-web, cefbrowser, remotetranscode | HbbTV documented; compatible package trio and distribution publication pending | HTPC candidate; server only if needed |
| FFmpeg, hardware drivers, web proxy (nginx candidate), IR utilities | Ubuntu candidates; precise dependency and service topology to verify | as needed |

## Streamdev

[BackendAgentLiveProviderRuntime.cpp](https://github.com/hotzenplotz5/vdr-suite/blob/d07bf9a514f0a8c34a80d50e7fa4b5059cca665e/core/agent/src/BackendAgentLiveProviderRuntime.cpp) explicitly discovers SuiteBridge and requires providerId suitebridge:local and providerKind suitebridge. [Device Live-TV API](https://github.com/hotzenplotz5/vdr-suite/blob/d07bf9a514f0a8c34a80d50e7fa4b5059cca665e/api/device-live-tv-playback.md) uses this runtime and Media Gateway; no separate Streamdev proxy. SuiteBridge native live-source headers exist. This is stronger evidence than architectural intention: a native path is implemented. It does NOT prove all legacy web, HbbTV or alternative live paths work without Streamdev. Run native + legacy playback/channel-switch/concurrency/disconnect acceptance on a test VDR with Streamdev absent before excluding it from a released default.

## Distribution availability

Candidate sources: ppa:seahawk1986-hotmail/vdr-2.8.3 and ppa:hotzenplotz5/vdr-suite. Launchpad package listing could not be retrieved in this audit (robots/access restriction). Neither availability nor signing fingerprint nor complete ABI closure verified. In an isolated resolute amd64 environment inspect signed InRelease, apt-cache policy, apt-cache show and apt-get -s install for each profile; capture origin, version, dependencies, recommends and conflicts. Keep package names tentative until confirmed. Do not silently substitute upstream or unrelated builds.

[HbbTV installation](https://github.com/hotzenplotz5/vdr-suite/blob/d07bf9a514f0a8c34a80d50e7fa4b5059cca665e/docs/hbbtv-installation.md) explicitly states no public PPA publication yet for the two new runtime packages. Do not bypass that distribution decision. Verify compatible releases and redistribution conditions before including in ISO.

Source audit also checked own suiteosd, mp3, web, cefbrowser and remotetranscode repositories; hotzenplotz5/vdr-plugin-image was not accessible under that name (404). Check actual upstream repository/branch and package source. No source was copied.

## Follow-up

Audit runtime call sites, all nested packaging manifests, exact output/IR/display stack, existing yaVDR roles and their licenses, archive signing keys, Suite first-run enrollment/configuration contracts, package publication and actual dependency closure. Keep profile inventory synchronized with evidence, not wishlists.

## Updated compatibility evidence (2026-12-02)

yaVDR-Ansible devel group_vars/all at 7abb08a4937fc1a2cb08dd6c7f7de2a223132d9e declares ppa:seahawk1986-hotmail/resolute-main and ppa:seahawk1986-hotmail/vdr-2.8.1, whereas our candidate VDR line is 2.8.3. Reconcile this explicitly via host_vars and APT policy before migration; neither source declaration proves publication or ABI. The maintainer reports vaapivideo + SuiteOSD working locally; select as first Intel HTPC target, still resolve packages. All released supported Suite addons are default in both profiles. See [interoperability](yavdr-compatibility.md).

## Reproducible APT evidence (OS.1)

Launchpad web/API and direct PPA archive URL access was retried on 2026-12-02 and remained unavailable from the research environment. A read-only package resolution probe and VM procedure now exist: [package resolution](package-resolution.md). Actual signed archive and ABI evidence remains outstanding. Do not mistake source declarations or simulated install success for physical hardware acceptance.

## Reference system update (2026-12-02)

Maintainer-provided dpkg, vdrctl and APT policy output confirms VDR 2.8.3-0yavdr0~resolute, vaapivideo 1.10.1-0yavdr0~resolute and SuiteOSD 0.9.29~dev installed; both output and SuiteOSD enabled, softhddevice disabled. Cached APT indexes show both intended Seahawk PPAs for resolute amd64. Suite PPA absent in supplied policy; verify actual publication separately. Package-specific origin and signed fresh indexes remain unverified. See [reference profile audit](reference-package-audit.md) for pruning and the resolved image fork name. This supersedes the earlier unresolved image repository name; not the unresolved exact build provenance.
