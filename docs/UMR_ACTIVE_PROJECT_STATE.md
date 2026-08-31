# UMR – aktive Projekt-Wahrheit

Stand: 29. August 2026. Diese Datei verhindert, dass ein alter Worktree oder ein komprimierter Chatverlauf mit dem aktiven Spielstand verwechselt wird.

## Aktiver Entwicklungsfokus: Basis-UMR

UMR reworkt zuerst alle Mobs als eigenständig interessante, ausgewogene Minecraft-Mobs mit Animationen, Angriffen, Geräuschen, Effekten und normalem Loot. Dieses Basis-Spiel funktioniert ohne zusätzliche Quest-, Loyalitäts- oder Endgame-Systeme.

Der spätere Weltmodus **Further Endgame** ist spezifiziert, aber noch nicht aktiviert. True-Rüstungen, Pfadkronen, Tripo-Ausrüstung, Altarquests, NPC-Questlinien, Arena-Dimensionen, eigene Endgame-Advancements und der Weltwahl-Schalter bleiben pausiert. Die verbindliche Trennung steht in `docs/superpowers/specs/2026-08-29-umr-core-further-endgame-separation-design.md`.

Aktuell verifizierte Basis:

- `python tools/verify_umr_project_truth.py`: `UMR_PROJECT_TRUTH_PASS`
- 90 fokussierte Basis-UMR-, Mob-Qualitäts- und Release-Vertragstests: bestanden
- `python tools/umr_core/audit.py --write`: `UMR_CORE_AUDIT_PASS mobs=22 pass=203 review=83 fail=0`
- `python tools/umr_core/slime_equipment_sim.py --seed 90641 --spawns-per-case 100000 --write`: `SLIME_EQUIPMENT_SIM_PASS`
- Vollständige aktuelle Suite: 578 bestanden, 4 bewusst übersprungen, 0 Fehler

Die aktuelle Slime-Ausrüstung gehört zur Basis-UMR: gewöhnliche grosse Slimes können Leder-, Ketten- oder Eisenausrüstung tragen; die seltene goldene Variante nur Gold oder Diamant. Erlaubte Waffen sind Schwert, Axt und Hacke. Material-Enchantability und lokale Schwierigkeit bestimmen die Verzauberung, und ausgerüstete Gegenstände bleiben seltene Drops. Die statistische Evidenz liegt in `Modelle/Exports/model_qa/slime_equipment_distribution.json`.

Die Ausrüstungsdarstellung wurde zusätzlich im echten Forge-Client mit einem vollständigen Eisen-Set und einer Eisenaxt geprüft. Die fünf verkleinerten Anzeigen liegen als feste vertikale Körperanker an der transparenten Slime-Oberfläche, folgen Blickrichtung und Sprungbewegung und verwenden keine zeitabhängige Rotation mehr. Der Clientlauf deckte zuvor schwebende Y-Anker und zu grosse beziehungsweise zu tiefe Z-Anker auf; beide Abweichungen besitzen nun automatisierte Regressionstests.

Verbindliche Reihenfolge der nächsten, separat geplanten Pakete:

1. Slime-Familie: Verhalten, Drops, Animationen und Geräusche
2. Land-Mobs vollständig reworken
3. Wasser-Mobs vollständig reworken
4. Helping Allay und weitere Utility-Mobs abschliessen
5. Corrupted Silverfish, Soul Endermite und Void-Inhalte ordnen
6. Boss-Kandidaten zwischen Basis-UMR und Further Endgame klassifizieren
7. Basis-Advancements, Loot und Release-Abnahme

Jedes Folgepaket startet aus konkreten `review`- oder `fail`-Einträgen in `Modelle/Exports/model_qa/umr_core_audit.json`. Ein Modell wird nicht nur aufgrund eines alten Screenshots erneut generiert.

## Wahrheitsreihenfolge

1. Tatsächlich geladene Laufzeitressourcen im aktuellen Worktree
2. Aktueller Branch, Git-Status und ausführbarer Prüfer
3. Freigegebene Spezifikationen und Pläne dieses Worktrees
4. Alte Branches, andere Worktrees, Webseiten-Vorschauen und Screenshots
5. Chat-Erinnerung

Vor jeder Modellarbeit:

```powershell
python tools/verify_umr_project_truth.py
git branch --show-current
git status --short
```

## Aktiver Corrupted Silverfish

- Kanonischer Arbeitsstand: Branch `feature/corrupted-silverfish-v3`
- Geometrie: `src/main/mobs/endermite/resources/assets/usless_mobs/geo/corrupted_silverfish.geo.json`
- Mesh: `src/main/mobs/endermite/resources/assets/usless_mobs/meshes/entity/corrupted_silverfish.mesh`
- Animation: `src/main/mobs/endermite/resources/assets/usless_mobs/animations/corrupted_silverfish.animation.json`
- Textur: `src/main/mobs/endermite/resources/assets/usless_mobs/textures/entity/corrupted_silverfish.png`
- Das aktive Spielmodell ist ein animiertes, texturiertes Tripo-Mesh mit GeckoLib-Bones und einem eigenen Triangle-Mesh-Renderer.
- Laufzeit-Signatur: **8 Bones, 0 Cubes, 7 Mesh-Regionen, 101,723 Dreiecke, 4096 × 4096 Textur**.
- Regionen: `body`, `leg_front_left`, `leg_front_right`, `leg_middle_left`, `leg_middle_right`, `leg_rear_left`, `leg_rear_right`.
- Das alte 11-Cube-Modell in anderen Worktrees ist nicht das aktive Spielmodell.

## Verbindliche Pipeline für weitere Mobs

Die vollständigen Tripo-Exporte und 4K-Texturen bleiben als Qualitätsquellen erhalten. Für das Spiel werden UV-erhaltend vereinfachte Dreiecksmeshes mit höchstens 110’000 sichtbaren Dreiecken verwendet:

`Tripo-Export -> archivierte 4K-Quelle -> UV-erhaltendes Performance-Mesh -> binäres Laufzeit-Mesh -> GeckoLib-Bones -> eigener Mesh-Renderer -> Spielprüfung`

Keine automatische Umwandlung in ein Würfelmodell, ausser Andrin verlangt dies ausdrücklich. Die Optimierung muss die Dreiecksoberfläche, UVs, Materialien und 4096 × 4096-Albedo behalten. Eine Webseiten-Vorschau gilt erst dann als übernommen, wenn ihr Export als Quelle archiviert und das davon abgeleitete Laufzeitmesh mechanisch nachgewiesen ist.

Freigegebene Grundlagen:

- `docs/superpowers/specs/2026-08-20-remaining-mobs-tripo-design.md`
- `docs/superpowers/plans/2026-08-20-living-boss-tripo-pilot.md`

Reihenfolge der noch zu bearbeitenden Mobs:

1. Living Boss
2. Frost Stray
3. Web Cave Spider
4. Coral Drowned
5. Octopus
6. Witch Boss
7. Living Bat
8. Rooted Husk

Nicht Teil dieser Liste: Slimes, Corrupted Silverfish, Endermite, Rüstungen und Kronen.

## Aktiver Eisbär v1

- Eigene Entität: `usless_mobs:living_polar_bear`; kein Vanilla-Renderer-Austausch.
- Eigene Hitbox: 1,90 × 1,40 Blöcke; sie umschliesst die gemessene sichtbare Körperlänge von ungefähr 1,90 Blöcken.
- Qualitätsquelle: `Modelle/Exports/polar_bear_v1/source/polar_bear_textured_4k.glb`; Laufzeitquelle: `polar_bear_runtime_optimized_4k.glb`.
- Laufzeit-Signatur: **6 Regionen, 0 Cubes, 84’682 Dreiecke, 4096 × 4096 Textur**. Die UV-erhaltende Optimierung reduzierte 684’939 Quelldreiecke auf 95’888; die Zusammenhangsprüfung entfernte daraus zusätzlich die abgetrennte Fremdkomponente mit 11’206 Dreiecken.
- Animation: kontinuierliche Lauf- und Kopfverformung ohne offene Schnitte zwischen den ungewichteten Tripo-Regionen.
- Das eigene Spawn-Ei, eigene zusammengesetzte Geräusche und bestehende Bärenklauen-/Halsketten-Spielmechaniken sind angebunden.

## Aktiver Axolotl v1

- Eigene Entität: `usless_mobs:living_axolotl`; kein Vanilla-Renderer-Austausch.
- Eigene Hitbox: 1,35 × 0,65 Blöcke, abgeleitet aus dem länglichen Z-Achsen-Verhältnis des Exportmodells.
- Qualitätsquelle: `Modelle/Exports/axolotl_v1/source/axolotl_textured_4k_v6_user_export.glb`; Laufzeitquelle: `axolotl_runtime_optimized_4k.glb`.
- Tripo-Projekt: `307f00c8-0017-482a-a470-e0feb829d659`.
- Laufzeit-Signatur: **7 Regionen, 0 Cubes, 98’535 Dreiecke, 4096 × 4096 Textur**.
- Das geprüfte Exportmodell blickt nach **+Z**: Das breite Gesicht und die sechs Kiemenäste liegen vorne, der schmal zulaufende Schwanz nach **-Z**. Der Renderer fügt deshalb keine irrtümliche 180°-Drehung hinzu.
- Gewichtetes Laufzeit-Rig: **24 Bones und 63’447 gewichtete Vertices**. Es besitzt einen unabhängigen Kopf, drei Schwanzsegmente, vier getrennte dreiteilige Beine sowie sechs einzeln animierbare Kiemenäste. Weiche Gewichtsübergänge bewahren die vollständige Oberfläche ohne gespaltene Füsse oder offene Nähte.
- Animation: diagonaler Vierbeingang an Land, paddelnde Beine und dreistufige Schwanzwelle im Wasser, unabhängiges Kiemenflattern, begrenztes Kopf-Tracking und ein Bissvorstoss nach +Z.
- Eigenes Spawn-Ei, deutsche/englische Namen, Registry, Attribute und Exaktrenderer sind angebunden.
- Das gewichtete Modell wurde in Blockbench mit vollständiger 4K-Textur, geschlossenem Körper und sichtbarer 24-Bone-Hierarchie geprüft. Der Rig-Audit besteht mit **98’535 Flächen und 0 freigegebenen Nähten**; automatische Tests und Java-Kompilierung sind grün. Die frühere ungewichtete Laufzeitversion hatte den Spieltest bestanden, die neue Bone-Animation benötigt vor einer Release-Freigabe noch den abschliessenden Clienttest.

## Aktiver Ozelot v1

- Eigene Entität: `usless_mobs:living_ocelot`; Vanilla-Ozelots und ihr Renderer bleiben unverändert.
- Eigene Hitbox: 1,45 × 0,90 Blöcke, abgeleitet aus der gemessenen sichtbaren Körperlänge von 23,2 Modellpixeln.
- Qualitätsquelle: `Modelle/Exports/ocelot_v1/source/ocelot_textured_4k.glb`; Laufzeitquelle: `ocelot_runtime_optimized_4k.glb`.
- Tripo-Projekt: `b3347f03-f887-448b-a491-783bfc546935`.
- SHA-256 der unveränderten GLB-Quelle: `5EFB7EB9F75494BE92C695C55A414D038666B21595E44DEA15626722B4A5699D`.
- Laufzeit-Signatur: **7 Regionen, 0 Cubes, 101’058 Dreiecke, 4096 × 4096 Textur**. Das vollständige Original bleibt archiviert; das Spiel verwendet die UV-erhaltende Performance-Version.
- Regionen: `body`, `head`, `tail`, `leg_front_left`, `leg_front_right`, `leg_rear_left`, `leg_rear_right`.
- Animation: kontinuierliches Positionsfeld für gegenläufige Beine, Sprungstreckung, Kopfbewegung und Schwanz-Gegensteuerung, damit keine sichtbaren Schnitte zwischen ungewichteten Tripo-Regionen entstehen.
- Eigenes Spawn-Ei, deutsche/englische Namen, Registry, Attribute und Exaktrenderer sind angebunden. Die bestehende Besitzer-, Zielmarkierungs-, Teleport- und Sprungangriffsmechanik gilt ausschliesslich für die neue Entität.
- Automatische Mesh-, Hitbox- und Entity-Prüfungen sind mit **40/40 Tests** bestanden; `compileJava` ist erfolgreich.
- Der frische `runClient`-Durchlauf bestätigt Registry/Summon, vollständige Textur, geschlossene Vorder- und Seitenansicht, Bodenlage und die registrierte Hitbox ohne Renderausnahme. Die abschliessende Prüfung mit normaler aktiver KI und einem Hühnerziel zeigt Lauf-/Schleichhaltung, diagonal gegenläufige Beine, gestreckte Sprungpose und Schwanz-Gegensteuerung; die frühere `NoAI`-Diagnose ist damit nicht mehr der einzige visuelle Nachweis.

## Aktueller Politurstand der restlichen Tripo-Mobs

- Living Boss: Das Laufzeit-Mesh übernimmt exakt den texturierten 4K-Retopo-Export mit **97’428 Dreiecken**. Körper und vier Beine verwenden eine kontinuierliche quadrupede Laufverformung statt getrennter, aufreissender Knochenrotationen. Der Renderer skaliert die sichtbare Form nun auf ungefähr **3,63 Blöcke** maximale Ausdehnung; die dazu passende Boss-Hitbox misst **3,70 × 2,95 Blöcke** und der Schattenradius 1,45. Ein frischer Client mit `F3+B` bestätigt, dass die vergrösserte Form innerhalb der Hitbox steht und mit den Füssen am Boden endet.
- Frost Stray: Die vollständige Qualitätsquelle `frost_stray_textured_4k_v3_candidate.glb` bleibt archiviert; das aktive `frost_stray_runtime_optimized_4k.glb` besitzt **98’103 Dreiecke** und dieselbe 4096 × 4096-Textur. Der regenerierte Export stimmt bereits mit der Minecraft-Vorwärtsachse überein und benötigt keine 180°-Korrektur. Die sichtbaren Mesh-Arme wechseln bei aggressiver KI in eine Bogen-Zielpose, während das vorhandene `ItemInHandLayer` den Bogen rendert. Die gemessene Form füllt 99–100 % der registrierten **1,10 × 1,95-Blöcke-Hitbox**. Umgebung, Treffer, Tod und Eis-Salve verwenden eine eigene vierteilige Frost-Klangfamilie.
- Web Cave Spider: Das Laufzeit-Mesh enthält exakt **97’234 Dreiecke**, 4096 × 4096 Textur und acht Beinregionen. Eine kontinuierliche diagonale Achtbein-Laufverformung bewegt die Beinspitzen stark und fällt am Körper weich auf null ab, damit keine Schnitte zwischen ungewichteten Tripo-Regionen entstehen. Die frühere 0,70-Block-Darstellung wurde mechanisch als zu klein erkannt: Der Renderer skaliert das exakte Mesh nun auf **1,26 Blöcke sichtbare Breite**, die passende Registry-Hitbox misst **1,30 × 0,56 Blöcke**, und der Schatten wurde gemeinsam auf 0,65 angepasst. Umgebung, Treffer, Tod und Netzangriff besitzen eine eigene vierteilige Web-/Chitin-Klangfamilie; Vanilla-Spinnen bleiben unverändert. Ein frischer Client mit `F3+B` bestätigt die geschlossene Geometrie, Bodenlage und passende Hitbox. Bei Nacht verliess der Spider seine Ausgangsposition, verfolgte den Spieler und führte seinen Nahkampfangriff samt Effekten erfolgreich aus. Die gezielten Mesh-/Renderer-/Soundtests und der vollständige Build sind grün.
- Coral Drowned: Die vollständige Benutzerquelle `coral_drowned_textured_4k_v5_user_export.glb` bleibt archiviert; das aktive `coral_drowned_runtime_optimized_4k.glb` besitzt **102’563 Dreiecke**, sechs Regionen und dieselbe 4096 × 4096-Textur. Der regenerierte Export stimmt bereits mit der Minecraft-Vorwärtsachse überein und benötigt keine 90°-Rendererrotation. Die kontinuierliche Humanoid-Verformung bewegt Arme und Beine im Wasser; im aggressiven Zustand wechseln die sichtbaren Mesh-Arme zusätzlich in die Angriffsstellung. Die gemessene Form bleibt innerhalb der registrierten **1,40 × 1,95-Blöcke-Hitbox**. Umgebung, Treffer, Tod und Korallen-Surge besitzen eine eigene vierteilige Unterwasser-/Korallen-Klangfamilie.
- Octopus: Das Laufzeit-Mesh übernimmt exakt `Modelle/Exports/octopus_v1/tripo_export/octopus_tripo_textured_4k_20260821.glb` (SHA-256 `53F93DA6502FB4BD13F0255529C8BF41DB077E8401305188E5558C27D4B885E9`) mit **95’946 Dreiecken**, neun Regionen und unveränderter 4096 × 4096-Textur. Ein kontinuierliches positionsbasiertes Achtarm-Feld verformt alle Regionen nahtlos und unterscheidet Schwimmen, Tarnung/Lauerstellung, Greifen, Tintenstoss und Objektinteraktion; dadurch entstehen an den ungewichteten Tripo-Grenzen keine Schnitte. Der Quetschzustand skaliert die sichtbare Form nun auf 0,49 × 0,55 × 0,49 und passt damit zur synchronisierten kleinen Hitbox von 0,62 × 0,48 Blöcken. Die fokussierten Exact-Mesh-, Entity- und Rendererprüfungen sowie `compileJava` sind grün. Ein frischer `runClient`-Durchlauf bestätigt die vollständige 4K-Textur, acht sichtbare Arme, die laufende Armdeformation und den vorhandenen Tinten-/Blindheitseffekt.
- Witch Boss: Das Laufzeit-Mesh übernimmt exakt `Modelle/Exports/witch_boss_v1/tripo_export/witch_boss_tripo_textured_4k_20260821.glb` (SHA-256 `11971F35F411A9D850B0A7218936BBD026DE0F93B117078FD0719F15905917EC`) mit **89’610 Dreiecken**, sechs Regionen und unveränderter 4096 × 4096-Textur. Kopf, Arme und Beine verwenden nun die kontinuierliche Humanoid-Verformung statt einer starren Ganzkörperbewegung; gemeinsame Tripo-Grenzen bleiben dabei geschlossen. Der fokussierte Regressionstest und `compileJava` sind grün. Ein frischer Client bestätigt das vollständige Mesh, die korrekte Textur, aktive Verfolgung sowie die bereits vorhandenen Fluch-, Hasen- und Jagdhundphasen.
- Living Bat: Das Laufzeit-Mesh übernimmt exakt `Modelle/Exports/living_bat_v1/tripo_export/living_bat_tripo_textured_4k_20260821.glb` (SHA-256 `6F16BFADBB675D602ACC506E72CF615310887CBFB6A5568A041A27702697CB93`) mit **99’081 Dreiecken**, sechs Regionen und unveränderter 4096 × 4096-Textur. Ein kontinuierliches Flügelfeld erzeugt kräftige symmetrische Schläge, nachgiebige Flügelspitzen, eine eingeklappte Ruhehaltung und leichte Kopfbewegung, ohne an den ungewichteten Regionengrenzen Schnitte zu öffnen. Eine eigene dreiteilige Klangfamilie kombiniert tiefe Fledermausrufe mit Blätter- und Wurzelgeräuschen für Umgebung, Treffer und Tod. Der Giftschlag mit nächtlicher Blindheit und Schwäche gehört nun ausschliesslich der dedizierten Living-Bat-Entität; Vanilla-Fledermäuse lösen ihn nicht mehr aus. Die fokussierten Regressionstests und `compileJava` sind grün; zwei Nahaufnahmen im frischen Client zeigen deutlich unterschiedliche Flügelstellungen bei unverändert geschlossener Texturfläche.
- Rooted Husk: Das Laufzeit-Mesh übernimmt exakt `Modelle/Exports/rooted_husk_v1/tripo_export/rooted_husk_tripo_textured_4k_20260821.glb` (SHA-256 `ACD61F812AB02DD4D8A106B95D6555AA1363164557E415DCB9F9EB1DB730B1E8`) mit **95’854 Dreiecken**, sechs Regionen und unveränderter 4096 × 4096-Textur. Kopf, Arme und Beine verwenden nun ebenfalls die kontinuierliche Humanoid-Verformung; bei aggressiver KI wechseln die Mesh-Arme zusätzlich in die Nahkampfangriffshaltung. Seine eigene dreiteilige Klangfamilie legt Wurzelboden-Knacken unter tiefe Husk-Stimmen. Der dedizierte Rooted Husk besitzt jetzt selbst den verwurzelnden Treffer: Hunger, Verlangsamung, eine kleine Selbstheilung, Sporen und hörbares Wurzelknacken; Vanilla-Husks erhalten diese UMR-Kombination nicht mehr. Die fokussierten Regressionstests und `compileJava` sind grün. Der frische Client bestätigt die breite Front, vollständige braun-grüne Textur, geschlossene Geometrie und aktive Eigenbewegung; der Husk verliess nach der Landung sichtbar seine Ausgangsposition.
- Die acht festgelegten Tripo-Kandidaten sind damit im Code und in der Laufzeit auf nahtlose Bewegungsfelder umgestellt. Die gemeinsame Grössen-, Hitbox-, Sound- und Effektpolitur läuft; Web Cave Spider, Frost Stray, Coral Drowned, Living Bat und Rooted Husk besitzen bereits ihre korrigierten dedizierten Verträge.

## Gemeinsame Boden- und Nahtkorrektur

- Sämtliche aktiven Exact-Mesh-Dateien verwenden dieselbe Minecraft-Bodenebene bei Modell-Y **24,0**. Der normale `LivingEntityRenderer` verankert diese Ebene bereits am Entity-Boden.
- Der frühere zusätzliche Versatz um die komplette Meshhöhe wurde entfernt; er war die gemeinsame Ursache dafür, dass Eisbär, Living Boss, Ozelot, Frost Stray und weitere Modelle über ihrer Hitbox schwebten.
- Nach individueller Modellskalierung hält nun ein skalenabhängiger Ausgleich exakt dieselbe Bodenebene fest. Dadurch sinken vergrösserte oder gequetschte Modelle weder ein noch schweben sie.
- Ungewichtete Tripo-Oberflächen werden über kontinuierliche Positionsfelder oder als geschlossene Wurzel bewegt. Dadurch bleiben gemeinsame Dreiecksgrenzen geschlossen und die zuvor sichtbaren Schnitte entstehen nicht erneut.
- Die Ozelot-Hitbox verwendet wieder die aus dem Mesh gemessene Länge von **1,45 × 0,90 Blöcken** statt des fehlerhaften Zwischenwerts 0,95 × 0,90.
- Zur Reduktion der CPU- und Garbage-Collector-Last bleibt die vollständige Oberflächenverformung innerhalb von 12 Blöcken aktiv. Weiter entfernte Entitäten zeigen dasselbe Performance-Mesh und dieselbe 4K-Textur statisch; der Renderer verwendet dabei eine wiederverwendete Normaleninstanz statt für jedes Dreieck ein neues Java-Objekt anzulegen.
- Die Vertex-Ausgabe und sämtliche nahen Verformungsfelder arbeiten nun ebenfalls mit wiederverwendeten Positions-, Kanten- und Normalenvektoren. Die vorherige Implementierung erzeugte pro sichtbarem Dreieck mehrere temporäre `Vector3f`-/`Vector4f`-Objekte; bei einem 734’000-Dreieck-Mob waren das mehrere Millionen kurzlebige Objekte pro Bild. Die neue Berechnung verwendet dieselben Matrizen, UVs, Normalen und Dreiecke ohne diese bildweisen Objektallokationen.
- Die Zusammenhangsprüfung über alle 14 aktiven Tripo-Quellen fand eine einzige grosse, räumlich abgetrennte Fremdkomponente: 49’098 Dreiecke im Eisbär-Export. Sie wird reproduzierbar entfernt. Die übrigen grossen Oberflächen sind zusammenhängend; kleine innere Allay-Komponenten bleiben als Kern-/Modelldetails erhalten.

## Vollständige Qualitätsprüfung vom 24. August 2026

- `python tools/verify_umr_project_truth.py`: bestanden; der aktive Corrupted-Silverfish-Spielstand besitzt weiterhin 8 Bones, 0 Cubes, 7 Regionen, 101’723 Dreiecke und eine 4096 × 4096-Textur.
- Gesamte Python-Suite nach der Performance-, Renderer- und Komponentenprüfung: **507 bestanden, 4 bewusst übersprungen, 0 Fehler**.
- Forge-Produktionsbuild: `BUILD SUCCESSFUL`; das neu erzeugte `usless_mobs-1.0.0-alpha.2.jar` enthält 14 Exact-Meshes und 14 zugehörige Exact-Texturen.
- Ein vollständig neu gestarteter Forge-Client lud die bestehende Modellgalerie mit `F3+B`. Die bereinigte Eisbär-Laufzeitressource zeigte keine seitlich schwebende Fremdkomponente mehr; die registrierten Hitboxen, Texturen und Boss-Skalierungen wurden geladen.
- `latest.log` und `debug.log` enthalten im frischen Lauf keine UMR-Render-, Mesh-, Textur-, Registry- oder Ressourcenfehler.
- Alle 14 aktiven Exact-Meshes liegen nun zwischen **84’682 und 102’845 Dreiecken**. Zusammen umfassen sie **1’362’210 Dreiecke und rund 78 MiB Meshdaten** statt zuvor 6’228’107 Dreiecken und 356,5 MiB. Das reduziert Geometrie- und Meshspeicher um ungefähr 78 %, ohne die 4K-Albedo zu verkleinern.
- Die 14 Laufzeittexturen benötigen als unkomprimierte 4096 × 4096-RGBA-Basisstufen weiterhin ungefähr **896 MiB** Grafikspeicher, mit vollständigen Mipmaps theoretisch rund **1,17 GiB**, sofern alle gleichzeitig geladen werden. Eine optionale 2K-Texturstufe wäre der nächste Schritt für Geräte mit wenig Grafikspeicher, ist aber nicht Teil dieser geometrischen Optimierung.
- Der neue Forge-Produktionsbuild ist erfolgreich und erzeugt ein **209,09-MiB-JAR** mit den 14 budgetierten Exact-Meshes und ihren 4K-Texturen. Eine neue visuelle Clientprüfung der Performance-Meshes ist noch offen; ältere Sichtprüfungen gelten nur für die archivierten Vollquellen.

## Vollständige Laufzeitprüfung vom 23. August 2026

- Im aktiven `runClient` wurden Corrupted Silverfish, Living Boss, Frost Stray, Web Cave Spider, Coral Drowned, Octopus, Witch Boss, Helping Allay, Living Squid, Living Glow Squid, Living Polar Bear, Living Axolotl, Living Ocelot, Living Bat und Rooted Husk einzeln mit `F3+B` geprüft.
- Die statische Prüfung bestätigt bei allen 15 Entitäten vollständige Texturen, geschlossene Oberflächen ohne sichtbaren Schnitt, korrekte Vorderseite sowie eine Form innerhalb der registrierten Hitbox. Die Bodenmodelle berühren im natürlichen Terrain die Bodenebene; Flug- und Wassermodelle wurden zusätzlich in ihrer passenden Umgebung geprüft.
- Living Squid und Helping Allay wirken in der Vorderansicht wegen ihrer länglichen Silhouette schmal. Die zusätzliche 90°-Seitenansicht bestätigt ihre tatsächliche Längsausdehnung. Eine anschliessende mechanische Vermessung deckte beim Helping Allay jedoch einen Registry-Fehler auf: Das sichtbare Mesh misst skaliert ungefähr **0,905 × 0,878 × 0,544 Blöcke**, während die frühere Hitbox unnötig **1,45 Blöcke** breit war. Die registrierte Hitbox ist deshalb auf **0,95 × 0,90 Blöcke** korrigiert. Ein Regressionstest vergleicht nun für alle exakten Laufzeit-Meshes die gemessenen Abmessungen direkt mit `ModEntities`, damit Bild, Modell und Hitbox nicht erneut auseinanderlaufen.
- Der Living Squid wurde im Wasser mit wieder aktivierter KI geprüft. Körper und Tentakel bleiben bei der Schwimmbewegung geschlossen und die unveränderte 4K-Textur bleibt korrekt auf dem Mesh.
- Die vollständige Python-Suite bestand anschliessend mit **439 bestandenen und 4 umgebungsbedingt übersprungenen Tests**. Der aktuelle Client-Log enthält keine fehlenden Modelle, Texturen, Animationen, GeckoLib- oder Registry-Fehler.

## Schutz vor Wiederholungsfehlern

- Niemals einen Dateipfad aus einem anderen Worktree als Beweis für den aktiven Spielstand verwenden.
- Vor einer Anzahl wie Cubes, Bones, Regionen oder Dreiecke immer den Prüfer ausführen.
- Bei Widerspruch gewinnt die mechanisch geprüfte Laufzeitressource.
- Der Worktree enthält absichtlich uncommittete Arbeit. Unverwandte Änderungen bleiben unangetastet.

## Bossgrössen- und Schwierigkeitsprüfung vom 24. August 2026

- King Slime bleibt der vollständig ausgebaute Referenzboss: dynamische Schleimgrösse **8**, **320 Basisleben**, konfigurierbare Lebens-, Schadens- und Geschwindigkeitsmultiplikatoren, mehrere Phasen, Telegraphen, Minions sowie gestufte Easy-/Normal-/Hard-Belohnungen.
- Living Boss bleibt bei der mechanisch bestätigten **3,70 × 2,95-Blöcke-Hitbox** und **220 Basisleben**. Das sichtbare 4K-Mesh füllt diese Hitbox zu ungefähr 98 Prozent; eine weitere Vergrösserung wäre geometrisch falsch. Wurzelwelle, Bodenbruch, Käfig, Heilrhythmus, Wurzelpuls, Dornenkonter, Spinnen und Wurzelgeister verwenden nun ein gemeinsames dreistufiges Schwierigkeitsprofil.
- Witch Boss bleibt bei der exakt passenden humanoiden **1,15 × 1,95-Blöcke-Hitbox** und **155 Basisleben**. Ihre Bosswirkung entsteht aus Flüchen, Giftflächen, Heiltrank, Geistern, Ausweichmanöver und Hasenjagd statt aus einer künstlich übergrossen Trefferfläche. Sämtliche Angriffspausen, Spezialschäden, Geisterzahlen, Jagdhunde und Belohnungen verwenden nun ebenfalls drei getrennte Stufen.
- Das gemeinsame Profil setzt Spezial- und Nahkampfschaden auf **72 % / 100 % / 130 %**, Cooldowns auf **125 % / 100 % / 78 %**, Living-Beschwörungsgrenzen auf **2 / 4 / 6**, Witch-Geister auf **1 / 2 / 3**, Jagdhunde auf **2 / 3 / 4** und Belohnungsstufen auf **0 / 1 / 2** für Easy / Normal / Hard.
- Jagdhunde besitzen jetzt eine endliche Laufzeit und werden entfernt, sobald ihre Besitzer-Witch nicht mehr existiert. Tod, Entfernung, Dimensionswechsel, Logout oder Ablauf beenden die Hasenform und stellen die normale Spielergrösse wieder her.
- Der Giant-Squid-Boss ist inzwischen eine eigene aktive Laufzeitentität mit Registry, Attributen, Bossleiste, vier Kampfphasen, Telegraphen, schwierigkeitsabhängigen Werten, persistentem Ruinenbezug und eigenem Exact-Mesh-Renderer. Er ersetzt weder den normalen Squid noch dessen KI.

## Projektweite Integritätsprüfung vom 24. August 2026

- Registrierungen, Attribute, Renderer, Spawn-Eier, Itemmodelle, Sprachdateien, Exact-Meshes, Texturen, Sounds und der letzte Client-Log wurden erneut gegeneinander geprüft. Der Client-Log enthält keine fehlenden UMR-Modelle, Texturen, Animationen oder Registryeinträge.
- Sämtliche Runtime-JSON-Dateien sind syntaktisch gültig, keine Runtime-Ressource ist leer und alle geprüften PNG-Dateien lassen sich vollständig dekodieren.
- Der vollständige Forge-Build verarbeitet Ressourcen, erstellt und reobfuskiert das Mod-JAR erfolgreich. Das erzeugte JAR enthält 1’139 eindeutige Einträge ohne Duplikate; die Exact-Meshes und 4K-Texturen sind enthalten.
- Die beiden verbliebenen veralteten `ResourceLocation`-Konstruktoren des Corrupted Silverfish verwenden nun `ResourceLocation.tryBuild`. Der absichtlich nötige Forge-1.20.1-`onPlace`-Override des Living Crystal Blocks ist lokal dokumentiert und gezielt von der direkten-Aufruf-Deprecation ausgenommen.
- Die vollständige Python-Suite besteht auf diesem Stand mit **448 bestandenen und 4 umgebungsbedingt übersprungenen Tests**. Java kompiliert auch mit aktiviertem Deprecation-Lint ohne projektinterne Warnung.
- Die verbleibende Gradle-9-Warnung entsteht innerhalb von ForgeGradle 6.0.47. Sie gehört nicht zum UMR-Quellcode und kann für Minecraft Forge 1.20.1 nur durch eine separate Loader-/Buildsystemmigration entfernt werden.

## Laufzeit-Crashprüfung vom 24. August 2026

- Ein frischer `runClient`-Durchlauf mit fallengelassenen Gegenständen reproduzierte einen echten GeckoLib-Absturz: `TalismanGlowLayer` übergab vollständig transparente Glowmasken an `AutoGlowingGeoLayer`, das mindestens ein sichtbares Pixel verlangt.
- `celestial_talisman_geo_glowmask.png` und `living_talisman_geo_glowmask.png` enthalten nun ausschliesslich ausgewählte helle Akzentpixel ihrer vorhandenen Basistexturen und sind nicht mehr leer. Ein neuer Regressionstest prüft alle drei Talisman-Glowmasken auf korrektes PNG-Format, 32 × 32 Pixel und mindestens ein sichtbares Pixel.
- Der anschliessende vollständige Clientlauf lud die Welt, Entitäten und fallengelassenen Gegenstände ohne erneuten Glowmask-Absturz. Repräsentative `F3+B`-Kontrollen bestätigten Living Boss, Witch Boss, Helping Allay, Living Glow Squid, Living Polar Bear, Web Cave Spider und Octopus innerhalb ihrer Hitboxen; der Living Boss steht auf dem Boden und füllt seine Boss-Hitbox aus.
- Der Client wurde über `Save and Quit to Title` sauber beendet; `runClient` endete mit `BUILD SUCCESSFUL`. Der aktuelle Log enthält weder die frühere `Invalid glow layer texture`-Ausnahme noch fehlende UMR-Modelle, Texturen, Animationen oder Registryeinträge.
- Die vollständige Python-Suite besteht danach mit **450 bestandenen und 4 umgebungsbedingt übersprungenen Tests**. Der vollständige Forge-Build samt Reobfuskierung des Mod-JARs ist erfolgreich.

## Modell- und Ocean-Worldgen-Prüfung vom 24. August 2026

- Blockbench Desktop wurde mit `Corrupted Silverfish v5 Tripo Animated.bbmodel` geöffnet. Das vorhandene `.bbmodel` zeigt die 4096 × 4096-Textur und das zusammenhängende Referenzmodell korrekt. Die installierte Blockbench-Instanz kann die aktiven Tripo-GLBs ohne zusätzliches Import-Plugin nicht direkt öffnen; sie meldet bei `axolotl_textured_4k_v2.glb` ausdrücklich ein nicht unterstütztes Format. Deshalb bleiben Exact-Runtime-Tests und der Forge-Client die Wahrheit für die 14 GLB-basierten Laufzeitmodelle.
- Die fokussierte Gesamtprüfung bestand mit **72/72** Exact-Runtime-/Komponentenprüfungen sowie **45/45** Projekt-Truth-, Renderer-, Ausrichtungs-, Grössen- und Hitbox-Verträgen. Der aktuelle Client lud die Modellgalerie ohne UMR-Mesh-, Textur- oder Registryfehler; der dokumentierte Überblick liegt in `run/screenshots/2026-08-24_22.59.53.png`.
- Die UV-/Texturprüfung bestätigt bei 13 Modellen eine vollständige 1:1-Übernahme. Beim Eisbären werden ausschliesslich die bereits verifizierten **49’098** Dreiecke der schwebenden Fremdkomponente entfernt: 684’939 Quelldreiecke, 635’841 Runtime-Dreiecke, identischer 4K-Pixelhash und exakte UVs aller behaltenen Flächen. Der Prüfer erlaubt jetzt genau diese im Report dokumentierte Entfernung und lehnt jede weitere Dreiecks-, UV- oder Texturabweichung weiterhin ab.
- TerraBlender Forge **1.20.1-3.0.1.10** ist eine verpflichtende BOTH-side-Abhängigkeit. `usless_mobs:deep_ocean` wird auf seltene Deep-Ocean-Oberflächenpunkte gelegt; `usless_mobs:big_underwater_cave` wird auf unterirdische Deep-Ocean-Klimapunkte gelegt. Die Region ersetzt weder Vanilla-Noise-Settings noch andere Overworld-Biome.
- `worldgen.oceanBiomeRegionWeight` ist als Common-Config von 0 bis 10 definiert, Standard 1. Der Wert 0 deaktiviert die Registrierung der UMR-Ocean-Region.
- `usless_mobs:big_underwater_cave` erzeugt begrenzte Ellipsoidkammern mit horizontal 10–18 und vertikal 6–10 Blöcken Radius. Der Generator arbeitet mindestens 14 Blöcke unter dem Meeresspiegel, ersetzt weder Bedrock noch Block-Entities und füllt geeigneten Innenraum mit Wasser; Prismarin, Kalzit, Dark Prismarine und seltene Sea Lanterns bilden Navigationspunkte.
- Eine vollständig frische Creative-Welt wurde mit dem neuen Stand erzeugt und bis ins Spiel geladen. `latest.log` bestätigt `Registered region usless_mobs:ocean_region` und die erfolgreiche TerraBlender-Initialisierung des Overworld-Biome-Sources ohne UMR-Ressourcenfehler. Der Client wurde danach über `Save and Quit to Title` sauber beendet.
- `python -m pytest tools/tests/test_ocean_worldgen.py -q`: **5 bestanden**. Die zusätzlichen Diagnose-Regressionstests bestehen mit **3 bestanden**. `python tools/verify_umr_project_truth.py` bleibt grün. Der abschliessende Forge-Produktionsbuild ist `BUILD SUCCESSFUL`.
- Die Ancient Whale Ruin wurde in einer frischen Welt per `/locate structure usless_mobs:ancient_whale_ruin` bei ungefähr `-480/-448` gefunden und im echten Client kontrolliert. Ein anschliessender read-only Anvil-Scan derselben gespeicherten Welt weist beide UMR-Biome direkt in den tatsächlich erzeugten Chunkdaten nach: `usless_mobs:big_underwater_cave` liegt im geprüften Bereich auf Y **-64 bis 23**, `usless_mobs:deep_ocean` auf Y **28 bis 47**. Damit sind Untergrund- und Oberflächenklimapunkte getrennt gespeichert und nicht nur registriert.
- Die erzeugte Big Underwater Cave um ungefähr `-494/-25/-405` enthält in ihrer geprüften Kammer **4’897 Wasserblöcke**, **14 Prismarin**, **2 Dark Prismarine**, **8 Kalzit** und **1 Sea Lantern**. Der echte Client lud den Spieler an diesem Punkt in die überflutete Prismarinkammer und zeigte dort einen lebenden Unterwasser-Mob. `latest.log` enthält dabei keine UMR-Worldgen-, Biome-, Registry-, Modell- oder Texturfehler; nur die bekannte bedeutungslose Realms-Authentifizierungsinformation. Der Client speicherte sauber und `runClient` endete mit `BUILD SUCCESSFUL`.
- Minecrafts eigener `locate biome`-Befehl bestätigt beide Registrierungen zusätzlich im lokalen Dedicated-Server-Lauf: `usless_mobs:deep_ocean` wurde bei `[-256, 64, -1776]` in **1’785 Blöcken** Entfernung gefunden, `usless_mobs:big_underwater_cave` bei `[-192, 0, 208]` in **465 Blöcken** Entfernung. Der Serverlog misst dafür 1’420 ms beziehungsweise 73 ms. Der Server wurde danach über seinen normalen `stop`-Befehl gespeichert, `runServer` endete mit `BUILD SUCCESSFUL`, und die temporäre lokale RCON-Konfiguration wurde vollständig zurückgesetzt.

## Ancient Whale Ruin und Giant Squid vom 25. August 2026

- `usless_mobs:ancient_whale_ruin` ist eine registrierte, auffindbare Struktur für `usless_mobs:deep_ocean`. Ihr prozedurales, chunk-sicher begrenztes Stück misst 49 × 17 × 45 Blöcke und enthält eine überflutete Prismarinruine, zwei grosse Wal-Skelette aus Knochenblöcken, Durchgänge, Beleuchtung und sieben geschützte Goldblöcke im Zentrum.
- Der erste Abbauversuch eines zentralen Goldblocks aktiviert genau einen persistenten Encounter. Die Struktur-ID, Aktivierung, Boss-UUID und der Siegzustand werden als `SavedData` gespeichert. Bis zum Sieg bleiben die Goldblöcke geschützt; danach sind sie normal abbaubar.
- Die Aktivierung erzeugt Dunkelheit, Tinte, einen hörbaren Tiefenimpuls und eine einwärts gerichtete Strömung. Der Giant Squid besitzt eine 5,80 × 3,20-Blöcke-Hitbox, 360 Basisleben sowie die Phasen `STALKING`, `HUNT`, `RUIN_COLLAPSE` und `DESPERATION` mit angekündigten Tinten-, Greif-, Strömungs- und Dash-Angriffen.
- Der Boss verwendet das aus dem freigegebenen Squid-Quellmesh abgeleitete aktive Performance-Mesh mit **102’845 Dreiecken**, **4096 × 4096 Textur**, acht Armen und zwei langen Fangtentakeln. Die vollständige 734’627-Dreieck-Quelle bleibt archiviert. Er ist eine eigene Entität und verändert den normalen Living Squid nicht.
- `test_ocean_worldgen.py`, `test_ancient_whale_ruin.py`, `test_giant_squid_boss.py` sowie die Projekt-Truth-, Exact-Mesh- und Renderer-Verträge bestehen gemeinsam mit **55 bestandenen Tests**. `compileJava` und der vollständige Forge-Build sind erfolgreich.
- Eine frische Clientwelt sowie ein frischer Dedicated Server starteten mit der neuen Registry und TerraBlender bis zum vollständig geladenen Overworld ohne UMR-Worldgen-, Struktur- oder Entityfehler.
- Die Ruine wurde im Client 717 Blöcke vom Spawn entfernt gefunden. Der gespeicherte Chunk bestätigt sieben Goldblöcke auf Y 46 und **176 Knochenblöcke** in zwei getrennten Wal-Skeletten. Überflutete Prismarinräume, Innenwände und die zentrale Goldkammer waren sichtbar.
- Ein präziser Abbauversuch am Gold löste Dunkelheit, Tinten-/Strömungseffekte und die violette `Giant Squid`-Bossleiste aus. Nach vollständigem Beenden und erneutem Laden der Welt blieb der Encounter aktiv; `SavedData` enthielt weiterhin dieselbe Boss-UUID und `Defeated=0`.
- Für den Siegtest tötete ein ausschliesslich in der Wegwerf-Testwelt geladener temporärer Datapack den vorhandenen Boss über den normalen Minecraft-`kill`-Befehl. Der echte Entity-Tod setzte danach `Active=0`, `Defeated=1`, entfernte die Boss-UUID und liess die Bossleiste verschwinden. Der Datapack wurde unmittelbar danach wieder entfernt.
- Nach dem Sieg konnte ein zuvor geschützter Goldblock im Client abgebaut werden. Der anschliessende Anvil-Scan bestätigte **sechs** verbleibende Goldblöcke. Der komplette Locate-/Aktivieren-/Speichern-/Reload-/Besiegen-/Freigeben-Zyklus ist damit beobachtet und mechanisch bestätigt.

## Vollständige Entity-, Modell-, Animations- und Angriffsmatrix vom 25. August 2026

- Die Prüfung umfasst beide aktiven Registries: **22 lebende Entitäten** und **2 Projektil-/Item-Entities**. Neben den 20 Haupt-Entities sind damit auch Soul Endermite, Void Reaper und die geworfene Sense ausdrücklich erfasst.
- Für sämtliche registrierten Entities sind Renderer und lokalisierte Namen vorhanden; alle lebenden Entities besitzen registrierte Attribute. Alle 20 normal per Kreativinventar erzeugbaren Haupt-Mobs besitzen Spawn-Ei, Itemmodell und deutsche/englische Namen. Der Soul Endermite besitzt sein separates Spawn-Ei; der Void Reaper bleibt absichtlich an seinen Void-Beschwörer gebunden.
- Alle **14 aktiven Exact-Meshes** behalten ihre geprüften Dreiecke, UVs und Texturen. Ihre sichtbaren, individuell skalierten Abmessungen liegen innerhalb der registrierten Hitboxen. Die zusätzliche Giant-Squid-Kombination aus 1,80-facher Exact-Layer-Skalierung und 2,23-facher Boss-Skalierung ergibt aus dem verifizierten 22,4-Pixel-Quellspan ungefähr **5,62 sichtbare Blöcke** innerhalb der 5,80 × 3,20-Blöcke-Hitbox.
- Beim Helping Allay wurde ein echter Laufzeitfehler gefunden: Die vorhandene Aktionslogik berechnete Posen, der Renderer ersetzte sie jedoch immer durch `BonePose.ZERO`. Das exakte Mesh verwendet nun ein kontinuierliches, positionsbasiertes Bewegungsfeld für Flügel, Arme, Kopf und Seelenkern. Dadurch funktionieren Teleport-, Schild-, Heil-, Enthüllungs- und Bindungsaktionen ohne Risse an ungewichteten Tripo-Regionsgrenzen. Ab 12 Blöcken bleibt die statische Exact-Mesh-LOD aktiv.
- Die vollständige Angriffsmatrix klassifiziert **16 feindliche beziehungsweise Boss-Entities** mit eigenem Nahkampf-, Fernkampf-, Effekt- oder Spezialangriffsweg. Helping Allay, Living Squid, Living Glow Squid, Living Polar Bear, Living Axolotl und Living Ocelot sind ausdrücklich passive/helfende Tiere und erhalten deshalb keine erfundene Kampf-KI.
- Soul Endermite und Void Reaper besitzen gültige GeckoLib-Geometrien, Texturen und Animationsdateien. Jeder von Java angeforderte Clip existiert, und jeder in einem Clip bewegte Bone ist im zugehörigen Modell vorhanden. Der Void Reaper behält seine sieben Aktionsanimationen und Spezialangriffe; der Soul Endermite seinen Bewegungsclip und Nahkampfeffekt.
- Die zuvor fehlende Kreativtab-Freigabe des Corrupted-Silverfish-Spawn-Eis ist ergänzt. Der Giant Squid besitzt jetzt ebenfalls ein eigenes episches Spawn-Ei samt Itemmodell und deutscher/englischer Lokalisierung.
- Die fokussierte Exact-Mesh-/Allay-Prüfung besteht mit **41/41 Tests**, die gezielte Kampf-/Bossprüfung mit **35/35 Tests** und die erweiterte Entity-Matrix mit **5/5 Tests**. `verify_umr_project_truth.py` bleibt grün: 8 Bones, 0 Cubes, 7 Regionen, 101’723 Dreiecke und 4096 × 4096 Textur für den aktiven Corrupted Silverfish.
- Die aktuelle Java-Kompilierung ist nicht am Quellcode, sondern vor der Compile-Phase an der externen Auflösung von `net.minecraft:client:1.20.1` gescheitert: Sämtliche konfigurierten Maven-Endpunkte brachen die Verbindung beim fehlenden `client-1.20.1-extra.jar` ab. Deshalb wird für diesen Stand kein neuer Clientlauf behauptet, bis das Artefakt wieder erreichbar ist.

## Alpha-3- und Weighted-Rig-Prüfung vom 28. August 2026

- `v1.0.0-alpha.3` ist auf `official/main` am Merge-Commit `eaf3691b84b33e906f993f4df2c05e3a27299270` markiert. `gradle.properties` führt ebenfalls `mod_version=1.0.0-alpha.3`.
- Der frühere externe Compile-Blocker ist nicht mehr aktuell: Eine frische Ausführung von `gradlew.bat compileJava --console=plain` endet mit `BUILD SUCCESSFUL`.
- Der Blockbench-Rig-Audit unterstützt nun sowohl starre Gruppen-Rigs als auch gewichtete Armature-Meshes. Bei gewichteten Projekten prüft er vorhandene Vertex-Referenzen, endliche nichtnegative Gewichte, eine Gewichtssumme von 1,0 und identische Gewichtsvektoren für lagegleiche Naht-Vertices.
- Die gewichteten QA-Projekte für Frost Stray, Helping Allay und Web Cave Spider bestehen diese Prüfung ohne Naht-Ausnahme: **98’103**, **99’241** und **97’234** Dreiecke. Die fokussierte Exporter-, Rig-, Renderer-, Held-Item-, Alignment- und Allay-Suite besteht mit **67/67 Tests**.
- Die gewichteten QA-Dateien von Helping Allay, Frost Stray und Web Cave Spider wurden erneut direkt in Blockbench geöffnet. Alle drei zeigen ein vollständiges zusammenhängendes Textur-Mesh unter ihrem Armature-Rig; Frost Stray besitzt keine schwebende Gesichtsgeometrie, und Allay sowie Spider zeigen keine abgetrennten Fremdteile. Blockbenchs Kamera rahmt die beiden flachen Modelle wegen der importierten Rig-Ausdehnung sehr klein ein, deshalb bleiben die mechanischen Gewichts-, Naht-, Ausrichtungs- und Hitbox-Prüfer zusätzlich verbindlich.
- Der vollständige Gradle-Release-Build erzeugte `usless_mobs-1.0.0-alpha.3.jar` erfolgreich. Ein anschliessender echter Forge-1.20.1-Clientstart erreichte mit sieben geladenen Mods das Hauptmenü; das aktuelle Log enthält keine UMR-, Exact-Mesh- oder Mod-Ladefehler.
- Im danach geladenen echten Einzelspieler-Client wurden Frost Stray, Web Cave Spider und Helping Allay aus der aktiven Registry auf einer ebenen QA-Fläche erzeugt. `F3+B` bestätigt beim Frost Stray und bei der Web Cave Spider Bodenberührung und passende Körper-Hitboxen. Der Helping Allay rendert aus der Nahansicht als zusammenhängendes texturiertes Modell mit Körper, Kopf und beiden Flügelseiten; nach dem Entfernen von `NoAI` hob er unmittelbar ab und verwendete seine Flug-KI.
- Die Web Cave Spider verliess nach Aktivierung ihrer KI sichtbar die Ausgangsposition. Mesh-Kopfseite, blauer Blickrichtungsvektor und tatsächliche Bewegung zeigen in dieselbe Richtung; der aktive Renderer läuft damit vorwärts und nicht rückwärts. Zwischen zwei Aufnahmen änderte sich die Beinstellung deutlich. Das Laufzeitlog enthält nach dem Rendern der drei Modelle weiterhin keinen UMR-, Mesh-, Textur- oder Registryfehler.
- Der Frost Stray verfolgte nach Aktivierung seiner KI das erzeugte Ziel und blieb als vollständiges Modell erhalten. Ein zweiter kontrollierter Nacht-Test verwendete den Spieler im Überlebensmodus mit maximaler Resistenz als festes Ziel. Der Frost Stray nahm den Fernkampf auf, schoss sichtbar mehrere Pfeile und löste den vorgesehenen Frost-/Verlangsamungseffekt aus; danach wurde der Spieler wieder in den Kreativmodus versetzt. Damit sind KI, tatsächlicher Bogeneinsatz und die gemeinsame Arm-/Held-Item-Renderstrecke im echten Client aktiv. Wegen der kleinen Fensterauflösung wird trotzdem keine hochauflösende Nahaufnahme der vollständigen Bogen-Zielpose behauptet; deren exakte Ankerkopplung bleibt zusätzlich durch die grünen automatischen Verträge abgesichert.
- Der dedizierte Frost-Stray-Handanker wurde nach der Client-QA von 0,46 auf 0,18 Blöcke Seitenversatz korrigiert. Dadurch liegt der gerenderte Bogen am Handgelenk statt sichtbar neben dem Arm; der Wert ist als Regressionstest in `test_frost_stray_visible_arms_follow_its_aggressive_bow_pose` festgeschrieben und im neu kompilierten Client erneut geladen.
- Die vollständige lokale Modell-, Rig-, Animations-, Hitbox-, Renderer-, Kampf-, Weltgenerierungs-, Item- und Release-Vertragssuite besteht mit **554 bestandenen und 4 bewusst übersprungenen Tests**. Ein anschliessender `clean build` mit Gradle 8.8 endet mit `BUILD SUCCESSFUL`; alle acht Build-Aufgaben wurden frisch ausgeführt.
- Alle 14 Exact-Laufzeitmodelle bleiben unter **110’000 Dreiecken pro Mob**; zusammen enthalten sie **1’362’210 Dreiecke**, maximal **102’845** in einem Modell. Die 4K-Quelltexturen bleiben archiviert, während Minecraft 2K-Laufzeittexturen lädt. Der Renderer erzeugt in seinen animierten Bone-Schleifen keine temporären Vektoren mehr und kopiert Bone-Pivots nicht mehr pro Frame.
- Der Item-Audit deckt jetzt alle registrierten normalen Items ab: Rezepte, Loot und Java-Belohnungen werden aus beiden echten Ressourcenwurzeln zu einem Erreichbarkeitsgraphen verbunden. Die fünf bereits im eingebetteten Endermite-Paket vorhandenen Rezepte werden nicht mehr doppelt in den JAR kopiert. Pfadkronen werden am Allegiance-Altar zusammen mit den vier True-Templates vergeben; die zuvor unerreichbaren Progressionsitems besitzen damit einen vollständigen Survival-Pfad.
- Das frisch gebaute Release-Artefakt ist `build/libs/usless_mobs-1.0.0-alpha.3.jar` mit **112’930’575 Bytes** und SHA-256 **`2977CE5F0BCB4CD2A444686ABF202EBECBC80E0D8D998BB2F3B4FA40E047DC1C`**. Der neue, in GitHub Actions eingebundene Prüfer `tools/verify_release_jar.py` bestätigt Mod-Metadaten und Runtime-Klassen sowie **14/14 Exact-Meshes und 14/14 zugehörige Exact-Texturen** unter den vom Renderer tatsächlich geladenen Pfaden. Corrupted-Silverfish-Geo, Animation, Runtime-Mesh und Textur sind ebenfalls enthalten; fehlt künftig auch nur einer der 36 zwingenden Einträge oder stimmt die eingebettete Version nicht, stoppt die Veröffentlichung.

## Rooted-Husk- und Ozelot-Weighted-Rigs vom 30. August 2026

- Rooted Husk und Living Ocelot verwenden nun echte gewichtete Laufzeit-Rigs statt einer nachträglichen Verformung des gesamten Tripo-Meshes. Der Husk besitzt **19 Bones** für Rumpf, freien Kopf/Nacken, zwei dreiteilige Arme, zwei dreiteilige Beine und einen eigenen `axe_anchor`. Der Ozelot besitzt **24 Bones** mit einzelnem Kiefer, zwei getrennten Ohren, vier voneinander unabhängigen dreiteiligen Beinketten und einem dreiteiligen Schwanz.
- Die Produktionsdateien sind bytegleich mit den mechanisch geprüften Review-Exporten. Rooted Husk enthält **95’854 Dreiecke und 68’942 gewichtete Vertices**, der Ozelot **101’058 Dreiecke und 61’106 gewichtete Vertices**; beide Audits melden kohäsive Bones, keine verworfenen Dreiecke und keine unzulässige Naht.
- Mesh-Layer und Held-Item-Layer teilen pro Renderer exakt dieselbe Rig-/Pose-Instanz. Die Husk-Axt folgt dem `axe_anchor` an der rechten Hand; Vorderachse, Handanker und generische Minecraft-Item-Ausrichtung werden gemeinsam korrigiert.
- Der Ozelot besitzt zwei synchronisierte Kampfabläufe: Sprungbiss und Aufrichten/Kratzen. Treffer werden serverseitig an den sichtbaren Kontaktzeitpunkten ausgelöst; Ohren, Kiefer, Vorderpfoten, Hinterbeine und Schwanz bleiben dabei unabhängig animierbar.
- Der Aufrichten-/Kratzablauf bewegt nicht mehr nur Brust und Oberarme: Beide Hinterbeine stützen sich jetzt über Oberschenkel, Unterschenkel und Pfoten ab, während die vollständigen linken und rechten Vorderbein-Ketten abwechselnd zuschlagen. Eine geschlossene Sinus-Hüllkurve führt alle Gelenke am Anfang und Ende ohne Sprung in die Ruhepose zurück.
- Für die Performance wird jeder gewichtete Vertex nur einmal pro Bild berechnet und anschliessend für alle angrenzenden Dreiecke wiederverwendet. Dadurch sinkt die Skinning-Arbeit gegenüber der früheren Dreiecksschleife beim Husk ungefähr von 287’562 auf 68’942 und beim Ozelot von 303’174 auf 61’106 Vertex-Berechnungen pro Renderdurchlauf.
- Ab der FAR-LOD verwenden beide Weighted-Rigs einen beim Laden aufgebauten Ruhepositionspuffer. Damit entfallen in der Entfernung zusätzlich alle 68’942 Husk- beziehungsweise 61’106 Ozelot-Skinning-Berechnungen pro Renderdurchlauf; die exakte Oberfläche, UVs und Textur bleiben sichtbar. Nah- und Mittelstufe verwenden weiterhin die vollständigen unabhängigen Bones und Angriffsanimationen. Der neue Vertrag ist durch die Performance-, Weighted-Rig-, Hybrid-Rig- und Ausrichtungstests abgesichert; die vollständige Suite besteht mit **227/227 Tests**, der vollständige Gradle-Build endet mit `BUILD SUCCESSFUL`.
- Beide QA-Projekte wurden direkt in Blockbench geöffnet und visuell auf vollständige Textur, Bone-Hierarchie, unabhängige Gliedmassen, fehlende Fremdteile und korrekte Ankerzuordnung geprüft. Die fokussierte Suite besteht mit **71/71 Tests**; ein vollständiger `clean build` endet mit `BUILD SUCCESSFUL` und erzeugt ein JAR mit beiden `.skinmesh`-Ressourcen und den gewichteten Laufzeitklassen.
- Ein frischer Forge-Client lud Hauptmenü und Einzelspielerwelt ohne UMR-, Weighted-Mesh-, Textur- oder Registryfehler. Rooted Husk und Living Ocelot wurden danach einzeln mit `F3+B` in der echten Welt geprüft: Beide Modelle bleiben geschlossen, stehen korrekt auf dem Boden und bewegen sich innerhalb ihrer horizontal passenden Hitboxen. Der Ozelot lief mit aktivierter KI auf ein Huhn zu und verursachte beim sichtbaren Körperkontakt tatsächlich Schaden.
- Beim Husk deckte die Live-Prüfung einen Fehler in der gehaltenen Axt auf: Der Weighted-Rig-Arm verwendete zusätzlich die für ungegewichtete Tripo-Modelle nötige inverse Vorderachsendrehung, wodurch die Axt im Körper beziehungsweise nur als schmale Kante erschien. Weighted Husk behält nun dieselbe Vorderachse wie sein sichtbares Mesh; die Item-Ebene wird am `axe_anchor` um 90 Grad zum Betrachter gedreht. Die Axt ist dadurch vollständig sichtbar und bleibt am rechten Handknochen. Die vollständige lokale Suite besteht danach mit **225/225 Tests**, `compileJava` endet mit `BUILD SUCCESSFUL`, und der Client wurde über `Save and Quit to Title` sauber beendet.
- Die anschliessende Live-Prüfung der Spezialangriffe fand einen Vanilla-Eventkonflikt: Living Boss verwendete die Entity-Eventnummern 62–64; Event 63 wird vom Minecraft-1.20.1-Client als Sniffer-Ereignis behandelt und verursachte beim zeitnahen Entfernen des Bosses einen `LivingBossEntity`-zu-`Sniffer`-Castfehler. Living Boss und Web Cave Spider synchronisieren ihre Telegraphen nun über eigene `SynchedEntityData`-Sequenzen statt über globale Vanilla-Eventnummern. Derselbe Angriff-/`kill`-Ablauf blieb danach im echten Client stabil und der neue Log enthält keinen Class-Cast- oder fatalen Clienttask-Fehler.

## Web-Cave-Spider-Rig und Ozelot-Vorderachse vom 30. August 2026

- Das bereits in Blockbench geprüfte Web-Cave-Spider-Projekt enthält echte normalisierte Vertex-Gewichte: einen Körper-Bone und acht getrennte Bein-Bones. Der Rig-Audit besteht mit **97’234 Dreiecken**, kohärenten Bones und ohne offene oder künstlich gespaltene Naht.
- Ein neuer deterministischer Blockbench-zu-`UMSKIN1`-Importer übernimmt Hierarchie, Pivots, Oberfläche, UVs und Gewichte aus genau dieser geprüften Datei. Die aktive Spider-Ressource enthält **59’221 gewichtete Vertices**, **97’234 Dreiecke** und zehn Bones einschliesslich Root und Körper.
- Der Spider-Renderer verwendet nun dieses Weighted-Rig. Alle acht Beine erhalten einzeln versetzte diagonale Laufphasen; Körper und Beine besitzen zusätzlich eine geschlossene Web-Angriffsbewegung. Die bestehende 180-Grad-Vorderachskorrektur bleibt erhalten.
- Beim Living Ocelot wurde ein separater Vorderachsenfehler gefunden: Die Quellgeometrie hat Schnauze/Kopf auf `-Z` und Schwanz auf `+Z`, der Renderer verwendete aber keine Quellachsenkorrektur. Das vollständige Ozelot-Mesh wird nun wie andere freigegebene `-Z`-Quellen um **180 Grad** in Minecrafts sichtbare Vorwärtsrichtung gedreht. Bone-Hierarchie, Pfotenfolge, Angriffe und Hitbox bleiben unverändert.
- Der Achsenfall ist als Regressionstest festgeschrieben. Die fokussierte Weighted-Rig-/Alignment-Suite besteht mit **44/44 Tests**, und `compileJava --offline` endet mit `BUILD SUCCESSFUL`. Eine abschliessende hochauflösende Laufaufnahme des korrigierten Ozelots steht noch aus; sie wird nicht durch die mechanische Achsenprüfung ersetzt.

## Helping-Allay-Weighted-Rig vom 30. August 2026

- Der Helping Allay verwendet jetzt das in Blockbench geprüfte gewichtete Armature-Mesh als aktive Laufzeitressource. Es enthält **64’303 gewichtete Vertices**, **99’241 Dreiecke** und elf Bones: Root, Körper, freien Kopf, zwei getrennte Arme, zwei Flügelwurzeln, zwei Flügelspitzen, Seelenkern und `item_anchor`.
- Teleport-, Schild-, Heil-, Enthüllungs- und Bindungsaktion steuern nun diese echten Bones. Flügelwurzeln und verzögerte Flügelspitzen schlagen unabhängig, Kopf und beide Arme bewegen sich separat, und der Seelenkern erhält seinen aktionsabhängigen Puls. Die statische FAR-LOD bleibt erhalten und führt kein Skinning aus.
- Der frühere `item_anchor` lag fälschlich direkt am Schulterpivot. Der Exporter leitet den Griffpunkt jetzt aus dem distalen Ende der rechten Armgeometrie ab; im aktiven Modell liegt er bei ungefähr **(-2,983 / 20,574 / 0,563) Pixeln** und erbt die Bewegung des rechten Arms.
- Der Rig-Audit behandelt verschachtelte Blockbench-Bone-Ursprünge jetzt korrekt als absolute Modellkoordinaten. Hierarchiezyklen, Mehrfacheltern, ungültige Pivots, fehlende Gewichte und unzulässige Nähte werden weiterhin abgelehnt. Das Allay-QA-Projekt besteht mit **0 unzulässigen Nähten**.
- Der Release-JAR-Vertrag verlangt nun zusätzlich alle vier aktiven Weighted-Ressourcen für Rooted Husk, Ozelot, Web Cave Spider und Helping Allay sowie die drei Weighted-Laufzeitklassen. Ein unvollständiger GitHub-Build kann dadurch nicht mehr als funktionierender Release durchgehen.
- Die korrekte `+Z`-Vorderachse des freigegebenen Allay-Exports bleibt unverändert; es wurde keine unbegründete 180-Grad-Drehung ergänzt. Eine neue hochauflösende visuelle Clientaufnahme des gewichteten Allays steht noch aus und wird nicht durch die mechanischen Rig-, Gewichts-, Anker- und Buildprüfungen ersetzt.
- Die vollständige lokale Python-Suite besteht mit **325/325 Tests**, `verify_umr_project_truth.py` meldet `UMR_PROJECT_TRUTH_PASS`, und der vollständige Gradle-Build endet mit `BUILD SUCCESSFUL`. Der anschliessende JAR-Audit bestätigt **14 Exact-Mobs, 4 Weighted-Mobs und 44 verpflichtende Einträge**. Das erzeugte `usless_mobs-1.0.0-alpha.3.jar` misst **119’069’792 Bytes** und besitzt SHA-256 **`D862303CFC10E02DAE68BE89C9CB54B295BEB7905B34701A610080B3AA988572`**.

## Frost-Stray-Weighted-Rig vom 30. August 2026

- Der Frost Stray verwendet nun ein echtes gewichtetes Laufzeit-Rig mit **17 Bones**, **68’288 gewichteten Vertices** und unverändert **98’103 Dreiecken**. Kopf, beide dreiteiligen Arme sowie beide dreiteiligen Beine sind unabhängig animierbar; die Originaloberfläche, UVs und Exact-Textur bleiben erhalten.
- Ellbogen, Handgelenke, Knie und Knöchel werden aus den tatsächlichen Querschnitten der aktiven Meshregionen abgeleitet. Weiche Gewichtsübergänge an diesen Gelenken verhindern die früheren gespaltenen Füsse und aufreissenden Gliedmassen.
- Der frühere `bow_anchor` lag am rechten Schulterpivot. Getrennte `bow_anchor_right`- und `bow_anchor_left`-Bones sind jetzt Kinder der jeweiligen Hand und liegen im distalen Handbereich. Mesh- und Held-Item-Layer teilen dieselbe Rig-/Pose-Instanz; der Bogen folgt dadurch auch bei seltenen linkshändigen Strays der korrekten Schulter-, Ellbogen-, Handgelenk- und Zielpose.
- Laufbewegung steuert Oberschenkel, Unterschenkel und Füsse getrennt. Die aggressive Bogenpose beziehungsweise Eis-Salven-Ladepose steuert beide vollständigen Armketten, Handgelenke und den freien Kopf anhand der tatsächlichen Zielrichtung.
- Das neu erzeugte Blockbench-QA-Projekt wurde mit vollständiger Textur in Blockbench geöffnet. Der mechanische Audit meldet `RIG_AUDIT_PASS`, kohäsive Bones, **0 unzulässige Nähte** und normalisierte Gewichte.
- Die vollständige Python-Suite besteht mit **676 bestandenen und 4 bewusst übersprungenen Tests**. `verify_umr_project_truth.py` bleibt grün, `compileJava` und der vollständige `clean build` enden mit `BUILD SUCCESSFUL`. Der Release-Audit verlangte an diesem Zwischenstand **14 Exact-Mobs, 5 Weighted-Mobs und 45 verpflichtende Einträge**.

## Coral-Drowned-Weighted-Rig vom 30. August 2026

- Der Coral Drowned verwendet nun ein echtes gewichtetes Laufzeit-Rig mit **17 Bones**, **64’073 gewichteten Vertices** und unverändert **102’563 Dreiecken**. Der Kopf ist vom Körper getrennt steuerbar; beide Arme und Beine besitzen eigene Ober-/Untersegmente sowie Hände beziehungsweise Füsse.
- Lauf- und Schwimmbewegung steuern die vollständigen Gliedmassenketten. Im Wasser erhalten Körper, Arme, Ellbogen, Beine und Füsse eine gemeinsame kontinuierliche Schwimmphase; aggressive Nahkampfhaltung und freie Zielbewegung des Kopfes bleiben separat.
- `item_anchor_right` und `item_anchor_left` liegen an den distalen Handbereichen und folgen der tatsächlichen Haupthand. Dadurch sitzt ein Trident oder anderer Vanilla-Drowned-Gegenstand nicht mehr an einer festen Körperposition.
- Das vollständige Blockbench-QA-Projekt wurde geöffnet. Der mechanische Rig-Audit bestätigt **102’563 Flächen**, kohäsive Bones, **0 unzulässige Nähte** sowie normalisierte Gewichte. Die fokussierte Modell-, Runtime-, Renderer- und Release-Suite besteht mit **329/329 Tests**; Java kompiliert erfolgreich.
- Der Release-Vertrag verlangt mit Coral Drowned nun **14 Exact-Mobs, 6 Weighted-Mobs und 46 verpflichtende Einträge**.
