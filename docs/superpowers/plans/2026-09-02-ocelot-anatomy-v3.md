# Ozelot v3: separater Anatomie-Kandidat

> Umsetzung hier im Chat, ohne Subagenten; keine Commits oder Produktionsübernahme.

**Ziel:** Den bereits gewünschten anatomischen Minecraft-nativen Ozelot konkret verbessern, ohne Gelenke oder Vorderachse zu verlieren.

**Architektur:** Bestehenden v2-Quellgenerator unverändert wiederverwenden, seinen Entwurf in einem separaten v3-Generator weiterentwickeln. Bewährte 26 Bones und Gliedmassen bleiben erhalten; aufgesetzte Schulter-/Hüftplatten und Fellmarkierungswürfel entfallen. Der neue Körper erhält abgestufte Brust-, Rippen-, Bauch- und Beckenmassen. Eine neue deterministische Pixeltextur trägt die Fellzeichnung; keine retuschierten Spielbilder.

**Werkzeuge:** Python, vorhandener Rigid-Cuboid-Exporter, vorhandene Hintergrund-Minecraft-Probe. Bildvorlage: `Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png`. Die Vorlage ist keine masshaltige Konstruktion und wird nicht blind in Meshdaten umgewandelt.

- [x] Neue Regressionstests in `tools/mob_tripo/tests/test_ocelot_anatomy_v3.py`: vollständige starre Bone-Zuordnung, -Z vorne, getrennte Ohren/Kiefer/Beingelenke, kein angehängtes Platten- oder Fellwürfelraster, eingebettete gültige Textur/UVs, unveränderter v2-Export.
- [x] Separaten Generator `tools/mob_tripo/ocelot_anatomy_v3.py` implementieren und nach `Modelle/Exports/ocelot_v3/anatomy_candidate/` exportieren. Nichts dauerhaft im Laufzeit-Ressourcenpfad ersetzen.
- [x] Tests ausführen. Zahlen sind Strukturprüfungen, keine visuelle Qualitätsbescheinigung.
- [x] Bestehenden Review-Runner um einen expliziten projektinternen Ozelot-Kandidatenpfad ergänzen; Standard unverändert. Den Kandidaten mit Original-Backup/Wiederherstellung im unsichtbaren Client prüfen.
- [x] Echte Stand-/Lauf-/Kratzansichten vergleichen; keine Promotion. Ergebnis und verbleibende anatomische Schwächen dokumentiert in `docs/UMR_OCELOT_V3_ANATOMY_REVIEW_2026-09-02.md`. Die ästhetische Zielqualität ist noch nicht erreicht.

Keine neue Tripo-Abhängigkeit, kein Upload in den gesperrten externen Blockbench-Webeditor. Der Körper soll im bisherigen Grössenrahmen bleiben; neue Masse nach Export prüfen, nicht nur eine Zahl aus dem alten Test übernehmen. Bestehende Animationen dienen dem Gelenk-Stresstest, nicht als automatisch abgenommene Endanimationen.
