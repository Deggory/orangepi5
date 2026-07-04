# VS Code / Shutdown Checkpoint - 2026-06-28 15:43:58 +05:30

> **2026-07-03 status:** Historical checkpoint only. Keep for now as an archive
> candidate; do not use it as current state. Current state lives in
> `AI/PORTING_GUIDE.md`, `AI/current.md`, `AI/pipeline.md`,
> `AI/Omniscient/pipeline.md`, and `AI/status.md`.

## Current Goal

User asked to save the current VS Code/repo state into `AI/`, then close VS Code and shut down the PC.

## Current Working Tree

Modified files at checkpoint time:

- `AI/decisions.md`
- `AI/memory.md`
- `AI/pipeline.md`
- `AI/questions.md`
- `AI/step.md`
- `AI/sunnypilot.md`
- `cereal/log.capnp`
- `selfdrive/modeld/modeld.py`
- `selfdrive/ui/qt/onroad/hud.cc`
- `selfdrive/ui/qt/onroad/hud.h`
- `selfdrive/ui/qt/onroad/model.cc`
- `selfdrive/ui/qt/qt_window.cc`
- `selfdrive/ui/qt/qt_window.h`
- `tools/replay/lib/ui_helpers.py`
- `tools/replay/ui.py`
- `tools/rk3588/inspect_replay_route.py`

## Important Current Changes

- HDMI/native UI cleanup from earlier work keeps Qt fullscreen/native at 800x480.
- Qt model overlays are gated until `liveCalibration.calStatus == calibrated`.
- Replay/Python debug overlay follows the same calibrated-only gate.
- RKNN modeld now publishes split timing fields on `modelV2`:
  - `rknnPreprocessExecutionTime`
  - `rknnVisionExecutionTime`
  - `rknnPolicyExecutionTime`
- Qt HUD now distinguishes:
  - `PP` = RKNN preprocess ms
  - `V` = RKNN vision ms
  - `P` = RKNN policy ms
  - `R` = `PP + V + P`, comparable to the prior under-30 ms RKNN path number
  - `T` = broader `modelExecutionTime`

## Validation Done Before Shutdown Request

- `python3 -m py_compile selfdrive/modeld/modeld.py` passed.
- `git diff --check` passed.
- Earlier Orange Pi UI build passed before the latest `PP/R/T` HUD correction:
  - `scons -j4 selfdrive/ui/ui`
- Earlier live HDMI run showed:
  - X11 `ui` window at 800x480 `+0+0`
  - `webcamerad`, `ui`, `modeld`, `calibrationd` alive
  - live sample before `PP/R/T` correction: vision `24.373 ms`, policy `2.229 ms`, broad total `39.539 ms`

## Board Status

- Orange Pi SSH started resetting before authentication:
  - `kex_exchange_identification: read: Connection reset by peer`
- Because of that, the latest local `PP/R/T` HUD correction was not copied/rebuilt on the Orange Pi yet.
- Remote Orange Pi shutdown also failed for the same SSH reset.

## Next Resume Step

When the Orange Pi is reachable again:

1. Copy updated files:
   - `cereal/log.capnp`
   - `selfdrive/modeld/modeld.py`
   - `selfdrive/ui/qt/onroad/hud.cc`
   - `selfdrive/ui/qt/onroad/hud.h`
2. Rebuild on the board:
   - `python3 -m py_compile selfdrive/modeld/modeld.py`
   - `scons -j4 selfdrive/ui/ui`
3. Restart live HDMI RKNN UI or replay Qt UI depending on the next test.
4. Confirm HUD shows `PP`, `V`, `P`, `R`, and `T`.
