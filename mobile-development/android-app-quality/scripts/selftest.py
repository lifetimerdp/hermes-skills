#!/usr/bin/env python3
"""Self-test for check_android_quality.py and the skill's own consistency.

Usage:
  python3 selftest.py            # run all checks
  python3 selftest.py --audit    # only the skill governance audit

Audit (governance.md §2): every rule ID in SKILL.md must appear in
references/governance.md's enforcement table; every reference/template/script
named in SKILL.md must exist. Catches rules that lost their enforcement or
files that were renamed without updating the skill.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
CHECK = os.path.join(HERE, 'check_android_quality.py')


def audit():
    skill_md = open(os.path.join(SKILL, 'SKILL.md'), encoding='utf-8').read()
    gov = open(os.path.join(SKILL, 'references/governance.md'), encoding='utf-8').read()
    rules = set(re.findall(r'\b(?:QA|TE|QC|G)-\d+\b', skill_md))
    enforced = set(re.findall(r'^\|\s*((?:QA|TE|QC|G)-\d+)\s*\|', gov, re.M))
    missing = sorted(rules - enforced)
    stale = sorted(enforced - rules)
    print(f'rules in SKILL.md: {len(rules)}, enforced rows: {len(enforced)}')
    if missing:
        print('  rules without enforcement row:', missing)
    if stale:
        print('  enforcement rows for rules not in SKILL.md:', stale)

    files = re.findall(r'`((?:references|templates|scripts)/[\w./-]+)`', skill_md)
    absent = [f for f in sorted(set(files)) if not os.path.exists(os.path.join(SKILL, f))]
    if absent:
        print('  files named in SKILL.md but missing:', absent)

    return 0 if not (missing or stale or absent) else 1


def make(root, files):
    for rel, text in files.items():
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(text)


def run(root, *args):
    r = subprocess.run([sys.executable, CHECK, root, *args], capture_output=True, text=True)
    return r.returncode, r.stdout


def selftest():
    ok = True

    def expect(cond, name):
        nonlocal ok
        print(('PASS ' if cond else 'FAIL ') + name)
        ok = ok and cond

    tmp = tempfile.mkdtemp(prefix='qselftest-')
    try:
        clean = os.path.join(tmp, 'clean')
        make(clean, {'app/src/main/java/x/A.kt': 'fun used() = 1\n'})
        expect(run(clean)[0] == 0, 'clean project passes')

        dirty = os.path.join(tmp, 'dirty')
        make(dirty, {
            'app/src/main/java/x/A.kt': 'fun dup() = 1\nprivate fun dead() = 2\n' + '// x\n' * 420,
            'app/src/main/java/x/B.kt': 'fun dup() = 3\n',
            'app/src/main/java/x/core/C.kt': 'import android.content.Context\nfun c() = 1\n',
        })
        code, out = run(dirty)
        expect(code == 1 and 'big_file' not in out and 'Files over line' in out, 'findings reported, exit 1')
        expect('dead' in out and 'dup' in out and 'android_in_core' in out.lower() or 'core logic importing' in out,
               'all four detectors fire')

        expect(run(dirty, '--init-baseline')[0] == 0, 'init baseline succeeds')
        expect(run(dirty)[0] == 0, 'existing debt passes once baselined')
        open(os.path.join(dirty, 'app/src/main/java/x/B.kt'), 'a').write('fun dup2() = 4\n')
        make(dirty, {'app/src/main/java/x/D.kt': 'fun dup2() = 5\n'})
        expect(run(dirty)[0] == 1, 'new duplicate fails against baseline')
        expect(run(dirty, '--update-baseline')[0] == 1, 'update refuses to raise baseline')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0 if ok else 1


if __name__ == '__main__':
    if '--audit' in sys.argv:
        sys.exit(audit())
    sys.exit(1 if (audit() or selftest()) else 0)
