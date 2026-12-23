# Verify — <name>

Evidence only. A line here without a pasted output, an exit code, or a CI run URL does not count.

## Runs

| Gate | Command / run | Result | Evidence |
|---|---|---|---|
| G1 plan | `docs/plan.md` written | PASS | <file> |
| G3 T1 | `<command>` | PASS | exit 0; <asserts> checked |
| G4 build | `ci: <run url>` | PASS | <url> |
| G5 review | <reviewer> | PASS | <findings fixed / waived> |
| G6 audit | checklist in SKILL.md | PASS | <items answered below> |

## Skipped gates

- <gate>: <reason>   (none → write "none")

## G6 audit answers

1. Required capabilities with evidence: <cap → how shown>
2. Error paths handled: <input/offline/permission>
3. Data survives restart; restore tested: <how>
4. Privacy/security answered; no secrets committed: <how>
5. Revert path: <tag / rollback / delete>
6. README install+run tested from clean: <how>
7. Known gaps for the owner: <list>
