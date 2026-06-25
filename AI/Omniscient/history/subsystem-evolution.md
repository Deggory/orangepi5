# Subsystem Evolution

## Scope

- VERIFIED source: `AI/Omniscient/history/commit-index.jsonl`.
- VERIFIED reachable commits: `1`.
- VERIFIED all subsystem entries below come from the baseline root commit.
- UNKNOWN multi-step subsystem evolution is not visible because this checkout has no later or earlier reachable commits.

## Baseline Subsystem Footprint

| Subsystem | Files in baseline commit | Evidence | Confidence |
|---|---:|---|---|
| `selfdrive` | 488 | `commit-index.jsonl` changedFiles grouped by path | VERIFIED |
| `third-party` | 454 | `AI/Omniscient/generated/subsystem-file-index.json` baseline grouping | VERIFIED |
| `tools` | 241 | `commit-index.jsonl` changedFiles grouped by path | VERIFIED |
| `system` | 222 | `commit-index.jsonl` changedFiles grouped by path | VERIFIED |
| `sunnypilot` | 152 | `commit-index.jsonl` changedFiles grouped by path | VERIFIED |
| `repo-support` | 94 | `commit-index.jsonl` changedFiles grouped by path | VERIFIED |
| `common` | 84 | `commit-index.jsonl` changedFiles grouped by path | VERIFIED |
| `other` | 39 | `AI/Omniscient/generated/subsystem-file-index.json` baseline grouping | VERIFIED |
| `cereal` | 19 | `commit-index.jsonl` changedFiles grouped by path | VERIFIED |

## Subsystem Notes

### `selfdrive`

- VERIFIED baseline includes runtime driving components: controls, modeld, locationd, monitoring, Panda wrapper, UI, tests, and assets.
- INFERRED this is the largest first-party subsystem in the baseline and anchors most onroad behavior.
- UNKNOWN later selfdrive-specific evolution is unavailable in local history.

### `system`

- VERIFIED baseline includes process management, camerad, hardwared, loggerd, sensor daemons, updater, Athena, GPS, WebRTC, and related tests.
- INFERRED this subsystem provides the device/runtime scaffolding around the driving stack.
- UNKNOWN changes to daemon lifecycle over time cannot be determined from this history.

### `sunnypilot`

- VERIFIED baseline includes sunnypilot-specific model runners, custom car code, Sunnylink services, UI extensions, and tests.
- INFERRED this captures the fork-specific layer on top of the openpilot-derived structure.
- UNKNOWN when these fork-specific pieces were introduced relative to upstream history.

### `cereal`

- VERIFIED baseline includes schemas, messaging helpers, service registry, bridge code, and messaging tests.
- INFERRED this subsystem provides the typed message contracts for cross-process communication.
- UNKNOWN schema evolution is unavailable without earlier commits.

### `common`

- VERIFIED baseline includes shared params, transforms, realtime helpers, logging, file utilities, and tests.
- INFERRED this subsystem provides common support code used across runtime and tooling.
- UNKNOWN historical changes to params or transform APIs are unavailable.

### `tools`

- VERIFIED baseline includes replay, simulation, Cabana, profiling, route/log helpers, webcam tooling, and developer scripts.
- INFERRED this subsystem supports development, debugging, replay, and validation around the runtime stack.
- UNKNOWN tool growth over time is not visible locally.

### `third-party`

- VERIFIED baseline includes bundled external libraries, headers, binary libraries, and dependency roots.
- INFERRED third-party content is imported as support infrastructure rather than authored runtime logic.
- UNKNOWN exact vendor version evolution requires upstream/vendor history or package metadata beyond this commit.

### `repo-support`

- VERIFIED baseline includes CI workflows, documentation, release helpers, docs assets, and package namespace shims.
- INFERRED this subsystem records repository operations and contributor-facing documentation state at import time.
- UNKNOWN documentation and CI evolution before the baseline is not available.

### `other`

- VERIFIED baseline includes root configuration, launch scripts, license/readme files, and uncategorized root files.
- INFERRED these files define repository-level behavior and local development defaults.
- UNKNOWN earlier configuration changes are unavailable.

## Evolution Status

- VERIFIED there are no post-baseline commits to compare.
- VERIFIED there are no recorded deletions or renames in reachable history.
- UNKNOWN true subsystem evolution requires a fuller Git graph.
