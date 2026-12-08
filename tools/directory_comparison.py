"""Read-only SHA-256 comparison. Never merges, deletes, or follows reparse points."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import stat


def compare_trees(left, right):
    left, right = Path(left), Path(right)
    for root in (left, right):
        if root.is_symlink() or (root.exists() and not root.is_dir()):
            raise ValueError(f'Comparison root must be a real directory: {root}')
        if root.exists() and getattr(root.stat(follow_symlinks=False), 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f'Comparison root must not be a reparse point: {root}')
    left, right = left.resolve(), right.resolve()
    if left == right or left in right.parents or right in left.parents:
        raise ValueError('Comparison roots must be distinct and non-nested')
    errors = []

    def inventory(root):
        files = {}
        def walk(directory):
            try:
                with os.scandir(directory) as entries:
                    for entry in entries:
                        path = Path(entry.path)
                        info = entry.stat(follow_symlinks=False)
                        if entry.is_symlink() or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                            errors.append(dict(path=str(path), reason='Reparse point not followed'))
                        elif entry.is_dir(follow_symlinks=False):
                            walk(path)
                        elif entry.is_file(follow_symlinks=False):
                            files[path.relative_to(root).as_posix()] = (info.st_size, info.st_mtime_ns)
            except OSError as error:
                errors.append(dict(path=str(directory), reason=str(error)))
        walk(root)
        return files

    left_files, right_files = inventory(left), inventory(right)
    differences = []
    equal = compared = total_bytes = 0
    digest = hashlib.sha256()

    def hash_file(path, original):
        with path.open('rb') as stream:
            before = os.fstat(stream.fileno())
            if (before.st_size, before.st_mtime_ns) != original:
                raise ValueError('File changed since enumeration')
            value = hashlib.file_digest(stream, 'sha256').hexdigest()
            after = os.fstat(stream.fileno())
            if (after.st_size, after.st_mtime_ns) != original:
                raise ValueError('File changed during hashing')
            return value

    for name in sorted(left_files.keys() & right_files.keys()):
        try:
            lh = hash_file(left / name, left_files[name])
            rh = hash_file(right / name, right_files[name])
            compared += 1
            total_bytes += left_files[name][0] + right_files[name][0]
            digest.update(json.dumps([name, lh, rh], ensure_ascii=True).encode() + b'\n')
            if lh == rh:
                equal += 1
            else:
                differences.append(dict(path=name, left_sha256=lh, right_sha256=rh,
                                        left_bytes=left_files[name][0], right_bytes=right_files[name][0]))
        except (OSError, ValueError) as error:
            errors.append(dict(path=name, reason=str(error)))
        if compared and compared % 5000 == 0:
            print(f'HASH_PROGRESS compared={compared}', flush=True)
    # Detect file additions/removals and timestamp/size changes during the run.
    if inventory(left) != left_files or inventory(right) != right_files:
        errors.append(dict(path='trees', reason='Directory metadata changed during comparison'))
    left_only = sorted(left_files.keys() - right_files.keys())
    right_only = sorted(right_files.keys() - left_files.keys())
    return dict(left=str(left), right=str(right), timestamp_utc=datetime.now(timezone.utc).isoformat(),
                left_files=len(left_files), right_files=len(right_files), compared_files=compared,
                equal_files=equal, different_files=len(differences), bytes_hashed=total_bytes,
                comparison_sha256=digest.hexdigest(), differences=differences,
                left_only=left_only, right_only=right_only, errors=errors, complete=not errors,
                bit_identical=not (errors or differences or left_only or right_only))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('left', type=Path)
    parser.add_argument('right', type=Path)
    parser.add_argument('report', type=Path)
    args = parser.parse_args()
    report = args.report.resolve()
    if any(root.resolve() == report or root.resolve() in report.parents for root in (args.left, args.right)):
        parser.error('Report must be outside both source trees')
    if report.exists():
        parser.error('Report already exists; never overwrite evidence')
    result = compare_trees(args.left, args.right)
    with report.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ('differences', 'errors', 'left_only', 'right_only')}, indent=2))
    raise SystemExit(0 if result['complete'] else 1)
