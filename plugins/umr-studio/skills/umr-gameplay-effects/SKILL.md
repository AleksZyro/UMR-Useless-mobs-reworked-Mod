---
name: umr-gameplay-effects
description: Implement and verify UMR mob abilities, attack timing, particles, sounds and client/server boundaries in the actual Forge mod; use for gameplay changes that accompany a model candidate.
---

# UMR gameplay and effects

Gameplay is real mod development, not a Blender effect. Work against the actual Java sources and registries in this repository and keep rendering classes client-only.

## Workflow

1. Run the project truth check and inspect the exact entity, renderer, registry and network classes before editing.
2. Describe the ability contract: trigger, server authority, cooldown, damage/effect, particles, sounds, synchronization, cleanup and failure behaviour.
3. Implement authoritative state changes on the logical server. Send only the data required for client visuals; do not load client classes on a dedicated server.
4. Register sounds, particles, attributes, spawn data and items through the existing project patterns. Do not create fake toast-only or prompt-only behaviour.
5. Add focused unit/GameTests for timing, cooldown, effect application, entity removal and packet validation. Use the real Forge client for visual timing.
6. Run the narrowest meaningful Gradle task, then broaden to `clean build` when registry or runtime contracts are affected.

## Evidence gate

Record code paths, tests, client captures and relevant log excerpts in the candidate manifest. A successful compile does not prove that the attack hits at the visible contact time or that multiple mobs remain stable.

## Safety

Do not modify model or texture resources from this stage. Preserve user changes, do not add dependencies or paid services without explicit approval, and stop if the active loader/version differs from `gradle.properties`.

## Handoff

Report what works on the server, what is only client-visual, the exact test command and any remaining manual client check. Set the stage to `passed` only after evidence files are stored.
