# Husk: Laufen und echte Axtattacke gemeinsam geprüft

## Änderung

Neuer ausdrücklicher Entwicklungsmodus `-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -Walk -AttackStudy axe_combined`. Verwendet den vorhandenen nativen Laufkandidaten mit Idle und einmaligem Axtclip. Angriff hat Vorrang vor dem Laufzyklus. Ganze Bones werden überblendet, ohne Vertex-Verformung oder veränderte Gliedlängen. Angriffstracks inklusive Unterarm/Hand bleiben erhalten; unbenutzte Tracks kehren zur neutralen Pose zurück. Normale Ressourcen und Produktionsrenderer bleiben unverändert.

Kontrollierte Hintergrundsequenz: 40 Schritte, vollständiger echter Schlag, 35 Schritte, zweiter Schlag mit echtem Zielverlust, Rückkehr zu Idle. Kein autonomer Kampf. Testziel wird zwischen den Phasen versetzt, damit es weder Laufweg noch abschliessende Front verdeckt.

## Gefundenes Ruckeln und Korrektur

`rooted-husk-combined-20260903` bestand die Kontakt-/Schadensverträge, zeigte aber 18 Rücksprünge der rohen empfangenen Angriffszeit. Maximaler benachbarter Gelenkschritt: 45,240°. Exakte Gleichheit mit diesem Rohwert war deshalb kein ausreichendes Qualitätskriterium.

Der renderseitige Clock (inzwischen als `VisualAttackClock` mit dem Ozelot-Prüfrenderer geteilt) integriert die verstrichene Renderzeit und korrigiert Abweichungen zur empfangenen Phase mit maximal ±20 % Geschwindigkeit; kein Rückwärtslauf. Bei Ende/Abbruch wird zurückgesetzt. Serverzustand, Kontakttick, Schaden und Dauer bleiben unverändert. Dies ist bewusst nicht mehr die Behauptung einer frame-exakten Übereinstimmung mit einem verzögert eintreffenden Netzwerkzähler.

## Nachweise

- Drei erfolgreiche unsichtbare Clientläufe, je zwölf frische Bilder mit Same-Frame-Metadaten und gesicherten/bestätigten Eingaberessourcen: `rooted-husk-combined-20260903`, `rooted-husk-combined-clear-20260903`, `rooted-husk-combined-clock-20260903`.
- Letzter Lauf: 895 aufgezeichnete Kampf-/Übergangsposen; null rückwärtslaufende Angriffszeit-Schritte. Maximaler Rohphasenabstand 0,9921 Tick (unter 50 ms bei 20 TPS). Maximaler benachbarter Winkelschritt 17,706°; unterschiedliche Frameabstände machen diese einzelne Zahl nicht zu einem FPS- oder allgemeinen Flüssigkeitsnachweis.
- Vier Angriffszustandswechsel ohne unmittelbaren Winkelsprung. Rekonstruierte tiefste Sohle −0,000000044 Blöcke (numerische Rundung), vollständige Rückkehr der Beine, Unterarme und Hand.
- 75 kollisionsgeprüfte Schritte; ein echter Treffer, Zielgesundheit 989,176. Abbruch verursacht keinen zweiten Schaden. Ein Axt-Layer-Aufruf pro aufgezeichnetem Frame. Voll eingeblendete Attacken-Bones stimmen mit dem Autorenclip an der geglätteten Zeit überein.
- Trefferbild 99, Laufbild 150, Abbruchbild 179 und saubere Front der letzten Serie tatsächlich angesehen. Verbundene Gliedmassen und Waffe in diesen Ansichten; keine allgemeine Durchdringungsfreigabe.
- 199 bestehende fokussierte Tests plus zwölf neue Kombination-/Clock-Tests bestanden. Der Clock-Test kompiliert und führt die tatsächliche Java-Klasse gegen verzögert eintreffende Phasen aus. Zusätzlich Vorher-/Nachher-Logregressionen. Client kompiliert erfolgreich; kein neuer Server-GameTest-Lauf in diesem Arbeitsschritt.

## Offene Qualitätsgrenzen

Keine ästhetische Freigabe: Holzoberfläche und Kopfform bleiben zu schematisch. Kein neuer Blockbench-UI-Nachweis. Materialpaketierung wartet weiterhin auf die separat angefragte Ausführungserlaubnis. Kein Push, Release oder Austausch im normalen Spiel.

Weiter prüfen: Angriff während fortgesetzter Bewegung, schnelle Folgeangriffe, höhere Netzlatenz und Multiplayer, variable Tempi/Kurven/Hindernisse, tatsächliche Griff-/Körperdurchdringung und autonome KI. Reine `axe_entity`-/`axe_recovery`-Altstudien behalten noch die rohe Phase; nicht als ruckelfrei einstufen. Die übrigen Mobs sind durch diesen Husk-Test nicht freigegeben.
