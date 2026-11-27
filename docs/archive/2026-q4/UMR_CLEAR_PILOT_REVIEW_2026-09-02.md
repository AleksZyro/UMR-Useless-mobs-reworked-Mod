# Klare Pilotaufnahmen und reparierte Husk-Posenprobe

## Befund und Änderung

Die unsichtbaren Läufe `Modelle/Exports/model_qa/hidden-clear-pilots-20260902/` beendeten beide Clients erfolgreich: Ozelot 42 Bilder/Pose-Dateien, Husk 39. Die Kandidaten wurden danach aus Quell- und Buildressourcen entfernt und die gesicherten Originale hashgeprüft wiederhergestellt.

Der neue opt-in Wetterfilter unterdrückt Niederschlag nur in der Client-Leveldarstellung und stellt den ursprünglichen Regenwert wieder her. Keine Änderung an Serverwetter oder gespeicherten Wetterregeln. Der Runner aktiviert diesen Filter gemeinsam mit dem überprüften unsichtbaren Startschutz. Die King-Materialszene erhält ihren festen 50°-Blickwinkel nun schon ab Beginn.

Sichtprüfung: Beim Ozelot sind Lauf- und Kratzpose lesbar; Schulter/Hüfte sehen aber wie aufgesetzte Platten aus, Flankenflecken bilden ein repetitives Raster. Keine ästhetische Freigabe. Beim Husk waren Ruhepose und vermeintliche Angriffsaufnahme nahezu identisch. Ursache im QA-Auslöser: `swing(MAIN_HAND)` setzt keinen synchronisierten `AXE_TICKS`-Angriff, den das aktuelle Rig benötigt. Dies war ein Fehler der Posenprobe, kein Nachweis fehlender echter Kampfanimation.

Die Posenprobe ruft jetzt den Produktionsablauf `doHurtTarget` mit einem invulnerablen Testziel in gültiger Reichweite auf. Nur die neu erzeugte Husk-Testentity verliert im Nicht-Kampfmodus ihre Navigations-/Zielauswahlziele; NoAI wird für den Axtablauf ausgeschaltet und danach wieder eingeschaltet. Kein Schreiben privater Angriffstimer, kein künstlicher Schaden. Die echte KI-Kampfszene ist unverändert. Snapshots enthalten nun beobachteten Axtstatus/-fortschritt.

## Erneuter echter Test

`Modelle/Exports/model_qa/hidden-husk-synced-pose-cache-20260902/`: 39 Bilder/Pose-Dateien, `BUILD SUCCESSFUL in 1m 24s`; drei gestartete und beendete synchronisierte Angriffe, Cleanup und Debug-Wiederherstellung bestätigt. Sichtbar geprüft: Seite 190 (Ausholen), 193 (Abwärtsschlag), Gegenansicht 301. Die Axt folgt der bewegten Hand; keine vollständige Waffen-/Gelenkfreigabe aus drei Bildern.

Der vorherige Sandbox-Start `hidden-husk-synced-pose-20260902` scheiterte am unzugänglichen Gradle-Cache/Downloadversuch. Er ist keine Spielevidenz. Erst der anschliessend genehmigte Lauf mit Benutzer-Cache gelang.

`husk_pose_attack_evidence.py` verlangt echte aktive/fortschreitende Axtmetadaten in den drei Blickwinkelgruppen. Neuer Lauf besteht, alter Lauf ohne Metadaten wird abgewiesen. Der Runner verlangt diese zusätzliche Prüfung künftig für Husk-Posenläufe. Ein Durchlauf, der vor Ergänzung dieses Runner-Schritts gestartet wurde, wurde separat nachgeprüft.

**Offene Synchronisationslücke:** Der vollständige `pose_snapshot`-Auditor lehnt den neuen Satz ab: `husk-walk` hat drei Ticks, `death-late` zwei Ticks Abstand zwischen Render- und Aufnahmezähler. Die Grenze wurde nicht gelockert. Alle 39 Matrizensätze sind einzeln starre, zum Kandidaten passende Transformationen (maximaler Kompositionsfehler 2.0489563071776976e-07), aber das beweist keine Framezuordnung. Nächster technischer Schritt: Aufnahme und Bone-Snapshot an denselben tatsächlich gerenderten Frame binden; keine alte Matrix an ein neues Bild hängen.

## Ozelot-Bauvorlage, noch kein neues Laufzeitmodell

`Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png` wurde mit dem eingebauten ChatGPT-Bildgenerator erstellt. Vollständiger Prompt, Einschränkungen und Nachbaukriterien stehen im benachbarten README. Keine Tripo-Übertragung. Anatomie/Fellzeichnung dienen als Entwurf; die Ansichten sind nicht masshaltig identisch. Das Bild ist kein Spiel- oder Modellnachweis.

Quellmodelle bleiben auf den gesicherten Ausgangshashes: Ozelot `BC946ED1F4DE541C9071D0F77E7026F8E082A1E9E79B9F85793FC25D25A270B7`, Husk `137BC431FB1BD313A1F8DAF74A1E6510E028079EBBF333FE29BD0C453EF6D82E`. Keine dauerhafte Kandidatenübernahme, kein Push/Release, keine FPS-Messung. Blockbench-Editorfreigabe und Qualitätsüberarbeitung bleiben offen.
