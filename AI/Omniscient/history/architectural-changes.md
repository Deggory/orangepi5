# Architectural Changes

## History Boundary

- VERIFIED reachable Git history contains `1` commit, so this document describes the imported baseline architecture rather than a multi-commit evolution.
- VERIFIED baseline commit: `3ad69b20b2c38172ea24c8388354ee95eca8412a`.
- VERIFIED baseline commit date: `2025-07-20T23:59:09+08:00`.
- VERIFIED baseline commit subject: `fix(lon): Change LEAD_DANGER_FACTOR`.
- UNKNOWN architectural changes before this baseline are not visible in the local Git graph.

## Baseline Architecture Imported By The Root Commit

- VERIFIED `system/manager/process_config.py` is present in the baseline and registers the managed process graph for system daemons, camera, model, UI, controls, Panda, logging, updater, and sunnypilot-specific services.
- VERIFIED `cereal/services.py` and Cap'n Proto schemas under `cereal/` are present in the baseline, establishing the message service registry and schema contracts used by cross-process pub/sub.
- VERIFIED native camera capture code under `system/camerad/` is present in the baseline, including camera buffer creation and VisionIPC publication paths.
- VERIFIED stock model code under `selfdrive/modeld/` and sunnypilot model code under `sunnypilot/modeld/` and `sunnypilot/modeld_v2/` are present in the baseline, including model runners and preprocessing/transforms.
- VERIFIED UI code under `selfdrive/ui/` is present in the baseline, including Qt offroad/onroad windows, camera view widgets, model overlays, HUD, settings, translations, and sunnypilot UI extensions.
- VERIFIED controls, planning, localization, calibration, driver monitoring, and Panda/CAN paths under `selfdrive/` are present in the baseline.
- VERIFIED logging/replay/update/system service code under `system/` and `tools/` is present in the baseline.
- VERIFIED third-party dependency trees and binary/library assets under `third_party/` are present in the baseline.

## Subsystem Footprint In Baseline Commit

| Subsystem grouping | Files added by baseline | Architectural meaning | Confidence |
|---|---:|---|---|
| `selfdrive` | 488 | Driving stack runtime: controls, modeld, locationd, UI, Panda wrapper, tests, and assets. | VERIFIED |
| `third-party` | 454 | Bundled external headers, libraries, model/runtime dependencies, and submodule pointers. | VERIFIED |
| `tools` | 241 | Developer, replay, simulation, profiling, route, webcam, and Cabana tooling. | VERIFIED |
| `system` | 222 | Manager, camerad, hardwared, loggerd, sensors, updater, Athena, GPS, WebRTC, and low-level daemons. | VERIFIED |
| `sunnypilot` | 152 | sunnypilot-specific model runners, car extensions, Sunnylink, UI extensions, and tests. | VERIFIED |
| `common` | 84 | Shared params, transforms, realtime, logging, utilities, and tests. | VERIFIED |
| `repo-support` | 94 | Documentation, CI, release scripts, and package namespace shims. | VERIFIED |
| `cereal` | 19 | Messaging schemas, service registry, message queue bridge, and tests. | VERIFIED |
| `other` | 39 | Root configuration, launch scripts, repository metadata, and uncategorized root files. | VERIFIED |

## Non-Evolution Findings

- VERIFIED no later commits exist after the baseline in this checkout, so there are no local incremental changes to classify as feature additions, refactors, migrations, removals, or regressions.
- VERIFIED no rename history is available in reachable commits (`AI/Omniscient/history/renamed-files.md`).
- VERIFIED no deletion history is available in reachable commits (`AI/Omniscient/history/deleted-files.md`).
- INFERRED the repository likely descends from a larger upstream history, but that history is unavailable here and must not be treated as verified.

## Follow-Up Needed For True Evolution

- UNKNOWN: To reconstruct real architectural evolution, obtain a clone with full reachable history and rerun Phase 5 and Phase 6.
- UNKNOWN: To compare against upstream openpilot/sunnypilot chronology, fetch the relevant upstream remotes and generate a separate commit index for those refs.
