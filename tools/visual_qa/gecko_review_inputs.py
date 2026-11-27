"""Retain exact pre-run authoring inputs and verify post-run built resources.

This is file provenance, not proof of which bytes the GPU loaded.
"""
import argparse
import hashlib
import json
from pathlib import Path

RUNTIME_FILES = [('geo', 'ocelot.geo.json'),
                 ('animations', 'ocelot.animation.json'),
                 ('textures', 'ocelot.png')]
NAMES = ['ocelot.bbmodel'] + [name for _, name in RUNTIME_FILES]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def runtime_files(mob):
    if mob not in ('ocelot','rooted_husk'): raise ValueError('Unsupported pilot')
    return [('geo',mob+'.geo.json'),('animations',mob+'.animation.json'),('textures',mob+'.png')]


def capture(source, archive, *, mob='ocelot'):
    names=[mob+'.bbmodel']+[name for _,name in runtime_files(mob)]
    contents = {name: (Path(source)/name).read_bytes() for name in names}
    archive = Path(archive)
    archive.mkdir(exist_ok=False)
    for name, data in contents.items():
        with (archive/name).open('xb') as stream:
            stream.write(data)
    with (archive/'manifest.json').open('x') as stream:
        json.dump({name: digest(data) for name, data in contents.items()}, stream, indent=2)


def audit_archive(archive):
    archive = Path(archive)
    manifest = json.loads((archive/'manifest.json').read_text())
    mob=next((m for m in ('ocelot','rooted_husk') if set(manifest)=={m+'.bbmodel',*[n for _,n in runtime_files(m)]}),None)
    if mob is None:
        raise ValueError('Unexpected archived input list')
    for name in manifest:
        if digest((archive/name).read_bytes()) != manifest[name]:
            raise ValueError('Archived input differs: '+name)
    return {'runtime_files': 3, 'hashes': manifest, 'mob':mob}


def verify_built(archive, built):
    result = audit_archive(archive)
    for folder, name in runtime_files(result['mob']):
        path = Path(built)/f'assets/usless_mobs/{folder}/qa/{name}'
        if digest(path.read_bytes()) != result['hashes'][name]:
            raise ValueError('Built input differs: '+name)
    with (Path(archive)/'built-verified.json').open('x') as stream:
        json.dump({'scope': 'post_run_build_bytes_not_gpu_load_proof', **result}, stream, indent=2)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['capture', 'verify-built', 'audit'])
    parser.add_argument('archive', type=Path)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--built', type=Path)
    parser.add_argument('--mob',choices=['ocelot','rooted_husk'],default='ocelot')
    args = parser.parse_args()
    if args.mode == 'capture':
        if args.source is None:
            parser.error('--source required')
        capture(args.source, args.archive,mob=args.mob)
    elif args.mode == 'verify-built':
        if args.built is None:
            parser.error('--built required')
        verify_built(args.archive, args.built)
    else:
        print(json.dumps(audit_archive(args.archive)))
