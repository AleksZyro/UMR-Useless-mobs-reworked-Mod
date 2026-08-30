# Living Ocelot v2 – Tripo Multi-View

## Empfohlene Reihenfolge

1. `ocelot_01_front.png`
2. `ocelot_05_back.png`
3. `ocelot_03_left.png`
4. `ocelot_07_right.png`
5. die vier 45°-Ansichten
6. Ober- und Unterseite

Für den tatsächlichen Multi-View-Upload ausschliesslich `../tripo_upload/front.png`, `back.png`, `left.png` und `right.png` verwenden. Diese vier Dateien besitzen einen ruhigen, deckenden Studiohintergrund, sind 1024×1024, gemeinsam skaliert und zentriert. Die übrigen sechs Perspektiven dienen nur der QA. Das verbindliche Paket mit Hashes, Prompt, Retopo- und Exportparametern liegt in `../tripo_upload_manifest.json`.

Die ursprünglich erzeugte rechte Seitenansicht schnitt den Kopf ab und ist deshalb nicht uploadfähig. `../tripo_upload/right.png` ist bewusst die horizontal gespiegelte, vollständige linke Orthografie. So erhält Tripo eine vollständige symmetrische Anatomiereferenz statt erfundener oder abgeschnittener Kopfgeometrie.

## Bindepose

Der Ozelot verwendet keine menschliche T-Pose. Die Referenzen zeigen eine neutrale Vierbeiner-Bindepose mit gerader Wirbelsäule, waagrechtem Kopf, flachen Pfoten, aufrechten Ohren und frei geführtem Schwanz. Das orange-goldene Design, die dunklen Flecken, die cremefarbenen Flächen, grünen Augen und der lange gestreifte Schwanz entsprechen der bestehenden UMR-Vorlage.

Vor dem Export in Tripo kontrollieren:

- vier vollständige Beine und vier Pfoten
- genau ein Schwanz
- Vorderseite entspricht Gesicht und Blickrichtung
- keine Bein- oder Schwanzgeometrie ist mit dem Rumpf verschmolzen
- kein fremdes oder doppelt erzeugtes Teil
- Textur und Flecken stimmen zwischen den Ansichten ausreichend überein
