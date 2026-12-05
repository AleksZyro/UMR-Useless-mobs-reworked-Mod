# Ozelot – Profil-Neuaufbau und getrennte Farbregistrierung

## Auftrag und aktueller Stand

Nutzer verwirft `ocelot_feature_head_20260904_v3` erneut und verlangt weitere
Verbesserung bis zur Referenztreue. Vier zusätzliche Kopfversuche erstellt und
tatsächlich gerendert. Letzter separater Kandidat:
`Modelle/Exports/ocelot_profile_head_20260904_v4/vergleich.html`.

**Nicht perfekt, nicht 1:1, nicht als Spielfigur freigegeben.** Körper, Animationen,
Modressourcen und handgemachte Texturen bleiben unverändert. Keine Veröffentlichung.
Arbeitsort ist der echte Desktop-Worktree, nicht die alte OneDrive-Kopie.

## Unveränderte Quellen

- Frontkopf: `C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-7e164648-3e07-40fa-ae57-1ca96f86d826.png`, 182×174, SHA-256 `cf97d6bd7c1a388b7484748213827d95b83f6fec216920b37b0a41cef0588797`.
- Sechsansichtenblatt: `C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-059d1e06-46dc-400d-ae6c-e084a4dc6f5c.png`, 1536×1024, SHA-256 `f9671b5ead5066cee9560f3e0f651a74afc79dbe14b448c249785f8c42b7d120`.
- Original-Dreiviertelansicht `codex-clipboard-884b85e6-5c9c-484d-ab50-9d4206924145.png` zusätzlich direkt angesehen. Keine abgeleitete Tiefenmessung behauptet.

## Konkreter Methodenwechsel

Die vorherige flächige Stirnvertiefung wurde nicht nur skaliert. Das neue Modul
`tools/free_mesh/ocelot_profile_head.py` baut eine geschlossene Frontschale mit
lokalen Brauen-, Augen- und Nasenprofilen. Eine ebene äussere Kontur wird über
Querschnitte mit dem kleineren Hinterkopf verbunden. Augen liegen flacher,
Schnauzenpolster und Nase weniger weit vor der Schale. Nicht ebene Profilquads
werden ausdrücklich trianguliert, statt ihre Diagonale dem Exporter zu überlassen.

Die Frontmerkmale behalten den bisherigen vorläufigen Massstab 124 px/Einheit
und Ursprung (108.5,340). Tiefe und hintere Querschnitte sind **authored hypotheses**,
keine automatisch rekonstruierte Wahrheit. Unabhängige Kalibrierung der sechs
Kameras/Posen ist weiterhin offen. Es gibt keinen neuen Gesamtähnlichkeitswert.

## Vier tatsächlich geprüfte Durchgänge

| Versuch | Änderung und sichtbarer Befund | Konsequenz |
| --- | --- | --- |
| v1 | Flachere Augen, kürzerer Fang, verjüngter Hinterkopf; in der Seite hängen die breiten Ohrfüsse über die Schläfe | Nicht freigegeben, Ohransatz korrigieren |
| v2 | Ohrfüsse eingeengt; separate Originalfarben-Registrierung zeigt rosa Ohr-/Hintergrundpixel auf zu hohen seitlichen Stirnecken | Kopfkontur statt Bild verändern |
| v3 | Mittlerer Scheitel bleibt hoch, seitliche Stirnecken abgesenkt; dadurch klarer abgegrenzter Scheitel, Ohren aber sichtbar zu trapezförmig | Keine Freigabe; rechteckige Ohrseiten wiederherstellen |
| v4 | Gerade breitere Ohrseiten, Ansatz geringfügig nach innen; graue Front-/Seiten-/Dachbilder und Farbstudie direkt angesehen | Rechteckigkeit wiederhergestellt; Wangen/Kiefer/Tiefe weiter unzureichend angenähert |

Beobachtung zur Scheitelkontur im Frontcrop: mittlerer oberer Kopfbereich ungefähr
Bildzeile 53, seitliche Stirnecken ungefähr 60–63, geschätzte Markierungsunsicherheit
2 px. Diese Region war zuvor fälschlich eine waagrechte volle Breite. Die neue
Topologie senkt die seitlichen Ecken ab, ohne Iris-/Nasenmerkmale zu verschieben.

Die anfängliche technische Ohrwurzelgrenze |Y|<0.42 war zu eng und begünstigte
falsche schmale Trapeze. Nach Bildprüfung geändert auf <0.44 und ergänzt durch
einen unabhängigen Test der geraden Ohrseiten. Der ursprüngliche Überhang mit
|Y|≈0.464 fällt weiterhin durch. Diese Grenze ist ein **Autoren-Prüflimit**, keine
aus unbekannter Tiefe gemessene anatomische Norm.

## Vorläufige Farbregistrierung ist keine finale Textur

`reference_registration.py` / `blender_reference_registration.py` legen die
unveränderten Front-, Seiten- und Draufbildbereiche über echte UVs auf dieselben
3D-Komponenten. Es werden keine Vorschaubilder übermalt, keine Referenzen neu
generiert und keine Emissionskarten vor die Kamera gestellt.

- Die Referenzbilder enthalten bereits Licht und Schatten: **kein fertiges Albedo**.
- Frontzuordnung folgt der vorhandenen vorläufigen Kamera; Seite/Dach nur grob
  registriert. Nähte und fremde Bildbereiche sind sichtbar, kein nahtloses Modell.
- Unsichere Rückflächen und kleine Seitenflächen behalten neutrale Diagnosefarben.
- `head-candidate.blend/.glb` bleiben die separate Form-/Flachfarbenfassung.
- `reference-registration.blend/.glb` sind ausdrücklich als Diagnose markiert.
- Graue Render bleiben neben den farbigen Rendern stehen. Passende Frontfarben
  zählen nicht als Nachweis der Tiefe oder globaler Referenztreue.

Der Referenzmodellierungs-Skill führte zur Beibehaltung dieser Trennung und zum
erneuten Sichtvergleich nach jeder auffälligen Formänderung. Keine Weiterstufung
zu finalem Fell, Animation oder Runtime. Eine wirkliche Mehransichten-Methode
braucht als Nächstes geprüfte Kamera-/Posezuordnung und Sichtbarkeits-/Teilmasken,
damit Bildbereiche eines Ohres nicht auf den Schädel übertragen werden.

## Prüfungen und belastbare Ergebnisse

- 39 fokussierte Python-Tests bestanden, darunter acht Profil- und vier
  Registrierungsfälle. Neue Funktionen und gefundene Form-/Normalenregressionen
  jeweils vor Implementierung bzw. Korrektur mit fehlgeschlagenem Test geprüft.
- Blender 4.5.9 LTS, Hintergrundprozess, gleiche Kameras/Lichter für Vorher/Nachher.
  12 PNGs in v4 vollständig decodiert; Front/Seite/Dach/Dreiviertel direkt angesehen.
- Tatsächlicher Form-GLB-Wiederimport: 20 Teile, Eltern/Dreiecke erhalten,
  maximaler Weltpunktfehler 0.0, UV-Eckpunktfehler 2.98e-8. `head-roundtrip.json`.
- Diagnose-GLB unabhängig gelesen: genau die 20 erwarteten Kopfmeshes, keine
  Kameras/Bodenfläche, zwei eingebettete Referenzbilder im RGBA-Pixelvergleich
  identisch zu den Originalen. Kein gesonderter Blender-Wiederimport der Diagnose
  behauptet; der Wiederimporttest bezieht sich auf die Formfassung.
- 22 HTML-Bild-/Dateiverweise vorhanden. Statische Vergleichsdatei ohne Skripte;
  keine Browser-UI-Verifikation behauptet, keine Fokus-/Clipboard-Steuerung.
- Luna-Codeprüfung fand ein Koordinatenraum-Risiko: Normalen waren lokal, Punkte
  global. Jetzt inverse transponierte Welttransformation; Regression mit Rotation
  und nichtuniformer Skalierung bestanden. Der vermutete Bodenexport war für die
  aktuelle kopfreine Eingabedatei nicht reproduzierbar; zusätzlich prüft der
  Exporter die genaue erlaubte Menge an Meshnamen.
- Projekt-Wahrheitsprüfer weiterhin PASS. Dessen Silverfish-Zahlen sind **kein
  Ozelot-Qualitätsnachweis**. Keine Minecraft-/Animations-/Performanceprüfung.

## Weitere Arbeit – noch offen

1. Referenzkameras und dargestellte Kopfhaltung gemeinsam bestimmen; Unklarheit
   nicht als gemessene Kopfverkürzung ausgeben.
2. Wangen-/Kieferverbindung und breite Brauenform gegen seitliche sichtbare Kanten
   prüfen. Aktueller Quader-/Stufencharakter ist noch deutlich vereinfacht.
3. Semantische Sichtbarkeitsmasken pro Körperteil vor jeder Bildfarbübertragung.
4. Erst nach Formfreigabe saubere, schattenfreie Felltextur und UV-Nähte ausarbeiten.
5. Körper/Rig/Animation und Minecraft bleiben eigene spätere Qualitätsstufen.

Kein Skill als generell gelöste 1:1-Rekonstruktion finalisiert. Kein Commit, Push
oder Release. Alle verworfenen Zwischenstände bleiben zur Nachprüfung erhalten.
