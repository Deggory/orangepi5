# Calibration Pipeline

- VERIFIED: `calibrationd` runs only onroad from `selfdrive.locationd.calibrationd` (`system/manager/process_config.py:117`).
- VERIFIED: `locationd` publishes `livePose` and subscribes to `carState`, `liveCalibration`, and `cameraOdometry` (`selfdrive/locationd/locationd.py:245`, `selfdrive/locationd/locationd.py:246`).
- VERIFIED: `calibrationd` publishes `liveCalibration` and consumes `cameraOdometry`, `carState`, and `carParams` (`selfdrive/locationd/calibrationd.py:260`, `selfdrive/locationd/calibrationd.py:261`).
- INFERRED: modeld-produced `cameraOdometry` drives calibration and pose estimation through cereal, not through direct calls.


## Confidence

All bullets labelled VERIFIED are direct source citations from commit `3ad69b20b2c38172ea24c8388354ee95eca8412a`. INFERRED bullets are cross-process relationships derived from matching services/params/VisionIPC names; runtime timing and hardware availability remain UNKNOWN unless separately validated on target hardware.
