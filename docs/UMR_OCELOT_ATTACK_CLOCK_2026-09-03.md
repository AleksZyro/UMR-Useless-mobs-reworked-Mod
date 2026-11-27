# Ozelot: kontinuierliche Biss-/Kratzbewegung

## Nachgewiesener Fehler

Die zwölf Einzelbilder der früheren Angriffsprüfung reichten nicht aus, um Ruckeln auszuschliessen. Eine neue begrenzte Aufzeichnung tatsächlicher Renderposen im unsichtbaren Client (`ocelot-attack-clock-before-20260903`, 747 Posen) zeigt 20 Zeit-Rücksprünge beim Biss und 24 beim Kratzen. Grösster benachbarter Winkelschritt: 40,425°. Allein exakte Gleichheit mit dem empfangenen Angriffszähler war daher kein geeigneter Glättungsnachweis.

## Umsetzung

- Gemeinsamer `VisualAttackClock` für Ozelot-Prüfrenderer und kombinierten Husk-Prüfrenderer. Bisherige Husk-Implementierung ohne Verhaltensänderung umbenannt, keine zweite Kopie.
- Renderzeit läuft vorwärts; Abgleich zur empfangenen Phase korrigiert Geschwindigkeit um maximal ±20 %. Wechsel der Aktion und Idle setzen die Uhr zurück. Biss und Kratzen verwenden weiterhin ihre eigenen einmaligen Originalclips und Dauern.
- Beim Angriffseinstieg Zwei-Tick-Übergang aus der tatsächlich zuletzt gerenderten Ruhepose zur aktuellen Clip-Pose. Starre Bone-Rotation/-Translation, keine Vertex-Schnitte oder Gliedlängenänderung.
- Während dieses Übergangs Root-Auflagekorrektur an den Hinterpfoten. Rest-Pivots sind durch den Rig-Test abgesichert. Ganze Geometrie, Materialien, Schadenslogik und normale Produktionsrenderer bleiben unverändert.

## Zwischenprüfungen und Grenzen

`ocelot-attack-clock-smooth-20260903`: zwölf Bilder/578 Posen, keine Zeit-Rücksprünge, vier unveränderte Treffer (5 / 2,75 / 2,75 / 5; Kontaktticks 5 sowie 7/17). Zielgesundheit 984,5. Kratzbild 127 und Bissbild 65 tatsächlich angesehen. Noch ca. 6,6° unmittelbare Gelenkänderung beim Einstieg.

`ocelot-attack-entry-smooth-20260903`: Einstieg ohne unmittelbaren Winkelsprung, aber bis zu 0,0819 Autorenpixel Hinterpfotenverschiebung. Ausserdem verspätete Zustandsmeldung am Bissende: kurz 1,28 Tick Abstand zwischen Renderphase und empfangenem Zähler. Diese Zwischenprüfung ist ausdrücklich **nicht bestanden**; als Regression erhalten.

Begrenzte Geschwindigkeitskorrektur garantiert bei beliebig verspäteten Paketen keinen universellen maximalen Phasenabstand. Netzwerk-/Pause-Stresstest bleibt offen. Serverkontakt und Schaden werden nicht zugunsten schöner Bilder verschoben. Winkelschritte zwischen unterschiedlich weit auseinanderliegenden Frames sind kein FPS-Nachweis.

## Letzte Ingame-Nachprüfung

`ocelot-attack-entry-supported-20260903`: erfolgreicher versteckter Client, zwölf frische Same-Frame-Bilder und 609 aufgezeichnete Renderposen. Eingaberessourcen gesichert und gegen gebaute Ressourcen geprüft. Keine Rücksprünge bei Biss/Kratzen, alle drei Angriffseinstiege mit 0° unmittelbarer Winkeländerung. Rekonstruierte Hinterpfotenabweichung maximal 0,02099 Autorenpixel, tiefste vertikale Differenz −0,02057 Pixel. Maximaler Abstand zum empfangenen Zähler in diesem Lauf 0,9881 Tick; dies hebt den im vorherigen Lauf nachgewiesenen Latenzvorbehalt nicht auf.

Alle vier Treffer und ihre unveränderten Kontaktticks bestätigt, Zielgesundheit 984,5. Vollständig eingeblendete Gelenkwerte entsprechen den Originalclips an der geglätteten Zeit. Einstieg 111, Kratzen 127 und Ruhe 145 tatsächlich angesehen; keine abgelösten Gliedmassen in diesen Bildern. Acht neue Prüfungen bestehen einschliesslich der erhaltenen fehlerhaften Zwischenserie. Kein neuer Server-GameTest-Lauf; Schadensnachweise stammen hier aus dem echten integrierten Server des Testclients.

## Freigabestatus

Abschliessende fokussierte Suite: 219 Tests bestanden (26,56 s), inklusive Husk-, Ozelot-, Export-, Hintergrund- und Same-Frame-Verträge. Blockierte Materialpaketierung ist nicht Teil dieser Auswahl.

Nur Entwicklungs-Prüfrenderer, kein Austausch der normalen Spielmodelle und kein Release. Native Fell-/Kopf-/Körperqualität weiterhin nicht ästhetisch freigegeben. Kein neuer Blockbench-UI-Nachweis. Lauf-/Kampfübergänge, echte Navigation, wechselnde Ziele, schnelle Neuangriffe, Multiplayer und Todesanimationen bleiben offen.
