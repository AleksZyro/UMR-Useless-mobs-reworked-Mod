# Methodenrecherche für referenztreue UMR-Kreaturen

Stand: 24. September 2026. Diese Notiz trennt die öffentlich dokumentierten
Werkzeuggrenzen von den lokalen UMR-Evidenzen. Sie beschreibt keine
automatische Freigabe.

## Neue lokale A/B-Ergebnisse: v101–v104

Die drei Skalierungsproben v101 (Mittelrücken/Hals), v102 (Cuff-Wurzel) und v103
(Kopf/Kiefer) isolieren die Frontprojektion sauber, verbessern sie aber jeweils
nicht genug. Das bestätigt die Diagnose: Der dominante Fehler ist kein einzelner
Skalierungswert, sondern die diskrete, blockartige Querschnittskonstruktion.

v104 wechselt deshalb die Repräsentation. Die lokale section/loft/profile-Quelle
erzeugt Körperstationen, abgeschrägte Querschnitte und anatomische Beinprofile
als echte Geometrie; danach werden die Flächen auf die bestehenden 26 UMSKIN1-
Owner verteilt. Das ist kein globales Remesh und kein nachträgliches
"Glätten". Es bewahrt getrennte Bein-/Tail-Ketten, statt sie aus einem
zusammenhängenden Hull zu erraten. Der Kandidat hat 3'768 Vertices und 1'256
Dreiecke, besteht statisch, läuft im echten Client und erreicht 171,677/83,318/
58,417 FPS bei 1/16/64 Ozelots. Die Quelle des Formstudiums ist ausdrücklich
unapproved; deshalb bleibt `form_review=pending` und die Runtime unverändert.

Der anschliessende v105-Surface-Test lässt diese Geometrie byteweise stehen und
ändert nur 360 X-facing UV-Loops der vier Rumpf-Owner. Der horizontale
Atlasband-Fehler verschwindet in der Offline-Ansicht und bleibt im echten
Clientbild sichtbar. Ein bestätigter Lauf erreicht 206,165/125,592/65,143 FPS
bei 1/16/64; ein erster Lauf mit 66,039/60,003/43,198 FPS ist als
Umwelt-Ausreisser archiviert. Diese Streuung ist ein Grund, Performance immer
mit mehreren frischen Läufen zu beurteilen und keine einzelne Zahl als Garantie
für schwache Geräte auszugeben.

Die Konsequenz für spätere Vierbeiner ist methodisch: erst Querschnittsstationen
und Gelenkgrenzen festlegen, dann Rumpf-/Gliedmassenprofile bauen, danach Owner-
und UV-Grenzen prüfen, erst dann Textur, Animation und Client-Performance. Ein
Image-to-3D- oder Tripo-Ergebnis kann höchstens Referenzmaterial liefern; es
ist hier keine Wahrheitsquelle und wird nicht in die Pipeline aufgenommen.

### v106: Beweglichkeit korrigieren, ohne die sichtbare Form zu verändern

Der v105-Sechsview- und Surface-Gewinn blieb erhalten, aber die erste
Owner-Auswertung zeigte eine versteckte Rig-Schwäche: `spine_mid` besass nur
vier Dreiecke, während `pelvis` und `chest` fast den gesamten Rumpf hielten.
v106 ist deshalb kein neuer Formtrick, sondern ein kontrollierter Owner-A/B:
85 Dreiecke werden nach longitudinalen Stationen auf 54/32/54 Dreiecke für
Pelvis/Spine-Mid/Chest verteilt. Positionen, Topologie, UVs, Pivots und
Textur bleiben identisch zu v105; dadurch kann die Körpermitte bei Walk,
Pounce und Angriffen sauberer mit dem mittleren Bone rotieren, ohne den
neutralen 1:1-Vergleich durch eine neue Oberfläche zu verfälschen.

Der echte Forge-Client lieferte 42 framegebundene Aufnahmen; die Poseprüfung
meldete 26 Bones, `max_matrix_error=2.615e-7`, `max_tick_gap=0` und 42/42
frame-bound samples. Die bestätigte lokale Performance liegt bei
194,987/92,520/69,450 FPS für 1/16/64 Ozelots. Der erste Lauf mit
112,182/84,256/34,986 FPS bleibt als Umwelt-Ausreisser dokumentiert. Beide
Läufe stellen die Runtime-Hashes wieder her; `form_review` bleibt bewusst
offen.

### v107: Frontbreite nicht blind weiter verengen

Als Gegenprobe wurde v106 lateral nur an Rumpf, Hals, Kopf/Ohren und oberen
Gliedmassen skaliert. Die Seitenlänge und Bodenlage blieben unverändert, die
Front wirkte subjektiv ruhiger, aber die normalisierte Gesamtmaske fiel auf
etwa 0,366 (v106 etwa 0,389; Referenz etwa 0,426). Damit würde die Methode die
frühere Nutzerkritik an einer zu dünnen Front wiederholen. v107 wird deshalb
ohne Clientlauf als negative A/B archiviert; v106 bleibt die Basis.

### v108: Ruheprofil mit getrennten, gewinkelten Bein-Ketten

v108 testet nicht erneut eine globale Frontskalierung, sondern ändert nur die
für die Nutzerkritik relevanten Freiheitsgrade. Die flache Rückenstation des
v106-Rumpfs bleibt fixiert; der Bauch wird darunter tiefer, und Vorder-/Hinter-
bein-Ober- und Untersegmente erhalten entgegengesetzte longitudinale Offsets.
Die Pfoten behalten ihre vorhandene Bodenhöhe. Damit werden die Beine nicht
als nachträglich hineingesteckte Einzelmeshes ersetzt: ihre vollständigen
Flächen bleiben in den bestehenden 26 semantischen Bones, sodass sie in
GeckoLib-/UMSKIN1-Poseketten unabhängig beweglich bleiben.

Die neutrale Seitenansicht zeigt gegenueber v106 einen messbaren Formgewinn:
der Rumpf ist tiefer und die Knie-/Sprunggelenke lesen sich stärker als
Rückwärts-/Vorwärts-Knick. Die Vorder-/Schulterbreite ist dagegen noch unter
der Referenz. Der echte Clientlauf bindet alle 42 Samples ohne Tick-Luecke;
Performance bestätigt, dass die unveränderte Topologie keinen zusätzlichen
Geometrieblock einfuehrt. v108 ist daher ein valider naechster Arbeitskandidat,
aber keine automatische 1:1-Freigabe. Der naechste sinnvolle A/B ist eine
gezielte Schulter-/Beinbreitenanpassung mit gleicher Gelenk- und Bodenlogik,
nicht ein erneutes blindes Global-Smoothing.

### v109: Form und Oberfläche getrennt korrigieren

Der v108-Clientlauf zeigte, dass die neue Ruheform zwar näher an der Referenz
liegt, die gleichzeitig neu berechnete UV-Projektion aber wieder vertikale
Atlasstreifen über den Rumpf zog. v109 trennt deshalb Form- und Surface-
Entscheid strikt: Positionen, Topologie, 26 Bones, Pfoten-Bodenhöhe und
geknickte Beinketten stammen unverändert aus v108; nur die bereits im Client
geprüften v106-UV-Loops werden zurückgesetzt. Das ist kein neues Mesh und kein
Glätten, sondern eine reversible, messbare Surface-A/B.

Die Offline- und Clientbilder bestätigen, dass der Rumpf wieder als lokale
Flecken liest. Die 42 Pose-Samples und die 1/16/64-Messung bleiben stabil; die
UV-Retention fügt keine Geometriekosten hinzu. Für die allgemeine Pipeline ist
das der wichtige methodische Punkt: Geometrie, Rig und UV dürfen nicht in einem
undurchsichtigen Generator-Schritt vermischt werden. Erst die neutrale Form,
dann Surface, dann Animation und Performance – jeweils mit eigener Evidenz.

### v110/v111: Frontbreite stationsbezogen statt global skalieren

v110 prüfte als kontrollierte Gegenprobe eine gleichmässige laterale
Verbreiterung aller relevanten Ownerfamilien. Die gemessene Frontmaskenratio
stieg von v109s 0,3891 auf 0,4241 und lag damit nahe an der Referenz 0,4262,
aber die Brust las sich als gleichmässige Platte. Das ist der Negativbefund:
Eine globale Breite kann die Gesamtzahl treffen und trotzdem die Anatomie
verschlechtern.

v111 verteilt dieselbe Korrektur deshalb auf anatomische Stationen: Brust und
Schulter werden stärker verbreitert als Mittelrücken, Becken etwas weniger,
Kopf/Nacken moderat und die Gliedmassen nur leicht. Die resultierende Ratio
0,4280 trifft die Referenz messbar, ohne v109s Seitenprofil, Gelenkwinkel,
UVs, Bodenhöhe oder 26-Bone-Rig zu verändern. Der echte Clientlauf und die
Performance-QA bestehen; die menschliche Freigabe bleibt trotzdem fail-closed,
weil eine Ratio keine verdeckten Volumen oder Nahtqualität beweist.

Die allgemeine Methode für spätere Vierbeiner, Menschen und Insekten ist damit
präzisiert: erst per Ansicht messen, dann nur die anatomische Station ändern,
die den Fehler erklärt. Keine globale Skalierung und kein nachträgliches
Smoothing dürfen eine fehlende Gelenk- oder Querschnittsdefinition ersetzen.

### v112: Profilkorrektur am bestehenden Kopf statt Gesichtsinsel

Der nächste A/B-Test bleibt absichtlich klein. Die bestehende v111-Topologie
und ihre verifizierten UV-Loops werden nicht neu aufgebaut; nur die Owner
`head` und `jaw` erhalten entlang der Längsachse eine geglättete lokale
x/y-Verjüngung. Die halsseitige Fläche bleibt unverändert. Damit wird genau
der in der Seitenansicht sichtbare blockige vordere Schädel geprüft, ohne den
Fehler von v94 zu wiederholen, bei dem eine separat remappte Gesichtsinsel
abgetrennt wirkte.

Die sechsseitige A/B-Evidenz liegt unter
`native-v112-profiled-head-muzzle-rest-20260925/evidence/`. Die Frontmaske
bleibt mit 0,4280 unverändert; das ist erwartbar und zeigt, dass v112 keine
globale Breitenkorrektur vortäuscht. Die Seitenänderung ist lokal und klein.
Der echte Clientlauf bestätigt 42 Posen ohne Tick-Lücke; die Performance-
Messung bleibt mit 250,638/139,537/72,035 FPS bei 1/16/64 innerhalb der
gleichen schlanken Geometriekosten. Die Release-Freigabe bleibt trotzdem bis
zur menschlichen Formentscheidung geschlossen. Für spätere Kreaturen ist die Regel damit
konkret: erst die fehlerhafte anatomische Station isolieren, dann nur deren
Querschnittsprofil ändern, Anschlussflächen einfrieren und die unveränderte
Rig-/Surface-Basis gegen dieselbe Referenz vergleichen.

### v113: hoher Beinansatz als eigener A/B-Test

Weil v112 den Kopf bewusst getrennt behandelt, prüft v113 den Beinansatz ohne
eine neue Körperplatte. Die vier proximalen Oberbein-Owner werden entlang der
Ruheprofil-Höhe weich in die bereits überlappenden Schulter-/Hüftvolumen
gezogen; Unterschenkel, Pfoten, Bodenhöhe, Pivots und UVs bleiben unverändert.
So bleibt die Gliedmassenbeweglichkeit erhalten, während die Seitenansicht
sichtbar höher ansetzt. Der echte Clientlauf bestätigt 42 Posen ohne Tick-Lücke
und die Messung 243,264/147,748/72,552 FPS bei 1/16/64. Ob die zusätzliche
Überlappung exakt der Referenz entspricht, bleibt bewusst eine menschliche
Formentscheidung; die A/B ist nicht promotet.

### v114/v115: Sichtbarkeit gegen sagittale Form trennen

v114 prüfte zuerst eine occlusion-aware Auswärtsverschiebung der proximalen
Oberbeinflächen. Das ist als Diagnose nützlich, weil es zeigt, ob ein hoher
Ansatz nur vom Rumpf verdeckt wird. Im neutralen Seitenbild blieb der Effekt
jedoch praktisch unsichtbar; v114 wurde deshalb als Negativmethode archiviert
und nicht in den Client geschickt.

v115 verwendet bewusst eine andere Methode: eine kubische Stationskurve entlang
der Ruheprofil-Höhe. Nur die vier oberen Bein-Owner erhalten eine sagittale
Verschiebung, vorne Richtung Kopf und hinten Richtung Schwanz; die Kurve fällt
vor der Unterschenkelgrenze auf null. Dadurch bleiben die bestehenden
Gelenkpivots, Pfoten und die unabhängige Animation erhalten, während die
Seitenansicht den Schulter-/Hüftwinkel lesbarer macht. Die A/B-Ansicht,
42-Pose-Forge-Aufnahme und 1/16/64-Messung liegen unter
`native-v115-sagittal-root-fit-20260925/evidence/`. Die Prüfung bleibt
fail-closed: `form_review=pending`, Gameplay-Stufe offen, Runtime unverändert.

v116 geht einen Schritt weiter und koppelt die Stationsgrenzen beider
Segmentseiten. Die distale Station des Oberbeins und die proximale Station des
Unterschenkels erhalten exakt denselben Knie-Offset; dadurch wird nicht nur
die Wurzel verschoben, sondern die ganze sichtbare Kette als ein anatomischer
Knick gelesen. Die Pfote bleibt auf ihrer bisherigen Bodenhöhe. Der echte
Client bestätigt 42 framegebundene Captures ohne Tick-Lücke, und der
1/16/64-Lauf bleibt mit 235,050/145,573/69,926 FPS messbar. Auch v116 ist
nur ein isolierter Review-Kandidat: erst eine menschliche 1:1-Entscheidung
darf die Modell- und Release-Stufen öffnen.

v117 und v118 prüfen danach zwei Varianten derselben Formfrage. v117 verengt
die vorhandenen Rumpf-Owner an einer gemeinsamen vertikalen Station nur auf
95% X-Breite; der Effekt ist reproduzierbar, aber im Render zu schwach. v118
zieht dieselbe Station kontrollierter auf 84% X und 96% Z in der Mitte und
friert Schulter-/Hüftränder ein. Das ist ein sinnvoller Querschnittsversuch,
aber kein Ersatz für sichtbare Gliedmassenansätze.

v119 wechselt deshalb die Freiheitsrichtung statt weiter global zu skalieren.
Die vier semantischen oberen Bein-Owner werden proximal mit einer
`smoothstep`-Kurve 0,65 nach aussen und 0,45 nach oben gefächert; Knie und
Pfoten bleiben unverändert. So werden die Beine im Frontbild bis in
Schulter/Hüfte sichtbar, ohne sie in eine gemeinsame Körperplatte zu
verschmelzen. Der echte Forge-Lauf bindet alle 42 Captures mit
`max_matrix_error=2.261e-7` und `max_tick_gap=0`; die 1/16/64-Messung liegt
bei 243,799/150,732/71,299 FPS. Die Methode ist damit technisch belastbar,
aber die menschliche 1:1-Formentscheidung bleibt fail-closed.

v120 prüft als Gegenmethode eine sagittale Verschiebung der proximalen
Beinwurzeln. Sie macht den Ansatz im Seitenbild zwar sichtbarer, erzeugt aber
einen übergrossen Schulterkeil. Das ist ein nützlicher Negativbefund: mehr
Wurzelvolumen ist nicht automatisch anatomisch richtiger. v120 blieb deshalb
ohne Client-/Performance-Gate isoliert.

v121 wechselt die Repräsentation statt nur bestehende Punkte zu skalieren.
Vier explizite, flach abgeschrägte Längsquerschnitte ersetzen die
Torso-Owner, während Kopf, Schwanz und jede Bein-Kette getrennt bleiben. Die
Methode erreicht flache Flächen, erzeugt in der konkreten Owner-Zerlegung aber
harte Kerben und einen zu rechteckigen Bauch. Auch dieser Kandidat bleibt ein
Offline-Methodenvergleich und wird nicht in die Runtime übernommen.

v122 prüft schliesslich einen anderen Begriff von „smooth“: keine neue
Neutralgeometrie, sondern eine begrenzte Zwei-Bone-Gewichtsüberblendung an
Schulter und Hüfte. 72 vorhandene Torso-Records erhalten 0,80 Torso- und 0,20
passenden Oberbein-Einfluss; Positionen, UVs, Topologie und Pivots bleiben
bytegleich zu v119. Der echte Client besteht mit 42 Captures,
`max_matrix_error=2.397e-7`, `max_pivot_error=4.768e-8` und null Tick-Lücke.
Die Performance liegt bei 240,515/141,892/70,602 FPS für 1/16/64 und ist
gegenüber v119 leicht schlechter; die Übergangszone wird daher nicht als
kostenlos behauptet. v122 ist ein technisch belastbarer Rig-Kandidat, aber
keine Formfreigabe.

v123 testet anschliessend eine echte Repräsentationsänderung: 13 gemeinsame
Längsringe mit 12-Punkt-Chamfer-Querschnitt, flachen Ober-/Bauchflächen und
angehobener Taille ersetzen nur die drei Haupt-Rumpfowner. Die Clay-Silhouette
ist ruhiger als v119. Die erste Surface-Projektion erzeugt jedoch Streifen;
v124 mit der alten gedrehten Y/Z-Projektion und v125 mit baryzentrischem
Nearest-Triangle-UV-Transfer lösen das nicht ausreichend. Diese drei Läufe
zeigen methodisch, dass eine bessere Neutralform und eine brauchbare
Texturübertragung getrennte Optimierungsprobleme sind.

v126 kehrt deshalb zur bewährten v119-Topologie zurück und hebt die Bauch- und
Eckpunkte direkt mit UV-erhaltendem Smoothstep an. Die lokale per-Owner-Kurve
führt eine sichtbare Bauch-Knicklinie ein. v127 verwendet dieselbe
topologie-/UV-sichere Idee, aber eine einzige globale Sinuskurve über
`z=-10,65..9,48`; dadurch gibt es keinen Reset an Chest/Spine/Pelvis. 410
Records ändern sich maximal 0,467 Modellpixel. Der echte Forge-Client besteht
mit 42 Captures, `max_matrix_error=2.041e-7`, `max_pivot_error=4.768e-8` und
null Tick-Lücke; die lokale 1/16/64-Messung beträgt
261,721/154,252/73,926 FPS. Die Form ist damit ruhiger und die vorhandene
Spot-Textur bleibt nutzbar, aber v127 bleibt bis zur menschlichen
Sechsansicht-Entscheidung ein Kandidat.

v128 prüft danach eine bewusst andere, gepaarte Gelenkdarstellung: eine
kubische Easing-Kurve verschiebt Oberbein distal und Unterschenkel proximal
mit derselben Knie-Station. Das schliesst die Naht mathematisch, verbessert die
sichtbare Seitenkurve aber nur moderat. v129 ersetzt diese reine Vertex-
Verschiebung durch eine affine Y/Z-Segmentabbildung: Endpunkte werden aus den
vorhandenen Owner-Records gemessen, der gemeinsame Knievektor wird gedreht und
nur entlang der Segmentachse skaliert. So bleibt der Querschnitt stabiler und
die Wurzel-/Pfotenanker bleiben unverändert. Die 3.768 Vertices, 1.256
Dreiecke, 26 Bones, UVs und one-hot Owner bleiben erhalten. Der echte Client
bestätigt 42 framegebundene Captures mit `max_matrix_error=2.372e-7`,
`max_pivot_error=4.768e-8` und null Tick-Lücke; die Performance beträgt
220,979/148,788/72,088 FPS bei 1/16/64. v129 ist damit der aktuelle technische
Kandidat, aber die sichtbare 1:1-Formentscheidung bleibt menschlich offen.

v130 untersucht als Sichtbarkeits-Gegenmethode einen zusätzlichen kubischen
X-Auswärtsfächer der proximalen Oberbein-Owner. Die Frontansicht erzeugt dabei
harte Schulterspitzen, obwohl der Inspector technisch sauber bleibt. Diese
Methode wird als Negativ-A/B archiviert; sie belegt, dass reine laterale
Wurzel-Exposition nicht gegen die flache Referenzkante übersteuert werden darf.

v131 kombiniert v129 anschliessend mit einer schmalen Zwei-Bone-Übergangszone:
84 vorhandene Torso-Records behalten 85% ihres Torso-Owners und erhalten 15%
des passenden Oberbein-Bones. Positionen, UVs, Dreiecke und Neutral-Silhouette
bleiben bytegleich zu v129; der echte Client bestätigt die normalisierten
Gewichte mit 42 Captures, `max_matrix_error=1.981e-7` und null Tick-Lücke.
Die 1/16/64-Messung beträgt 255,127/151,452/74,561 FPS. Diese Methode glättet
die Bewegung an einer Owner-Grenze, erzeugt aber keine neue Referenzform und
bleibt deshalb bis zur menschlichen Entscheidung ein separater technischer
Kandidat.

v132 prüft danach eine spline-geführte, verjüngte Gliedmassenrepräsentation.
Die Methode ersetzt die unsteten Stationssprünge der geerbten Cuboid-Owner
durch kubische Bezier-Mittellinien. Der erste Ansatz zentriert die Querschnitte
jedoch um per-y-Mittelwerte; dadurch kollabieren Vorder- und Hinterbeine in der
Seitenansicht fast zu Linien. Diese Variante ist als Negativmethode dokumentiert
und nicht weiterverwendet.

v133 korrigiert das mit einem anderen lokalen Verfahren: Die gemessene
Endpoint-Linie bleibt der stabile Y/Z-Rahmen, die Mittellinie erhält nur eine
begrenzte parabolische Sagittalkrümmung und die ursprünglichen Querschnitts-
residuen werden skaliert erhalten. So bleiben flache, lesbare Beinplatten und
Pfotenkontakt sichtbar; die Neutral-Silhouette ist aber noch zu nahe an v129.

v134 setzt deshalb einen gezielten anatomischen Root-Blend auf v133: Nur die
oberen 24–27% der Oberbeinflächen werden mit einer Smoothstep-Maske in die
Körperoberkante geführt. Das entfernt den sichtbaren Hüft-/Schulter-Spike,
ohne Unterbeine, Pfoten, Pivots, UVs oder one-hot Owner anzufassen. Der echte
Forge-Client bestätigt 42 Posen mit `max_matrix_error=2.050e-7`,
`max_pivot_error=4.768e-8` und null Tick-Lücke; die Performance beträgt
245,149/135,098/67,600 FPS bei 1/16/64. v134 ist der aktuell vielversprechende
isolierte Kandidat, bleibt aber bis zur menschlichen Sechsansicht-Entscheidung
`form_review=pending` und ohne Runtime-Promotion.

v135 und v136 waren bewusst kleine Gegenproben, damit nicht jede weitere
Iteration nur dieselbe Smoothstep-Transformation wiederholt. v135 transportiert
die vier Vorderbein-Querschnitte in einen endpoint-verankerten Path-Normal-
Rahmen; v136 authoriert dafür Root/Mid/Distal-Radienprofile. Beide Verfahren
bestehen technisch, ändern die neutrale Silhouette gegenüber v134 aber kaum
und werden deshalb als superseded archiviert. Das ist ein wichtiger Messbefund:
Eine lokale Transformation an derselben fehlerhaften Repräsentation löst den
Formfehler nicht zuverlässig.

v137 wechselt deshalb die Repräsentation statt nur Parameter zu drehen. Die
zwölf Limb-Owner werden aus der eingecheckten lokalen authored
`profile`/`loft`-Geometrie aufgebaut. Diese Quelle definiert ihre Querschnitte,
Gelenkknicke und Pfoten als geschlossene Flächen; v134-Rumpf, Kopf, Schwanz,
UV-Loops, 26-Bone-Hierarchie und one-hot Owner bleiben unverändert. Die
Textur-Sechsansicht entfernt den v134-Schulterkeil und erhält hoch angesetzte,
separat bewegliche Beinsegmente. Der echte Client bestätigt 42 Posen mit
`max_matrix_error=2.156e-7`, `max_pivot_error=4.768e-8`, null Tick-Lücke und
231,514/138,708/71,509 FPS bei 1/16/64. v137 ist damit der nächste
Form-/Rig-Kandidat, aber noch keine 1:1-Freigabe: Die sechs Ansichten und die
Oberflächen-Nähte müssen menschlich bestätigt werden.

v138 prüft anschliessend eine oberflächenbewusste Socket-Methode. Die laterale
Position der vier oberen Beinwurzeln wird aus den nächstgelegenen
Pelvis-/Spine-/Chest-/Neck-Flächen abgeleitet und auf den Rumpf-Envelope
geklemmt. Das vermeidet zwar einen völlig blinden X-Fächer, erzeugt in der
Frontansicht aber rechteckige Schulterkappen; die Seitenansicht gewinnt nicht.
Die Methode wird deshalb ohne teuren Clientlauf verworfen.

v139 prüft als nächste unabhängige Methode gemeinsame Referenz-Gelenkvektoren
für jedes Ober-/Unterschenkelpaar. Roots und Pfotenkontakte bleiben verankert,
die ursprünglichen Querschnittsresiduen werden entlang der neuen Linie
transportiert. Der 1,12-Faktor verändert den Mesh technisch sauber, ist in der
Raster-Sechsansicht aber praktisch nicht von v137 zu unterscheiden. Auch dieser
Versuch bleibt daher als Negativbeleg isoliert; v137 ist weiterhin die beste
Basis für die menschliche Formentscheidung.

v140 und v141 trennen danach die Kopf-/Halsnaht von der Beinfrage. v140 führt
das hintere Kopfband auf eine leicht überlappende Hals-Ebene und senkt den
gemessenen nächsten Abstand messbar; v141 sucht pro Punkt die lokale X/Z-
Nachbarstelle des Halses. Beide bleiben in der neutralen Rasteransicht nahezu
unverändert. Das ist ein wichtiger Nahtbefund: eine numerisch kleinere Distanz
ist nicht automatisch eine sichtbare 1:1-Verbesserung, solange die Anschluss-
flächen aus unterschiedlichen Querschnittsrichtungen kommen.

v142 testet deshalb eine andere Socket-Idee für die Nutzerkritik an den
Beinwurzeln: nicht jeden Punkt auf dieselbe Aussenfläche ziehen, sondern den
gesamten proximalen Querschnitt als Profil verschieben. Die Beinbreite bleibt
dadurch mathematisch erhalten, im Frontbild entsteht aber trotzdem eine
rechteckige Schulter-/Hüftkappe. Die Methode wird verworfen; die bessere
allgemeine Regel ist, Socket-Geometrie bereits beim geschlossenen Torso-/Limb-
Authoring zu definieren, statt sie nachträglich lateral sichtbar zu machen.

v143 prüft schliesslich den Begriff "smooth" unabhängig von der Anatomie. Ein
owner-lokales randfixiertes Laplacian-Smoothing wird mit einer 4-fachen
Dreieckstesselation kombiniert. Der Körper wird leicht runder, aber die neue
Dichte erzeugt sichtbare dunkle Facetten am Schwanz und liefert keinen
entscheidenden Bein-/Socket-Gewinn. Damit ist belegt, dass mehr Dreiecke allein
keine fehlende Querschnittsdefinition ersetzen; v143 bleibt ohne Clientlauf
isoliert.

Die Methodenentscheidung für spätere Vierbeiner lautet damit: Körper und
Gliedmassen zuerst als gemessene, geschlossene Abschnittsflächen authorieren;
danach die Gelenke als semantisch getrennte, überlappende Ketten mit eigenen
Pivots und genau einem Owner riggen. Ein globales Smoothing, per-y-Mittel-
zentrierung oder nachträgliches "Bein hineinziehen" kann die flache Silhouette
zerstören. Für Menschen werden Becken/Thorax/Schulter/Arm und Hüfte/Bein als
andere Querschnittsfamilien geführt; für Insekten Thorax/Abdomen und
Coxa–Femur–Tibia–Tarsus. Der Corrupted Silverfish bekommt einen eigenen
Segmentvertrag.

v144 bis v157 prüfen die nächste methodische Schicht. v144 setzt den kompletten
lokalen authored Section/Loft-Körper auf alle Owner, trennt damit die
Geometriefrage von v137s Oberfläche und bestätigt eine organischere Hülle.
Das direkte UV-Kopieren ist aber kein gültiger Surface-Transfer: v145 zeigt
Streifen und verschobene Flecken, obwohl die räumlichen Quellabstände klein
sind. Ein reines laterales Socket-Ausfächern (v146) ändert die Frontbreite,
aber nicht die verdeckte Side-Wurzel.

v148 prüft deshalb einen lokalen Blender-High-to-Low-EMIT-Bake mit frischen
UV-Inseln. Die Bake-API beendet den Lauf, aber die getrennten UMSKIN1-
Dreiecke liefern praktisch eine transparente Oberfläche. Der Befund ist
wichtig: ein Standard-Bake braucht eine zusammenhängende/sauber gerichtete
Quell-/Zieloberfläche und ist für diese bewusst duplizierten One-Hot-Flächen
keine automatische Wahrheitsquelle.

v149 ersetzt das durch einen reproduzierbaren semantischen Transfer: jedes
Ziel-Dreieck erhält eine eigene Atlas-Insel; seine Pixel werden aus dem
korrespondierenden v137-Dreieck per baryzentrischer Source-UV-Abtastung
gefüllt. Damit bleiben die Markings auf der richtigen Fläche, ohne v145s
verzerrte alte UV-Hülle. v150 kombiniert diese Oberfläche mit einer
dreiachsigen Smoothstep-/Arc-Wurzelkurve. v151 verengt zusätzlich die
Rumpfstationen, gewinnt in der Clay-Silhouette aber nicht gegen v150.

v152 und v153 testen danach zwei getrennte Socket-Hypothesen: eine Z-Rezession
des Rumpfs und eine weich auslaufende Seitenkerbe. Beide sind statisch sauber,
aber in Front/Side nicht sichtbar genug. v154 übernimmt den alten lokalen v54-
Referenzfit nur als Profilprobe; er zeigt zwar hohe gerakelte Gliedmassen,
deckt die aktuellen Owner aber nicht vollständig ab. v155 kombiniert deshalb
beides kontrolliert: der organische authored Rumpf bleibt erhalten, nur die
zwölf Bein-Dreiecksgruppen werden durch den kalibrierten v54-Profilfit ersetzt.
Damit werden hohe, einzeln lesbare und später unabhängig bewegliche Wurzeln
erreicht, ohne einen fertigen Fremdmesh-Import oder ein Zusammenkleben von
AI-Gliedmassen.

Die Oberfläche wird bewusst separat bewertet. v156 (nearest vertex) verzerrt
das Gesicht stark; v157 (closest point auf einem semantisch passenden
Quell-Dreieck) verbessert die Side-Flächen, verschiebt aber die Front-Markings.
Beide Surface-Methoden bleiben deshalb verworfen. v155s Form und seine bisher
stabilere semantische Atlas-Oberfläche bleiben der beste isolierte Stand, bis
eine weitere Surface-Methode und die menschliche sechsseitige Sichtprüfung
bestehen.

v158 prüft diese weitere Methode als normalisierten Owner-Space-Transfer: Die
Zielposition wird innerhalb der Bounding-Box ihres Owners normiert und mit
derselben normierten Position der v137-Quell-Dreiecke verglichen. Das entkoppelt
die Texturwahl von der neuen Weltposition der gerakelten Beine und liefert
ruhigere Front-/Side-Markings als v157. v159 geht einen Schritt weiter und
mischt nur die nachweislich besseren Atlaszellen: v155 für Körper, Kopf und
Schwanz, v158 für die zwölf Bein-Owner. So bleibt die Oberflächenmethode
modular und reproduzierbar; kein globales Smoothing oder UV-Raten wird als
Formersatz missbraucht.

Die aktuelle Arbeitsentscheidung ist daher: v159 als isolierten kombinierten
Review-Kandidaten behalten, v155 als Geometrie-/Surface-Referenz, v149/v150 als
ältere Form-/Surface-Referenz und v137 als
konservative Baseline. Kein Kandidat ist ohne menschliche sechsseitige Formentscheidung
Runtime-würdig. Die Regeln für weitere Vierbeiner bleiben: Form zuerst als
gemessene geschlossene Körper-/Gliedmassen-Profile, danach getrennte
Bone-Owner/Pivots, dann eine semantische Oberfläche; generisches Smoothing,
blindes UV-Kopieren und Cloud-/Tripo-Rekonstruktionen bleiben ausgeschlossen.

## Was die Werkzeuge tatsächlich leisten

Blender-Modifikatoren sind laut Handbuch nicht-destruktive Geometrie-
Operationen; ihre Reihenfolge im Stack verändert das Ergebnis. Subdivision
Surface kann deshalb ein gutes kontrolliertes Authoring-Werkzeug sein, ist aber
kein Ersatz für passende Gelenkgrenzen. Unser v71-Test bestätigt genau diese
Grenze: nach separatem Component-Subdivision-Export entstanden 8'820 offene
beziehungsweise nichtmannigfaltige Kanten. Für UMR bleibt Subdivision nur vor
dem finalen Owner-Split oder auf einer nachweislich geschlossenen, seam-sicheren
Fläche erlaubt.

Blockbench ist ein Authoring-/Rig-/UV-Werkzeug. Die offizielle Formatübersicht
zeigt, dass Geo-/Animationsformate und GeckoLib-Läufe unterstützt werden; sie
behauptet nicht, verdeckte Referenzseiten oder Gelenke automatisch korrekt zu
rekonstruieren. Deshalb wird Blockbench für Namen, Pivots, Clips und Sicht-
prüfung eingesetzt, nicht als Wahrheitsquelle für eine 1:1-Rekonstruktion.

GeckoLib 4 verbindet Geo-Modell, Textur und Animationsressource und stellt
AnimationController bereit. Ein Controller verarbeitet jeweils eine Animation;
mehrere Controller können parallel laufen, dürfen aber nicht unkontrolliert
denselben Bone überschreiben. Übergänge und Easing sind steuerbar. Daraus
folgt für UMR: GeckoLib ist sinnvoll für authorierte Clips, Events und
Transitions, aber es erzeugt weder die Geometrie noch repariert es fehlende
Schulter-/Knievolumen. Der aktuelle Ozelot bleibt deshalb beim schlanken
UMSKIN1/ExactWeightedRig; GeckoLib 4 wird für passende andere Mobs oder
authorierte Clips weiterverwendet.

Forge beschreibt `mods.toml`-Abhängigkeiten mit `mandatory`, Version, Reihen-
folge und Seite. Ein echtes No-Follow-Verhalten braucht für Curios/JEI eine
optionale Abhängigkeit (`mandatory=false`) plus einen geprüften Laufzeitpfad;
ein `mandatory=true`-Eintrag würde den Start absichtlich erzwingen. Vanilla-
Rezepte funktionieren ohne JEI; JEI bleibt eine optionale Anzeigeebene.

## Vergleich der Modellierungsstrategien

| Strategie | Stärke | wiederholbarer Fehler | UMR-Entscheid |
|---|---|---|---|
| Native Cuboids | sehr günstige, klar bewegliche Teile und Pivots | sichtbar kastenförmig, zu viele Nähte | Pivot-/Masse-Kontrolle, nicht Endform |
| Verbundener Profil-/Querschnitts-Loft | direkte Front/Seite/Top-Kontrolle, geschlossene Silhouette | braucht kalibrierte Ansichten und bewusst gesetzte Stationen | bevorzugte Torso-Basis |
| Semantische anatomische Komponenten | Brust, Hüfte, Kopf und jedes Segment gezielt kontrollierbar | Überlappungen und Gelenkfugen müssen geprüft werden | bevorzugt für bewegte Ketten |
| Globales Remesh/Smoothing | schnell runde Flächen | verwischt Gelenke, kann Owner-Nähte erzeugen | als Fehlervergleich, nicht Endmethode |
| Image-to-3D/Cloud/Tripo/TripoSR | schneller Startpunkt | verdeckte Seiten, Topologie, Pivots und Lizenz-/Cloudabhängigkeit unzuverlässig | ausgeschlossen |
| UMSKIN1 + eigener Renderer | deterministische Owner/Pivot/LOD-/Performancekontrolle | benötigt eigene QA für Achsen, UV, Deformation und Client | aktuelle Ozelot-Runtime-Basis |

## Neue lokale Vergleichsläufe

Der v73-Lauf hat die Profilfamilie v57 isoliert in den Minecraft-Y-Rahmen
überführt. Er ist deutlich kleiner und im Clay-Sixview flacher, aber seine
historische Profil-UV-Projektion passt nicht ohne weitere Arbeit auf den
4096er Exact-Atlas. Das ist ein reproduzierbarer Surface-Befund, kein Grund,
die Geometrie als Runtime-Wahrheit zu erklären.

v74 kombiniert deshalb nur auf Owner-Ebene: v73 liefert den flacheren
Torso/Schwanz, v72 liefert Kopf, Jaw, Ohren und die vier korrigierten
Drei-Glied-Ketten. Der reale Forge-1.20.1-Pilot erzeugte 42 Posen und 42
Captures, meldete Bodenlage und stellte die Runtime-Hashes wieder her. Damit
ist v74 ein besserer Form-/Rig-Vergleich als v73, aber noch keine Freigabe:
Die v73-Torso-UVs verursachen weiterhin sichtbare Atlas-Verzerrungen und der
Runner ist ausdrücklich kein FPS-Benchmark.

v75 isoliert danach einen konkreten Referenzhebel: die längere, geschlossene
Face-/Jaw-Kontur aus v56 wird mit dem flachen v73-Rumpf und den v72-Beinen
verbunden. Der reale Clientlauf blieb mit 42 Posen/Captures aufrecht; die
Schnauze ist in der Seitenkontur näher an der Referenz, während die alte
Atlas-Projektion weiterhin offen bleibt.

v76 prüft eine zweite, nicht-profilbasierte Formmethode. Vier kontrollierte
Chamfer-Prismen erzeugen flache Ober-/Unterseiten und entschärfte Ecken, ohne
die beweglichen Owner-Ketten zu verschmelzen. Der Sixview ist weniger gezackt
als v75; der reale Clientlauf blieb ebenfalls aufrecht (42 Posen/Captures).
Das ist ein Formgewinn, kein Textur- oder FPS-Beweis: der Kandidat bleibt
fail-closed, bis die UVs neu kalibriert, die sechs Ansichten freigegeben und
1/16/64-Messungen durchgeführt sind.

v77 isoliert schliesslich die Oberfläche. Die lokale v20-Blockbench-Quelle
enthält die Vanilla-Ocelot-Rechtecke für den 64×32-Atlas. Eine deterministische
dominant-plane-Projektion splittet die Dreiecks-Ecken an den UV-Nähten und
verwendet diese Rechtecke pro Owner. Im Blender-Sixview verschwinden dadurch
die breiten weissen Streifen des historischen 2048er Exact-Atlas; der echte
Clientlauf bleibt aufrecht und vollständig. Die Projektion ist absichtlich ein
diagnostischer, nachvollziehbarer Startpunkt und noch keine Behauptung einer
perfekten Flecken-/Seam-Auswahl. Als nächster Schritt folgt eine manuelle
Surface-Abnahme oder eine weitere lokale UV-Kalibrierung auf genau dieser
Formbasis.

v78 prüft ergänzend eine dichtere, bereits abgeschrägte Face-Mantle-Geometrie
aus v65. Der Clientlauf ist vollständig, aber die grössere Kopfform und der
dreifache Dreiecksaufwand sind gegenüber v77 nicht automatisch ein Gewinn.
Damit bleibt die Entscheidung evidenzbasiert: Dichte wird nur übernommen,
wenn sie die Referenzkontur sichtbar verbessert und die Performance-Messung
das rechtfertigt.

v79 nimmt danach keinen neuen Mesh-Generator, sondern eine messbare
Multi-View-Kalibrierung vor. Ein lokaler Maskenvergleich misst die Referenz-
Seitenratio mit etwa 2,67 und v77 mit etwa 2,11. Eine gleichmässige Z-
Skalierung von 1,25 auf Geometrie und Bone-Pivots bringt v79 auf etwa 2,62,
ohne neue Dreiecke oder zusätzliche Gelenke. Der echte Clientlauf bleibt
aufrecht; v79 ist damit die aktuelle Proportionsbasis, aber noch keine
Reviewer- oder Releasefreigabe.

v80 trennt danach einen bis dahin sichtbaren Surface-Fehler von der Form. Die
   v77/v79-Projektion verwendete pro Owner einen einzigen breiten Atlasstreifen;
   im Kopf wurden die beiden Augen dadurch als senkrechte Balken abgebildet.
   v80 verwendet die sechs echten Flächenrechtecke der lokalen v20-
   Blockbench-Quelle (north/south/east/west/up/down) anhand der dominanten
   Dreiecksnormalen. Die Geometrie bleibt byteweise positionsgleich zu v79;
   im Front-Sixview erscheinen die Augen wieder als getrennte horizontale
   Markierungen. Das ist eine reproduzierbare UV-Verbesserung, keine
   automatische Formfreigabe.

v81 führt anschliessend eine begrenzte Profilkorrektur als eigene Methode aus.
   Körper/Hals werden um ihren anatomischen Mittelpunkt in Y auf 0,80, Kopf,
   Jaw und Ohren auf 0,85 skaliert; der Schwanz erhält eine 0,20-Y-pro-Z-
   Scherung, um die im Seitenbild belegte überhöhte Aufwärtskurve zu
   reduzieren. Die neutrale Maske zeigte danach 2,734 Seitenratio und damit
   eine Überschiessung; v81 bleibt deshalb eine verworfene Vergleichsbasis.

v82 ist die kontrollierte Rücknahme dieser Abflachung: Torso 0,90, Kopf/Jaw/
   Ohren 0,92 und Schwanz-Level-Shear 0,18. Sie misst 2,677 seitlich und
   behält die horizontale Augenabbildung von v80. Dadurch wird die Formfrage
   von der Surface-Frage getrennt, ohne zusätzliche Dreiecke zu erzeugen.

v83 prüft danach eine andere UV-Methode, nämlich gemeinsame Bounds für ganze
   Owner-Familien. Das Ergebnis sind breite horizontale Atlasbänder; die
   Markings werden schlechter. v84 tauscht anschliessend alle X-facing
   Atlasflächen global. Dabei verschwinden die Spots fast vollständig. Beide
   Methoden sind deshalb als A/B-Fehlerfälle dokumentiert und nicht weiter zu
   verwenden.

v85 kehrt zu v82s Face-aware-UV zurück und tauscht nur die lokalen X-facing
   Dreiecksregionen. Das erzeugt mehr erkennbare dunkle/braune Markings, ohne
   die Augen- oder Frontfläche zu verlieren. Es ist eine Surface-Gegenprobe,
   keine Formänderung.

v86 behandelt als unabhängige geometrische Methode die Frontbreite. Eine
   X-Skalierung von 0,85 auf Positionen und Bone-Pivots bringt die Frontmaske
   von 0,502 auf 0,428, während die Seitenratio 2,677 unverändert bleibt.
   v87 kombiniert genau diese Breitenkalibrierung mit v85s lokaler Surface-
   Variante. Im echten Forge-Clientlauf `native-v87-client-retry-20260924-
   ocelot` wurden 42 PNG-Captures und 42 Pose-Dateien erzeugt; Ground-Settle,
   Gegen-/Rückansicht, Cleanup und Hitbox-Restore sind im Log belegt. Damit ist
   v87 die aktuelle Reviewer-Basis, aber noch nicht menschlich freigegeben und
   wegen offener Rückansichts-/Streifen- und Performance-Gates nicht promotet.

v88 prüft eine weitere native Konstruktionsfamilie statt die vier
chamferierten Rumpfprismen von v87 weiter zu glätten. Der zusammenhängende
v75-Profilrumpf mit langer Schnauze wird mit derselben Z=1,25-Längskalibrierung,
Y-Profilkorrektur, X=0,85-Frontkalibrierung und lokalen Face-UVs kombiniert.
Die neutrale Maske hält Seite 2,677 und Front 0,428 exakt im v87-Rahmen; im
Clay-Sixview liest der Mittelrumpf kontinuierlicher. Dafür steigen die Kosten
auf 5'088 Vertices/1'696 Dreiecke, und die aktuelle Textur zeigt stärker
wiederholte horizontale Streifen. Der echte z-kalibrierte Clientlauf belegt
42 Captures und 42 Pose-Dateien mit Hash-Kopplung. v88 bleibt daher ein
wertvoller Formvergleich, aber v87 bleibt die bevorzugte Surface-/Kostenbasis,
bis eine bessere UV-Methode die Markings ohne Formrückschritt löst.

v89 untersucht genau diese Surface-Frage isoliert und verwendet keinen neuen
Mesh-Generator. Die Vanilla-Körperfläche ist im Runtime-Rahmen um X gedreht;
auf den vier Body-Ownern `chest`, `spine_mid`, `pelvis` und `neck` werden daher
Runtime-Y und Runtime-Z bewusst auf Atlas-U und Atlas-V abgebildet, statt die
unrotierte Projektion zu wiederholen. Nur 432 UV-Vertex-Loops ändern sich;
Positionen, Bone-Pivots, Owner, Texturdatei und das v87-Budget von
4'800 Vertices/1'600 Dreiecken bleiben byteweise bzw. wertgleich. In der
Textur-Sixview verschwinden die durchgehenden horizontalen Körperbänder und
die dunklen Markings verteilen sich lokaler, während die getrennten
horizontalen Augen erhalten bleiben. Der echte Lauf
`native-v89-client-20260924-ocelot` erzeugt 42 PNG-Captures und 42 Pose-Dateien
mit Ground-Settle, Gegen-/Rückansicht, Cleanup und Hitbox-Restore. v89 ist
damit die aktuelle Surface-Reviewer-Basis, aber keine automatische
1:1-Freigabe: menschliche Sechsansicht, Deformation und 1/16/64-
Performance-Messung bleiben geschlossen.

v90 verbindet danach die beiden unabhängig belegten Verbesserungen in einem
neuen, weiterhin isolierten Kandidaten: v88s zusammenhängenden Profilrumpf
mit v89s korrigierter Body-UV-Achse. Die Profilfamilie hält die Aussenratio
2,677/0,428, macht den Mittelrumpf im Clay-Sixview kontinuierlicher und lässt
die hohen, getrennten Bein-Ketten unverändert. Die Body-Projektion korrigiert
bei 588 Loops wieder Y/Z auf Atlas-U/V, sodass die Streifen des reinen v88-
Surface-Versuchs nicht mitkommen. Der echte Lauf
`native-v90-client-20260924-ocelot` belegt erneut 42 Captures und 42
Pose-Dateien mit Ground-Settle, Gegen-/Rückansicht und Cleanup. Der Preis ist
das v88-Budget von 5'088 Vertices/1'696 Dreiecken; deshalb bleibt v89 der
leichtere Surface-Kontrollkandidat, während v90 als Form-/Surface-
Gegenkandidat auf die menschliche Sechsansicht wartet.

v91 testet danach die Nutzerkritik am zu tief wirkenden Beinansatz mit einer
isolierten Span-Methode. Die vier proximalen Leg-Owner werden um ihr unteres
Hinge-Y um 10 Prozent nach oben verlängert; Bone-Pivots, untere Gelenke,
Pfoten und Bodenlage bleiben unverändert. Die neutrale Seitenansicht zeigt
jedoch fast keinen sichtbaren Mehrwert, weil der Rumpf die Verlängerung
verdeckt. v91 wird deshalb als sauberer, aber verworfener A/B-Nachweis
behalten und nicht in den Client geschickt.

v92 kombiniert dieselbe Hinge-sichere Verlängerung mit einem begrenzten
proximalauslaufenden Cuff-Flare: Das obere Ende fächert maximal 0,35
Runtime-Einheiten nach aussen auf, während das untere Ende exakt am
v90-Gelenk bleibt. Das kostet keine zusätzlichen Vertices oder Dreiecke und
behält 26 Bones/One-hot-Owner. In der Gegen-Seitenansicht wird der
Schulter-/Hüftansatz sichtbar höher und breiter. Der echte Lauf
`native-v92-client-20260924-ocelot` erzeugt 42 Captures und 42 Pose-Dateien
mit Ground-Settle, Gegen-/Rückansicht, Cleanup und Hitbox-Restore. v92 ist
damit der aktuelle Limb-/Form-Gegenkandidat; die Cuff-Naht in Extremposen
und die menschliche Sechsansicht bleiben fail-closed.

Der offene Performance-Gate ist jetzt als sichtbarer Dev-Client-Lauf
ausgeführt, nicht aus Polygonzahlen abgeleitet. Der isolierte Runner misst
240 `RenderTickEvent.START`-Intervalle nach 90 Warmup-Frames und wechselt
innerhalb derselben World-Kopie zwischen 1, 16 und 64 sichtbaren Ozelots.
Für v92 wurden 204.597, 106.245 und 50.467 lokale Mittelwert-FPS gemessen
(P95-Framezeit 7.365, 13.838 und 27.104 ms). Der Lauf nutzt keinen
Hidden-Window-Agent und stellt Mesh/Textur danach per Hash wieder her. Diese
Zahlen belegen die lokale Renderkosten-Messung; sie sind weder eine
allgemeine Hardwaregarantie noch eine Form-/Deformationsfreigabe.

Als Gegenprobe wurde v93 mit einer anderen lokalen Geometrie-Methode gebaut:
eine frühere komponentenlokale Bevel-Schale ersetzt nur die vier
Torso-Owner, wird aber in die v92-Bounds normiert. Die neutrale
`v92-v93`-Sechsansicht zeigt keinen materialen Aussenkonturgewinn, obwohl
die Dichte auf 4.680 Dreiecke steigt. v93 ist deshalb als teurer, visuell
nicht besserer Versuch verworfen; der v92-Limb-/Formkandidat bleibt die
aktuelle Arbeitsbasis.

Danach wurden zwei getrennte Gesichtsmethoden fail-closed geprüft. v94
remappte die lokale v13-Gesichtsrepräsentation in die v92-Bounds. Der echte
Clay-Sechsview zeigt dabei eine abgetrennte Muzzle-/Gesichtsinsel; der Fehler
kommt aus fehlenden gemeinsamen Anschlussflächen und nicht aus GeckoLib oder
dem Renderer. v94 wird deshalb als Repräsentationsmethode verworfen. v95
blieb dagegen bei v92s geschlossener Topologie und verjüngte Kopf/Jaw nur
innerhalb der bestehenden Querschnitte, wobei die Anschlussflächen und
Pivots unverändert blieben. Die sechs Ansichten ändern sich nur an wenigen
Top-/Bottom-Pixeln und liefern keinen materialen Konturgewinn. Das bestätigt
den Arbeitsgrundsatz: erst gemeinsame, referenzgemessene Querschnittsflächen
authorieren, dann lokale Gelenkkomponenten anschliessen; kein unabhängiges
Mesh-Remapping und kein globales Smoothing als Reparatur.

v96 setzt diesen Grundsatz als nächsten kontrollierten Schritt um: Die lokale
v63-Multi-Station-Schale liefert nur die vier Rumpf-Owner, wird in die v92-
Bounds normiert und mit v92s Kopf, Schwanz und hoch angesetzten Bein-Cuffs
verbunden. Der Clay-Sixview zeigt dadurch eine kontinuierlichere, flachere
Rücken-/Bauchkontur als v92. Der echte Forge-Lauf bestätigt die technische
Seite mit 44 PNGs, 42 Pose-Snapshots, Ground-Settle, Walk/Attack/Scratch,
Cleanup und Hash-Restore. Wegen der um 40 Prozent höheren Geometriedichte
folgt als nächstes der sichtbare 1/16/64-Performancevergleich; erst danach
kommt die menschliche Formfreigabe.

v97 prüft danach dieselbe flache Profilidee mit bewusst niedrigerer Ringdichte:
Nur Mittelrücken und Hals werden aus acht planaren Ringpunkten neu aufgebaut;
Kopf, Becken, Schwanz, hoch angesetzte Cuffs, Pivots und Bodenlage bleiben die
geschlossene v92-Basis. Dadurch sinkt die Geometrie auf 1.728 Dreiecke und die
Seitenkontur bleibt gegenüber v96 fast gleich, während Front und Rückseite
kontrolliert unverändert bleiben. Der echte Forge-Lauf belegt 44 PNGs,
42 Pose-Snapshots, Ground-Settle, Walk/Attack/Scratch/Death, Cleanup und
Hash-Restore. Die sichtbare Messung liefert 191.201 / 84.666 / 36.565 FPS für
1/16/64 Ozelots; das ist lokale Evidenz und kein Hardwareversprechen. v97 ist
damit der schlankere Form-/Performance-Gegenkandidat, aber wegen offener
Körpernähte, Surface und menschlicher 1:1-Abnahme noch nicht promotierbar.

v98 dehnt die acht-Punkt-Ringe anschliessend auf alle vier Rumpf-Owner aus.
Die Front-/Rückansicht wird dadurch flacher, aber die unabhängigen Brust- und
Beckenplatten lesen sich als harte Fremdflächen; der Kandidat wird deshalb
nach der neutralen Sechsansicht verworfen, ohne einen Clientlauf zu starten.
Das ist ein wichtiger Negativbefund: "flach" darf nicht mit vier separaten
Platten gleichgesetzt werden.

v99 trennt diese Vollkörperplatten wieder auf. Der v97-Rumpf bleibt erhalten,
und nur die nativen v63-Schulter-/Hüft-Cuffs werden als überlappende Owner an
die beweglichen Beinwurzeln gelegt. Der hohe Ansatz ist sichtbar, aber die
seitliche Cuff-Breite bleibt zu massiv; v99 wird deshalb ebenfalls nur als
Methodenvergleich archiviert.

v100 führt an genau dieser Stelle eine begrenzte lokale Taperung ein: x wird
auf 0,80 skaliert, die Längsausdehnung reicht vom Gelenk mit 0,52 bis zum
proximalen Ansatz mit 0,82. Damit werden die Cuffs schmaler, ohne Pivots,
Pfoten oder den Boden zu verschieben. Der echte Forge-Lauf bestätigt 42
Captures/42 Pose-Dateien und Hash-Restore; der sichtbare Runner misst
172.590/74.307/47.680 FPS für 1/16/64 Ozelots. Das ist der aktuelle
Form-/Performance-Gegenkandidat, aber keine automatische 1:1-Freigabe.

Die praktische Schlussfolgerung für spätere Vierbeiner, Menschen und Insekten
ist eine Zwei-Phasen-Konstruktion: erst die flache, messpunktbasierte
Körper-/Querschnittsform; danach nur an den tatsächlichen Gelenken getrennte,
überlappende Ketten. Die Surface-UV wird erst auf dem gewählten Formkandidaten
neu kalibriert, statt die UV-Projektion eines anderen Kandidaten blind zu
übernehmen.

## Allgemeiner Plan für spätere Kreaturen

1. Referenzvertrag mit Hash, Kamera, sechs Ansichten und Difference Ledger.
2. Messpunkte und Querschnitte je Anatomie festlegen, nicht aus einem einzigen
   Bild verdeckte Volumen raten.
3. Torso/Thorax zuerst geschlossen bauen; Gelenke als semantische, geschlossene
   Komponenten mit Überlappung und explizitem Pivot ergänzen.
4. Neutral-, Extrem- und echte Client-Pose prüfen. Der Renderer muss den
   tatsächlichen Minecraft-Achsenrahmen beweisen; v70/v72 zeigte, dass ein
   korrektes Blender-Bild allein nicht genügt.
5. Erst nach Form- und Rig-Gate UV/Material, danach LOD/CPU/FPS mit 1/16/64
   sichtbaren Mobs messen.

Für Menschen werden Becken, Brustkorb, Schulter/Arm und Hüfte/Bein als andere
Proportionsfamilien authoriert. Für Insekten werden Thorax/Abdomen/Kopf und
Coxa–Femur–Tibia–Tarsus als sechs eigenständige Ketten geführt. Der
Corrupted Silverfish erhält später einen eigenen Segmentvertrag; der Ozelot-
Körper wird nicht blind wiederverwendet.

## Primärquellen

- Blender-Handbuch: [Modifiers Introduction](https://docs.blender.org/manual/en/latest/modeling/modifiers/introduction.html)
- Blender-Handbuch: [Armature Modifier](https://docs.blender.org/manual/en/4.5/modeling/modifiers/deform/armature.html)
- Blender-Handbuch: [Curve Modifier](https://docs.blender.org/manual/en/4.4/modeling/modifiers/deform/curve.html)
- Blockbench Wiki: [Formats](https://blockbench.net/wiki/blockbench/formats/)
- GeckoLib 4: [Geo Models](https://github.com/bernie-g/geckolib/wiki/Geo-Models-%28Geckolib4%29)
- GeckoLib 4: [The Animation Controller](https://github.com/bernie-g/geckolib/wiki/The-Animation-Controller-%28Geckolib4%29)
- Forge 1.20.x: [Mod Files and dependency configurations](https://docs.minecraftforge.net/en/1.20.x/gettingstarted/modfiles/)
