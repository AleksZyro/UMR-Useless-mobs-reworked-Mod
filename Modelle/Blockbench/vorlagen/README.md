# UMR Blockbench-Vorlagen

Ausgangspunkt für jeden neuen Mob (Phase 0b im [Plan](../../../docs/UMR_BLOCKBENCH_NEUAUFBAU_PLAN.md)). Die Vorlagen sind Platzhalter-Rigs: Bones, Pivots und grobe Proportionen stimmen, die Form wird pro Mob neu gebaut.

| Vorlage | Für | Bones | Cubes |
|---|---|---|---|
| `quadruped` | Ozelot, Eisbär, Axolotl | 14 | 13 |
| `biped` | Husk, Stray, Drowned, Allay, Hexe | 14 | 10 |
| `arthropod` | Spinne, Silverfish-artige | 22 | 21 |
| `cephalopod` | Tintenfisch, Oktopus | 19 | 18 |
| `flyer` | Fledermaus, Vögel | 10 | 9 |

## Benutzen

1. `umr_template_<typ>.bbmodel` in Blockbench öffnen (Format *GeckoLib Animated Model*), sofort unter neuem Namen speichern.
2. Bones behalten oder ergänzen, **nie umbenennen ohne Grund**. Pivots bleiben an den Gelenken.
3. Form bauen, dann Textur (Styleguide: 64–256 px, Kontrast ≥ 130).

## Konventionen

- Modell schaut nach **−Z** (wie der freigegebene Silverfish V07).
- In der `.geo.json` liegt die **linke** Seite des Modells auf **+X**; in Blockbench erscheint sie auf −X. Namen immer aus Sicht des Modells.
- Ganze Pixel, keine Cubes unter 1 px, Box-UV ohne Überlappung.
- Gliedmassen zweiteilig (`*_lower`), damit Knie/Ellbogen animierbar sind.

## Neu erzeugen

```powershell
python tools/blockbench/make_templates.py
python -m unittest tools.tests.test_blockbench_templates
```

Die `.bbmodel`-Dateien wurden am 27.11.2026 in Blockbench 5.2.2 mit GeckoLib-Plugin 4.2.5 aus den `.geo.json` erzeugt. Der Rückexport ergab für alle fünf Vorlagen 0 Abweichungen bei Bones, Pivots, Cubes und UVs. Ändert sich der Generator, müssen die `.bbmodel` in Blockbench neu erzeugt werden.
