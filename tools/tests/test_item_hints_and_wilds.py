"""Source-and-use hints (Shift tooltip, JEI info) and the core advancement tab stay consistent with the registry."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANG = ROOT / 'src/main/resources/assets/usless_mobs/lang'
WILDS = ROOT / 'src/main/resources/data/usless_mobs/advancements/wilds'


def _lang(code):
    return json.loads((LANG / f'{code}.json').read_text(encoding='utf-8'))


def _registered():
    java = (ROOT / 'src/main/java/com/Momik/usless_mobs/registry/ModItems.java').read_text(encoding='utf-8')
    return set(re.findall(r'(?:ITEMS\.register|registerBlockItem)\(\s*"([a-z0-9_]+)"', java))


def _entities():
    java = (ROOT / 'src/main/java/com/Momik/usless_mobs/registry/ModEntities.java').read_text(encoding='utf-8')
    return set(re.findall(r'ENTITY_TYPES\.register\(\s*"([a-z0-9_]+)"', java))


def test_hints_exist_in_both_languages_for_registered_items():
    de, en = _lang('de_de'), _lang('en_us')
    hints = {k for k in de if k.endswith('.hint')}
    assert len(hints) >= 25
    assert hints == {k for k in en if k.endswith('.hint')}
    items = _registered()
    for key in hints:
        assert key.split('.')[2] in items, key
        for text in (de[key], en[key]):
            assert all(len(line) <= 56 for line in text.split('\n')), (key, text)
    assert 'ß' not in ''.join(de.values())


def test_wilds_advancements_reference_real_items_entities_and_lang():
    de, en = _lang('de_de'), _lang('en_us')
    items, entities = _registered(), _entities()
    files = sorted(WILDS.glob('*.json'))
    assert len(files) == 16
    for path in files:
        adv = json.loads(path.read_text(encoding='utf-8'))
        text = json.dumps(adv)
        for ref in re.findall(r'usless_mobs:([a-z0-9_/]+)', text):
            if ref.startswith('wilds/'):
                assert (WILDS / f'{ref[6:]}.json').exists(), (path.name, ref)
            else:
                assert ref in items or ref in entities, (path.name, ref)
        for key in (adv['display']['title']['translate'], adv['display']['description']['translate']):
            assert key in de and key in en, key
        assert set(sum(adv['requirements'], [])) == set(adv['criteria'])
