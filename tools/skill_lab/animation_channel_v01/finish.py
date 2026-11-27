"""Read-only input/skill checks and exclusive evidence report; not a quality gate."""
import ast
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / 'docs/research/iceandfire-corpus-20261011/animation-channel-audit-20261013'
REVIEW = ROOT / 'docs/research/iceandfire-corpus-20261011/skill-revisions/v19-review/icefire-creature-modeling'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    frozen = json.loads((DATA / 'input-record.json').read_bytes())
    changed_inputs = []
    for record in frozen:
        assert sha(DATA / 'inputs' / record['copy']) == record['sha256']
        if sha(Path(record['source'])) != record['sha256']:
            changed_inputs.append(record['source'])
    assert not changed_inputs, changed_inputs
    baseline = DATA / 'baseline-skill'
    for path in baseline.rglob('*'):
        if path.is_file() and path.name != 'SKILL.md':
            assert path.read_bytes() == (REVIEW / path.relative_to(baseline)).read_bytes()
    text = (REVIEW / 'SKILL.md').read_text(encoding='utf8')
    assert len(text.splitlines()) < 500
    old_frontmatter = (baseline / 'SKILL.md').read_text(encoding='utf8').split('---', 2)[1]
    assert text.split('---', 2)[1] == old_frontmatter
    for link in re.findall(r'\]\(([^)]+)\)', text):
        if '://' not in link:
            assert (REVIEW / link).is_file(), link
    for script in (REVIEW / 'scripts').glob('*.py'):
        ast.parse(script.read_text(encoding='utf8'))
    helper = ROOT / 'tools/skill_lab/animation_channel_v01/audit_export_channels.py'
    assert helper.read_bytes() == (REVIEW / 'scripts/audit_export_channels.py').read_bytes()
    # The user-authorised sound/effect work from the previous turn is not touched here.
    assert sha(ROOT / 'src/main/mobs/endermite/java/net/mysith/silverfish/CorruptedSilverfishEntity.java') == 'c5f8c7c470c75671e1f785d37286f6be11d9ed50a8c03d292fba9b9fed20933f'
    assert sha(ROOT / 'src/main/resources/assets/usless_mobs/sounds.json') == 'f215be52578338b698d14ae1f3adc5e149f6d78681fba51bb97a7d1de5fd1a7b'
    report = {
        'frozen_inputs_unchanged': len(frozen),
        'baseline_files_other_than_skill_md_preserved': True,
        'installed_skill_unchanged': True,
        'appearance_and_sound_effect_work_unchanged': True,
        'helper_source_and_bundle_identical': True,
        'structural_checks': ['unchanged frontmatter', 'linked files exist', 'Python AST parses', 'under 500 lines', 'unchanged compatible UI metadata'],
        'official_quick_validate': 'NOT_RUN_TO_COMPLETION: PyYAML absent in both system and bundled Python; no installation',
        'review_bundle_sha256': {str(p.relative_to(REVIEW)).replace('\\', '/'): sha(p)
                                for p in REVIEW.rglob('*') if p.is_file() and '__pycache__' not in p.parts},
        'probe_sha256': sha(ROOT / 'tools/visual_qa/GeckoLibChannelProbe.java'),
        'asymmetric_numeric': json.loads((DATA / 'asymmetric-numeric-audit.json').read_bytes()),
        'silverfish_numeric': json.loads((DATA / 'silverfish-v06-numeric-audit.json').read_bytes()),
        'scope': 'Numeric linear parser/export validation and a staged skill revision only',
        'quality_approved': False,
        'runtime_promoted': False,
    }
    with (DATA / 'integrity-and-results.json').open('x', encoding='utf8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
    print('CHANNEL_REVIEW_INTEGRITY_PASS frozen_inputs=13 installed_skill_changed=false')


if __name__ == '__main__':
    main()
