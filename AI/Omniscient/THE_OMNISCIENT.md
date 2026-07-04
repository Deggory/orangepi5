# THE OMNISCIENT

This is the final verified master index for the repository knowledge system in `AI/Omniscient/`.

## Repository Identity

- VERIFIED repository: `sunnypilot-pc`.
- VERIFIED active branch at analysis time: `master-rk3588`.
- VERIFIED analyzed commit: `3ad69b20b2c38172ea24c8388354ee95eca8412a`.
- VERIFIED tracked files: `1793`.
- VERIFIED reachable Git commits: `1`.
- VERIFIED commit-index records: `1` of expected `1`.
- VERIFIED Phase 7 consistency checks passed: `41`.
- VERIFIED Phase 7 consistency checks failed: `0`.

## Source Priority

Use this priority order when documents disagree:

1. VERIFIED current executable source code, schemas, build files, and process configuration.
2. VERIFIED generated indexes in `AI/Omniscient/generated/`.
3. VERIFIED current file inventories and runtime entrypoint maps in `AI/Omniscient/current/`.
4. VERIFIED Git history artifacts in `AI/Omniscient/history/`.
5. INFERRED architecture summaries and relationship documents in `AI/Omniscient/architecture/`.
6. STALE or secondary `AI/understand-anything/knowledge-graph.json` data.

STALE: `AI/understand-anything/knowledge-graph.json` reports `1637` analyzed files while current Git inventory reports `1793`; use it only as secondary semantic evidence.

## Confidence Boundary

- VERIFIED static source, schema, build, Git, and generated-document consistency checks are recorded.
- INFERRED cross-process relationships are derived from services, params, environment variables, VisionIPC names, process config, and matching publisher/subscriber evidence.
- UNKNOWN runtime behavior was not executed: camera hardware, Panda/CAN, model inference correctness, UI pixel rendering, and vehicle-control behavior remain unvalidated.
- UNKNOWN pre-baseline architectural evolution is unavailable because this checkout has one reachable Git commit.

## Executive Summary

INFERRED: This checkout is a sunnypilot/openpilot-derived autonomous driving stack for PC/RK3588-style development. It contains process-managed daemons for camera capture, perception model inference, localization/calibration, planning/control, Panda/CAN, logging/replay, UI, updates, tooling, and sunnypilot-specific model/Sunnylink extensions.

VERIFIED: The runtime process registry is defined by `system/manager/process_config.py`; the manager lifecycle is implemented in `system/manager/manager.py`; message services are defined in `cereal/services.py`; and the detailed evidence lives in the indexes and pipeline documents below.

## Start Here

- Repository overview: `AI/Omniscient/current/repository-overview.md`
- Orange Pi 5 port pipeline: `AI/Omniscient/pipeline.md`
- File catalog: `AI/Omniscient/current/file-catalog.md`
- Directory map: `AI/Omniscient/current/directory-map.md`
- Runtime entrypoints: `AI/Omniscient/current/runtime-entrypoints.md`
- Active code classification: `AI/Omniscient/current/active-code-classification.md`
- Coverage and consistency: `AI/Omniscient/validation/coverage.md`, `AI/Omniscient/validation/consistency-checks.md`

## Current Repository State

- `AI/Omniscient/current/analyzed-commit.txt`
- `AI/Omniscient/current/repository-state.txt`
- `AI/Omniscient/current/tracked-files.txt`
- `AI/Omniscient/current/repository-tree.txt`
- `AI/Omniscient/current/file-catalog.md`
- `AI/Omniscient/current/directory-map.md`
- `AI/Omniscient/current/repository-overview.md`
- `AI/Omniscient/current/runtime-entrypoints.md`
- `AI/Omniscient/current/active-code-classification.md`
- `AI/Omniscient/current/repomix.md`

## Architecture Index

### Core Architecture

- `AI/Omniscient/architecture/startup.md`
- `AI/Omniscient/architecture/process-map.md`
- `AI/Omniscient/architecture/messaging.md`
- `AI/Omniscient/architecture/camera-pipeline.md`
- `AI/Omniscient/architecture/model-pipeline.md`
- `AI/Omniscient/architecture/ui-pipeline.md`
- `AI/Omniscient/architecture/calibration-pipeline.md`
- `AI/Omniscient/architecture/controls-pipeline.md`
- `AI/Omniscient/architecture/panda-can-pipeline.md`
- `AI/Omniscient/architecture/logging-replay.md`
- `AI/Omniscient/architecture/build-system.md`
- `AI/Omniscient/architecture/cross-process-relationships.md`

### Detailed Pipelines

- `AI/Omniscient/architecture/pipelines/README.md`
- `AI/Omniscient/architecture/pipelines/startup-lifecycle.md`
- `AI/Omniscient/architecture/pipelines/camera-visionipc.md`
- `AI/Omniscient/architecture/pipelines/model-inference.md`
- `AI/Omniscient/architecture/pipelines/ui-rendering.md`
- `AI/Omniscient/architecture/pipelines/localization-calibration.md`
- `AI/Omniscient/architecture/pipelines/planning-controls.md`
- `AI/Omniscient/architecture/pipelines/panda-can.md`
- `AI/Omniscient/architecture/pipelines/logging-replay.md`
- `AI/Omniscient/architecture/pipelines/build-release.md`

## Per-Subsystem File Documentation

- `AI/Omniscient/files/cereal.md`
- `AI/Omniscient/files/common.md`
- `AI/Omniscient/files/selfdrive.md`
- `AI/Omniscient/files/sunnypilot.md`
- `AI/Omniscient/files/system.md`
- `AI/Omniscient/files/tools.md`
- `AI/Omniscient/files/third-party.md`
- `AI/Omniscient/files/repo-support.md`
- `AI/Omniscient/files/other.md`
- `AI/Omniscient/generated/subsystem-file-index.json`

## Machine-Readable Indexes

- `AI/Omniscient/generated/process-index.json`
- `AI/Omniscient/generated/message-index.json`
- `AI/Omniscient/generated/relationship-index.json`
- `AI/Omniscient/generated/environment-index.json`
- `AI/Omniscient/generated/param-index.json`
- `AI/Omniscient/generated/symbol-index.json`
- `AI/Omniscient/generated/subsystem-file-index.json`

## History Index

- `AI/Omniscient/history/summary.md`
- `AI/Omniscient/history/timeline.md`
- `AI/Omniscient/history/architectural-changes.md`
- `AI/Omniscient/history/subsystem-evolution.md`
- `AI/Omniscient/history/commit-index.jsonl`
- `AI/Omniscient/history/commit-batches.json`
- `AI/Omniscient/history/all-commits.txt`
- `AI/Omniscient/history/expected-commit-count.txt`
- `AI/Omniscient/history/branches.txt`
- `AI/Omniscient/history/tags.txt`
- `AI/Omniscient/history/renamed-files.md`
- `AI/Omniscient/history/renamed-files.txt`
- `AI/Omniscient/history/deleted-files.md`
- `AI/Omniscient/history/deleted-files.txt`
- `AI/Omniscient/history/all-patches.diff`

## Validation Index

- `AI/Omniscient/validation/coverage.md`
- `AI/Omniscient/validation/consistency-checks.md`
- `AI/Omniscient/validation/contradictions.md`
- `AI/Omniscient/validation/stale-documentation.md`
- `AI/Omniscient/validation/unknowns.md`
- `AI/Omniscient/validation/runtime-validation.md`

## Build Progress

- `AI/Omniscient/BUILD_PROGRESS.md`

## Orange Pi 5 Port Handoff

- `AI/Omniscient/pipeline.md` is the current start-to-end port narrative and active runtime handoff for the Orange Pi 5 / RK3588 / IMX415 work.
- It should be read with `AI/pipeline.md`, `AI/current.md`, `AI/status.md`, `AI/memory.md`, and `AI/commit.md`.

Completed phases:

1. VERIFIED repository inventory and initial generated artifacts exist.
2. VERIFIED relationship and active-code layer generated.
3. VERIFIED detailed architecture pipelines generated.
4. VERIFIED per-subsystem file documentation generated.
5. VERIFIED Git commit index parsed in deterministic batches.
6. VERIFIED history summaries and architectural evolution documents created.
7. VERIFIED consistency and coverage checks passed.
8. VERIFIED final master index created in this file.

## Important Files To Inspect First

- VERIFIED manager lifecycle: `system/manager/manager.py`.
- VERIFIED process registry: `system/manager/process_config.py`.
- VERIFIED message services: `cereal/services.py`.
- VERIFIED native camerad entrypoint: `system/camerad/main.cc`.
- VERIFIED camera buffer/VisionIPC path: `system/camerad/cameras/camera_common.cc`.
- VERIFIED stock model daemon: `selfdrive/modeld/modeld.py`.
- VERIFIED sunnypilot SNPE model daemon: `sunnypilot/modeld/modeld.py`.
- VERIFIED sunnypilot Tinygrad model daemon: `sunnypilot/modeld_v2/modeld.py`.
- VERIFIED UI state and subscriptions: `selfdrive/ui/ui.cc`.
- VERIFIED onroad model rendering: `selfdrive/ui/qt/onroad/model.cc`.
- VERIFIED camera widget rendering: `selfdrive/ui/qt/widgets/cameraview.cc`.
- VERIFIED controls loop: `selfdrive/controls/controlsd.py`.
- VERIFIED planning: `selfdrive/controls/plannerd.py`.
- VERIFIED Panda wrapper: `selfdrive/pandad/pandad.py`.
- VERIFIED build root: `SConstruct`.

## Runtime Validation Still Needed

- UNKNOWN: Camera sensor availability, frame timing, exposure behavior, dropped-frame rates, and VisionIPC runtime behavior on target hardware.
- UNKNOWN: Panda connection, flashing, safety mode, and CAN bus behavior.
- UNKNOWN: ONNX/Tinygrad/SNPE numerical correctness and model output parity.
- UNKNOWN: UI visual correctness, GPU/EGL compatibility, and frame pacing.
- UNKNOWN: Vehicle-control behavior and safety-critical runtime behavior.

## Maintenance Notes

- When source files change, regenerate current inventories and rerun consistency checks.
- When Git history changes or a full clone is available, rerun Phase 5 and Phase 6.
- When `AI/understand-anything/knowledge-graph.json` is regenerated, compare its analyzed file count against `git ls-files`.
- Keep runtime claims marked UNKNOWN unless validated by target hardware, replay, or tests.
## 2026-06-28 RKNN cpp_remap Current State

Current project checkpoint:

```text
OPENPILOT_MODELD_BACKEND=rknn
RKNN_PREPROCESS_BACKEND=cpp_remap
```

`cpp_remap` is now the default RKNN preprocess path for the Orange Pi 5/RK3588
IMX415 target. It measured `29.255 ms` average for preprocess + vision + policy,
with OpenCL preserved as an explicit fallback. See `AI/memory.md`,
`AI/decisions.md`, `AI/rk3588.md`, and `AI/pipeline.md` for details.
