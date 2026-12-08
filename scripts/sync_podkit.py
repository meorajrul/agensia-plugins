#!/usr/bin/env python3
"""Vendor the shared podkit toolkit into the three harness skills.

Canonical sources live in shared/podkit/ (not shipped). Each skill gets a byte-identical copy so
a standalone skill export keeps working:

    shared/podkit/podkit.py                       -> <skill>/scripts/podkit.py
    shared/podkit/references/harness-lifecycle.md -> <skill>/references/harness-lifecycle.md
    shared/podkit/references/project-layout.md    -> <skill>/references/project-layout.md
    shared/podkit/assets/handover-template.html   -> <skill>/assets/handover-template.html
    shared/podkit/_vendor/**                      -> <skill>/scripts/_vendor/** (pure-Python PyYAML fallback)

Default writes the copies. `--check` writes nothing and exits 1 listing drift. A canonical file
that does not exist yet is skipped with a notice; in `--check` it only counts as drift when a
vendored copy exists without its source.
"""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'shared/podkit'
SKILLS = ['research-pod', 'spec-pod', 'make-pod']
PLUGIN = 'plugins/agensia-harness/skills'
FILES = {
    'podkit.py': 'scripts/podkit.py',
    'references/harness-lifecycle.md': 'references/harness-lifecycle.md',
    'references/project-layout.md': 'references/project-layout.md',
    'assets/handover-template.html': 'assets/handover-template.html',
}


def vendor_files(root):
    """Every file under shared/podkit/_vendor (no bytecode), mapped to its scripts/_vendor target."""
    base = root / SOURCE / '_vendor'
    if not base.is_dir():
        return {}
    return {'_vendor/' + p.relative_to(base).as_posix(): 'scripts/_vendor/' + p.relative_to(base).as_posix()
            for p in sorted(base.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ('.pyc', '.pyo')}


def plan(root):
    """Yield (source, target, source_exists) for every vendored file."""
    files = dict(FILES)
    files.update(vendor_files(root))
    for skill in SKILLS:
        for src, dst in files.items():
            yield root / SOURCE / src, root / PLUGIN / skill / dst, (root / SOURCE / src).is_file()


def sync(root=ROOT, check=False):
    """Copy (or check) every file. Returns (drifted relative paths, notices)."""
    root = Path(root)
    drift, notices = [], []
    for src, dst, exists in plan(root):
        name = dst.relative_to(root).as_posix()
        if not exists:
            if dst.exists():
                drift.append(name + ' (vendored copy has no canonical source)')
            else:
                notices.append('skipped %s: canonical source %s not present yet' % (name, src.relative_to(root).as_posix()))
            continue
        data = src.read_bytes()
        if not dst.exists() or dst.read_bytes() != data:
            drift.append(name)
            if not check:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
    return drift, notices


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--check', action='store_true', help='report drift without writing; exit 1 when found')
    args = ap.parse_args()
    drift, notices = sync(check=args.check)
    for n in notices:
        print('notice:', n)
    if args.check:
        if drift:
            raise SystemExit('Vendored podkit files are out of date (run python3 scripts/sync_podkit.py):\n  ' + '\n  '.join(drift))
        print('PASS: vendored podkit files match shared/podkit')
    else:
        print('Updated %d vendored file(s)' % len(drift))
        for d in drift:
            print('  wrote', d)
