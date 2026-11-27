# UMR Studio – Ausführungsplan und Ziele

Stand: 20. September 2026  
Kanonischer Worktree: `slime/.worktrees/corrupted-silverfish-v3`

## Update 22. September 2026 – native-v10 verworfen als Repräsentation, native-v11 reference-fitted offen

- Die sichtbare Prüfung von `native-v10-profile-angled-20260922-r4` zeigte den eigentlichen Fehler: kontrollierte freie Rotationen und korrekte Gelenkpivots ändern nicht die boxige Grundsilhouette. Kopf, Torso, Schulter/Hüfte, Beine und Schwanz blieben ein generisches Cuboid-Raster.
- Der neue isolierte Kandidat `native-v11-reference-fitted-20260922-r6` verwendet deshalb 27 lokal geprüfte facettierte Mesh-Teile aus `after-parts.json`, mit einer deterministischen `(forward, side, up) → (side, up, -forward)`-Profilanpassung. Keine Tripo-, TripoSR-, GLB- oder Cloud-Eingabe.
- Technische Evidenz: 26 Bones / 6'756 Mesh-Vertices / 2'252 Dreiecke, explizite Einzelbesitzer, 63/63 Native-Regressionen, finite UVs/Vertices, echter Blender-5.2.1-UMSKIN1-Sechsview-Render und Clay-Silhouette. Vergleich: `native-v11-reference-fitted-20260922-r6/evidence/form-comparison-v11-vs-v10.png`.
- Für den Nachtvergleich existiert zusätzlich `native-v12-constrained-reference-20260922`: dieselbe Runtime-Schnittstelle, aber 32 Teile und eine 11-linkige lokale Schwanzkonstruktion. `evidence/form-comparison-v12-vs-v11.png` trennt den Einfluss der Formquelle vom Textur-Einfluss.
- Der nächste isolierte Vergleichskandidat `native-v13-facial-detail-20260922` verwendet die lokale 41-teilige `ocelot_facial_volume_20260905_v1`-Konstruktion. Separate Wangen-, Augen-, Muzzle- und Ohr-Innenflächen testen eine neue Gesichtsrepräsentation, ohne Tripo/TripoSR/GLB oder Cloud-Input. Technischer Stand: 26 Bones / 4'794 Vertices / 1'598 Dreiecke; Vergleich `evidence/form-comparison-v12-v13.png`.
- Als weitere lokale Nachtvarianten wurden `native-v14-contour-volume-20260922` (5'514 Vertices / 1'838 Dreiecke) und `native-v15-longitudinal-limbs-20260922` (9'258 Vertices / 3'086 Dreiecke) aus unterschiedlichen geprüften 41-Teil-Konstruktionen gebaut. Der Vergleich `native-v14-contour-volume-20260922/evidence/form-comparison-v14-v15.png` bleibt reine Evidenz; beide sind nicht automatisch angenommen.
- Der aktuelle Hybrid `native-v16-contour-facial-hybrid-20260923` nimmt die v14-Körper-/Gliedmassen-/Schwanzsilhouette und mergen deterministisch nur die v13-Gesichts-/Ohrflächen. Dadurch wird die Gesichtsrepräsentation verbessert, ohne die robustere v14-Kontur zurückzunehmen. Vergleich: `native-v16-contour-facial-hybrid-20260923/evidence/form-comparison-v14-v16.png`; Formfreigabe bleibt offen.
- Der anschliessende v17-Pose-Hybrid `native-v17-contour-facial-pose-hybrid-20260923` verändert gegenüber v16 nur die zwölf Gliedmassenflächen aus der lokalen Referenz-Pose. Damit wird eine konkrete Restabweichung der Beinwinkel geprüft, ohne die Gesichts- oder Körperrepräsentation neu zu mischen. Vergleich: `native-v17-contour-facial-pose-hybrid-20260923/evidence/form-comparison-v16-v17.png`.
- Der v18-Surface-Hybrid `native-v18-pose-dense-fur-20260923` übernimmt v17 unverändert und testet nur eine dichter wiederholte lokale Fur-Swatch. So bleibt die Formursache von der Oberflächenursache getrennt. Vergleich: `native-v18-pose-dense-fur-20260923/evidence/form-comparison-v17-v18.png`; Promotion bleibt blockiert.
- Gate: Referenz- und Surface-Stufe bestanden, Modell-/Rig-Stufen in Arbeit, menschliche Formentscheidung offen, Promotion blockiert. Erst nach einer Entscheidung wird Animation, Gameplay oder Release-QA weitergeführt.

- Andrin hat `native-v4-1to1-form-20260922-final7` abgelehnt: Ghost-/Duplikat-Shell und extrem dünne Frontprojektion; die Form war nicht 1:1 abnahmefähig. Das v4-Manifest bewahrt Reviewer, Begründung und Evidenz fail-closed.
- Eine separate Clay-Ansicht trennt die Fehler: Die v4-Geometrie ist geschlossen, aber zu schmal; die schwebende Wirkung stammt aus der vierseitigen Atlas-Projektion und nicht aus einem zweiten Mesh.
- v8 wird auf Andrins ausdrückliche Vorgabe „verwende keine tripo modelle“ policybedingt nicht weiterverwendet. Er bleibt nur als auditierbare Historie; keine Runtime-Datei wurde verändert.
- Der aktive Nachfolger `native-v9-cuboid-only-20260922` basiert ausschliesslich auf der nativen Minecraft-Cuboid-Quelle `minecraft_native_ocelot.py`: 26 starre Bones, 6'264 Vertices, 3'132 Dreiecke und 64×64-Palette. Die Evidenz `form-comparison-v9-vs-native-v2.png` vergleicht nur Referenz, v9 und den bereits abgelehnten nativen v2-Stand.
- Nächster Gate-Schritt: Andrin entscheidet v9 visuell mit `approve` oder `reject` und konkreter Begründung. Erst danach sind Teilrig, Animation, Gameplay und echter Clientlauf zulässig; Runtime-Dateien bleiben bis dahin unangetastet.

## Update 22. September 2026 – native-v3 abgelehnt, native-v4 1:1-Formkandidat offen

- Andrin hat `native-v3-form-20260920` explizit abgelehnt: „Reject: Die Form muss 1:1 wie auf den Referenzbildern aussehen; native-v3 ist noch nicht nah genug.“ Die Entscheidung ist fail-closed mit Reviewer, Begründung und gehashter Evidenz im v3-Manifest erfasst.
- Der nächste isolierte Kandidat ist `Modelle/Exports/umr-studio/ocelot/native-v4-1to1-form-20260922-final7`. Er nutzt nur lokale, bereits vorhandene Ozelot-Referenzgeometrie, eine dokumentierte Decimation und den vorhandenen UMSKIN1-Importer; kein Netzwerk- oder Paid-Generator wurde aufgerufen.
- Die Vergleichsevidenz `native-v4-1to1-form-20260922-final7/evidence/form-comparison-v4-vs-v3.png` stellt die sechsseitige Zielreferenz, v4 und den abgelehnten v3-Stand nebeneinander. Zusätzlich liegen echte Front/Back/Left/Right/Top/Bottom-Render und ein 1:1-Formledger vor.
- Technische Kandidatenprüfung: Projekttruth grün, Plugin-Regression **27/27**, Native-Static-Check **26 Bones / 54'138 Vertices / 18'046 Dreiecke**. v4 bleibt `form_review=pending`, `model_build=in_progress`, `rig_animation=in_progress`, `promotion=blocked`.
- Die Root-rig des v4-Formkandidaten ist absichtlich nur ein starrer Sicht-/Formanker. Erst bei `approve` werden die anatomischen Besitzer getrennt, Animationen fokussiert getestet und danach Gameplay sowie echter Client erneut geprüft. Runtime-Dateien bleiben bis dahin hashgleich.

## Update 22. September 2026 – native-v2 abgelehnt, native-v3 isoliert

- Die menschliche Entscheidung für `native-v2-e2e-20260920` ist als `reject` mit Reviewer `Andrin`, Begründung „Ultra rejected: native Form braucht Überarbeitung.“ und kandidatelokaler, gehashter Evidenz erfasst.
- Der neue Kandidat `Modelle/Exports/umr-studio/ocelot/native-v3-form-20260920` bleibt vollständig isoliert. Er verwendet deterministische lokale Low-Poly-Querschnittsschalen für Brust, Rippen, Taille, Becken und Hals/Kopf; Runtime-Mesh und Runtime-Textur sind unverändert.
- Referenzreview, Kandidaten-Surface und strukturelles Rig sind belegt. Echte UMSKIN1-Sechsansichten, eine Perspektive und der Vergleich Referenz/v3/abgelehnte v2-Form liegen unter `native-v3-form-20260920/evidence/`.
- Aktueller Gate-Zustand: `reference_review=passed`, `model_build=in_progress`, `texture_surface=passed`, `rig_animation=passed`, `form_review=pending`, `promotion=blocked`. Gameplay- und Release-QA werden erst nach einer menschlichen Formentscheidung ausgeführt.

## Gesamtziel

Einen kostenlosen, reproduzierbaren UMR-Ablauf für einen einzelnen Mob vollständig nachweisen: Referenz prüfen, einen isolierten Modellkandidaten bauen, Oberfläche und UVs prüfen, Rig/Animation integrieren, Gameplay testen und die echte Forge-Client-QA ausführen. Runtime-Ressourcen werden erst nach einer separaten menschlichen Freigabe verändert.

## Grenzen

- Keine Bildgenerierung als Ersatz für Referenzprüfung.
- Keine kostenpflichtigen oder lizenzunklaren Generatoren, Uploads oder automatischen Cloud-Aufträge.
- Kein GeckoLib-5-Migrationsversuch; das Zielprojekt bleibt Minecraft 1.20.1 mit GeckoLib 4.8.4.
- Kein aktiver MCP-Prozess wird aus einem installierten Programm abgeleitet. Blender-/Blockbench-MCP gilt erst als verfügbar, wenn die Anwendung und das Plugin tatsächlich verbunden sind.
- Historische QA-Berichte bleiben historische Nachweise und werden nicht rückdatiert.

## Etappen und Abnahmekriterien

### Etappe 0: Projekt- und Toolchain-Wahrheit

- Status: **bestanden**.
- Nachweis: `verify_umr_project_truth.py`, `umr_studio inspect --json` und `umr_studio doctor --json`.
- Aktueller Befund: Blender und Blockbench sind installiert; kein NVIDIA-/TripoSR-Nachweis, kein aktiver Blockbench-MCP-Prozess, externe Server sind deaktiviert.

### Etappe 1: Referenzvertrag für den Ozelot

- Status: **bestanden**.
- Evidenz: `Modelle/Exports/umr-studio/ocelot/model-build-v1-20260920/reference-review.md`.
- Abnahme: Quelldatei bleibt am Originalpfad; SHA-256, Dimensionen, Ansichten, sichtbare Anatomie und Unsicherheiten sind in einer Review-Evidenz festgehalten. Ohne diese Evidenz darf keine Formänderung als Verbesserung gelten.

### Etappe 2: Isolierter Modellkandidat

- Abhängigkeit: Etappe 1.
- Standardweg: lokale manuelle Blender-/Blockbench-Arbeit oder deterministische Skripte; kein Generatorlauf.
- Abnahme: Kandidat liegt ausschliesslich unter `Modelle/Exports/umr-studio/<mob>/<name>/`, besitzt Quellenhashes, sechs Prüfansichten und eine Liste von Verbesserungen/Verschlechterungen.

### Etappe 3: Oberfläche und UV-Vertrag

- Abhängigkeit: Etappe 2.
- Abnahme: Materialbesitzer, UVs, Augen, Schnauze, Gelenke, Rückseite und Gegenansicht sind geprüft; Runtime-Textur bleibt unverändert.

### Etappe 4: Rig und Animation

- Abhängigkeit: Etappe 2 und 3.
- Abnahme: Auf dem gewählten Runtime-Pfad werden Idle/Walk/Attack im tatsächlichen
  Client geladen; beim nativen Ozelot-Pfad ist das `ExactWeightedRig`, beim Gecko-
  Pfad bleibt es GeckoLib 4.8.4. Bodenkontakt, Gelenke, Schwanz und Vorwärtsachse
  müssen mit Captures belegt sein.

### Etappe 5: Gameplay und Effekte

- Abhängigkeit: Etappe 4.
- Abnahme: Fähigkeit, Timing, Partikel/Sound sowie Client-/Server-Grenzen sind in kontrollierten Tests und mindestens einem echten Spielablauf belegt.

### Etappe 6: Release-QA

- Abhängigkeit: alle vorherigen Etappen.
- Abnahme: `qa-report.json` ist vollständig, fehlende Nachweise bleiben `skipped`/`blocked`, Build/Client/GameTest und relevante JAR-Grenzen sind geprüft. Das Ergebnis ist höchstens `eligible_for_manual_review`, nie automatische Promotion.

## Aktueller Arbeitsstand

- Etappe 0 ist bestanden: Wahrheitscheck grün; Blender/Blockbench installiert; kein NVIDIA-/TripoSR-Nachweis und kein aktiver Blockbench-MCP-Prozess.
- Etappe 1 ist bestanden: Ozelot-Referenzvertrag mit SHA-256, Dimensionen und Unsicherheiten liegt in beiden Kandidaten vor; die aktuelle Evidenz ist `Modelle/Exports/umr-studio/ocelot/model-build-v2-throat-chest-20260920/reference-review.md`.
- Etappe 2 ist in Arbeit: Der erste Seed `model-build-v1-20260920` bleibt als Vergleich erhalten. Die aktuelle isolierte Hals-/Brust-Hypothese `model-build-v2-throat-chest-20260920` stammt aus der vorhandenen Revision `ocelot_throat_chest_20260907_v2`, besteht den statischen GLB-Roundtrip und besitzt sechs Blender-5.2.1-Prüfansichten. Formfreigabe bleibt offen.
- Für die technische End-to-End-Strecke existiert zusätzlich der isolierte Kandidat
  `native-v2-e2e-20260920`. Er enthält die vorhandene native Cuboid-Quelle, die
  64×64-Oberfläche, das UMSKIN1-Rig und vier echte Client-Captures. Der lokale
  UMSKIN1-Importer erzeugt sechs farbige Prüfansichten. Der neue
  `evidence/form-comparison.png`-Bogen stellt Referenz, native Runtime-Form und
  GLB-Hypothese reproduzierbar nebeneinander; die Formfreigabe bleibt absichtlich
  `false`.
- Beim nativen Kandidaten sind Surface und Rig technisch bestanden. Der native
  GameTest besteht mit 11/11 erforderlichen Tests; der wiederholte kanonische
  Lauf ist als `evidence/gametest-run-20260920e.md` mit Log-Hash abgelegt. Der frische Forge-Clientlauf
  `native-ocelot-client-20260920f` besteht mit 89 Captures, 9 Bissen, 6
  vollständigen Scratch-Paaren und 21 Damage-Events. Die Client-Capture-Warteschlange
  wurde dabei render-thread-sicher gemacht und die Original-Ressourcen hashgleich
  wiederhergestellt. Die erneute Prüfung des exakt gebundenen E2E-Rigs
  `native-ocelot-client-20260920h` besteht ebenfalls; ihre 10 Bisse, 5 Scratch-
  Paare und 20 Damage-Events sind separat protokolliert.
- Das Gesamt-QA-Gate bleibt absichtlich `blocked`, weil beim technischen nativen
  Kandidaten `form_approved=false` gilt. Surface, Rig, GameTest, Effekt-Assertions
  und technische Client-QA sind separat belegt; automatische Promotion bleibt
  verboten.
- Nach der Ablehnung von native-v2 wurde keine bestehende Quelle überschrieben.
  Die neue native-v3-Form-Hypothese ist als eigener Kandidat mit sechs echten
  UMSKIN1-Ansichten, Perspektive, Vergleichsbogen und Difference-Ledger abgelegt.
  Die Rohansichten werden mit einer expliziten, rechtshändigen Kameraausrichtung
  erzeugt; `form_approved` bleibt `false`, bis Andrin den v3-Bogen entscheidet.
- Das Form-Gate ist jetzt als expliziter, fail-closed CLI/MCP-Schritt abgebildet:
  `form-review` bzw. `umr_candidate_form_review` verlangt Entscheidung,
  Reviewer, Begründung und gehashte Evidenz. Der Schritt führt weder Runtime-
  Änderungen noch eine Promotion aus; `qa` bleibt bei `pending`/`reject` gesperrt.
- Form-Evidenz wird zusätzlich auf den jeweiligen Kandidatenordner begrenzt.
  Absolute und vom Worktree aus aufgelöste relative Pfade werden vor dem Hashen
  geprüft; externe Pfade oder nachträglich veränderte Dateien bleiben
  fail-closed. Der QA-Leser wiederholt dieselbe Kandidatengrenze für den Fall
  eines manuell veränderten Manifests.
- `model_build=passed` wird bereits beim Schreiben abgewiesen, solange keine
  genehmigte Form-Entscheidung mit Evidenz im Manifest vorliegt; QA bleibt damit
  nicht nur nachgelagert, sondern auch beim Stufenübergang fail-closed.
- `qa-report.json` schreibt zusätzlich strukturierte `next_actions`: aktuell
  zuerst Formentscheidung, danach Modellstufe und anschliessend Release-QA. Damit
  ist der offene Pfad maschinenlesbar und bleibt auch im MCP-Ergebnis sichtbar.
- CLI und MCP erzwingen für stdin/stdout/stderr jetzt UTF-8; damit bleiben deutsche
  Gate-Meldungen auch unter Windows im stdio-Transport unverfälscht. Der lokale
  Plugin-Testlauf bestätigt diesen Vertrag mit 15/15 Tests.
- Das QA-Gate unterscheidet nun sauber zwischen `pending/not_reviewed`,
  `rejected`, veränderter Evidenz und `approved/ok`; ein noch nicht ausgeführter
  Form-Review wird nicht mehr irreführend als Hashfehler gemeldet.
- Das vollständige Anforderungs-/Evidenzaudit liegt unter
  `Modelle/Exports/umr-studio/ocelot/native-v2-e2e-20260920/evidence/completion-audit-20260920.md`
  und ist selbst als Evidenz der fail-closed Release-QA-Stufe manifestiert.
- Der Plugin-Schnellstart ist zusätzlich in `plugins/umr-studio/README.md`
  dokumentiert: lokale CLI-/MCP-Befehle, `confirm_write=true`, UTF-8-stdio,
  Etappen-Gates und die bewussten Generator-/GeckoLib-Grenzen.
- Die projektweite UMR-Fokusgruppe für BBModel, UMSKIN1, Formvergleich und
  Client-Review-Runner besteht mit `12 passed`; sie ergänzt die 15 Plugin-Tests.
- Der reproduzierbare Smoke-Runner `plugins/umr-studio/scripts/verify_workflow.ps1`
  läuft vollständig durch und bestätigt `UMR_STUDIO_WORKFLOW_SMOKE_PASS` bei
  weiterhin blockiertem Form-Gate. Er vergleicht zusätzlich die gehashte
  Kandidaten-/Runtime-Ressource, Textur und den echten Clientlog mit der
  gespeicherten Client-QA-Evidenz (`client-evidence PASS`) und erzwingt als
  Guardrails Minecraft `1.20.1`, GeckoLib `4.8.4`, keine Cloud-/Paid-Generatoren
  und keine externen MCP-Server.

## Nächster Arbeitsauftrag

1. V1 und V2 in den identischen Front-/Seiten-/Rücken-/Perspektivansichten gegen die Referenz auswerten. V2 hat zusätzlich Änderungen an Kopf/Kiefer und mehreren Bein-/Pfotenbesitzern; der Änderungsumfang muss deshalb zuerst getrennt geprüft werden. Nur wenn die Hypothese ohne Nebenverschlechterung trägt, darf sie als Formbasis für die Oberfläche dienen; sonst bleibt sie verworfen.
2. Die vom Doctor gemeldeten fehlenden Module `numpy` und `nbtlib` als Umgebungsblocker dokumentiert halten oder nur nach expliziter Freigabe lokal beheben; keine Cloud-Abhängigkeit hinzufügen.
3. Den neuen native-v3-Bogen unter
   `Modelle/Exports/umr-studio/ocelot/native-v3-form-20260920/evidence/form-comparison-v3-vs-v2.png`
   sowie `native-v3-sixview-review.png` menschlich entscheiden; den
   `form-review-v3-ledger.md` als Prüfprotokoll verwenden. Die Entscheidung wird
   reproduzierbar mit dem neuen Form-Gate eingetragen, zum Beispiel:
   `python plugins/umr-studio/scripts/umr_studio.py form-review --candidate Modelle/Exports/umr-studio/ocelot/native-v3-form-20260920 --decision approve|reject --reviewer <name> --rationale "<Begründung>" --evidence Modelle/Exports/umr-studio/ocelot/native-v3-form-20260920/evidence/form-comparison-v3-vs-v2.png --evidence Modelle/Exports/umr-studio/ocelot/native-v3-form-20260920/evidence/native-v3-sixview-review.png --evidence Modelle/Exports/umr-studio/ocelot/native-v3-form-20260920/evidence/form-review-v3-ledger.md`.
   Alle angegebenen Evidenzdateien müssen innerhalb dieses Kandidatenordners
   liegen.
   Ohne diese Entscheidung bleibt `form_review.status=pending` und
   `form_approved`/die Promotion gesperrt.
4. Bei Freigabe die gewählte Form in eine isolierte Surface-/Rig-Kandidatenstufe
   übernehmen und die Release-QA neu ausführen. Bei Ablehnung eine neue
   `native-v3-form-*`-Hypothese bauen; beide Wege lassen Runtime und Promotion
   bis zu einem erneuten vollständigen QA-Nachweis unverändert gesperrt.
