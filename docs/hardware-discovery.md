# OS.3 – Hardware discovery foundation

The package-owned vdr-suite-os-hardware command reports Linux hardware facts and profile-specific suggestions in JSON. No root requirement, no driver load, device open, package changes or service changes. Missing sysfs or device nodes remain empty observations, not an installation failure.

- PCI display class and vendor identify Intel, AMD and NVIDIA families; DRM nodes and connector status/modes are observations only.
- PCI multimedia devices are candidates, not assumed DVB tuners. Actual local frontend nodes under /dev/dvb are listed separately; network tuners and userspace drivers may not appear yet.
- IRMP USB IDs 1209:4444 and 16c0:27d9 come from reviewed yaVDR-Ansible detection. Matching USB hardware does not prove input mode or firmware. Input events are listed without grabbing them or reading keys.
- ALSA cards/PCM are reported without changing mixer or output settings.
- Intel HTPC suggests vaapivideo, headless suggests no local output. usbkbd and existing IRMP/LIRC are evaluation candidates, not silently installed or enabled.

Next: read actual effective VDR recording/config paths and package ownership, then implement an idempotent provisioning plan and test it in a VM. Validate real UHD 605 and UHD 770 decoding, HDMI/audio and remote routing on designated hardware. No assumption of fresh install just because an OS metapackage is present.

Tests use synthetic fixtures; CI package extraction runs the diagnostic commands. Neither replaces a real DVB/HDMI/IR test. No production test performed.
