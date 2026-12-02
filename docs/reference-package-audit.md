# Reference package selection – 2026-12-02

Evidence: maintainer-supplied installed packages, vdrctl status, cached apt-cache policy, manually installed packages and hardware inventory. No raw host dump committed. Installed/enabled does not prove a component is necessary or that every feature works. This is the ASRock/Gemini Lake UHD 605 reference (i915), Digital Devices Cine V7 (ddbridge), IRMP STM32 1209:4444; not the new Dell UHD 770.

## Native Image

Actual installed binary: vdr-plugin-image-next 0.7.0~rc1-1. vdrctl: image_next enabled, image disabled. The existing fork is [hotzenplotz5/vdr-plugin-image-nex](https://github.com/hotzenplotz5/vdr-plugin-image-nex) (missing final t), fork of vdr-projects/vdr-plugin-image. Retain the fork per maintainer; no rename, new fork, deletion or upstream change. Its master and fix/skindesigner-grid-20261125 branch both declare the exact package name in debian/control. The latter at ab2af716995fdbd862769403c7b239aecef136e4 has modernized packaging and no explicit skindesigner build dependency. The clean upstream modernization branch has no debian/control at the queried path. Exact source branch of installed binary and publishable release ref remain to be verified; do not assume master is the tested implementation. Native image-next and Suite Image Gallery are separate products; include both.

## Initial selection (fresh native profile only)

| Category | Components | Decision |
|---|---|---|
| Common | vdr, vdrctl, Suite daemon/agent/bridge, all released Suite add-ons, ffmpeg, nginx | retain |
| EPG/artwork | epgsearch, tvscraper, osdteletext, restfulapi | retain candidates pending actual feature/adapter audit |
| Native HTPC | vaapivideo, suiteosd, mp3, image-next | retain; softhddevice alternative only |
| HbbTV | web, cefbrowser, remotetranscode | full HTPC target; local installed versions observed, publication pending |
| Useful VDR infrastructure | acpiwakeup, lifeguard-ng, markad-ng, devstatus, channel scan tools | evaluate for scheduled recording, shutdown, marks and setup |
| Integration | dbus2vdr, pulsecontrol, PipeWire/WirePlumber, ALSA, IRMP/LIRC stack, fonts, vdrpbd, network shares | verify actual usage and hardware-specific dependencies; retain compatibility until tested |
| Streamdev | streamdev-server enabled on reference | still optional candidate; no proof that absence works |
| Kodi path | Kodi, vnsiserver | no default; optional user installation |
| Legacy frontends | live-ng, osd2web, desktop, menuorg, skindesigner, skinsimple, python3-yavdr-frontend, kiosk-browser, Firefox, Openbox | no explicit native default; keep if dependency or classic migration requires; verify before final exclusion |
| Rectools | rectools-cli/web and 99-rectools-menu.conf | omit from fresh native installation once Suite Media Tools parity and needed native recording hooks are verified; never delete existing data or hooks automatically |
| Build environment | vdr-dev, compilers, dev headers, Node build tools | build system only, not explicitly in runtime profile unless demonstrated runtime dependency |
| Xorg | installed reference, native DRM candidate | do not explicitly install full desktop/Xorg unless required by output or HbbTV; test actual package dependency closure |
| Optional services | MariaDB, PHP, certbot, No-IP, Samba/NFS, unrelated user tools | not automatic; verify Suite requirements and user configuration |

Observed installed versions: VDR 2.8.3-0yavdr0~resolute; vaapivideo 1.10.1-0yavdr0~resolute; suiteosd 0.9.29~dev; mp3 0.10.5+git20261201172629.622e53b0a2b2-1~resolute1; image-next 0.7.0~rc1-1; web 0.0.1+git20261126-b621852-1yavdr1+vdrsuite2; cefbrowser 0.1+git20261128.eb9d327-1~ppa1; remotetranscode 0.1+git20261128.ca94751-1~ppa1. The source indexes show the Seahawk resolute-main and vdr-2.8.3 PPAs; not the Suite PPA. No package-specific origin proof or current index refresh. SuiteBridge enabled but package absent from filtered dpkg output; do not infer installation mechanism.

No packages removed or system changed. Classification is a target proposal, not a purge list. Classic yaVDR migration can explicitly install its own frontend and compatibility packages. Runtime dependencies remain open, particularly HbbTV without Xorg, wakeup, remote and legacy APIs. All Suite add-ons remain default.
