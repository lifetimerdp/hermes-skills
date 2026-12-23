# Archetype profiles

Pick ONE at G0. A profile is a starting point, not a rule: DR rules in `capabilities.md` override it, and a requirement can add or remove any capability. Mark the profile in `docs/product.md` and list what you changed.

Each profile: `start with` (mark required unless not needed) · `check before saying not_needed` · build order.

## P1 Static site / content
Start: `C-UI-WEB`, `C-UX`, `C-A11Y`, `C-SEO`, `B-DOCS`, `C-RELEASE`, `C-CICD`.
Not needed unless required: `C-AUTH`, `C-DATA-SQL`, `C-API`, `C-AUTHZ`.
Order: content structure → page → a11y + SEO pass → deploy.

## P2 CRUD web app / SaaS
Start: `C-UI-WEB`, `C-UX`, `C-A11Y`, `C-API`, `C-API-CONTRACT`, `C-DATA-SQL`, `C-DATA-SCHEMA`, `C-AUTH`, `C-AUTHZ`, `B-PRIVACY`, `B-SECURITY`, `B-TESTING`, `B-OBSERVABILITY`, `C-CICD`, `C-RELEASE`, `C-ENV`.
Check: `C-ACCOUNT-DELETE` (DR5), `B-BACKUP-DR` (DR17), `C-NOTIF-EMAIL`, `C-ADMIN`, `B-RATE-LIMIT`, `B-COST` (DR18).
Not needed unless required: `C-DATA-TS`, `C-DATA-VECTOR`, `C-SYNC`, `C-PAYMENT`.
Order: schema + migrations → API contract → auth/authz → core screens → email/admin → backup restore test → deploy → account delete.

## P3 Mobile app, offline-first (local data on device)
Start: `C-UI-MOBILE`, `C-UX`, `C-A11Y`, `C-DATA-LOCAL` (or `C-DATA-SQL` when the data set is relational or needs queries → then `C-DATA-SCHEMA`), `B-SECURITY`, `B-TESTING`, `B-OBSERVABILITY`, `B-DOCS`, `C-RELEASE`, `C-DIST-OFFSTORE` (sideload) or `C-DIST-STORE` (store), `C-CICD` when the host cannot build (DR10).
Check: `B-BACKUP-DR` (DR17 — device data is lost with the phone), `C-NOTIF-LOCAL`, `C-UI-CONTRACT` (theme tokens), `C-SYNC` + `C-API` only if data must move between devices (DR7).
Not needed unless required: `C-AUTH` (no accounts), `C-API` (no server), `C-DATA-TS` unless time-series work.
Order: data model + pure logic (unit tested) → screens from tokens → device checks → CI build → sideload APK → restore test.

## P4 Desktop tool, local
Start: `C-UI-DESKTOP`, `C-UX`, `C-A11Y`, `C-DATA-LOCAL`, `B-DOCS`, `B-TESTING`, `B-RELEASE`, `C-RELEASE`.
Check: `C-DATA-SQL`, `B-BACKUP-DR` (DR17), `C-NOTIF-LOCAL`, `C-CICD`.
Not needed unless required: `C-AUTH`, `C-API`, `C-DIST-STORE`.
Order: data model → logic test → UI → packaging → install-from-clean check.

## P5 API-only service
Start: `C-API`, `C-API-CONTRACT`, `C-DATA-SQL` or `C-DATA-NOSQL` (DR2), `C-DATA-SCHEMA`, `B-SECURITY`, `B-TESTING`, `B-OBSERVABILITY`, `B-DOCS`, `C-CICD`, `C-RELEASE`, `C-ENV`.
Check: `C-AUTH` only if untrusted callers (DR4), `B-RATE-LIMIT`, `B-AUDIT-LOG`, `B-BACKUP-DR`, `B-COST`.
Not needed unless required: `C-UI-*`, `C-DIST-STORE`.
Order: contract → schema → handler → auth decision → tests → deploy → runbook.

## P6 Enterprise internal
Start: P2 plus `C-SSO`, `C-AUTHZ`, `B-AUDIT-LOG`, `C-ADMIN`, `C-REPORT`, `C-ENV` (staging + prod), `C-INFRA-CODE`.
Check: `B-PRIVACY`, `C-COMPLIANCE`, `B-BACKUP-DR`, `C-FLAG`, `C-WORKER`/`C-SCHEDULER` for batch jobs, `C-INT-THIRD`.
Order: identity + roles → data model → the one workflow → admin/report → audit → deploy.

## P7 E-commerce / marketplace
Start: P2 plus `C-PAYMENT`, `C-COMPLIANCE`, `B-AUDIT-LOG`, `C-NOTIF-EMAIL`, `C-STORAGE-FILE`, `C-UPLOAD`, `B-RATE-LIMIT`.
Check: `C-SEARCH`, `C-REALTIME`, `C-ADMIN`, `B-BACKUP-DR`, `C-NOTIF-PUSH`.
Order: catalog + search → cart → payment (DR13) → order states → notifications → refund/delete path.

## P8 Realtime dashboard / IoT
Start: `C-UI-WEB`, `C-UX`, `C-REALTIME` (or polling, written in decisions), `C-DATA-TS` or `C-DATA-SQL`, `C-DATA-SCHEMA`, `C-AUTH`, `B-SECURITY`, `C-CICD`, `C-ENV`, `B-OBSERVABILITY`.
Check: `C-EDGE-FN`/`C-WORKER` for ingest, `B-RATE-LIMIT`, `B-COST` (DR18), `C-FLAG`, `B-BACKUP-DR`.
Order: ingest → store → query/summary → dashboard → alert/notify → retention.

## P9 Data-heavy / analytics / backtest
Start: `C-DATA-TS` or `C-DATA-SQL`, `C-DATA-SCHEMA`, `C-WORKER` or `C-SCHEDULER` (scheduled download/compute), `C-STORAGE-FILE`, `B-TESTING`, `B-DOCS`, `B-OBSERVABILITY`, `B-BACKUP-DR`.
Check: `C-UI-WEB` or `C-UI-CLI` or `C-UI-MOBILE` for output, `C-API`, `C-CACHE` (computed summaries), `B-COST` (data storage fees), `C-SCRAPE-IMPORT` (DR16), `B-AUDIT-LOG` (which data version produced a result).
Not needed unless required: `C-AUTH` for a local-only tool, `C-PAYMENT`, `C-REALTIME`.
Order: data contract + provenance → storage layout → deterministic compute (tested against fixed fixtures) → output/UI → schedule → size/retention cap.

## P10 AI-powered app
Start: UI profile (P1/P2/P3), `C-AI`, `C-AI-EVAL` (DR14), `B-COST` (DR18), `B-SECRETS` (key storage), `C-API-CONTRACT`.
Check: `C-DATA-VECTOR`, `B-PRIVACY` (what the prompt sends out), `B-RATE-LIMIT`, `C-FLAG` (disable the AI path when cost or quality fails).
Order: prompt/IO contract → eval set of fixed cases → cost cap → happy path → fallback when the model is down → UI states.

## P11 CLI / SDK / library
Start: `C-UI-CLI` or `C-API`, `C-UX` (CLI: help text, exit codes, clear errors), `B-TESTING`, `B-DOCS`, `C-RELEASE`, `C-DIST-OFFSTORE` (package registry = off-store).
Check: `C-API-CONTRACT` (semver), `C-CICD`, `B-OBSERVABILITY` (stderr + a debug flag).
Not needed unless required: `C-AUTH`, `C-DATA-SQL`, `C-UI-WEB`.
Order: interface contract → tests → implementation → docs with one runnable example → release.

## P12 Automation / bot / agent
Start: `C-SCHEDULER`, `C-WORKER`, `C-INT-THIRD` (with failure policy, DR11), `B-SECRETS`, `B-OBSERVABILITY` (log every action), `B-TESTING`, `C-RELEASE`, `B-COST` if it runs on a paid service.
Check: `C-AUDIT-LOG`, `C-FLAG` (kill switch), `C-NOTIF-LOCAL`/`C-NOTIF-EMAIL` for run reports, `C-DATA-SQL` for state (idempotency: don't act twice on the same input).
Not needed unless required: `C-UI-MOBILE`, `C-DIST-STORE`.
Order: single run on a fixture → idempotency guard → exit/retry/alert → schedule → kill switch → run log.

## P13 Marketplace / two-sided
Start: P7 plus `C-AUTHZ` (buyer/seller roles), `C-REPORT` (disputes), `C-SEARCH`, `C-ADMIN`.
Check: `C-NOTIF-PUSH`, `C-REALTIME`, `C-RATE-LIMIT`, `B-PRIVACY` (both sides' data), `C-COMPLIANCE`.
Order: identity model → listing → search → payment/settlement → messaging → dispute/report path.

## P14 LMS / content courses
Start: P2 plus `C-STORAGE-FILE`, `C-UPLOAD`, `C-NOTIF-EMAIL`, `C-AUTHZ` (student/teacher), `C-REPORT` (progress).
Check: `C-SEARCH`, `C-CACHE` for media, `C-PAYMENT`, `C-COMPLIANCE`.
Order: roles → content storage + limits → enrollment → progress tracking → notifications → completion certificate/report.
