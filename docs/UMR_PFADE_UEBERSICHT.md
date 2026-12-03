# UMR – Pfade, Bosse und Effekte (Stand 03.12.2026)

Übersicht für Andrin: wie man jeden Pfad durchspielt, wie jeder Boss gerufen wird und welche Effekte belegt sind.
Die Tabelle am Ende erzeugt `python tools/umr_core/path_progress.py`; `tools/umr_core/tests/test_path_progress.py`
schlägt fehl, sobald ein Pfad-Item (oder eine Mod-Zutat seiner Rezepte) keinen Weg ins Spiel mehr hat.
Boss-, Pfad- und Kronen-Inhalte liegen im eingebauten optionalen Datapack «UMR Repath»
(`src/main/resources/repath`); ohne dieses Pack gibt es ihre Rezepte und Drops nicht.

## Bosse und Beschwörung

| Boss | Weg | Item / Altar | Rezept | GameTest |
|---|---|---|---|---|
| King Slime | Ritual, erst nach dem ersten Nether-Besuch | Beschwörung des King Slime auf einem goldenen Schleimblock | Repath | `kingSlimeSummonerOnAGoldenSlimeBlock` |
| Void Reaper | Altar | Void-Beschwörer auf weinendem Obsidian | Repath | `voidSummonerOnCryingObsidian` |
| Witch Boss | Altar | Naturkristall auf einem Braustand + Schattenzahn, Leuchtfackel, Axolotl-Kiemen | (Naturkristall: Drops) | `natureCrystalOnABrewingStandCallsTheWitchBoss` |
| Living Boss | Altar | Naturkristall auf Moos / Wurzelerde + lebendes Gewebe, Frostkern | (Naturkristall: Drops) | `natureCrystalOnMossCallsTheLivingBoss` |
| Giant Squid | Wasser (≥ 3 Blöcke tief), zusätzlich Wal-Ruinen | **neu:** Ruf der Tiefe (Tinte, Drucktinte, Nautilusschale) | Hauptmod | `callOfTheDeepCallsTheGiantSquid`, `callOfTheDeepRefusesShallowWater` |
| Giant Glow Squid | Wasser (≥ 3 Blöcke tief), zusätzlich natürlich | **neu:** Leuchtender Ruf der Tiefe (Leuchttinte, Leuchtfackel, Nautilusschale) | Hauptmod | `glowingCallOfTheDeepCallsTheGiantGlowSquid` |

Der Celestial Slime (Himmelskristall, Celestial-Vorlage) kommt aus den Spawnern der Himmelsturm-Struktur, über den
Dunklen Kristall und als Gegner der Treue-Quest.

## Die Pfade

**Void.** Ender- und Celestial-Slimes lassen Void-Schleimbälle fallen. Der Void Reaper (Void-Beschwörer) gibt
Void-Kristall, Void-Kern, die Void-Vitalitätsvorlage und die Voidbound-Sense. Mit Vorlage und Kern wird das
Schleimkern-Schwert am Schmiedetisch zum Void-Excalibur. Die True-Void-Vorlage liegt in Schleimhöhlen und
Void-Schreinen; mit ihr entstehen am Schmiedetisch die Wahre Void-Rüstung und die Wahre Void-Klinge. Der erweckte
Void-Kristall entsteht im Spiel (AwakenedCrystalHandler).

**Celestial.** Der Celestial Slime gibt Himmelskristall und die Celestial-Vitalitätsvorlage → Celestial-Excalibur,
Celestial-Sense. Die True-Celestial-Vorlage liegt im Himmelsturm und in Schleimhöhlen → Wahre Celestial-Rüstung und
Wahres Himmelsschwert. Der erweckte Himmelskristall wird hergestellt.

**Living.** Lebendes Gewebe (Living Boss, Lebens-Drops, Höhlennetzspinne), Lebenskristall (Lebenskristall-Block,
Lebenshain, Schleimhöhle oder Rezept) und Lebenskern (Living Boss). Der erweckte Lebenskristall kommt aus dem
Lebens-Raid. Die True-Living-Vorlage (Lebenshain, Schleimhöhle) → Wahre Lebensrüstung, Kampfaxt, Lebens-Sense.

**Balance.** Die drei erweckten Kristalle + erweckte Bärenklauen-Halskette + Netherit-Königskrone + Lebenskern →
Ausbalancierte Krone. Beim Herstellen setzt das Spiel die drei Altäre (Void, Celestial, Living) um den Spieler; an
ihnen fällt die endgültige Pfadwahl. Die Balance-Vorlage droppt der King Slime, der Balance-Katalysator wird aus den
drei erweckten Kristallen, Verderbnis- und Dunklem Kristall, Netherit-Schleimkern und Void-Kern hergestellt. Vorlage +
Katalysator machen am Schmiedetisch aus Reaktor-Rüstung, Himmelsschwert, Sensen und Werkzeugen die Balance-Ausrüstung.
Wer die Ausbalancierte Krone am Altar seines Pfads opfert, wählt den Pfad endgültig (pro Welt einmal je Pfad) und erhält vier True-Vorlagen seines Pfads und die Pfadkrone in Kampfform; die Königliche Form entsteht daraus mit Diamanten und Netherit (und lässt sich zurückwandeln).

Lore-Tome: neue Kapitel «Ruf der Tiefe» und «Pfad der Balance» erklären die neuen bzw. bisher unbeschriebenen Schritte.

## Effekte (mit GameTest belegt)

| Quelle | Effekt laut Tooltip | GameTest |
|---|---|---|
| Schleimkern-Schwert | Langsamkeit II, Schwäche | `schleimkernSchwertSlowsAndWeakens` |
| Netherit-Schleimkern-Schwert | Langsamkeit III, Schwäche II, kein Rückstoss | `netheriteSlimeCoreSwordGivesStrongSlowAndWeakness`, `slimeCoreSwordsKeepTheTargetClose` |
| Void-Excalibur | Langsamkeit, Schwäche II, Verwelken, kein Rückstoss | `voidExcaliburSlowsWeakensAndWithers`, Rückstoss-Test |
| Celestial-Excalibur | Leuchten, Absorption, kein Rückstoss | `celestialExcaliburMarksAndShields`, Rückstoss-Test |
| Ausbalanciertes Excalibur (Jian) | **neu:** Yin und Yang (Licht heilt 1,5 Herzen, Schatten +4 Schaden und Schwäche II), kein Rückstoss | `jianHitsAlternateLightAndShadow`, Rückstoss-Test |
| Wahre Void-Klinge | Verwelken II, Schwäche, Lebensraub | `trueVoidSwordDrainsLife` |
| Wahres Himmelsschwert | Leuchten, Langsamkeit, Schnelligkeit (Tooltip korrigiert) | `trueCelestialSwordLightsSlowsAndHastens` |
| Kampfaxt (Wahre Lebensaxt) | Gift II, Regeneration | `trueLivingAxePoisonsAndHeals` |
| Voidbound-Sense | Verwelken II, Dunkelheit | `voidboundScytheWithersIIAndDarkens` |
| Celestial-Sense | Leuchten, Schwäche, Absorption | `celestialScytheMarksWeakensAndShields` |
| Balance-Sense | Void-Druck (Verwelken), Celestial-Markierung (Leuchten), Erholung (Regeneration) | `balanceScytheJoinsThePaths` |
| Lebens-Sense | Heilung, Regeneration, Gift | `livingScytheHealsTheWielder` |
| Reaper-Sensen | Kill heilt 0,5, Seelenstapel | `reaperScytheKillHealsAndStacksSouls` |
| Wahre Void-Rüstung (Set) | Stärke, Nachtsicht, 10 % Lebensraub | `trueVoidSetGivesStrengthNightVisionAndLifeSteal` |
| Wahre Celestial-Rüstung (Set) | Tempo, Sprungkraft, 60 % weniger Fallschaden (echter Sturz, verwundbarer Testspieler) | `trueCelestialSetGivesSpeedJumpAndSoftFalls` |
| Wahre Lebensrüstung (Set) | Resistenz, 12 % Dornen (echter Zombie-Treffer, verwundbarer Testspieler) | `trueLivingSetGivesResistanceAndThorns` |
| Pfadkronen (Void, Celestial, Living) | Aura nur mit passendem Pfad | `pathCrownsGiveTheirAuraOnlyOnTheirPath` |
| Bärenklauen-Halskette | Berserk unter 30 % Leben | `bearclawNecklaceBerserksUnderThirtyPercent` |
| Elastizität, Goldener Fluss, Reaper-Mal | Tempo / weicher Fall, Glück / löscht Feuer, Schaden | `ownPotionEffectsWork` |
| Void-Kristallhelm | Schutz unter 35 % (Absorption II, Resistenz), Abklingzeit | `voidCrystalHelmetGuardsBelow35Percent` |
| Lebens-Kristallhelm | Schutz unter 40 % (Regeneration, Absorption), mit Wurzelsturm-Stiefeln Resistenz | `livingCrystalHelmetGuardsAndPairsWithRootBoots` |
| Wurzelsturm-Stiefel | auf Naturblöcken Tempo und Sprungkraft, mit Helm Wurzelheilung, weicher Fall, taut Frost | `rootBootsOnNaturalBlocksFallsAndFrost` |
| Schleimreaktor-Brustpanzer | Elastizität, Goldener Fluss, Feuerschutz, Notschutz unter 40 %, Set mit Krone (Eile, Resistenz, Stärke) | `slimeReactorElasticityGuardAndCrownSet` |
| Verderbte Kristall-Beinschienen | unter Tage Tempo und Eile, Kristallschutz, Schwarm-Aura, Silberfische verlieren dich; Set mit Reaktor (Eile II, Resistenz, Heilung, stärkerer Schutz) | `corruptedLeggingsUndergroundGuardAndSwarmAura`, `corruptedLeggingsSetBonusWithReactor` |
| King-Slime-Krone | Goldener Fluss, Tempo, Sprung, Schutz unter 30 %, Aura (Langsamkeit II, Schwäche), Schleime gehorchen | `kingSlimeCrownAuraGuardAndObedientSlimes` |
| Netherit-Königskrone | Resistenz, Tempo, Sprung II, Schutz unter 40 %, Feuer aus, Verwelken weg | `netheriteKingsCrownIsStronger` |
| Ausbalancierte Krone | Resistenz II, Tempo II, Eile II, Nachtsicht, Notschutz, Verwelken weg | `balancedCrownAuraAndGuard` |
| Balance-Rüstung (Set) | Resistenz, Eile II, Tempo, alle 6 s ein Herz (Tooltip präzisiert) | `armorOfBalanceFullSetBonus` |
| Pfad-Talismane | Stärke / Tempo / Regeneration nur auf dem eigenen Pfad, ohne Lücke | `talismansWorkOnTheirPathAndLastTheWholeInterval` |
| Hasenform (Hexe) | klein, kann nicht angreifen und nichts benutzen, endet beim Tod | `rabbitFormShrinksAndDisarmsUntilDeath` |
| Todesmal (Verzauberung) | markierte Feinde nehmen 10/20/30 % mehr Schaden | `deathMarkMakesMarkedEnemiesTakeMore` |
| Braurezepte | Elastizität (+ lang), Goldener Fluss (+ stark) | `brewingRecipesMakeTheOwnPotions` |

Behobene Fehler: «Kein Rückstoss» der Schleimkern-Schwerter war im Code nicht umgesetzt (jetzt
`SlimeCoreKnockbackHandler`); der Tooltip des Wahren Himmelsschwerts versprach Rückstoss und Eile II, der Code gibt
Schnelligkeit (Tooltip an den Code angepasst).
Zweite Runde: Die Pfad-Talismane wirkten nur 30 von 100 Ticks (Handler alle 100 Ticks, Effekt 30 Ticks), jetzt
120 Ticks. Das Todesmal gab den Bonus jedem Treffer der verzauberten Waffe, ob markiert oder nicht, und anderen
Angreifern keinen; jetzt nehmen markierte Feinde von jedem Angreifer mehr Schaden, wie die Beschreibung sagt. Der
Celestial-Talisman hiess auf Deutsch «Eile I», gibt aber Schnelligkeit; die Balance-Rüstung nennt ihren Set-Bonus jetzt.

Nicht per GameTest belegt: Nachtsicht der Helme und Beinschienen bei Dunkelheit (Lichtstufe im Testgelände nicht
steuerbar), Sprint- und Schleich-Bewegungen, Partikel und Geräusche, die Item-Anziehung der Kronen, das Aufdecken
verborgener Verderbnis durch die Beinschienen, und dass die Hexe die Hasenform tatsächlich zaubert.

## Pfad-Items und ihre Quellen

| Pfad | Item | Woher |
|---|---|---|
| Void | `awakened_void_crystal` | Code: AwakenedCrystalHandler |
| Void | `corrupted_chitin` | Code: CorruptedSilverfishEntity |
| Void | `corrupted_crystal` | Rezept (Repath): corrupted_crystal |
| Void | `corrupted_crystal_leggings` | Schmiedetisch (Repath): corrupted_crystal_leggings; Schmiedetisch (Repath): corrupted_crystal_leggings_smithing |
| Void | `corrupted_shard` | Code: CorruptedSilverfishEntity |
| Void | `corrupted_silverfish_spawn_egg` | **keine Quelle** |
| Void | `corruption_resonator` | Rezept (Repath): corruption_resonator |
| Void | `dark_crystal` | Rezept (Repath): dark_crystal |
| Void | `royal_void_crown` | Rezept (Repath): royal_void_crown |
| Void | `soul_codex` | Code: CodexLootModifier; Rezept (Repath): soul_codex |
| Void | `soul_compass` | Rezept (Repath): soul_compass |
| Void | `soul_container` | Rezept (Repath): soul_container |
| Void | `soul_crystal` | Code: ScytheCraftHandler; Rezept (Repath): soul_crystal |
| Void | `soul_endermite_spawn_egg` | **keine Quelle** |
| Void | `soul_fragment` | Code: CelestialSlimeEntity; Code: SoulEndermite; Code: VoidReaperEntity; Loot: void_shrine |
| Void | `true_void_boots` | Schmiedetisch (Repath): true_void_boots_smithing |
| Void | `true_void_chestplate` | Schmiedetisch (Repath): true_void_chestplate_smithing |
| Void | `true_void_helmet` | Schmiedetisch (Repath): true_void_helmet_smithing |
| Void | `true_void_leggings` | Schmiedetisch (Repath): true_void_leggings_smithing |
| Void | `true_void_sword` | Schmiedetisch (Repath): true_void_sword_smithing |
| Void | `true_void_template` | Code: AllegianceAltarBlock; Loot: slime_cave; Loot: void_shrine |
| Void | `void_altar` | Code (Block in der Welt): TrueCrownCraftHandler; Loot: void_altar |
| Void | `void_core` | Code: VoidReaperEntity; Rezept (Repath): void_core |
| Void | `void_crystal` | Code: VoidReaperEntity |
| Void | `void_crystal_helmet` | Schmiedetisch (Repath): void_crystal_helmet_smithing |
| Void | `void_fragment_block` | Code (Block in der Welt): SlimeCaveFeature; Code (Block in der Welt): VoidShrineFeature; Code: EnderSlimeEntity; Loot: slime_cave; Loot: void_fragment_block; Loot: void_shrine |
| Void | `void_reaper_king` | Code: AllegianceAltarBlock; Rezept (Repath): royal_void_crown_combat |
| Void | `void_schleimball` | Code: CelestialSlimeEntity; Code: EnderSlimeEntity |
| Void | `void_slime_core_sword` | Schmiedetisch (Repath): void_slime_core_sword_smithing |
| Void | `void_summoner` | Rezept (Repath): void_summoner |
| Void | `void_talisman` | Code: EnderSlimeEntity; Loot: slime_cave; Loot: void_shrine; Rezept (Repath): void_talisman |
| Void | `void_vitality_template` | Code: VoidReaperEntity |
| Void | `voidbound_axe` | Schmiedetisch (Repath): voidbound_axe_smithing |
| Void | `voidbound_hoe` | Schmiedetisch (Repath): voidbound_hoe_smithing |
| Void | `voidbound_pickaxe` | Schmiedetisch (Repath): voidbound_pickaxe_smithing |
| Void | `voidbound_scythe` | Code: VoidReaperEntity; Rezept (Repath): voidbound_scythe; Schmiedetisch (Repath): voidbound_scythe_smithing |
| Void | `voidbound_shield` | Schmiedetisch (Repath): voidbound_shield_smithing |
| Void | `voidbound_shovel` | Schmiedetisch (Repath): voidbound_shovel_smithing |
| Celestial | `awakened_celestial_crystal` | Rezept (Repath): awakened_celestial_crystal |
| Celestial | `celestial_aether_block` | Code (Block in der Welt): CelestialSpireFeature; Code (Block in der Welt): SlimeCaveFeature; Code: CelestialSlimeEntity; Loot: celestial_aether_block; Loot: celestial_spire; Loot: slime_cave |
| Celestial | `celestial_altar` | Code (Block in der Welt): TrueCrownCraftHandler; Loot: celestial_altar |
| Celestial | `celestial_axe` | Schmiedetisch (Repath): celestial_axe_smithing |
| Celestial | `celestial_crystal` | Code: CelestialSlimeEntity |
| Celestial | `celestial_hoe` | Schmiedetisch (Repath): celestial_hoe_smithing |
| Celestial | `celestial_pickaxe` | Schmiedetisch (Repath): celestial_pickaxe_smithing |
| Celestial | `celestial_scythe` | Schmiedetisch (Repath): celestial_scythe_smithing |
| Celestial | `celestial_shield` | Schmiedetisch (Repath): celestial_shield_smithing |
| Celestial | `celestial_shovel` | Schmiedetisch (Repath): celestial_shovel_smithing |
| Celestial | `celestial_slime_core_sword` | Schmiedetisch (Repath): celestial_slime_core_sword_smithing |
| Celestial | `celestial_slime_spawn_egg` | **keine Quelle** |
| Celestial | `celestial_talisman` | Code: CelestialSlimeEntity; Loot: celestial_spire; Loot: slime_cave; Rezept (Repath): celestial_talisman |
| Celestial | `celestial_vitality_template` | Code: CelestialSlimeEntity |
| Celestial | `god_king` | Code: AllegianceAltarBlock; Rezept (Repath): royal_celestial_crown_combat |
| Celestial | `royal_celestial_crown` | Rezept (Repath): royal_celestial_crown |
| Celestial | `true_celestial_boots` | Schmiedetisch (Repath): true_celestial_boots_smithing |
| Celestial | `true_celestial_chestplate` | Schmiedetisch (Repath): true_celestial_chestplate_smithing |
| Celestial | `true_celestial_helmet` | Schmiedetisch (Repath): true_celestial_helmet_smithing |
| Celestial | `true_celestial_leggings` | Schmiedetisch (Repath): true_celestial_leggings_smithing |
| Celestial | `true_celestial_sword` | Schmiedetisch (Repath): true_celestial_sword_smithing |
| Celestial | `true_celestial_template` | Code: AllegianceAltarBlock; Loot: celestial_spire; Loot: slime_cave |
| Living | `awakened_living_crystal` | Code: LivingRaidHandler |
| Living | `living_altar` | Code (Block in der Welt): TrueCrownCraftHandler; Loot: living_altar |
| Living | `living_axe` | Schmiedetisch (Repath): living_axe_smithing |
| Living | `living_axolotl_spawn_egg` | **keine Quelle** |
| Living | `living_bat_spawn_egg` | **keine Quelle** |
| Living | `living_boss_spawn_egg` | **keine Quelle** |
| Living | `living_core` | Code: LivingBossEntity |
| Living | `living_crystal` | Loot: living_crystal_block; Loot: living_grove; Loot: slime_cave; Rezept (Repath): living_crystal |
| Living | `living_crystal_block` | Code (Block in der Welt): LivingGroveFeature; Code (Block in der Welt): SlimeCaveFeature; Code: LivingBossEntity; Loot: living_crystal_block; Loot: living_grove; Loot: slime_cave |
| Living | `living_crystal_helmet` | Rezept (Repath): living_crystal_helmet |
| Living | `living_glow_squid_spawn_egg` | **keine Quelle** |
| Living | `living_hoe` | Schmiedetisch (Repath): living_hoe_smithing |
| Living | `living_king` | Code: AllegianceAltarBlock; Rezept (Repath): royal_living_crown_combat |
| Living | `living_ocelot_spawn_egg` | **keine Quelle** |
| Living | `living_pickaxe` | Schmiedetisch (Repath): living_pickaxe_smithing |
| Living | `living_polar_bear_spawn_egg` | **keine Quelle** |
| Living | `living_root_boots` | Rezept (Repath): living_root_boots |
| Living | `living_scythe` | Schmiedetisch (Repath): living_scythe_smithing |
| Living | `living_shield` | Schmiedetisch (Repath): living_shield_smithing |
| Living | `living_shovel` | Schmiedetisch (Repath): living_shovel_smithing |
| Living | `living_squid_spawn_egg` | **keine Quelle** |
| Living | `living_talisman` | Code: LivingBossEntity; Loot: living_grove; Loot: slime_cave; Rezept (Repath): living_talisman |
| Living | `living_tissue` | Code: LivingBossEntity; Code: LivingDropsHandler; Code: WebCaveSpiderEntity |
| Living | `nature_crystal` | Code: CoralDrownedEntity; Code: LivingBossEntity; Code: WitchBossEntity |
| Living | `royal_living_crown` | Rezept (Repath): royal_living_crown |
| Living | `true_living_axe` | Schmiedetisch (Repath): true_living_axe_smithing |
| Living | `true_living_boots` | Schmiedetisch (Repath): true_living_boots_smithing |
| Living | `true_living_chestplate` | Schmiedetisch (Repath): true_living_chestplate_smithing |
| Living | `true_living_helmet` | Schmiedetisch (Repath): true_living_helmet_smithing |
| Living | `true_living_leggings` | Schmiedetisch (Repath): true_living_leggings_smithing |
| Living | `true_living_template` | Code: AllegianceAltarBlock; Loot: living_grove; Loot: slime_cave |
| Balance | `armor_of_balance_boots` | Schmiedetisch (Repath): armor_of_balance_boots_smithing |
| Balance | `armor_of_balance_chestplate` | Schmiedetisch (Repath): armor_of_balance_chestplate_smithing |
| Balance | `armor_of_balance_helmet` | Schmiedetisch (Repath): armor_of_balance_helmet_smithing |
| Balance | `armor_of_balance_leggings` | Schmiedetisch (Repath): armor_of_balance_leggings_smithing |
| Balance | `balance_axe` | Schmiedetisch (Repath): balance_axe_from_void_smithing; Schmiedetisch (Repath): balance_axe_smithing |
| Balance | `balance_catalyst` | Rezept (Repath): balance_catalyst |
| Balance | `balance_hoe` | Schmiedetisch (Repath): balance_hoe_from_void_smithing; Schmiedetisch (Repath): balance_hoe_smithing |
| Balance | `balance_pickaxe` | Schmiedetisch (Repath): balance_pickaxe_from_void_smithing; Schmiedetisch (Repath): balance_pickaxe_smithing |
| Balance | `balance_scythe` | Schmiedetisch (Repath): balance_scythe_from_celestial_smithing; Schmiedetisch (Repath): balance_scythe_smithing |
| Balance | `balance_shield` | Schmiedetisch (Repath): balance_shield_from_void_smithing; Schmiedetisch (Repath): balance_shield_smithing |
| Balance | `balance_shovel` | Schmiedetisch (Repath): balance_shovel_from_void_smithing; Schmiedetisch (Repath): balance_shovel_smithing |
| Balance | `balance_slime_core_sword` | Schmiedetisch (Repath): balance_slime_core_sword_from_void_smithing; Schmiedetisch (Repath): balance_slime_core_sword_smithing |
| Balance | `balance_upgrade_template` | Code: KingSlimeEntity |
| Balance | `royal_balance_crown` | Rezept (Repath): royal_balance_crown |
| Balance | `true_crown` | Rezept (Repath): royal_balance_crown_combat; Rezept (Repath): true_crown |

Items ohne Quelle (ohne Spawn-Eier): keine
