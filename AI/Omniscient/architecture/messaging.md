# Messaging

- VERIFIED: Cereal services are declared in `cereal/services.py:12` and materialized as `SERVICE_LIST` at `cereal/services.py:104`.
- VERIFIED: `SubMaster` and `PubMaster` are the Python messaging interfaces (`cereal/messaging/__init__.py:138`, `cereal/messaging/__init__.py:240`).
- VERIFIED service count parsed from current source: `84`.

| Service | Frequency | Logged | Evidence |
|---|---:|---|---|
| gyroscope | 104. | True | `cereal/services.py:15` |
| gyroscope2 | 100. | True | `cereal/services.py:16` |
| accelerometer | 104. | True | `cereal/services.py:17` |
| accelerometer2 | 100. | True | `cereal/services.py:18` |
| magnetometer | 25. | True | `cereal/services.py:19` |
| lightSensor | 100. | True | `cereal/services.py:20` |
| temperatureSensor | 2. | True | `cereal/services.py:21` |
| temperatureSensor2 | 2. | True | `cereal/services.py:22` |
| gpsNMEA | 9. | True | `cereal/services.py:23` |
| deviceState | 2. | True | `cereal/services.py:24` |
| touch | 20. | True | `cereal/services.py:25` |
| can | 100. | True | `cereal/services.py:26` |
| controlsState | 100. | True | `cereal/services.py:27` |
| selfdriveState | 50. | True | `cereal/services.py:28` |
| pandaStates | 10. | True | `cereal/services.py:29` |
| peripheralState | 2. | True | `cereal/services.py:30` |
| radarState | 10. | True | `cereal/services.py:31` |
| roadEncodeIdx | 20. | False | `cereal/services.py:32` |
| liveTracks | 20. | True | `cereal/services.py:33` |
| sendcan | 100. | True | `cereal/services.py:34` |
| logMessage | 0. | True | `cereal/services.py:35` |
| errorLogMessage | 0. | True | `cereal/services.py:36` |
| liveCalibration | 2. | True | `cereal/services.py:37` |
| liveTorqueParameters | 2. | True | `cereal/services.py:38` |
| androidLog | 0. | True | `cereal/services.py:39` |
| carState | 100. | True | `cereal/services.py:40` |
| carControl | 100. | True | `cereal/services.py:41` |
| carOutput | 100. | True | `cereal/services.py:42` |
| longitudinalPlan | 10. | True | `cereal/services.py:43` |
| driverAssistance | 10. | True | `cereal/services.py:44` |
| procLog | 0.5 | True | `cereal/services.py:45` |
| gpsLocationExternal | 10. | True | `cereal/services.py:46` |
| gpsLocation | 1. | True | `cereal/services.py:47` |
| ubloxGnss | 10. | True | `cereal/services.py:48` |
| qcomGnss | 2. | True | `cereal/services.py:49` |
| gnssMeasurements | 10. | True | `cereal/services.py:50` |
| clocks | 0.1 | True | `cereal/services.py:51` |
| ubloxRaw | 20. | True | `cereal/services.py:52` |
| livePose | 10. | True | `cereal/services.py:53` |
| liveParameters | 10. | True | `cereal/services.py:54` |
| cameraOdometry | 10. | True | `cereal/services.py:55` |
| thumbnail | 1 / 60. | True | `cereal/services.py:56` |
| onroadEvents | 1. | True | `cereal/services.py:57` |
| carParams | 0.02 | True | `cereal/services.py:58` |
| roadCameraState | 20. | True | `cereal/services.py:59` |
| driverCameraState | 20. | True | `cereal/services.py:60` |
| driverEncodeIdx | 20. | False | `cereal/services.py:61` |
| driverStateV2 | 20. | True | `cereal/services.py:62` |
| driverMonitoringState | 20. | True | `cereal/services.py:63` |
| wideRoadEncodeIdx | 20. | False | `cereal/services.py:64` |
| wideRoadCameraState | 20. | True | `cereal/services.py:65` |
| drivingModelData | 10. | True | `cereal/services.py:66` |
| modelV2 | 10. | True | `cereal/services.py:67` |
| managerState | 2. | True | `cereal/services.py:68` |
| uploaderState | 0. | True | `cereal/services.py:69` |
| navInstruction | 1. | True | `cereal/services.py:70` |
| navRoute | 0. | True | `cereal/services.py:71` |
| navThumbnail | 0. | True | `cereal/services.py:72` |
| qRoadEncodeIdx | 20. | False | `cereal/services.py:73` |
| userFlag | 0. | True | `cereal/services.py:74` |
| microphone | 10. | True | `cereal/services.py:75` |
| modelManagerSP | 1. | False | `cereal/services.py:78` |
| backupManagerSP | 1. | False | `cereal/services.py:79` |
| selfdriveStateSP | 50. | True | `cereal/services.py:80` |
| longitudinalPlanSP | 20. | True | `cereal/services.py:81` |
| onroadEventsSP | 1. | True | `cereal/services.py:82` |
| carParamsSP | 0.02 | True | `cereal/services.py:83` |
| carControlSP | 100. | True | `cereal/services.py:84` |
| uiDebug | 0. | True | `cereal/services.py:87` |
| testJoystick | 0. | True | `cereal/services.py:88` |
| alertDebug | 20. | True | `cereal/services.py:89` |
| roadEncodeData | 20. | False | `cereal/services.py:90` |
| driverEncodeData | 20. | False | `cereal/services.py:91` |
| wideRoadEncodeData | 20. | False | `cereal/services.py:92` |
| qRoadEncodeData | 20. | False | `cereal/services.py:93` |
| livestreamWideRoadEncodeIdx | 20. | False | `cereal/services.py:94` |
| livestreamRoadEncodeIdx | 20. | False | `cereal/services.py:95` |
| livestreamDriverEncodeIdx | 20. | False | `cereal/services.py:96` |
| livestreamWideRoadEncodeData | 20. | False | `cereal/services.py:97` |
| livestreamRoadEncodeData | 20. | False | `cereal/services.py:98` |
| livestreamDriverEncodeData | 20. | False | `cereal/services.py:99` |
| customReservedRawData0 | 0. | True | `cereal/services.py:100` |
| customReservedRawData1 | 0. | True | `cereal/services.py:101` |
| customReservedRawData2 | 0. | True | `cereal/services.py:102` |

- INFERRED: Cross-process links are in `AI/Omniscient/generated/message-index.json`, joining publisher and subscriber service names.


## Confidence

All bullets labelled VERIFIED are direct source citations from commit `3ad69b20b2c38172ea24c8388354ee95eca8412a`. INFERRED bullets are cross-process relationships derived from matching services/params/VisionIPC names; runtime timing and hardware availability remain UNKNOWN unless separately validated on target hardware.
