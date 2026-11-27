# Ozelot – semantische Flächen, aktives Ziel nicht erreicht

## Auftrag und Schutz

Am 6. September 2026 ausdrücklich als Codex-Ziel eingerichtet: vorlagengetreuer ganzer Ozelot, einschliesslich Kopf/Hals, Körper, Beinen/Pfoten, Schwanz, anschliessender Rigprüfung und verbessertem Referenzskill. Kein Tokenbudget vorgegeben. Das Ziel bleibt aktiv; es gibt keine Formfreigabe.

Kanonischer Worktree wurde mit dem Projektprüfer bestätigt. Keine Laufzeitressource, Originaltextur oder frühere Modellfassung ersetzt. Kein Minecraft-/Browser-Fokuswechsel, keine Downloads/Uploads, keine Veröffentlichung. Blender lief im Hintergrund. Schreiben in den echten Desktop-Projektordner erfolgte nach genehmigter Rechteerweiterung.

## Tatsächliche Arbeit

- Neuer NumPy-Helfer `tools/free_mesh/semantic_surface_fit.py`: unabhängige XYZ-Eckpunkte aus deklarierten affinen Kameras; verweigert unbeobachtbare Tiefe und nicht endliche Eingaben, behält widersprüchliche Residuen pro Ansicht. Getrennte benannte innere Grenzlinien statt ausschliesslich Gesamtsilhouette.
- `ocelot_semantic_surface.py`: neues Kopf-/Halsnetz, acht neue vollständige Besitzer. Kameras und Körper/Gliedmassen/Schwanz bleiben der abgelehnte Ausgangsstand. FRONT-Registrierung und ursprüngliche Displaypose weiterhin **nicht quellkalibriert**; Rang 3 beweist keine richtige Kamera.
- v1 wurde nach Materialfehler abgebrochen; v2 erstmals vollständig gerendert. Einzelpunktanpassungen erzeugten sichtbare Wellen, eine asymmetrische Schnauze und einen fehlerhaften Nasenpivot. v3 korrigiert die ebene Stirn, symmetrisiert die Augen, beschränkt Maul-/Wangenflächen zusammenhängend und bettet den Nasenpivot ein. **Der gesamte Kopf ist dennoch nicht vorlagentreu.**
- Neue Emissions-Besitzerbilder verwenden die tatsächlichen Meshes mit Tiefentest. Sie zeigen sichtbare Augen-/Nasenbesitzer, nicht automatisch deren anatomische Richtigkeit. Die zwei Augen sind vollständige Volumen vor einem vertieften geschlossenen Schädelboden; ein Loch durch den ganzen Kopf ist dafür nicht erforderlich.

## Letzter Kandidat und Prüfdaten

`Modelle/Exports/ocelot_semantic_surface_20260906_v3/`

- Meshdatei `after-parts.json`: SHA-256 `8aab87314d603a8bd8f519affdc146d7303a377729d7e8cec7d1db1763012369`.
- 14 tatsächliche Capture-/Meshbindungen und drei Originalreferenzhashes geprüft. Original/Front sowie sechs Ruheansichten vorhanden. Die verschiedenen Pose-Rollen sind ausdrücklich getrennt; sie sind keine Behauptung gleicher Referenzpose.
- 32 geschlossene Besitzer in beiden statischen Posen; alle 62 statischen Kind-/Eltern-Pivotprüfungen bestehen. Dies ist keine Bewegungsprüfung.
- GLB-Wiederimport: 32 Teile, Eltern/Dreieckszahl erhalten, 2024 Dreiecke, Weltpunktabweichung 0.0. Keine Runtime-/Animationsfreigabe.
- Finale Augen-Eckpunktprojektionen **aus den tatsächlich exportierten Meshvertices**, nicht den Rohschätzungen: FRONT RMS je ca. 1.67 Quellpixel; ORIGINAL nah 2.44 / fern 2.38 px. Nur Entwicklungsmarkierungen unter vorläufigen Kameras, keine gemessene Gesamtähnlichkeit.
- Tatsächliche sichtbare Besitzergrenzen im Originalfenster: nahes Auge vorher y91.375–116.375, nachher y93.125–112.375; fern vorher y90.125–114.875, nachher y91.875–111.125. Dies unterstützt nur eine lokale Augenhöhenkorrektur. Die komplette Nase ist nachher sichtbar breiter (x742.875–769.625) und muss neu gegen den wirklichen Nasen-/Brückenbesitz abgegrenzt werden. Nicht als Verbesserung beschönigen.

## Visueller Befund / nächster Ansatzpunkt

| Region | Stand |
| --- | --- |
| Augen | vollständige Sclera berücksichtigt, Höhe lokaler angenähert; Kamera-/Kantenunsicherheit bleibt |
| Stirn | erste Rippenartefakte beseitigt; grosse einfache Stirnfläche weiterhin nicht ausreichend |
| Maul/Wangen/Nase | zu einfache Flächen, blockartiger heller Maulbereich, Dreiecksfacetten und teilweise freiliegender Nasenansatz; **needs-change** |
| Hals/Nacken | weiterhin lang/plattenartig; **needs-change** |
| Ohren | vollständige getrennte Besitzer, aber fehlende richtige Mulden/Ränder; **needs-change** |
| Körper/Beine/Pfoten/Schwanz | nicht neu gebaut und weiterhin abgelehnt; keine stillschweigende Freigabe |

Zwei visuell geprüfte Fassungen des semantischen Netzes lösen die Hauptbeanstandung nicht. Vor einer weiteren lokalen Variante Kamera-/Korrespondenzkonflikte und die Flächenrepräsentation erneut untersuchen; nicht wieder kleine Nasenänderungen als ganzen Kopf-Neubau ausgeben. Die wenigen sicheren Augenpunkte reichen nicht für die fehlenden Schnauzen-/Wangenvolumen. Rohschätzungen sind nach Planaritäts-/Symmetrieschritten **nicht** die Endgeometrie.

## Referenzskill 9

Installierten Skill und `surface-ownership.md` gesichert unter `skill-v8-before/`. Eng ergänzt: Gegenprobe für blinde Silhouettenziele, sichtbarer Besitzer-/Tiefenvergleich, Kontextpixel beidseits einer behaupteten Kante und Neumessung nach Regularisierung. Keine neue garantierte Rekonstruktionsfähigkeit behauptet.

Der Luna-Gegencheck schnitt zunächst erneut Sclera ab. Tatsächliche RGB-Reihen widerlegten die zu engen Grenzen; korrigierte Angaben wurden vor der Geometrie benutzt. Ein frischer Skill-9-Test erkennt fehlende Freigabe, verwechselt aber teilweise Quell- und Kandidatenbreiten und liefert keine vollständige neue Segmentierung. Daher nur **teilweise erfolgreiche Verfahrensprüfung**, kein bewiesenes Training oder generalisierender 1:1-Skill.

## Weiterhin offen

Gesamte Formfreigabe, endgültige UV/Felltextur, animierte Gelenkprüfung, Spielintegration, Hitboxen und Leistung. Keines davon durch Strukturtests ersetzen. Das aktive Ziel nicht schliessen.
