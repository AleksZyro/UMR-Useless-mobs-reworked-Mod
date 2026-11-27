# Lokaler unsichtbarer QA-Client

Dieses Werkzeug ist **kein Mod-Feature**, kein installierter Systemdienst und
kein Agent für andere Prozesse. Es wird nur beim Start eines separaten lokalen
Test-JVM mit `-javaagent` und `-Dumr.qa.hidden=true` geladen. Es hat keine
Netzwerk-, Tastatur-, Zwischenablage- oder Desktopsteuerung.

## Warum vor dem Spielstart?

Forge 47.4.16 erzeugt bereits über `ImmediateWindowHandler` / `fmlearlywindow`
ein Fenster, bevor Minecraft seinen Renderer aufbaut. Ein späterer Minecraft-
Event-Hook würde den anfänglichen Fensterfokus nicht zuverlässig verhindern.
Die installierten offiziellen Forge- und LWJGL-Quellen wurden lokal gelesen.

Der Transformer bearbeitet ausschliesslich `org/lwjgl/glfw/GLFW` im neuen JVM:

- `nglfwCreateWindow(IIJJJ)J`: unmittelbar vor dem nativen Aufruf die Hints
  `VISIBLE`, `FOCUSED`, `FOCUS_ON_SHOW` auf false setzen; Monitor auf 0 setzen.
- Anzeigen, Fokus, Wiederherstellen, Maximieren, Aufmerksamkeitsanforderung und
  Monitor-/Vollbildwechsel werden für diesen Testprozess unterbunden.
- Unbekannte Methodensignaturen oder fehlende Hooks brechen den Test-JVM ab.
  Transformer-Ausnahmen dürfen nicht zum unveränderten GLFW zurückfallen.
- Bereits geladenes GLFW wird abgelehnt. Kein dynamisches Anhängen an Prozesse.
- Keine Veränderung der Bibliotheksdateien auf Datenträger.

## Bauen und fensterlosen Vertrag prüfen

Aus dem UMR-Worktree:

```powershell
& tools/visual_qa/hidden_window_agent/build.ps1
```

Der Build nutzt das vorhandene Java 17 und ASM 9.6; Pfade sind als Parameter
überschreibbar. Kein Download. Ausgabe ausschliesslich unter
`build/hidden-window-agent/`. Der Agent-JAR erwartet `asm-9.6.jar` daneben.
Die Java-Testklasse simuliert GLFW ohne native Fenster. Sie prüft unveränderte
Erzeugungsparameter ausser Monitor, die drei Sicherheits-Hints, alle sechs
unterbundenen Aufrufe, unveränderte sonstige Methoden und das Ablehnen eines
fehlenden Hooks. Erst `HIDDEN_WINDOW_CONTRACT_PASS` erlaubt den nächsten Test.

## Tatsächlicher Grafiktest

`test/HiddenOpenGlProbe.java` wird separat gegen die vorhandenen LWJGL-3.3.1-
JARs kompiliert und mit dem Agent gestartet. **Nicht** das Fixture-Verzeichnis
`tests/` auf diesen Classpath nehmen; sonst wäre es kein echter GLFW-Test.
Die Probe prüft vor jeder Fenstererzeugung, dass der Schutz geladen wurde.

Verifiziert am 2. September 2026:

```text
HIDDEN_WINDOW_CONTRACT_PASS
UMR_HIDDEN_WINDOW_GUARD_INSTALLED
GLFW_VERSION 3.4.0 Win32 WGL Null EGL OSMesa VisualC DLL
HIDDEN_OPENGL_PASS visible=0 focused=0 monitor=0 rgb=64,128,191
```

Die Versionszeile stammt vom geladenen nativen GLFW, nicht von der Version
des Java-LWJGL-Artefakts. Die Probe fordert absichtlich sichtbare/fokussierte
Fenster an, ruft danach sämtliche gesperrten Funktionen auf und liest echte
GLFW-Attribute sowie einen echten OpenGL-Pixel zurück. Fenster/GLFW werden
danach geschlossen. Das ist kein Modell- oder Animationsqualitätsnachweis.

## Minecraft verwenden

Nur mit einer separaten Kopie einer Testwelt, nicht mit einer Spielwelt.
`runClient` akzeptiert zusätzlich `-PumrQaHidden=true`; es verlangt eine Szene
und einen vorhandenen Agent-JAR. Beispielparameter:

```text
-PumrQaScene=king_material -PumrQaHidden=true -PumrQaExit=true -PumrQaCombat=false
```

Die Hintergrund-QA schaltet `pauseOnLostFocus` nur während der versteckten
Prüfung ab und stellt es nach der Bereinigung wieder her. Bei Abstürzen muss
der gesicherte Optionsstand geprüft werden. Keine vollständige Crash-
Wiederherstellung behaupten. Der Pilot-Runner verlangt den Agent-JAR jetzt
bereits vor dem Kopieren der Welt und reicht den Hidden-Schalter automatisch
durch. Neue Husk-/Ozelot-Bilder mit diesem Schutz stehen noch aus.

## Grenzen

Dies ist ein lokaler, explizit aktivierter Prüfadapter für den untersuchten
Windows-/Forge-/LWJGL-Stand. Keine generelle Garantie für fremde native Fenster,
Treiber-Fehlerdialoge oder andere Mods, die direkt Win32-Fenster erzeugen.
Bei Bibliothekswechsel erneut prüfen. Keine FPS-Messung mit verstecktem Fenster
als normale Spielframerate ausgeben. Nicht ins Mod-JAR aufnehmen.
