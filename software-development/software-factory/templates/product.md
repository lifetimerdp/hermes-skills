# Product — <name>

Profile: P<n> (<archetype>) · Seed: <YYYY-MM-DD> · Owner: <who>
Mode: lite | full

## Requirement sentences

1. <one sentence: who does what, and what it must do for them>
2. <…>

Non-goals (explicitly out of scope):
- <thing nobody is asking for>

## Capabilities

Status: `required` | `recommended` | `not_needed` | `optional` — see `software-factory/references/capabilities.md`.
Every `required` and every `not_needed` that a DR covers cites its DR id.

| ID | status | why | DR |
|---|---|---|---|
| C-UI-MOBILE | required | <reason> | DR1 |
| C-UX | required | <reason> | DR1 |
| C-DATA-LOCAL | required | <reason> | DR2 |
| B-SECURITY | required | baseline | |
| B-TESTING | required | baseline | |
| B-DOCS | required | baseline | |
| B-RELEASE | required | baseline | |
| B-OBSERVABILITY | required | baseline | |
| C-RELEASE | required | <how shipped> | DR9 |
| C-DIST-OFFSTORE | required | <sideload> | DR9 |
| C-AUTH | not_needed | no accounts; local-only | DR4 |
| C-PAYMENT | not_needed | no paid features | DR13 |

## Baseline answers

- How shipped: <path: store / sideload / deploy target>
- Verify type: local | ci (host cannot build → CI)
- Errors logged to: <where the top-level handler writes>
- What the user can delete, and how: <…>
- Can data be lost? What restores it: <…> (DR17 if yes)
- Running cost: <$0 path or cap>

## Open questions for the owner

- <question, numbered options, recommendation first>
