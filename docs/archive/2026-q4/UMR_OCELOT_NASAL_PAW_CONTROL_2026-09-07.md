# Ozelot: Nasenwurzel und Vorderpfotenprofil

Status: **needs-change, nicht 1:1, keine Runtime-Promotion.** Das aktive Gesamtziel
bleibt offen. Die flächigen Gold-/Cremefarben sind Diagnosematerialien, keine
fertige Felltextur. Kein Originalbild, keine handgemachte Textur und keine
Minecraft-Ressource ersetzt. Keine sichtbare App, Zwischenablage oder Tab geöffnet.

## Tatsächliche getrennte Änderungen

Alle Kandidaten liegen unter `Modelle/Exports/` im kanonischen Desktop-Worktree.

| Kandidat | Geändert | Erhalten |
| --- | --- | --- |
| `ocelot_nasal_root_20260907_v1` | Zentrales Nasengewebe des ganzen `head`-Meshes und vollständiger `nose`-Besitzer mit kürzerer distaler Platte, internem Pivot | 30 andere Besitzer, Schädeloperand, Schnauzenpolster/Kiefer, Augen, Ohren, Kamera und bestehende Starrpose |
| `ocelot_front_paw_dorsum_20260907_v1` | Nur obere Stationen der beiden vorderen Pfoten, in Ruhekoordinaten | 30 andere Besitzer einschliesslich aktuellem Nasentest, Sohlen, X/Y, Pivots, Eltern, Flächen, vorhandene `.012`-Kerben, Kamera/Starrpose |

Der Pfotenaufbau bleibt eine geschlossene Form je Pfote mit 70 Vertices und
136 Dreiecken. Am Übergangsring steigen nur die oberen sieben Stationen um
`0.10 * 0.2332 = 0.02332`, am vorderen Zehenring um `0.22 * 0.2332 = 0.051304`.
Damit sind die oberen normierten Profile `.98/.94` statt `.88/.72`.
Keine neuen Zehenplatten oder aus dunklen Felllinien erfundenen Kerben.

Beim Review wurde vor dem Erzeugen ein Baseline-Fehler korrigiert: Die
Vorher-Dateien müssen die tatsächlich konsumierten aktuellen Nasen-REST/AFTER-
Dateien sein, nicht deren ältere Cranial-BEFORE-Dateien. Regressionstest ergänzt.
Der echte Vorher/Nachher-Pfotenvergleich enthält dadurch keine verdeckte
zusätzliche Kopfänderung. Helper verweigert eine zweite Anwendung.

## Nase: tatsächliche sichtbare Platte, nicht nur Vertexgrenzen

In der Originalvorlage wurden nur Zeilen 119–126 der braunen Nasenplatte
verwendet; der darunterliegende schmale Philtrum gehört nicht zu ihrer Breite.
Manuelle Pixelkontrolle und drei RGB-Schwellen mit Unsicherheit 2 px. Der
Kandidat wird über einen echten tiefengeprüften Owner-Render gemessen, nicht über
projizierte Eckpunkte. Alle 48 Messzeilen sind gültig und erhalten.

| Signierter horizontaler Randversatz, Render minus Quelle | Vorher | Nachher |
| --- | --- | --- |
| Linker Plattenrand | −15.375 bis −5.625 px | −2.125 bis +0.375 px |
| Rechter Plattenrand | −9.375 bis −5.125 px | −3.375 bis −2.125 px |

Kamera bleibt provisorisch; keine unabhängigen Holdouts oder gesamte Nasenfreigabe.
Bericht: `ocelot_nasal_root_20260907_v1/nasal-plate-review.json`.

Obwohl alle Nasen-Y/Z-Vertexwerte exakt erhalten wurden, ändert sich die reale
sichtbare Fronthülle durch Überdeckung benachbarten Gewebes:

```text
vorher [197.875, 175.125, 216.125, 184.875]
nachher [198.625, 175.875, 215.375, 184.875]
```

Sichtbare Breite 1.5 px kleiner, obere Kante 0.75 px tiefer. Deshalb nicht
behaupten, die Frontalansicht sei unverändert. Unter der Quellunsicherheit nicht
automatisch die Nase in Y verbreitern. Erst semantisch gleiche Platte und
Überdeckung klären. Der goldene Wurzelübergang bleibt eine Tiefenhypothese.

## Pfoten: Oberfläche und Sohle getrennt messen

Originalspalten mit Pixelzentren, Render aus Ausschnitt `[-8,-8,846,374]`, Faktor 2.
Abtastversatz X = +0.25 Quellenpixel, jeweils dokumentiert. Quellen-Rot-minus-Blau
Schwellen 8/12/20 und tatsächliches Alpha 96/128/192. Beide Fensterenden geprüft;
keine an der ROI abgeschnittenen Schienbeine als Pfotenoberkante gewertet.

Alle Werte sind Quellenpixel, positiv bedeutet im Bild tiefer. Intervalle umfassen
alle Kombinationen der drei Quellen- und Renderthresholds, nicht Konfidenzintervalle.

| Sichtbare Spalte | Oberkante vorher | Oberkante nachher | Sohle vorher = nachher |
| --- | --- | --- | --- |
| Nahe Vorderpfote 565.5 | +3.25…+4.75 | +0.25…+1.25 | +2.75…+3.75 |
| Nahe Vorderpfote 569.5 | +4.75…+5.75 | +0.25…+1.75 | +3.75…+4.75 |
| Nahe Vorderpfote 573.5 | +5.75…+7.25 | +0.75…+2.25 | +3.25…+4.25 |
| Ferne Vorderpfote 658.5 | +5.25…+5.75 | +3.25…+3.75 | +0.25…+1.25 |
| Ferne Vorderpfote 665.5 | +2.75…+3.25 | −1.25…−0.75 | +1.25 |
| Ferne Vorderpfote 674.5 | +4.75…+5.25 | −0.75 | −1.25…−0.25 |
| Unveränderte nahe Hinterpfote 316.5 | −0.25 | −0.25 | −0.75 |

Messbericht: `ocelot_front_paw_dorsum_20260907_v1/paw-dorsum-review.json`.
22 Zeilen insgesamt: 14 gültige, 8 bewusst erhaltene ungültige Kontrollzeilen.
Spalten 550.5/557.5/644.5 bleiben am Schienbeinfenster abgeschnitten. Spalte 520.5
hat keine gültige gemeinsame Kontur; Alpha 128/192 fehlt, Alpha 96 erreicht das
Fenster. Nicht aus Summen auslassen oder als bestanden zählen.

Die lokale Zehenoberseite ist näher. Die nahe Sohle ist weiterhin etwa 3–5 px
zu tief. Die ferne Oberkante bei 658.5 bleibt ca. 3–4 px zu tief. Die bestehende
Pfoten-/Beinform, Gelenke und Position sind damit nicht freigegeben.

## Verifikation

- 17 aktuelle Unit-Tests für Nasenaufbau, Pfotenaufbau, Baseline, Zweitanwendung,
  Konturen, Pixelzentren und fehlende/abgeschnittene Thresholds bestanden.
- Zwei neue Kandidaten: jeweils 14 tatsächliche Blender-Captures, alle 62
  statischen Pivots in Kind und Elternmesh enthalten.
- 32 Bild-/Mesh-Hashbindungen frisch geprüft: 28 normale Captures plus je zwei
  Material-/Ownerkontrollen von Cranial und Nasal.
- Main hat beim Pfotenkandidaten Original, Whole, alle sechs Ruheansichten und
  die aufgehellte Display-Unterseite persönlich angesehen; beim Nasentest Kopf,
  Front, Whole, alle sechs Ruheansichten und beide tatsächlichen Ownerkontrollen.
- Statischer GLB-Wiederimport des neuesten Pfotenkandidaten: 32 Besitzer,
  2644 tatsächliche Dreiecke, Namen/Eltern/Flächenzahl gleich, Weltpunktfehler 0.0.
- **Nicht geprüft/freigegeben:** laufende oder natürliche Animation, extreme
  bewegte Gelenke, Blockbench, Minecraft, Hitboxen, Performance, finale Textur,
  globale Ähnlichkeit oder widerspruchsfreie generierte Mehransichten.

Letzte Artefakthashes:

```text
after-parts.json 7242ffb886fc6572d6a72926c37ae209c4a8aec703b9c2f935929b8554d15ffe
reference-display-pose.blend edd15dbc5c93d6e1c1d50eae9c90cf6b484c337ca982b32e1919105f8dea811d
reference-display-pose.glb 5e8ca789ff23cae1b190f1b9f6f6b53b556cd32f2fb8ab2c5b8b0d9bbeba2aa4
```

## Skill und offene Formaufgabe

Skill 10 `minecraft-reference-modeling/references/comparison-provenance.md` um
geprüfte Wurzeltiefe/Frontüberdeckung ergänzt. Vorherige Datei gesichert unter
`ocelot_nasal_root_20260907_v1/skill-before-occlusion-rule/`. Strukturvalidator
bestanden. Luna beantwortete neuen Sichtbarkeits-Gegenfall korrekt: unveränderte
Y/Z-Vertices bedeuten nicht unveränderte Front; keine automatische Verbreiterung
oder ganze Nasenfreigabe. Kein Training und keine garantierte 1:1-Fähigkeit.

Wichtig für die Fortsetzung: Eine ältere Backenmessung verglich Hals/Beine hinter
dem Kopf mit Kopfkontur; eine andere verglich Schnauzenpolster mit dem `jaw`-
Besitzer. **Diese nichtkorrespondierenden Endpunkte sind verworfen und dürfen
nicht als Breitenziel verwendet werden.** Cremefell allein ist keine Flächenkante.

Kopf bleibt vorn zu blockig, Stirn/Braue/Öffnungen und Schnauzenpolster gehen noch
nicht wie in der Vorlage ineinander über. Der Hals ist sichtbar zu keilförmig/lang;
seine Unterkante und der Anschluss müssen getrennt vom Kopf kontrolliert werden.
Körper, vier Beine, vier Pfoten und elf Schwanzsegmente sind nicht freigegeben.
Nächste ganze Formaufgabe: semantisch belegter Wangen-/Halsanschluss, mit Original-
und Frontrender gleichzeitig; kein weiteres Quetschen nach Fell-Farbgrenzen.

**Gesamtziel aktiv lassen. Keine Fertig-, Release- oder 1:1-Meldung.**
