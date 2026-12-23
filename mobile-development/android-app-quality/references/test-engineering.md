# Test Engineering — bridge between QA and QC

Test engineering makes behaviour *provable by a machine* and wires that proof into every change. It decides where each check lives, so QC does not depend on the owner finding bugs on his phone.

## 1. Testable by design (decide before writing the feature)

- Business logic in `core/` as pure Kotlin: no `android.*`, no `Context`, no `System.currentTimeMillis()` directly — pass a clock or a time parameter.
- Data layer behind a small interface or plain functions over a directory/File; tests use temp dirs or in-memory fakes, not the device.
- Composables: state + callbacks in, UI events out. Logic that decides what to show lives in a plain function/state holder that tests can call.
- Avoid mutable global singletons holding state (download progress, running jobs): if unavoidable, give them a `reset()` or a testable injectable clock so tests are deterministic.
- No `if (test)` branches in production code.

## 2. Layers — where each proof lives

| Layer | Tool | Runs | Use for |
|---|---|---|---|
| Unit | JUnit4, plain JVM | CI (and locally if a JDK exists) | core logic, parsing, math, validation, state reducers |
| Data/IO | JUnit4 + `@TempDir` (or JUnit `TemporaryFolder`) | CI | files, zip/backup, stores, fakes for network |
| Android API on JVM | Robolectric | CI | `Context`, `Uri`, `SharedPreferences`, resources — when no emulator |
| UI | Compose UI test (`createAndroidComposeRule`) | CI emulator | one task = one control, click flow, dialog appears, state after action |
| Manual | owner phone | phone | visual/layout, real permissions, OEM quirks |

Default for a weak host: logic + data tests always; Robolectric when logic touches Android classes; Compose UI test on CI emulator for each touched screen's main task. If UI tests are absent, state that blind spot in the report.

## 3. Rules for tests themselves

- Every bug fix starts with a failing test that reproduces it; the fix lands with that test in the same commit.
- Every acceptance statement in the change contract maps to at least one test name or one explicit phone check.
- Deterministic: fixed clock/seed, no `Thread.sleep` (use test clock / `waitUntil`), no dependence on real network.
- One behaviour per test; name says the behaviour (`backupLamaDihapusSetelahGantiLokasi`), not the method (`test1`).
- Tests live mirroring source: `app/src/test/java/<pkg>/...Test.kt`, UI tests in `app/src/androidTest/...`.
- No testing private implementation details; test through the same entry points the app uses.

## 4. Compose UI test — minimal shape

```kotlin
@get:Rule val rule = createAndroidComposeRule<MainActivity>()

@Test fun satuTugasSatuTombol() {
    rule.onNodeWithText("Simpan backup").assertExists()
    rule.onAllNodesWithText("Simpan ke lokasi lain").assertCountEquals(0) // old control gone
}
```

Prefer semantics/text the user sees. Give new controls a `testTag` only when no stable text exists.

## 5. CI wiring (`templates/android-ci.yml`)

- On every push/PR: `testDebugUnitTest` → `lintDebug` → `assembleDebug` → upload APK artifact + upload test reports on failure.
- Optional job (uncomment template): `reactivecircus/android-emulator-runner` runs `connectedDebugAndroidTest` for Compose UI tests. Free on public repos; adds minutes.
- Fail the job on test failure; a red build is information, never merge around it.
- Keep the check script in the loop too: `python3 scripts/check_android_quality.py .` (cheap, fails fast on duplicates/dead code).

## 6. Anti-flake rules

- No real time, no real network, no order dependence between tests, no shared static state without reset.
- Temporary files under the test's own temp dir; clean up in `finally` / rule teardown.
- A flaky test is fixed or deleted the same day; never retried into green.
