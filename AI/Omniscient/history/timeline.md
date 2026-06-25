# Timeline

## Reachable History Scope

- VERIFIED reachable Git commits: `1` (`AI/Omniscient/history/expected-commit-count.txt`).
- VERIFIED parsed history records: `1` (`AI/Omniscient/history/commit-index.jsonl`).
- VERIFIED active branch when analyzed: `master-rk3588` (`AI/Omniscient/current/repository-state.txt`).
- UNKNOWN upstream/openpilot or sunnypilot evolution before this baseline import is not present in this checkout's reachable Git graph.

## Events

| Date | Commit | Parents | Subject | Changed files | Inferred subsystems | Confidence |
|---|---|---:|---|---:|---|---|
| `2025-07-20T23:59:09+08:00` | `3ad69b20b2c38172ea24c8388354ee95eca8412a` | 0 | `fix(lon): Change LEAD_DANGER_FACTOR` | 1793 | cereal, common, other, repo-support, selfdrive, sunnypilot, system, third-party, tools | VERIFIED |

## Interpretation

- VERIFIED: The only reachable commit is a root commit with no parents, so it represents a baseline repository import rather than an incremental change that can be compared against earlier local history.
- VERIFIED: The baseline commit adds all `1793` tracked files currently catalogued by `AI/Omniscient/current/file-catalog.md`.
- INFERRED: The checkout already contains a mature sunnypilot/openpilot-derived architecture at the baseline point: process manager, camera and VisionIPC, perception model pipelines, controls/planning, Panda/CAN, logging/replay, Qt UI, tools, and third-party dependencies are all present in the first reachable commit.
- UNKNOWN: True chronological architectural evolution before `2025-07-20T23:59:09+08:00` requires additional upstream history, remotes, or a non-shallow/full clone that contains earlier commits.

## Coverage

- VERIFIED timeline derived from `AI/Omniscient/history/commit-index.jsonl` with `1` commit record(s).
- VERIFIED deterministic batch manifest: `AI/Omniscient/history/commit-batches.json`.
- VERIFIED no rename entries are present in reachable history (`AI/Omniscient/history/renamed-files.md`).
- VERIFIED no deletion entries are present in reachable history (`AI/Omniscient/history/deleted-files.md`).
