# Ozelot: echte Angriffszustände und synchronisierte Clipzeit

## Implementierung

Der opt-in GeckoLib-Pilot kann unter `-AttackStudy entity_state` jetzt den
synchronisierten `LivingOcelotEntity`-Zustand über `DataTickets.ENTITY` lesen.
Biss und Kratzen werden einmalig abgespielt; danach folgt Idle. Die separate
Loop-Vorschau bleibt unverändert verfügbar. Der Modus ersetzt keine normalen
Spielrenderer oder Modellressourcen.

`LivingOcelotEntity.getAttackDurationTicks()` stellt die bereits bestehenden
10/24 Ticks als gemeinsame Quelle bereit; Schadensmengen und Kontaktlogik
sind unverändert. Ein schmaler `AnimationController`-Untertyp übernimmt für
den laufenden, zum Entity-Zustand passenden Angriffsclip dessen Zeit.
GeckoLib verarbeitet weiterhin die vollständige Animationsdatei, Keyframes,
Interpolation und Bones. Queue-Laden, Übergänge und Idle behalten die
Original-Zeitbehandlung. Kein direkter Bone-Pose-Replay und keine Meshverformung.

Der Ablauf startet im Server drei kontrollierte Angriffe gegen ein lebendes,
stationäres Testhuhn: Biss, Kratzen, Biss. Navigation bleibt abgeschaltet;
dies ist kein autonomer KI-Test. Vanilla-Schadensschutz bleibt aktiv.
Die QA erfasst echte Schadensereignisse, geladene Controllerclips/-zeiten,
Entity-Zustände, Bone-Werte und aktuelle Renderframes.

## Nachgewiesene Abweichung und Korrektur

Erster Versuch scheiterte vor Clientstart an Java-Generikinferenz beim
Controllercache. Explizites `<Pilot>` korrigiert den Zugriff.

`ocelot-gecko-entity-combat-v2-20260903` lief danach erfolgreich in 1m 15s:
vier Schadenereignisse, 15,5 Schaden. Der normale Controllerzeitstart lag in
den elf Angriffsaufnahmen um ungefähr 0,18–0,26 Ticks vor dem Entity-Fortschritt.
Diese historischen Belege bleiben erhalten und werden als Regressionstest
für die gemessene Abweichung verwendet.

Nach der Zeitbindung lief `ocelot-gecko-entity-synced-20260903` erfolgreich
in 1m 14s. Zwölf neue Aufnahmen, darunter elf laufende Angriffsframes und
ein Idle-Frame; archivierte Vorab-Eingaben stimmen mit dem Build überein.
Alle elf Angriffsdaten stimmen innerhalb von 0,00001 Tick mit dem
Entity-Fortschritt überein. Sämtliche animierten Bone-Kanäle dieser Frames
stimmen innerhalb von 0,000002 mit den interpolierten Autorenwerten überein
(Rotation in Radiant, Position in Modellpixeln).

Vier tatsächliche Treffer: 5 / 2,75 / 2,75 / 5 Schaden; Zielgesundheit
1000 → 984,5. Server-Fortschritte beim Schaden entsprechen Tick 5 sowie
7/17 und erneut Tick 5. Weder zusätzlicher Loop-Schaden noch künstlich
zurückgesetzte Unverwundbarkeit. 126 fokussierte Tests bestehen.

## Sichtbefund und Grenzen

Im synchronisierten Lauf tatsächlich betrachtet: Kratzframe 127 und Bissframe
67. Pfote bewegt sich zum Testziel, beim Biss ist die Vorverlagerung sichtbar;
keine abgetrennten Gliedmassen in diesen Einzelbildern. Die Bilder liegen
nicht exakt auf allen Trefferzeitpunkten und beweisen keinen perfekten
Pixelkontakt. Der Kopf überschreitet beim Aufrichten weiterhin die statische
Hitbox; dynamische Treffbarkeit/Culling bleiben ungeprüft.

Keine allgemeine Multiplayer-/Latenzgarantie, kein vollständiger
Unterbrechungs-/Übergangstest und keine ästhetische Freigabe. Kopf/Fell/Konturen,
Hitbox und autonomer Kampf müssen weiter verbessert/geprüft werden, ebenso
der Husk und die übrigen Zielteile. Kein Blockbench-Editor-UI-Test, keine
Produktionsübernahme, kein Commit/Push/Release.

Context7 war erneut wegen abgelaufenem OAuth nicht verfügbar. Verwendet wurden
die lokalen originalen GeckoLib-4.8.3-Quellen für `AnimationController`,
`AnimationState`, `GeoReplacedEntityRenderer` und `AnimatableManager`.
