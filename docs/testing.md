# Test and acceptance plan

No runtime tests have been executed in OS.0. Use disposable Ubuntu 26.04 amd64 VMs for installation and recovery; separately designated Intel HTPC (reference: UHD 770) for HDMI/DVB-C/IR. Never run on productive yaVDR.

| Test | Expected evidence |
|---|---|
| Signed source and APT simulation | resolved versions, origins, VDR ABI, no unexplained removal/conflict |
| Fresh server install | service health, Web UI and supported onboarding; no graphical stack requested by profile |
| Fresh HTPC install | native picture/sound and SuiteOSD on real hardware |
| Re-run provisioning | no unintended changes, preserved credentials and data |
| Upgrade and failure | package compatibility, classified failure, preserved configuration and recovery |
| Storage protection | separate pre-populated media disk remains byte/metadata intact; explicit system disk selection in ISO |
| DVB and remote | tuning, recording, channel switching, IR input and resource release |
| Streamdev absent | Web and supported TV live playback, repeated channel changes, parallel sessions, stop/disconnect; test HbbTV independently |
| Media Tools, Image Gallery, MP3 and later Music | actual playback/browse/import as applicable; no automatic jobs or fake activation |
| HbbTV | compatible package versions, actual menu and playback, return to SuiteOSD |
| ISO vs online | equivalent resulting profile, package origins, config and service topology |

Record exact commit, package versions, VM image/hardware, redacted logs and pass/fail/not-run. CI checks cannot substitute for physical TV/DVB tests.
