# Ozelot: erster Praxistest des Referenz-Skills v2

## Ergebnis: Form weiterhin nicht freigegeben

Zwei separate Versuche im laufenden Blockbench. Kein Spielmodell ersetzt, kein
Client gestartet, keine Animation geändert, kein Commit oder Release. Die
ursprüngliche Editor-Auswahl wurde nach jedem Durchlauf wiederhergestellt;
vorhandene Tabs/Dateien wurden nicht geschlossen oder überschrieben.

Aktueller Versuch: `Modelle/Exports/ocelot_profile_trial_20260903_122431_528915/`.
Erster verworfener Versuch: `Modelle/Exports/ocelot_profile_trial_20260903_122133_281484/`.
Beide enthalten echte Vorher-/Nachher-Bilder, neutralgraue Formansichten,
Projektdateien, Bedrock-Codec-Exporte und Kamera-/Quellnachweise.

## Quellen und Beobachtungen

- Unveränderte editierbare Quelle: `Modelle/Exports/ocelot_reference_refinement_20260903_113415_461560/reference-fur-preview-113841_303326/ocelot.bbmodel`.
  SHA-256 `949ea079fe80125a8506c6c9e5690a43b7966407ec7f4436105245e11e45f81b`.
- Konzept: `Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png`.
  SHA-256 `7577f7007e8195e0f4f9b6e5c9e56c94ecf75eb1e0793a93207cd88e31fe7d74`.
- Nutzer-Referenzausschnitt: `C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-884b85e6-5c9c-484d-ab50-9d4206924145.png`,
  tatsächlich 830 × 358 Pixel, SHA-256
  `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`.

Manuell beobachtete grobe Quellpunkte, etwa ±4 Pixel Markierungsunsicherheit:
Hüft-/Rückenoberkante (310,67), Schulteroberkante (585,65), sichtbare
Bauchunterkante (470,187), nahe Vorderpfotenauflage (545,310). Die grobe
Rumpftiefe zwischen Rücken und Bauch beträgt in dieser Ansicht etwa 120 Pixel;
das sind keine rekonstruierten Zentimeter oder orthografischen Modellmasse.
Verdeckte Gelenke und die exakte Schultertiefe bleiben erschlossen, nicht gemessen.

Die Kamera ist eine ausdrücklich vorläufige orthografische Annäherung:
Position [90,26,-16], Ziel [0,10,6]. Quellprojektion und Pose sind nicht exakt
bestätigt; deshalb wurde kein Landmarken-Ähnlichkeitswert berechnet. Vorher und
Nachher verwenden hingegen dieselbe Kamera, Zoom und gespeicherte Standpose.
Front, Seite und Rücken dienen zusätzlich der Diagnose. Das Konzept selbst
wurde nicht neu gerendert, verzerrt oder verändert.

## Gezielte Konstruktion und Abweichungsliste

| Bereich | Änderung / sichtbares Ergebnis | Status |
| --- | --- | --- |
| Bauch | Separaten vorspringenden Bauch entfernt; Unterseite liegt bündig innerhalb derselben Rumpfbreite | Einzelner Vorsprung behoben, Gesamtkontur weiterhin grob |
| Brust/Rumpf | Tiefere zusammenhängende Rippen-/Bauchvolumen statt mehrerer aufgesetzter Kappen | Weiter zu kastenförmig, Übergang zur Hüfte unzureichend |
| Schulter | Kappen/Armschaft durch schräge ganze Volumen am bestehenden Oberbein-Bone ersetzt | Weiter flächig; gewünschte Schulteranatomie nicht erreicht |
| Material | Vorhandenen Atlas behalten; UV-Vorlagen nur auf neue Flächen übertragen | Flecken verzerrt, keine finale UV-/Materialfreigabe |
| Kopf, Hinterbeine, Pfoten, Schwanz | Quellgeometrie und Pivots unverändert | Frühere Einwände ausdrücklich weiterhin offen |

Versuch 1 entfernte den Bauchvorsprung, verstärkte aber die Kastenwirkung und
verkleinerte die Schulter ungünstig. Versuch 2 brachte die helle Unterseite als
bündigen Querschnitt zurück und verlängerte den schrägen Schulteranschluss.
Das reicht sichtbar noch nicht an die Referenz heran. Nach diesen zwei Versuchen
keine weitere Wiederholung derselben Konstruktion als Fortschritt ausgeben.

## Prüfung und Grenzen

- Sechs fokussierte Tests grün: Quelle/Atlas erhalten, unberührte Teile exakt,
  vollständige eindeutige Bone-Zuordnung, Pivots/Gruppen unverändert, positive
  Cuboids und bündige Unterseite. Zuerst wurde beim Lesen der echten Datei die
  separate Gruppenstruktur von Blockbench 5 übersehen; korrigiert und nachgetestet.
- Live-Editor-Import/-Projektexport für beide Varianten; numerischer Geometrie-
  Roundtrip erfolgreich. Installierter `bedrock`-Codec kompiliert das aktuelle
  `geckolib_model`-Projekt. Das ist kein neuer Spiel-/Animationsparsernachweis.
- Betrachtet: beide Dreiviertelbilder des ersten Versuchs; Dreiviertel, Front,
  Rücken und neutrale Seitenkontur des zweiten. Keine zeitliche Bewegungsprüfung.
- `verify_umr_project_truth.py`: bestanden. Keine FPS- oder Gesamtqualitätsaussage.

Der Skill hat hier die Ablehnung und Beweistrennung verbessert, aber noch keine
ausreichend bildgetreue Konstruktion geliefert. Die Querschnitts-/Profilvorgaben
wurden noch zu grob in wenige Rechteckvolumen umgesetzt. Nächster nötiger Schritt
ist eine wirklich ausgearbeitete Oberflächenkontur der betroffenen Region mit
einem überprüfbaren Kameraabgleich, nicht weitere pauschale Detail- oder Farbteile.
Eine alternative Free-Mesh-Pipeline ist damit nicht genehmigt oder umgesetzt.
