# Localization And Calibration Pipeline

## Camera Odometry Input

1. VERIFIED: modeld publishes `cameraOdometry` with pose, road transform, wide-from-device Euler and std fields (`sunnypilot/modeld/fill_model_msg.py:218`, `sunnypilot/modeld/fill_model_msg.py:226`, `sunnypilot/modeld/fill_model_msg.py:228`, `sunnypilot/modeld/fill_model_msg.py:229`).
2. VERIFIED: `calibrationd` subscribes to `cameraOdometry`, `carState`, and `carParams`, polled by `cameraOdometry` (`selfdrive/locationd/calibrationd.py:260`, `selfdrive/locationd/calibrationd.py:261`).
3. VERIFIED: `locationd` subscribes to `carState`, `liveCalibration`, and `cameraOdometry`, also polled by `cameraOdometry` (`selfdrive/locationd/locationd.py:245`, `selfdrive/locationd/locationd.py:246`).

## Calibration

1. VERIFIED: `calibrationd` builds `liveCalibration` messages with valid blocks, status, percentage, roll/pitch/yaw calibration, spread, wide-from-device Euler, and height (`selfdrive/locationd/calibrationd.py:229`, `selfdrive/locationd/calibrationd.py:232`, `selfdrive/locationd/calibrationd.py:235`, `selfdrive/locationd/calibrationd.py:239`, `selfdrive/locationd/calibrationd.py:241`, `selfdrive/locationd/calibrationd.py:242`).
2. VERIFIED: in `notCar` mode calibration is forced to calibrated with zero RPY (`selfdrive/locationd/calibrationd.py:244`, `selfdrive/locationd/calibrationd.py:246`, `selfdrive/locationd/calibrationd.py:248`).
3. VERIFIED: on updated `cameraOdometry`, calibrationd feeds ego speed and camera odometry fields into the calibrator, then publishes every 5 frames, described in source as 4 Hz driven by cameraOdometry (`selfdrive/locationd/calibrationd.py:271`, `selfdrive/locationd/calibrationd.py:272`, `selfdrive/locationd/calibrationd.py:273`, `selfdrive/locationd/calibrationd.py:283`, `selfdrive/locationd/calibrationd.py:285`).

## Live Pose

1. VERIFIED: `locationd` publishes `livePose` and creates separate accelerometer/gyroscope sockets, though this snapshot comments out the drain of those sockets in the main update loop (`selfdrive/locationd/locationd.py:245`, `selfdrive/locationd/locationd.py:247`, `selfdrive/locationd/locationd.py:273`).
2. VERIFIED: it can initialize from persisted `LocationFilterInitialState` (`selfdrive/locationd/locationd.py:251`, `selfdrive/locationd/locationd.py:263`).
3. VERIFIED: it treats `cameraOdometry` as the critical service, tracks invalid observations, and publishes `livePose` when `cameraOdometry` updates (`selfdrive/locationd/locationd.py:256`, `selfdrive/locationd/locationd.py:293`, `selfdrive/locationd/locationd.py:304`, `selfdrive/locationd/locationd.py:309`, `selfdrive/locationd/locationd.py:310`).

## Downstream Consumers

1. VERIFIED: `controlsd` consumes `liveCalibration`, `livePose`, `liveParameters`, and `liveTorqueParameters` (`selfdrive/controls/controlsd.py:42`, `selfdrive/controls/controlsd.py:66`, `selfdrive/controls/controlsd.py:68`, `selfdrive/controls/controlsd.py:81`).
2. VERIFIED: UI consumes `liveCalibration` for projection transforms (`selfdrive/ui/ui.cc:26`, `selfdrive/ui/ui.cc:31`).
3. INFERRED: calibration state influences both model preprocessing and UI projection through the shared `liveCalibration` cereal service.

## Unknowns

- UNKNOWN: Actual calibration convergence and pose estimator accuracy require drive data or replay validation.

