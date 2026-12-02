# OS.0 – Hardware and remote control source evaluation

2026-12-02. Source review, not runtime acceptance. OS rules read: root AGENTS.md blob 9089496bedc32d41674aa3d6b0baaf00289f59ea.

## yaVDR Ansible

Source: [devel at 7abb08a4937fc1a2cb08dd6c7f7de2a223132d9e](https://github.com/yavdr/yavdr-ansible/tree/7abb08a4937fc1a2cb08dd6c7f7de2a223132d9e). This branch is inspected as a reference, not asserted to support Resolute.

| Role (tasks/main.yml reviewed) | Findings | OS direction |
|---|---|---|
| collect-facts | hardware_facts and pci_facts collect USB, PCI, serial, GPUs, modules, ACPI | reuse concepts; review custom module code and licenses before reuse |
| autoinstall-hardware-irmp | detects USB IDs 1209:4444 or 16c0:27d9; installs yavdr-hardware-irmp | reference for device-specific detection; verify package/firmware and input mode |
| yavdr-remote | installs yavdr-remote, lirc, eventlircd, lircd2uinput; configures VDR LIRC socket and rc-core keymaps | compatibility option, not mandatory for all devices |
| set-output-plugin | selects softhddevice or cuvid variant, enables chosen plugin using vdrctl | inspect actual packages and avoid unnecessary configuration changes on existing installations |
| yavdr-xorg | imports setup and display detection; optional KMS and firmware tasks | use only for output stack requiring X; examine dependent roles next |

Additional roles discovered but not reviewed in depth: autoinstall-ubuntu-drivers, autoinstall-libcecdaemon, serial-ir, headless-session, pipewire, write-display-config, wakeup, install-dvb-firmware and session roles. Do not copy entire yaVDR stack. Review licensing and dependency closure before importing code.

## Remote candidates

### usbkbd (preferred evaluation for HID/key events)

[j1rie/vdr-plugin-usbkbd](https://github.com/j1rie/vdr-plugin-usbkbd/tree/abfd8d45d8e2d567f6201861efeffb767a1e8c3e), German README and sample udev rule reviewed. Reads a selected Linux input event device, default /dev/usbkbd_event. USB keyboard unplug/replug documented, VDR key learning and text entry supported. Requires VDR >= 2.8.2 or upstream patch; planned VDR 2.8.3 satisfies stated version prerequisite, not proof of ABI or runtime compatibility. rc-core and uinput are explicitly untested in upstream README. Upstream example rule uses MODE=0666; do not copy this broad permission setting blindly. Match intended device and event interface, use suitable scoped access and stable path. Verify GPL licensing, actual package and build. No fork yet.

[Discussion in VDR Portal](https://www.vdr-portal.de/forum/thread/137313-vdr-plugin-usbkbd-f%C3%BCr-alle-eingabe-ger%C3%A4te-die-tastendr%C3%BCcke-senden/) includes MLD adaptations and text-entry work. Confirm whether needed changes are already upstream before selecting a revision.

### Other paths

- vdr-plugin-irmp / irmphidkbd: assess supported firmware and protocol for IRMP STM32/Pico; exact source and package names pending.
- [inputdev](https://github.com/ensc/vdr-plugin-inputdev): dynamic Linux input device handling; age, compatibility and packaging pending.
- eventlircd with LIRC: established yaVDR compatibility path for devices needing it; compare repeat filtering and non-VDR consumers.
- HDMI-CEC and Bluetooth: later candidates; not validated.

## Proposed input routing

One physical key should reach VDR exactly once. Select a route per device, not all plugins simultaneously: selected HID device -> usbkbd -> VDR key mapping -> SuiteOSD; alternatively device -> eventlircd -> native VDR LIRC -> SuiteOSD. Do not conflate Linux rc-core scancodes and HID keyboard keycodes. Detect without grabbing or changing device permissions during inventory; confirm actual interfaces and ownership at provisioning time. Avoid duplicate input via X/output plugin/KBD remote and competing device grabs. Preserve remote.conf and existing mappings unless operator chooses re-learning. Hardware power/wake features are separate from VDR key input.

First hardware target: IRMP STM32 1209:4444, plus ordinary USB keyboard. Test actual input event enumeration, short/long presses, repeat/release, no duplicates, key learning, red/green/yellow/blue, digits, text input, hotplug, reboot, menu/back, HbbTV/OSD, wake separately. Compare eventlircd vs usbkbd; do not make a blanket replacement until real hardware evidence. No physical tests performed.

## Output stack candidate

Evaluate [vaapivideo](https://github.com/dnehring7/vdr-plugin-vaapivideo) alongside existing softhddevice, especially for Intel DRM/VAAPI without X11. Upstream README advertises direct DRM/ALSA; source, package availability and SuiteOSD/HbbTV compatibility not yet reviewed in this slice. No output-plugin selection is finalized. Headless profile requires no local remote/output stack.

## Maintainer update (2026-12-02)

vaapivideo already works with SuiteOSD on the maintainer's existing VDR, per report. Promote to first Intel HTPC target, retain softhddevice as an alternative. This is reported integration evidence, not an OS installation test or a recorded exact package version. yaVDR-Ansible devel group_vars/all also exposes vaapivideo_audio_output (default pipewire according to comment); verify actual routing and HbbTV acceptance on the target stack.

Development 0.1~dev9: [remote preparation](remote-prepare.md) adds a package-owned HTPC pre-VDR service. It observes an already available IRMP/eventlircd route and only creates missing VDR LIRC configuration. It does not install or activate remote packages, change udev permissions, mask services or enable usbkbd. The conditional package set is recorded separately pending APT and hardware verification.
