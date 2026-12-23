# Governance — how the rules stay correct over years

The skill is a product. Its failure mode is not being wrong on day one — it is
quietly rotting (stale versions, rules nobody enforces, exceptions nobody
records). These rules prevent that.

## 1. Rule lifecycle

Every rule has an ID (`QA-n`, `TE-n`, `QC-n`, `G-n`), a one-line statement, and
an enforcement. To add, change, or delete a rule:

1. State the trigger: a real defect, a repeated review finding, or an upstream
   platform change. "It would be nice" is not a trigger.
2. Add or edit the rule in `SKILL.md` and its enforcement in the same commit
   (see the map below). A rule without enforcement is rejected.
3. Add a `CHANGELOG.md` line: `Added/Changed/Removed <ID> — reason`.
4. Version: adding or clarifying a rule = minor; deleting or reversing a rule =
   major. Update the "Last reviewed" date in `SKILL.md`.
5. If an existing project would now fail a new check, it adopts through the
   baseline ratchet (old debt stays, new debt is blocked).

## 2. Enforcement map (the anti-rot table)

Checked by `scripts/selftest.py --audit` against `SKILL.md`: every rule ID in
SKILL.md must appear in this table, and every row must point at a real
enforcement.

| Rule | Enforcement | Where |
|---|---|---|
| QA-1 | contract field "Old → new"; diff review; duplicate control in checklist | change-contract.md, qc-product-checks.md §3 |
| QA-2 | contract template section present in task body | templates/change-contract.md |
| QA-3 | diff review question; script `dead_private` | qc-product-checks.md §2, script |
| QA-4 | leader brief rule; one commit per task | qa-process.md §4 |
| QA-5 | script `big_file` + ratchet, blocks CI | check_android_quality.py, android-ci.yml |
| QA-6 | checklist question "new helper duplicating M3 widget?"; script `duplicate_fun` | qc-product-checks.md §2, script |
| QA-7 | `docs/features.md` diff must show edit/delete row | qa-process.md §2 |
| QA-8 | waiver row required by contract field; ledger reviewed at release | templates/quality-ledger.md |
| TE-1 | review: core/ has no `android.*` imports (script `android_in_core`) | script, test-engineering.md §1 |
| TE-2 | contract acceptance lists test name; CI runs it | change-contract.md, CI |
| TE-3 | contract "Acceptance" ↔ test name mapping | change-contract.md |
| TE-4 | review of test diff; fixed clock rule in test-engineering §3 | test-engineering.md §3 |
| TE-5 | CI workflow has no `|| true`; run fails on any step | templates/android-ci.yml |
| TE-6 | checklist question "if (isTest/test) branch in production?" | qc-product-checks.md §2 |
| QC-1 | owner report requires evidence lines | qc-product-checks.md §5 |
| QC-2 | diff review: deleted lines for the named old element | qc-product-checks.md §2 |
| QC-3 | checklists walked per touched screen / risky area | qc-product-checks.md §3, android-risk-checklist.md |
| QC-4 | report format fixed (3 blocks) | qc-product-checks.md §5 |
| QC-5 | report block "Belum bisa dicek" (not checked) | qc-product-checks.md §5 |
| G-1 | this file §2 + audit in selftest.py | governance.md |
| G-2 | CHANGELOG entry per rule change | CHANGELOG.md |
| G-3 | "Last reviewed" date in SKILL.md; no version numbers in rules/templates | SKILL.md, android-ci.yml |
| G-4 | defect log table with root-cause tag | quality-ledger.md, governance §4 |
| G-5 | conflict clause in SKILL.md | SKILL.md |

If a rule cannot be enforced mechanically or by a checklist question, delete it
rather than keeping a note nobody runs.

## 3. Maintenance calendar / triggers

- **Trigger**: `targetSdk` bump, AGP/Kotlin major version, Compose Material 3
  breaking change, Play policy change. Re-read the affected reference and
  update the "Last reviewed" date.
- **By date**: at the date in SKILL.md, review every reference. Outdated items
  are fixed or removed — no "for history" sections.
- **No version numbers in rules.** Templates may cite a version only with a
  comment `# verify against current stable` (the CI template does).
- Upstream facts (e.g. a Compose API name) are verified against
  developer.android.com or the `android/skills` repo when changed.

## 4. Defect feedback loop

Every defect found after delivery gets a row in `docs/quality-ledger.md`
(defect log): symptom, root cause, which rule would have caught it. If two
defects share a root-cause tag, that tag must produce a new rule or a stronger
enforcement in the next change. Review the log at each release.

## 5. Waivers

A skipped rule needs a ledger row: rule ID, project/file, reason, approved by
(owner), expiry date, exit plan. At release, expired waivers are fixed or
renewed with the owner's explicit approval. A waiver with no expiry is not
accepted.

## 6. Trust when installing this skill

The scripts are stdlib-only and read-only apart from `--init-baseline` /
`--update-baseline` writing `.quality-baseline.json` inside the target project.
No network calls, no subprocess except the self-test. Anyone can read them
before installing; review diffs of this repo like code, because it is code.
