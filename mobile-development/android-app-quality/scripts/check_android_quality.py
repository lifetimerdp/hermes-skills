#!/usr/bin/env python3
"""Static quality checks for an Android/Kotlin project. Stdlib only, read-only
except for the baseline file it writes on --init-baseline / --update-baseline.

Usage:
  python3 check_android_quality.py [project_root] [--max-lines=400]
      Fail (exit 1) when findings exist. Without a baseline this is the strict mode.
  python3 check_android_quality.py [project_root] --init-baseline
      Record current counts into .quality-baseline.json (once, on adoption).
  python3 check_android_quality.py [project_root] --update-baseline
      Lower the baseline to current counts. Refuses to raise it.

Findings:
  big_file        main source file over the line ceiling (QA-5)
  dead_private    private declaration never used in its file (QA-3)
  duplicate_fun   top-level function with the same name in several files (QA-6)
  android_in_core core/ file importing android.* (TE-1)
With a baseline present, only counts ABOVE the baseline fail (ratchet).
"""
import collections
import json
import os
import re
import sys

BASELINE_NAME = '.quality-baseline.json'
DECL = re.compile(
    r'^(?:@Composable\s+)?(private)\s*(?:suspend\s+)?(?:inline\s+)?'
    r'(fun|val|var|class|object)\s+(?:<[^>\n]+>\s*)?([A-Za-z_]\w*)', re.M)
FUN = re.compile(
    r'^(?:@Composable\s+)?(?:private\s+|internal\s+)?fun\s+(?:<[^>\n]+>\s*)?([A-Za-z_]\w*)\s*\(', re.M)
ANDROID_IMPORT = re.compile(r'^import\s+android[.\w]*', re.M)

TITLES = {
    'big_file': 'Files over line ceiling',
    'duplicate_fun': 'Same top-level function name in several files',
    'dead_private': 'Private declarations never used in their file',
    'android_in_core': 'core logic importing android.*',
}


def scan(root, max_lines):
    files = []
    for dp, dn, fs in os.walk(root):
        dn[:] = [d for d in dn if d not in ('build', '.git', '.gradle', '.idea')]
        files += [os.path.join(dp, f) for f in fs if f.endswith('.kt')]
    norm = lambda f: f.replace(os.sep, '/')
    main_files = [f for f in files if '/src/main/' in norm(f)] or files
    src = {}
    for f in files:
        try:
            src[f] = open(f, encoding='utf-8', errors='replace').read()
        except OSError:
            pass
    rel = lambda f: os.path.relpath(f, root)
    out = collections.defaultdict(list)

    for f in main_files:
        n = src[f].count('\n') + 1
        if n > max_lines:
            out['big_file'].append(f'{rel(f)}: {n} lines (max {max_lines})')

    # Only `private` is judged per file; internal/public declarations are
    # called from other files and tests, so flagging them is mostly noise.
    for f in main_files:
        s = src[f]
        for m in DECL.finditer(s):
            name = m.group(3)
            if len(re.findall(r'\b' + re.escape(name) + r'\b', s)) <= 1:
                out['dead_private'].append(f'{rel(f)}:{s[:m.start()].count(chr(10)) + 1} {name}')

    owners = collections.defaultdict(set)
    for f in main_files:
        for m in FUN.finditer(src[f]):
            owners[m.group(1)].add(f)
    for name, fs in sorted(owners.items()):
        if len(fs) > 1:
            out['duplicate_fun'].append(f'{name}: ' + ', '.join(sorted(rel(x) for x in fs)))

    for f in main_files:
        p = norm(f)
        if '/core/' in p and ANDROID_IMPORT.search(src[f]):
            out['android_in_core'].append(rel(f))

    return {k: sorted(out.get(k, [])) for k in TITLES}


def main():
    root = '.'
    max_lines = 400
    mode = 'strict'
    for a in sys.argv[1:]:
        if a == '--init-baseline':
            mode = 'init'
        elif a == '--update-baseline':
            mode = 'update'
        elif a.startswith('--max-lines='):
            max_lines = int(a.split('=', 1)[1])
        elif not a.startswith('--'):
            root = a
    found = scan(root, max_lines)
    counts = {k: len(v) for k, v in found.items()}
    bpath = os.path.join(root, BASELINE_NAME)

    for k, title in TITLES.items():
        print(f'== {title}: {counts[k]}')
        for it in found[k]:
            print('  -', it)

    if mode in ('init', 'update'):
        old = None
        if os.path.exists(bpath):
            try:
                old = json.load(open(bpath, encoding='utf-8'))
            except (OSError, ValueError):
                old = None
        if mode == 'update' and old is not None:
            raised = [k for k in TITLES if counts[k] > old.get(k, 0)]
            if raised:
                print('Refused: baseline may only shrink. Above baseline:', ', '.join(
                    f'{k} {old.get(k, 0)}->{counts[k]}' for k in raised))
                sys.exit(1)
        with open(bpath, 'w', encoding='utf-8') as fh:
            json.dump(counts, fh, indent=2, sort_keys=True)
        print(f'Baseline written: {bpath} {counts}')
        sys.exit(0)

    if os.path.exists(bpath):
        try:
            base = json.load(open(bpath, encoding='utf-8'))
        except (OSError, ValueError):
            base = None
        if base is not None:
            regressed = [k for k in TITLES if counts[k] > base.get(k, 0)]
            for k in regressed:
                print(f'REGRESSION {k}: {base.get(k, 0)} -> {counts[k]} (below baseline lowered? no)')
            print(f'Baseline: {bpath}; regressed categories: {len(regressed)}')
            sys.exit(1 if regressed else 0)

    total = sum(counts.values())
    print(f'Total findings: {total} (no baseline: strict mode)')
    sys.exit(1 if total else 0)


if __name__ == '__main__':
    main()
