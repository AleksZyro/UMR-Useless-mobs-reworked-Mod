# Ozelot-Kopf und Referenz-Skill Revision 4

Stand: 4. September 2026. **Die gewünschte Referenztreue ist noch nicht erreicht.** Der verworfene Kopf wird nicht in Minecraft übernommen. Ein Skill kann Arbeitsschritte und Fehlerprüfungen verbessern, aber keine immer korrekte Rekonstruktion garantieren oder das zugrunde liegende KI-Modell trainieren.

## Modell: andere Konstruktion statt weiterer Lippenkorrektur

Die bisherige Kopfschale enthielt viele von Hand festgelegte Tiefen pro Bildzeile und Gesichtsbereich. Das erzeugte den geknickten Stirnverlauf und den langen vorspringenden Nasenrücken. Eine einzelne Änderung der Schnauzenhälften konnte diese gesamte Kopfform nicht reparieren.

Im neuen Kandidaten ersetzen zusammenhängende ebene Flächen mit zwei ausdrücklich konstruierten flachen Augenvertiefungen diese Reliefschale. Die Augen behalten ihre bisherigen projizierten Breiten; nur ihre Lage innerhalb der neuen Schale wurde angepasst. Nase, Schnauzenvolumen und Unterkiefer wurden neu aufgebaut, Ohren unverändert übernommen. Front- und Seitenbilder bleiben die Quellen; die bisherige Kamera ist weiterhin nur vorläufig.

- `ocelot_planar_head_20260904_v1`: keine geknickte Stirn oder langer Nasenrücken mehr; Kopf jedoch zu quaderförmig. Der neue hintere Kieferansatz trat unter dem Schädel wie eine Halterung hervor. Die projizierte Farbfassung zeigte zusätzliche Geistermerkmale/Hintergrundflecken und ist keine gültige Textur.
- `ocelot_planar_head_20260904_v2`: der im Render erkannte vorstehende hintere Kieferansatz wurde nach einem zunächst scheiternden Test innerhalb des Schädelbereichs angeordnet. Alle vorigen Kandidaten bleiben erhalten. Kein erneutes Überziehen mit der fehlerhaften Bildprojektion als vorgeblich fertiges Ergebnis.

Noch offen: gesamte Schädel-/Wangenkontur, Kinnform und die genaue Verbindung zur Schnauze, verlässliche Kamerazuweisung und endgültige Texturen. Sechs Ansichten sind nicht als übereinstimmend bestätigt. Geschlossene Geometrie und unveränderter GLB-Export ersetzen diese Prüfung nicht.

Abschliessende Sichtprüfung von v2: Der hintere Kieferansatz liegt jetzt innen, aber der mittlere Kieferabschnitt erscheint frontal weiterhin wie eine seitliche Halterung. Daher auch v2 ausdrücklich `needs-change`, kein abgeschlossener Modell-Fix. Das [aktuelle Prüfergebnis](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_planar_head_20260904_v2/review-result.json) sperrt das Vorrücken weiterhin.

Technisch geprüft: 24 fokussierte Geometrietests bestanden, davon sechs für diesen neuen Generator. V2-GLB tatsächlich in Blender wieder importiert: 20 Teile, gleiche Hierarchie/Dreieckszahlen, Weltpunktfehler 0.0, UV-Fehler 2.98e-8. Alle neun v2-PNGs decodiert; exportierte Teile stimmen mit dem aktuellen Generator überein. Diese Ergebnisse bestätigen keine visuelle Freigabe. Projekt-Wahrheitsprüfer erneut bestanden.

### Original

![Unveränderte Frontvorlage](C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-7e164648-3e07-40fa-ae57-1ca96f86d826.png)

### Vorher

![Alter Kopf ohne Bildprojektion](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_planar_head_20260904_v2/before-head.png)

### Neuer, weiterhin nicht freigegebener Formkandidat

![Neue Kopfschale ohne Bildprojektion](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_planar_head_20260904_v2/after-head.png)

## Skill: konkrete Verbesserungen

Installiert unter [minecraft-reference-modeling](C:/Users/Andrin/.codex/skills/minecraft-reference-modeling/SKILL.md), Revision 4. Vorheriger Stand gesichert unter `Modelle/Exports/reference_skill_training_20260904_v4/baseline-skill/`.

- Der Bearbeitungsumfang muss zur Ablehnung passen: ganzer falscher Kopf statt nur einer kleinen Lippe.
- Keine vermeintliche anatomische Tiefe aus Fellfarben oder willkürlichen Tiefenwerten eines dichten Bildrasters. Oberflächenformen und Farbgrenzen getrennt behandeln.
- Quellenmarkierungen von Prüfern selbst kontrollieren. Eine selbstbewusste Zahlenangabe ist kein Messbeleg; eine Schädelmarkierung darf nicht den Hals einschliessen.
- Verbindung benachbarter Körperteile prüfen, ohne sichtbare Halterungen oder Löcher aus Farbgrenzen zu bauen.
- Fehlgeschlagene Farbprojektionen nicht als Hauptbeleg einer Geometriekorrektur präsentieren.
- Neuer lesender [Review-Helfer](C:/Users/Andrin/.codex/skills/minecraft-reference-modeling/scripts/review_gate.py): Dateihashes und Modellzuordnung der Render, erforderliche Ansichten/Regionen, fehlende Kamera-/Poseprüfung, offene Ablehnungen und tatsächliche Formfreigabe prüfen.

Der Helfer garantiert ausdrücklich **keine visuelle Korrektheit**. Er prüft Erklärungen, Hashes und Vollständigkeit, nicht Bildinhalt oder automatisch die Herkunft eines Renders. Er verändert keine Modelle oder Originalbilder.

## Nachgewiesene Fehler und Tests

Die Erstfassung des Helfers liess dasselbe Bild als Front- und Seitenansicht zu und ignorierte eine veraltete Modellzuordnung. Ein Listenwert als Status verursachte einen unbehandelten Typfehler; absolute Originalpfade waren unnötig verboten. Neue Regressionstests zeigten diese vier Fälle, danach wurden sie korrigiert. 14 Helfertests und insgesamt 32 Tests der installierten Skill-Skripte bestanden. Der offizielle Skill-Validator meldete `Skill is valid!`; das ist eine Strukturprüfung, keine Leistungszusage.

Am echten v1-Kandidaten liefert [review-manifest.json](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_planar_head_20260904_v1/review-manifest.json) korrekt `can_advance: false`, Exit 3: offene Formfehler, ungeprüfte Kameras, keine Nutzerfreigabe. Diese Ablehnung wird nicht überschrieben, nur um eine grüne Anzeige zu erhalten.

Ein frischer Luna-Prüfer mit Revision 4 stufte den tatsächlichen v1-Kopf nicht als freigabefähig ein und lehnte im zusätzlichen Fall eine Animationsfreigabe bei fehlender Pfotenansicht trotz 80 Exporttests ab. Das prüft Arbeitsentscheidungen, nicht den Erfolg an einer neuen vollständigen Rekonstruktion. Seine zusätzliche Behauptung eines Tippfehlers im übergebenen Originalpfad war nicht zutreffend und wird nicht übernommen. Auch Prüfer bleiben fehlbar.

## Arbeitsdateien und Grenzen

- [Neuer Generator](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/tools/free_mesh/ocelot_planar_head.py)
- [Neue Geometrietests](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/tools/free_mesh/test_ocelot_planar_head.py)
- [Editierbarer Kopf v2](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_planar_head_20260904_v2/head-candidate.blend)
- [Form-GLB v2](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_planar_head_20260904_v2/head-candidate.glb)

Körper, Minecraft-Ressourcen, bestehende Animationen und Originalbilder wurden nicht ersetzt. Kein Minecraft-, Blockbench-UI- oder Animationslauf als geprüft behauptet. Die Arbeit fand im Hintergrund ohne Fokuswechsel zu Minecraft statt.

## Noch nicht entfernte Zwischenkopien

Ein Agent legte seinen ersten Prüfhelfer irrtümlich im alten OneDrive-Worktree an. Die überarbeiteten Arbeitsdateien und der installierte Skill liegen jetzt am vorgesehenen Ort. Der Versuch, nur diese drei neuen Zwischenkopien nach Sicherung zu entfernen, wurde vor Ausführung von der automatischen Sicherheitsprüfung abgelehnt. Nichts wurde gelöscht; keine Umgehung versucht. Eine ausdrückliche Löschfreigabe steht aus:

- [Zwischenkopie review_gate.py](<C:/Users/Andrin/OneDrive - Alte Kantonsschule Aarau/Desktop/_Aufgeraeumt_2026-08-10_083915_sortiert/04_Code_AI_Projekte/UmR/slime/.worktrees/corrupted-silverfish-v3/tools/reference_review/review_gate.py>)
- [Zwischenkopie test_review_gate.py](<C:/Users/Andrin/OneDrive - Alte Kantonsschule Aarau/Desktop/_Aufgeraeumt_2026-08-10_083915_sortiert/04_Code_AI_Projekte/UmR/slime/.worktrees/corrupted-silverfish-v3/tools/reference_review/test_review_gate.py>)
- [Erzeugte Python-Cachedatei](<C:/Users/Andrin/OneDrive - Alte Kantonsschule Aarau/Desktop/_Aufgeraeumt_2026-08-10_083915_sortiert/04_Code_AI_Projekte/UmR/slime/.worktrees/corrupted-silverfish-v3/tools/reference_review/__pycache__/review_gate.cpython-311.pyc>)
