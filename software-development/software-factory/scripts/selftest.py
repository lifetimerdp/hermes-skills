#!/usr/bin/env python3
"""Proves check_factory catches problems. Run: python3 scripts/selftest.py"""
import shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "check_factory.py"

PRODUCT = """# Product — Demo

Profile: P3 (Mobile app, offline-first) · Seed: 2026-01-01 · Owner: someone
Mode: lite

## Requirement sentences

1. A person records daily notes on the phone and reads them back after a restart.

## Capabilities

| ID | status | why | DR |
|---|---|---|---|
| C-UI-MOBILE | required | the app | DR1 |
| C-UX | required | flows | DR1 |
| C-A11Y | required | mobile | DR1 |
| C-DATA-LOCAL | required | saved notes | DR2 |
| B-SECURITY | required | baseline | |
| B-TESTING | required | baseline | |
| B-DOCS | required | baseline | |
| B-RELEASE | required | baseline | |
| B-OBSERVABILITY | required | baseline | |
| C-RELEASE | required | apk | DR9 |
| C-DIST-OFFSTORE | required | sideload | DR9 |
| C-PAYMENT | not_needed | free | DR13 |

## Baseline answers

- How shipped: sideload APK
- Verify type: local
- Errors logged to: app files dir
- What the user can delete, and how: delete all notes from settings
- Can data be lost? What restores it: phone loss; export to file
- Running cost: $0
"""

PLAN = """# Plan — Demo

| # | Task | Covers | Level | Verify command | Done when |
|---|---|---|---|---|---|
| 1 | note store | C-DATA-LOCAL | T1 | `pytest -q` | 3 tests pass |
| 2 | notes screen | C-UI-MOBILE | T2 | `./gradlew assembleDebug` | apk built |
"""

VERIFY = """# Verify — Demo

| Gate | Command / run | Result | Evidence |
|---|---|---|---|
| G1 plan | docs/plan.md | PASS | file exists |
| G3 T1 | `pytest -q` | PASS | exit 0, 3 passed |
| G4 build | `./gradlew assembleDebug` | PASS | apk produced |
| G5 review | fresh subagent | PASS | no findings |

## Skipped gates

none

## G6 audit answers

1. Required capabilities with evidence: C-DATA-LOCAL via 3 tests
2. Error paths handled: empty input, disk full
3. Data survives restart; restore tested: test kills repo, reloads
4. Privacy/security answered; no secrets committed: local only
5. Revert path: reinstall previous apk
6. README install+run tested from clean: yes
7. Known gaps for the owner: no sync
"""


def run(files, *flags):
    d = Path(tempfile.mkdtemp(dir=str(HERE)))
    try:
        for rel, text in files.items():
            f = d / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
        p = subprocess.run([sys.executable, str(SCRIPT), str(d), *flags],
                           capture_output=True, text=True)
        return p.returncode, p.stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)


def main():
    fails = []
    def expect(name, cond, out):
        print(("PASS " if cond else "FAIL ") + name)
        if not cond:
            fails.append(f"{name}: {out}")

    full = {"docs/product.md": PRODUCT, "docs/plan.md": PLAN, "docs/verify.md": VERIFY}
    rc, out = run(full)
    expect("valid lite project passes", rc == 0, out)
    rc, out = run(full, "--claim-done")
    expect("claim-done passes when all gates PASS", rc == 0, out)

    # placeholders from the templates themselves must fail
    tpl = Path(__file__).resolve().parent.parent / "templates"
    rc, out = run({"docs/product.md": (tpl / "product.md").read_text(),
                   "docs/plan.md": (tpl / "plan.md").read_text(),
                   "docs/verify.md": (tpl / "verify.md").read_text()})
    expect("untouched templates fail", rc != 0, out)

    rc, out = run({k: v for k, v in full.items() if k != "docs/product.md"})
    expect("missing product fails", rc != 0 and "G0" in out, out)

    bad_cap = PRODUCT.replace("| C-UX | required | flows | DR1 |\n", "")
    rc, out = run({**full, "docs/product.md": bad_cap})
    expect("DR1 (UI without C-UX) fails", rc != 0 and "DR1" in out, out)

    bad_dr = PRODUCT + "\n"
    bad_dr = bad_dr.replace("| C-PAYMENT | not_needed | free | DR13 |",
                            "| C-PAYMENT | not_needed | free | DR13 |\n| C-AI | required | chatbot | DR14 |")
    rc, out = run({**full, "docs/product.md": bad_dr})
    expect("DR14 (C-AI without eval+cost) fails", rc != 0 and "C-AI-EVAL" in out, out)

    no_task_verify = PLAN.replace("`pytest -q`", "").replace("| 1 | note store | C-DATA-LOCAL | T1 |  | 3 tests pass |",
                                                            "| 1 | note store | C-DATA-LOCAL |  |  | 3 tests pass |")
    rc, out = run({**full, "docs/plan.md": no_task_verify})
    expect("task without verify command fails", rc != 0 and "G1" in out, out)

    fail_gate = VERIFY.replace("| G4 build | `./gradlew assembleDebug` | PASS |", "| G4 build | `./gradlew assembleDebug` | FAIL |")
    rc, out = run({**full, "docs/verify.md": fail_gate})
    expect("FAIL gate allowed before done-claim", rc == 0, out)
    rc, out = run({**full, "docs/verify.md": fail_gate}, "--claim-done")
    expect("FAIL gate blocks claim-done", rc != 0 and "CLAIM-DONE" in out, out)

    empty_evidence = VERIFY.replace("| G3 T1 | `pytest -q` | PASS | exit 0, 3 passed |", "| G3 T1 | `pytest -q` | PASS |  |")
    rc, out = run({**full, "docs/verify.md": empty_evidence})
    expect("gate without evidence fails", rc != 0 and "evidence" in out, out)

    full_mode = PRODUCT.replace("Mode: lite", "Mode: full")
    rc, out = run({**full, "docs/product.md": full_mode}, "--claim-done")
    expect("full mode without G6 blocks claim-done", rc != 0 and "G6" in out, out)

    print("ALL PASS" if not fails else f"{len(fails)} FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
