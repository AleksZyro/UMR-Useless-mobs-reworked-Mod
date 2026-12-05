# Husk: native Axtattacke, zunächst als Loop-Vorschau

## Autor und Zeitablauf

`author_husk_attack.py` ergänzt den 126-Cuboid-/19-Bone-Gliedmassenkandidaten
um `animation.rooted_husk.axe_strike`. Gesamtdauer zwölf Ticks; Ausholen bis
Tick fünf, Kontaktpose bei Tick acht, Rückkehr bis Tick zwölf. Das entspricht
der vorhandenen Serverkonfiguration `AXE_DURATION=12` und
`AXE_CONTACT_REMAINING=4`, ist allein aber noch kein Synchronisationsbeleg.

Acht rotierende Tracks: Brust, Hals, Kopf, beide Ober-/Unterarme und rechte
Hand. Kopf/Hals kompensieren die Rumpfneigung und -drehung. Becken und Beine
bleiben unverändert, Füsse bewegen sich nicht mit dem Oberkörper. Keine
Skalierungs-/Translationsanimation oder Vertexverformung. Geometrie, PNG,
Bones/Pivots, Axtanker und bisheriger Idle-Clip bleiben exakt erhalten.

Separater offizieller Export:
`Modelle/Exports/geckolib_husk_attack_candidate/rooted_husk`.
Autorenclip `once`; der explizite QA-Controller spielt ihn zur Sichtprüfung
mit `thenLoop` ab und markiert die Aufnahmen als
`attack_preview_loop_not_gameplay`. Normale Spielrenderer bleiben unverändert.

## Prüfgrenzen

Echter unsichtbarer Clientlauf `rooted-husk-gecko-axe-20260903` erfolgreich
in 1m 19s: zwölf aktuelle Bilder, 19 Bones, acht bewegte Tracks innerhalb
der Autorenwerte und je ein Axt-Aufruf bestätigt. Vorab-Eingaben und gebaute
Ressourcen abgeglichen. Seitenframes 81 (angehobener Arm) und 109 (nahe der
Schlagpose) sowie Front betrachtet: Axt vollständig sichtbar, Armabschnitte
bleiben in diesen Bildern verbunden, Füsse am Boden. In der Seitenprojektion
überlagert die angehobene Axt den Kopf teilweise; kein 3D-Durchdringungs-
oder Kontaktfreigabenachweis daraus. Vor allem Zielkontakt fehlt noch.

176 fokussierte Tests bestehen; der alte Ozelot-Parametervertrag wurde um
den expliziten Husk-Modus erweitert. Die zwei zuvor blockierten Material-
Paketierungstests sind nicht Teil dieses Laufs und bleiben offen.

Keine Zustandsanbindung, Treffer-/Pixelkontakt- oder Schadenssynchronisation
behaupten. Die bestehende Serverlogik wurde nicht geändert. Die breitere
Kameraführung gilt nur für diese Axtvorschau, nicht für andere Piloten.
Die Material-Paketierung bleibt auf ausdrückliche Ausführungserlaubnis
wartend; diese Arbeit benutzt weder das gesperrte Skript noch einen Ersatzweg.

Nach der Vorschau: tatsächliche Zustands-/Controllerzeit anbinden, Zielkontakt
und Unterbrechungen prüfen, anschliessend Lauf/Hurt/Death ergänzen. Keine
Blockbench-UI-Freigabe, Produktionsübernahme, Veröffentlichung oder Push.
