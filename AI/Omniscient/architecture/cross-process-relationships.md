# Cross-Process Relationships

Phase 2 builds explicit relationship maps from current source at `3ad69b20b2c38172ea24c8388354ee95eca8412a`. Cereal, params, VisionIPC, and environment variables are treated as cross-process interfaces even when no direct function call exists. The table below filters out test/debug-only endpoints for readability; full evidence, including tests and tools, is preserved in `AI/Omniscient/generated/relationship-index.json`.

## Runtime Message Relationships

| Service | Runtime publisher(s) | Runtime subscriber(s) | Evidence sample | Confidence |
|---|---|---|---|---|
| `can` | UNKNOWN | card | selfdrive/car/card.py:75 | UNKNOWN |
| `sendcan` | card | UNKNOWN | selfdrive/car/card.py:77 | UNKNOWN |
| `pandaStates` | UNKNOWN | card, hardwared | selfdrive/car/card.py:76, system/hardware/hardwared.py:167 | UNKNOWN |
| `carState` | card | calibrationd, dmonitoringd, joystickd, locationd, maneuversd, modeld, modeld_snpe, modeld_tinygrad, paramsd, plannerd, radard, selfdrived, torqued | selfdrive/car/card.py:77, selfdrive/car/card.py:250, selfdrive/controls/plannerd.py:22, selfdrive/controls/radard.py:264 | INFERRED |
| `carParams` | card | calibrationd, manager | selfdrive/car/card.py:77, selfdrive/car/card.py:238, selfdrive/locationd/calibrationd.py:261, system/manager/manager.py:143 | INFERRED |
| `carParamsSP` | card | UNKNOWN | selfdrive/car/card.py:265 | UNKNOWN |
| `roadCameraState` | UNKNOWN | modeld, modeld_snpe, modeld_tinygrad | selfdrive/modeld/modeld.py:198, sunnypilot/modeld/modeld.py:161, sunnypilot/modeld_v2/modeld.py:174 | UNKNOWN |
| `wideRoadCameraState` | UNKNOWN | UNKNOWN | No runtime source endpoint parsed; see full index for test/tool references. | UNKNOWN |
| `driverCameraState` | UNKNOWN | UNKNOWN | No runtime source endpoint parsed; see full index for test/tool references. | UNKNOWN |
| `cameraOdometry` | modeld, modeld_snpe, modeld_tinygrad | calibrationd, locationd | selfdrive/modeld/modeld.py:197, sunnypilot/modeld/modeld.py:160, sunnypilot/modeld_v2/modeld.py:173, selfdrive/modeld/modeld.py:309 | INFERRED |
| `liveCalibration` | calibrationd | dmonitoringd, dmonitoringmodeld, locationd, modeld, modeld_snpe, modeld_tinygrad, paramsd, sunnypilot/modeld_v2/dmonitoringmodeld.py, torqued | selfdrive/locationd/calibrationd.py:260, selfdrive/locationd/calibrationd.py:232, selfdrive/locationd/locationd.py:246, selfdrive/locationd/paramsd.py:133 | INFERRED |
| `livePose` | common/mock/generators.py, locationd | paramsd, torqued | selfdrive/locationd/locationd.py:245, common/mock/generators.py:5, selfdrive/locationd/locationd.py:196, selfdrive/locationd/paramsd.py:133 | INFERRED |
| `modelV2` | modeld, modeld_snpe, modeld_tinygrad | dmonitoringd, maneuversd, plannerd, radard | selfdrive/modeld/modeld.py:197, sunnypilot/modeld/modeld.py:160, sunnypilot/modeld_v2/modeld.py:173, selfdrive/modeld/modeld.py:307 | INFERRED |
| `drivingModelData` | modeld, modeld_snpe, modeld_tinygrad | UNKNOWN | selfdrive/modeld/modeld.py:197, sunnypilot/modeld/modeld.py:160, sunnypilot/modeld_v2/modeld.py:173, selfdrive/modeld/modeld.py:308 | UNKNOWN |
| `radarState` | radard | plannerd | selfdrive/controls/radard.py:265, selfdrive/controls/radard.py:248, selfdrive/controls/plannerd.py:22 | INFERRED |
| `longitudinalPlan` | maneuversd, plannerd, selfdrive/controls/lib/longitudinal_planner.py | UNKNOWN | selfdrive/controls/plannerd.py:21, tools/longitudinal_maneuvers/maneuversd.py:135, selfdrive/controls/lib/longitudinal_planner.py:194, tools/longitudinal_maneuvers/maneuversd.py:149 | UNKNOWN |
| `driverAssistance` | maneuversd, plannerd | UNKNOWN | selfdrive/controls/plannerd.py:21, tools/longitudinal_maneuvers/maneuversd.py:135, selfdrive/controls/plannerd.py:32, tools/longitudinal_maneuvers/maneuversd.py:180 | UNKNOWN |
| `controlsState` | controlsd, joystickd | maneuversd, plannerd | selfdrive/controls/controlsd.py:46, tools/joystick/joystickd.py:23, selfdrive/controls/controlsd.py:190, tools/joystick/joystickd.py:61 | INFERRED |
| `carControl` | controlsd, joystickd | card, maneuversd, modeld, modeld_snpe, modeld_tinygrad, plannerd, torqued | selfdrive/controls/controlsd.py:46, tools/joystick/joystickd.py:23, selfdrive/controls/controlsd.py:219, tools/joystick/joystickd.py:29 | INFERRED |
| `carControlSP` | controlsd | UNKNOWN | selfdrive/controls/controlsd.py:225 | UNKNOWN |
| `managerState` | manager | UNKNOWN | system/manager/manager.py:144, system/manager/manager.py:175 | UNKNOWN |
| `deviceState` | hardwared | loggerd, manager, modeld, modeld_snpe, modeld_tinygrad, sunnypilot/sunnylink/athena/sunnylinkd.py, sunnypilot/sunnylink/registration_manager.py, sunnypilot/sunnylink/uploader.py, system/athena/athenad.py, system/statsd.py | system/hardware/hardwared.py:166, system/hardware/hardwared.py:238, selfdrive/modeld/modeld.py:198, sunnypilot/modeld/modeld.py:161 | INFERRED |

## Runtime Param Relationships

| Param | Runtime writer(s) | Runtime reader(s) | Definition evidence | Confidence |
|---|---|---|---|---|
| `CarParams` | card | controlsd, joystickd, maneuversd, modeld, modeld_snpe, modeld_tinygrad, plannerd, radard, selfdrived, torqued | common/params_keys.h:21 | VERIFIED |
| `CarParamsSP` | card | controlsd, selfdrived | common/params_keys.h:125 | VERIFIED |
| `CarParamsCache` | none parsed in runtime source | card | common/params_keys.h:22 | VERIFIED |
| `CarParamsPersistent` | none parsed in runtime source | card, ui | common/params_keys.h:23 | VERIFIED |
| `CarParamsPrevRoute` | card | torqued | common/params_keys.h:24 | VERIFIED |
| `ControlsReady` | none parsed in runtime source | none parsed in runtime source | common/params_keys.h:26 | VERIFIED |
| `IsDriverViewEnabled` | none parsed in runtime source | hardwared, manager | common/params_keys.h:55 | VERIFIED |
| `DisableLogging` | none parsed in runtime source | manager | common/params_keys.h:29 | VERIFIED |
| `JoystickDebugMode` | none parsed in runtime source | manager | common/params_keys.h:65 | VERIFIED |
| `LongitudinalManeuverMode` | none parsed in runtime source | manager | common/params_keys.h:77 | VERIFIED |
| `UbloxAvailable` | manager | common/gps.py, manager | common/params_keys.h:107 | VERIFIED |
| `EnableGithubRunner` | none parsed in runtime source | manager | common/params_keys.h:129 | VERIFIED |
| `ModelManager_ActiveBundle` | models_manager | sunnypilot/models/helpers.py | common/params_keys.h:142 | VERIFIED |
| `ModelRunnerTypeCache` | sunnypilot/models/helpers.py | sunnypilot/models/helpers.py | common/params_keys.h:130 | VERIFIED |
| `CameraDebugExpGain` | none parsed in runtime source | camerad | common/params_keys.h:18 | VERIFIED |
| `CameraDebugExpTime` | none parsed in runtime source | camerad | common/params_keys.h:19 | VERIFIED |
| `SecOCKey` | card | card | common/params_keys.h:101 | VERIFIED |
| `DynamicExperimentalControl` | none parsed in runtime source | card, sunnypilot/selfdrive/controls/lib/dec/dec.py | common/params_keys.h:169 | VERIFIED |
| `OpenpilotEnabledToggle` | none parsed in runtime source | card | common/params_keys.h:94 | VERIFIED |
| `PandaSignatures` | pandad | none parsed in runtime source | common/params_keys.h:97 | VERIFIED |

## Verified Chains

- VERIFIED: `card` publishes `carParams`/`carParamsSP` and writes `CarParams`/`CarParamsSP` params for downstream daemons (`selfdrive/car/card.py:77`, `selfdrive/car/card.py:171`, `selfdrive/car/card.py:177`).
- INFERRED: `modeld_snpe`/`modeld_tinygrad` consume VisionIPC road/wide streams and publish `modelV2`, `drivingModelData`, and `cameraOdometry`; `calibrationd`, `locationd`, `plannerd`, `controlsd`, and UI consume those downstream messages (`sunnypilot/modeld/modeld.py:145`, `sunnypilot/modeld/modeld.py:160`, `selfdrive/locationd/calibrationd.py:260`, `selfdrive/locationd/locationd.py:245`, `selfdrive/controls/plannerd.py:21`, `selfdrive/controls/controlsd.py:42`, `selfdrive/ui/ui.cc:105`).
- INFERRED: Panda/CAN flow is native/Python Panda support -> `can`/`pandaStates`; `card` consumes `can` and publishes `carState`, `carParams`, `carOutput`, `liveTracks`, and `sendcan`; controls publishes `carControl`, and `card` translates it back to vehicle interface output (`selfdrive/car/card.py:75`, `selfdrive/car/card.py:77`, `selfdrive/controls/controlsd.py:46`).

Full machine-readable data: `AI/Omniscient/generated/relationship-index.json`.
