# UI Pipeline

- VERIFIED: `ui` is an always-run native process registered at `system/manager/process_config.py:113`.
- VERIFIED: UI subscribes to `modelV2`, `controlsState`, `liveCalibration`, `radarState`, `deviceState`, `pandaStates`, `carParams`, `driverMonitoringState`, `carState`, `driverStateV2`, `wideRoadCameraState`, `managerState`, `selfdriveState`, and `longitudinalPlan` at `selfdrive/ui/ui.cc:105`.
- VERIFIED: UI updates calibration transforms from `liveCalibration` at `selfdrive/ui/ui.cc:26` and Panda/ignition state from `pandaStates` at `selfdrive/ui/ui.cc:41`.
- VERIFIED: lane lines, road edges, path, and leads are rendered from `modelV2` and `radarState` in `selfdrive/ui/qt/onroad/model.cc:16`, `selfdrive/ui/qt/onroad/model.cc:32`, `selfdrive/ui/qt/onroad/model.cc:36`, and `selfdrive/ui/qt/onroad/model.cc:40`.
- VERIFIED: `CameraWidget` consumes VisionIPC frames (`selfdrive/ui/qt/widgets/cameraview.cc:314`).


## Confidence

All bullets labelled VERIFIED are direct source citations from commit `3ad69b20b2c38172ea24c8388354ee95eca8412a`. INFERRED bullets are cross-process relationships derived from matching services/params/VisionIPC names; runtime timing and hardware availability remain UNKNOWN unless separately validated on target hardware.
