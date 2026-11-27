# Erste eigenständige GeckoLib-Animationsclips

## Umgesetzter Schritt

Die gewählte Minecraft-native Pipeline besitzt jetzt zwei eigenständig
bearbeitbare Ruhezyklen, nicht nur Mitschnitte des alten Spezialrenderers.

`Modelle/Exports/geckolib_idle_candidate/ocelot/` und
`Modelle/Exports/geckolib_idle_candidate/rooted_husk/` enthalten jeweils:

- `<mob>.bbmodel`: separate Kopie der Cuboid-Geometrie mit explizitem
  `geckolib_model`-Format und einem viersekündigen Idle-Clip;
- `<mob>.geo.json`: Export durch den vorhandenen Originalcode-Adapter;
- `<mob>.animation.json`: Export durch installierten Original-Animationscodec
  und originale GeckoLib-Keyframe-Funktionen;
- `<mob>.png`: unverändertes eingebettetes Quellbild;
- `<mob>.animation.baked.json`: tatsächliche GeckoLib-4.8.3-Auswertung samt
  Hash der geprüften Animationsdatei.

Ozelot: zehn animierte Bones (Brust/Hals/Kopf, beide Ohren, fünf Schwanzsegmente).
Husk: fünf (Brust/Hals/Kopf, beide Oberarme). Kleine starre Drehungen, keine
Skalierung oder Gelenktranslation. 81 Schlüsselzeiten pro Track über vier
Sekunden; Anfang und Ende in Nullpose. Die vorhandenen Geometrien, vollständigen
Bone-Hierarchien, Pivots und UVs sind unverändert. Dies ist keine neue Anatomie
und keine Freigabe der noch zu kantigen Piloten.

## Export und unabhängige Auswertung

`blockbench_animation_export.mjs` verwendet Blockbench 5.1.6
`compileAnimation`/`compileFile` sowie die installierten GeckoLib-Funktionen
`keyframeCompileBedrock`, `geckolibGetArray`, `checkAndPatchKeyframeValues`.
Der Adapter akzeptiert nur explizite bekannte Bones, numerische Werte und den
eng geprüften Kurvenumfang; Ausdrücke, Bézier, IK/globaler Rotationsmodus und
doppelte Kanalzeiten werden nicht stillschweigend konvertiert. Bestehende
Ausgabedateien werden nicht überschrieben. Keine Editor-UI, kein Upload.

`GeckoLibAnimationProbe.java` nutzt den echten `BakedAnimations`-Parser und
GeckoLibs tatsächliche Easing-Funktion. Vergleich jeder Schlüsselzeit und jeder
halben Tickzeit mit der bearbeitbaren Vorlage: 161 Samples je animiertem Bone,
insgesamt 2’415 Rotationsvektoren. Beide Animationen werden als Loop mit 80 Ticks
geladen; keine verlorenen Bones oder Achsenvorzeichen. Der Sampler prüft die
Keyframe-Stapel, **nicht** AnimationController-Blending, GeoBone-Matrizen,
Entity-Achsen oder gerenderte Bildpunkte.

Echte CPU-Läufe: Ozelot BUILD SUCCESSFUL in 43s, Husk in 18s. Keine Fenster,
keine neue Bibliothek installiert. Opt-in-Gradle-Init-Skript; Probe bleibt
ausserhalb der Mod-Source-Sets. Die vorhandene verschachtelte mclib-Bibliothek
ist jetzt auch auf dem isolierten Compiler-Classpath, da der Probe-Typ sie nutzt.

## Grenzen und nächster Schritt

29 fokussierte Export-/Autoren-/UV-Tests bestehen, einschliesslich des
unveränderten PNG-Exports und seiner Schutzassertion.
Der aktive Spielrenderer und die Produktionsmodelle wurden nicht ersetzt.
Die beiden Idle-Clips wurden noch nicht in Blockbenchs UI oder im regulären
GeckoLib-Clientrenderer angesehen; `visual_approval` bleibt false.

Weiter nötig: regulärer GeckoLib-Renderpfad mit dieser gemeinsamen Quelle,
Koordinaten-/Skalierungsrahmen, Waffenanker und Culling; dann sichtbarer
Idle-Vergleich, Gangart, Sprungbiss/Kratzen bzw. Axtattacke, Treffer und Tod.
Kein Einfrieren des Anspruchs auf Idle oder Parserkompatibilität, kein Push
oder Release und keine FPS-/Qualitätsbehauptung. Die Gesamt-Pipeline und die
weiteren Bestandteile des Gesamtziels bleiben offen.
