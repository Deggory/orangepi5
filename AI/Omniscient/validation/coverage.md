# Coverage

- VERIFIED tracked files catalogued: `1793`.
- VERIFIED `git ls-files | wc -l`: `1793`.
- VERIFIED file-catalog parity: `True`.
- VERIFIED expected commit count from `AI/Omniscient/history/expected-commit-count.txt`: `1`.
- VERIFIED `git rev-list --all --count`: `1`.
- VERIFIED commit-index records: `1`.
- VERIFIED commit-index parity: `True`.
- VERIFIED generated indexes: process, message, environment, param, symbol.
- UNKNOWN runtime behavior: camera hardware capture, Panda USB/flashing, ONNX/Tinygrad inference outputs, vehicle-control behavior.

## Phase 2 Relationship Coverage

- VERIFIED relationship index generated: `AI/Omniscient/generated/relationship-index.json`.
- VERIFIED message relationships indexed: `58` service entries with publisher/subscriber evidence where parsed.
- VERIFIED param relationships indexed: `152` params from source references and `common/params_keys.h`.
- VERIFIED environment relationships indexed: `113` environment variable names.
- VERIFIED active-code classification generated from `system/manager/process_config.py`.

## Phase 3 Pipeline Coverage

- VERIFIED detailed pipeline docs created under `AI/Omniscient/architecture/pipelines/`.
- VERIFIED Phase 3 covers startup lifecycle, camera/VisionIPC, model inference, UI rendering, localization/calibration, planning/controls, Panda/CAN, logging/replay, and build/release.
- VERIFIED Phase 3 is source-cited static analysis, not runtime validation.

## Phase 4 File Documentation Coverage

- VERIFIED per-subsystem file docs regenerated under `AI/Omniscient/files/`.
- VERIFIED subsystem machine index generated at `AI/Omniscient/generated/subsystem-file-index.json`.
- VERIFIED subsystem docs include every tracked file assigned to a subsystem grouping, including root/uncategorized files in `AI/Omniscient/files/other.md`; canonical total remains `AI/Omniscient/current/file-catalog.md`.

## Phase 5 Commit History Coverage

- VERIFIED parsed commit-index records: `1`.
- VERIFIED expected commit count: `1`.
- VERIFIED commit-index parity: `True`.
- VERIFIED deterministic batch manifest: `AI/Omniscient/history/commit-batches.json`.
- VERIFIED maximum batch size: `100`; actual batch count: `1`.

## Phase 6 History Coverage

- VERIFIED history summary document: `AI/Omniscient/history/summary.md`.
- VERIFIED timeline document: `AI/Omniscient/history/timeline.md`.
- VERIFIED architectural evolution document: `AI/Omniscient/history/architectural-changes.md`.
- VERIFIED subsystem evolution document: `AI/Omniscient/history/subsystem-evolution.md`.
- VERIFIED all Phase 6 history conclusions are bounded by the local reachable Git graph of `1` commit.
- UNKNOWN pre-baseline and upstream architectural evolution require additional Git history.

## Phase 7 Consistency Coverage

- VERIFIED consistency report: `AI/Omniscient/validation/consistency-checks.md`.
- VERIFIED static consistency checks passed: `41`.
- VERIFIED static consistency checks failed: `0`.
- VERIFIED JSON and JSONL generated artifacts parse successfully.
- VERIFIED tracked-file, file-catalog, subsystem-index, commit-index, and batch-manifest parity checks passed.
- VERIFIED master Omniscient links resolve to existing files.
- UNKNOWN runtime-only behavior remains outside Phase 7 coverage.

## Phase 8 Master Index Coverage

- VERIFIED final master index: `AI/Omniscient/THE_OMNISCIENT.md`.
- VERIFIED master index includes repository identity, source priority, confidence boundary, architecture index, subsystem docs, machine-readable indexes, history docs, validation docs, progress, important files, runtime unknowns, and maintenance notes.
- VERIFIED master index avoids duplicating large generated tables that have canonical homes elsewhere.
- UNKNOWN runtime-only behavior remains outside Phase 8 coverage.
