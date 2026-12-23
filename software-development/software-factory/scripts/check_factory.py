#!/usr/bin/env python3
"""Read-only check of software-factory gate artifacts. stdlib only."""
import re, sys
from pathlib import Path

STATUS = {"required", "recommended", "not_needed", "optional"}
BASELINE = ["B-SECURITY", "B-TESTING", "B-DOCS", "B-RELEASE", "B-OBSERVABILITY"]
DR = {  # capability -> [implied required capabilities]
    "C-AI": ["C-AI-EVAL", "B-COST"],
    "C-PAYMENT": ["C-AUTH", "C-COMPLIANCE", "B-AUDIT-LOG"],
    "C-API": ["C-API-CONTRACT"],
    "C-WEBHOOK": ["C-AUTH"],
    "C-NOTIF-PUSH": ["C-AUTH"],
    "C-NOTIF-EMAIL": ["C-AUTH"],
    "C-SYNC": ["C-DATA-LOCAL"],
    "C-SCRAPE-IMPORT": ["C-DATA-SCHEMA"],
    "C-DIST-STORE": ["C-RELEASE"],
    "C-DIST-OFFSTORE": ["C-RELEASE"],
}
PLACEHOLDER = re.compile(r"<[a-zA-Z][^>]*>|^\s*$")


def blank(v):
    return not v or bool(PLACEHOLDER.search(v.strip()))


def parse_product(text):
    caps = {}
    for line in text.splitlines():
        m = re.match(r"\|\s*([CB]-[A-Z-]+)\s*\|\s*([a-z_]+)\s*\|([^|]*)\|([^|]*)\|", line)
        if m:
            caps[m.group(1)] = (m.group(2), m.group(3).strip(), m.group(4).strip())
    return caps


def parse_rows(text, header_start):
    """Markdown table rows after a table header whose first cell is 'Gate' or '#' or starts with digit."""
    rows = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and not set(line.strip("| ").split("|")[0].strip()) <= set("-: "):
            rows.append(cells)
    return rows


def check(root, claim_done=False):
    errs, root = [], Path(root)
    prod, plan, ver = root / "docs/product.md", root / "docs/plan.md", root / "docs/verify.md"
    if not prod.exists():
        return ["G0: docs/product.md missing"]
    ptext = prod.read_text(encoding="utf-8", errors="replace")
    if not re.search(r"Profill?:\s*P\d+", ptext) and not re.search(r"Profile:\s*P\d+", ptext):
        errs.append("G0: no archetype 'Profile: P<n>' line")
    if re.search(r"^Mode:\s*(lite|full)", ptext, re.M) is None:
        errs.append("G0: no 'Mode: lite|full' line")
    mode = (re.search(r"^Mode:\s*(lite|full)", ptext, re.M) or [None, "lite"])[1]
    req = re.findall(r"^\d+\.\s+(.+)$", ptext.split("## Capabilities")[0], re.M)
    if not req or any(blank(r) for r in req):
        errs.append("G0: requirement sentences empty or placeholder")
    caps = parse_product(ptext)
    if not caps:
        errs.append("G0: no capability table rows")
    for cid, (st, why, dr) in caps.items():
        if st not in STATUS:
            errs.append(f"G0: {cid} bad status '{st}'")
        if st in ("required", "not_needed") and blank(why):
            errs.append(f"G0: {cid} ({st}) has no reason")
    have_req = {c for c, (st, _, _) in caps.items() if st == "required"}
    for b in BASELINE:
        if b not in have_req:
            errs.append(f"G0: baseline {b} not required")
    for c in have_req:
        for need in DR.get(c, []):
            if need not in have_req:
                errs.append(f"G0: DR conflict — {c} requires {need}")
    if any(c.startswith("C-UI-") for c in have_req) and "C-UX" not in have_req:
        errs.append("G0: DR1 — any C-UI-* requires C-UX")
    if "C-AI" in have_req and "C-DATA-LOCAL" not in have_req and "C-DATA-SQL" not in have_req \
            and "C-DATA-TS" not in have_req and "C-DATA-NOSQL" not in have_req:
        errs.append("G0: DR2 — product with saved state needs a C-DATA-*")
    if "C-AUTH" in have_req and "B-PRIVACY" not in have_req:
        errs.append("G0: DR5 - C-AUTH requires B-PRIVACY")
    if "C-AUTH" in have_req and (have_req & {"C-DIST-STORE", "C-DIST-OFFSTORE", "C-API"}) \
            and "C-ACCOUNT-DELETE" not in have_req:
        errs.append("G0: DR5 - publicly reachable C-AUTH requires C-ACCOUNT-DELETE")
    if re.search(r"Verify type:\s*ci", ptext) and "C-CICD" not in have_req:
        errs.append("G0: DR10 — CI verify requires C-CICD")
    for k in ("How shipped", "Verify type", "Errors logged to", "Running cost"):
        m = re.search(rf"- {k}:\s*(.+)", ptext)
        if not m or blank(m.group(1)):
            errs.append(f"G0: baseline answer missing — {k}")

    if not plan.exists():
        errs.append("G1: docs/plan.md missing")
    else:
        p = plan.read_text(encoding="utf-8", errors="replace")
        tasks = [r for r in parse_rows(p, "#") if r and re.match(r"^\d+$", r[0])]
        if not tasks:
            errs.append("G1: no task rows")
        for r in tasks:
            if len(r) < 6 or blank(r[4]) or blank(r[5]):
                errs.append(f"G1: task {r[0]} lacks verify command or done-when")
            elif not re.search(r"T[123]", r[3] if len(r) > 3 else ""):
                errs.append(f"G1: task {r[0]} has no test level T1-T3")

    if not ver.exists():
        errs.append("G4: docs/verify.md missing")
    else:
        v = ver.read_text(encoding="utf-8", errors="replace")
        gates = {}
        for r in parse_rows(v, "|"):
            if len(r) >= 4 and re.match(r"^G\d", r[0]):
                gates[r[0].split()[0]] = r
        if "G1" not in gates:
            errs.append("G4: no G1 row in verify.md")
        if "G3" not in gates and "G4" not in gates:
            errs.append("G4: no G3/G4 evidence row")
        for g, r in gates.items():
            if not re.search(r"PASS|FAIL", r[2], re.I):
                errs.append(f"G4: {g} result not PASS/FAIL")
            if blank(r[3]):
                errs.append(f"G4: {g} has no evidence")
        if claim_done:
            for g, r in gates.items():
                if "PASS" not in r[2].upper():
                    errs.append(f"CLAIM-DONE: {g} is {r[2]}")
            for g in ("G3", "G4", "G5"):
                if not any(k.startswith(g) for k in gates):
                    errs.append(f"CLAIM-DONE: no {g} row")
            if mode == "full":
                if "G6" not in gates:
                    errs.append("CLAIM-DONE: full mode needs a G6 row")
                audit = v.split("G6 audit answers")[-1].splitlines() if "G6 audit answers" in v else []
                filled = [l for l in audit if re.match(r"^\d+\.", l.strip()) and not blank(l)]
                if len(filled) < 7:
                    errs.append("CLAIM-DONE: G6 audit has fewer than 7 answered items")
            skipped = v.split("Skipped gates")[-1].split("##")[0] if "Skipped gates" in v else ""
            if not skipped.strip():
                errs.append("CLAIM-DONE: skipped-gates section missing (write 'none')")
    return errs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print("usage: check_factory.py <project_root> [--claim-done]"); return 2
    errs = check(args[0], "--claim-done" in sys.argv)
    for e in errs:
        print("FAIL", e)
    print("PASS" if not errs else f"{len(errs)} problem(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
