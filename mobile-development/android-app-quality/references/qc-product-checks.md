# QC — Product checks (detect the defect)

QC owns *the artifact*: the built APK, the diff, the screen. It answers "does the result match the request, with nothing old left behind?".

## 1. Order of checks

1. Build + unit tests + lint in CI (green, link captured).
2. Diff inspection (below) — before trusting the build.
3. Mechanical check: `python3 scripts/check_android_quality.py <root>`.
4. UI checklist per touched screen (below) — from code reading; mark each item *checked in code* or *needs phone*.
5. Data / permission checklist when storage, files, network, background work touched.
6. Owner report.

## 2. Diff inspection questions

- Does the diff *delete* the old control/path the contract named? Find the removed lines.
- Are there two handlers/buttons/state flags doing the same job (`showX` and `pendingX`, two `LaunchedEffect`s, two dialog states)?
- Was a new private composable/helper added whose name or body matches an existing one in another file?
- Are old strings, old routes, old navigation entries still reachable?
- Did the change touch files outside the contract's allowed list? Why?
- Any `TODO`, commented-out code, debug log, hardcoded test value left in?
- Are all user-visible strings in the user's language and consistent with existing wording?

## 3. UI defect checklist (per touched screen)

| Check | Failure looks like |
|---|---|
| One task = one control | two buttons save a backup, "Simpan" and "Simpan ke lokasi lain" both always visible |
| Old control gone | old dialog/route/handler still wired |
| Reachability | a control shown but disabled for every state, or a path that cannot be reached |
| Empty state | screen with no data shows zeros or crashes instead of guidance |
| Busy state | double tap starts two jobs; buttons not disabled while running |
| Error state | failure shows nothing or closes silently; user cannot retry |
| Back / cancel | cancelling leaves partial state or a queued job that later overwrites |
| Process death / rotation | state held only in `remember` is lost (`rememberSaveable` or store) |
| Small screen / large font | clipped labels, controls pushed off-screen, scrollable tab row with too many tabs |
| Touch & a11y | targets < 48dp, icon-only buttons without content description |
| Consistency | same action worded differently on two screens; spacing/typography off-pattern |
| Performance | recomposition on every tick, IO on main thread, full rescan on each open |

Not verifiable from the VPS unless proven in an emulator: pixel layout, real permissions dialogs, real device storage/SAF behaviour, network on mobile data, OEM quirks. List these for the owner with the exact steps (2–3 taps max per item).

## 4. Data / permission checklist (when touched)

- Write is atomic (temp file + rename) or the library guarantees it; interruption leaves no half file.
- Round-trip test: export → delete → import restores identical state (automated where possible).
- Restore never overwrites newer data silently; conflicts are reported.
- Permission denied path: user told in plain words what is missing and how to allow it; no crash, no infinite retry loop.
- Background work survives process death or says it does not; notifications/permissions declared and requested at point of use.
- Sizes/quotas bounded: no unbounded cache, no silent disk fill.

## 5. Owner report format (plain language, owner's language)

```
Apa yang berubah:     … (termasuk apa yang DIHAPUS / DIGANTIKAN)
Bukti:                tes yang lulus (nama), tautan CI/APK, hasil script
Belum bisa dicek:     hal yang hanya bisa dilihat di HP (langkah 2–3 ketuk)
```

Never present an unbuilt or untested artifact as working. "Build hijau" ≠ "fitur benar". If only tests ran, say the screen has not been seen yet.
