# OS.4 – Native TV output foundation

Target: Intel-first native HTPC, no explicitly required Xorg/Wayland/desktop. One VDR service, vaapivideo owns video/audio/DRM and SuiteOSD owns native UI. Existing media, VDR settings and unrelated plugins remain intact.

## Source evidence

- [vaapivideo main at 49dd16196a1aaa9697c1b1c0dbeea4f89c72cbef](https://github.com/dnehring7/vdr-plugin-vaapivideo/tree/49dd16196a1aaa9697c1b1c0dbeea4f89c72cbef): README and debian/control reviewed. Direct DRM/ALSA, VAAPI VPP required; Intel iHD and AMD radeonsi supported, NVIDIA VPP not supported. Upstream documents video/render/audio access, optional explicit DRM/connector/ALSA settings, default mode 1920x1080@50 and vainfo VPP verification. Current upstream source may differ from reference installed 1.10.1; verify Seahawk package options before writing configuration. No extra upstream package repository automatically enabled.
- [SuiteOSD main at 3bf8e03132593622174e0c403a7f784e6f92e889](https://github.com/hotzenplotz5/vdr-plugin-suiteosd/tree/3bf8e03132593622174e0c403a7f784e6f92e889): README, debian/control and suiteosd.c Start/MainMenuEntry/MainMenuAction inspected. Start registers the skin; MainMenuAction creates Home. Skin selection and automatic Home entry are separate from plugin enablement. Do not invent a startup setting or blindly inject remote keys. Current source includes documented pairing requirements and local API; preserve existing activation.
- [yaVDR-Ansible devel](https://github.com/yavdr/yavdr-ansible/tree/7abb08a4937fc1a2cb08dd6c7f7de2a223132d9e): set-output-plugin uses vdrctl enable/disable. Reference host vdrctl status confirms vaapivideo/suiteosd enabled and softhddevice disabled; osdteletext static; image_next enabled.

## Draft HTPC packages

Add intel-media-va-driver-non-free (observed on reference), vainfo and alsa-utils to HTPC only. These are development candidates, not current publication or actual dependency closure evidence. Non-free choice follows reference and is subject to distribution availability/licensing review; alternate free iHD and AMD stack remain candidates, NVIDIA output needs another plugin. Do not mix VDR ABI families.

## Configuration command

vdr-suite-os-tv reads vdrctl status and id -nG vdr. It proposes enabling the native HTPC plugins and disabling only named alternative output plugins; unrelated plugin state and arguments are not touched. Static entries are reported separately and may require review. The optional --apply operation executes vdrctl config commands explicitly and re-reads status. If the required plugin is absent, a static alternative output conflicts, or vdrctl cannot be read, no commands execute. Enable target before disabling alternatives; on command failure report partial progress, do not claim rollback. No service restart, group changes, setup.conf writes, hardware open or package installation. This is a development configuration command, not invoked by APT yet; use only designated test environments. The headless profile does not run it.

The automatic configuration lifecycle still needs safe fresh-install detection, VDR service start ordering and migration handover. On the test HTPC, verify actual device permissions as the service user, VPP via vainfo, HDMI connector/ALSA mapping, audio output, TV picture and SuiteOSD skin/Home integration. Do not hardcode card0 or hw:0,3. Test IRMP/LIRC before optional usbkbd replacement. HbbTV must be validated independently, including headless CEF requirements. No production changes or physical acceptance claimed.
