# UMR – Grafik- und Animationsziel

## Neuester Zwischenstand: Rüstung v47, Material und aktuelles gehaltenes Schwert

D gleicht Rumpfstahl, Mittelsteg und Gurt farblich an das aktuelle Schwert an und ergänzt zwei kleine gemalte Rückenbefestigungen. Die flachere Neuzeichnung C bleibt verworfen; bestehende Frontreflexe lagen bereits am Steg und wurden nicht verschoben. Neuer gemeinsamer nativer Kontext mit dem tatsächlichen105-Quad-Schwert statt altem107-Quad-Schutzitem; alle66 Körperzustände und330 Rüstungspuffer exakt zu v46. Vorhandene Posenfolge mit aktuellem Item, kleiner Ansicht und Schimmer sichtbar, keine neue Spielanimation. Separate Test-Mod0.3.9-study-v47 offline gebaut; nur Version und Rüstungs-PNG ändern sich, alle26 Klassen und Geometrien exakt. Sieben ganze QA-Gatter offen. Der Gegenprüfer lieferte einmal anonyme Textkritik, gemeldete USD0.035972; keine Bildübertragung. Keine Spielstarts, Laufzeitübernahme oder allgemeine Skillfreigabe. Nächster Schwerpunkt: tatsächlichen Texel-/Cluster-Massstab zwischen Steve und passenden ganzen Originalrüstungen vergleichen. [Bilder, Bewegung, Quellen und Grenzen](../Modelle/Exports/umr-studio/armor_equipment/metal-hierarchy-v47-20261101/README.md).

## Vorheriger Zwischenstand: Rüstung v46, geschlossenerer Rumpfschutz

D ergänzt zwei geschlossene, am Körper befestigte Seitenteile und verlängert die untere Rückenlamelle zum Gurt. Eine eigene Seitenzeichnung und sechs neue Lamellen-UV-Inseln folgen der Form; alter Stoffsaum war bereits geschlossen. Native Posen, Gegenrichtungen, neutrale Formkontrollen und Vanilla-/Ice-and-Fire-Brustslotvergleich liegen vor. Separate Test-Mod0.3.8-study-v46 offline gebaut; alle26 Java-Klassen, Vogel und Schwert bytegleichv44, nur Version und zwei Rüstungsressourcen geändert. Die Formen und Materialhierarchie bleiben ein lokaler Entwurf; sieben ganze QA-Gatter offen. Keine Spielstarts, Laufzeitübernahme, neuen Dienstaufrufe oder allgemeine Skillfreigabe. Als nächster Schwerpunkt die Metallzeichnung am aktuellen ganzen Rumpf gezielt beurteilen, statt einen Farbverlauf auf alle Teile zu legen. [Bilder, Bewegung, Test-Mod und Grenzen](../Modelle/Exports/umr-studio/armor_equipment/cuirass-wrap-v46-20261101/README.md).

## Vorheriger Zwischenstand: Rüstung v45, gezielte Stoffzeichnung

E ergänzt kurze, zurückhaltende Stofffalten auf der vorhandenen Rüstung auf Steve. Breite Metallzeichnungen und ein separater Pixelchart bleiben wegen flacher Platten und auffälliger Streifen verworfen. Form, UVs, Alpha, Metallzeichnung, Träger und vorgegebene Posen bleiben erhalten; keine neue Mod und keine Laufzeitübernahme. Ansichten vorne, hinten, seitlich, klein und mit lokalem Originalshader/Glint geprüft. E ist ein isolierter Kandidat, das ganze Grafikziel bleibt offen. Der Gegenprüfer lieferte wegen API-Fehler keine Kritik, gemeldete Kosten USD 0; kein neuer Qwen-/Bilddienstaufruf. Als Nächstes den Rumpf-/Taillenaufbau in gebeugten Posen prüfen. [Bilder, Quellen und Grenzen](../Modelle/Exports/umr-studio/armor_equipment/forged-surface-v45-20261101/README.md).




## Vorheriger Zwischenstand: Vogel v44, breite gerundete Federfahnen

I behält die ursprüngliche Fahnenbreite, reduziert nur die Dicke und verbindet eine deckende Wurzel mit einer gerundeten beidseitigen Fläche. Zweiteilige Quaderabsätze, Doppelränder, zu schmale Spitzen und eine dunkle Schaftzeichnung bleiben verworfen.39 zugrunde liegende Quader/234Quads/10Bones/9alte Clips;33 übrige Einheiten exakt. Neue review24 und separate Test-Mod0.3.7-study-v44 offline gebaut;1959 kontrollierte Hooks,1542alte G-Posefolgen und57024geschützte XYZUV-Zeilen exakt. Die vollständige Quaderhülle bleibt absichtlich konservativ; Rechnung unverändert, Text präzisiert. Enger Alpha-Prototyp mit8Gegenproben/269gespeicherten Posen: rohe Minimumdifferenz maximal0.0284521, gleiche Anhebungsentscheidungen. Standard-NoCull statisch verfolgt, kein Clientstart.1283neue GL-Bilder,257-Zeitschritt-Bewegung,40Quelldateien+Stencil reproduziert. Live-Skill0.69/Runtime/State/Status/alteAuswahl unverändert;7QA-Gatter offen. Der Gegenprüfer einmal anonymer Text USD0.02502, kein neuer Qwen-Versuch. Als nächster sicherer Schwerpunkt Rüstung auf Steve und Set-Kohärenz; kein weiterer Flugfederversuch ohne neue Evidenz. [Ansichten, Mod, Quellen und Grenzen](../Modelle/Exports/umr-studio/marsh-bird/primary-profile-v44-20261101/README.md).

## Vorheriger Zwischenstand: Vogel v43, Rückenform und freigelegte Brustzeichnung

Die breite obere Kante gehört zum Rücken, nicht zum Flügel. B verschmälert die Flügel; C senkt die tatsächliche Rückenmasse, erhält Schwanz-/Flügelkontakte und legt Brustoberflächen frei. G kombiniert neue Flügel-/Mantelzeichnung mit korrigierter Brustzeichnung:500 blaue Brusttexel geändert,364 helle Kerntexel geschützt; Palette-only-Kontrolle zeigt die alte Streifenzeichnung weiter.39 Quader/10 Bones/9 alte Clips,32 alte Einheiten geschützt. Separate review24/Test-Mod0.3.6-study-v43 offline gebaut und1959 kontrollierte Hooks bestanden; v41 bleibt die bisherige ganze Auswahl.830 GL-Bilder einschliesslich72 gültiger Bilder aus einem gescheiterten Teillauf, verlustfreier257-Zeitschritt-Vergleich und35 reine Quelldateien reproduziert. Sieben ganze QA-Gatter offen, kein Client/Server/FPS-/Skillpass. Der Gegenprüfer einmal Textkritik USD0.021564, Qwen-Tunnel weiter verweigert; keine Bildübertragung. Runtime, State, Status und Live-Skill unverändert; Gesamtziel aktiv. [Bilder, Bewegung, Quellen und Grenzen](../Modelle/Exports/umr-studio/marsh-bird/shoulder-envelope-v43-20261101/README.md).

## Vorheriger Zwischenstand: Vogel v42, geneigte Flügellagen zur Formprüfung

C ersetzt zwei Träger durch sechs geschlossene Flügelteile.39 Quader, gleiche10 Bones und9 Clips; breite Schulter und vorläufige übertragene Textur bleiben offen. Neuer Malversuch D wirkt gepanzert und bleibt verworfen. V41 bleibt die bisherige ganze24er-Auswahl; separate review-editable24 und Test-Mod0.3.5-study-v42 sind keine Beförderung. Offline-Build/Reobf und1959 kontrollierte Modell-Hook-Schritte bestanden;1542 alte Posen/33 übrige Quader exakt. Veränderte rohe Todespose-Minima offen ausgewiesen, gleiche Anhebung.755 neue GL-Bilder und verlustfreier Bewegungsvergleich, zehn B/C-Quelldateien reproduziert. Kein Spiel-/Server-/FPS-Test, sieben QA-Gatter offen. Der Gegenprüfer einmal anonymer Text, USD0.048304, keine Bildkritik. Runtime, State, Status und Live-Skill unverändert; Grafikziel aktiv. [Ansichten, Bewegung und Quellen](../Modelle/Exports/umr-studio/marsh-bird/wing-profile-v42-20261101/README.md).

## Vorheriger Zwischenstand: Vogel v41, längere Flügelfelder lokal gewählt

D kombiniert zwei neu gezeichnete Flügel mit dem bisherigen Rücken. Die ganzen neuen Rückenfassungen bleiben verworfen; rechteckige Flügelträger und kleine Materiallesbarkeit offen. Neue vollständige24er-Auswahl, nur Vogelatlas und eingebettetes PNG im BBmodel verändert. Separate Test-Mod0.3.4-study-v41 offline gebaut: nur Version und Vogel-PNG anders, alle26 Java-Klassen/übrigen Ressourcen exaktv38.421 neue GL-Bilder; neue verlustfreie Bewegungsvorschau auf257 vorhandenen Posen, kein neuer Animationslauf oder Minecraft-Spieltest.18 Quelldateien reproduziert, sieben QA-Gatter offen. Der Gegenprüfer nur anonymer Textplan, USD0.04402; Qwen-Tunnel verweigert. Runtime, State, Status, alte Auswahl und Live-Skill unverändert. Gesamtziel aktiv. [Bilder, Bewegung und Test-Mod](../Modelle/Exports/umr-studio/marsh-bird/feather-axis-v41-20261101/README.md).

## Vorheriger Zwischenstand: Vogeltextur v40, unabhängiger Entwurf und ehrliche Ablehnung

Frischer Autor wendet den nicht installierten Skill0.71 mit kalibrierter Arbeitsvorschau auf den aktuellen A35-Vogel an. N wirkt gestreift, die eigene Revision R zu flach; separate Root-Kontrastkontrolle K bleibt fleckig. Alle Quellen erhalten, bisheriges v38-Set unverändert ausgewählt. Kein allgemeiner Skill-/Kunstpass oder neue Regel aus dem Fehlschlag.244 neue GL-Bilder auf bestehenden nativen Puffern; Scope-, Quell-Replay- und Lichtkontrollen bestanden,18 Quelldateien reproduziert. Kein neuer nativer Animationslauf oder Minecraft-Spieltest; aktive Dateien und Live-Skill unverändert. Gesamtziel aktiv. [Bilder und Quellen](../Modelle/Exports/umr-studio/marsh-bird/surface-author-v40-20261101/README.md).

## Vorheriger Zwischenstand: Vogel-Rückenstudie v39, Schwanzanschluss und verlustfreie Bewegung

Aktuelles vollständiges24er Set bleibt v38 mit Vogel A. B entfernt Rückenüberlagerung, C kürzt sie: drei alte Schwanzwurzelpunkte jeweils−0.40 ausserhalb. D verschiebt alle drei Schwanzteile samt GelenkZ−0.70; neue deklarierte Elternreserve+0.30,34Quader/10Bones/9numerisch unveränderte Clips. Verifizierte514Tail-Samples nurX-Rotation/Nullposition/Einheitsskalierung; Achsenzeugen dadurch invariant,keine ganze Nahtfreigabe. Drei alte514-Pose-Serien neu aufA/Kandidat traversiert;B/C419424,D382416 geschützte XYZUV-Zeilen exakt;72alteA-Captures exakt. Alte strenge Factory lehnt neue Geometrien korrekt ab. Sandbox-Compilerfehler erhalten,gleiche Eingaben im normalen Benutzerkontext bestanden.

E Farbkontrolle,F eigene native Federgruppen,G stärkere Tonwertzuordnung:alle bleiben unfreigegeben,keine überzeugende ganze Federverbesserung. Nur drei Flächen/opake Ränder;helle/sonstige/Alpha/Geometrie geschützt. Originaler Stymphalian-Quellvergleich nachF gebunden,keine Pixelübertragung.617 statische GL-Kontrollen plus514 neue A/G-Bewegungsbilder;3598 native XYZUV-Traversierungen plus6Normalentraversierungen. Neue212-Frame-APNG enthält257 Quellzeitpunkte/6425ms,alle angezeigten RGBA-Leinwände exakt; Browserdatei geprüft,kein Minecraftbeweis. Skill-Draft0.71:2von44Dateien neu gegenüber0.70,Metadatenvalidator bestanden,nicht installiert/unabhängig geprüft. Qwen einmal verweigert,keine Antwort/weiteren Provider. Sieben QA-Gatter offen;Runtime1104,State,Status68,LiveSkill50,v38/565 undv35/625 exakt. Ziel aktiv. [Bewegung, Quellen und Bericht](../Modelle/Exports/umr-studio/marsh-bird/mantle-profile-v39-20261101/README.md).


## Vorheriger Zwischenstand: Schwertgriff v38, kürzere Quillons und dunkler Griff

B verkürzt die beiden Parierstangenhaken, C ergänzt15 Griff-RGB-Zellen bei identischer Kontur, D tönt zwei Endpixel ab. D lokal gewählt, Klinge/Akzent/Knauf als Quell-RGBA exakt. Originale neue A/B/C-Bakes,24 Streams endlich, acht B/C-Quadmengen exakt. D benutzt explizit C-Buffer ohne erfundenen neuen Bake.176 neue Vergleichsbilder,44 aktuelle A-Replays RGBA-exakt; alle104dünnen Elemente/105Quads. GUI16 zeigt Griff- und Profiländerung, keine Qualitätswertung aus Zählwerten.

Neuer Offline-Build/Reobf0.3.3-study-v38 bestanden; JAR nurVersion+zweiPNG anders, alle26Klassen/übrigen Ressourcen exaktv37. Ganze24er-Auswahl; drei Schwertquellen neu,21exakt. Unveränderter nicht installierter Skill-Draft0.70 warm benutzt, kein unabhängiger Skillpass. Ein gezielter Gegenprüfer-Text-Retry im normalen Benutzerkontext erfolgreich, USD0.042424 gemeldet, keine Bilder/Tools. Seine drei Fragen lokal geprüft: korrekte D-Texturbindung/normalisierte UVs/C-Schutz;10 zusätzliche Quellzellen-Codebilder und20Plain-/Glint-Vergleiche ändern nur die zwei Endzell-Fragmente. Kein künstlerisches Gegenprüfer-Urteil. Sieben QA-Gatter offen. Runtime1104, State, Status68, LiveSkill50, v37/596 exakt. Kein Spielstart oder Promotion; Gesamtziel aktiv. [Vergleiche und Paket](../Modelle/Exports/umr-studio/stormsteel-sword/hilt-balance-v38-20261101/README.md).


## Vorheriger Zwischenstand: schlankere Schwertklinge v37, neuer separater Testkandidat

B/C als Endzellen-/Zeichnungsversuche erhalten und verworfen; D mit ganzer schlankerer oberer Klinge lokal gewählt.78 RGBA-Zellen neu,29 Alpha entfernt, Griff/Akzent exakt. Neue Original-Generator-Bakes für alle vier Varianten;176 GL-Bilder,44 aktuelle A-Replays RGBA-exakt. D zeigt auch GUI16 eine geänderte Kontur.104 dünne Elemente/105Quads statt101/102, kein FPS-Gewinn behauptet. Ganze Material-/Parierstangenqualität bleibt offen.

Neue vollständige24er-Auswahl, genau drei Schwertquellen neu. Offline-Build/Reobf0.3.2-study-v37 nach explizitem bestehendem Benutzer-Cache bestanden; zwei vorherige Sandbox-/Repository-Fehler erhalten. JAR nurVersion+zweiPNG anders, alle26Klassen/übrigen Ressourcen exaktv36. Skill-Draft0.70:2von44Dateien neu, Originalvalidator bestanden, nicht installiert/unabhängig freigegeben. Qwen-Tunnel verweigert; ein Gegenprüfer-Textauftrag API-Fehler, gemeldete Kosten0, keine Antwort/Bilder. Sieben QA-Gatter offen; Spieltest und alte konkrete Bildfreigabe weiter pending. Runtime1104, State,Status68,LiveSkill50,v36/525 exakt. Gesamtziel aktiv. [Bilder, Quellen und Paket](../Modelle/Exports/umr-studio/stormsteel-sword/blade-profile-v37-20261101/README.md).


## Vorheriger Zwischenstand: Schwertkappe v36 lokal abgetönt, vollständiger Testkandidat gebaut

Zwei native Pixelzeichnungen auf14 Spitzenzellen geprüft: B mit sechs, C mit acht RGB-Änderungen. B als lokale regionale Präferenz gewählt; helle Endkappe weniger dominant, Form/Alpha/Griff/unterer Reflex unverändert. Kein schärferes Modell, unabhängiger Bildkritiker oder allgemeiner Qualitäts-/Skillpass. Aktuelle24 Dateien unter v36/selected-editable; genau PNG/BB neu,22exakt v33. Vogel bleibt35/10/9, Rüstung M erhalten;39er-Trägerstudie nicht übernommen.

192 abschliessende GL-Bilder plus30 erhaltene teilweise fehlkonfigurierte Glintbilder.34 aktuelle A-Replays RGBA-exakt.20 Plain- und60 Glint-Vergleiche pro Pixel an tatsächliche native Quellzellen gebunden; ausserhalb der sechs/acht Zellen alles exakt. Neuer Offline-Build/Reobf0.3.1-study-v36 bestanden. Ganze JAR ausgelesen: nurVersion und zweiPNG-Aliase anders, alle26 Klassen und übrigen Ressourcen bytegleichv33. Alte begrenzte1959-Schritte-CPU-Evidenz gehasht wiederverwendet, nicht erneut als Clientpass ausgegeben. Sieben QA-Gatter weiterhin offen. ZIP reproduziert acht neue Quelldateien exakt. Aktive1104 Dateien,State,68 Statuszeilen,Skill0.69/50 und v35/625 exakt. Keine Provider-/Spiel-/Installations-/Gitaktion; frühere Freigaben weiter pending, volles Ziel aktiv. [Vorher/Nachher, Set und Paket](../Modelle/Exports/umr-studio/stormsteel-sword/tip-material-v36-20261101/README.md).

## Vorheriger Zwischenstand: Deckfederträger v35, korrigierter Diagnosekandidat D

Drei grosse Träger durch sieben geschlossene Quader ersetzt:39 statt35 Quader, zehn Bones/neun Clips erhalten.32 Quader und Atlas exakt. B/C verlieren zwei deklarierte Flugfeder-Ansatzpunkte; Fehler erhalten. D-Grenze aus lokalem Punkt berechnet, sechs Ansatzreserven positiv, führend rund0,195. Sieben Verankerungspunkte separat geprüft; kein ganzer Naht-/Kollisionspass.

Drei Serien derselben514 alten CPU-Posen:3084 neue native XYZUV-Traversierungen, je394752 geschützte Zeilen exakt,72 alte Rohcaptures exakt. Die strenge alte Stop-Factory akzeptiert A und weist alle39er-Geometrien korrekt zurück; keine Lockerung/Runtimebindung.396 neue GL-Bilder,54 alte unbeleuchtete und48 alte Lichtreplays exakt. Neu erfasste Ruhe-Normalen, A nach reiner XYZ-Einheitenumrechnung vollständig bytegleich zum alten Lichtinput. Kopf/Beine/lange Federn/Clips geschützt; bisheriges24er Set bleibt A/v33. Neue Klappenteilung noch keine überzeugende ganze Feder-/Materialverbesserung. Gegenprüfer-Bildkritik mit zwei eigenen neutral beschrifteten Tafeln konkret vorbereitet; automatische Freigabe vor Prozessstart wegen fehlender eindeutiger Zustimmung für diesen externen Bildpayload abgelehnt. Null Bilder gesendet/Provideraufrufe, kein Umweg; Zustimmung pending. Aktive1104 Dateien,State,68 Statuszeilen,Skill0.69/50 und v34/497 exakt. Kein Spiel-/Serverstart oder Promotion, volles Ziel aktiv. [Vergleiche, Quellen und Freigabeumfang](../Modelle/Exports/umr-studio/marsh-bird/carrier-form-v35-20261101/README.md).

## Vorheriger Zwischenstand: drei Deckfeder-Zeichnungen v34, bisheriger Vogel erhalten

Live Skill0.69 samt frühem Arbeitsvorschau-Verweis vor dem Zeichnen tatsächlich von Root benutzt; warme gleiche-Kreatur-Anwendung, kein unabhängiger oder kausaler Regeltest. Zwei anatomische Vektorzeichnungen verändern18 Flächen, eine andere native18×12-Pixelmethode nur zwei äussere Flügelflächen. Keine neuen RGB-Werte, Alpha/Geometrie/UV/Rig/Clips exakt. Alle drei neuen Entwürfe liefern keinen überzeugenden ganzen Federgewinn; bisheriges24-Dateien-Set bleibt v33.

306 neue GL-Bilder,54 aktuelle unbeleuchtete und24 alte Licht-Replays RGBA-exakt. Vorhandene CPU-Posen bzw. Ruhe-/Normalenbuffer getrennt wiederverwendet, keine neue Core-/Clientauswertung. ZIP reproduziert18 neue editierbare Quelldateien bytegenau. Ein Gegenprüfer-Textauftrag USD0.029872 ohne Bilder, Qwen einmal wegen bestehendem Tunnel nicht erreichbar; keine Reparatur oder Bilddienste. Aktive1104 Dateien, State,68 Statuszeilen, Skill50 und v33/214 exakt; kein Spielstart oder Promotion. Nächster Schritt: getrennter Träger-/Konturvergleich statt erneuter Detailvermehrung. Volles Ziel aktiv. [Bilder, Quellen und Grenzen](../Modelle/Exports/umr-studio/marsh-bird/covert-drawing-v34-20261101/README.md).

## Vorheriger Zwischenstand: aktuelles Set als isolierter Mod-Kandidat v33, 1.11.2026

Ausgewähltes 24-Dateien-Set unverändert in separater Study-Mod 0.3.0-study-v33 integriert: aktueller Vogel35/10/9, Rüstung M mit51 Ausrüstungsteilen und kanonisches Handheld-Schwert draft03. Offline-Build/Reobf bestanden, fertige JAR bytegeprüft; 26 eigene Java17-Klassen, keine eingebetteten SDK-/Prüfklassen. Neue echte Modellhooks für Ressourcenbindung, Stop-Lookup pro Actor und Poseaufnahme nach dem Processor. Kontrollierte CPU-Gegenprobe1959 Schritte/101 rohe Vertex-Captures; 72 Rohdatensätze gespeichert. Kein echter Client-Takt oder Entity-/Reload-Lebenszyklus.

43 neue GL-Ansichten, vier überprüfte Tafeln und ZIP mit Quellprojekt/24 editierbaren Dateien/JAR/Berichten. Sechs QA-Stufen und menschliche Formentscheidung ehrlich offen; sieben Gatter blockieren Promotion. Rückenfedern, Schwertkappe und kleine Glint-Lesbarkeit bleiben Gestaltungsmängel. Ein Gegenprüfer-Textaufruf USD0.03958; Hypothesen lokal geprüft, keine Bilder gesehen. Erneute alte Bildfreigabe gegen schon ausgeführten Auftrag verifiziert; kein Doppelaufruf. Aktive1104 Dateien, State,68 Statuszeilen, liveSkill0.69/50, v32/856 und ausgewählte24 exakt. Kein Spiel-/Serverstart, keine Installation/Runtime-Promotion, volles Ziel aktiv. [Bericht, Vorschauen und Paket](../Modelle/Exports/umr-studio/set-integration/current-candidate-v33-20261031/README.md).

## Vorheriger Zwischenstand: Rumpftextur v32 verworfen, Skill-Einstieg 0.69 korrigiert

Frische Autorenerprobung mit nativer Arbeitsvorschau liefert keinen besseren ganzen Rumpf. Separate62-PNG-Kritik bevorzugt das bisherige Stahlmaterial; alle24 Setdateien bleiben v31.219 GL-Bilder,19 ganze Quellpixelabgleiche und ein24-Dateien-Paket mit bytegenauer Reproduktion aller sechs Kandidatenquellen. [Kanonischer Bericht, Bilder und Grenzen](../Modelle/Exports/umr-studio/armor_equipment/torso-native-feedback-v32-20261031/README.md).

Die neue Schwerpunktreferenz wurde im Kunstversuch nicht gelesen; kein Regelwirkungsnachweis. Früher Direktverweis repariert, separat vor einer Armschienenplanung tatsächlich gewählt/gelesen; reine Routingbeobachtung. Exakt reparierter Skill0.69 live:2Dateien geändert,48exakt, offizieller Validator mit vorhandenem Python3.9/PyYAML bestanden. Frische Kunst mit genau diesen Bytes weiter offen. Ein Gegenprüfer-Textauftrag USD0.025956 gemeldet, keine Bilder; zusätzliche Ansichten nach Versiegelung. Aktive1104 Dateien,State,68Statuszeilen und v31/955 exakt; keine Runtime-/Spiel-/Serveraktion, volles Ziel aktiv.


## Vorheriger Zwischenstand: Schwertmalerei mit nativer Rückmeldung v31, 31.10.2026

Neue originale32er-Klingenzeichnung draft03 knapp als zusammenhängenderes Stahlmaterial gewählt; helle Spitzenkappe und schwache GUI16-/Glint-Trennung bleiben offen. Autor bevorzugte draft02, separate warme75-PNG-Kritik draft03; beide Entscheidungen und alle drei Zeichnungen erhalten. Kalibrierte Zielvorschau jetzt während des Malens,234 neue GL-Bilder und30 ganze Quellpixel-Abgleiche. Keine kausale Skill-/allgemeine Qualitätsbehauptung. [Kanonischer Bericht, Vergleiche und editierbares46-Dateien-Paket](../Modelle/Exports/umr-studio/stormsteel-sword/native-feedback-v31-20261031/README.md).

Nur Schwert-PNG/BB im24er Set neu,22 andere Dateien exakt. ZIP reproduziert alle vier Schwertquellen bytegenau. LiveSkill0.68/50 unverändert;0.69 als Zwei-Dateien-Entwurf, offizieller Validator wegen fehlendem PyYAML nicht bestanden, neue unabhängige Anwendung offen. Alte Vogel-Bildfreigabe erneut mit ausgeführtem Auftrag abgeglichen, kein doppelter Bildaufruf. Keine neuen Provideranfragen, Runtime-Promotion oder Spiel-/Serveraktionen. Aktive1104 Dateien,State,68 Statuszeilen sowie v29/v30 exakt; volles Ziel aktiv.


## Vorheriger Zwischenstand: native Klingenflächen v30, 31.10.2026

Kein weiterer blinder Malversuch:86 native GL-Diagnosen trennen Spriteblätter, Alpha-Randflächen und tatsächlich abgetastete Quelltexel. Zehn ganze Zuordnungsansichten sind pro Pixel geprüft; acht alte und zwei neue Ansichten exakt kontrolliert, vier UV-Felder passen zum Originalshader. Hell-Dunkel-Staffelung bleibt auch ohne Randgeometrie sichtbar. BisherigesE/24-Dateien-Set unverändert. Die nächste unabhängige Aufgabe darf alle103Klingenzellen bearbeiten und erhält jetzt während des Malens kalibrierte native Vorschauen statt nur Quellenbilder. [Kanonische Daten und Grenzen](../Modelle/Exports/umr-studio/stormsteel-sword/native-surface-ownership-v30-20261031/README.md). Kein neuer Kunst-/Skill-/Clientpass; volles Ziel aktiv.


## Vorheriger Zwischenstand: Schwertmaterial v29, 31.10.2026

Neue originale32er-ZeichnungN nicht ausgewählt: native Kritik bevorzugt bisherigesE schwach; dunkle Klingenblöcke verschlechtern den Zusammenhang. Alle24 Setdateien unverändert. 111 versiegelte Autorendateien,58-Bilder-Kritik,186 neue GL-Bilder mit festen nativen XYZUV/Posen und editierbare Studie samt bytegenauer Quellenreproduktion. Gegenprüfer-Pixelplan-Kritik nach einem gezielten direktenCLI-Reparaturversuch erfolgreich; USD0.05656 gemeldet, Erstversuchskosten unbekannt. Keine globalen Helferdateien geändert. Als Nächstes reale Blatt-/Alpha-Randflächen-Texelzuordnung vor weiterer Farbe prüfen. [Kanonische Quellen und Grenzen](../Modelle/Exports/umr-studio/stormsteel-sword/material-author-v29-20261031/README.md). Kein Skill-/Runtime-/Client-Gesamtpass; vollständiges Ziel bleibt aktiv.


## Vorheriger Zwischenstand: Vogelkörper v28, 31.10.2026

Kein überzeugender ganzer Formgewinn: neue Seit-/Oberkontur verbessert, Rückenfächer und Geschlossenheit schwächer; breite Brusttafel ungelöst. Unabhängiger warmer Autor (354 versiegelte Dateien), separate59-Bilder-Kritik, tatsächlicher offizieller Export/Native-Ruhe und144 GL-Bilder. Bisheriges24-Dateien-Set aus v27 vollständig unverändert. Neue Form ohne Material-/Bewegungs-/Clientfreigabe; neue Motion-/UV-Tests wegen Formgate nicht ausgeführt. [Kanonische Quellen und Grenzen](../Modelle/Exports/umr-studio/marsh-bird/body-form-v28-20261031/README.md). Kein Skill-/Provider-/Runtime-Tausch; Gesamtziel bleibt aktiv.


## Vorheriger Zwischenstand: sichtbarer Brust-/Bauchzusammenhang B

Eine kontrollierte sichtbare Materialzuteilung wird knapp bevorzugt: Brust und Bauch gehören in Gegen-/Unteransichten eher zusammen, dunkle Flügel bleiben. Hals-/Brust-Latzwirkung, kantiger heller Zipfel und eindeutige Federlesbarkeit bleiben offen; kein robuster128er Sieger. [Kanonischer Bericht/Quellenindex](research/graphics-quality-20261028/bird-visible-coat-v27/README.md). Die helleren Flügelansätze S verstärken Ärmelwirkung und werden nicht gewählt.

477 neue GL-Bilder,237 alte A-Kontrollen exakt wiederverwendet, neun zeit-/RGBA-gelesene APNGs,52 Projektdateien. Source-Face-IDs und tatsächliche sichtbare Farbänderungen sind gebunden; Zahlen sind keine Kunstscores. Zwei Vogel-Farbdokumente neu,22 Setdateien und aktive1’104 Dateien/State/68 Statuszeilen/Skill50/v26 unverändert. Keine neue Clip-/Coreausführung, Helfer-/Bilddienstaufrufe, Runtime-Promotion oder Spiel-/Serveraktion. Eine unabhängige separate Rumpf-/Flügel-/Schwanzformstudie läuft mit geschütztem Kopf/Hals/Beinen; keine ihrer Freigaben wird vorweggenommen. Das vollständige Ziel bleibt aktiv.


## Vorheriger Zwischenstand: Gesamtgefieder getestet, bisheriger Atlas bleibt

Eine unabhängige warme0.68-Anwendung auf15Gefiederteilen und eine neue ursprüngliche Text-zu-Bild-Malquelle mit zwei mechanischen Abtastungen liefern keinen sicheren neuen Gesamtsieger. Zwei50-Bilder-Kritiken bevorzugen weiter die ruhigere bisherige Hierarchie; Haken beziehungsweise Flecken/Camouflage bleiben offen. Alle24 Setdateien bleiben exakt v25. [Kanonischer Quellen-/Evidenzindex](research/graphics-quality-20261028/bird-plumage-author-v26/README.md).

858 neue GL-Bilder, neun zeit-/RGBA-gelesene diagnostische APNGs mit tatsächlichen128er Ansichten,62 Projektdateien im Paket. Keine neue native Clip-/Controllerausführung. Die RGBA-kalibrierte Besitzdiagnose bindet sichtbare Brustkanten auch an gefaltete Flügel und tiefen Rückenmantel; als Nächstes deren beabsichtigte sichtbare Materialverteilung prüfen. Das ist kein Kontakt- oder Kunstscore. Ein Gegenprüfer-Textversuch nach180s ohne Antwort/Kostenangabe, Qwen-Tunnel verweigert, ein neuer Bildaufruf ohne lokale Bilder und ohne Preisangabe. Alle aktiven1’104 Dateien, State,68 Statuszeilen, Skill50 und v25 exakt. Kein Runtime-/Editor-/Client-/menschlicher Nachweis oder Start/Promotion. Das vollständige Ziel bleibt aktiv.


## Vorheriger Zwischenstand: niedriger Vogelknöchel, neue Muster nicht bevorzugt

Ein unabhängiger warmer Autor wendet den eingefrorenen Skill0.68 auf den bisherigen Vogel an, ohne den vermuteten Root-Fix zu erhalten. Vier Quader und zwei Fuss-Pivots ändern sich im35-Quader-/10Bone-Kandidaten. Die Nahform wirkt leichter, der Anschluss bleibt rechtwinklig; ganze128er Wirkung schwach. Neue Glyphen-/Ringmuster waren schlechter. Ausgewählt ist die bisherige Zeichnung mit neu gebundener Dichte, keine behauptete künstlerische Texturverbesserung. [Kanonischer Bericht/Quellenindex](research/graphics-quality-20261028/bird-ankle-system-v25/README.md).

Neue offizielle5.2.2-Exporte, strenger gemessener D-Profilhash und5’095 tatsächliche Prozessorschritte; neue Pivottrajektorien und ganze distale Endflächen geprüft. Kleine übernommene Aktions-Bodendips bleiben.628 GL-Bilder, sechs zeit-/RGBA-gelesene APNGs und55 Projektdateien im Paket. Vier Vogel-Dokumente neu,20 Setdateien sowie aktive1’104 Dateien/State/68 Statuszeilen/Skill50/v24 exakt. Kein doppelter Bildauftrag aus der nochmals zugestellten alten Freigabe, keine neue Provideranfrage, Runtime-Promotion oder Spiel-/Serveraktion. Editor/Client/Welt/FPS/menschliche Freigabe offen. Das vollständige Ziel bleibt aktiv.


## Vorheriger Zwischenstand: Vogel T mit schmaleren Hornstücken und neu gebundener Fussoberfläche

Der getrennte T-Kandidat besitzt35 statt31 geschlossene Quader, dieselben10Bonepivots und neun gespeicherten Clips. [Kanonischer Modell-/Evidenzindex](research/graphics-quality-20261028/bird-toe-form-v24/README.md). Leichtere Ferse, schmalere Hautzehen und geneigte Hornstücke werden in24 warm geprüften Form-PNGs örtlich bevorzugt;27 Material-PNGs bevorzugen die Zehengliederung begrenzt. Hoher Knöchel, abrupte flache Endstücke, Bandrhythmus und geringe ganze128er-Wirkung bleiben offen. Neue60 private Fussinseln sind über tatsächliche native XYZUV gebunden, echte Ruhenormalen neu erfasst. Keine allgemeine Qualitäts- oder Spielfreigabe.

Der tatsächlich installierte Blockbench5.2.2-Codec wurde neu gebunden; unveränderter Baseline-Export semantisch exakt, erste neue Spitze separat nativ geprüft. Neue D-Factory akzeptiert nur das gemessene35-Profil, kein gelockerter31-Guard.3’991 neue Processor-Schritte,2’891 Knochen-/Controller-/Eventfolgen exakt zur alten D-Uhr,25 geschützte Quader über1’734’600 Raw-Vertexzeilen exakt.646 neue GL-Bilder, acht RGBA-/zeitgelesene APNGs,50 Projektdateien im Paket. Vier Vogel-Form-/Texturdokumente neu,20 andere Setdateien sowie alle1’104 aktiven Dateien, State,68 Statuszeilen, Skill0.68/50 und V23 unverändert. Ein Gegenprüfer-Versuch nach180s im Timeout, Antwort/Kosten unbekannt, keine Wiederholung. Kein neuer Bildaufruf, Runtime-Promotion, Spiel-/Serverstart, Reload, Installation, Commit oder Push. Das vollständige Ziel bleibt aktiv.


## Vorheriger Zwischenstand: Vogelbeine, ursprüngliche Schuppen-/Zehenzeichnung R

R ist ein vorläufiger Textur-Arbeitsstand mit verbundenen Schuppenfeldern und gegliederten Zehen; N ist als schmaler gemalte Alternative erhalten. [Ganzvergleich](research/graphics-quality-20261028/bird-leg-material-v23/A-R-whole-comparison.png), [Füsse](research/graphics-quality-20261028/bird-leg-material-v23/A-R-feet-comparison.png), [Lauf mit gleicher D-Pose](research/graphics-quality-20261028/bird-leg-material-v23/walk-A-R-whole.png), [R/N-Spitzen](research/graphics-quality-20261028/bird-leg-material-v23/R-N-horn-comparison.png), [Bericht](research/graphics-quality-20261028/bird-leg-material-v23/README.md), [43 Projektdateien mit beiden Varianten und bestehendem Set](research/graphics-quality-20261028/bird-leg-material-v23/UMR-Vogel-Beintexturen-R-N-und-Set-v23.zip). Warme45+12-PNG-Sichtung bestätigt örtlich klarere Zehengliederung, keinen sicheren Gesamtsieger. Repetitive Schuppenhaken, schwacher128er-Gewinn und stumpfe breite Enden bleiben ungelöst. N tauscht Hornklarheit gegen Kontur; nächste sinnvolle Frage ist echte terminale Form, keine weitere Farbserie.

877 neue GL-Bilder inklusive Kontrollen/Referenzen, zwölf vollständig RGBA-/zeitgeprüfte APNGs aus gespeicherten D-Posen; keine neuen Controller-/Normalkapturen gezählt. 48 eigene Flächen über native XYZUV gebunden, Geometrie/UV/Alpha/Rig/neun Clips geschützt, die vier Zehenspitzen separat gerastert geprüft. Zwei Texturdokumente im24er Set neu,22 andere und alle1’104 aktiven Dateien, State,68 Statuszeilen, Skill0.68/50 und die komplette V22-Studie exakt. Ein Qwen-Auftrag: Verbindung abgewiesen, keine Antwort oder Wiederholung. Keine neuen bezahlten Bild-/Gegenprüferaufrufe, Runtime-Promotion, Spiel-/Serverstarts, Reloads, Installation, Commits oder Pushes. Das gesamte Grafik-, Textur- und Animationsziel bleibt aktiv; Kunst-, Editor-, Client- und Leistungsgates sind weiter offen.


## Vorheriger Zwischenstand: Vogel-Stopp aus gemessener Pose

Der getrennte D-Kandidat übernimmt die letzte tatsächliche Actorpose und sammelt beide Füsse in die vorhandene Ruhepose: [Ganzvergleich](research/graphics-quality-20261028/bird-pose-stop-v22/stop-A-D-whole.png), [vollständiges Fussfeld](research/graphics-quality-20261028/bird-pose-stop-v22/stop-A-D-feet.png), [schnelle Wechsel](research/graphics-quality-20261028/bird-pose-stop-v22/quick-A-D-whole.png), [Bericht](research/graphics-quality-20261028/bird-pose-stop-v22/README.md), [eigene Quellen und bestehendes Set](research/graphics-quality-20261028/bird-pose-stop-v22/UMR-Vogel-Stop-D-und-Set-v22.zip). Warme Sichtung von 38 PNGs bevorzugt D beim Stopp nur leicht; bei schnellen Wechseln kein Gesamtsieger. Gehaltene erhöhte Fusslage bleibt offen.

7’604 normale native Coreposen plus 1’097 Schritte mit geteiltem Modell/Umbindung, 598 neue GL-Bilder, fünf vollständig RGBA-/zeitgeprüfte APNGs. FIXED-Kontrolle 1’104 volle Proben exakt, 321 interleaved B-Proben exakt zu isoliertem B. Vier endliche 240-Hz-Stoppfelder ohne rohe Bodendurchdringung bei P/D; andere Neustart-/Aktionsübergänge und Weltkontakt bleiben offen. D braucht je Abtastung 8.0833/8.25/9 Ticks, kein exakt gleiches Acht-Tick-Fenster. Zwei neue Actor-Quellen brauchen Lookup-/Postprocessor-Integration; alle 24 editierbaren Setdateien, neun gespeicherten Clips, aktiven 1’104 Dateien, State, 68 getrackten Statuszeilen und Skill 0.68/50 exakt. Keine Runtime-Promotion oder Client-/Editorfreigabe. Zwei begrenzte Gegenprüfer-Versuche melden zusammen USD 0.053216; keine neuen Bildaufrufe. Vollständiges Grafik-, Textur- und Animationsziel bleibt aktiv.


## Vorheriger Zwischenstand: Vogelübergabe C, vorhandene Bewegung weitergeführt

Der getrennte C-Kandidat vermeidet den sichtbaren Fussrücklauf an natürlichen Start-/Stoppnähten: [Laufbeginn](research/graphics-quality-20261028/bird-locomotion-handoff-v21/start-A-C-whole.png), [vollständige Fussansicht](research/graphics-quality-20261028/bird-locomotion-handoff-v21/start-A-C-feet-wide.png), [Stopp](research/graphics-quality-20261028/bird-locomotion-handoff-v21/stop-A-C-whole.png), [rasche Wechsel](research/graphics-quality-20261028/bird-locomotion-handoff-v21/quick-A-C-whole.png), [Bericht](research/graphics-quality-20261028/bird-locomotion-handoff-v21/README.md), [editierbare Quellen](research/graphics-quality-20261028/bird-locomotion-handoff-v21/UMR-Vogel-Uebergaenge-C-und-Set-v21.zip). Alle sieben Originalclips semantisch erhalten, zwei phasenversetzte Fortsetzungen ergänzen passende End-/Anfangsposen. C verzichtet nur dort auf den zusätzlichen Snapshotblend; normale Bewegungs-/Aktions-/Todeseinstiege behalten zwei Ticks. Warme62+32-Bilder-Sichtung bevorzugt C lokal, keine ganze Animations-/Nutzerfreigabe.

23 echte Corefolgen/5755 Posen,712 quellzeitgleiche native Vergleiche mit0 Vertexrest; Compiler-/Aktions-/Todes-/Triggerkontrollen im dokumentierten Umfang exakt.1007 neue GL-Bilder, neun voll RGBA-/zeitgelesene APNGs, sechs unangeschnittene Vorschauen gewählt. Füsse im erweiterten Feld vollständig projiziert, keine Weltkontaktbehauptung. Rohe C-Stopp-Eindringung teilweise grösser (−0.076373), bisheriger gemeinsamer Lift weiterhin nötig; beliebige Stopp-Einstiegsphase und ein Update Naht-Hold bleiben offen. Drei Animationsdokumente neu,21 andere Setdateien und alle1104 aktiven Dateien, State,68 Statuszeilen, Skill0.68/50 exakt. Keine neuen Helfer-/Bildaufrufe, Installation, Runtime-Promotion, Spiel-/Serverstarts, Reloads, Commits oder Pushes. Das vollständige Ziel bleibt aktiv.


## Vorheriger Zwischenstand: Stiefelzeichnung R, Skill0.68

Zusammenhängende Schaft-/Knöchel-/Fussflächen bei unveränderter Kontur: [vorher/Kontrolle/nachher](research/graphics-quality-20261028/armor-boot-clusters-v20/boots-before-control-after.png), [aktuelle Icons an Set M](research/graphics-quality-20261028/armor-boot-clusters-v20/current-icons-and-worn-M.png), [Bericht](research/graphics-quality-20261028/armor-boot-clusters-v20/README.md), [eigene Quellen](research/graphics-quality-20261028/armor-boot-clusters-v20/UMR-Stiefelzeichnung-und-Set-v20.zip). D gewinnt lokal an16er-Masse, wirkt32 matter; Reflexfassung R gewinnt dort leicht, bleibt schematisch/streifengefährdet. Warme18+6-Bilder-Kritik, keine ganze Qualitäts-/Originalfreigabe. Acht neue GL-Kunstbilder mit exakt alten nativen XYZUV, keine neuen Bakes/IDs/Glints; tatsächliche Quellabtastung und begrenzte Deltas geprüft.

Nur Stiefel-PNG neu,23 andere editierbare Setdateien exakt. Skill0.68 nach Kunst: zwei Dateien geändert,48 exakt, Validatoren bestanden; kein Generalisierungs-/Gewichtsnachweis. Ein Gegenprüfer-Anbieteraufruf nach lokaler Parserreparatur durch cp1252-Ausgabefehler verloren, keine verwertbare Antwort oder Kostenmeldung, Limit USD0.10, keine weitere Wiederholung. Keine Bilder übertragen. Aktive1104 Dateien, State und68 Statuszeilen unverändert. Keine neue Animation, Installation, Runtime-Promotion, Spiel-/Serverstarts, Reloads, Commits oder Pushes. Ganzes Ziel bleibt aktiv.


## Vorheriger Zwischenstand: Rüstungsicons T, Konturen erhalten

Die vorläufige Auswahl T verbindet die bisherige32er-Zeichnung mit gezielten Stahl-/Stofffarben: [am unveränderten getragenen Set](research/graphics-quality-20261028/armor-icons-coherence-v19/selected-icons-and-worn-set.png), [tatsächliche16er vorher/nachher](research/graphics-quality-20261028/armor-icons-coherence-v19/selected-icons-before-after.png), [Bericht](research/graphics-quality-20261028/armor-icons-coherence-v19/README.md), [eigene Assetbibliothek](research/graphics-quality-20261028/armor-icons-coherence-v19/UMR-Ruestungsicons-und-Set-v19.zip). Die grobe Neuzeichnung verliert bestimmte Platten-/Fussformen und wird nicht übernommen. Warme Sichtungen62+37 PNGs liefern lokale Präferenzen, keinen ganzen Qualitäts-/Referenz-/Generalisierungsnachweis.69 gezielte Stoffzellen ergeben23 tatsächlich geänderte GUI16-Pixel; Stiefel bleiben klein teilweise fleckig.

28 tatsächlich native Itemvarianten,56 GUI-Aufnahmen; zusätzliche16 RGB-only-Aufnahmen mit identischen aufgenommenen XYZUV und8 Koordinaten-IDs. Insgesamt80 neue GL-Bilder ohne Glint; tatsächliche Sampler-Zellen statt einer unzutreffenden Pillow-Verkleinerung geprüft. Keine neuen Helfer-/Bildaufrufe. H/M/E16 Quellen, aktive1104 Dateien, State,68 Statuszeilen und Skill0.67/50 unverändert. Keine neue Animation, Installation, Runtime-Promotion, Spiel-/Serverstarts, Reloads, Commits oder Pushes. Vollständiges Grafik-/Animationsziel bleibt aktiv.


## Vorheriger Zwischenstand: Burgundfarbener Stoff M, aktuelle Setbewegung

Vorläufige lokale Materialfassung M auf unveränderter C2-Form: [Ganzvergleich](research/graphics-quality-20261028/armor-material-coherence-v18/cloth-M-full-before-after.png), [Details](research/graphics-quality-20261028/armor-material-coherence-v18/cloth-M-before-after.png), [Original-Rüstungsshader](research/graphics-quality-20261028/armor-material-coherence-v18/cloth-M-original-light.png), [Bewegung vorne](research/graphics-quality-20261028/armor-material-coherence-v18/current-set-M-motion-perspective.png), [hinten](research/graphics-quality-20261028/armor-material-coherence-v18/current-set-M-motion-rear-perspective.png), [Bericht](research/graphics-quality-20261028/armor-material-coherence-v18/README.md), [editierbare Quellen](research/graphics-quality-20261028/armor-material-coherence-v18/UMR-Stoff-M-und-Bewegung-v18.zip).85-Bilder-Kritik bevorzugt R-Oberkörper und P2-Beine lokal, kein Gesamtsieger. Alle21 M-Bilder erhalten diese Regionen pixelgenau, Rest exakt A. Burgund trennt Stoff klarer von Stahl/dunklem Riemen; Beinmuster und Laschenwirkung bleiben offen. Keine neue unabhängige ganze M-Freigabe.

5738 Stofftexel plus1368 private Randpixel RGB geändert; alle300 anderen Flächen/Ränder, Alpha,57 Quader, UVs, Rig und66 gelieferte Posen exakt. Sechs ausgewählte native Adapterposen mit15000 echten Bufferzeilen geprüft;20 Lichtslotpuffer stimmen vollständig mit vorherigen XYZUV überein.86 Licht-/Kontrollbilder, davon65 mit Originalshader,21 Unlit; synthetische Maps/Lichter, keine ArmorLayer-/Spieler-/Weltprüfung. Set H/M/E nutzt65 alte Posen:260 Material-/Glintbilder und130 Stoff-IDs, alle Deltas am Stoff; zwei65er APNGs je3250ms vollständig RGBA-/zeitgelesen.632 neue versteckte GL-Bilder enthalten130 mit Original-Glint. Keine neuen Clips, Controllerabläufe oder Stoffphysik.

Ein Gegenprüfer-Textaufruf ohne Bilder: USD0.024888 gemeldet; Qwen-Endpunkt Win10061 verweigert, kein Dienststart. Keine neue Bildübertragung/-generierung. Erstproduzenten und enge Reparaturen erhalten, fehlgeschlagenes P ausgeschlossen; Schutzgates nicht gelockert. Skill0.67/50 Dateien unverändert, kein allgemeiner Stil-/Gewichts-/Generalisierungsnachweis. Y178/W831, aktive1104 Dateien, State und68 Statuszeilen exakt. Keine Installation, Runtime-Promotion, Spiel-/Serverstarts, Reloads, Commits oder Pushes. Ganzes Grafik- und Animationsziel bleibt aktiv.

## Vorheriger Zwischenstand: Tatsächliche Ruhenormalen und Shaderpfad bestätigt

Aktuelles Set H/C2/E unverändert. [Native Normalen gegen bisherige Berechnung](research/graphics-quality-20261028/bird-native-normal-v17/native-normal-shader-comparison.png), [Prüfbericht](research/graphics-quality-20261028/bird-native-normal-v17/README.md), [eigene Quellen/Prüfer](research/graphics-quality-20261028/bird-native-normal-v17/UMR-Native-Normalpruefung-v17.zip). Der alte CPU-Helfer verwirft Normalen; eine separate Aufnahme erhält sämtliche ersten fünf Felder bitgenau.744 native XYZUV-Zeilen entsprechen exakt dem alten Vogel, Normalen ohne Renormalisierung gespeichert.16 gepackte Zeilen auf vier Zehenflächen unterscheiden sich; Halsnormalbytes gleich. Vier asymmetrische Kontrollen einschliesslich nichtuniformer Skalierung zeigen den begrenzten Normalbereich.

Statischer Shaderpfad des separaten Kandidaten über tatsächliche Factory-/Supplier-/Resource-Consumer-Bootstraps bis zum selben Shaderfeld verfolgt: entity_cutout_no_cull, NEW_ENTITY, NO_CULL, Lightmap/Overlay.36 neue versteckte GL-Bilder voll RGBA-exakt zur vorigen geometrischen Fixture; tatsächliche Pufferbytes und36 Achsen-Farbpixel geprüft. Kein neuer Kunstgewinner, kein neuer Clip-/Controllerablauf. Identischer äusserer PoseStack, numerische Lichter im Autorraum, synthetische Maps/Overlay; keine Entity-/Kamera-/Welt-, Resource-Pack- oder Clientfreigabe. Bewegte Normalen aller Clips offen. Orientierungslichtwirkung ist kein automatischer Formfehler.

Skill0.67/50 Dateien unverändert; technischer Anwendungsbeleg, kein unabhängiger Kunst-/Gewichts-/Generalisierungstest. X664/W831, aktive1104 Dateien, State und68 Statuszeilen exakt. Keine neuen Helfer-/Provider-/Bildaufrufe, Installation, Runtime-Promotion, Spiel-/Serverstarts, Reloads, Commits oder Pushes. Vollständiges Grafik- und Animationsziel bleibt aktiv.

## Vorheriger Zwischenstand: Halsversuche nicht gewählt, Originalshader-Diagnose, Skill0.67

Aktuelles Set bleibt H/C2/E. P/C/S bringen keinen überzeugenden neuen Halsgewinn: [Zeichnung/Werte](research/graphics-quality-20261028/bird-neck-plumage-v16/neck-close.png), [beide Seiten](research/graphics-quality-20261028/bird-neck-plumage-v16/neck-sides.png), [tatsächliche128er](research/graphics-quality-20261028/bird-neck-plumage-v16/neck-actual128.png), [warme74-Bilder-Kritik](research/graphics-quality-20261028/bird-neck-plumage-v16/independent-review/output/report.md). Neue Gruppen ersetzen Bandwirkung teilweise durch Flecken; weichere Werte allein überzeugen nicht. Kein neuer Kunstsieger oder neue Bewegung. Vorherige H-Quellen und Bewegung exakt erhalten.

Neue [Original-Entityshader-Diagnose](research/graphics-quality-20261028/bird-neck-plumage-v16/neck-original-entity-shader.png) mit echten BufferBuilder-/NEW_ENTITY-Klassen, aber ausdrücklich berechneten geometrischen Normalen, numerischen setupLevel-Richtungen im Autorraum, synthetischen Lightmaps/Overlay.25 ganze RGBA-exakte Unlitreplays,25 neutrale Kontrollen, tatsächliche Normalbytes und36 Achsen-Farbproben exakt zur GLSL-Formel. Neutrale Flächen behalten starke Orientierungsblöcke; keine Texturkorrektur oder Glättung daraus vorgeschrieben. Tatsächliche GeckoLib-Normalen und Ziel-RenderType noch offen.273 neue GL-Bilder, keine Pass-/FPS-/Kunstscores, keine neue native Pose-/Client-/Weltausführung.

Skill0.67 ergänzt nach der Kunst einen bedingten Licht-/Normaldiagnoseabsatz und das Revisionlabel;48 andere Dateien exakt,50 gesamt, Staging/Live formal validiert. Kunst nutzt0.66, kein unabhängiger0.67-Kunst-/Gewichts-/Generalisierungsnachweis. [Bericht](research/graphics-quality-20261028/bird-neck-plumage-v16/README.md), [editierbare Quellen und Teilpatch](research/graphics-quality-20261028/bird-neck-plumage-v16/UMR-Halsstudie-und-Lichtdiagnose-v16.zip). W831/I956, aktive1104 Dateien, State und68 Statuszeilen exakt. Keine neuen Helfer-/Provider-/Bildaufrufe, Installation, Runtime-Promotion, Spiel-/Serverstarts, Reloads, Commits oder Pushes. Vollständiges Grafik- und Animationsziel bleibt aktiv.

## Vorheriger Zwischenstand: Brust H, bisheriger Hals, aktuelles Set in Bewegung

H ist ein vorläufiger kleiner Brustgewinn: [vorher/nachher](research/graphics-quality-20261028/bird-white-contour-v15/chest-H-before-after.png), [Orientierungslicht](research/graphics-quality-20261028/bird-white-contour-v15/chest-H-controlled-light-v02.png), [Bewegung vorne](research/graphics-quality-20261028/bird-white-contour-v15/current-set-H-motion-perspective.png), [hinten](research/graphics-quality-20261028/bird-white-contour-v15/current-set-H-motion-rear-perspective.png), [warme60-Bilder-Kritik](research/graphics-quality-20261028/bird-white-contour-v15/independent-review/output/report.md), [Bericht](research/graphics-quality-20261028/bird-white-contour-v15/README.md), [editierbare Quellen](research/graphics-quality-20261028/bird-white-contour-v15/UMR-Brust-H-und-Bewegung-v15.zip). Seitlich verbundene warme Gruppen wirken zusammenhängender, bleiben aber als Latz/Flecken lesbar. Neuer Hals und kühle Farben nicht gewählt. Alle14 H-Piloten: Brust exakt D, übriges Raster exakt A/R. Keine neue unabhängige H-, ganze Vogel- oder Ice-and-Fire-Freigabe.

141 Atlas-/Randzellen in drei Brustseiteninseln geändert;183 andere Inseln samt Rändern, Hals, Alpha, Form, UVs, Rig und sieben Clips exakt. H/C2/E läuft durch65 vorhandene Setposen:260 Kunstbilder und130 Brustmasken, alle Deltas im Brustraster. Zwei65er APNGs je3250ms vollständig RGBA-/zeitgelesen.508 neue versteckte GL-Bilder enthalten130 Bilder mit Original-Glint; keine Pass-/Drawcall-/FPS-Zahlen. Separates Orientierungslicht ist kein Weltlicht. Keine neue Controller-/Clipausführung oder Spielszene.

Ein enger Gegenprüfer-Textauftrag nach gezielter Netzwerkreparatur: USD0.039896 gemeldet, erster90s-Timeout ohne Kostenmetadaten. Qwen-Port verweigert, kein Modell-/Dienststart. Keine Bilder hochgeladen, alte Rückenfreigabe nicht erneut genutzt. Skill0.66/50 Dateien unverändert, keine Gewichtsschulung oder kausale Verbesserung behauptet. V742/I956, aktive1104 Dateien, State und68 Statuszeilen exakt. Keine Installation, Runtime-Promotion, Spiel-/Serverstarts, Reloads, Commits oder Pushes. Vollständiges Grafik- und Animationsziel bleibt aktiv; Halsmaterial und ganze Kunst-/Client-/Performanceprüfung offen.

## Vorheriger Zwischenstand: Ruhigerer Stahlabschluss E, aktuelles Set in Bewegung, Skill0.66

E ist ein vorläufiger lokaler Materialgewinn am Schwertende, kein Gesamtsieger oder gelöste Spitze: [native GUI16/32](research/graphics-quality-20261028/sword-tapered-profile-v14/tip-native-GUI.png), [Hand/Glint](research/graphics-quality-20261028/sword-tapered-profile-v14/tip-held-comparison.png), [Bewegung vorne](research/graphics-quality-20261028/sword-tapered-profile-v14/current-set-E-motion-perspective.png), [hinten](research/graphics-quality-20261028/sword-tapered-profile-v14/current-set-E-motion-rear-perspective.png), [warme Gegenprüfung](research/graphics-quality-20261028/sword-tapered-profile-v14/independent-review/output/report.md), [Bericht](research/graphics-quality-20261028/sword-tapered-profile-v14/README.md), [editierbare Quellen](research/graphics-quality-20261028/sword-tapered-profile-v14/UMR-Stahlabschluss-E-und-Bewegung-v14.zip). E bindet graublaue Endfelder ruhiger an; alle40 Kritikbilder gesehen, keine klare kleine/ganze Rangfolge. Kappe und Randrhythmus offen, F nicht gewählt. Zehn RGBA-Zellen und zwei Alpha-Zustandswechsel; ganzer breiter Körper/Griff/Display geschützt.

Aktuelles Set mit VogelR/TimingC und VisorC2:65 alte Schwertposen anhand aller6955 Quads geprüft, neue tatsächliche E-Geometrie eingesetzt, übrige Pose-Meshes exakt. Zwei65er APNGs/3250ms vollständig RGBA-/zeitgelesen.416 neue versteckte GL-Bilder enthalten150 Bilder mit Original-Glint, keine Pass-/Drawcall-/FPS-Zahl. Keine neue Actor-/Controller-/Clipausführung, kein Client-/Welt-/First-Person-Nachweis. Vogeltrace vollständig0..50, dann700ms Präsentationshold.

Nach der Kunst erweitert0.66 den Skill um einen reinen optionalen Posen-Helfer und eng begrenzte Hinweise: fünf Tests, formaler Validator und65 reale gecachte Aufnahmen bestehen. Zwei alte Dateien geändert, zwei neue,46 alte exakt;50 gesamt. Kunst nutzt0.65, kein rückwirkender Stil-/Gewicht-/Generalisierungsnachweis. Korrektur einer alten falschen globalen Randannahme: bestehender Knauftexel0,29 ist opak; nur die bearbeitete Spitze hat hier den gewählten Rand. Frühere Evidenz unverändert.

U532/J764/I956/N849, aktive1104 Hauptdateien, State und getrackter Status exakt. Keine neuen externen Provider-/Gegenprüfer-/Qwen-/Bildaufrufe, Installation, Reload, Spiel-/Serverstart, Runtime-Promotion, Commit oder Push. Vollständiges Grafik- und Animationsziel bleibt aktiv; Brust-/Halsgefieder sowie ganze Kunst-/Client-/Performanceprüfung offen.

## Vorheriger Zwischenstand: Spitzenversuche verworfen, Tiefendiagnose getrennt

Die verbreiterte Klinge B2 aus v12 bleibt Arbeitsstand. [Neue native GUI-Vergleiche](research/graphics-quality-20261028/sword-tip-study-v13/tip-native-GUI.png), [Hand/Glint](research/graphics-quality-20261028/sword-tip-study-v13/tip-held-comparison.png), [separate Tiefenkontrolle](research/graphics-quality-20261028/sword-tip-study-v13/depth-original-shader-comparison.png), [warme40-Bilder-Gegenprüfung](research/graphics-quality-20261028/sword-tip-study-v13/independent-review/output/report.md), [Bericht](research/graphics-quality-20261028/sword-tip-study-v13/README.md), [editierbare Quellen](research/graphics-quality-20261028/sword-tip-study-v13/UMR-Schwert-Spitzenstudie-v13.zip). P ändert sieben RGB-Pixel und erzeugt einen weissen Endblock; T ergänzt zwei Alpha-Zellen und entfernt einen Seitenfortsatz, bleibt aber ring-/kappenartig. Beide verworfen. D verändert nur vier Handmodell-Z-Skalierungen bei exakt gleicher PNG; weniger extrudierte Seitenfläche, kein überzeugender Spitzengewinn, nicht gewählt. Nächste Priorität ist ein vollständiges, über mehrere Zeilen auslaufendes Endprofil.

Vier neue tatsächliche Minecraft-Itemvarianten,236 versteckte GL-Bilder mit30 Bildern mit Original-Glint. Native Quellen-/Texel-ID-Zuordnung, Original-Shader-/Normalpacking und tatsächliche neue ItemTransforms geprüft, alte Actorposen wiederverwendet. Eine spätere A-Faktorisierung hat einen dokumentierten Schwertpixel Unterschied; keine Byteparität oder Client-/Welt-/FPS-/ganze Bewegungsfreigabe behauptet. Regionale Palettenmitgliedschaft bei P verändert, trotz exakt gleichem Ganzsprite-Farbvorrat. Alle40 Kritikbilder gesehen, warm/beschriftungsmaskiert, kein Skillgeneralisationstest.

J764, aktive1104 Hauptdateien, State, Skill0.65/48 Dateien und getrackter Status exakt. Keine neuen Helfer-/Gegenprüfer-/Qwen-/Bildaufrufe, Installation, Reload, Spiel-/Serverstart, Runtime-Promotion, Commit oder Push. Das vollständige Grafik- und Animationsziel bleibt aktiv; kein neuer Kunstgewinner behauptet.

## Vorheriger Zwischenstand: Breitere Schwertfläche, Spitze weiterhin offen

Der zweite Klingenentwurf ist ein begrenzter Nahgewinn: [native GUI16/32 gegen Originale](research/graphics-quality-20261028/sword-blade-study-v12/second-blade-native-GUI.png), [Original-Item-Shader von beiden Seiten](research/graphics-quality-20261028/sword-blade-study-v12/second-blade-native-light.png), [aktuelles Set mit Glint](research/graphics-quality-20261028/sword-blade-study-v12/second-blade-current-set.png), [Gegenprüfung](research/graphics-quality-20261028/sword-blade-study-v12/second-independent-review/output/report.md), [Bericht](research/graphics-quality-20261028/sword-blade-study-v12/README.md), [editierbares Paket](research/graphics-quality-20261028/sword-blade-study-v12/UMR-Schwert-Klingenstudie-v12-v02.zip).48 RGBA-Zellen,16 neue opake Zellen; ganzer Griff, Akzente und bisherige Spitze erhalten. Neu native103 Elemente/104 Quads. Zusammenhängendere Stahlfläche und ausgewogeneres Klingen-/Griffverhältnis; Vorteil in GUI16/kleinen Weltbildern gering. Dunkler stumpfer Abschluss und repetitive Randstufen bleiben offen. Erster unabhängiger Skill0.65-Versuch ohne klaren Sieger; keine allgemeine Skillverbesserung behauptet.

Fünf neue tatsächliche Minecraft-Itembakes,292 neue versteckte GL-Bilder, darunter60 **Bilder mit Original-Glint**, keine Drawcall-/Passzahl. Drei vorhandene Handposen, gemeinsames Set, echte16/32/128-Viewports, neue Alpha-Randgeometrie und kontrollierter Original-Item-Shader mit tatsächlichem BufferBuilder-/Normalpacking. Zehn unbeleuchtete Pixelkontrollen exakt. Warme Gegenprüfung sieht34 von80 Bildern,46 ausdrücklich ungesehen; keine ganze Bewegung, native Actor-/Client-/Weltlicht-/FPS- oder menschliche Kunstfreigabe. Skill0.65 bleibt unverändert.

Rücken-Bildfreigabe bereits ausgeführt, kein doppelter Auftrag; Brust/Hals weiterhin separat ungesendet. Ein Gegenprüfer-Textauftrag endet nach120s ohne Antwort oder Kostenmetadaten, kein Retry; Kosten unbekannt. Qwen einmal Win10061, kein Dienststart. Aktive1104 Hauptdateien, State, Skill48, vorherige Quellen und getrackter Status exakt. Keine Installation, JAR-Promotion, Reload, Spiel-/Serverstart, Commit oder Push. Das gesamte Grafik- und Animationsziel bleibt aktiv.

## Vorheriger Zwischenstand: Ruhigere Gefiederhierarchie R und Skill 0.65

R ist ein vorläufiger lokaler Materialgewinn: [Vorher/nachher](research/graphics-quality-20261028/bird-white-material-hierarchy-v11/bird-white-before-after.png), [Laufvergleich](research/graphics-quality-20261028/bird-white-material-hierarchy-v11/bird-white-motion-before-after.png), [aktuelles Set mit Glint](research/graphics-quality-20261028/bird-white-material-hierarchy-v11/current-set-enchanted-v02.png), [echte kleine Bilder](research/graphics-quality-20261028/bird-white-material-hierarchy-v11/boundary-actual128.png), [Gegenkritik](research/graphics-quality-20261028/bird-white-material-hierarchy-v11/independent-review/critic-output/review.md), [Bericht](research/graphics-quality-20261028/bird-white-material-hierarchy-v11/README.md), [editierbares Set](research/graphics-quality-20261028/bird-white-material-hierarchy-v11/UMR-Vogel-Material-R-v11.zip), [separate Studien-JAR](research/graphics-quality-20261028/bird-white-material-hierarchy-v11/umr-visual-study-bird-material-R.jar). Neue örtliche Dreifarbenfamilie und unregelmässige seitenverbundene Wertfelder; dunkles J-Gefieder und Timing C erhalten. Der warme neutrale Kritiker bevorzugt R/S im Gesamtbild, nicht als fertig ausgearbeitetes Federkleid. Der lange Hals bleibt aus Nähe bandartig und die Brust teils latzartig. R und S haben keinen begründeten gemeinsamen Sieger; der zusätzliche Farbverteilungsversuch S bleibt separat.

Original gemappte Vanilla-/Ice-and-Fire-Anker kalibrieren den Detailmassstab, ohne fremde Pixel zu übernehmen oder vereinfachte Fläche automatisch gutzuheissen. P behält die alte Zeichnung im exakt gleichen tatsächlichen örtlichen Farbvorrat; Q/W/C zeigen Grenzen reiner Glättung und eines unteren Saums. S verteilt 164 vorher dunkle Atlaszellen neu, je kleiner Schrägansicht werden davon 17 Pixel sichtbar. R bewahrt die alte Materialzuteilung. 14 helle Flächen, ganzes Alpha, Geometrie, UVs, Rig und sieben Clips geschützt; 172 übrige Flächen/Ränder exakt.

530 tatsächliche GL-Bilder mit 66 echten128er Kunstbildern, 34 Maskenbildern und zehn Original-Glint-Pässen. Zwei APNGs mit je111 vorhandenen Laufposen/109 kodierten Bildern/6100 ms sind vollständig RGBA-/zeitgeprüft. 87 statische R-Bedingungen und eine frühere kalibrierte Orientierungslicht-Klasse ergänzen die Sichtung. Aktueller Visor C2 und Hilt C im gemeinsamen künstlichen Layout geprüft; keine neue Pose-/Controllerausführung, kein Client-/Weltlicht-/Mipmap-/FPS-Nachweis. Die neue optionale JAR ersetzt nur die Vogel-PNG; alle19 Klassen und übrigen Ressourcen bleiben bytegleich. Nicht installiert oder promoviert.

Die Kunst nutzt0.64. Danach präzisiert0.65 genau zwei Skilldateien zu anatomiegerechten Detailkriterien und separater sichtbarer Materialzuteilung; 40 andere Quellen/sechs Caches exakt, Validator bestanden. Keine nachträgliche Kunstursache, Modellgewicht- oder Generalisierungsbehauptung. Ein Gegenprüfer-Textauftrag endet nach180 Sekunden ohne Antwort; kein Retry, Kosten unbekannt, nicht als null angenommen. Bekannte frühere Summe USD2.4894688 plus unbezifferte Kosten. Neuer direkt gemappter Brust-Malauftrag mit zwei eigenen Bildern ist vorbereitet und separat zur Übermittlung angefragt; noch nicht gesendet, keine alte Rückenfreigabe wiederverwendet.

H434 und F314, aktive1104 Hauptdateien, State und getrackter Status bleiben exakt. Keine Installation, Reload, Spielstart, Commit oder Push. Der gesamte Grafik- und Animationsauftrag bleibt aktiv; nahe Hals-/Bruststruktur und echte Client-/Performance-/menschliche Kunstprüfung bleiben offen.


## Vorheriger Zwischenstand: Gefiederzeichnung ohne überzeugenden Sieger

Das weisse Vogelgefieder bleibt ungelöst: [Vergleich A/D/G](research/graphics-quality-20261028/bird-white-clusters-v10/bird-white-comparison-v02.png), [echte kleine Ansichten](research/graphics-quality-20261028/bird-white-clusters-v10/bird-white-actual128-v02.png), [Farb-/Zeichnungskontrollen](research/graphics-quality-20261028/bird-white-clusters-v10/value-close-comparison.png), [Gegenkritik](research/graphics-quality-20261028/bird-white-clusters-v10/independent-review/critic-output/review.md), [Bericht](research/graphics-quality-20261028/bird-white-clusters-v10/README.md), [editierbare Versuche](research/graphics-quality-20261028/bird-white-clusters-v10/UMR-Vogel-Gefieder-Vergleich-v10.zip). Eigene Malquelle, native Gruppenzeichnung und getrennte Palettenversuche liefern ruhigere Flächen, aber weiterhin Bänder, Rauten oder stempelartige Flecken. Kein neuer Kandidat wird ausgewählt; Vogel J/Timing C, Visor C2 und Schwert-Hilt C bleiben erhalten.

Die neutrale warme Gegenkritik sieht alle 43 Paketbilder und bevorzugt D knapp vor E für ruhige warme Einbindung, ausdrücklich ohne überzeugende Federlesbarkeit. G wird danach vom Parent neu gezeichnet und ebenfalls verworfen. Die frühere Kritik gilt nicht als G-Freigabe. 127 tatsächliche lokale GL-Bilder enthalten 40 echte 128er Kunstansichten und fünf 128er Materialmasken. Geometrie, UVs, Rig, Clips, Alpha und geschützte Identitäts-/Dunkelmaterialien sind erhalten; E/F/V erweitern nur die Farbzuständigkeit vorab auf 14 weisse Flächen. Prüfzahlen belegen den Schutzumfang, keine künstlerische Qualität.

Ein ursprünglicher ImageGen-Malquellenaufruf ohne Eingabebilder, keine bezifferten Bilddienstkosten. Die erneut eingegangene Freigabe für zwei Rückenbilder gehört zum bereits ausgeführten v03-Auftrag: Genehmigung, Bildhashes, Rohresultat und Übernahme erneut geprüft, kein doppelter Aufruf. Der Gegenprüfer liefert nur Methodentext, USD 0.033608; bekannte Grafiksumme USD 2.4894688 ohne unbezifferte Kosten. Ein Qwen-Ideenauftrag scheitert am vorhandenen Tunnel mit WinError 10061, kein Retry oder Dienststart.

Skill 0.64 bleibt unverändert; keine breite Skillverbesserung belegt. Keine neue JAR, native Pose-/Controller-/Clipausführung, Bewegungs-/Weltlicht-/Mipmap-/FPS-Prüfung, Installation, Promotion oder Spielstart. Vorbereitetes zusätzliches Licht-/Bewegungsskript bleibt nach negativem Kunsturteil unausgeführt. Vorheriger F314-Fall und unabhängiger B558-Fall, 1104 aktive Hauptdateien, State, Skill und getrackter Status sind exakt. Das gesamte Grafik- und Animationsziel bleibt aktiv.


## Vorheriger Zwischenstand: Parierstange und unabhängiger Gefiedertest

Schwert-Hilt C ist eine vorläufige lokale Materialvariante: [gehalten vorher/nachher](research/graphics-quality-20261028/sword-grip-readability-v09/sword-hilt-before-after.png), [Glint](research/graphics-quality-20261028/sword-grip-readability-v09/hilt-held-enchanted.png), [native16/32 gegen Originale auf hell/dunkel](research/graphics-quality-20261028/sword-grip-readability-v09/hilt-GUI-contrast-originals-v02.png), [ganze Ausrüstung](research/graphics-quality-20261028/sword-grip-readability-v09/hilt-whole-set.png), [Bericht](research/graphics-quality-20261028/sword-grip-readability-v09/README.md), [editierbares Paket](research/graphics-quality-20261028/sword-grip-readability-v09/UMR-Schwert-Hilt-C-v09.zip), [separate Studien-JAR](research/graphics-quality-20261028/sword-grip-readability-v09/umr-visual-study-sword-hilt-C-v02.jar).36 opake Hilt-Texel geändert; ganze Alpha-Silhouette, Klinge, Türkisakzent, Knauf,106 Definitionen, native107 Quads, UVs und Displayfelder unverändert. Die Farbmaske zeigt den Griff in der Hand weitgehend verdeckt; B mit nur sechs helleren Griffpixeln bewirkt dort wenig. C präzisiert zusätzlich sichtbare Guard-Bevels. Lokale gemeinsame Farb-/Zeichnungsänderung, keine neue Silhouette oder Kunstfreigabe.

90 tatsächliche Vergleichs-GL-Bilder und acht getrennte Maskenbilder,36 Original-Glint-Pässe, zwölf echte128er und je drei echte16er/32er Viewports. Drei vorhandene Körper-/Waffenposen und zwei Gegenrichtungen; kein neuer nativer Itembake-/Pose-/Clip-/Clientlauf. Alle drei nativen32er GUIs stimmen in opakem RGB und Alpha zum Sprite, zwei A-Handkontrollen sind exakt. Originale Vanilla-/Ice-and-Fire-PNGs erneut gegen Client/Archiv geprüft; alte Original-GUI-Renders wiederverwendet. Ganze Framing-Spanne aus tatsächlichen vertices, nähere Handziele aus physischem Sprite-UV. Keine echte Hotbar-/GUI-Scale1-, erste-Person- oder Weltlicht-/FPS-Behauptung.

Die unabhängige0.64-Anwendung am hellen Vogelgefieder fällt negativ aus: lange Felder wirken streifig/rillig. Alle558 Dateien wurden vom Parent vollständig erneut geprüft und der Original-Farbschutzprüfer wieder ausgeführt;176 andere Flächen/Ränder geschützt. Nahansichten und neun kleine Richtungen gesehen. Der Autor dokumentiert87 unbeleuchtete Paare,27 Lichtpaare, technische Alpha-Reparatur, begrenzten Lichtadapter mit JDK-Schliessfehler und historischen Kontakt. Ein einzelner begrenzter Entwurf beweist keine allgemeine Skillwirkung. Vogel J/Timing C und Visor C2 bleiben erhalten, der neue Gefiederentwurf wird nicht übernommen. Skill0.64 bleibt mit42 Quellen/48 Installationsdateien unverändert.

Ein kostenloser lokaler Argumenttest reproduziert, dass der globale npm-CMD-Launcher mehrzeilige Gegenprüfer-Prompts bei Exit0 abschneiden kann. Erste Antwort unbrauchbar; genau ein gezielter Prosa-Retry mit erhaltenem einzeiligem Text lieferte eine auftragsbezogene Textgegenprüfung. Globale Helferdateien unverändert, keine Bilder/Dateien/Werkzeuge. Gemeldet USD0.017676+0.030832=0.048508, bekannte Grafiksumme USD2.4558608 ohne ältere unbezifferte Fehler/Bilddienstkosten. Der Text bestätigt eine bereits aus der Maske gewählte Priorität und ersetzt keine Bildkritik. Einzeilenprosa nicht blind auf mehrzeiligen Code übertragen. Qwen einmal im Kindversuch ohne Antwort wegen Win10061, kein Dienststart; keine neue Bildgenerierung.

Die neue optionale JAR ersetzt genau die Schwert-PNG. Alle19 Klassen, Vogel J/Timing C, Visor C2 und übrigen Ressourcen bleiben bytegleich. Ein gestoppter leerer Vorab-JAR und der überbreite Display-Dictionary-Vergleich bleiben erhalten; alle vier Handkontexte sind exakt, zusätzliche ground/head/fixed-Kontexte werden unverändert mitgeführt. E358, aktive1104 Hauptdateien, State, Skill und getrackter Status bleiben exakt. Kein neuer Java-Build, Installieren, Reload, Commit/Push oder Spielstart. Das gesamte Grafik- und Animationsziel bleibt aktiv.


## Vorheriger Zwischenstand: Regionale Visorzeichnung bei erhaltener Helmoberfläche

C2 ist ein vorläufiger lokaler Materialkandidat: [Vorher/nachher](research/graphics-quality-20261028/helmet-visor-material-v08/helmet-before-after.png), [Glint](research/graphics-quality-20261028/helmet-visor-material-v08/visor-enchanted.png), [echte kleine Gegenansichten](research/graphics-quality-20261028/helmet-visor-material-v08/visor-small-actual128-v02.png), [Paletten-/Zeichnungskontrolle](research/graphics-quality-20261028/helmet-visor-material-v08/visor-palette-drawing-control.png), [Kopf-Slot gegen Originale](research/graphics-quality-20261028/helmet-visor-material-v08/head-original-reference-comparison.png), [vorhandene Posen](research/graphics-quality-20261028/helmet-visor-material-v08/posed-perspective.png), [Bericht](research/graphics-quality-20261028/helmet-visor-material-v08/README.md), [editierbares Paket v02](research/graphics-quality-20261028/helmet-visor-material-v08/UMR-Helm-Visor-C2-v08-v02.zip) und [separate Studien-JAR](research/graphics-quality-20261028/helmet-visor-material-v08/umr-visual-study-visor-C2.jar). Vier dunkle Aussparungen und ein zusammenhängender Metallknick auf der Vorderplatte; die übrige Helmzeichnung bleibt erhalten. Kleiner lokaler Gewinn, keine ganze künstlerische Freigabe.

95 opake Vorderflächentexel und 54 RGB-Werte privater transparenter Ränder verändert, Alpha exakt. Alle anderen 341 Flächen/Ränder, Steve, Kopfabdeckung, 3D-Lagen, Form, UVs, Rig und Clip bleiben exakt. B ist nur eine Schlitzkontrolle; D quantisiert die alte Zeichnung auf die acht tatsächlich von C2 verwendeten lokalen Farben. Der globale alte Farbvorrat allein hatte keine örtlich unveränderte Palette bewiesen.

142 neue GL-Bilder enthalten 34 Original-Glint-Pässe und 28 tatsächliche 128er-Viewports. Fünf A-Kontrollen sind RGBA-exakt zur letzten Serie. Fünf vorhandene Ausrüstungsposen geprüft, keine neue Pose-/Clipausführung. Der neue Kopfvergleich verwendet denselben Steve und gespeicherte originale HEAD-Daten von Feuer-Drachenstahl/Netherit, mit erneut archiv-/clientgeprüften Originaltexturen und gehashten Bake-Belegen. Keine neue Original-Java-Factory-, ArmorLayer-, Client-/Weltlicht- oder FPS-Ausführung.

Die Kunst verwendete Anleitung 0.63. Danach präzisiert 0.64 ausschliesslich die regionale Palettenkontrolle; zwei Dateien verändert, 40 andere Quellen und sechs Caches exakt, formaler Skillvalidator bestanden. Unabhängige realistische Anwendung von 0.64 steht aus. Der erste langsame Prüfversuch und der vom Originalschutzprüfer abgelehnte opake Randexport bleiben erhalten; keine technische Reparatur als Kunstgewinn gezählt. Das erste Paket mit nicht benötigten fremden Referenzvertexdaten ist von der Übergabe ausgeschlossen, die finale v02 enthält nur eigene Assets, erlaubte Vergleichsbilder und Herkunftsmetadaten.

Keine neue Bildgenerierung/Bildübertragung oder Gegenprüfer-Anfrage. Qwen einmal wegen verweigerter privater Verbindung ohne Antwort, kein Dienststart. Die alternative JAR ändert genau die Rüstungs-PNG; alle 19 Klassen, Vogel J/Timing C, Waffe, Icons und übrigen Ressourcen bleiben bytegleich. N849, aktive 1104 Hauptdateien, State und getrackter Status bleiben exakt. Kein Installieren, Reload oder Spielstart. Das umfassende Grafik- und Animationsziel bleibt aktiv.


## Vorheriger Zwischenstand: Gemeinsame Grafikansicht und verworfener Helmversuch

Die bisherigen Arbeitsquellen bleiben unverändert: Vogel J mit Timing C, Rüstung C auf Steve und Schwert B. Neu sind [gemeinsame Vorderbewegung](research/graphics-quality-20261028/set-coherence-review-v07/set-motion-v02-perspective.png), [Rückenbewegung](research/graphics-quality-20261028/set-coherence-review-v07/set-motion-v02-rear-perspective.png), [ganze Ansichten](research/graphics-quality-20261028/set-coherence-review-v07/current-set-whole.png), [echte kleine Viewports](research/graphics-quality-20261028/set-coherence-review-v07/current-set-small.png), [Roh-Icons](research/graphics-quality-20261028/set-coherence-review-v07/current-set-inventory-PNG.png), [Bericht](research/graphics-quality-20261028/set-coherence-review-v07/README.md) und ein [editierbares Paket](research/graphics-quality-20261028/set-coherence-review-v07/UMR-Grafikset-Pruefung-v07.zip). Künstliche Aufstellung mit gemeinsamen Modelleinhheiten; keine Spielwelt- oder äussere Entity-Skalierungsbehauptung.

296 gültige neue Eltern-GL-Bilder enthalten 144 tatsächliche Original-Glint-Pässe und je sechs echte 128er/256er-Viewports. Zwei APNGs mit je 65 Bildern/3250 ms sind vollständig RGBA-/zeitgeprüft. Vorhandene native Posen werden wiedergegeben, keine neue Poseausführung. Der volle Vogel-Trace enthält Übergang, Stossende und Rückkehr zur Ruhe; danach bleibt die letzte Ruhepose für die gemeinsame Präsentation stehen. Vier erste Bewegungsbilder sind exakt zu den statischen Kontrollen.

Zwei Ausführungsfehler bleiben ausdrücklich ausgeschlossen und erhalten: 36 Bilder mit falscher Sprite-/Atlas-UV-Bindung und 260 Bilder mit bei Trace-Tick 24 zu früh eingefrorenem Vogel. Die alte O-Schwertstudie war korrekt; ihr Atlasausschnitt entspricht der aktuellen 32er PNG exakt. Die korrigierte Vorschau ist pixelgleich zur alten Kontrolle. Clipdauer und Koordinatoruhr wurden in der finalen Bewegung getrennt gebunden.

Ein unabhängiger Gestalter nutzte Skill 0.63 für einen eigenen Helm-Farbentwurf. Klarere Visorschlitze stehen flacheren, schematischen Wangen-/Kronen-/Nackenflächen gegenüber; der Kandidat wird verworfen. 60 korrigierte Gegenansichten, Palettenkontrolle und erneut ausgeführter Original-Farbschutzprüfer erhalten 252 geschützte Flächen/Ränder sowie Steve, Form, UVs, Rig, Clip und Alpha. Obligatorische Historie verhindert globale Blindheit. Das Kindmanifest prüft 317 Mitglieder, lässt aber ein verschachteltes Eingangsmanifest aus; diese eine Datei wurde separat exakt gebunden. Keine allgemeine Skill- oder Kunstverbesserung behauptet, Anleitung unverändert.

Ein frischer Bildquellenaufruf für den Helm hatte null Eingabebilder, keine Kostenmetadaten. Die gesonderte Zwei-Vogelbild-Freigabe war bereits in der früheren Studie ausgeführt und wurde nicht doppelt verwendet. Qwen einmal wegen verweigerter privater Verbindung ohne Antwort. Der Gegenprüfer einmal nur für anonymisierten Methodentext, USD 0.044908; generische und kodierungsbeschädigte Antwort, keine neue Zeichenentscheidung übernommen. Bekannte Gegenprüfer-Grafiksumme USD 2.4073528 ohne ältere unbezifferte Fehler/Bilddienstkosten. Kein Neustart, Reload, Installieren, neuer Java-Build oder Promotion. Vorherige V563, aktive 1104 Hauptdateien, State und Skill48 bleiben exakt. Das umfassende Grafik- und Animationsziel bleibt aktiv.


## Vorheriger Zwischenstand: Schnabelstoss mit zeitlicher Gewichtung

**Vorläufiger Timingkandidat C bei unveränderter Textur J.** [A/C-Bewegungsvergleich 40 Hz](research/graphics-quality-20261028/bird-thrust-phrasing-v06/thrust-A-C-40Hz.png), [20-Hz-Abtastdiagnose](research/graphics-quality-20261028/bird-thrust-phrasing-v06/thrust-A-C-20Hz.png), [A/B/C-Kontakte](research/graphics-quality-20261028/bird-thrust-phrasing-v06/A-B-C-thrust-contact.png), [kleine Aktionsansichten](research/graphics-quality-20261028/bird-thrust-phrasing-v06/A-B-C-small-action.png), [Roh-/Bodenkorrektur](research/graphics-quality-20261028/bird-thrust-phrasing-v06/C-handoff-floor-witness.png), [Bericht](research/graphics-quality-20261028/bird-thrust-phrasing-v06/README.md), [editierbares Paket](research/graphics-quality-20261028/bird-thrust-phrasing-v06/UMR-Vogel-Stoss-Timing-C-v06.zip), [separate Studien-JAR](research/graphics-quality-20261028/bird-thrust-phrasing-v06/umr-visual-study-bird-thrust-C.jar). C verkürzt den vorhandenen Vorwärts-/Abwärtsstoss zwischen rückwärtigem Extrem und Spitzenreichweite von rund 0.233 auf 0.16 Sekunden, bei etwas längerer Vorbereitung. B mit 0.12 Sekunden bleibt Kontrollversuch. Gleicher Weg, gleiche maximale native Reichweite und 1.2 Sekunden Gesamtdauer. Nicht blinde lokale Auswahl; Nutzer- und ganze Bewegungsfreigabe offen.

Alle 17 linearen Tracks behalten ihre ursprünglichen Vektoren und Blockbench-UUIDs. Die drei bestehenden Kurvenformate werden mit demselben monotonen Zeitplan retimiert, jeweils unter Erhalt ihrer eigenen Export-Vorzeichen. Andere sechs Clips semantisch exakt, Textur J, Geometrie, UVs, Rig und Policy unverändert. Tatsächlich ausgeführte quellzeitgleiche Posen haben in beiden Varianten exakt null Bone-/Vertex-Abweichung. Im isolierten Stoss stehen alle Fussvertices exakt. Schneller ist kein künstlerischer Qualitätsscore.

Zehn erfolgreiche echte Kernabläufe liefern 3058 Posen, einschliesslich Schlüsselzeiten, Wiederholung, Treffer/Tod und Fortbewegung. Der aktuelle JAR-Koordinator und tatsächlich gepinnte GeckoLib 4.8.4 werden ausgeführt, mit kontrolliertem Actor/Takt. Der Support-Helfer ist ausdrücklich der gesicherte benannte SDK-Quellgegenpart: Das ausgelieferte Forge-umbenannte Support-Binary scheiterte im benannten SDK und wird nicht als erfolgreich ausgeführt behauptet. Falscher alter Buildhash-Vergleich, Namenskonflikt und Korrekturen bleiben erhalten. Kein Entity-/Welt-/Clientlauf und keine manuellen Bone-Resets pro Bild.

345 neue tatsächliche GL-Bilder enthalten zwölf echte 128er-Viewports. Die neutrale erste Seitenansicht ist RGBA-exakt zur vorherigen J-Ansicht. Sieben APNGs sind vollständig auf RGBA und Dauer rückgelesen. Der A/C-Vergleich enthält 101 Quellbilder bei 40 Hz beziehungsweise 51 bei 20 Hz, jeweils 3100 ms samt 600 ms Endpause. 20 Hz ist eine Abtastdiagnose, keine Spiel-FPS-Messung. Im Laufübergang bleiben ein rohes Minimum −0.018833 und die vorhandene Zeichenanhebung +0.018933 Modelleinhheiten separat dokumentiert; keine Welt-Fussfixierung oder kontinuierliche Kollisionsfreiheit behauptet.

Die alternative Studien-JAR ändert genau die Vogel-Animationsressource. Alle 19 Klassen, Geometrie, J-Textur, aktuelle Rüstung und Schwert bleiben bytegleich. Kein neuer Java-Build, keine Installation, Promotion oder Spielstart. Skill 0.63 wurde vorab mit 42 Quellen gesichert und bleibt mit allen 48 Installationsdateien exakt. Keine neue unabhängige Generalisierung, Editorimport oder allgemeine Kunstfreigabe.

Der Gegenprüfer prüfte einmal anonymisierten Methodentext ohne Bilder, USD 0.029608; bekannte Grafiksumme USD 2.3624448 ohne ältere unbezifferte Ausgabeprobleme und hier nicht gemeldete frühere Bildgenerierungskosten. Ein lokaler fehlender Prompt scheiterte vor einer Anbieteranfrage und zählt nicht als erfolgreiche Cloud-Ausführung. Qwens privater Textentwurf wurde verweigert; keine Antwort übernommen, kein Dienst gestartet. T595, alle 1’104 aktiven Hauptdateien und State bleiben exakt. Das umfassende Grafik- und Animationsziel bleibt aktiv; Gefiederhierarchie, weitere Bewegungsabsichten, Ausrüstungs-/Waffenkohärenz und echte Client-/Terrain-/Performance-Prüfung bleiben offen.


## Vorheriger Zwischenstand: Flügelflächen und gerichtete Federzeichnung

**Vorläufiger Materialkandidat J.** [G/J-Vergleich](research/graphics-quality-20261028/bird-mantle-junction-v05/G-J-final-comparison.png), [sechs ganze Modellrichtungen](research/graphics-quality-20261028/bird-mantle-junction-v05/J-whole-counterviews.png), [kleine Gegenansichten](research/graphics-quality-20261028/bird-mantle-junction-v05/G-J-small-counterviews.png), [Bewegungsvergleich auf gespeicherten Posen](research/graphics-quality-20261028/bird-mantle-junction-v05/bird-G-J-motion.png), [Bericht](research/graphics-quality-20261028/bird-mantle-junction-v05/README.md), [editierbares Paket](research/graphics-quality-20261028/bird-mantle-junction-v05/UMR-Vogel-Fluegel-J-v05.zip), [separate Studien-JAR](research/graphics-quality-20261028/bird-mantle-junction-v05/umr-visual-study-bird-wings-J.jar), [Anleitungskandidat 0.63](research/graphics-quality-20261028/bird-mantle-junction-v05/skill-change/after/SKILL.md). Die grossen Hakenmarken der Flügel sind durch längliche Gruppen ersetzt. Dichte Zeichnung, blatt-/plattenartiger Rücken, Materialübergänge und ganze Bewegungswirkung bleiben offen. Keine Nutzer- oder Gesamtfreigabe.

186 native Flächen wurden mit eindeutigen Diagnosefarben gebunden. H bearbeitete sichtbare Endflächen, traf aber die dominanten Haken auf den breiten Aussenflächen nicht. Direkte Musterpixel-Proben korrigierten die Eingrenzung. I richtete den alten Quellausschnitt entlang echter Flügelkanten aus, erzeugte aber einen ovalen Fleck. J verwendet eine neue eigene längliche Flügelzeichnung bei derselben achtfarbigen Palette. Ein eingebauter Bildgenerator-Aufruf ohne Eingabebilder; rohe Quelle 1536 × 1024, kein natives 18 × 12 Raster oder tatsächlicher Modell-Render. 8 × 8 Quellabtastungen pro Zieltexel; bei 32 × 32 wechseln 14 von 216 Quellrasterzellen die Palettenfarbe. J ändert 541 RGB-Positionen auf vier Flügelflächen. 182 andere Flächen samt Rand, Gs Rücken, Schwungfedern, ganze Alphaebene, Geometrie, UVs, Rig und sieben Clips bleiben exakt.

240 neue tatsächliche GL-Bilder enthalten 19 tatsächliche 128er-Viewports. Ein begrenzter Lichtvergleich übernimmt exakt das bereits kalibrierte eigene zweiseitige Orientierungslicht. 111 gespeicherte supportkorrigierte Controller-Posen mit 20 Hz werden für J dargestellt, G-Bilder unverändert wiederverwendet und sieben Flächen-ID-Bilder geprüft. Beide APNGs sind vollständig als 109 kodierte Bilder mit 6100 ms Dauer inklusive 600 ms Endpause rückgelesen. Keine neue Körperanimation, native Controllerausführung, volle Entity-/Weltlicht- oder FPS-Prüfung.

Die separate Studien-JAR ändert genau die Vogel-PNG; alle 19 Klassen, Geometrie, Animation, aktuelle Rüstung und Schwert bleiben bytegleich. Kein neuer Java-Build, keine Installation, Promotion oder Spiel-/Serveraktion. Kunst und Tests nutzten die vorher gesicherten 42 Quellen von Skill 0.62. Kandidat 0.63 ergänzt danach drei Dateien um Versionszeile, direkte Musterpixel-Zuordnung und Trennung physischer Projektionsfläche von normalisierter UV-Fläche; 39 andere Quellen und sechs alte Caches exakt, Schema gültig. Neue unabhängige Anwendung und allgemeine künstlerische Verbesserung sind nicht belegt. Frühere lokale Vanilla-/Hippogryph-Referenzen bleiben in der unveränderten Vorgängerstudie gebunden; keine frischen Originalmod-/Vanilla-Render in dieser Studie.

Der Gegenprüfer prüfte einmal nur anonymisierten Methodentext ohne Bilder, USD 0.028324; bekannte Grafiksumme USD 2.3328368 ohne hier nicht gemeldete Bildgenerierungskosten und einen älteren unbezifferten Ausgabefehler. Seine Vermutung eines Spiegelungsfehlers aus gleich signierten normalisierten Determinanten wurde anhand tatsächlicher Eckpaare korrigiert. Die Determinante 0.15764 enthält die Flächennormalisierung; die physische Projektionsfläche liegt bei rund 0.9972 der Endfläche. Randspiegelung betrifft rund 46.5 Prozent der Endflächen-Abtastungen und bleibt ein künstlerisches Risiko. Der zuletzt verweigerte private Qwen-Zugriff wurde nicht erneut versucht; kein Dienst gestartet. R441, Q874, alle 1’104 aktiven Hauptdateien und State bleiben exakt. Das umfassende Grafik- und Animationsziel bleibt aktiv; weitere Gefiederhierarchie, ganze Bewegungswirkung und Zusammenhang mit Rüstung/Waffe sind offen.


## Vorheriger Zwischenstand: native Federgruppen und flächige Übertragung

**Vorläufiger Materialkandidat G.** [C/G-Vergleich](research/graphics-quality-20261028/bird-native-feather-v04/C-G-final-comparison.png), [Quell-/Übertragungskontrolle](research/graphics-quality-20261028/bird-native-feather-v04/C-F-G-comparison.png), [kontrolliertes Orientierungslicht](research/graphics-quality-20261028/bird-native-feather-v04/C-G-controlled-light.png), [Bewegungsvergleich auf gespeicherten Posen](research/graphics-quality-20261028/bird-native-feather-v04/bird-C-G-motion.png), [Bericht](research/graphics-quality-20261028/bird-native-feather-v04/README.md), [editierbares Paket](research/graphics-quality-20261028/bird-native-feather-v04/UMR-Vogel-Federzeichnung-G-v04.zip), [separate Studien-JAR](research/graphics-quality-20261028/bird-native-feather-v04/umr-visual-study-bird-feathers-G.jar), [verwendeter Skill 0.62](research/graphics-quality-20261028/bird-native-feather-v04/inputs/skill/SKILL.md). G wirkt lokal zusammenhängender als der verworfene dichte Versuch E. Blatt-/Plattenwirkung und der Übergang zu ruhigeren Nachbarflächen bleiben offen. Keine Nutzer- oder Gesamtfreigabe.

Zwei neue eigene flache Malquellen wurden ohne Eingabebilder erzeugt, tatsächlich 1196 × 1315 und opak. Die angeforderte native 20 × 22 Rastergrösse und ein Detailverzicht wurden nicht vollständig eingehalten. F nimmt Quellzentren; G reduziert dieselbe F-Quelle flächig mit BOX im kodierten RGB und danach in exakt dieselbe achtfarbige Palette. Das Modell bleibt nearest-gefiltert. G ändert 378 RGB-Positionen auf genau einer Rückenfläche. Zwei verdeckte Zielzentren, 185 andere Flächen samt Rand, Alpha, Geometrie, UVs, Rig und sieben vorhandene Bodenclips bleiben exakt.

211 neue tatsächliche GL-Bilder enthalten 17 tatsächliche 128er-Viewports. Das eigene zweiseitige Orientierungslicht ist an drei weissen Achsenflächen kalibriert und bleibt eine begrenzte Diagnose. Für die Bewegung werden 111 bereits vorhandene supportkorrigierte Controller-Posen mit 20 Hz gewählt, C-Bilder exakt wiederverwendet und G mit sieben Masken geprüft. Beide APNGs sind vollständig mit 6100 ms inklusive 600 ms Endpause rückgelesen. Keine neue Körperanimation, native Controllerausführung, volle Entity-/Weltlicht- oder FPS-Prüfung.

Die Studien-JAR ändert ausschliesslich die Vogel-PNG; alle 19 Klassen, Geometrie, Animation, aktuelle Rüstung und Schwert bleiben bytegleich. Kein neuer Java-Build, keine Installation, Promotion oder Spiel-/Serveraktion. Skill 0.62 wurde vor der Kunst mit 42 Quellen gesichert und blieb unverändert; die neue unabhängige Anwendung oder allgemeine künstlerische Verbesserung ist dadurch nicht belegt. Lokale Vanilla-/Hippogryph-Referenzen bleiben mit ihren unterschiedlichen CPU-/Rekonstruktionsnachweisen gebunden; keine fremden Pixel übernommen.

Der Gegenprüfer prüfte einmal nur den anonymisierten Methodentext, ohne Bilder: USD 0.027672, bekannte Grafiksumme USD 2.3045128 ohne hier nicht gemeldete Bildgenerierungskosten und einen älteren unbezifferten Ausgabefehler. Qwens vorhandene private Schnittstelle verweigerte die Verbindung; keine Antwort übernommen und kein Dienst gestartet. Qs 874 geschützte Studiendateien, alle 1’104 aktiven Hauptdateien, State und die aktuelle Skillinstallation sind exakt erhalten. Das umfassende Grafik- und Animationsziel bleibt aktiv. Nächster Materialschritt: den ganzen anatomischen Mantel mit den angrenzenden gefalteten Flügeln verbinden, statt dieselbe Rückfläche weiter zu verdichten.


## Vorheriger Zwischenstand: Vogelrücken und betroffene Kleinansichten

**Vorläufige Fassung C: verbundene helle Federgruppen statt der alten hohlen U-Balken.** [A/C-Nahvergleich](research/graphics-quality-20261028/bird-whole-surface-v03/back-A-C-comparison.png), [ganzes Modell](research/graphics-quality-20261028/bird-whole-surface-v03/whole-current-C.png), [tatsächlich betroffene kleine Rückansichten](research/graphics-quality-20261028/bird-whole-surface-v03/palette-small-rear-comparison.png), [gespeicherte Controller-Posen A/C](research/graphics-quality-20261028/bird-whole-surface-v03/bird-A-C-supported-rear.png), [Bericht](research/graphics-quality-20261028/bird-whole-surface-v03/README.md), [editierbares Paket](research/graphics-quality-20261028/bird-whole-surface-v03/UMR-Vogel-Ruecken-C-v03.zip), [separate Studien-JAR](research/graphics-quality-20261028/bird-whole-surface-v03/umr-visual-study-bird-back-C.jar), [Anleitungskandidat 0.62](research/graphics-quality-20261028/bird-whole-surface-v03/skill-change/after/SKILL.md). Root bevorzugt C lokal, die langen lappenartigen Gruppen bleiben schematisch. Kein allgemeiner oder nutzerseitiger Qualitätsbeleg.

Eine neue eigene Malquelle wurde nach tatsächlicher ausdrücklicher Zustimmung zu den zwei vorhandenen Ansichten und dem Auftrag mit Imagegen erstellt; die vorherige automatische Ablehnung führte noch keinen externen Aufruf aus. Die Übertragung bindet vier Rückflächen mit 656 Texeln über echte native UVs und Rasterpixelzentren. 510 sichtbare Zentren werden abgetastet, 146 verdeckte/nicht geeignet erfasste Zentren bleiben erhalten. Der ursprüngliche Atlas wird vor dem Edit vollständig RGBA-exakt zurückgespielt. B benutzt vier alte Farben, C acht erklärte Farben, D direkte Quell-RGB. C ändert 165 RGB-Positionen auf vier Flächen; 182 andere Flächen samt Rand, ganze Alphaebene, Geometrie, UVs, Rig, weisse Brust, Augen und sieben Clips bleiben exakt. B ändert nur drei erlaubte Flächen, was gültig ist; fehlerhafte Zähl-/Maskenplanprüfungen bleiben dokumentiert.

558 neue tatsächliche GL-Bilder und 15 tatsächliche 128er-Viewports liegen vor. Die unveränderte kleine Vorderansicht sieht den neuen Rücken nicht; neue passende Rück-/Schrägansichten mit Ownership-Kontrollen prüfen die betroffene Fläche. 221 gespeicherte tatsächliche Controller-Posen mit erhaltener Supportkorrektur werden in 442 A/C-Bildern von hinten dargestellt, plus sieben Masken. Drei APNGs sind vollständig als 215 kodierte Bilder mit 6100 ms Dauer rückgelesen, nominal 40-Hz-Quellsampling und 600 ms Endpause. Keine neue Körperanimation, native Controllerausführung, komplette Entity-/Welt-Lichtpipeline oder FPS-Prüfung.

Die alternative Studien-JAR ändert genau die Vogel-PNG; alle 19 Klassen, Geometrie, Animation, aktuelle Rüstung und Schwert bleiben bytegleich. Kein neuer Java-Build, keine Installation, Promotion oder Spiel-/Serveraktion. Kunst/Tests verwenden Skill 0.61; Kandidat 0.62 ergänzt danach in zwei Dateien ausschliesslich Versionszeile und den Hinweis auf tatsächliche Ziel-Sichtbarkeit bei kleinen Ansichten. 40 andere Quellen und sechs alte Caches exakt, Schema gültig, neue unabhängige Anwendung und allgemeine künstlerische Wirkung nicht bewiesen.

Der Gegenprüfer prüfte nur einen anonymisierten Methodentext, sah keine Vogelbilder und gab keine visuelle C-Freigabe. Ein Aufruf meldete USD 0.024204, bekannte Grafiksumme USD 2.2768408 plus älterer unbezifferter Ausgabefehler und ohne hier nicht gemeldete Bildgenerierungskosten. Qwens bestehende private Schnittstelle verweigerte die Verbindung; kein neuer Dienst oder Tunnel gestartet. Alle 1’104 aktiven Hauptdateien, State und früheren geschützten Studien bleiben exakt. Das ganze Grafikziel bleibt aktiv. Nächster Materialschritt: native Federgruppen neu zeichnen statt dieselbe noch schematische Quelle weiter über Paletten zu optimieren.


## Vorheriger Zwischenstand: Schwertzeichnung im ganzen Set

**Vorläufige Fassung B: zusammenhängendere innere Stahlzeichnung bei gleicher Minecraft-Silhouette.** [Vorher/nachher](research/graphics-quality-20261028/sword-set-coherence-v02/material-before-after.png), [echte GUI16/GUI32 mit Originalreferenzen](research/graphics-quality-20261028/sword-set-coherence-v02/native-icons-source-comparison.png), [vorhandene Posenfolge mit Glint](research/graphics-quality-20261028/sword-set-coherence-v02/sword-B-perspective-glint.png), [animierter Vergleich](research/graphics-quality-20261028/sword-set-coherence-v02/sword-A-B-perspective-glint.png), [Bericht](research/graphics-quality-20261028/sword-set-coherence-v02/README.md), [editierbares Gesamtpaket](research/graphics-quality-20261028/sword-set-coherence-v02/UMR-Sturmstahl-Schwertzeichnung-B-v02.zip), [Ressourcenpaket](research/graphics-quality-20261028/sword-set-coherence-v02/Sturmstahl-Stahlzeichnung-B-Java-1.20.1.zip), [separate Studien-JAR](research/graphics-quality-20261028/sword-set-coherence-v02/umr-visual-study-sword-material-B.jar). Root und der Gegenprüfer bevorzugen B lokal in der Hand; GUI32 unterscheidet sich wenig und A kann bei GUI16 knackiger wirken. Dunkle stufige Kontur und teilweise verschwindendes Heft bleiben offen.

34 RGB-Positionen ändern sich innerhalb von 47 explizit zugewiesenen inneren Klingentexeln. Vollständige originale Alphaebene, Umriss, Griff, Heft, Knauf, Türkis, aktuelle Rüstung und Anzeigen bleiben exakt. Eine neue eigene Imagegen-Edit-Quelle mit vollständigem Auftrag ist gesichert; die rohe 1254×1254-Ausgabe mit teilweise transparenten Pixeln wurde nicht als natives Raster übernommen. Vier tatsächliche native Itemvarianten, 33 erfolgreiche CPU-Ausgaben und alle acht A/B-XYZUV-/Normalenstreams bytegleich. 106 generierte Elemente/107 Quads unverändert. Referenz-PNGs gegen gepinnte Primärdateien geprüft; explizite Parent-Auflösung übernommen, keine vollständige ModelBakery.

188 neue tatsächliche GL-Bilder, davon 144 mit ursprünglichen Glint-Programmen auf eigener unbeleuchteter Basis. Je vier echte 16er- und 32er-Viewports. 20 alte A-Posenbilder RGBA-exakt wiederholt; alle 20 A/B-Paare bewahren sämtliche Pixel ausserhalb tatsächlicher Schwertmasken. Beide Blattseiten verwenden denselben Sprite und dürfen deshalb ihre Farbe ändern. Vier APNGs mit je 65 vollständig rückgelesenen Bildern à 50 ms spielen einmal 3,25 Sekunden. Keine neue Körperanimation, Rüstungspose, First-Person-Kamera, vollständige Welt-/Lichtpipeline oder FPS-Prüfung.

Ressourcenpaket und Studien-JAR ändern jeweils nur die Schwert-PNG; alle 19 Klassen, Rüstung und übrigen Ressourcen bleiben bytegleich. Der strenge Packprüfer bestand auf der eigenen Ansicht plus tatsächlicher lokaler Vanilla-Rückfalltextur; diese fremde PNG ist nicht im Paket. Drei fehlerhafte lokale Prüfannahmen und ihre korrigierten Nachweise bleiben erhalten: Grossbuchstaben als Ressourcenkennung, vermeintlich unveränderte hintere Schwertpixel und Vergleich ganzer Anzeigenblöcke statt der vier angefragten Handanzeigen. Kein intaktes Modell wurde umgeschrieben.

Skill 0.61 bleibt in 42 Quellen und sechs alten Caches exakt; kein neuer allgemeiner oder ursächlicher Qualitätsbeleg. Ein Gegenprüfer-Aufruf meldete USD 0.043324, bekannte Grafiksumme USD 2.2526368 plus älterer unbezifferter Ausgabefehler und ohne hier nicht gemeldete Imagegen-Kosten. Ein vollständiger Qwen-Legendenentwurf wurde selbst geprüft. Alle 1’104 aktiven Hauptdateien, State und früheren geschützten Studien bleiben exakt. Keine Installation, Promotion oder Spiel-/Serveraktion. Das umfassende Grafikziel bleibt aktiv.


## Vorheriger Zwischenstand: Beinschienen und unabhängiger Skill-Test

**Vorläufige Texturfassung C: schmalerer Längsreflex auf den Schienbeinen, kleiner lokaler Gewinn.** [Ganzes Set](research/graphics-quality-20261028/armor-greave-forward-v061/whole-set-C.png), [A/B/C](research/graphics-quality-20261028/armor-greave-forward-v061/shin-drawing-comparison.png), [Distanz/Hocke](research/graphics-quality-20261028/armor-greave-forward-v061/whole-and-small-comparison.png), [passende Original-Beinteile](research/graphics-quality-20261028/armor-greave-forward-v061/lower-slot-original-comparison.png), [Posenfolge mit Glint](research/graphics-quality-20261028/armor-greave-forward-v061/greaves-A-C-perspective-both.png), [Bericht](research/graphics-quality-20261028/armor-greave-forward-v061/README.md), [editierbare Quellen](research/graphics-quality-20261028/armor-greave-forward-v061/UMR-Sturmstahl-Beinschienen-C-v061.zip), [separate Test-JAR](research/graphics-quality-20261028/armor-greave-forward-v061/umr-visual-study-greaves-C.jar). Die Wirkung bei echten 128 Pixeln bleibt gering; die Zeichnung ist weiterhin schematisch.

Der unabhängige Autor verwendete den unveränderten Skill 0.61 an einem neuen Rüstungsteil ohne gewünschte Lösung. B wurde lokal verworfen, der Gegenprüfer bevorzugte A knapp. Das belegt keinen allgemeinen oder ursächlichen künstlerischen Skill-Fortschritt. Alle 532 Autor-Dateien und 81 bereitgestellten Eingaben sind exakt gesichert; ein zusätzlich erzeugter Python-Cache verletzt vollständige Schreibfreiheit des Eingabebaums. Die installierten 42 Skill-Quellen und sechs alten Caches bleiben unverändert. Root wertete nach Kenntnis des Autorberichts aus, nicht blind. C ist eine anschliessende angeleitete Revision und wurde nicht vom Gegenprüfer gesehen.

C ändert 196 RGB-Positionen auf zwei 8×13-Vorderflächen. Ganze Alphaebene, Geometrie, UVs, Rig, Clips, Units/Slots und 340 andere Flächen samt Rand bleiben exakt. Alle 208 Zielpositionen einschliesslich 80 zuvor verdeckter wurden angesprochen; deren Erhalt wird für C nicht behauptet. Die neue 984×1599-Malquelle enthält interne Verläufe in allen 104 Zellen und wurde daher explizit über Zellzentren und die bestehende 44er-Palette auf 8×13 erworben. Zwei eingebaute Imagegen-Edits insgesamt, kein CLI/API-Key-Fallback.

614 neue tatsächliche GL-Bilder, davon 228 Fälle mit Original-Rüstungsshader einschliesslich Kontrollen und 130 mit Original-Glint; 36 Viewports tatsächlich 128 Pixel. Acht APNGs vollständig in RGBA/Zeit rückgelesen. Die 65 vorhandenen Teilposen und echten nativen Daten werden bei exakten Geometrie-/UV-/Unitdaten wiederverwendet, keine neue native Posen- oder Spielausführung. Der neue Vergleich verwendet tatsächlich LEGS+FEET von Feuerstahl und Netherit, mit originalen gebundenen Atlanten, aktuellem Steve und gleicher unbeleuchteter Kamera. Kein ursprünglicher Java-Neulauf, keine gemeinsame Live-Licht-/Glint-Pipeline oder Spieler-/Welt-/FPS-Freigabe.

Die separate Studien-JAR ändert genau ein PNG; alle 19 Klassen, Geometrie und übrigen Mitglieder sind bytegleich. Kein neuer Build, keine Installation oder Spiel-/Serveraktion. Ein Gegenprüfer-Aufruf meldete USD 0.065212, bekannte Grafiksumme USD 2.2093128 plus älterer unbezifferter Ausgabefehler und ohne hier nicht gemeldete Imagegen-Kosten. Ein vollständiger Qwen-Textentwurf wurde selbst geprüft. Alle 1’104 aktiven Hauptdateien, State und früheren geschützten Studien bleiben exakt. Das gesamte Grafikziel bleibt aktiv.


## Vorheriger Zwischenstand: Rückenlagen mit passender Metallzeichnung

**Vorläufige Arbeitsfassung E: zwei echte überlappende Rückenplatten und flächenbezogene Bemalung.** [Vorher/nachher](research/graphics-quality-20261028/armor-back-construction-v15/back-before-after.png), [ganzes Set](research/graphics-quality-20261028/armor-back-construction-v15/whole-set-E.png), [weitere Richtungen](research/graphics-quality-20261028/armor-back-construction-v15/other-directions-E.png), [Posenfolge mit Glint](research/graphics-quality-20261028/armor-back-construction-v15/before-after-E-back-both.png), [Bericht](research/graphics-quality-20261028/armor-back-construction-v15/README.md), [editierbare Quellen](research/graphics-quality-20261028/armor-back-construction-v15/UMR-Sturmstahl-Rueckenlagen-E-v15.zip), [separate Test-JAR](research/graphics-quality-20261028/armor-back-construction-v15/umr-visual-study-back-layers-E.jar). Die obere Platte überlappt eine schmalere, um 6 Grad geneigte untere Lamelle. Root bevorzugt die gekoppelte Fassung lokal; gerade Flächen und geringe Wirkung bei echten 128 Pixeln bleiben offen.

Der Gegenprüfer bevorzugte die alte durchgehende Platte A gegenüber B mit neuer Form und alter Zeichnung. C trennt UV-Besitz und reproduziert B auf der Malansicht RGBA-exakt. D projiziert eine neue eigene Imagegen-Malquelle direkt, deren helle Lippe unter die tatsächliche Kante rutscht. E verwendet dieselbe Quelle und Palette mit erklärten Quellrechtecken auf den realen Flächen. D/E wurden nicht nochmals vom Gegenprüfer beurteilt. Eine korrekte Identitätsprojektion beweist nicht die Kantenlage des generierten Edits.

57 Quader einschliesslich sechs Steve-Kontextteilen, davon 51 Ausrüstungsteile/306 Quads/612 Dreiecke. Alle 55 übrigen Teile und alle Schwertbahnen bleiben erhalten. Die UV-Neubelegung belegt 628 bisher freie Positionen samt Alpha; E bemalt danach 286 Kerntexel auf zwei Flächen, während 340 andere Inseln samt Rand und 32 verdeckte Zentren exakt bleiben. Gegen den alten A-Atlas sind es 807 unterschiedliche RGBA-Positionen, darunter 628 neue Alpha-Belegungen. Eine ganze unveränderte Alphaebene gegen A wird ausdrücklich nicht behauptet.

Zwei neue native Datensätze mit 132 tatsächlichen Zuständen, 894 gültige GL-Bilder plus sechs ausgeschlossene Bilder eines fehlgeschlagenen lokalen Quelllaufs liegen vor. 244 gültige Fälle führen den Original-Rüstungsshader inklusive Kontrollen aus, 260 die Original-Glint-Programme; 48 Viewports haben tatsächlich 128 Pixel. Die acht finalen E-APNGs wurden vollständig in RGBA und Zeit rückgelesen. Es bleibt die vorhandene 3,2-Sekunden-Teilposenfolge, keine neue Spielanimation. E verwendet den echten C-Capture bei gleicher Geometrie/UV/Units/Posen. Der passende Brust-Slot-Vergleich nutzt gebundene Originalreferenzen von Vanilla-Netherit und Ice-and-Fire-Feuerstahl; keine ursprüngliche Java-Neuausführung, Spieler-/Welt-/FPS- oder Rangfreigabe.

Die Test-JAR ändert nur Geometrie und Atlas; alle 19 Klassen und übrigen Mitglieder bleiben bytegleich. Kein Build neuer Java-Klassen, keine Installation oder Spiel-/Serveraktion. Kunst mit Skill 0.60; Kandidat 0.61 präzisiert danach in zwei Dateien die generierte Kantenlage gegenüber korrekter UV-Zuordnung, andere 40 Quellen und sechs Caches exakt, Schema gültig. Ein unabhängiger Autorentest an den Schienbeinflächen ist separat gesichert und noch durch Root auszuwerten. Kein Gewichtslernen oder bewiesener allgemeiner Qualitätsgewinn.

Ein Gegenprüfer-Aufruf meldete USD 0.066224; bekannte Grafiksumme USD 2.1441008 plus älterer unbezifferter Ausgabefehler, keine vollständige Diensteabrechnung. Ein Qwen-Textentwurf wurde geprüft und eingeordnet. Alle 1’104 aktiven Hauptdateien, State und früheren geschützten Studien bleiben exakt. Das ganze Ziel für Kreaturen, Rüstung, Waffen, Texturen, Animation und tatsächliche Spiel-/Leistungsprüfung bleibt aktiv.


## Vorheriger Zwischenstand: gerichtete Flankenzeichnung

**Vorläufige Arbeitsfassung A: obere Seitenbinde in gerichtete Fellgruppen aufgelöst, Rücken erhalten.** [Vorher/nachher](research/graphics-quality-20261028/badger-coat-integration-v01/before-after.png), [beide Seiten und echte 128 Pixel](research/graphics-quality-20261028/badger-coat-integration-v01/both-sides-and-small.png), [Scharren](research/graphics-quality-20261028/badger-coat-integration-v01/forage-before-after-perspective-left.png), [Bericht](research/graphics-quality-20261028/badger-coat-integration-v01/README.md), [eigene editierbare Quellen](research/graphics-quality-20261028/badger-coat-integration-v01/UMR-Daemmerdachs-Flankenmaterial-v01.zip). Root und der Gegenprüfer bevorzugen A knapp. Schulterkörnung und Körper-/Bein-/Schwanzübergänge bleiben offen; die vollständige Oberfläche ist nicht freigegeben.

Zwei ungespiegelte native Seitenansichten dienen dem eingebauten Imagegen-Werkzeug als Malziel. 1’752 tatsächliche GPU-UV-Zeugenzentren werden punktweise auf die feste alte Palette zurückgeführt; vollständige Identitätskontrolle exakt. 770 Kerntexel und 77 Randpixel ändern sich auf sechs Seitenflächen. Alle 222 anderen Inseln samt Rand, 918 verdeckte Seitenzentren, Rücken E, Bauch, Hals, Gesicht, Beine, Schwanz, Geometrie, UVs, Alpha, Rig und alle Animationen bleiben exakt.

Die Aussage des Gegenprüfers über einen fehlenden dunklen Bauch wird anhand der tatsächlichen Unteransicht und aller 2’046 erhaltenen Bauch-Kerntexel korrigiert: vorhanden, aber der Übergang zu den Beinen bleibt in normalen Ansichten schwach. Die gleiche A-Fassung wurde danach nicht verändert. Ein lokaler Konsolen-Zeichensatzfehler trat erst nach dem vollständigen Speichern der Antwort auf; Originalskript und Antwort sind erhalten, kein zweiter bezahlter Aufruf. Gemeldet USD 0.064264; bekannte Grafiksumme USD 2.0778768 plus älterer unbezifferter Ausgabefehler, keine vollständige Diensteabrechnung. Qwens enger Textentwurf wurde geprüft und eingeordnet.

203 tatsächliche GL- und sieben CPU-Bilder, acht vollständig rückgelesene A-APNGs und eine erneut geladene Blender-Datei liegen vor. 2’069 tatsächliche native Zustände werden wiederverwendet, kein neuer Pose-Lauf. Alle 1’060 Formschlüssel und 1’059 Kurveneinträge bleiben exakt; drei tatsächlich ausgewertete Kontrollzustände haben maximal 0,0007953 Autoreinheiten Abweichung bei Grenze 0,002. Originaler Wolf-Ruheaufbau und beschriftete Dread-Beast-Quellrekonstruktion bleiben korrekt zugeordnet; kein originaler Citadel-/getSize-/Client-Beleg und kein natürlicher Grössenvergleich. Fremde Assets bleiben ausserhalb des eigenen Pakets.

Anleitung 0.60 bleibt mit allen 42 Quellen und sechs bestehenden Caches exakt; diese betreute Anwendung am selben Tier ist kein unabhängiger neuer Autorentest oder Gewichtslernen. Alle 1’104 aktiven Hauptdateien, State und früheren geschützten Studien bleiben exakt. Keine Spiel-/Serveraktion oder Laufzeitpromotion. Weiter offen bleiben Materialübergänge, kohärente Ausrüstung, unabhängige Anwendung der Anleitung an einem anderen Teil, gekoppelte Schlüsselreduktion sowie echte Laufzeit-/Gelände-/FPS-Prüfung. Das ganze Ziel für Kreaturen, Rüstung, Waffen, Texturen und Animation bleibt aktiv.


## Vorheriger Zwischenstand: Rumpffell geprüft, Rücken gezielt korrigiert

**Vorläufige Arbeitsfassung E: alte Fellrichtung erhalten, heller Rückenstreifen unterbrochen.** [Vorher/nachher](research/graphics-quality-20261028/badger-torso-fur-v01/before-after-E.png), [Rücken und echte 128 Pixel](research/graphics-quality-20261028/badger-torso-fur-v01/surface-inspection-E.png), [Scharren](research/graphics-quality-20261028/badger-torso-fur-v01/forage-before-after-perspective-left-E.png), [Bericht](research/graphics-quality-20261028/badger-torso-fur-v01/README.md), [eigene editierbare Quellen](research/graphics-quality-20261028/badger-torso-fur-v01/UMR-Daemmerdachs-Rumpffell-v01.zip). Die vollständigen Neumalungen A bis D werden nicht übernommen: Stein-/Plattenwirkung oder verlorene Fellrichtung. Der Gegenprüfer bevorzugte die ältere Fassung knapp vor D; E entstand danach als begrenzte Root-Korrektur und wurde nicht nochmals vom Gegenprüfer beurteilt.

E ändert 388 Kerntexel und 34 Randpixel auf drei oberen Rumpfflächen. Alle 225 anderen Inseln samt Rand, 780 verdeckte obere Zentren sowie Geometrie, UVs, Alpha, Rig und Animationen bleiben exakt. Die Verbesserung bleibt lokal und klein bei tatsächlichen 128 Pixeln. Helle Flanke, Halszusammenhang und sichtbare geometrische Körperstufen bleiben offen; eine fertige Oberfläche oder beste Mod-Grafik wird nicht behauptet.

Vier eingebaute Imagegen-Aufträge mit erhaltenen Quellen und Prompts, tatsächlicher GPU-UV-Zuordnung, Identitätskontrolle und fester alter Palette liegen vor. D repariert eine kollabierte Materialabbildung auf Endflächen, macht die Körnung jedoch nicht überzeugend zu Fell. Der neue Referenzvergleich verwendet den ausgeführten originalen Vanilla-Wolf-Ruheaufbau und die ausdrücklich beschriftete Dread-Beast-Quellrekonstruktion; keine originale Citadel-/getSize-/Client-Ausführung. Fremde Assets bleiben ausserhalb des eigenen Pakets.

503 tatsächliche GL- und 21 CPU-Bilder einschliesslich verworfener Versuche, acht E-APNGs mit exakt rückgelesenen Bildern/Zeiten und die erneut geladene Blender-Vorschau sind geprüft. Die 2’069 nativen Zustände werden aus der eingefrorenen Knöchelstudie wiederverwendet; hier kein neuer nativer Pose-Lauf. Alle 1’060 Formschlüssel und 1’059 Kurveneinträge bleiben exakt. Drei neu ausgewertete Kontrollzustände haben maximal 0,0007953 Autoreinheiten Abweichung bei Grenze 0,002; die vollständige Vorschauprüfung stammt aus den unveränderten vorherigen Daten.

Anleitung 0.59 wurde für A bis D verwendet; Kandidat 0.60 ergänzt in zwei Dateien die begrenzte Warnung vor kollabierenden Materialkoordinaten. E verwendet 0.60. Andere 40 Quellen und sechs bestehende Caches bleiben exakt, Schema gültig; kein unabhängiger neuer Autorentest oder Gewichtslernen. Ein Gegenprüfer-Aufruf meldete USD 0.0636; bekannte Grafiksumme USD 2.0136128 plus älterer unbezifferter Ausgabefehler, keine vollständige Diensteabrechnung. Ein Qwen-Textentwurf wurde geprüft und teilweise redigiert. Alle 1’104 aktiven Hauptdateien, State und früheren geschützten Studien bleiben exakt. Keine Spiel-/Serveraktion oder Laufzeitpromotion. Das gesamte Grafik-/Animationsziel bleibt aktiv.


## Vorheriger Zwischenstand: Knöchelanschluss und erhaltene Fellzeichnung

**Vorläufige Arbeitsfassung D: neue Vorderknöchel-Konstruktion, vorhandenes Fell mit begrenzter Randkorrektur.** [Scharren vorher/nachher](research/graphics-quality-20261028/badger-ankle-junction-v01/forage-before-after-perspective-left-D.png), [Konstruktion](research/graphics-quality-20261028/badger-ankle-junction-v01/construction-before-after.png), [Fellkorrektur](research/graphics-quality-20261028/badger-ankle-junction-v01/fur-before-after-D.png), [Bericht](research/graphics-quality-20261028/badger-ankle-junction-v01/README.md), [eigene Quellen](research/graphics-quality-20261028/badger-ankle-junction-v01/UMR-Daemmerdachs-Knoechel-Fell-v01.zip). Die glatte Neumalung C wird nach der Kritik des Gegenprüfers als bevorzugte Oberfläche verworfen. D bleibt eine lokale Arbeitsverbesserung ohne künstlerische Freigabe des ganzen Tiers.

Die beiden vorderen Knöchel sitzen bei Y 1,65 statt 1,3, die ganzen Pfoten reichen bis 3,3 statt 2,8. Untere Beinquader werden passend aufgebaut, bei gleicher Breite/Tiefe und ohne Zusatzabdeckung; 38 Quader/21 Bones/456 Dreiecke bleiben erhalten. Sechs vordere Beinrotationen sind in Gehen und Scharren neu gebunden, während Pfoten-/Krallenbahnen, Rumpf-/Kopfbewegung, Idle und übrige Bone-Literale erhalten bleiben. A scheiterte an der oberen Endfläche; B/D halten die ganze distale Fläche mit mindestens 0,0492188 Reserve in der Pfote. Boden, alte Pfotenbahnen und Gelenke bestehen in 2’069 Zuständen; 69’168 Kopf-/Vorderbeinpaare bleiben ohne positive Überschneidung.

16 UV-Rechtecke werden an die neue physische Dichte angepasst. Eine Rasterkontrolle erhält die alte Zeichnung. C bemalte 72 Flächen neu, wurde jedoch als kunststoffartig und zum Rumpf unpassend beurteilt. D behält das alte Fell und ändert nur 252 Kerntexel beziehungsweise 480 Pixel samt Rand gegenüber der Rasterkontrolle; 196 andere Flächen samt Rand bleiben exakt, Palette und Alpha erhalten. Gegen den ursprünglichen F-Atlas sind es einschliesslich Rasteranpassung 984 unterschiedliche Pixel. Im Nahbild erscheint die Randkorrektur ruhiger, bei echten 128 Pixeln ist der Unterschied sehr klein. D wurde nicht nochmals unabhängig vom Gegenprüfer geprüft.

Vier neue native Datensätze mit insgesamt 8’276 Zuständen, 748 GL- und 75 CPU-Bilder sowie sechs vollständig rückgelesene D-APNGs liegen vor. D verwendet den tatsächlichen C-Capture mit bytegleicher Geometrie/UV/Animation; kein weiterer nativer Lauf wird behauptet. Die bevorzugte Blender-Datei bindet 1’059 Pose-Samples an die ursprünglichen 240-Hz-Schlüssel; nach erneutem Laden beträgt die grösste ausgewertete XYZ-Abweichung zum nativen Verlauf in 2’069 Zuständen etwa 0,0007953 Einheiten bei unveränderter Grenze 0,002. Die grobe und die fehlgeschlagene 160-Hz-Vorschau bleiben erhalten. Laufzeitcontroller, Terrain, FPS und gekoppelte Schlüsselreduktion bleiben offen.

Skill 0.59 bleibt in allen 42 Quelldateien und sechs bestehenden Caches unverändert. Betreute Praxis am selben Tier ist kein neuer unabhängiger Autorentest oder Gewichtslernen. Ein Gegenprüfer-Aufruf meldete USD 0.06298; bekannte gemeldete Grafiksumme gerundet USD 1.9500128, plus älterer unbezifferter Ausgabefehler. Ein Qwen-Textentwurf wurde begrenzt eingeholt und geprüft. Alle 1’104 aktiven Hauptdateien, State und früheren geschützten Studien bleiben exakt. Keine Spiel-/Serveraktion oder Laufzeitpromotion. Nächster Kunstschritt ist die grobe Rumpf-Fellzeichnung samt Materialzusammenhang und passendem Referenzvergleich. Das vollständige Grafik-/Animationsziel bleibt aktiv.


## Vorheriger Zwischenstand: Belastungsstudie, weiter vorläufig

**Der Dachs senkt und verlagert den Rumpf beim Scharren und richtet sich danach wieder auf.** [Vorher/nachher schräg](research/graphics-quality-20261028/badger-forage-loading-v02/loading-before-after-perspective-left-C.png), [Profil](research/graphics-quality-20261028/badger-forage-loading-v02/loading-before-after-left-C.png), [Bericht](research/graphics-quality-20261028/badger-forage-loading-v02/README.md), [editierbare Quellen](research/graphics-quality-20261028/badger-forage-loading-v02/UMR-Daemmerdachs-Belastungsstudie-v02.zip). C ist die neue technische Arbeitsreferenz. Der Vorderbein-/Pfotenanschluss bleibt optisch gestaucht; eine fertige Bewegungsfreigabe wird nicht behauptet.

Positionstracks wurden zuerst mit 125 tatsächlichen Zuständen kalibriert. Die beiden Hinterpfoten bleiben flach/fest, die rechte Vorderpfote rollt um eine fest gebundene Zehenkante; die linke führt einen deklarierten Bodenzug aus. A scheiterte am ganzen unteren Vorderbein im Boden. B besteht Boden/Kontakte, hatte jedoch 41 abgetastete Kopf-Pfoten-Überschneidungen. C hebt beim Ausholen nur den Kopf früher an: keine positive Überschneidung in 69’168 geprüften Kopf-/Vorderbeinpaaren. Ganze vordere Unterschenkel-Endflächen bleiben dennoch teilweise ausserhalb des Pfotenvolumens. Dieser offene Anschluss wird separat ausgewiesen.

Form, Flankentextur, UVs, Pivots und beide bisherigen Clip-Literale bleiben exakt. C hat 1’441 neue Aktionsposen plus 243 gleiche Altzustände und Reset, bestandene Boden-/Kontakt-/Gelenkprüfungen und einen tatsächlich als einmalig geparsten Clip. Vier vollständige native Datensätze mit 5’180 Zuständen, 410 GL- und 40 CPU-Bilder sowie vier rückgelesene C-APNGs liegen vor. Die erneut geladene Blender-Vorschau behält alle alten Samples und die exakt gepackte PNG. Der Clip enthält 14’420 Vektorschlüssel; Reduktion, Live-Controller, Terrain und FPS bleiben offen.

Der Gegenprüfer bevorzugte B gegenüber vorher leicht, bemängelte aber die gedrängte Kopf-/Pfotenregion. Er korrigierte ausdrücklich vertauschte Bildbeschreibungen im Prompt; C wurde anschliessend lokal geprüft und nicht erneut unabhängig von ihm beurteilt. Ein Aufruf meldete USD 0.063216; bekannte gemeldete Grafiksumme gerundet USD 1.8870328, plus älterer unbezifferter Ausgabefehler. Qwens einzelner Textentwurf wurde geprüft und redigiert.

Skill 0.58 wurde verwendet; danach entstand Anleitungskandidat 0.59 mit einer begrenzten Präzisierung zu Sohle und Abrollkante in zwei Dateien. Validiert, aber noch ohne unabhängigen neuen Autorentest oder Gewichtslernen. Alle 1’104 aktiven Hauptdateien, State und geschützten früheren Artefakte bleiben exakt. Keine Spiel-/Serveraktion, Installation oder Promotion. Nächster Schritt ist der Vorderbeinanschluss, danach die gekoppelte Schlüsselreduktion. Das gesamte Grafik-/Animationsziel bleibt aktiv.


## Vorheriger Zwischenstand: Schnupper-/Scharraktion als Arbeitsfassung

**Neue3Sekunden-Aktionsstudie, künstlerisch noch vorläufig.** [Bewegung schräg](research/graphics-quality-20261028/badger-forage-motion-v01/forage-perspective-left-C.png), [Profil](research/graphics-quality-20261028/badger-forage-motion-v01/forage-left-C.png), [Bericht](research/graphics-quality-20261028/badger-forage-motion-v01/README.md), [editierbare Quellen](research/graphics-quality-20261028/badger-forage-motion-v01/UMR-Daemmerdachs-Scharrstudie-v01.zip). Das Tier senkt den Kopf, scharrt einmal mit der linken Vorderpfote und kehrt zur Ruhepose zurück. Der Gegenprüfer erkennt die Aktion, bemängelt aber steifen Rumpf und geringe sichtbare Gewichtsverlagerung. C ist eine geprüfte technische Arbeitsreferenz, keine fertige Bewegungsfreigabe.

Die gewählte Flankentextur, Form, UVs und beide bisherigen Clip-Literale bleiben exakt. C hat1441 Aktionsposen plus243 gleiche Altzustände und Ruhe-Reset; ganze Pfoten, Gelenke, Boden und Anfang/Ende bestehen. A/B scheiterten an der vorab erklärten Pfotenbahngrenze; gleiche Amplituden und dichtere gekoppelte Schlüssel lösen das. C enthält13 699 Vektorschlüssel; Reduktion und Laufzeitkosten bleiben offen. Der Parser meldet den neuen Clip als einmalig; Live-Abschluss, Blends und Welt sind ungeprüft.268 GL- und12 CPU-Bilder, zwei rückgelesene3s-APNGs und eine erneut geladene111Sample-Vorschau liegen vor.

Skill0.58 bleibt unverändert. Qwen lieferte über den vorhandenen privaten Zugang einen geprüften kurzen Entwurf, keine unabhängigen Belege. Ein Gegenprüfer-Aufruf meldete USD0.057168; bekannte gemeldete Grafiksumme gerundet USD1.8238168 plus älterer unbezifferter Ausgabefehler, keine vollständige Diensteabrechnung. Alle1104 aktiven Hauptdateien, State und geschützten früheren Artefakte bleiben exakt. Keine Spiel-/Serveraktion oder Promotion. Nächster Kunstschritt: sichtbare Körperbelastung und Rückkehr mit zuerst kalibrierten Positionstracks. Das gesamte Grafik-/Animationsziel bleibt aktiv.


## Vorheriger Zwischenstand: lokale Flankenbemalung v04

**Vorläufig ausgewählt: direkt adressierte neue Flanke, Rücken und übrige Bemalung erhalten.** [Vorher/nachher](research/graphics-quality-20261028/badger-side-paint-v04/before-after.png), [Gehen](research/graphics-quality-20261028/badger-side-paint-v04/walk-before-after.png), [Bericht](research/graphics-quality-20261028/badger-side-paint-v04/README.md), [editierbares Quellenpaket](research/graphics-quality-20261028/badger-side-paint-v04/UMR-Daemmerdachs-Flanke-v04.zip).588 Kerntexel auf sechs Körperseitenflächen ändern sich;222 Inseln samt Rand bleiben exakt. Root und der Gegenprüfer bevorzugen den neuen Stand leicht, bei128Pixeln ist der Unterschied sehr klein. Hals B und neue Kieferform bleiben erhalten.

Die echte Seitenansicht wurde als Malziel verwendet und über native XYZUV/Kamera zurückgeführt. Eine volle Identitäts-Erwerbung reproduziert den alten Atlas exakt.1776 Zentren sind gebunden;1334 verdeckte und8 Bildpixelrandzentren bleiben alt.72 neue GL- und4 CPU-Bilder, vier rückgelesene APNGs sowie eine erneut geladene, korrekt gepackte und zeitlich geprüfte Blender-Vorschau liegen vor. Kein neuer nativer Pose-/Livecontroller-/Weltbeleg. Skill0.58 bleibt in allen42 Quelldateien unverändert; dies ist betreute Praxis, kein unabhängiger Autorentest oder Gewichtslernen.

Alle1104 aktiven Hauptdateien, State und geschützten früheren Artefakte bleiben exakt; ältere unmanifestierte Buildausgaben werden nicht als vollständig unverändert behauptet. Keine Spiel-/Serveraktion, Installation oder Laufzeitpromotion. Ein Gegenprüfer-Aufruf meldete USD0.049216; bekannte gemeldete Grafiksumme USD1.7666488 plus älterer unbezifferter Ausgabefehler, keine vollständige Diensteabrechnung. Das vollständige Ziel für Kreaturen, Rüstung, Waffen, Texturen, Animationen und echte Spiel-/Leistungsprüfung bleibt aktiv.


## Vorheriger Zwischenstand: Fellvergleich ohne neue Übernahme

**F bleibt ausgewählt, mit Halsform B und der letzten Kieferkorrektur.** [Variantenvergleich](research/graphics-quality-20261028/badger-coat-readability-v03/final-comparison.png), [Bericht](research/graphics-quality-20261028/badger-coat-readability-v03/README.md), [bearbeitbare Versuche](research/graphics-quality-20261028/badger-coat-readability-v03/UMR-Daemmerdachs-Fellvergleich-v03.zip). Die neue ruhige Zeichnung S wurde nach Gegenkritik als zu glatt verworfen; T brachte Bänder zurück, W machte den Rücken flach. Der Gegenprüfer bevorzugte F vor R; T/W wurden danach nur von Root geprüft. Vier eigene Imagegen-Aufträge und feste Farb-/Geometriekontrollen sind erhalten.

180 neue GL-Bilder (darunter12 ausdrücklich ausgeschlossene falsche Nahkameras) und12 CPU-Lichtbilder liegen vor;48 Bewegungsframes gehören zur verworfenen Diagnose S. Die6 Halsflächen wurden auf tatsächliche aktuelle XYZUV neu gebunden. Kunst mit Skill0.57; danach nur zwei Dateien als Anweisungskandidat0.58 für tatsächliche Kamerarichtung geändert, übrige40 exakt und Schema gültig. Keine allgemeine Kunst-/Lernbehauptung. Alle1104 aktiven Hauptdateien, State und geschützten früheren Artefakte bleiben exakt. Zusätzliche alte Gradle-/Buildausgaben liegen ausserhalb ihres damaligen Manifests und werden nicht als vollständig unverändert behauptet; keine Spiel-/Serveraktion, Promotion oder Installation.

Ein Gegenprüfer-Aufruf meldete USD0.059268; bekannte gemeldete Grafiksumme USD1.7174328 plus älterer unbezifferter Ausgabefehler, keine vollständige Diensteabrechnung. Qwen hatte keinen bestehenden Listener und wurde nicht gestartet. Der nächste Schritt entwirft Fell direkt an der tatsächlichen UV-Fläche unter3D-Kontrolle, statt weitere gleichartige Vierfelderquellen zu erzeugen. Das vollständige Grafik-/Animationsziel bleibt aktiv.


## Vorheriger Zwischenstand: enger geführter Unterkiefer

**Aktuell: Halsform B mit kleiner Kieferkorrektur und unveränderter Textur F.** [Vorher/nachher](research/graphics-quality-20261028/badger-jaw-surface-v01/jaw-before-after.png), [neutrale Form](research/graphics-quality-20261028/badger-jaw-surface-v01/jaw-clay-before-after.png), [Gehen](research/graphics-quality-20261028/badger-jaw-surface-v01/walk-before-after.png), [Bericht](research/graphics-quality-20261028/badger-jaw-surface-v01/README.md), [Quellenpaket](research/graphics-quality-20261028/badger-jaw-surface-v01/UMR-Daemmerdachs-Kiefer-v01.zip). Nur zwei Bounds des ganzen Unterkieferquaders ändern sich; der schmale abgesetzte Rand wird reduziert. Der Gegenprüfer und Root bevorzugen den neuen Stand knapp, vor allem im Seitenprofil. Am ganzen Tier ist der Unterschied klein.

243 neue native Posen,84 GL- und16 CPU-Bilder liegen vor. Alle215784 übrigen Vertexzeilen, alle Bone-Zustände, PNG-/UV-/Clipbytes und Pfotentrajektorien bleiben exakt. Die neue gespeicherte Blender-Vorschau wurde mit korrekten1,2s/2,4s-Zeiten erneut geladen. Skill0.57 bleibt in allen42 Dateien unverändert. Keine neue Kieferöffnung oder Spiel-/Terrain-/Performancefreigabe. Neue gemeldete Gegenprüfer-Kosten USD0.065484; bekannte gemeldete Grafiksumme USD1.6581648 plus älterer unbezifferter Ausgabefehler. Qwens bestehender Zugang hatte keinen Listener; kein Neustart oder Ersatzanbieter. Alle1104 aktiven Hauptdateien, State und früheren Studien bleiben exakt. Keine Laufzeitpromotion oder Spiel-/Serveraktion.

Der nächste Kunstschritt betrifft wieder die Gesamtlesbarkeit und Fellflächen bei Spielgrösse. Das vollständige Grafik-/Animationsziel bleibt aktiv.





Aktiv seit 28. Oktober 2026, Europe/Zurich. Auftrag von Andrin: bestmögliche eigene Minecraft-Mod-Grafik in allen relevanten Bereichen entwickeln und animieren, mit besonders hohem Gewicht auf Texturen.







## Vorheriger Zwischenstand: Halsform B und korrigierte Vorschau-Uhr

**Aktuell: vorläufige Halsform B mit unveränderter Textur F.** [Vorher/nachher](research/graphics-quality-20261028/badger-neck-form-v01/selected-before-after.png), [neutrale Form](research/graphics-quality-20261028/badger-neck-form-v01/selected-clay-before-after.png), [Gehen](research/graphics-quality-20261028/badger-neck-form-v01/walk-before-after-B.png), [Bericht](research/graphics-quality-20261028/badger-neck-form-v01/README.md). Der schräge ganze Halsquader erhält die höhere Schulter und bleibt bei38Quadern/21Bones. Die erste Form A bekam eine Kehlenspitze; die zweiteilige Konstruktion C war intern verbunden, wirkte aber nicht besser. Der Gegenprüfer bevorzugt B knapp, mit ausdrücklich kleinen Unterschieden. Die helle Kieferunterkante und die neue physische Hals-Texturabbildung bleiben offen.

Alle nicht zum Hals gehörenden nativen Vertexdaten und Pfotentrajektorien bleiben exakt; je243Posen pro Form,204neue GL- und40CPU-Bilder liegen vor. Die ausgewählte Blender-Vorschau wurde auf die tatsächlichen1,2s/2,4s-Clipzeiten korrigiert und erneut geladen. [Quellenpaket](research/graphics-quality-20261028/badger-neck-form-v01/UMR-Daemmerdachs-Halsform-B-v01.zip), [Arbeitsquelle](research/graphics-quality-20261028/badger-neck-form-v01/working-source.json). Kunst mit Skill0.56; danach enger Anweisungskandidat0.57 mit zwei geänderten Dateien, keine Gewichtslern-/Generalisierungsbehauptung. Neue gemeldete Gegenprüfer-Kosten USD0.053372, bekannte gemeldete Grafiksumme USD1.5926808 plus älterer unbezifferter Ausgabefehler. Qwen war nicht erreichbar und wurde nicht neu gestartet. Alle1104aktiven Hauptdateien und State bleiben exakt; keine Spiel-/Serveraktion, Installation oder Promotion.

Der nächste konkrete Kunstschritt ordnet die gemeinsame helle Kieferunterkante ihrer tatsächlichen Oberfläche zu. Das vollständige Ziel für Kreaturen, Rüstungen, Waffen, Pixelmaterialien, Animationen, Originalvergleiche, unabhängige Anwendung, tatsächliche Spielansichten und Leistung bleibt aktiv.

## Vorheriger Zwischenstand: lokale Halszeichnung ohne eindeutigen Gewinn

**Aktuell: lokaler Halsversuch ohne neuen Oberflächengewinn.** [Nahvergleich](research/graphics-quality-20261028/badger-neck-bridge-v01/close-diagnostic.png), [Befund](research/graphics-quality-20261028/badger-neck-bridge-v01/README.md). Tatsächlich gemessene Anschlussränder sind dunkelgrau; der zunächst geplante weisse Halsanschluss wurde vor der Generierung verworfen. Farbkontrolle und neue lokale Zeichnung auf genau einer Halsoberseite ergeben keinen überzeugenden Gewinner. Der Gegenprüfer konnte die Varianten bei der gezeigten Grösse nicht zuverlässig ordnen; auch die nachfolgende grössere Root-Nahdiagnose rechtfertigt keine Übernahme. **F bleibt exakt erhalten.**

76 neue GL-Diagnosebilder, tatsächliche Farbproben und ein unveränderter Knochen-/Eigentumsvertrag liegen vor. Als Nächstes folgt ein getrennter Formvergleich des Kopf-Hals-Schulter-Übergangs mit erhaltener kräftiger Schulter und Minecraft-Quadern. Keine neue Licht-/Bewegungs-/Weltfreigabe für die verworfenen Varianten. Skill0.56, frühere Studien, alle1104aktiven Hauptdateien und State bleiben unverändert. Neue gemeldete Gegenprüfer-Kosten USD0.051004; bekannte gemeldete Grafiksumme USD1.5393088 plus älterer unbezifferter Ausgabefehler. Keine Spiel-/Serveraktion, Installation oder Promotion.

Das vollständige Grafik- und Animationsziel für Kreaturen, Rüstungen, Waffen, Originalvergleiche, unabhängige Anwendung, tatsächliche Spielansichten und Leistung bleibt aktiv.

## Vorheriger Zwischenstand: neue Fellzeichnung, sichtbarer Hals als nächster Auftrag



**Aktuell: neue Dachs-Fellzeichnung F.** [Vorher B / neu F](research/graphics-quality-20261028/badger-fur-drawing-v02/selected-before-after.png), [Licht](research/graphics-quality-20261028/badger-fur-drawing-v02/diffuse-comparison.png), [Gehen](research/graphics-quality-20261028/badger-fur-drawing-v02/badger-walk.png), [Bericht](research/graphics-quality-20261028/badger-fur-drawing-v02/README.md). F erhält die hellere Rückenmasse und ersetzt die langen parallelen Flankenbänder durch unregelmässigere Gruppen bei derselben Körperpalette. Der Gegenprüfer bevorzugt im neutralen tatsächlichen Bildvergleich F, danach B. Der Halsbruch bleibt offen; eine tatsächliche [Flächenbesitzer-Karte](research/graphics-quality-20261028/badger-fur-drawing-v02/neck-surface-owners.png) zeigt den sichtbaren Halsstreifen. Nächster Eingriff ist eine eigene kleine Hals-Malquelle statt einer erneuten globalen Fellvariation.



74 neue GL-Bilder, zwei neue kontrollierte CPU-Lichtbilder und zwei vollständig zurückgelesene APNGs liegen vor. Geometrie, UVs, Kopf/Pfoten, Rig und Clips bleiben exakt; Skill 0.56 und die unabhängige Erstfassung bleiben unverändert. [Paket](research/graphics-quality-20261028/badger-fur-drawing-v02/UMR-Daemmerdachs-Fell-F-v02.zip), [Arbeitsquelle](research/graphics-quality-20261028/badger-fur-drawing-v02/working-source.json). Gemeldete neue Gegenprüfer-Kosten USD 0.057636; bekannte gemeldete Grafiksumme USD 1.4883048 plus früherer unbezifferter Ausgabefehler. Kein Spielstart, keine Installation, keine neue Welt-/Controller-/FPS-Freigabe; alle 1104 aktiven Hauptdateien und State bleiben geschützt.



Das vollständige Ziel für Kreaturen, Rüstungen, Waffen, Animationen, Originalreferenzen, unabhängige Anwendung, Spielansichten und Leistung bleibt aktiv.



## Vorheriger Zwischenstand: Dachs-Fellfarbe B nach kontrolliertem Vergleich





**Aktuell: Fellfarbe B am Dämmerdachs, neue Zeichnung verworfen.** [Vorher/nachher](research/graphics-quality-20261028/badger-coat-drawing-v01/selected-before-after.png), [Beleuchtung](research/graphics-quality-20261028/badger-coat-drawing-v01/diffuse-comparison.png), [Gehen](research/graphics-quality-20261028/badger-coat-drawing-v01/badger-walk.png), [Bericht und Quellen](research/graphics-quality-20261028/badger-coat-drawing-v01/README.md). B erhält die ursprüngliche Zeichnung und hellere Rückenmasse mit acht vorhandenen Körperfarben; Kopf, Pfoten, Geometrie und Clips bleiben exakt. Die neue Malquelle C/D wirkt flacher und federartig. Root änderte seine anfängliche D-Präferenz nach der neutralen Bildkritik des Gegenprüfers und erneuter eigener Sichtung. Harte Bandkanten und Halsübergang bleiben offen.





144 neue GL-Aufnahmen, sechs kontrollierte CPU-Lichtbilder und zwei vollständig zurückgelesene APNGs liegen vor. Das Quellenpaket enthält keine fremden Referenzbilder oder Abhängigkeits-JARs und keine spielbare Dachs-Mod. Skill 0.56 und der unabhängige Erststand bleiben unverändert. Gemeldete neue Gegenprüfer-Kosten USD 0.050632; bekannte gemeldete Grafiksumme USD 1.4306688 plus früherer unbezifferter Ausgabefehler. Alle 1104 aktiven Hauptdateien und die Statusdatei bleiben exakt; keine Spiel-/Serveraktion oder Installation.





Der nächste Eingriff gilt den mittleren Fellgruppen und dem Halsübergang bei erhaltener heller Rückenmasse. Neue gleichmässige Fellfelder werden nicht automatisch übernommen. Das umfassende Grafik- und Animationsziel bleibt aktiv.





## Qualitätsziel







Ein stimmiges, eigenständiges Set aus Kreaturen, Rüstungen, Waffen und Items, dessen Formen, Texturen und Bewegungen auf dem Niveau der jeweils passenden, gemeinsam betrachteten Vanilla- und Ice-and-Fire-Referenzen überzeugen. «Beste» ist das gestalterische Ziel, kein durch Dateiprüfungen belegbarer weltweiter Rang. Künstlerische Beurteilung, technische Prüfungen und tatsächliche Spielansichten bleiben getrennt.







Texturen haben Vorrang: zusammenhängende Materialflächen, gezielt gesetzte Helligkeiten, passende Pixelgruppen, verständliche Metall-/Stoff-/Leder-/Feder-/Schuppenzeichnung, nachvollziehbare Übergänge und Lesbarkeit bei kleiner Darstellung. Mehr Auflösung, mehr Farbflecken oder mehr Quader gelten für sich nicht als Fortschritt.







## Früherer Zwischenstand: Supportkorrektur bei erhaltenem Controller und Erscheinungsbild







Die [neue Vogel-Supportstudie](research/graphics-quality-20261028/bird-blend-support-v01/README.md) korrigiert die grösseren Bodendurchtritte der vorherigen Controller-Blends auf dem deklarierten flachen Modellboden. Eine gemeinsame PoseStack-Y-Anhebung verändert keine Bonekanäle, Controllerpolitik, Textur F, Geometrie oder sieben Clips. Alle 1790 bisherigen Prozessorschritte und nativen Rohwerte bleiben exakt. In 13 Folgen mit 3091 Schritten werden 92 von 3030 Renderposen minimal angehoben; der ursprüngliche numerische Kleinstrest bleibt als negativer Messwert erhalten. [Vorher/nachher](research/graphics-quality-20261028/bird-blend-support-v01/support-before-after.png), [Start/Stopp](research/graphics-quality-20261028/bird-blend-support-v01/previews/locomotion-start-stop.png), [Tod während Blend](research/graphics-quality-20261028/bird-blend-support-v01/previews/death-during-stop-blend.png).







372 neue GPU-Bilder und fünf vollständig RGBA-/Dauer-geprüfte APNGs ergänzen nachweislich unverändert wiederverwendete ältere Rasterbilder. Der Supportnachweis gilt für die geschlossenen deckenden Modellvolumen in den getesteten bodengebundenen Szenarien, nicht für Terrain, kontinuierliche Kollision, Welt-Fussbindung, Entityphysik, echte Clientuhr oder Leistung. [Paket](research/graphics-quality-20261028/bird-blend-support-v01/UMR-Vogel-Supportkorrektur-v01.zip), [Arbeitsquelle](research/graphics-quality-20261028/bird-blend-support-v01/working-source.json).







Die Vogeloberfläche F und Rüstungsquelle E bleiben provisorische Kunstquellen. Breitere Materialqualität, Spieler-/Welt-/Lichtdarstellung und Nutzerurteil bleiben offen. Alle 1104 aktiven Hauptdateien und die aktive Statusdatei sind geschützt erhalten; kein Spielstart, Neustart, Reload, Schliessen oder Installation. Skill 0.54 wird unverändert angewandt; keine neue Gewichtslern- oder unabhängige Erstautorenbehauptung.







Nächster konkreter Schritt ist ein separater gebauter Mod-Kandidat, der Vogel F mit tatsächlicher Controller-/Support-Anbindung sowie Rüstung E und Schwert zusammenführt. Dort sind Renderreihenfolge, reale Entity-ID/Uhr, Todesdarstellung und spätere Welt-/Clientansichten getrennt zu prüfen. Das vollständige Grafikziel mit eigenständigen Kreaturen, Rüstungen, Waffen, Pixelmaterialien, passenden Bewegungen, Originalreferenzen, unabhängiger Anwendung und Leistung bleibt aktiv.







## Arbeitsfolge







| Bereich | Nächster konkreter Nachweis |



|---|---|



| Ausgangsstand und Referenzen | Exakte Quellen, Hashes, vorhandene Bilder und wirkliche Nutzerpräferenzen erfassen |



| Rüstungstexturen | Gleiche Geometrie/UVs/Steve: Original, reine Farbkontrolle, neue Zeichnung; vorne, hinten, schräg und tatsächlich klein rendern |



| Mob-Texturen | Eine andere Materialfamilie am tatsächlichen Modell bearbeiten; erkennbare Federn/Fell/Schuppen statt wiederholter Dekormuster |



| Waffen und Icons | Aktuellen Schwertentwurf in Inventar- und Modellansichten kritisch beurteilen; einzelne Reflexe mit der Gesamtform abstimmen |



| Animation | Ruhe, Fortbewegung, Wenden, Angriff, Treffer, Tod und passende Nebenbewegung; ausserdem Übergänge, Unterbrechung, Rückkehr und gehaltene Endpose |



| Ausrüstung in Bewegung | Gelenkfreiheit, Griffposition, Rüstungsschichten, Texturübergänge und Bodenlage in relevanten Posen prüfen |



| Effekte und Darstellung | Partikel, Glint, Licht und Signale mit Material und Angriffstiming abstimmen; die Grundtextur bleibt separat beurteilbar |



| Spiel und Leistung | Exakten Ressourcen-/Rendererpfad prüfen, zulässige Client-Aufnahmen und passende Messungen durchführen; keine FPS- oder Laufzeitbehauptung aus Blender ableiten |



| Übertragbarer Skill | Nur belegte Entscheidungsverbesserungen übernehmen und anschliessend an einer anderen realistischen Aufgabe prüfen |







## Aktuelle Reihenfolge







1. **Texturen zuerst:** Rüstungs-Materialstudie mit festem Kontrollbild. Danach eine Mob-Oberfläche mit anderer Materialstruktur.



2. **Bewegung daran prüfen:** vorhandene Bird-V15-Clips und anschliessend vollständige Zustands-/Übergangsstudien. Erscheinungsbild und Bewegungseingriff getrennt halten.



3. **Ganzes Set prüfen:** passende Item-/Waffenzeichnung, Ausrüstungsposen, Effekte und echte Ziel-Darstellung.



4. **Unabhängige Anwendung:** die gewonnenen Regeln an einem anderen Teil oder einer anderen Kreaturenfamilie verwenden, ohne die erwartete Lösung vorzugeben.







Der jeweilige grösste sichtbare Mangel bestimmt die nächste Änderung. Überlebt er zwei Versuche, wird die Ursache oder Methode geändert. Die Zahl der Versionen oder erfolgreicher Tests ersetzt keinen sichtbaren Fortschritt.







## Ausgangsstand und Grenzen







- Aktiver kanonischer Worktree: `slime/.worktrees/corrupted-silverfish-v3`.



- Der Projekt-Wahrheitscheck bestand am Start dieses Ziels. Die vorhandenen 1104 Runtime-Dateien und `UMR_ACTIVE_PROJECT_STATE.md` sind eingefrorene Schutzgrundlagen.



- Bird V15 wurde früher gegenüber anderen Vogelversionen bevorzugt; das belegt keine Freigabe jedes neuen Clips oder einer Spielintegration.



- Rüstung V21 und Schwert V29 sind vorhandene Studien, keine aus dem Themenwechsel abgeleiteten ästhetischen Freigaben.



- Ein Bild, ein exportierter Clip und eine echte Darstellung im Spiel sind unterschiedliche Nachweise.



- Die frühere Anweisung **«Noch nicht neu starten»** bleibt bestehen. Kein Minecraft-Start/-Neustart/-Reload/-Schliessen und keine automatische Runtime-Promotion im Rahmen der isolierten Übungen.



- Der Gegenprüfer dient begrenzten kritischen Gegenprüfungen; Antworten werden unabhängig geprüft. Vorhandene Kosten- und Berechtigungsgrenzen gelten weiter. Qwen wird für geeignete kurze Textaufgaben verwendet, soweit der vorhandene Helfer erreichbar ist.







## Arbeitsstand vom 29. Oktober







- **Kernflächen und Anweisungskandidat am 30. Oktober:** Die [Kern-/Helmflügelstudie E](research/graphics-quality-20261028/armor-core-surface-v11/README.md) ergänzt die vorherige Set-Abstimmung mit ausdrücklich geschützten ursprünglichen Reflexen. Der schematische Rückenbogen des ersten neuen Entwurfs wird in einer getrennten Kontrolle ersetzt; acht weitere Brustpositionen geben einen schmalen Glanz zurück. 136 aktuelle Bilder einschliesslich zwölf neuen Original-`CHEST`-Vergleichen, eine vollständig zurückgelesene bestehende Testanimation und ein bearbeitbares Paket liegen vor. Die früheren 68 Plattenflächen, Mittelgrat, Nackenteil, Haut/Stoff, Geometrie, UVs, Alpha, Rig, numerische Clipfelder und Laufzeitdaten bleiben exakt erhalten. [E ist die neue isolierte Arbeitsquelle](research/graphics-quality-20261028/armor-core-surface-v11/working-source.json). Der Materialstand ist weiterhin provisorisch und am Kern eher matt/einfach. Die Bilder wurden mit Skill 0.49 erstellt; der anschliessende Anweisungskandidat 0.50 ergänzt eine Sichtkontrolle gegen unbeabsichtigte grosse Motive und ist strukturell gültig, unabhängig noch nicht erprobt. Kein trainiertes Modell und kein kausaler Qualitätsnachweis. Als Nächstes aktuelles Schwert, Rüstung und Glint gemeinsam prüfen; zuvor alte Shader-Armor-Eingaben gegen aktuelle native XYZUV abgleichen. Icons, native Editor-/Spieler-/Controller-, Client- und Leistungsnachweise sowie volle gestalterische Freigabe bleiben offen.







- **Weitere Set-Abstimmung am 30. Oktober:** Die [neue Set-Oberflächenstudie](research/graphics-quality-20261028/armor-set-surface-v10/README.md) überarbeitet 52 zusätzliche Schulter-, Armschienen-, Stiefel- und Visierflächen. Die vorherigen 16 Helm-/Beinflächen, alle 13 Haut-/Stoffteile und die 60 alten gezeichneten Schulterkontakte bleiben erhalten. C ist gegenüber dem alten Muster und der getrennten Palettenkontrolle ruhiger; die neutral gebundene Gegenprüfer-Kritik bevorzugt C. D ergänzt danach nur ein begrenztes Kantenlicht am tatsächlichen unteren Rand der oberen Schulterplatten und wurde ausschliesslich von Codex geprüft. 108 neue Bilder, eine vollständig zurückgelesene vorhandene Testanimation und ein bearbeitbares Paket liegen vor. Die [gebundene D-Quelle dieser Runde](research/graphics-quality-20261028/armor-set-surface-v10/working-source.json) gilt für weitere isolierte Rüstungsarbeit. Keine Geometrie-/Rig-/Clipänderung, Nutzerfreigabe oder Laufzeitpromotion. Torso-/Kammabstimmung, Icons und gesamtes Set, Glint auf diesem neuen Stand sowie native Editor-/Spieler-/Controller-/Client-/Leistungsbelege bleiben offen. Skill 0.49 wurde unverändert angewendet; kein unabhängiger Generalisierungsnachweis.







- **Fortschritt am 30. Oktober:** Nach dem Speicherblocker wurden [Helm- und Beinplatten neu gezeichnet](research/graphics-quality-20261028/armor-plate-drawing-v09/README.md). Eine Palettenkontrolle trennt Farbvereinfachung und Zeichnung. C beruhigt die Flächen, erzeugt aber einen runden Helmreflex; D bindet diesen nach tatsächlicher Bildkritik an die vordere und obere Kante. Die 16 betroffenen Flächen bleiben eine lokale Studie. 96 gerenderte Bilder, eine verlustfrei zurückgelesene vorhandene Testanimation und ein vollständiges bearbeitbares ZIP liegen vor. Geometrie, UVs, Alpha, Rig, Clipfelder, alle 13 Steve-/Stoffteile und alle 1104 Laufzeitdateien bleiben exakt erhalten. Der Gegenprüfer sah nur die neutralen A/B/C-Bilder; D hat keine neue Gegenprüfer-, Nutzer- oder Spiel-Freigabe. Die [D-Arbeitsquelle](research/graphics-quality-20261028/armor-plate-drawing-v09/working-source.json) ersetzt für weitere isolierte Rüstungsarbeit den vorherigen E-Stand. Stiefel, Schultern und Visier müssen gestalterisch angeglichen werden; vollständige Set-, native Editor-/Spieler-, Glint-, Client- und Leistungsnachweise bleiben offen. Skill 0.49 ist unverändert und unabhängig weiterhin nicht vollständig erprobt.







- Die [integrierte Bruststudie J](research/graphics-quality-20261028/bird-breast-drawing-v02/README.md) lokalisiert den aufgesetzten Zusatzquader als konkretes Formproblem. Ein getrennter Vergleich erhält dieselbe Textur bei dessen Entfernung; danach verbindet ein weisser Seitenübergang die Brust mit dem ganzen Rumpf. Alle verbleibenden nativen XYZUV-Zeilen und Bodenminima sind in 54 Posen exakt erhalten. Feine Federzeichnungen bleiben symbolartig und verworfen. Alle sieben unveränderten Clips sind zusätzlich in 252 tatsächlichen 30-Hz-Posen erfasst und als verlustfrei geprüfte APNGs vorhanden. Die provisorische Studie enthält 31 Quader und ersetzt keine Laufzeitassets. Skill 0.49 ist ein strukturell gültiger Diagnosekandidat, kein Nachweis allgemeiner Kunstqualität. Für weitere isolierte Vogelarbeit ist die [gebundene J-Quelle](research/graphics-quality-20261028/bird-breast-drawing-v02/working-source.json) verfügbar; die früheren 32-Quader-Quellen bleiben erhalten. Die ungelöste Stahl-/Rüstungszeichnung und der volle Set-/Controller-/Spielnachweis stehen weiter aus.







- Die [neue Gefiederstudie](research/graphics-quality-20261028/bird-plumage-v01/README.md) trennt Brustfarben, Brustzeichnung, Hals und Rücken in acht Bedingungen. Der erste neue Brust-/Rückenversuch überzeugt auch in der begrenzten Gegenprüfer-Kritik nicht; ein zweiter Versuch beruhigt den Hals und richtet die Rückenfedern längs aus. Die Brust bleibt zu flächig und die Federbahnen zu starr. 92 neue Zielpufferbilder, eine ausdrücklich grobe native Lauf-Posenfolge und ein zurückgelesenes Asset-Studienpaket liegen vor. Alle sieben Clips und alle geschützten Runtime-Dateien bleiben exakt erhalten. H ist ein Vergleichsversuch; die Format-5-Arbeitsgrundlage bleibt massgebend. Kein neuer Skill- oder Spielqualitätsnachweis.







- Eine [getrennte Import-/Exportvorbereitung](research/graphics-quality-20261028/bird-format-preflight-v01/README.md) behebt für den positiv authorierten Vogel die falsche Legacy-Kennung und erhält15910 Schlüsselzeiten. Der normale native Zeitcode verursacht hier5832 Kollisionen. Frisch ausgeführte GeckoLib4.8.4-Parser-/Renderprüfer stimmen in54 Posen mit der Vorlage überein;20 Zielpufferbilder und ein zurückgelesenes Assetpaket liegen vor. Die tatsächliche Editorsteuerung scheitert vor dem Start am gesperrten unabhängigen D:-Volume, daher bleibt UI-Import ausdrücklich offen. Keine künstlerische Freigabe oder Laufzeitpromotion.







Für die nächste isolierte Vogelarbeit ist die positive Format-5-Gecko-Kopie massgebend: [gebundene Arbeitsquellen](research/graphics-quality-20261028/bird-format-preflight-v01/working-source.json). Die alte H-Datei mit4.10 bleibt eine eingefrorene Forschungsquelle; neue Ableitungen sollen deren falsche Kennung nicht wieder übernehmen. Dies ändert keine aktive Spielauswahl.







- Der neue [Flügelkörper-Versuch](research/graphics-quality-20261028/bird-wing-mass-v01/README.md) ersetzt die grosse untere Platte durch kurze Deckfedern und schmalere, nach hinten gefaltete Primärgruppen. Eigene Zeichnung und erhaltene physische Pixeldichte sind getrennt geprüft. Die Formänderung entwertete die alte Todesabstützung; H ist aus ganzen Volumen neu abgestützt, während sechs andere Clips unverändert bleiben. Rücken/Brust und die eckigen Federenden sind weiter offen. Der falsch gebundene Bodenbericht der vorherigen Studie wurde mit dem tatsächlichen letzten G-Paar korrigiert. Native Editor-/Codec-/Spielprüfung steht weiter aus; keine Laufzeitpromotion.







- Die neue [Federkontur-/Zeichnungsstudie](research/graphics-quality-20261028/bird-feather-contour-v01/README.md) ergänzt sechs geschlossene Federenden, behebt die dabei konkret gefundenen äusseren Flächenkonflikte und vergleicht getrennt die alte und eine längs gerichtete Zeichnung. 139 aktuelle Bilder und verlustfreie Lauf-/Angriffs-/Todesvorschauen liegen vor; alle sieben vollständigen Volumen-Bodenproben bestehen. Der sichtbare Gewinn bleibt begrenzt, besonders bei 128px. Der obere Flügelkörper ist weiterhin zu plattenartig; als Nächstes muss seine Konstruktion mit der Primärfedermasse überarbeitet werden. Dies ist keine fertige Oberfläche, Skill- oder Laufzeitfreigabe.







- Die erste Rüstungsrunde enthält sechs Oberflächenbedingungen auf derselben Geometrie. Die flachen Neuzeichnungen C/D sind keine Verbesserung; E erhält und beruhigt die ältere Stahlzeichnung. F trennt das Stoffunterzeug deutlicher ab. Stahlreflexe und dunkler Unterkörper bleiben offen.



- Eine weitere Rüstungsrunde mit nativer lokaler Zuordnung bestätigt die Schwäche grosser flacher Metallfelder. Der neue eng begrenzte Stoffkandidat erhält den bisherigen Stahl exakt, prüft neue Falten bei alter Palette und danach separat wärmere Stoffwerte. Die Materialgrenze wird lesbarer; fleckiger Stahl, weitere Ausrüstungsposen und volle gestalterische Qualität bleiben offen. [Rüstungsbelege](research/graphics-quality-20261028/armor-surface-v07/README.md).



- Echte gemappte Vergleichsaufnahmen zu originalem Vanilla-Eisen/Netherite sowie Feuer-/Eis-Drachenstahl sind vorhanden. Ein falsches ursprüngliches Modell-Atlas-Paar wurde verworfen und separat korrigiert; keine verdeckte Löschung des Fehlversuchs.



- Der projektlokale Skill 0.48 ist installiert und strukturell validiert. Die eng begrenzten Anweisungsänderungen sind durch diese Studie motiviert, noch kein Beweis für allgemeine gestalterische Verbesserung.



- Die Rüstung ist auch in einer vorhandenen Testpose geprüft, ohne daraus fertige Bewegung abzuleiten. Beim Vogel kamen zunächst zwei Ruhe-/Laufübergänge hinzu; danach Treffer, Tod und Flügel-/Schwanz-Nebenbewegung. Der isolierte Kandidat enthält sieben Clips und zehn Bones bei unveränderter Ruhegeometrie. Die Todespose liegt nun auf dem Flügel statt auf einer Zehenspitze. Wenden, andere Startphasen, Weltbewegung und echte Controller-/Client-Nachweise fehlen weiterhin. Die früheren Quellen und die bevorzugte V15-Version bleiben erhalten.



- Die folgende Flügelstudie hat zwei neue Zeichnungen und eine getrennte Kontrastkontrolle tatsächlich erzeugt. C verbessert die Richtung bei exakt erhaltener Form, Palette, UVs, Alpha und Rig; die Federlagen bleiben noch streifenartig. Die neutral beschriftete Gegenprüfer-Kritik und Roots Sichtprüfung sind gebunden. Eine Besitzerdiagnose identifiziert die separaten Mantel-/Schwanzteile; der nächste Materialschritt betrifft das zusammenhängende anatomische Layout statt einer weiteren isolierten Streifenzeichnung. Originale und verworfene Kandidaten bleiben erhalten.



- Zwei Bildwerkzeug-Konzepte wurden tatsächlich auf Flügel und Mantel übertragen, erwiesen sich als schlechtere Zeichnung und bleiben verworfene Studien. Eine unabhängige Anwendung von Skill 0.48 mit rohen Vogeldaten liegt nun vor: ruhigere Flächen, aber weiterhin blattartige statt überzeugend überlappende Federn. Das belegt keine allgemeine künstlerische Verbesserung.



- Ein eigener Vorschaufehler auf oberen/unteren Quaderflächen wurde durch einen Vergleich mit ausgeführten Blockbench-Funktionen gefunden. Die neuen Vogelbilder verwenden native lokale XYZUV-Puffer. Eigene ältere Vorschauen bleiben gekennzeichnete Diagnosen; native Weltanimation und Spielrenderer sind damit nicht geprüft.



- Überzeugende Mob-Oberflächen, weitere Waffenarbeit, Effekte, passende native Exporte sowie tatsächliche Spiel-/Leistungsprüfungen stehen weiter aus. Alle 1104 Runtime-Dateien und die aktive Projekt-State-Datei bleiben geschützt und unverändert.



- Beim Schwert liegen jetzt native Item-Generator-/Bake-/Displaydaten, ein zwischen Vanilla und Ice and Fire angepasster Handmassstab sowie eine anschliessend etwas breitere Klinge mit stärkeren offenen Heftenden vor. Ein alternatives 1.20.1-Paket und eine verlustfreie Sequenz mit originalen Glint-Programmen sind geprüft. Shaderstudie, materialisierte BB-Bearbeitungsdatei und tatsächliche Spielintegration bleiben ausdrücklich getrennt. Weitere Waffen-/Iconarbeit sowie native Editor-, First-Person- und Clientnachweise bleiben offen. [Schwertstand](research/graphics-quality-20261028/sword-native-display-v01/README.md).







Aktuelle Arbeitsbelege: [Grafikstudie vom 28./29. Oktober](research/graphics-quality-20261028/README.md). Das Gesamtziel bleibt aktiv, bis die erforderlichen gestalterischen und technischen Nachweise tatsächlich vorliegen; diese Datei allein erfüllt es nicht.







## Aktuell: gemeinsames Set und nativer Schimmer – 30. Oktober 2026







Die [aktuelle Rüstung E mit dem überarbeiteten Schwert](research/graphics-quality-20261028/set-native-glint-v01/README.md) ist nun mit den originalen 1.20.1-Glint-Programmen gemeinsam aufgenommen. Körper und Grundtexturen bleiben fest; nur der Schimmer bewegt sich. 125 GPU-Aufnahmen, 33 frisch reproduzierte native CPU-Dateien, 83 begrenzte Effektprüfungen und ein vollständig zurückgelesenes bearbeitbares Paket liegen vor. Keine Spielaufnahme oder neue Körperanimation.







Der nächste isolierte Schritt betrifft den tatsächlichen Spieler-/Slot-Adapter: unabhängige native ModelPart-Posen, explizite vier Slotmengen, keine zweite body-Elternrotation und Rückkehr nach Posen-/Slotwechseln. Die Originaltexturen, bisherigen Studien, alle 1104 Runtime-Dateien und der aktive State bleiben geschützt. Das gesamte Qualitätsziel ist weiterhin aktiv.







## Aktuell: isolierte native Rüstungsbindung und Slotstudie – 30. Oktober 2026







Der [eigene Humanoid-Adapterkandidat](research/graphics-quality-20261028/armor-native-slot-pose-v01/README.md) ist mit 66 ausdrücklich gelieferten Teilposen, echten VertexConsumer-/NEW_ENTITY-Ausgaben und unabhängigen XYZUV-/Normalenrichtungsprüfungen ausgeführt. Vier disjunkte Rüstungsslots und der getrennte Steve-Kontext sind sichtbar. 156 GPU-Bilder und zwei verlustfrei rekonstruierte 65-Sample-Sequenzen sind vorhanden. Die alte Schwertpose bleibt bei gleicher Kamera RGBA-exakt; Texturen und Modellform wurden nicht geändert.







Der Vollanimations-Vorversuch scheiterte an einer originalen Forge-Registry-Abhängigkeit. Erfolgreiche Teiltransforms sind ausdrücklich kein setupAnim-, voller ArmorLayer-, Item-Hook-, Client- oder Spielcontroller-Nachweis. Die Duckpose zeigt den nächsten sichtbaren Mangel am steifen beziehungsweise offenen Rücken-/Taillenanschluss. Als Nächstes diesen Anschluss gezielt am unveränderten nativen Pose-/Slot-Prüfer überarbeiten und kleine gemappte Ansichten vergleichen; Materialzeichnung und passende Inventar-Icons bleiben Teil des Gesamtziels. Kein neues pauschales Skillrezept aus diesem einen Fall.







Der Skill 0.50 bleibt unverändert. Die begrenzte Gegenprüfer-Gegenprüfung lieferte keinen brauchbaren Adapterbeitrag; ein Unicode-Ausgabefehler und die themenfremde Wiederholungsantwort bleiben dokumentiert. Qwens kurzer Legendenentwurf ist selbst geprüft. Alle 1104 Runtime-Dateien, der aktive State und ältere Studien bleiben exakt. Kein Spielstart/-neustart/-reload/-close und keine automatische Laufzeitübernahme. Das gesamte Grafikziel bleibt aktiv.







## Aktuell: Stoffsaum-Besitzerdiagnose und lokale Korrektur B – 30. Oktober 2026







Die [neue Gegenansichtsstudie](research/graphics-quality-20261028/armor-waist-overlap-v01/README.md) präzisiert den offenen Taillenbefund: Der violette Streifen stammt von Steves Torso-Unterseite. Eine einzige bestehende Unterzeug-Unterkante wird von12.1 auf11.75 verlängert; sämtliche Texel/UVs, Steve,55 andere Teile, Pivots, Bones, Posefelder und Schwertstreams bleiben exakt. Frische native setShape/updateUV-Ausgabe,66 neue tatsächliche CPU-Posen, unabhängige XYZUV-/Normalenrichtungsprüfung und161 neue GPU-Bilder sind vorhanden. Die zwei betroffenen tatsächlichen Rollenmasken bestätigen77/287 zuvor sichtbare violette Pixel und jeweils null danach. Beide aktuellen65-Sample-APNGs und ein vollständig zurückgelesenes26-Einträge-Paket sind vorhanden.







B ist die neue lokale Forschungsquelle für Rüstung und ihren Stoffsaum; die Materialzeichnung E bleibt unverändert. Dies ist keine ganze Rüstungs-/Junktions-/Boden-/Spiel-Freigabe. Der Rückenschild wirkt weiterhin schlicht und starr. Nächste sinnvolle Grafikarbeit sind die noch fehlenden eigenen Inventar-Icons: vorhandene Vanilla-/Ice-and-Fire-Originale in nativer Auflösung mit ihrer echten Itemzuordnung prüfen und daraus eine eigenständige zusammengehörige Iconfamilie entwickeln. Geometrieabgeleitete Ikons zunächst als Kontrolle behandeln, nicht als automatisch fertige Pixelzeichnung. Danach breitere Material- und Spielpfade weiterführen.







Der Gegenprüfer gab diesmal eine verwertbare, eng auf affine Überdeckung begrenzte Textkritik; Root verifizierte das Argument und die tatsächlichen Pixel selbst. Gemeldet USD0.035492, keine Bild-/Kunstfreigabe daraus. Skill0.50 bleibt unverändert und unabhängig weiter ungeprüft. Der vorige Goal-Turn war konkreter Adapter-/Bewegungsfortschritt; dieser Turn behebt einen sichtbaren Quellfehler. Alle1104 Runtime-Dateien, der aktive State und die vorherige675-Dateien-Studie bleiben exakt erhalten. Kein Spielstart/-neustart/-reload/-close, keine Laufzeitpromotion. Das Gesamtziel bleibt aktiv.











## Gemeinsamer Mod-Kandidat – 30. Oktober 2026







[Vogel und Sturmstahl](research/graphics-quality-20261028/integrated-visual-mod-v01/README.md) sind jetzt in einem separaten Forge-1.20.1-Mod-Kandidaten zusammengeführt. Offline-Build/reobfJar bestanden; der tatsächlich gebaute gemeinsame Controller liefert in13 Folgen3091 Zustände und3030 Renderdaten exakt wie die Supportstudie. Elf zusätzliche Prüfungen des tatsächlichen Manager-Dispatchs und getrennter synthetischer Akteure bestanden. Die Anhebung erfolgt nach der nativen Poseberechnung am einzigen Wurzelknochen. Die Death-Entitydauer42Ticks berücksichtigt36Clip- und2Blendticks; echte Synchronisation und Welt-Support bleiben ungeprüft.







Alle Vogel-F-/Rüstungs-E-/Schwerttexturen, Geometrien, UVs und Clips bleiben erhalten; diese Etappe ist Integration und kein neuer Texturgewinn. Das JAR und ein Paket mit bearbeitbaren Quellen und vorhandenen Vorschauen liegen vor. Nichts installiert, kein Spiel-/Serverstart oder sonstige Laufzeitaktion, keine Promotion.1104 aktive Hauptdateien, Statusdatei und frühere Studien sind exakt geschützt. Skill0.54 bleibt unverändert. Die einzelne Gegenprüfer-Gegenprüfung kostete gemeldetUSD0.064952; bekannte Grafiksumme nunUSD1.2956528 plus früherer unbezifferter Ausgabefehler. Unbelegte Laufunruhe/Mehrwurzelkosten wurden als offene beziehungsweise nicht zutreffende Hypothesen eingeordnet. Das Gesamtziel bleibt aktiv; reale Client-/Spielerpfade und die breitere künstlerische Materialarbeit bleiben erforderlich.











## Torso-Texturstudie: Rücken C – 30. Oktober 2026







Die [neue Rückenzeichnung C](research/graphics-quality-20261028/armor-torso-drawing-v14/README.md) verbessert aus der begrenzten Sicht von Root und Gegenprüfer die Materialzeichnung der bisher flachen Rückenplatte. Der neue Brustversuch wird nach der geteilten neutralen Kritik verworfen; die bisherige Vorderseite bleibt.324Texel ändern sich, alle anderen Texel/Alpha/Form/UV/Rig/Clips bleiben exakt.373neue GPU-Aufnahmen enthalten18tatsächliche Original-Rüstungsshaderfälle und130Glintbilder; vier APNGs sind vollständig zurückgelesen. Die Originalreferenzpuffer/-texturen sind wiederverwendet und erneut gebunden, keine ursprünglichen Java-Modellklassen neu ausgeführt. Kein Welt-/Spielernachweis oder Qualitätsrang.







Ein alternatives JAR erhält alle19Klassen und übrigen Ressourcen des gemeinsamen Vogel-/Sturmstahl-Kandidaten. Neues bearbeitbares Paket und Arbeitsquelle liegen vor. Kunst mit Skill0.54; die eng begrenzte nachfolgende Regel zur regionalen Auswahl ist Anweisungskandidat0.55 mit bestandener Metadatenvalidierung, kein Gewichtslernen und keine unabhängige allgemeine Kunstverbesserung. Neue gemeldete Gegenprüfer-KostenUSD0.04162, bekannte GrafiksummeUSD1.3372728 plus früherer unbezifferter Ausgabefehler. Alle1104 aktiven Hauptdateien, State und frühere Studien bleiben erhalten; keine Installation, Spiel-/Serveraktion oder Laufzeitübernahme. U-artige Rückenfelder, harte Plattenform, heller Bruststeg, tatsächliches Weltlicht und unabhängige Autorenschaft bleiben Teil des aktiven Gesamtziels.











## Unabhängige Ganzkreatur-Probe mit Skill0.55 – 30. Oktober 2026







Der [Dämmerdachs](research/graphics-quality-20261028/independent-badger-v055/README.md) ist ein eigener frischer Textentwurf, keine Rekonstruktion oder kausale alte/neue Skillprüfung. Ein unabhängiger Autor erstellte Modell, echten bemalten256²Atlas, native Exporte und Idle/Walk; der erste vollständige Stand ist vor Root-Kunstfeedback mit245Dateien versiegelt. Root hat den gesamten Dateisatz, Original-SDK-/Atlasbindung und243kontrollierte native Posen gelesen sowie27eigene neue Aufnahmen mit54gültigen Originalreferenzbildern im selben Shader verglichen. Verlorene erste Referenzkamerabilder sind ausdrücklich verworfen; Original-Wolfklassen und gekennzeichnete DreadBeast-Rekonstruktion bleiben getrennte Evidenzarten.







Die unabhängige Ganzautorenschaft liegt nun vor, aber die Fellzeichnung bleibt trotz stimmiger Palette band-/marmorartig. Erststand und die zwei unvollständigen Autorversuche bleiben erhalten; als nächste echte Grafikarbeit folgt eine separate Nachkritik-Körpertextur bei geschütztem Gesicht/Form/UV/Rig/Clips. Zwei verlustfreie Vorschauen und ein bearbeitbares Quellenpaket liegen vor, kein spielbarer neuer Dachs-Mod. Skill0.56 ergänzt nur den tatsächlich beobachteten bedingten Materialfehler und aktualisiert den Teststatus; kein Gewichtslernen oder kausal belegter allgemeiner Lerngewinn. Neue gemeldete Gegenprüfer-KostenUSD0.042764; bekannte gemeldete Gegenprüfer-GrafikkostenUSD1.3800368 plus älterer unbezifferter Ausgabefehler. Rüstung RückenC, Vogel, alle1104aktiven Hauptdateien, State und ältere Studien bleiben exakt. Keine Installation, Spiel-/Serveraktion oder aktive Ressourcenübernahme. Das gesamte Grafikziel bleibt aktiv.



