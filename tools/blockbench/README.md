# UMR-Animationsexporter – nicht installierter Prüfkandidat

Der Konverter `compile(source)` in `umr_lossless_animation_export_v01.js` liest
eigene positive interne Blockbench-5-Koordinaten (`free` oder `geckolib_model`).
Er gibt GeckoLib-Daten mit den untersuchten Compiler-Achsenkonventionen zurück.
Numerische Zeitwerte bleiben unverändert, ohne Timeline-Rundung. Wie beim
installierten Compiler wird ein Kanal mit nur einem Schlüssel konstant exportiert.

Unterstützt sind lokale Euler-Knochenkanäle, feste endliche Zahlen und lineare
Interpolation mit genau einem Datenpunkt. Nicht unterstützte Ausdrücke, Effekte,
Marker, Quaternionen, globale Rotation, nichtlineare Kurven und mehrdeutige
Bindungen führen zum Abbruch. Eingabedaten bleiben unverändert. Das ist kein
allgemeiner Ersatz für den Blockbench-/GeckoLib-Exporter.

Node erhält das eingefrorene API `{compile, snapshotEditor}`. Fehler besitzen
einen `code`. `snapshotEditor(host)` liest nur Projektformat, Gruppen und
Animationen über `getUndoCopy({absolute_paths:false})`. Die optionale Plugin-Hülle
hat einen eigenen Menüpunkt und verwendet den normalen Export-Dateidialog.
Kein Netzwerk, automatischer Dateipfad, Undo-Bearbeiten oder globales Zeitraster.

**Nicht installiert.** Echte Editor-Importe, Wiedergabe und Dateidialog sind noch
nicht geprüft. Ein simulierter Test-Host ist kein Nachweis dafür. Modelle und
Minecraft bleiben unverändert; der Wiederherstellungshinweis bleibt offen.
