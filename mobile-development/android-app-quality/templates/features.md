# Feature map — one row per user-visible task

| Screen | Task (what the user wants) | Control | File | Status |
|---|---|---|---|---|

Rules (QA-7):
- One task = exactly one row = exactly one control. Two rows with the same Task in
  the same Screen is a defect: mark both `DUPLICATE`, then merge in one change.
- Replacing a control edits its row in the same commit. Removing a control deletes
  its row. Never append a second row for the same task.
- Status: `ok`, `DUPLICATE`, or `BROKEN` (with a reason).
- A "redesign" lists old → new pairs here before code is written.
