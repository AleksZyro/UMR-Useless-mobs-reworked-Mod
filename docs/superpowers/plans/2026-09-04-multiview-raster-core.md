# Mehransichten-Rasterkern – Implementierungsplan

Freigabe: Nutzer verlangt am 4. September die Umsetzung des lokalen Systems.
Ausführung hier im Chat ohne Subagenten; keine Veröffentlichung oder Runtime-Ersetzung.

**Ziel:** Geschlossene 3D-Dreiecksmodelle aus mehreren bekannten Kameras gegen Rastermasken anpassen.
**Architektur:** NumPy-Rasterisierung aller projizierten Dreiecke, gemeinsame binäre Silhouette, begrenzte ableitungsfreie Parametersuche. Farbflächen sind keine Geometriebedingungen. Bestehender Punktoptimierer bleibt unverändert.
**Technik:** Vorhandenes Python/NumPy, keine Downloads.

Ausführungsstand: Rasterkern implementiert; 12 fokussierte Tests bestanden. Vorher-/Nachher-Bild unter `Modelle/Exports/raster_reconstruction_core_20260904_v2/synthetic-review.png` erzeugt und angesehen. Die unten beschriebenen Kernaufgaben wurden ausgeführt; reale Kopfrekonstruktion bleibt Folgestufe. Keine automatische Qualitätsfreigabe und kein Commit im bestehenden stark veränderten Worktree.

- [ ] Test zuerst: unabhängig erzeugte orthografische Rechteckmasken eines Quaders; drei falsche Abmessungen zurückgewinnen (Toleranz 0.07 bei 24 Pixel/Einheit).
- [ ] Sichtbarkeit testen: Dreiecksumkehr ändert nichts; überdeckte Flächen erweitern die Silhouette nicht; getrennte Teile werden nicht durch eine konvexe Hülle verbunden.
- [ ] Ungültige Flächenindizes, nichtendliche Werte, leere Masken und ungültige Parametergrenzen abweisen.
- [ ] Implementieren: `tools/free_mesh/multiview_raster_fit.py`, getrennte Raster- und Fit-Funktionen; Pixelzentren, bekannte orthografische Kameras, begrenzte Koordinatensuche mit abnehmender Schrittweite.
- [ ] Testen: `python -m unittest tools.free_mesh.test_multiview_raster_fit tools.free_mesh.test_inverse_fit tools.free_mesh.test_silhouette_fit` mit gebündeltem NumPy-Python.
- [ ] Tatsächliche Vorher-/Nachher-Masken als Vergleich ausgeben und ansehen; Abweichung je Ansicht statt globalem Qualitätsversprechen dokumentieren.

Folgestufen: Sichtbare Ozelot-Kopfkonturen prüfen, parametrischen Schädel anbinden, Kameras unabhängig kalibrieren, innere geometrische Kanten ergänzen, Material-/Lichttrennung, UVs, ganze Bone-Komponenten und Exportprüfung. Diese Stufen sind nicht durch den Quadernachweis erfüllt. Ein kleiner Rasterfehler garantiert weder richtige verborgene Tiefe noch natürliche Animation.
