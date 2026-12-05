# AgentLoop-Duplikat-Inventur vom 1. September 2026

## Neuer vollständiger Hashversuch – 2. September 2026

Dieser Abschnitt ersetzt die untenstehenden historischen Metadatenzahlen für den aktuellen Vergleich. Bericht: `docs/agentloop_full_hash_comparison_2026-09-02.json`; Werkzeug: `tools/directory_comparison.py`.

- Enumeriert: **47’126** Dateien im Original, **47’008** in der Kopie.
- Erfolgreich vollständig gehasht: **46’794 Dateipaare**, zusammen **4’698’355’199 Bytes**.
- Davon **46’783 gleich**, **11 unterschiedlich**.
- **118 relative Pfade** wurden nur im Original enumeriert, keiner nur in der Kopie. Beispiele liegen in den mitgelieferten CodeQL-/Gradle-Werkzeugbibliotheken. Dies beschreibt den aktuell sichtbaren Dateibaum, nicht die Historie einer Löschung.
- **214 Paare sind nicht vollständig lesbar** (`OSError: Invalid argument`). Eine zusätzliche Windows-Prüfung von `- Kopie/User-Agent-Assets/uv/python/cpython-3.12.13-windows-x86_64-none/Lib/__phello__/spam.py` meldet konkret **«Der Clouddateianbieter wird nicht ausgeführt.»** Die Originaldatei ist lesbar und hat SHA-256 `56f7ed595e767c558ded05def14b682893105daf504500c3443b458ca2431bc6`. Kein laufender OneDrive-Prozess wurde gefunden. Nicht für jedes Fehlerpaar wurde eine eigene Windows-Fehlermeldung erhoben.
- Der Bericht setzt folgerichtig **`complete=false` und `bit_identical=false`**. Die 214 Fehler sind keine gleichen Dateien und keine Löschkandidaten. Keine Wiederholung des kompletten Laufs, solange die Cloud-Dateien nicht verfügbar sind.

Die elf echten Inhaltsabweichungen sind klassifiziert:

1. `README.md` und `Setup-On-New-PC.ps1`: unterschiedliche Setup-/Dokumentationsstände wie unten beschrieben, kanonischer Stand weiterhin zu bestimmen.
2. Neun `AI-Code-Tools/github-skills/*/.git/config`: die abweichenden Zeilen betreffen jeweils ausschliesslich den Schlüssel `vscode-merge-base` (ECC, agent-browser, agent-skills-addyosmani, caveman, magic-mcp, marketing-skills, minecraft-agent-skills, notebooklm-py, superpowers). Keine Remote-URLs oder Zugangsdaten im Bericht ausgegeben. Diese Editor-Metadaten sind nicht mit dem Verlust von Quellcode gleichzusetzen, aber auch kein Grund, ganze Umgebungen zu löschen.

Das Vergleichswerkzeug schreibt nur einen neuen Bericht ausserhalb der Quellbäume, verweigert vorhandene Berichte und folgt keinen symbolischen Links/Reparse-Verzeichnissen. Es prüft Grössen/Zeitstempel vor und nach dem Hashen sowie den Dateibaum nach dem Lauf; das ist keine transaktionale Dateisystemsperre. **5 Tests bestanden**, der echte Symlinktest wurde wegen fehlender Windows-Berechtigung übersprungen. Keine Datei in AgentLoop verändert, verschoben oder gelöscht.

Für den Abschluss müssen die betroffenen Kopie-Dateien regulär über OneDrive lokal verfügbar sein. Danach in einen neuen Bericht vergleichen. Erst nach vollständiger Klassifikation und ausdrücklicher Freigabe darf eine Bereinigung stattfinden.

## Historischer Vergleich vom 1. September

Verglichen wurden ausschliesslich lesend:

- `AgentLoop-transfer-20260708-210901`
- `AgentLoop-transfer-20260708-210901 - Kopie`

## Vollständige Baum-Metadaten

`robocopy /L /E /XJ` fand in beiden Bäumen dieselben 7'575 Verzeichnisse und
47'126 relativen Dateipfade. Es gab keine nur links oder nur rechts vorhandenen
Dateien. 252 Dateien mit zusammen 3'778'016 Bytes würden beim Abgleich jedoch
kopiert. Die Ordner sind deshalb **keine nachgewiesenen bitgleichen Duplikate**.

## Quell- und Setup-Dateien

Für die 51 Dateien auf oberster Ebene sowie unter `AgentLoop-project` und
`scripts` wurden SHA-256-Hashes verglichen. 49 Dateien sind bitgleich. Zwei
Dateien unterscheiden sich:

| Datei | Original | `- Kopie` |
| --- | ---: | ---: |
| `README.md` | 2'646 Bytes | 2'102 Bytes |
| `Setup-On-New-PC.ps1` | 5'704 Bytes | 3'058 Bytes |

Die restlichen Abweichungen liegen in den mitgelieferten Werkzeug-/Umgebungs-
bäumen (`AI-Code-Tools` und `User-Agent-Assets`). Solche portablen Umgebungen
können Cache-, Zeitstempel- oder Versionsunterschiede enthalten und werden nicht
blind zusammengeführt.

## Entscheidung

Es wurde nichts gelöscht, verschoben oder überschrieben. Vor einer späteren
Bereinigung muss zuerst festgelegt werden, welche Setup-Version kanonisch ist;
danach sind die 252 abweichenden Werkzeugdateien separat zu klassifizieren.
