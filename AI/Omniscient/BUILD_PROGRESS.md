# Build Progress

- VERIFIED batch 1/1 complete: processed `1` commit(s), batch size <= 100.
- VERIFIED file inventory complete: `1793` catalogued, git count `1793`.
- VERIFIED generated required markdown and JSON artifacts under `AI/Omniscient/`.
- VERIFIED commit-index count equals expected/git count: `True`.
- UNKNOWN runtime-only facts are recorded in validation docs.

## Phase 2: Relationship And Activity Layer

- VERIFIED existing outputs before continuing: required files non-empty, JSON/JSONL parse, tracked-file count equals Git, commit count equals Git.
- VERIFIED generated `AI/Omniscient/generated/relationship-index.json`.
- VERIFIED generated `AI/Omniscient/architecture/cross-process-relationships.md`.
- VERIFIED generated `AI/Omniscient/current/active-code-classification.md`.
- VERIFIED updated stale-documentation and contradiction notes with current-source priority.
- UNKNOWN runtime-only behavior remains unvalidated.

## Phase 3: Detailed Architecture Pipelines

- VERIFIED created detailed pipeline document directory `AI/Omniscient/architecture/pipelines/`.
- VERIFIED created detailed startup lifecycle, camera/VisionIPC, model inference, UI rendering, localization/calibration, planning/controls, Panda/CAN, logging/replay, and build/release pipeline documents.
- VERIFIED all Phase 3 technical claims are labelled with confidence and cite current source paths plus line numbers where available.
- UNKNOWN runtime-only behavior remains unvalidated; Phase 3 is a static source and schema trace.

## Phase 4: Per-Subsystem File Documentation

- VERIFIED regenerated per-subsystem file documentation under `AI/Omniscient/files/`.
- VERIFIED created machine-readable subsystem index `AI/Omniscient/generated/subsystem-file-index.json`.
- VERIFIED subsystem docs include tracked-file counts, category counts, directory maps, important files, interface evidence, and complete per-subsystem file inventories.
- UNKNOWN runtime-only behavior remains unvalidated; Phase 4 is static file and relationship documentation.

## Phase 5: Commit History Indexing

- VERIFIED parsed `AI/Omniscient/history/all-commits.txt` into `AI/Omniscient/history/commit-index.jsonl`.
- VERIFIED deterministic batch manifest written to `AI/Omniscient/history/commit-batches.json` with batch size <= 100.
- VERIFIED commit records: `1`; expected count: `1`.
- VERIFIED batch count: `1`.
- VERIFIED each JSONL record includes sha, parents, author, authorDate, commitDate, subject, changedFiles, addedFiles, modifiedFiles, deletedFiles, renamedFiles, inferredSubsystems, summary, significance, and confidence.

## Phase 6: History Summaries And Architectural Evolution

- VERIFIED expanded `AI/Omniscient/history/timeline.md` with reachable-history scope, event table, and interpretation.
- VERIFIED expanded `AI/Omniscient/history/architectural-changes.md` with baseline architecture, subsystem footprint, and non-evolution findings.
- VERIFIED created `AI/Omniscient/history/summary.md`.
- VERIFIED created `AI/Omniscient/history/subsystem-evolution.md`.
- UNKNOWN true pre-baseline architectural evolution is unavailable because this checkout has only one reachable commit.

## Phase 7: Consistency And Coverage Checks

- VERIFIED ran static consistency checks across generated JSON, JSONL, Markdown links, file counts, subsystem counts, commit counts, and batch manifests.
- VERIFIED checks passed: `41`.
- VERIFIED checks failed: `0`.
- VERIFIED created `AI/Omniscient/validation/consistency-checks.md`.
- UNKNOWN runtime-only behavior remains unvalidated; Phase 7 is static artifact consistency validation.

## Phase 8: Final Master Index

- VERIFIED created final verified master index at `AI/Omniscient/THE_OMNISCIENT.md`.
- VERIFIED master index links current state, architecture, subsystem, generated, history, validation, and progress artifacts.
- VERIFIED master index records source priority, confidence boundaries, runtime unknowns, and maintenance notes.
- UNKNOWN runtime-only behavior remains unvalidated; Phase 8 is documentation indexing, not runtime execution.
## 2026-06-28 RKNN cpp_remap Build/Run Checkpoint

Orange Pi validation:

```text
selfdrive/modeld/models/commonmodel_pyx.so: built/imported
selfdrive/ui/ui: rebuilt successfully
modeld RKNN default: preprocess=cpp_remap
```

Measured live timing:

```text
cpp_remap preprocess avg:       3.325 ms
preprocess + vision + policy:  29.255 ms avg
```

The recreated board `.venv` still needs cleanup for optional/full-stack pieces:
`sounddevice` for `soundd` and `opendbc.can.parser_pyx` for `plannerd`.

## 2026-07-01 Orange Pi Port Pipeline Handoff

- CREATED: `AI/Omniscient/pipeline.md`.
- PURPOSE: start-to-current narrative for porting sunnypilot to Orange Pi 5 / RK3588 / IMX415.
- CURRENT DEFAULT: `RKNN_CPP_PACK=1`, `RKNN_VISION_CORE=NPU_CORE_0_1_2`, `RKNN_POLICY_CORE=NPU_CORE_0`, RKNN timing log spam off.
- CURRENT NEXT VALIDATION: live `/dev/video11` p99 spike test without replay load.
- BOUNDARY: the document records current target-hardware validation, but it does not prove Panda/CAN actuation or road-driving safety.
