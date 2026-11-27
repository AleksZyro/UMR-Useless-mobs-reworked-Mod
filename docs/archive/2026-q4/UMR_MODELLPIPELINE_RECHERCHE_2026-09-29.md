# UMR-Tiermodellierung: Methoden, Renderer und Arbeitsplan

Begonnen am 29. September 2026; fortgeführt am 5. Oktober 2026. Dieses Dokument ergänzt das aktive Modellziel; es
genehmigt weder eine Form noch ändert es Runtime-Assets. Für diesen Arbeitsstrang
gelten weiterhin: keine Tripo-/TripoSR-Erzeugung, keine GLB-Zwischenformate, keine
Cloud- oder Paid-Generatoren. Kandidaten bleiben lokal und isoliert.

## Kurzbefund zum Ozelot

Der betrachtete Kandidat `native-v194-authored-loft-flat-fullness-20260929` wurde
nicht von einem Bildgenerator und nicht automatisch aus der aktuellen
Sechsansichten-Referenz erzeugt. Seine reproduzierbare Formkette ist:

1. `Modelle/Exports/ocelot_reference_form_20260903_v22/ocelot_geometry.py`
   deklariert selbst eine „unapproved grey form study“ mit geschätzter, nicht
   sichtbarer Tiefe. `loft()` baut achteckige Ringe; `profile()` extrudiert
   manuell eingegebene Umrisse. Die Werte sind von Hand gesetzt.
2. `native-v104-authored-loft-hybrid-20260924` importiert diese alte Form,
   transformiert und skaliert sie in die Runtime-Achsen und weist die Flächen
   anhand ihrer Teilnamen dem bestehenden 26-Bone-Rig zu. Die aktuelle
   Sechsansichten-Datei ist in diesem Formgenerator keine Mess-Eingabe.
3. v104 schreibt jedes Dreieck mit drei neuen Vertex-Einträgen. v194 hat
   3.768 Vertices bei 1.256 Dreiecken — genau drei Einträge je Dreieck. Die
   Flächen werden also gemeinsam in eine Datei gepackt, teilen aber keine
   Vertex-Topologie. Der Audit bestätigt zusätzlich 26 Bones und
   **one-hot**-Gewichte: jeder Vertex gehört vollständig zu einem Knochen.
4. v193 übernimmt dieses Netz; v194 weitet danach nur X-Querschnitte um den
   jeweiligen Owner-Mittelpunkt auf (Rumpf 1,09, Kopf 1,06, Glieder 1,08).
   Y/Z, Pivots, UVs, Knochen und Dreiecksaufbau bleiben gleich.

Damit ist die Antwort auf „Gliedmassen einzeln hineinsetzen oder alles
zusammenhängend erzeugen?“ für v194: Die Formteile werden separat als
geschlossene Abschnitte modelliert und danach in einem Mesh-Container
zusammengeführt. Sie sind kein durchgehendes, sauber verschweisstes
Schulter-/Rumpfnetz. Ein geglätteter Übergang kann aus dieser Repräsentation
nicht durch blosses Umbenennen der Datei entstehen. Die Laufzeit kann bis zu
vier Gewichte pro Vertex verarbeiten; v194 nutzt diese Fähigkeit aber nicht.

Der objektive Formvergleich bestätigt die Grenzen der X-Korrektur: Ziel/V194
liegt bei Front-Aspekt 0,425/0,4102, Top 0,180/0,1544 und Seite
2,659/2,6483. Die Seite ist in diesem Kennwert nahe, Front und besonders Top
bleiben zu schmal. Ein guter Mittelwert oder eine passende Seite darf diese
Abweichungen nicht verdecken. Das Candidate-Manifest hält Formfreigabe und
Promotion deshalb offen bzw. blockiert.

Auch die Oberfläche ist im A/B nicht laufzeitgleich: v194s Kandidatenatlas ist
64×32 Pixel, die aktuell referenzierte Minecraft-native Runtime-Textur 64×64.
Formvergleiche müssen deshalb zuerst mit neutralem Clay-Material und danach mit
getrennt geprüften, passenden UVs erfolgen.

## Welche Rolle hat der Renderer?

Der Ozelot wird aktuell als Minecraft-`MobRenderer` mit einer
`ExactMobMeshLayer` gezeichnet. `ExactWeightedRigPose` erzeugt Bone-Matrizen;
`ExactWeightedMobMesh` liest das lokale UMSKIN1-Netz, berechnet die
Vertex-Hautung auf der CPU und schreibt Dreiecke in den Vertex-Buffer. Der
Code unterstützt vier Einflüsse pro Vertex, aber v194s starre One-hot-Zuordnung
verwendet davon nur einen. Dieser Ozelot-Pfad verwendet GeckoLib nicht als
Animator.

UMR bindet GeckoLib 4.8.4 ein und verwendet es bei anderen passenden Modellen.
GeckoLibs GeoModel verbindet Modelldatei, Textur und Animationsdatei; Controller
steuern die Animation. Es ist damit eine sinnvolle Animations-/Asset-Laufzeit,
aber kein Verfahren, das aus einer Referenz automatisch eine gute Körperform
rekonstruiert. Für beliebige UMSKIN1-Dreiecksnetze bleibt UMRs eigener
Mesh-Layer relevant. Ob dieser eigene Pfad oder GeckoLib für ein neues Tier
günstiger ist, muss bei gleicher Geometrie, Pose und Geräte-/Entity-Last
gemessen werden.

Der aktuelle eigene Skinning-Pfad ist CPU-seitig: pro Renderdurchlauf werden
alle Mesh-Vertices verarbeitet; danach werden Flächennormalen und die
Vertex-Ausgaben jedes Dreiecks berechnet. Das ist ein messbarer Prüfpunkt, kein
Beweis, dass der Renderer bereits zu langsam ist. Die vorhandenen Ozelot-FPS
Läufe sind keine kontrollierte GeckoLib-Gegenprobe. Die Anforderung „etwa wie
1.5 oder weniger“ hat noch keine eindeutig benannte Vergleichsversion,
Hardwarekonfiguration oder Messgrenze und bleibt deshalb ein offener
Abnahmeparameter.

### Verifizierte Mod-Integration und Performance-Arbeitshypothese

Der aktive Worktree ist **Forge 47.4.16 / Minecraft 1.20.1 / Java 17**;
im Build sind **GeckoLib 4.8.4** und **Curios 5.10.0+1.20.1** konfiguriert.
Die allgemeinen
NeoForge-/GeckoLib-5-Beispiele aus neueren Skills sind hierfür keine
kopierbaren API-Vorlagen. UMR benutzt GeckoLib tatsächlich für andere
Entities/Items und den eigenen UMSKIN1-Renderer für den Ozelot. Ein
„anderes Modell“ ist daher nicht automatisch ein GeckoLib-Modell: Die Wahl
des Render-/Animationspfads hängt vom Assetformat und den benötigten
Deformationen ab. GeckoLib 4 bietet `GeoModel`-Ressourcen und
Animationscontroller; ein Controller spielt jeweils eine Animation, mehrere
können auf unterschiedlichen Bones zusammenwirken. Das belegt die
[offizielle GeckoLib-4-Dokumentation](https://github.com/bernie-g/geckolib/wiki/Geo-Models-%28Geckolib4%29)
und die [Controller-Dokumentation](https://github.com/bernie-g/geckolib/wiki/The-Animation-Controller-%28Geckolib4%29),
nicht einen automatischen Bild-zu-3D-Generator.
Einige Kommentare und Fehlermeldungen der eigenen `ExactWeightedMobMesh`-
Klasse nennen noch „Tripo“; das ist ein historischer Textrest im Loader,
kein Nachweis, dass die aktuellen nativen v205–v207-Kandidaten mit Tripo
erzeugt wurden.

Eine read-only Zählung des aktuellen Java-Pfads liefert einen konkreten
Optimierungsansatz, **keinen** FPS-Beweis: v205 besitzt 5.112 UMSKIN1-
Vertex-Records, aber nur 912 einzigartige Kombinationen aus Ruheposition
und Skin-Gewichten. v207 hat 5.244 gegenüber 926. `skinAllVertices`
berechnet derzeit jede duplizierte Position pro Renderaufruf erneut;
`renderPositions` verarbeitet 1.704 bzw. 1.748 Dreiecke und schreibt wegen
des vorhandenen degenerierten Quad-Emissionsmusters vier VertexConsumer-
Einträge je Dreieck (6.816 bzw. 6.992). Ein unveränderlicher
Skinning-Index-/Cache-Prototyp könnte die mehrfach identischen Rechnungen
vermeiden, **ohne** UV-Schleifen oder Texturdaten zu teilen. Ob die
zusätzliche Indirektion in der echten JVM schneller ist, muss ein
kontrollierter 1/16/64-Mob-Client-Benchmark samt p95-Framezeit, Speicher-
und Renderprofil entscheiden. Renderer, Exportformat und Runtime werden
dafür vor der Modell-QA nicht umgebaut.

### Curios, CurseForge und Rezeptbuch: vorhandener Stand, offene Wahl

`mods.toml` markiert Curios derzeit als `mandatory = false`. UMR prüft
`ModList.get().isLoaded("curios")`, bevor die separate Compat-Klasse
initialisiert wird. Die King-Slime-Krone ist zugleich ein `ArmorItem` für
den Helm-Slot; Curios ist also zurzeit ein zusätzlicher Ausrüstungsweg,
keine Startvoraussetzung. Forge beschreibt `mandatory = true` ausdrücklich
als Startabbruch bei fehlender Abhängigkeit in den
[1.20.x-Moddatei-Dokumenten](https://docs.minecraftforge.net/en/1.20.x/gettingstarted/modfiles/).
Für CurseForge muss dieselbe Produktentscheidung separat als
Required- oder Optional-Relation gesetzt werden; die
[CurseForge-Projektregeln](https://support.curseforge.com/support/solutions/articles/9000197241-creating-and-submitting-a-project)
beschreiben den automatischen Client-Download bei Required. Ein blosses
`LOGGER.info` bei erkanntem Curios ist **kein** sichtbarer Hinweis bei
fehlendem Curios. Noch offen ist die bewusste Wahl zwischen (A) optional
mit einmaligem verständlichem Hinweis und funktionierendem Helm-Fallback
oder (B) Pflichtmod mit Forge-Startfehler und Required-Relation. Ohne diese
Entscheidung wird `mandatory` nicht umgestellt und nichts veröffentlicht.

Die Ressourcen enthalten 112 Rezept-JSONs: 69 Smithing-Transforms,
25 geformte, 17 ungeformte und ein eigener Nether-Shaped-Typ. Nur fünf
Rezepte haben eine explizite Reward-Advancement; 107 nicht. Der neue
statische [Rezept-Unlock-Audit](evidence/umr-recipe-unlock-audit-20261005.json)
findet bei **allen fünf** vorhandenen Unlock-Advancements eine separate
`requirements`-AND-Gruppe, die das `minecraft:recipe_unlocked`-Kriterium
für genau das zu verleihende Rezept voraussetzt. Das ist ein möglicher
Zirkelschluss: Die anderen Besitzkriterien allein können den Reward nicht
auslösen. Im Java-Quellbaum fand die Suche keine weitere `awardRecipes`-
Vergabe. Das beweist nicht, wie jede Rezeptbuchansicht zur Laufzeit reagiert,
ist aber ein konkreter QA- und Reparaturbefund. Forge erklärt, dass Rezepte über
[Advancement-Rewards ins Rezeptbuch gelangen](https://docs.minecraftforge.net/en/1.20.x/resources/server/recipes/).
Der Arbeitsplan lautet: zunächst im echten Client Besitz- und Crafting-
Trigger für die fünf vorhandenen Fälle testen; danach die 43 Crafting-
Rezepte samt eigener Rezeptart gegen normale Unlock-Kriterien prüfen und
die 69 Smithing-Rezepte separat nach tatsächlichem UI-Verhalten behandeln.
Korrigierte Kriterien und fehlende Freischaltungen erst mit Tests ergänzen.
Diese Content-Änderung ist unabhängig von der Modellfreigabe und wurde
hier nicht vorweggenommen.

## Methodenvergleich

| Methode | Was sie gut kann | Risiko/Grenze | Arbeitsentscheid |
|---|---|---|---|
| Handmodellierte Profil-/Loft-Flächen (v104–v194) | Kleine, flache, gezielt platzierte Flächen; deterministisch, schnell änderbar | Wenn Profile nicht aus der aktuellen Vorlage vermessen werden, bleibt jede Korrektur eine Verformung der falschen Ausgangsform; separate Schalen machen harte Gelenkübergänge | Als historischer A/B-Baseline behalten, nicht erneut skalieren |
| Minecraft-Cuboids/Blockbench | Sehr gut für pixelige Blockformen, klare Ebenen, einfache Bone-Zuordnung und kleine Netze | Lokaler A/B v162/v163 wurde zu säulen-/quaderartig; komplexe Übergänge brauchen zusätzliche Flächen | Für bewusst blockige Mobs und als Low-cost-Baseline weiter testen |
| Einzelansicht nachzeichnen und extrudieren | Sichtbare Kontur einer ausgewählten Kamera lässt sich kontrolliert abbilden | Tiefe und Rückseite sind erfunden; eine passende Seitenansicht beweist keine Front-/Top-Treue | Nur für Teile, deren zusätzliche Ansichten die Tiefe tatsächlich begrenzen |
| Registrierte Mehransichts-Silhouetten / Visual Hull | Begrenzt die äussere Form gleichzeitig durch mehrere Ansichten und macht Lücken im Messmaterial sichtbar | Verliert konkave/verdeckte Form; benötigt konsistente Kamera-/Pose-Registrierung, saubere Masken und gemeinsamen Massstab; voxelbasierte Treppen und dünne Ohren/Beine sind möglich | Gute unabhängige Referenz-Untergrenze, sobald die Registrierung als belastbar markiert ist |
| Blender OpenVDB-/Voxel-Union | Kann sich überschneidende geschlossene Körperteile zu einer gemeinsamen Oberfläche verbinden und ein manifold Netz neu aufbauen | Neue Topologie; UVs und Gewichte müssen neu zugeordnet werden; kleine Teile können verloren gehen; keine automatische Anatomie oder 1:1-Form | Isolierter Naht-Probeversuch, nicht ungeprüft als finales Rig-Netz |
| Direkt vermessene, parametrisierte Querschnitte mit expliziten Brücken | Verbindet Front-/Seiten-/Top-Messungen, lässt grosse Ebenen und Kanten gezielt erhalten und erlaubt eine kontrollierte Rig-Grenze | Braucht zuerst echte Annotationen, registrierte Ansichten und geschützte Gelenk-/Merkmalsbereiche | Bevorzugte nächste Formmethode für den Ozelot |
| Differenzierbares Mehransichten-Rendering | Kann Kamera- und Formparameter gemeinsam an Renderings anpassen | Forschungsansatz statt fertigem Minecraft-Modeler; Kalibrierung, Constraints, Dependencies und GPU-/Renderkosten bleiben | Späterer lokaler Machbarkeitstest; keine Installation oder Cloud-Ausweichlösung in diesem Schritt |

Der lokale Registrierungsdatensatz kennzeichnet die sechs Ansichten ausdrücklich
als vorläufig und die Pose-Konsistenz als nicht bestätigt. Deshalb wird die
Visual-Hull-Methode noch nicht als Wahrheit oder finaler Fit behandelt. Der
Blender-5.2-Remesh ist besonders als Verbindungsprobe geeignet: Die Blender-
Dokumentation beschreibt eine neue manifold Topologie mit möglichem
Volumenerhalt, weist aber auch auf verlorene Daten-Layer und dünne Teile hin.
Das spricht für eine isolierte Körper-/Beinwurzel-Probe und gegen ein blindes
Remesh des gesamten fertigen Tiers.

## Wiederverwendbare UMR-Pipeline

```text
Referenz + Hash
    ↓
Annotationen, Masken, Landmarken und Kameratest
    ↓
isolierte Geometrie-A/Bs: Cuboid | gemessene Loft-Brücken | Visual-Hull-Kontrolle
    ↓
Clay-Sechsansicht und Fehler je Ansicht/Region
    ↓ nur nach Formentscheidung
UV/Texture → Rig-Gewichte/Pivots → Animationen im echten Client
    ↓
gleiches Benchmark-Szenario → menschliche Freigabe → erst dann Runtime-Promotion
```

Für das nächste Ozelot-A/B bleibt die Form zunächst texturfrei. Drei
Vergleichsarme werden in identischer Kamera/Beleuchtung vorbereitet:

- **A — Baseline:** unveränderter isolierter v194-Mesh, nur Clay-Render.
- **B — gemessene Loft-Brücke:** aktuelle Referenzstationen aus registrierten
  Silhouetten; Rumpf plus proximale Schulter-/Hüftübergänge als gemeinsame
  Vertex-Topologie. Unterschenkel, Pfoten und Schwanzsegmente behalten eigene
  Gelenk-Bones.
- **C — Silhouetten-Untergrenze:** Visual-Hull/Voxel-Union derselben
  kalibrierten Eingaben, zunächst statisch; zeigt, welche Aussenform durch die
  Bilder tatsächlich bestimmt ist und welche Tiefe weiterhin unbekannt bleibt.

Zuerst müssen die Kamera-/Masken-Koordinaten manuell gegengeprüft und die
Registrierung von „provisorisch“ auf belegt oder ausdrücklich eingeschränkt
gebracht werden. Wenn dieser Gate nicht besteht, gibt es keinen belastbaren
1:1-Silhouettenwert. Bei B werden Verbindungsringe wirklich verschweisst;
benachbarte Schulter-/Hüftvertices bekommen kontrollierte Übergangsgewichte.
Das Gelenk, Knie, Fusskontakt, gespiegelt getrennte Beine und die Tail-Chains
werden danach mit Pose-Sweeps geprüft. Kein pauschales Smooth-Shading und keine
Flächenglättung der grossen Körperebenen.

## Wiederverwendbarkeit für weitere Kreaturen

Gemeinsame Werkzeuge sollen Referenznachweis, Meshformat, UV-/Materialprüfung,
Bone- und Pose-Audit, LOD sowie Client-Benchmark vereinheitlichen. Anatomie,
Proportionen und Animation bleiben archetyp- und mob-spezifisch:

| Archetyp | Rigskelett als Startpunkt | Form-/Bewegungsrisiken |
|---|---|---|
| Vierbeiner | Becken/Rumpfstationen, vier einzelne Bein-Ketten, Kopf/Nacken, optional Schwanz | Schulter-/Hüftanschluss, diagonaler Schritt, Boden-/Pfoten-Kontakt |
| Humanoid | Becken/Wirbelsäule/Kopf, paarige Schulter–Arm–Hand- und Hüfte–Knie–Fuss-Ketten | Hände/Items, Schulterverformung, Sitz-/Angriffspose |
| Insekt | Kopf/Thorax/Abdomen; drei Beinpaare (oder artspezifisch mehr), Antennen, optionale Flügel | dünne Anhänge, Beinüberschneidung, viele Bones/Vertex-Aufrufe |

Das sind Gerüste, keine gemeinsamen Körperformen. Ein künftiges Basissystem
soll sowohl starre Cube-/Part-Modelle als auch verbundene gewichtete
Dreiecksnetze unterstützen können. Pro Archetyp wird erst nach einem
repräsentativen, freigegebenen Mob entschieden, welcher Pfad gewinnt.

## Abnahmekriterien und offene Gates

1. Unveränderte aktive Referenzquelle, Hash, Masken-/Landmarkenquelle und
   Kameramassstab sind festgehalten; Zweifel an Rück-/Unterseiten bleiben
   sichtbar als unbekannt markiert.
2. Jede der sechs Hauptansichten erhält ihren eigenen Silhouetten-/Kontur- und
   Landmarkenvergleich. Keine Ansicht wird durch einen gemittelten Score
   versteckt. Formkanten und Gesichtsmerkmale werden getrennt von Farbe/Licht
   geprüft.
3. Gemeinsame Körperoberflächen besitzen echte gemeinsame Vertices; Mesh-
   Komponentenzahl, offene/non-manifold Kanten, Bone-Gewichte und Restpose sind
   maschinell auditiert. Eine statische Szene allein zählt nicht als Rig-QA.
4. Textur/UVs werden nach der Formprüfung gegen die richtige Runtime-Auflösung
   und die Referenzmerkmale kontrolliert.
5. Walk, Idle, Hocken/Pounce, Angriff, Hurt/Death und Pfotenkontakt werden im
   echten Forge-Client betrachtet; danach erst FPS und p95-Framezeit für 1/16/64
   Instanzen mit identischer Szene auf einem dokumentierten Zielgerät.
6. Renderer-A/B: Vanilla Cubes, GeckoLib 4.8.4 GeoModel und eigener UMSKIN1-Pfad
   mit gleicher sichtbarer Detail-/Animationslast. Entscheide anhand des
   gemessenen Produkts; GeckoLib wird nicht pauschal entfernt, und ein eigener
   Renderer wird nicht pauschal als schneller bezeichnet.
7. Sichtbare menschliche 1:1-Entscheidung, vollständige QA und Benutzerfreigabe
   vor jedem Runtime-Wechsel. Bis dahin bleiben Runtime-Dateien unverändert.

Separat später: optionale Curios-/CurseForge-Abhängigkeit, Startmeldung bei
fehlender optionaler Mod, Items und Rezeptbuch-Rezepte. Diese Integration wird
nicht mit der Ozelot-Geometrie oder dem Renderer-Benchmark vermischt.

## Geprüfte Dokumentation und lokale Evidenz

- [Blender 5.2 Remesh](https://docs.blender.org/manual/en/5.2/sculpt_paint/sculpting/tool_settings/remesh.html)
- [GeckoLib 4 Geo Models](https://github.com/bernie-g/geckolib/wiki/Geo-Models-%28Geckolib4%29)
- [GeckoLib 4 Animation Controllers](https://github.com/bernie-g/geckolib/wiki/The-Animation-Controller-%28Geckolib4%29)
- [Forge 1.20.x Custom Model Loaders](https://docs.minecraftforge.net/en/1.20.x/rendering/modelloaders/)
- [Differentiable Stereopsis (CVPR 2022)](https://arxiv.org/abs/2110.05472)
- Aktuelle Referenzregistrierung: `tools/free_mesh/ocelot_sixview_registration.py`
  (sechs Kameras vorläufig; Pose-Konsistenz nicht bestätigt).
- Silhouettenhülle: `tools/free_mesh/visual_hull_voxels.py` (erwartet bereits
  segmentierte und registrierte Kameramasken; behauptet selbst keine Qualität).
- Laufzeit: `ExactWeightedMobMesh.java`, `ExactWeightedRig.java`,
  `ExactWeightedRigPose.java` und `LivingOcelotRenderer.java`.
- Isolierter Status/Fehlervergleich: `Modelle/Exports/umr-studio/ocelot/`
  `native-v194-authored-loft-flat-fullness-20260929/`.

## Arbeitsfortschritt 4. Oktober 2026: Visual-Hull-Gegenprobe

Im isolierten Kandidaten
`Modelle/Exports/umr-studio/ocelot/reference-registration-20261004/` wurde
ein zweiter, unabhängiger Geometriearm gebaut. Die unveränderte sechsansichtige
Referenz wird lokal in Vordergrundmasken umgewandelt und mit den eingetragenen
orthografischen Kameras geschnitten. Das ist keine Bild-zu-Mesh-KI und kein
automatisches Anatomie-Rig: Jeder Voxel bleibt nur dann erhalten, wenn sein
Zentrum in allen sechs projizierten Masken Vordergrund ist; danach werden die
freiliegenden Voxel-Flächen als eine verbundene Oberfläche exportiert.

| Variante | Auflösung und Netz | Sichtbefund | Entscheid |
|---|---:|---|---|
| v194 Loft-Baseline | 1'256 Dreiecke; 3'768 Vertex-Einträge, 26 Bones | Gezielte flache Abschnitte und vorhandenes Textur-/Rig-Gerüst; Ursprung ist jedoch eine ältere, nicht freigegebene Formstudie. Die Teile teilen keine Vertex-Topologie, und jeder Vertex hat nur einen Bone-Einfluss. | Als Vergleich behalten; nicht weiter pauschal skalieren. |
| Visual Hull, grob | 156×44×64 Zellen; 18'506 Vertices / 37'012 Dreiecke; ein geschlossener Zusammenhang | Zeigt den Mehransichten-Umriss, ist bei Körper, Kopf und Pfoten sichtbar stufig/quaderartig und hat keine semantisch trennbaren Gelenke. | Nur als Form-Untergrenze/Diagnose. |
| Visual Hull, feiner | 280×80×128; 63'866 Vertices / 127'728 Dreiecke; ein geschlossener Zusammenhang | Weniger Treppung, aber dieselbe breite, kastenartige Silhouette. Die höhere Auflösung löst den Formfehler nicht und vervielfacht die Geometrie. | Rohnetz nicht für den Minecraft-Renderer übernehmen. |
| Glättung + Collapse-Decimation | 25'183 ausgewertete Vertices / 50'362 Dreiecke | Die Kontur bleibt im Clay-Render zu rechteckig; Glätten allein erschafft weder die fehlende Anatomie noch eine gute Gelenkgrenze. Dezimation kann kleine Merkmale verschieben. | Als verworfener Prozessversuch dokumentieren, nicht als Gewinner. |

Beim Export in Blender-Z-oben wurde die Z-Achse gespiegelt. Der erste PLY-
Versuch hatte deshalb umgekehrte Quad-Windungen; die Windung ist inzwischen
beim Export korrigiert. Das erklärt nicht die flache Form: Auch mit korrekten
Normalen, feinerem Raster und einem Glättungs-/Dezimationsversuch bleibt der
Rumpf ein beinahe rechteckiger Mantel. Der Hauptgrund ist methodisch: Eine
Visual Hull kennt nur Vordergrundsilhouetten. Sie kann keine Konkavitäten,
verdeckte Übergänge oder Abschnitte rekonstruieren und ist bei den hier noch
unbestätigten Kamera-/Posenregistrierungen zusätzlich unsicher. Eine einzige
geschlossene Komponente ist deshalb noch kein gutes, bewegliches Tier.

Die exakte 3D-Formdatei und Clay-Renderings des Gegenversuchs liegen neben
ihrem Hash-/Topologiebericht im genannten Kandidaten. Der 3D-Probeaufbau ist
statisch und nicht freigegeben. Alle sechs Kameraeinträge bleiben
provisorisch; die Gesamtmaskenbreiten weichen zwischen Front/Top um 13,72 %,
Front/Rear um 4,76 % und Front/Bottom um 27,30 % ab. Vor einem belastbaren
Silhouetten-Fit braucht es daher semantisch markierte Körper-, Kopf-, Tail-,
Bein- und Pfotenbereiche sowie eine Pose-/Kameraprüfung.

**Nächster bevorzugter Versuch ist die gemessene Loft-Brücke (Methode B), nicht
noch mehr Glättung der Visual Hull:** aktuelle Referenz-Landmarken in
Querschnittsstationen übertragen, Brust/Schulter und Becken/Hüfte mit einer
wirklich gemeinsamen Vertex-Topologie bauen, die vier proximalen Beine sichtbar
weit in den Rumpf führen und Unterschenkel/Pfoten an getrennten Gelenk-Bones
beweglich halten. Danach kommen dieselben sechs Clay-Kameras, Kontur-/Landmark-
Fehler je Ansicht und ein Pose-Sweep. Textur und Laufzeit-Renderer bleiben bis
dahin getrennte Gates. Dieser Arbeitsgoal bleibt aktiv; Runtime-Dateien wurden
für diese Gegenprobe nicht geändert.

## Arbeitsfortschritt 4. Oktober 2026: Beinwurzeln und Voxel-Union

Ein zweiter Blender-Test im isolierten Kandidaten
`authored-proximal-root-test-20261004/` untersuchte den sichtbaren Anschluss
der Beine. Der Bounds-Audit zeigt vertikale Überlappungen zwischen Rumpf und
oberen Laufteilen (Vorderläufe Y=9,05–17,66, Oberschenkel Y=10,03–19,55,
Rumpf-Owner Y=9,19–16,82; UMSKIN1-Y steigt nach unten). Diese Bounding-Box-
Überlappung allein beweist noch keine geschlossene Schulter-/Hüftverbindung.

Der v194-Diagnosemesh startet als Dreiecks-Soup: 3'768 Vertex-Einträge,
1'256 Dreiecke, 1'256 topologische Inseln. Ein Positions-Weld reduziert das
auf 732 Vertices, lässt aber 35 Inseln und 80 Rand-/nicht-mannigfaltige
Kanten zurück. Der lokale Blender-Voxel-Remesh mit 0,20 Einheiten plus
leichter Glättung ergibt 32'430 Vertices, 64'848 Dreiecke und drei
geschlossene/manifolde Komponenten. Im Clay-Bild wirkt die Körper-/Beinwurzel
fliessender als beim Loft; die grossen Referenzflächen und chamfered Kanten
werden jedoch zu rund. Zudem verwirft Remesh Quell-UVs und Bone-Gewichte; die
Geometrie ist noch statisch und für einen mobilen Renderer relativ gross.

Damit ist „separat in eine Mesh-Datei gepackt“ nicht gleich „anatomisch
verschweisst“. Eine globale Remesh-Lösung zeigt den Nahtvorteil, ist aber
stilistisch und technisch nicht der Gewinner. Die nächste Formiteration soll
eine gezielte hybride Schulter-/Hüftbrücke behalten: gemeinsame Rumpf-/Lauf-
Vertex-Ringe, kontrollierte Übergangsgewichte auf den vorhandenen Body- und
Lauf-Bones, unveränderte Knie-/Pfotenlage. Anschliessend braucht sie sowohl
Sechsansicht-Silhouettenprüfung als auch Walk-/Pose-Sweeps. Die neuen Mess-
und Remeshberichte liegen in `authored-proximal-root-test-20261004/`;
Runtime-Dateien blieben auch dabei unberührt.

Der aktive Arbeitsgoal bleibt offen. Dieses Dokument ist ein nachprüfbarer
Arbeitsplan und Ursachenbefund, keine Behauptung, dass das Tier schon 1:1,
texturiert, animiert oder performant freigegeben wäre.

## Arbeitsfortschritt 4. Oktober 2026: Stationsbreiten und Exact Boolean

Eine neue Querschnittsmessung im
`reference-registration-20261004/evidence/reference-station-profiles-20261004.json`
verglich Top/Bottom-Breiten an identischen Längsstationen und Front/Rear an
identischen Höhen. Die starke Bottom-Abweichung sitzt vor allem lokal:
bei X=−0,5 sind Top/Bottom 0,919/0,939 Einheiten breit, bei X=0,0
hingegen 1,129/1,369 und bei X=+1,2 wieder 1,097/1,092. Eine pauschale
Breiten- oder Kameraskalierung wäre damit falsch. Die unsegmentierte Maske
kann nicht entscheiden, ob die lokale Ausbuchtung Bauch, Bein/Pfote,
Perspektive oder Pose ist. Die Referenzkalibrierung bleibt offen.

Der frühere Kandidatenvergleich wurde um einen nativen Exact-Boolean-Test
ergänzt. `v122` verteilte nur Bone-Gewichte; `v188/v191` bewegten
Wurzelpunkte ohne echte Flächenvereinigung; `v123` verband nur
Rumpfringe. Im isolierten
`authored-exact-union-test-20261004/` wurden deshalb Rumpf und vier
Oberbeinschalen aus der alten, handmodellierten Quellform in Blender 5.2
exakt vereinigt. Das ergibt **eine geschlossene Komponente mit 256 Vertices,
508 triangulierten Flächen und 0 offenen/nicht-mannigfaltigen Kanten**.
Die grossen flachen Flächen bleiben erkennbar; der globale Voxel-Remesh
hatte sie deutlich stärker verrundet.

Der Clay-Befund ist trotzdem negativ für eine Freigabe: Die
Schulter-/Hüftschnitte sind rau, die Oberbeine zu grob, und Kopf, Unterbeine,
Pfoten und Schwanz bleiben unabhängig überlappende Schalen. Exact Boolean
beweist nur, dass eine lokale, manifold Verbindung technisch machbar ist;
es macht die alte Quellform weder referenztreu noch animierbar. UVs,
Bone-Gewichte und Pose-Sweeps fehlen. Der 508-Dreiecks-Wert ist wegen der
anderen Ausgangsform **kein fairer Performancevergleich mit v194**.

Der nächste sinnvolle Formschritt ist eine semantisch vermessene,
kontrollierte Rumpf-/Beinringbrücke mit eigenen Ober-/Unterbein- und
Pfoten-Bones sowie Übergangsgewichten. Bis zur Sechsansicht-Formfreigabe und
vollständigen Rig-/UV-/Client-/Leistungs-QA bleibt die Runtime unverändert.

## Arbeitsfortschritt 4. Oktober 2026: eigentliche Rumpf-/Rig-Ursache

Die rückwärts vergleichende Owner-Prüfung fand einen konkreten Fehler, der
mit weiterem Glätten nicht zu beheben wäre. In
`native-v104-authored-loft-hybrid-20260924/source/build_v104_authored_loft_hybrid.py`
wird der alte Vorwärts-X-Wert zuerst in UMSKIN1-Z umgerechnet. Die danach
aufgerufene Körper-Owner-Auswahl liest aber `centroid[0]`, also die
**seitliche** UMSKIN1-X-Achse. Dadurch gehören linke/rechte Rumpfflanken
verschiedenen Bones namens Brust und Becken, statt Front/Mitte/Heck
entsprechend der Rig-Hierarchie zu trennen. Ein isolierter 35°-Torso-
Bone-Test macht die Fehlzuordnung sichtbar.

v194 verschärfte das Problem unbeabsichtigt: Seine Owner-lokale X-Skalierung
verwendete drei Mittelpunkte (Becken −0,48, Mitte 0, Brust +0,48).
Dieselbe vormals geschlossene Rumpffläche bekam an den Owner-Grenzen
verschiedene Koordinaten. Der reine Positions-Weld ergibt:

| Schritt | Korrektur | Rumpf-Komponenten | offene Kanten | maximaler lokaler 35°-Grenzspalt |
|---|---|---:|---:|---:|
| v193 | ältere Loft-Basis | 1 | 0 | nicht als gute Rig-Pose belegt |
| v194 | drei Owner-lokale Breitenachsen | 6 | 80 | schon im Ruhezustand getrennt |
| v195 | gemeinsame Breitenachse | 1 | 0 | 9,605 |
| v196 | echte longitudinale Torso-Owner | 1 | 0 | 2,891 |
| v197 | identische 50/50-Gewichte an zwei Grenzringen | 1 | 0 | 0,000 im lokalen Matrix-/Gewichtstest |

v195 verschiebt gegenüber v194 nur Torso-X um maximal 0,0432; 26 Bones,
1’256 Dreiecke und sämtliche UVs bleiben. v194/v195-Silhouetten sind unter
äquivalenter Orthoprojektion zu 99,32 % (Front), 99,99 % (Seite) und 99,34 %
(Top) deckungsgleich. Diese Werte vergleichen **zwei Kandidaten**, nicht
die sechsansichtige Referenz. v196 korrigiert 85 von 140
Rumpfdreieck-Ownern, ohne Ruhepositionen zu ändern. v197 ändert 96
Vertex-Einträge an 16 gemeinsamen Ringpositionen auf identische
Zwei-Bone-Gewichte. Der lokale Pose-Audit prüft −35/−20/+20/+35° mit allen
vier Gewichtskanälen; der Java-Renderer unterstützt denselben
Vier-Einfluss-Ansatz. Trotzdem bleibt ein echter Client-/Animations-
Gegentest Pflicht.

Die v197-Reparatur löst **nur** Rumpf-Topologie und Rumpf-Bone-Grenzen.
Sie verbindet nicht die separat geschlossenen Oberbeine mit Schulter/
Hüfte, korrigiert nicht die aus der alten, ungeprüften Loftstudie stammende
Tierform und beweist weder UV-Qualität noch Performance. Der nächste
Formschritt bleibt semantische Referenzlandmarken + gezielte, flache
Rumpf-/Beinwurzelbrücke; anschliessend folgen bewegte Posen,
Minecraft-Client, UV und Leistungsprobe. Bis zur Formfreigabe bleibt
die Runtime unverändert.

### Zweiter Schulter-/Hüft-Union-Versuch direkt auf v197

Der ältere Exact-Boolean-Test benutzte die ursprünglichen Python-Schalen.
Ein neuer A/B verwendete stattdessen **v197s tatsächlichen UMSKIN1-Rumpf**
und vier obere Laufteile, jeweils vorher nach Position geschweisst. Alle
fünf Eingangsobjekte waren einzeln geschlossen und mannigfaltig.
Exact Union kollabierte beim linken Hinterbein in allen 24
Vereinigungsreihenfolgen auf ein fast leeres Netz. Weder die
Hole-Tolerant-Option noch der Float-Solver reparierten den Fall;
Exact Self-Intersection liess eine nicht-mannigfaltige Kante.
Blenders Manifold-Solver bestand hingegen alle 24 Reihenfolgen:
330 Vertices, 656 triangulierte Flächen, eine geschlossene Komponente,
null offene Kanten. Die
[offizielle Blender-5.2-Boolean-Dokumentation](https://docs.blender.org/manual/id/5.2/modeling/modifiers/generate/booleans.html)
nennt Exact allgemein überlappungsfähig und Manifold auf mannigfaltige
Eingaben beschränkt; der obige Unterschied ist unser gemessener
Spezialfall, keine pauschale Solver-Rangliste.

Das Clay-Bild des Manifold-Ergebnisses bleibt visuell ungeeignet:
rechteckiger Längsrumpf, grobe Schulter-/Hüftkeile, keine fein
abgestimmte Beinanatomie. Es ist zudem statisch, ohne UVs und Gewichte
an den Schnittflächen. Eine **saubere Union ist nicht gleich eine
referenztreue, bewegliche Katze**. Wir behalten die Option als
Topologie-Probe, aber nicht als Gewinner für v197s Nachfolger.
Eine gemessene anatomische Ringbrücke bleibt der nächste Formarm.

## Arbeitsfortschritt 4. Oktober 2026: zwei referenzgeführte Beinmethoden

Der alte v197-Körper verwendet trotz seines neuen, reparierten Rumpf-Rigs
noch die Beine einer frei entworfenen, nicht freigegebenen Loftstudie vom
3. September. Im Projekt lagen später bereits direkt nach der sichtbaren
RECHTS-Referenz nachgezeichnete Profile. Das erklärt einen grossen Teil der
zu geraden, zu kurzen Stützen, die Andrin bemängelt hatte. Zwei neue,
vollständig isolierte Kandidaten ersetzen ausschliesslich die zwölf
Beinschalen auf v197s identischem Rumpf-, Kopf-, Schwanz- und 26-Bone-Stand:

| Kandidat | Lokale Methode | Dreiecke gesamt | Seiten-IoU gesamt | Hinterbein | Vorderbein |
|---|---|---:|---:|---:|---:|
| v197 | alte frei entworfene Profile | 1’256 | 0,5673 | 0,5115 | 0,4872 |
| v198 | direkt nachgezeichnete 2D-Konturen als volle Beinschalen, konkave Enden per Ear-Clipping | 1’640 | 0,7457 | 0,7901 | 0,7450 |
| v199 | aus denselben Konturen geordnete anatomische Querschnitt-Lofts | 1’704 | 0,7403 | 0,7857 | 0,7329 |

Die IoU-Prüfung registriert die unveränderten Kopf-/Schwanz-Extrema und den
Bodenpunkt von v197 einmal und verwendet **genau dieselbe** Skalierung und
Verschiebung auf allen drei linken Clay-Rendern. Die Zielmaske ist die
bereits extrahierte RECHTS-Ansicht des unveränderten 1536×1024-Referenzblatts.
Rot/Blau-Weiss-Fehlerkarte, Pixelzahlen, Quellen und Umrechnung stehen in
`native-v199-sectioned-limb-profile-20261004/evidence/locked-side-mask-ab.*`.
Das ist nur eine vorläufige 2D-Silhouette: Kameras und Posen sind nicht
kalibriert; Tiefe, Gelenkbewegung und die übrigen fünf Ansichten werden von
diesem Wert nicht freigegeben.

Beide neuen Beinkonstruktionen bestanden UMSKIN1-Roundtrip und besitzen je
zwölf einzeln geschlossene Schalen ohne offene oder nicht-mannigfaltige
Kanten. v198 folgt der Seitenkontur minimal genauer und ist etwas sparsamer.
v199 modelliert den verdeckten Tiefenverlauf über Querschnitte und wirkt in
Clay-Seite und Front für das bewegliche Tier etwas weniger stufig. Ein
hierarchischer lokaler Pose-Probe mit vier gespeicherten Gewichtskanälen
bewegte bei v199 Vorder-/Hinteroberbein, Unterbein und Pfote ohne
Nichtbein-Owner zu bewegen; das ist **kein** echter Minecraft-Client-Test.

Die neuen Oberbeine reichen nun sichtbar höher an Schulter und Hüfte.
Dennoch sind es separat geschlossene, überlappende Schalen, keine
verschweissten Rumpf-/Beinwurzeln. v199s texturierter Render zeigt zusätzlich
zu wenig Flecken am Hinteroberschenkel und Streifen am Vorderlauf. Weder
Form, UVs, Animation noch FPS sind freigegeben. Die Mehrzahl von Dreiecken
ist ein messbarer Ressourcenanstieg, aber noch keine FPS-Messung.
Nächster gezielter Schritt: die flache, referenzgeführte Wurzelbrücke und
Übergangsgewichte auf der besseren anatomischen Basis, danach Sechsansicht,
Bewegungsnaht, Textur, echter Client und Leistung. Runtime unverändert.

### v200: Manifold-Union auf den neuen v199-Oberbeinen

Eine zweite, isolierte Manifold-Probe verwendete diesmal nicht die alten
v197-Beine, sondern v199s anatomisch vollere Querschnitt-Läufe. Die vier
einzeln geschlossenen Oberbeinschalen wurden mit dem geschlossenen Rumpf
vereinigt. Das statische Ergebnis ist technisch gut: 437 Vertices,
870 triangulierte Flächen, eine Komponente, keine offenen oder
nicht-mannigfaltigen Kanten. Es ist nicht geriggt und hat keine erhaltenen
UVs oder Übergangsgewichte.

Dieselbe v199-Drei-Viertel-Clay-Kamera, Beleuchtung und das gleiche Material
zeigten aber **keinen sichtbaren Formgewinn**: Der mechanische Bildvergleich
findet weder gesamt noch an Schulter/Hüfte Pixel über 8 RGB-Stufen
Differenz. Der Boolean entfernt verborgene Überlappungsflächen, aber er
gestaltet keine neue Aussenkontur. Zusammen mit der älteren v197-Probe sind
damit zwei Varianten derselben reinen Union ohne anatomischen Nutzen
belegt. Weitere reine Boolean-Wiederholungen sind kein sinnvoller
Formschritt. Die nächste Darstellung muss die Anschlussgeometrie selbst
ändern: vermessene Rumpf- und Oberbeinringe, kontrollierte flache Brücke,
passende UVs und übergehende Gewichte, danach Bewegungstest. v200 bleibt
ein gesperrter Topologiebeweis und die Runtime unverändert.

Die anschliessende Ruheform-Vermessung steht in
`native-v199-sectioned-limb-profile-20261004/evidence/root-section-ledger.json`.
Im UMSKIN1-System ist Y nach unten: Der vordere Oberbein-Topring bei Y=8,70
liegt an seinem Längsmittelpunkt 0,5047 Modelleinheiten über dem linear
interpolierten Rumpfdach; der hintere Ring bei Y=9,82 liegt 0,1243 darunter.
Die seitlichen Ringgrenzen liegen innerhalb der groben Rumpfextrema.
Diese Extremwert-Interpolation beweist keine tatsächliche 3D-Innenlage,
erklärt aber, warum eine Union wenig Aussenkontur erzeugt. Sie liefert
die Ringstationen und Pivotwerte für die nächste kontrollierte
Anschlussform und Gewichtsverteilung.

### v201: begrenzte Glättung der neuen Schnittlinien ebenfalls verworfen

Als anderer lokaler Formversuch wurden in v200s vereinter Oberfläche nur
78 neu entstandene Schnittpunkte plus direkte Nachbarn bearbeitet:
102 Vertices in den Schulter-/Hüftzonen, zweimal Laplacian-Faktor 0,28.
Das Netz blieb geschlossen und mannigfaltig, die maximale Verschiebung
betrug aber 0,9069 Modelleinheiten. In der exakt gleichen schrägen Clay-
Kamera entstanden dreieckige Einzüge und harte Schattengrenzen. Der gesperrte
Referenz-Seitenvergleich änderte sich praktisch nicht: Gesamt-IoU
+0,000052 gegenüber v199, Vorderbein −0,002157. Mehr Glättung wäre
keine begründete Lösung. v201 ist als Formversuch fehlgeschlagen.

Die Evidenz trennt nun drei Probleme: v199 verbessert die sichtbare
Beinsilhouette; reine v200-Union verbessert nur verborgene Topologie;
v201-Relaxation verschlechtert die räumliche Anschlussform. Ein
brauchbarer Nachfolger muss zuerst die äussere Schulter-/Hüftfläche
aus kontrollierten Querschnitten neu zeichnen und danach den
verbundenen, gewichteten Bewegungssitz konstruieren. UV-/Client-/FPS-
Freigaben bleiben offen; Runtime unverändert.

## Arbeitsfortschritt 5. Oktober 2026: Stellung und Wurzelkappen

Die fix registrierten Seiten-Scanlines zeigten bei v199 beide Beinpaare um
ungefähr 10–17 Zielpixel zu weit hinten. Ein neuer isolierter v202 verschiebt
alle zwölf Bein-Schalen samt zwölf Pivots um 0,85 UMSKIN1-Einheiten nach vorn,
ohne Y/Bodenkontakt, Rumpf, UVs, Gewichte, Bone-Hierarchie oder Textur zu
ändern. UMSKIN1-Roundtrip und sechs Clay-Ansichten bestanden. Die vorläufige
Seiten-IoU steigt von 0,740311 (v199) auf 0,809058; für Vorder-/Hinterbeine
von 0,732911/0,785701 auf 0,841798/0,896260. Die Kamera-/Pose-Registrierung
ist weiter nicht kalibriert: Diese Werte sind keine 1:1-Freigabe.

Eine direkte Blender-Nächstflächenmessung am tatsächlichen geschlossenen
Rumpf erklärt einen sichtbaren 3D-Fehler: Die beiden v202-Vorderbein-Topkappen
stehen bis 0,66770 Modelleinheiten ausserhalb der Rumpfoberfläche. Eine
synthetische Viergelenk-Pose lässt sie noch 0,36666/0,66770 Einheiten
herausragen. Die gute Seitenmaske verdeckt damit eine schlechte
Schulterwurzel. Die geometrisch verbundene Boolean-Union zeigte zwar
Rumpfkontakt, reparierte weder diese Aussenform noch UVs/Gewichte.

v203 testet genau eine andere, messbare Konstruktion: Die acht eindeutigen
Topring-Punkte pro Vorderbein werden von Y=8,70 auf Y=9,60 unter das
Rumpfdach gesetzt. Alle anderen Koordinaten und alle Gewichte bleiben gleich.
Der kleinste Innenabstand beträgt danach 0,21754 im Ruhezustand und in der
getesteten Pose vorne links/rechts 0,26067/0,21754 Einheiten; beide vorderen
Abschlussflächen bleiben verborgen. Ein per-Bein-Manifold-Kontakttest zeigt
weiterhin ein geschlossenes Rumpf-/Oberbein-Volumen. Die obere Schulterspitze
verschwindet im Drei-Viertel-Bild; die tiefere seitliche Rille bleibt wegen
getrennter überlappender Schalen sichtbar. Die Seiten-IoU sinkt gegenüber v202
leicht auf 0,804825 gesamt und 0,829099 vorne. Dieser Trade-off wird nicht
mit einer unkalibrierten Einzelansicht entschieden.

Die neue lokale Erzeugungs- und Prüfkette ist reproduzierbar:
`build_v202_registered_leg_stance.py` →
`build_v203_concealed_front_root_cap.py` → Blender-Sechsansicht/3D-Clay →
`audit_ocelot_root_cap_containment.py` → separater hierarchischer
`build_ocelot_limb_pose_probe.py` →
`audit_ocelot_pose_root_contact.py` → gesperrtes QA-Manifest. Das ist keine
Bild-zu-3D-KI, kein GLB-Import und keine GeckoLib-Erzeugung. Beine und Rumpf
werden weiterhin als einzeln geschlossene Teile in **einen** UMSKIN1-Container
geschrieben. Das viergewichtige Rig kann sie lokal bewegen. „Smooth“ bedeutet
hier eine anatomisch flache/angeschrägte Aussenform mit kontrollierter
Schulterfläche und Übergangsgewichten, **nicht** bloss Smooth-Shading oder
Laplacian-Relaxation. Die bisherige Vertiefung beweist, dass eine echte
Schulter-/Rumpfbrücke noch fehlt.

Der texturierte v203-Sechsansichtstest zeigt weiterhin waagrechte
Vorderlaufstreifen und eine fast leere Hinterkeule. Form-, UV-, Rig-, echte
Client- und Performance-Stufen bleiben daher bewusst gesperrt. Nächste
Formarbeit: Rumpf- und Beinwurzelringe samt Gewichtsgradient aus mehreren
Referenzansichten gezielt konstruieren, danach einen **Winkel-Sweep** auf
Kontakt, Durchstich und Naht prüfen. Erst mit freigegebener Form folgen
Flecken/UVs, Animationen im tatsächlichen Minecraft-Client und gemessene
Geräte-/Entity-Last. Runtime-Dateien wurden für v202/v203 nicht verändert.

### v204: alle vier Beinwurzel-Kappen im Einzelbein-Winkelbereich verborgen

Der erste lokale ±45°-/5°-Sweep bestätigte die v203-Vorderkappen, entdeckte
aber an beiden Hinteroberschenkeln bis 0,83372 Einheiten Austritt bei rund
+40°. Eine isolierte Hypothese setzte nur die je acht hinteren Topring-Punkte
1,60 Einheiten tiefer, von Y=9,82 auf 11,42; der zweite Ring bleibt bei
Y=11,99. v204s wiederholter Sweep meldet für alle vier Kappen Innenlage:
vorne mindestens 0,08935, hinten 0,35576 Einheiten. Die Seitenmaske ist
pixelgleich zu v203 (Gesamt-IoU 0,804825), denn diese hinteren Kappen waren
in der Ruheansicht schon verdeckt. Eine gebackene Viergelenk-Pose und
einzelne Manifold-Kontakttests bestanden ebenfalls. Der Sweep dreht jeweils
nur ein Oberbein und misst nur dessen acht Kappenpunkte, **keine** gesamte
Schulter-/Hüftfläche, Animation oder den echten Client.

Eine neue farbige Besitzergruppen-Nahansicht (`root-owner-closeup.png`) trennt
Rumpf (blau), Vorderbeine (orange) und Hinterbeine (grün). Sie zeigt, dass
die Schulterspitze nun nicht mehr von der Abschlusskappe kommt: Im zweiten
und dritten Vorderbeinring stehen je drei andere Punkte ausserhalb des
Rumpfs (maximal 0,78998/0,51556 Einheiten). Daher wäre noch mehr simples
Kappen-Versenken nutzlos. Das ist ein anderer, lokal messbarer Formfehler.

### v205: tatsächliche Rumpffläche führt die vordere Wurzel

Ein weiterer isolierter A/B verwendet statt globalem Smooth oder ganzer
Ringverschiebung die nächstgelegene Oberfläche des *geschlossenen aktuellen
Rumpfs*. Je sechs hervorstehende eindeutige Punkte pro Vorderoberbein aus
den beiden oberen Wurzelringen werden entlang dieser Flächennormalen
iterativ auf mindestens rund 0,10 Einheiten Innenabstand gebracht.
Maximaler Punktweg: 1,16074 Einheiten. 72 duplizierte Vertex-Records ändern
ihre XYZ-Koordinaten; UVs, Gewichtskanäle, Knochen, Atlas und Dreiecksindizes
bleiben gleich. Beide Frontoberbeinschalen bleiben geschlossen und
mannigfaltig, der UMSKIN1-Roundtrip besteht. Die identische Drei-Viertel-
Kamera und farbige Nahaufnahme zeigen einen **kleineren äusseren Keil**.
Der vorläufige Seitenwert ist 0,804192 (−0,000633 zu v204), vorne 0,827198.
Der Kappen-Sweep bleibt bei allen vier Beinen innen. Die synthetische Pose
zeigt keinen herausstehenden Wurzelabschluss.

Das ist noch keine echte Schulterbrücke: Der Rumpf hat weiterhin eine harte
vertikale Vorderkante, Hals/Brust eine Stufe und die getrennten Schalen
überlappen statt gemeinsame gewichtete Vertices zu besitzen. Das texturierte
Sechsansichtsergebnis hat weiterhin Vorderlaufstreifen, zu wenig
Hinterkeulen-Flecken und unruhige Hals-/Schulter-UVs. v205 ist die beste
*lokale* Schulter-Aussenform unter diesen Versuchen, nicht das versprochene
100-%-Tier. Für den nächsten strukturellen Schritt sind eine gemeinsam
modellierte Rumpf-/Schulterfläche mit kontrollierten Übergangsgewichten,
mehransichtige Referenzkontrolle, ein gekoppelter Winkel-/Gangsweep und danach
UV-, Client- und FPS-QA nötig. Alle Kandidaten bleiben isoliert; Runtime und
Reviewer-Freigabe bleiben unverändert bzw. offen.

### v206–v208: echte Naht- und Bewegungsprobe statt Ruhebild-Vermutung

Die isolierte v206-Probe vereinigt v205s Rumpf und vier Oberbeine mit
Blenders Manifold-Boolean. Resultat: **eine** geschlossene Komponente,
294 räumliche Vertices, 584 triangulierte Flächen und weder offene noch
nicht-mannigfaltige Kanten. Anders als v200 wurden die ursprünglichen
UV-Schleifen und Besitzerlabels mitgeführt: Alle 395 Polygone haben endliche
UVs mit nicht-null Fläche; 118 räumliche Vertices liegen auf echten
Rumpf-/Bein-Materialnähten. Dies beweist nur statische Topologie und
Attribut-Übernahme. Die Ruhe-Silhouette bleibt nahezu v205; die harte
Rumpfvorderkante und die Texturfehler sind weiterhin sichtbar.

v207 überträgt die bestehenden Rumpfgewichte durch den nächsten
Quell-Dreieckspunkt und baryzentrische Interpolation. Jeder räumliche
Nahtvertex erhält **eine** gemeinsame Gewichtsverteilung für alle
angrenzenden Flächen; sie mischt Rumpf und Oberbein nach Naht-Höhe.
Der 26-Bone-UMSKIN1-Roundtrip besteht bei 1.748 Dreiecken und 5.244
Vertex-Records, aber der unabhängige ±15°/±30°/±45°-Pose-Audit verwirft
die Lösung: Bereits bei ±15° verlängern sich einzelne Kanten um ungefähr
das 4,8- bis 6,0-Fache; bei ±45° bis zum 16,86-Fachen. Einige durch den
Boolean entstandene Restdreiecke haben nur rund 1,28 × 10⁻⁸
Flächeneinheiten. Ihre Flächenverhältnisse explodieren in der Bewegung.
„Geschlossen“ ist also nicht „gut deformierbar“. Der texturierte Seiten-
und Front-Render zeigt ausserdem die geerbten falschen Streifen und
Proportionen. v207 ist **kein** Ersatzmodell und keine Client-Freigabe.

v208 prüft die naheliegende lokale Reparatur als sieben getrennte
Weld-/Degenerate-Schwellen von 0 bis 0,20. Bei 0,005–0,03 bleibt die
maximale Kantendehnung 16,86; bei 0,06 wird sie mit 17,65 sogar schlechter.
Ab 0,10 entstehen degenerierte Ruhedreiecke, sodass der Pose-Audit abbricht.
Die einfache Boolean-Bereinigung ist damit für diesen Schulteransatz
ausgeschlossen. Die vollständigen Parameter und Messwerte bleiben in den
v206-/v207-/v208-Evidence-Dateien erhalten. Alle Runtime-Dateien blieben
unangetastet.

### v209: harmonische Gewichte helfen, retten aber die Boolean-Topologie nicht

Der nächste isolierte Versuch hält die v206-/v207-Ruhegeometrie, alle UVs,
Dreiecksindizes und 26 Bones byteweise gleich. Nur 1.057 der 5.244
UMSKIN1-Gewichtsrecords ändern sich. Statt eines Höhenverlaufs an den 118
gemeinsamen Nahtvertices werden pro Bein auf dem Kanten-Graphen Dirichlet-
Anker gesetzt und die Zwischengewichte harmonisch verteilt. Sieben
geodätische Übergangsradien von 0,35 bis 2,10 wurden unabhängig gegen
24 Einzelgelenk-Posen (vier Oberbeine × sechs Winkel) geprüft.

Bei Radius 2,10 sinkt die maximale Kantenstreckung von v207s 16,855 auf
9,908 und das maximale Dreiecksflächenverhältnis von ungefähr 1,185 Millionen
auf 0,995 Millionen. Der schlimmste Relativwert gehört einem nur 0,000618
Einheiten langen Boolean-Kantensplitter: Er wächst absolut um 0,005506.
Der grösste **absolute** Kanten-Zuwachs fällt separat von 2,635 auf 1,498
Modell-Einheiten. Der Relativwert allein überschätzt also den sichtbaren
Fehler; die längeren, ebenfalls deutlich gedehnten Schulterkanten bleiben
aber ein echtes Problem. Radius 1,70 hätte den kleinsten absoluten Zuwachs
von 1,392 Einheiten, aber eine grössere maximale relative Dehnung von
10,991×; v209 bewahrt Radius 2,10 als relative Bestprobe und hält den
Trade-off im Parameterbericht fest. Das ist ein technischer Gewinn der Gewichtsverteilung,
noch kein sauberer Gelenknachweis. Der lokale gebackene
Vorderbein-+30°-/Hinterbein-−30°-Blender-Render zeigt keine neue Ruheform;
die bestehende zu eckige Schulter-/Kopf-/Beinform wird durch Skinning nicht
repariert. `model_build=failed`, `rig_animation=failed`, Promotion blockiert.
Es gab keinen Minecraft-Clientlauf und keinen FPS-Test für v209.

Damit sind getrennt belegt: Automatische Boolean-Vereinigung erzeugt zwar
eine wasserdichte Aussenhaut; einfache Weld-Schwellen und bessere Gewichte
beheben ihre extrem kleinen, für Deformation ungeeigneten Schnittdreiecke
nicht. Der nächste *Form*-Versuch muss die Schulter-/Hüftübergänge als
gezielte, etwa gleichmässig grosse Flächenschleifen neu zeichnen und zugleich
die flachen Rumpfflächen sowie hohen beweglichen Beinansätze aus der
Referenz erhalten. Eine reine weitere Gewichts- oder Glättungsrunde ist
kein Ersatz dafür. Evidenz: `native-v209-harmonic-root-weights-20261005/
evidence/v209-harmonic-weight-report.json` und die gebackene Clay-Ansicht.

### v210–v213: explizite Schulterbrücke und Profilverschiebung als Negativproben

v210 entfernt am v205-Rumpf sechs grosse seitliche Dreiecke und versucht,
deren achtpunktigen Rand über zwei ausdrücklich konstruierte Quad-Ringe
mit einem achtpunktigen Oberbeinring zu verbinden. Die *Topologie* ist
tatsächlich besser als beim Boolean-Arm: eine geschlossene Komponente,
0 Rand-/nicht-mannigfaltige Kanten, 236 triangulierte Flächen im
verbundenen Teil und mindestens 0,446 Einheiten Kantenlänge. Die farbige
Nahaufnahme und die linke Clay-Ansicht zeigen aber eine grosse kantige
Schultervertiefung. Ein nachträglicher Achsen-Audit stellte die frühere
Interpretation richtig: Y wächst im Ozelot-Mesh **nach unten** (Kopf
Y≈7,93–12,83, Vorderpfote Y≈21,65–24,10). Der v210-Code behielt mit
Y≥12,69 korrekt 54 **distale** Oberbein-Dreiecke und entfernte 38
proximale. v210 ist wegen der sichtbaren Delle als Formprobe
fehlgeschlagen, nicht wegen eines falschen Schnitts.

v211 wurde unter der mittlerweile widerlegten Y-Achsen-Annahme gebaut.
Er behält mit Y≤12,69 stattdessen 38 **proximale** Oberbein-Dreiecke
und entfernt 54 distale. Die manuelle Brücke bleibt technisch
geschlossen (112 räumliche Vertices, 196 Flächen bzw. 220 nach
Triangulierung, 0 Rand-/nicht-mannigfaltige Kanten). Im echten Blender-
Viertelbild ist die Schulter sichtbar aufgerissen. Der Kandidatenname
`correct-distal` ist historisch falsch; v211 ist eine **ungültige
Achsen-Gegenprobe** und darf weder als Korrektur noch als Nachweis gegen
die korrekte distale Brücke verwendet werden. Der unabhängige Y-Audit liegt
bei v210 unter `evidence/v210-vertical-axis-audit.json`.

v212 testet eine **andere** Methode ohne Rumpfschnitt oder Boolean:
Die v205-Aussenhaut bleibt geschlossen; nur die lateralen Punkte der zwei
Vorderoberbein-Querschnitte Y=12,69 und Y=9,89 wandern in drei Varianten
um maximal 0,70/1,00/1,30 Einheiten nach aussen. Beide versteckten
Wurzelkappen, UVs, Gewichte, 26 Bones und Dreiecksindizes bleiben
unverändert; jede UMSKIN1-Datei besteht den Roundtrip, je 72 Records
ändern X. Im gesperrten Clay-Kamerabild wird aus der schmalen Root-Naht
eine zunehmend hohe, spitze Platte. Das widerspricht der gewünschten
breiten, flachen Schulter; alle drei Varianten fallen bereits am Form-Gate
durch. Kein Pose-, Client- oder FPS-Erfolg wird daraus abgeleitet.

v213 prüft die Gegenhypothese auf der korrekt distal geschnittenen v210-Brücke:
Zwei Zwischenringe werden seitlich um 0,45/0,75/1,05 statt 0,12
Einheiten ausgewölbt. Die drei Varianten behalten jeweils eine geschlossene
Komponente mit 0 offenen/nicht-mannigfaltigen Kanten. In der linken
Clay-Ansicht bleibt die Schulterdelle aber erhalten; die stärkere
Auswölbung erzeugt lediglich eine zusätzliche Leiste. Das spricht für
eine falsche Lage oder Grösse des Rumpffensters relativ zum Beinring;
zu wenig seitliche Fülle allein erklärt den Fehler nicht. Auch v213 bleibt ohne UV-, Pose-,
Client- oder FPS-Freigabe isoliert und `model_build=failed`.

Der methodische Befund ist nun enger: *wasserdicht* bedeutet nicht
*referenztreu*, und ein punktuell herausgezogener Beinring ersetzt keine
gemeinsam entworfene Schulterfläche. Eine weitere globale Glättung oder
eine stärkere Einzelring-Auswärtsbewegung wiederholt nur bekannte Fehler.
Der nächste sinnvolle Geometriearm benötigt ein **kleineres, aus der
Referenz vermessenes Seitenfenster**, angepasste Rumpf- und Beinringe sowie
eine manuell kontrollierte Retopologie; alternativ bleibt die getrennte
v205-Schale als bewegliche, aber ausdrücklich nicht nahtlose Baseline.
Blenders [Remeshing-Dokumentation](https://docs.blender.org/manual/en/4.5/modeling/meshes/retopology.html)
weist darauf hin, dass automatisch remeshte Topologie gewöhnlich nicht gut
für Deformation geeignet ist. Darum ist automatisches Voxel-Remesh hier
keine ungeprüfte Abkürzung. Die v210-/v211-/v213-3D-Szenen, sechs Clay-Ansichten,
Nahbilder und Topologieberichte sowie die v212-/v213-Drei-Parameter-Sweeps liegen
jeweils im isolierten `Modelle/Exports/umr-studio/ocelot/native-v21*/`-
Kandidatenverzeichnis. Alle vier `model_build`-Stufen stehen auf `failed`,
Promotion bleibt blockiert, Runtime unverändert.

Die Methode für den nächsten **neuen** Formarm ist weiterhin keine weitere
Union oder globale Glättung: An Schulter und Hüfte müssen kontrollierte,
aus Front/Seite/Oben abgeleitete Ring- bzw. Flächenschleifen mit gleichmässigen
Kantenlängen gezeichnet werden. Die äussere Rumpfseite muss dort bewusst in
die Oberbeinfläche übergehen, während die grossen Körperflächen flach und
die markanten Kanten angeschrägt bleiben. Erst die neutralen sechs Ansichten
und ein lokaler Bewegungs-Sweep entscheiden über die Form. UVs werden auf
dieser *neuen* Topologie kontrolliert übertragen oder neu gelegt; danach
folgen synchronisierte Vierbein-Gänge, Client-Captures und gemessene Last.

Das ist durch Blenders aktuelle Dokumentation gestützt, aber die Entscheidung
für UMR kommt aus den eigenen Messungen: Die [Boolean-Union](https://docs.blender.org/manual/en/dev/modeling/modifiers/generate/booleans.html)
entfernt innere Flächen, garantiert jedoch keine Gelenk-Edge-Loops. Der
[Armature-Modifier](https://docs.blender.org/manual/en/latest/modeling/modifiers/deform/armature.html)
erklärt den Einfluss der Vertex-Gewichte; eine andere Blender-Deformation ist
kein Beweis für UMRs lineares Runtime-Skinning. Das [Blender-Retopologie-Kapitel](https://docs.blender.org/manual/en/5.0/modeling/meshes/retopology.html)
warnt ausdrücklich, automatische Remesh-Topologie eigne sich im Allgemeinen
nicht als finale deformierbare Charakter-Topologie. Für neue UV-Schleifen ist
der [Nearest-Face-Interpolated-Transfer](https://docs.blender.org/manual/en/4.3/modeling/modifiers/modify/data_transfer.html)
ein überprüfbarer Ausgangspunkt, nicht eine automatische Texturfreigabe.
