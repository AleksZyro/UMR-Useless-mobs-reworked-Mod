"""Mechanical history routing and exact tested-helper copy in the new review only."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / 'docs/research/iceandfire-corpus-20261011/skill-revisions/v15-review/icefire-creature-modeling'


def main():
    corpus = TARGET / 'references/corpus-patterns.md'
    assert hashlib.sha256(corpus.read_bytes()).hexdigest() == 'bdc3204296c9021ad260020bea31e2e3af8425d80c85bb80b160ecafb396be8c'
    old = corpus.read_text(encoding='utf8')
    before, history = old.split('## Forward-test record\n', 1)
    assert (TARGET / 'references/forward-test-evidence.md').read_text(encoding='utf8') == '# Historical forward-test evidence\n\n' + history
    before = before.replace('Revision: 12 October 2026.', 'Revision: 13 October 2026 (review candidate).', 1)
    old_sentence = '680 external Minecraft parents and procedural runtime surfaces are explicitly unmeasured.'
    assert before.count(old_sentence) == 1
    before = before.replace(old_sentence, 'Later primary-source parent and sprite resolution is recorded below; special-renderer and procedural runtime surfaces remain unmeasured.')
    addendum = '''
## Later primary-source resolution, not runtime baking

All 750 model-JSON identities have subsequently been traced through 774 concrete JSON nodes and 728 parent edges. The report resolves 285 nonempty literal element lists; it classifies 434 generated-sprite, 23 special-entity, four missing-parent and four no-literal cases separately. All 750 baked-quad counts remain unknown. Missing source parents/textures were not silently substituted.

For 433 of the 434 generated-sprite models, original PNG bytes and Minecraft 1.20.1 primary class semantics produced complete source element/face definitions. The remaining pixie-jar case lacks its actual jar_5 texture. The 388 present PNGs were fully decoded by two byte-equal decoders; there are no actual animation metadata files in this subset. The 14681 element and 15143 face definitions are not baked or camera-visible quads, nor an installable resource-pack export. Alpha exactly zero is transparent for this source span generator; do not generalise that boundary to an entity shader. Special renderers, Forge behaviour, runtime animation and FPS remain unexecuted.

Pinned evidence: parent report SHA256 `03476b262a1ddbeb74bc1a2673d747fb93bfc8a0f2b0ce53c5788926d4ada11a`; sprite report `6631c50bd60d0f4302d93cd8694d2502f9c96a3fc99035f5ca20134baecac4b7`. These later scoped guards are not a fresh full-3007-file or whole-texture-corpus rehash claim. Creature-style quality and generalisation remain unproven.

Read [historical forward-test evidence](forward-test-evidence.md) when evaluating earlier model/atlas/rig failures or the strength of validation claims. That preserved journal retains its original then-pending statements; later technical evidence does not rewrite read-time history.
'''
    corpus.write_text(before.rstrip() + '\n' + addendum, encoding='utf8')
    source = ROOT / 'tools/skill_lab/quad_adapter_v01/indexed_quad.py'
    raw = source.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == '1051ea81d754eb510b443650249b4837f20b3200a7798b5e326760ae1edbf463'
    with (TARGET / 'scripts/indexed_quad.py').open('xb') as stream:
        stream.write(raw)
    print('REVIEW_HISTORY_ROUTING_AND_EXACT_ADAPTER_COPY_PASS installed_and_active_project_skill_unchanged=true')


if __name__ == '__main__':
    main()
