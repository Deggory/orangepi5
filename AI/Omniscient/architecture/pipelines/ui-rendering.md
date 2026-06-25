# UI Rendering Pipeline

## UI State Inputs

1. VERIFIED: native UI is registered as an always-run process with watchdog on non-PC (`system/manager/process_config.py:113`).
2. VERIFIED: `UIState` subscribes to `modelV2`, `controlsState`, `liveCalibration`, `radarState`, `deviceState`, `pandaStates`, `carParams`, `driverMonitoringState`, `carState`, `driverStateV2`, `wideRoadCameraState`, `managerState`, `selfdriveState`, and `longitudinalPlan` (`selfdrive/ui/ui.cc:105`).
3. VERIFIED: `update_state()` updates calibration transforms from `liveCalibration`, Panda/ignition state from `pandaStates`, light sensor from `wideRoadCameraState`, and started state from `deviceState` and ignition (`selfdrive/ui/ui.cc:22`, `selfdrive/ui/ui.cc:26`, `selfdrive/ui/ui.cc:41`, `selfdrive/ui/ui.cc:56`, `selfdrive/ui/ui.cc:63`).

## Camera Frame Rendering

1. VERIFIED: `AnnotatedCameraWidget` is a `CameraWidget("camerad", type, parent)` and publishes `uiDebug` (`selfdrive/ui/qt/onroad/annotated_camera.cc:12`, `selfdrive/ui/qt/onroad/annotated_camera.cc:14`).
2. VERIFIED: `calcFrameMatrix()` chooses narrow or wide intrinsics and calibration transforms, computes video transform, and calls `model.setTransform()` (`selfdrive/ui/qt/onroad/annotated_camera.cc:41`, `selfdrive/ui/qt/onroad/annotated_camera.cc:48`, `selfdrive/ui/qt/onroad/annotated_camera.cc:73`, `selfdrive/ui/qt/onroad/annotated_camera.cc:78`).
3. VERIFIED: `paintGL()` selects wide camera at lower speeds when available and experimental mode is enabled, sets frame id from `modelV2`, then paints the camera frame (`selfdrive/ui/qt/onroad/annotated_camera.cc:90`, `selfdrive/ui/qt/onroad/annotated_camera.cc:112`, `selfdrive/ui/qt/onroad/annotated_camera.cc:121`, `selfdrive/ui/qt/onroad/annotated_camera.cc:123`, `selfdrive/ui/qt/onroad/annotated_camera.cc:124`).

## Model Overlay Rendering

1. VERIFIED: `ModelRenderer::draw()` refuses stale data when `liveCalibration` or `modelV2` arrived before `started_frame`, then reads `modelV2`, `radarState`, and lead data (`selfdrive/ui/qt/onroad/model.cc:16`, `selfdrive/ui/qt/onroad/model.cc:20`, `selfdrive/ui/qt/onroad/model.cc:32`, `selfdrive/ui/qt/onroad/model.cc:33`).
2. VERIFIED: `update_model()` maps lane lines, road edges, and path into screen polygons using model position and lead distance (`selfdrive/ui/qt/onroad/model.cc:64`, `selfdrive/ui/qt/onroad/model.cc:68`, `selfdrive/ui/qt/onroad/model.cc:77`, `selfdrive/ui/qt/onroad/model.cc:85`).
3. VERIFIED: `drawPath()` uses model acceleration for experimental path coloring or throttle-gradient state otherwise (`selfdrive/ui/qt/onroad/model.cc:108`, `selfdrive/ui/qt/onroad/model.cc:110`, `selfdrive/ui/qt/onroad/model.cc:137`, `selfdrive/ui/qt/onroad/model.cc:145`).
4. VERIFIED: leads are drawn from `radarState` when longitudinal control is enabled and radar is alive (`selfdrive/ui/qt/onroad/model.cc:40`, `selfdrive/ui/qt/onroad/model.cc:43`, `selfdrive/ui/qt/onroad/model.cc:189`).

## Status And HUD

1. VERIFIED: `UIState::updateStatus()` combines `selfdriveState` and `selfdriveStateSP.mads` to choose engaged/disengaged/override/lat-only status (`selfdrive/ui/ui.cc:71`, `selfdrive/ui/ui.cc:72`, `selfdrive/ui/ui.cc:77`, `selfdrive/ui/ui.cc:82`).
2. VERIFIED: annotated camera paints model, driver monitoring overlay, and HUD after camera frame (`selfdrive/ui/qt/onroad/annotated_camera.cc:128`, `selfdrive/ui/qt/onroad/annotated_camera.cc:132`, `selfdrive/ui/qt/onroad/annotated_camera.cc:133`, `selfdrive/ui/qt/onroad/annotated_camera.cc:134`).

## Unknowns

- UNKNOWN: Visual correctness, GPU/EGL compatibility, and frame pacing require UI runtime or screenshot testing.

