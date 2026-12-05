# Visuelle QA

Aktiver Ablauf für die Blockbench-Cuboid-Mobs (siehe `docs/UMR_ACTIVE_PROJECT_STATE.md`):

```powershell
pwsh tools/visual_qa/run-blockbench-mob-qa.ps1 -Mob web_cave_spider -Actions attack,web_cast,hurt
pwsh tools/visual_qa/run-blockbench-qa-batch.ps1 "octopus:attack,grab,squeeze,ink:2.0:0.9"
```

Weitere aktive Werkzeuge in diesem Ordner: Bestiarium (`build_bestiary.py`), Item-Galerie
(`build_item_gallery.py`, `export_item_gallery.mjs`), Partikel und Beschwörungstexturen, die
Silverfish-V06/V07/V08-Skripte und der Hidden-Window-Agent (`hidden_window_agent/`).

Die Gecko-Pilotprüfung von Ozelot und Husk (`run-gecko-idle-review.ps1`, Authoring- und Audit-Skripte,
`pose_snapshot`, Pose-Replay) wurde am 30.11.2026 zusammen mit der Tripo-Pipeline entfernt; sie liegt in der
Git-Historie (Commit vor der Bereinigung: `ff7678a`).
