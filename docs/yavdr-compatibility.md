# yaVDR-Ansible compatibility and reversible migration

Status: OS.9 initial read-only inventory implemented (2026-12-02). Actual switch and recovery remain under development.

## Shared foundation, separate ownership

VDR-Suite OS is a complete appliance, not a replacement for the yaVDR ecosystem. Use the same supported Ubuntu release, VDR package family and native VDR state. One VDR instance. Keep the host/frontend provisioning owner explicit: Suite OS native HTPC, classic yaVDR HTPC, or headless. Keep Suite daemon, agent, web UI and all released supported Suite add-ons independently package-managed. Switching host configuration must not automatically purge Suite or its data. A classic setup without Suite is an optional explicit removal path; keep user data by default.

## Verified upstream source

[yaVDR-Ansible devel at 7abb08a4937fc1a2cb08dd6c7f7de2a223132d9e](https://github.com/yavdr/yavdr-ansible/tree/7abb08a4937fc1a2cb08dd6c7f7de2a223132d9e): README usage specifies Ubuntu Server 26.04.x (intro still says 20.04). group_vars/all supports host_vars/localhost overrides. Both yavdr07.yml and yavdr07-headless.yml and roles/vdr/tasks/main.yml inspected. No upstream code copied.

| Contract | Upstream convention and OS design |
|---|---|
| OS | Ubuntu 26.04 target; actual compatible package set must be resolved |
| VDR user/group | vdr/vdr, UID/GID 666 declared upstream; use package-created identity and verify, do not renumber existing users |
| Home / config | /home/vdr, /etc/vdr, /var/lib/vdr per upstream; preserve actual links and locations |
| Recordings | /srv/vdr/video default; preserve existing mounts and operator-selected path, export actual recdir |
| Media | /srv/audio, /srv/video, /srv/picture, /srv/files, /srv/backups defaults; existing paths take priority |
| Plugins | package management and vdrctl, /etc/vdr/conf.avail and conf.d convention; no duplicate VDR service |
| Services | systemd; use distinct names for Suite-owned drop-ins, inventory files changed by each provisioner |
| Repositories | upstream defaults resolute-main and vdr-2.8.1; Suite candidate vdr-2.8.3 and Suite PPA; resolve actual ABI and explicit overrides before applying either profile |
| Audio/output | upstream has selected_frontend, vdr_output_plugin, vaapivideo_audio_output; first Suite Intel target vaapivideo + SuiteOSD, reported working by maintainer; classic profile selects tested output |
| Remote | upstream LIRC/eventlircd, Suite may select usbkbd; avoid duplicate key events and preserve mappings |
| Web | upstream yavdr-wfe uses nginx; design distinct includes/routes/ports to allow both web frontends |

## Why an unmodified playbook rerun is not a migration

Upstream role vdr stops VDR, writes recording/TTY/instance config and /etc/default/vdr, forcibly templates keymacros.conf, scr.conf and diseqc.conf, changes wait-for-dvb instances and writes service drop-ins. remote.conf and optional channel download use force:false, but that does not protect all VDR state. HTPC playbook also sets Xorg, PipeWire, remote, desktop, network shares, grub and nginx. Output role changes active plugins. Shared filenames and hardware ownership need a defined handover, not two competing provisioners.

## Switching workflow (inventory implemented, handover pending)

1. Read-only inventory of distro, packages/origins/ABI, installed plugins, active recording/timer activity, mounts, VDR config and services, input/output owners, Suite services and web routes. Show proposed changes and maintenance impact.
2. Preserve configuration and existing Suite data with a scoped migration backup and recovery plan; retain recording/media mounts and contents. Export actual host settings into yaVDR host_vars/localhost (VDR paths/identity, output, plugins, PPA selection and DVB). Do not publish credentials or invent settings.
3. At operator-selected maintenance time, hand over only the host/frontend resources managed by the previous profile. Keep independent Suite components by default. Change output/remote configuration in a controlled manner, never activate two primary output or competing input paths.
4. Use the verified upstream yaVDR playbook or our shared Suite provisioning, as appropriate; resolve dependencies first, and document file collisions. Verify VDR, recordings/timers, input/output, web services, Suite add-ons and recovery. No automatic purge, reformat or distribution reinstall.
5. Reverse direction using equivalent inventory and ownership handover; restore only previously recorded relevant configuration. Document limits for incompatible releases or ABI changes rather than promise arbitrary downgrade safety.

Proposed UX: a future migration assistant offering "Switch to classic yaVDR (keep Suite)", "Switch to VDR-Suite OS", and explicit optional Suite removal. No automatic switch or claim of current support. Plan command names and implementation in later phases.

## Acceptance

See testing.md. Test both directions on disposable snapshots first, then real Intel DVB/HDMI/IR hardware. Keep one coherent ABI, preservation of media and native state, no unexplained package removals, no duplicate primary output or input, independent web frontend and addon data preserved. A successful fresh install alone does not demonstrate migration support.

## OS.9 initial inventory

`vdr-suite-os-migrate --target classic-yavdr`, `--target suite-htpc` or `--target suite-server` report installed package versions, ABI metadata, coexisting classic marker and Suite profiles, observed native configuration/recording paths, VDR account IDs, plugin states, service states, mount targets/types and scoped file metadata including symlinks. No file contents, mount source/options, unit environment, credentials, or raw diagnostic stderr are exported. No new service, package, mount or config changes are requested. Active recording/timer activity and actual package origins are not yet established. ABI alternatives are only metadata observations, not an APT solver. Source contract rechecked against yaVDR-Ansible 7abb08a4937fc1a2cb08dd6c7f7de2a223132d9e group_vars/all, roles/vdr/tasks/main.yml and roles/set-output-plugin/tasks/main.yml. Upstream overwrites keymacros, SCR, DiSEqC and service config; next implement a scoped private backup with consistent Suite DB backup and reversible ownership handover. No automatic upstream playbook invocation, no migration claim.

## OS.9 scoped private backup

`vdr-suite-os-backup --destination /existing/private-parent/new-backup` creates a new 0700 directory and private configuration.tar plus manifest.json. The optional `--configuration /custom/vdr/config` adds only known native configuration files from that directory; use the observed migration inventory to select it. Scope includes native VDR config, yaVDR settings, Suite config and backend-agent state, selected systemd/nginx/remote/APT configuration and fstab. Preserve symlinks, archive allowed link targets, report out-of-scope targets, special/oversized files and separate mounts. No media tree is recursively archived. Do not copy the live SQLite database or WAL verbatim: use SQLite online backup and quick_check for the default /var/lib/vdr-suite/vdr-suite.db. Agent identity and enrollment state are sensitive; do not share the archive or publish it in CI. The snapshot is consistent for SQLite only, not a simultaneous transaction across other files or databases. Missing or omitted paths must be reviewed; custom database locations and external credentials require separate backup. Archive SHA256 is recorded; a failure leaves no completed manifest. No service stop/start, package changes or automatic restore. The next step is verified selective restore and ownership handover, not a blind archive extraction.

## OS.9 offline recovery preparation

`vdr-suite-os-recovery --backup /private/backup` checks the archive SHA256, schema, complete manifest/member correspondence, canonical paths, entry types and SQLite snapshot integrity. It reports omissions; the checksum detects corruption, not authenticity. Use only a trusted private backup. To prepare selected files without modifying the running host, use `vdr-suite-os-recovery --backup /private/backup --destination /private/new-recovery --select /etc/vdr/channels.conf --select /var/lib/vdr-suite/vdr-suite.db`. Directory selections include archived descendants. The new private directory contains payload files and recovery-plan.json with recorded ownership, modes, timestamps and link targets. Links are not activated and original ownership/modes are recorded rather than applied to the staging files. Hardlinked regular files are copied as independent payloads. A successful preparation is not a live restore. Review omissions, custom database locations and service quiescence before a future controlled apply step. No package/service changes or media writes occur.

## OS.9 selective offline restore

For an explicitly selected, inactive system root mounted separately from the running system and the backup/staging locations, add `--restore-to /mnt/offline-system` to the recovery preparation command. The new private staging directory retains `previous.tar` and `previous.json` (prior selected target entries and absent paths) before writes. The offline apply restores original file contents, numeric ownership, modes, modification times and symlink targets; implicit missing parent directories are created with default ownership and 0755 mode. Selected regular files are replaced individually, links created last, and directory metadata applied after children. Existing SQLite sidecars are saved with the previous entries before removal to avoid replay into the restored database. Never mount or modify media via this command; linked ancestors and nested mounts are not followed. Unselected files are retained. Apply requires sufficient filesystem permissions. No live root or service operations; the operator must ensure the target is inactive. There is no system-wide transaction or automatic rollback: on partial failure use the private previous archive and manifest, and inspect the target before boot. ACLs, extended attributes and exact hardlink topology are not preserved. Actual frontend handover and live restoration remain under development.

## OS.9 read-only profile transition plan

`vdr-suite-os-migrate --target classic-yavdr --plan` (or `suite-htpc`, `suite-server`) adds the Suite profile package transition, a real APT simulation using current local indexes, unexpected removals, packages to retain and the observed service/output ownership. No APT changes are executed. This is not a simulation of the complete classic Ansible playbook. For classic yaVDR, draft observed values for upstream's `vdr` dictionary and `media_dirs`, installed plugin packages and a single unambiguous configured output candidate. The verified upstream contract is 7abb08a4937fc1a2cb08dd6c7f7de2a223132d9e. Do not copy the partial fragment as a complete host_vars file: Ansible may replace nested dictionaries. Review the unresolved values, repositories, package ABI, output and input settings and upstream file collisions. Do not treat unknown or ambiguous paths as defaults or raw command output as configuration.

Upstream ownership recheck at 7abb08a4937fc1a2cb08dd6c7f7de2a223132d9e: `yavdr-xorg.service` and `headless-session@vdr.service` are system units; `yavdr-frontend.service`, `yavdr-desktop.target` and `irexec.service` belong to the VDR user manager. Inventory now queries both scopes separately and records unavailable user buses as unknown. The upstream remote role uses `/etc/vdr/conf.d/03-vdr-lirc.conf`, `/etc/rc_maps.cfg`, and a lircd drop-in, and manages conflicting lircd units. Scoped backup now includes these host/frontend resources, Xorg configuration and selected VDR home session/remote files, plus its user-unit configuration tree. VDR home is obtained from the live account (or explicit `--vdr-home`); no full home/media copy. The native output conflict list includes upstream's pvr350 and vaapidevice.

## OS.9 explicit APT profile transition

`vdr-suite-os-migrate --target suite-server --apply-profile` (or `classic-yavdr`, `suite-htpc`) explicitly applies only the Suite OS metapackage transition. It uses the same simulated APT transaction, keeps the independent Suite packages manually installed, does not request automatic removal or purge, and verifies the installed profile and retained package set afterward. APT retains its normal interactive behavior. A package transition is not a complete migration: installed native plugins may still be configured, a classic host marker is retained, no Ansible playbook or VDR service restart is requested, and input/output ownership remains a separate maintenance operation. Do not use as a complete production migration recipe. The transition fixture invokes this actual installed command under disposable-container APT settings.
