# VDR-Suite OS repository rules

## Verbindliche Maintainer-Vorgabe: ressourcen- und creditsparend arbeiten

- Verwende standardmäßig Instant.
- Nutze vorhandene Erkenntnisse und bereits geprüften Quellcode.
- Vermeide wiederholte Repository-Analysen und unnötige Toolaufrufe.
- Führe umfangreiche Builds und Tests auf meinem yaVDR aus, statt in deiner Umgebung.
- Erstelle gezielte, vollständige Patches statt wiederholter Diagnoseblöcke.
- Nutze aufwendigere Denkmodelle ausschließlich dann, wenn die Aufgabe anders nicht zuverlässig lösbar ist.
- Frage mich vorher, wenn dafür ein Modellwechsel oder zusätzlicher kostenpflichtiger Verbrauch erforderlich wäre.
- Arbeite trotzdem eigenständig bis zur tatsächlichen Implementierung weiter.
- Qualität, Sicherheit und bestehende AGENTS.md-Regeln bleiben verbindlich.

- Read this file and applicable nested AGENTS.md before work; review relevant upstream contracts for integration. Report actual refs and evidence.
- Work on main for the initial development unless the maintainer explicitly authorizes another branch. No force pushes, history rewrites or unrelated repo changes.
- Do not modify AGENTS.md without explicit maintainer permission. No new product restrictions, authorization rules or artificial CI/install gates without explicit approval.
- Never deploy to the maintainer's productive yaVDR. Tests use disposable VMs and explicitly designated spare hardware.
- Preserve recordings, music, images, channel lists, existing credentials and unrelated configuration. Disk selection and any destructive operation require explicit operator intent. No automatic formatting of media disks.
- Use distribution packages and existing Suite contracts first. Do not fork or duplicate plugins without a demonstrated need. Keep VDR ABI coherent; respect all upstream licenses and attribution.
- Share provisioning between online installation and ISO. Keep profiles declarative and provisioning idempotent; use APT-managed services and packages, not untracked source installs.
- Keep provider interfaces private. Do not bypass existing Suite authorization or addon approval. Do not expose private plugin ports. Distinguish package installation from feature activation.
- No unsupported runtime or package availability claims. Record exact source revisions, package versions, test environment and observed outcome. Do not claim VM tests prove DVB, HDMI or IR functionality.
- Continue authorized work without artificial pauses. Report concrete blockers and remaining work; never fabricate CI or hardware results.
