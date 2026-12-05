# Rooted Husk und Living Ocelot: gewichteter Bone-Rig

Stand: 29. August 2026

## Ziel

Rooted Husk und Living Ocelot behalten ihre freigegebenen Tripo-Oberflächen, UVs und Laufzeittexturen, erhalten aber einen echten gewichteten Armature-Rig. Kopf, Hände, Gliedmassen, Pfoten, Wirbelsäule und weitere anatomische Teile müssen unabhängig animierbar sein. Gemeinsame Oberflächen dürfen sich an Gelenken weder öffnen noch als gespaltene Beine oder schwebende Teile erscheinen.

## Gewählte Lösung

UMR erweitert die Exact-Mesh-Pipeline um gewichtetes Skinning. Jeder Laufzeitvertex erhält bis zu vier normalisierte Bone-Einflüsse. Lagegleiche Vertices erhalten unabhängig von UV-Nähten exakt denselben Gewichtsvektor. Die Bone-Matrizen werden einmal pro Mob und Bild berechnet; anschliessend wird jeder Vertex aus seinen Gewichten verformt.

Diese Lösung wurde gegenüber zwei Alternativen gewählt:

1. **Gewichteter Armature-Rig – gewählt:** erhält Oberfläche, UVs und Silhouette; ermöglicht unabhängige Gelenke ohne sichtbare Schnitte.
2. **Starre Dreiecksgruppen – verworfen:** einfacher, würde die zusammenhängenden Tripo-Flächen an Hals, Schultern und Beinen erneut aufreissen.
3. **Cube-Neubau – verworfen:** hätte saubere starre Bones, wäre aber keine originalgetreue Übernahme der freigegebenen Tripo-Modelle.

## Rooted-Husk-Hierarchie

```text
root
└─ pelvis
   ├─ spine_lower
   │  └─ chest
   │     ├─ neck
   │     │  └─ head
   │     ├─ upper_arm_left
   │     │  └─ lower_arm_left
   │     │     └─ hand_left
   │     └─ upper_arm_right
   │        └─ lower_arm_right
   │           └─ hand_right
   │              └─ axe_anchor
   ├─ thigh_left
   │  └─ shin_left
   │     └─ foot_left
   └─ thigh_right
      └─ shin_right
         └─ foot_right
```

Der Kopf enthält keine Nacken- oder Brustgeometrie. Der Nacken ist ein eigener Übergangs-Bone mit weichen Gewichten zur Brust; er übernimmt nur einen kleinen Teil der Kopfdrehung. Linker und rechter Arm sowie linkes und rechtes Bein sind – analog zu den getrennten Ohren des Ozelots – vollständig voneinander unabhängige Bone-Ketten. Kein Pivot oder Vertexbesitz wird zwischen den Seiten geteilt. Beide Hände sind zusätzlich von den Unterarmen getrennt. Die sichtbare Axt wird ausschliesslich an `axe_anchor` unter `hand_right` befestigt und verwendet dieselbe Pose wie die Hand.

## Living-Ocelot-Hierarchie

```text
root
└─ pelvis
   ├─ spine_mid
   │  └─ chest
   │     ├─ neck
   │     │  └─ head
   │     │     ├─ jaw
   │     │     ├─ ear_left
   │     │     └─ ear_right
   │     ├─ front_upper_left → front_lower_left → front_paw_left
   │     └─ front_upper_right → front_lower_right → front_paw_right
   ├─ hind_thigh_left → hind_shin_left → hind_paw_left
   ├─ hind_thigh_right → hind_shin_right → hind_paw_right
   └─ tail_base → tail_mid → tail_tip
```

Jedes der vier Beine besitzt – analog zu den beiden getrennten Ohren – eine vollständig eigene Bone-Kette und einen eigenen Ansatz am Körper. Die Vorderbeine bestehen jeweils aus Oberbein, Unterbein und Vorderpfote; die Hinterbeine jeweils aus Oberschenkel, Unterschenkel und Hinterpfote. Kein Bone, Pivot oder Vertexbesitz wird zwischen linker und rechter Seite oder zwischen Vorder- und Hinterbeinen geteilt. Jede Pfote bleibt ein geschlossenes Stück und dreht nur um ihr eigenes Fussgelenk, damit weder Zehen noch Fussflächen beim Laufen auseinandergezogen werden.

Beide Ohren besitzen je einen eigenen Bone und erhalten ausschliesslich die Geometrie ihres jeweiligen Ohrs; Gesicht und Schädel bleiben am Kopf. Lagegleiche Vertices an Schulter, Hüfte, Knie, Fussgelenk, Hals, Ohransatz und Schwanz erhalten identische Gewichte. Die Gewichte überblenden nur innerhalb der anatomischen Gelenkhüllen; Körpermitte, Pfoten und Gesicht bleiben überwiegend starr an ihrem jeweiligen Bone.

## Animationen

### Rooted Husk

- **Idle:** leichte Brustatmung; Kopf und Hände bleiben unabhängig.
- **Walk:** gegenläufige Arme und Beine mit Schulter-, Ellbogen-, Hüft- und Kniebewegung; Füsse bleiben in der Standphase am Boden.
- **Attack:** Körper dreht und verlagert sein Gewicht, rechter Oberarm holt aus, Ellbogen und Handgelenk führen den Axthieb. Die Axt bleibt in der Hand.
- **Look:** Kopf dreht und neigt sich unabhängig; der Nacken folgt nur gedämpft.
- **Hurt/Death:** Körperreaktion über Wirbelsäule und Gliedmassen statt starrer Ganzkörperbewegung.

### Living Ocelot

- **Idle/Walk/Sprint:** natürliche Katzenwirbelsäule, diagonale Schrittfolge, gebeugte Gelenke und gepflanzte Pfoten.
- **Pounce Bite:** Hinterbeine stossen ab, Wirbelsäule streckt sich, Vorderpfoten gehen vor, Kopf und Kiefer schliessen am Trefferzeitpunkt.
- **Rear Scratch:** Ozelot richtet Brust und Wirbelsäule auf die Hinterbeine auf; beide Vorderbeine schlagen zeitversetzt nach vorn, danach landet er wieder auf allen Pfoten.
- **Tail/Look:** Schwanz gleicht Körperdrehungen über drei Segmente aus; Kopf und Kiefer bleiben unabhängig. Die beiden Ohren zucken zeitversetzt, richten sich auf Geräusche aus und legen sich bei Sprung- und Kratzangriffen kontrolliert nach hinten.

Die Ozelot-Entität erhält einen synchronisierten Angriffsstatus. Distanz und aktueller Zustand wählen `POUNCE_BITE` oder `REAR_SCRATCH`. Schaden wird am sichtbaren Kontaktbild ausgelöst, nicht beim Start der Animation.

## Blockbench- und Laufzeitfluss

1. Aktive Performance-Meshes und Texturen bleiben unverändert als Quelle erhalten.
2. Ein deterministischer Anatomie-Exporter erzeugt Bone-Hierarchie, Pivots und Gewichte.
3. Derselbe Gewichtsdatensatz erzeugt eine gewichtete `.bbmodel`-Prüfdatei und das Laufzeitmesh.
4. Blockbench wird zuerst ohne Animation geöffnet. Vorder-, Seiten- und Perspektivansicht prüfen Bone-Grenzen, Hand-/Pfotenbesitz und Gelenkpivots.
5. Erst nach bestandener Rig-Prüfung werden Idle-, Lauf- und Angriffsclips ergänzt.
6. Das Spiel verwendet dieselben Pivots, Gewichte und Posen wie die Blockbench-Prüfdatei.

## Prüfverträge

- Quellhash, Dreiecksanzahl, UVs, Texturhash und Silhouette bleiben erhalten.
- Jeder Vertex besitzt ein bis vier endliche, nichtnegative Gewichte mit Summe 1,0.
- Lagegleiche Vertices besitzen identische Gewichtsvektoren.
- Kopfgewicht des Husk umfasst keine Brust; Handgewichte umfassen keine Unterarmmitte.
- Jeder Husk-Arm und jedes Husk-Bein besitzt eine eigene Bone-Kette; Gewichte und Pivots dürfen nicht auf die gegenüberliegende Seite übergreifen.
- Jedes Ozelotbein besitzt seine eigene dreiteilige Bone-Kette; kein Beinvertex wird gleichzeitig der gegenüberliegenden Seite oder einem anderen Bein zugeordnet.
- Jede Ozelotpfote bleibt eine geschlossene Vertexgruppe auf einem eigenen Bone; innerhalb einer Pfote dürfen keine Animationsnähte entstehen.
- Jedes Ozelotohr besitzt einen eigenen Bone; Ohrgewichte dürfen weder Gesicht noch gegenüberliegendes Ohr beeinflussen.
- Geschlossene Laufzyklen, begrenzte Winkelschritte und Bodenkontakt werden mechanisch geprüft.
- Axtposition und Ozelot-Schadenszeitpunkt werden durch Regressionstests abgesichert.
- Blockbench-Prüfung erfolgt vor Animation; danach folgen Clientprüfung mit `F3+B`, Lauf, Blick und echte Angriffe.
- Release-Promotion erfolgt erst nach bestandenem Build und sichtbarer Prüfung beider Angriffsarten.

## Nicht Teil dieses Pakets

Andere Mobs, neue Tripo-Generierungen, neue Texturen, Loot-Balancing und Further-Endgame-Systeme werden durch dieses Paket nicht verändert.
