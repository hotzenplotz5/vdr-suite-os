# OS.1 – package resolution foundation

Status: initial read-only tooling. No metapackage or installer published. Source declarations are not package publication evidence.

## Source selection

For a fresh disposable Ubuntu 26.04 amd64 VM, the proposed APT source set is Ubuntu's existing signed archives plus:
- ppa:seahawk1986-hotmail/resolute-main (yaVDR base)
- ppa:seahawk1986-hotmail/vdr-2.8.4 (verified development ABI family)
- ppa:hotzenplotz5/vdr-suite-daily (Suite development archive)

Verify each archive and its signing identity before adding it. Use distribution-supported per-repository key handling, never apt-key or trusted=yes. The 2.8.1 source in upstream yaVDR-Ansible defaults is a distinct alternative to evaluate in a separate VM, not an additional VDR source to enable alongside 2.8.4. Never change origins or downgrade VDR silently.

For now source preparation is manual in the disposable VM. Once the archive metadata is available and reviewed, implement the shared Ansible repository role and metapackages from the resolved inventory, with an explicit ABI family. Do not run these operations on the productive yaVDR.

## Read-only probe

After preparing signed sources and refreshing indexes in the disposable VM:

```sh
python3 tools/audit_packages.py --profile htpc > htpc-audit.json
python3 tools/audit_packages.py --profile server > server-audit.json
python3 tools/audit_packages.py --profile htpc --output-plugin vdr-plugin-softhddevice > htpc-alternative-audit.json
python3 tools/audit_packages.py --profile htpc --streamdev > htpc-streamdev-audit.json
```

The probe records OS release, dpkg architecture, configured APT policy, each package's candidate and origin policy, candidate metadata and combined apt-get simulation. It runs with the caller's permissions; no sudo, no APT update, no installation, no file mutation except shell redirection explicitly selected by the operator. It checks the complete intended profile including presently unresolved package candidates and reports missing packages instead of silently dropping them. Exactly one primary output candidate is selected. Streamdev is optional; the alternative simulation permits comparing the dependency closure. A successful simulation may still select unwanted removals or origins: inspect the output, including VDR and plugin ABI dependencies and all package changes. Review output for private repository URLs or host details before sharing.

Candidate metadata and simulation describe the existing cached APT indexes, not a guarantee of freshly published packages. Capture the signed index refresh result separately. Use the actual VM release/architecture in evidence; do not treat output from a different target as Resolute acceptance.

Native output/remote choice, HbbTV publication, Music addon package, Image plugin origin and addon activation remain separate checks. Music is still a tracked unresolved feature, not an invented binary package name. Both profiles include all released supported Suite add-ons.

## Tests

`python3 -m unittest discover -s tests -v` checks profile composition, output choice, optional Streamdev and candidate parsing using synthetic data; it does not install packages. The optional GitHub Actions workflow runs only these offline unit tests and is not an installation or branch protection gate.

## Next implementation

Use actual audit output to establish package origins, package versions, ABI closure and dependency classification. Define metapackages from confirmed requirements rather than assuming every candidate is mandatory. The shared provisioning layer will use the same inventory for ISO and online installation, and retain separate configuration ownership to support yaVDR migration.

Reference package inventory now confirms the two Seahawk source indexes and installed VDR 2.8.3 on the maintainer's system. Use vdr-plugin-image-next (not vdr-plugin-image) for native image. Do not copy all manually installed packages: the reference includes development tools and legacy yaVDR components. See [reference package audit](reference-package-audit.md). Kodi is not a default package.

Own packages must be published as coherent Resolute/VDR ABI builds before offering a complete installation. See [Launchpad publication plan](launchpad-publication.md). Do not build plugins on end-user systems as an implicit fallback for absent packages.

Draft Debian manifests now exist (UNRELEASED). The inventory and manifest are checked against one another by offline tests; they deliberately retain the full HTPC target including not-yet-published HbbTV packages. This is not a resolved or publicly installable package set. The normal Ubuntu add-apt-repository mechanism replaces the proposed custom bootstrap. See [Debian packages](debian-packages.md).

Publication of MP3, Image Next and the complete HbbTV stack is a priority OS.1 task. Current MP3 CI expects VDR 2.8.4, while this draft uses the 2.8.3 reference; select one verified ABI family across the stack. See launchpad-publication.md. No silent reduction of HTPC features.

The separate development archive selected 2026-12-03 is ppa:hotzenplotz5/vdr-suite-daily. For daily-profile tests use that archive instead of the older Suite PPA; do not silently change a production installation. See launchpad-publication.md for daily recipe status.

2026-12-07: the signed-source audits in run 47873277183 selected VDR and vdr-dev 2.8.4-0yavdr1~resolute, with the server inventory simulation returning 0. The older 2.8.3 server simulation failed because current Suitebridge requires the 2.8.4 ABI. HTPC simulation returned 100 because SuiteOSD, cefbrowser and remotetranscode were missing. The development installer, inventory and preview now target 2.8.4 and daily; the older observations above are historical. Neither an actual installation nor OS metapackage publication is established.
