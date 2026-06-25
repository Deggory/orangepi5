# selfdrive

- VERIFIED analyzed commit: `3ad69b20b2c38172ea24c8388354ee95eca8412a`.
- VERIFIED tracked files in subsystem: `488`.
- VERIFIED category counts: `binary or Git LFS pointer`=60, `configuration`=18, `documentation`=5, `source`=301, `test`=80, `unknown`=24.
- INFERRED subsystem purpose: driving stack runtime subsystems.

## Directory Map

| Directory | Files | Category mix | Purpose | Confidence |
|---|---:|---|---|---|
| `selfdrive/SConscript` | 1 | configuration:1 | driving stack runtime subsystems | INFERRED |
| `selfdrive/__init__.py` | 1 | source:1 | driving stack runtime subsystems | INFERRED |
| `selfdrive/assets` | 82 | binary or Git LFS pointer:57, configuration:1, source:3, unknown:21 | driving stack runtime subsystems | INFERRED |
| `selfdrive/car` | 15 | documentation:1, source:6, test:8 | vehicle interface orchestration and car tests | INFERRED |
| `selfdrive/controls` | 30 | configuration:5, source:18, test:7 | planning, radar fusion, lateral/longitudinal controls | INFERRED |
| `selfdrive/debug` | 42 | documentation:1, source:40, test:1 | driving stack runtime subsystems | INFERRED |
| `selfdrive/locationd` | 17 | configuration:3, source:10, test:4 | calibration, pose, live parameters and torque estimation | INFERRED |
| `selfdrive/modeld` | 28 | binary or Git LFS pointer:3, configuration:1, documentation:1, source:18, test:2, unknown:3 | stock model daemons and model support | INFERRED |
| `selfdrive/monitoring` | 4 | documentation:1, source:2, test:1 | driver monitoring logic | INFERRED |
| `selfdrive/pandad` | 23 | configuration:2, source:13, test:8 | Panda wrapper and native bridge | INFERRED |
| `selfdrive/selfdrived` | 8 | configuration:1, source:4, test:3 | driving stack runtime subsystems | INFERRED |
| `selfdrive/test` | 35 | test:35 | process replay and integration tests | INFERRED |
| `selfdrive/ui` | 202 | configuration:4, documentation:1, source:186, test:11 | Qt UI, onroad rendering, widgets, translations and UI tests | INFERRED |

## Important Files

| File | Category | Role | Evidence | Confidence |
|---|---|---|---|---|
| `selfdrive/car/card.py` | source | vehicle interface orchestration and car tests | `selfdrive/car/card.py`:38 | VERIFIED |
| `selfdrive/controls/controlsd.py` | source | planning, radar fusion, lateral/longitudinal controls | `selfdrive/controls/controlsd.py`:29 | VERIFIED |
| `selfdrive/controls/plannerd.py` | source | planning, radar fusion, lateral/longitudinal controls | `selfdrive/controls/plannerd.py`:11 | VERIFIED |
| `selfdrive/controls/radard.py` | source | planning, radar fusion, lateral/longitudinal controls | `selfdrive/controls/radard.py`:29 | VERIFIED |
| `selfdrive/locationd/calibrationd.py` | source | calibration, pose, live parameters and torque estimation | `selfdrive/locationd/calibrationd.py`:45 | VERIFIED |
| `selfdrive/locationd/locationd.py` | source | calibration, pose, live parameters and torque estimation | `selfdrive/locationd/locationd.py`:36 | VERIFIED |
| `selfdrive/ui/ui.cc` | source | Qt UI, onroad rendering, widgets, translations and UI tests | `selfdrive/ui/ui.cc`:1 | VERIFIED |
| `selfdrive/ui/qt/onroad/model.cc` | source | Qt UI, onroad rendering, widgets, translations and UI tests | `selfdrive/ui/qt/onroad/model.cc`:1 | VERIFIED |
| `selfdrive/ui/qt/widgets/cameraview.cc` | source | Qt UI, onroad rendering, widgets, translations and UI tests | `selfdrive/ui/qt/widgets/cameraview.cc`:1 | VERIFIED |
| `selfdrive/pandad/pandad.py` | source | Panda wrapper and native bridge | `selfdrive/pandad/pandad.py`:16 | VERIFIED |
| `selfdrive/SConscript` | configuration | driving stack runtime subsystems | `selfdrive/SConscript`:1 | VERIFIED |
| `selfdrive/controls/lib/lateral_mpc_lib/SConscript` | configuration | planning, radar fusion, lateral/longitudinal controls | `selfdrive/controls/lib/lateral_mpc_lib/SConscript`:1 | VERIFIED |
| `selfdrive/controls/lib/longitudinal_mpc_lib/SConscript` | configuration | planning, radar fusion, lateral/longitudinal controls | `selfdrive/controls/lib/longitudinal_mpc_lib/SConscript`:1 | VERIFIED |
| `selfdrive/locationd/SConscript` | configuration | calibration, pose, live parameters and torque estimation | `selfdrive/locationd/SConscript`:1 | VERIFIED |
| `selfdrive/modeld/SConscript` | configuration | stock model daemons and model support | `selfdrive/modeld/SConscript`:1 | VERIFIED |
| `selfdrive/modeld/modeld.py` | source | stock model daemons and model support | `selfdrive/modeld/modeld.py`:43 | VERIFIED |
| `selfdrive/pandad/SConscript` | configuration | Panda wrapper and native bridge | `selfdrive/pandad/SConscript`:1 | VERIFIED |
| `selfdrive/ui/SConscript` | configuration | Qt UI, onroad rendering, widgets, translations and UI tests | `selfdrive/ui/SConscript`:19 | VERIFIED |
| `selfdrive/ui/sunnypilot/SConscript` | configuration | Qt UI, onroad rendering, widgets, translations and UI tests | `selfdrive/ui/sunnypilot/SConscript`:1 | VERIFIED |

## Runtime And Interface Evidence


### Managed Processes

| Process | Type | Target | Condition | Evidence |
|---|---|---|---|---|
| `modeld` | PythonProcess | `selfdrive.modeld.modeld` | `and_(only_onroad, is_stock_model))` | `system/manager/process_config.py:109` |
| `dmonitoringmodeld` | PythonProcess | `selfdrive.modeld.dmonitoringmodeld` | `driverview, enabled=(not NO_DM))` | `system/manager/process_config.py:110` |
| `ui` | NativeProcess | `selfdrive/ui` | `always_run, watchdog_max_dt=(5 if not PC else None))` | `system/manager/process_config.py:113` |
| `soundd` | PythonProcess | `selfdrive.ui.soundd` | `only_onroad, enabled=not PC)` | `system/manager/process_config.py:114` |
| `locationd` | PythonProcess | `selfdrive.locationd.locationd` | `only_onroad)` | `system/manager/process_config.py:115` |
| `_pandad` | NativeProcess | `selfdrive/pandad` | `always_run, enabled=False)` | `system/manager/process_config.py:116` |
| `calibrationd` | PythonProcess | `selfdrive.locationd.calibrationd` | `only_onroad)` | `system/manager/process_config.py:117` |
| `torqued` | PythonProcess | `selfdrive.locationd.torqued` | `only_onroad)` | `system/manager/process_config.py:118` |
| `controlsd` | PythonProcess | `selfdrive.controls.controlsd` | `and_(not_joystick, iscar))` | `system/manager/process_config.py:119` |
| `selfdrived` | PythonProcess | `selfdrive.selfdrived.selfdrived` | `only_onroad)` | `system/manager/process_config.py:121` |
| `card` | PythonProcess | `selfdrive.car.card` | `only_onroad)` | `system/manager/process_config.py:122` |
| `dmonitoringd` | PythonProcess | `selfdrive.monitoring.dmonitoringd` | `driverview, enabled=(not NO_DM))` | `system/manager/process_config.py:124` |
| `pandad` | PythonProcess | `selfdrive.pandad.pandad` | `always_run)` | `system/manager/process_config.py:126` |
| `paramsd` | PythonProcess | `selfdrive.locationd.paramsd` | `only_onroad)` | `system/manager/process_config.py:127` |
| `plannerd` | PythonProcess | `selfdrive.controls.plannerd` | `not_long_maneuver)` | `system/manager/process_config.py:130` |
| `radard` | PythonProcess | `selfdrive.controls.radard` | `only_onroad)` | `system/manager/process_config.py:132` |

### Interface Counts

| Interface kind | Count | Notes |
|---|---:|---|
| publishers | 82 | Full records in `AI/Omniscient/generated/*-index.json`. |
| subscribers | 37 | Full records in `AI/Omniscient/generated/*-index.json`. |
| params | 163 | Full records in `AI/Omniscient/generated/*-index.json`. |
| env | 61 | Full records in `AI/Omniscient/generated/*-index.json`. |
| imports | 1052 | Full records in `AI/Omniscient/generated/*-index.json`. |
| includes | 912 | Full records in `AI/Omniscient/generated/*-index.json`. |
| cython | 4 | Full records in `AI/Omniscient/generated/*-index.json`. |
| opencl | 2 | Full records in `AI/Omniscient/generated/*-index.json`. |
| scons | 8 | Full records in `AI/Omniscient/generated/*-index.json`. |
| models | 3 | Full records in `AI/Omniscient/generated/*-index.json`. |
| tests | 80 | Full records in `AI/Omniscient/generated/*-index.json`. |

### Publisher Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `selfdrive/car/card.py` | 77 | `sendcan, carState, carParams, carOutput, liveTracks` | VERIFIED |
| `selfdrive/controls/controlsd.py` | 46 | `carControl, controlsState` | VERIFIED |
| `selfdrive/controls/plannerd.py` | 21 | `longitudinalPlan, driverAssistance, longitudinalPlanSP` | VERIFIED |
| `selfdrive/controls/radard.py` | 265 | `radarState` | VERIFIED |
| `selfdrive/debug/car/disable_ecu.py` | 8 | `sendcan` | VERIFIED |
| `selfdrive/debug/car/ecu_addrs.py` | 23 | `sendcan` | VERIFIED |
| `selfdrive/debug/car/fw_versions.py` | 27 | `sendcan` | VERIFIED |
| `selfdrive/debug/car/vin.py` | 20 | `sendcan` | VERIFIED |
| `selfdrive/debug/cycle_alerts.py` | 60 | `selfdriveState, pandaStates, deviceState` | VERIFIED |
| `selfdrive/debug/uiview.py` | 28 | `controlsState, deviceState, pandaStates, carParams` | VERIFIED |
| `selfdrive/locationd/calibrationd.py` | 260 | `liveCalibration` | VERIFIED |
| `selfdrive/locationd/locationd.py` | 245 | `livePose` | VERIFIED |

### Subscriber Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `selfdrive/car/car_specific.py` | 21 | `gpsLocation, gpsLocationExternal` | VERIFIED |
| `selfdrive/car/card.py` | 75 | `can` | VERIFIED |
| `selfdrive/car/card.py` | 76 | `pandaStates, carControl, onroadEvents` | VERIFIED |
| `selfdrive/controls/plannerd.py` | 22 | `carControl, carState, controlsState, liveParameters, radarState, modelV2, selfdriveState` | VERIFIED |
| `selfdrive/controls/radard.py` | 264 | `modelV2, carState, liveTracks` | VERIFIED |
| `selfdrive/debug/can_print_changes.py` | 41 | `can` | VERIFIED |
| `selfdrive/debug/can_printer.py` | 11 | `can` | VERIFIED |
| `selfdrive/debug/can_table.py` | 30 | `can` | VERIFIED |
| `selfdrive/debug/car/disable_ecu.py` | 9 | `can` | VERIFIED |
| `selfdrive/debug/car/ecu_addrs.py` | 22 | `can` | VERIFIED |
| `selfdrive/debug/car/fw_versions.py` | 25 | `can` | VERIFIED |
| `selfdrive/debug/car/fw_versions.py` | 26 | `pandaStates` | VERIFIED |

### Param Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `selfdrive/car/card.py` | 40 | `ObdMultiplexingEnabled` | VERIFIED |
| `selfdrive/car/card.py` | 42 | `ObdMultiplexingChanged` | VERIFIED |
| `selfdrive/car/card.py` | 43 | `ObdMultiplexingEnabled` | VERIFIED |
| `selfdrive/car/card.py` | 44 | `ObdMultiplexingChanged` | VERIFIED |
| `selfdrive/car/card.py` | 99 | `ExperimentalLongitudinalEnabled` | VERIFIED |
| `selfdrive/car/card.py` | 103 | `CarParamsCache` | VERIFIED |
| `selfdrive/car/card.py` | 108 | `CarPlatformBundle` | VERIFIED |
| `selfdrive/car/card.py` | 117 | `FirmwareQueryDone` | VERIFIED |
| `selfdrive/car/card.py` | 123 | `DisengageOnAccelerator` | VERIFIED |
| `selfdrive/car/card.py` | 133 | `DynamicExperimentalControl` | VERIFIED |
| `selfdrive/car/card.py` | 135 | `OpenpilotEnabledToggle` | VERIFIED |
| `selfdrive/car/card.py` | 145 | `IsReleaseBranch` | VERIFIED |

### Environment Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `selfdrive/car/tests/test_models.py` | 162 | `COMMA_CACHE` | VERIFIED |
| `selfdrive/debug/measure_torque_time_to_max.py` | 20 | `ZMQ` | VERIFIED |
| `selfdrive/locationd/calibrationd.py` | 42 | `DEBUG` | VERIFIED |
| `selfdrive/locationd/locationd.py` | 20 | `NO_IMU` | VERIFIED |
| `selfdrive/locationd/locationd.py` | 242 | `DEBUG` | VERIFIED |
| `selfdrive/locationd/locationd.py` | 243 | `SIMULATION` | VERIFIED |
| `selfdrive/locationd/paramsd.py` | 129 | `DEBUG` | VERIFIED |
| `selfdrive/locationd/paramsd.py` | 130 | `REPLAY` | VERIFIED |
| `selfdrive/modeld/dmonitoringmodeld.py` | 8 | `QCOM` | VERIFIED |
| `selfdrive/modeld/dmonitoringmodeld.py` | 10 | `GPU` | VERIFIED |
| `selfdrive/modeld/dmonitoringmodeld.py` | 36 | `SEND_RAW_PRED` | VERIFIED |
| `selfdrive/modeld/fill_model_msg.py` | 7 | `SEND_RAW_PRED` | VERIFIED |

## File Inventory

| File | Category | Confidence |
|---|---|---|
| `selfdrive/SConscript` | configuration | VERIFIED |
| `selfdrive/__init__.py` | source | VERIFIED |
| `selfdrive/assets/.gitignore` | configuration | VERIFIED |
| `selfdrive/assets/assets.qrc` | source | VERIFIED |
| `selfdrive/assets/body/awake.gif` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/body/sleep.gif` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/compress-images.sh` | source | VERIFIED |
| `selfdrive/assets/fonts/Inter-Black.ttf` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/fonts/Inter-Bold.ttf` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/fonts/Inter-ExtraBold.ttf` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/fonts/Inter-ExtraLight.ttf` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/fonts/Inter-Light.ttf` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/fonts/Inter-Medium.ttf` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/fonts/Inter-Regular.ttf` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/fonts/Inter-SemiBold.ttf` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/fonts/Inter-Thin.ttf` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/fonts/JetBrainsMono-Medium.ttf` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/icons/close.svg` | unknown | VERIFIED |
| `selfdrive/assets/images/button_flag.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/images/button_home.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/images/button_settings.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/images/triangle.svg` | unknown | VERIFIED |
| `selfdrive/assets/img_chffr_wheel.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/img_circled_check.svg` | unknown | VERIFIED |
| `selfdrive/assets/img_circled_slash.svg` | unknown | VERIFIED |
| `selfdrive/assets/img_continue_triangle.svg` | unknown | VERIFIED |
| `selfdrive/assets/img_couch.svg` | unknown | VERIFIED |
| `selfdrive/assets/img_driver_face.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/img_experimental.svg` | unknown | VERIFIED |
| `selfdrive/assets/img_experimental_grey.svg` | unknown | VERIFIED |
| `selfdrive/assets/img_experimental_white.svg` | unknown | VERIFIED |
| `selfdrive/assets/img_eye_closed.svg` | unknown | VERIFIED |
| `selfdrive/assets/img_eye_open.svg` | unknown | VERIFIED |
| `selfdrive/assets/img_spinner_comma.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/img_spinner_track.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/fcc.html` | unknown | VERIFIED |
| `selfdrive/assets/offroad/icon_calibration.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/icon_checkmark.svg` | unknown | VERIFIED |
| `selfdrive/assets/offroad/icon_chevron_right.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/icon_close.svg` | unknown | VERIFIED |
| `selfdrive/assets/offroad/icon_disengage_on_accelerator.svg` | unknown | VERIFIED |
| `selfdrive/assets/offroad/icon_lock_closed.svg` | unknown | VERIFIED |
| `selfdrive/assets/offroad/icon_menu.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/icon_metric.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/icon_minus.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/icon_monitoring.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/icon_network.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/icon_road.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/icon_settings.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/icon_shell.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/icon_speed_limit.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/icon_warning.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/offroad/icon_wifi_strength_full.svg` | unknown | VERIFIED |
| `selfdrive/assets/offroad/icon_wifi_strength_high.svg` | unknown | VERIFIED |
| `selfdrive/assets/offroad/icon_wifi_strength_low.svg` | unknown | VERIFIED |
| `selfdrive/assets/offroad/icon_wifi_strength_medium.svg` | unknown | VERIFIED |
| `selfdrive/assets/offroad/icon_wifi_uploading.svg` | unknown | VERIFIED |
| `selfdrive/assets/sounds/disengage.wav` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/sounds/engage.wav` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/sounds/prompt.wav` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/sounds/prompt_distracted.wav` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/sounds/refuse.wav` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/sounds/warning_immediate.wav` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/sounds/warning_soft.wav` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/strip-svg-metadata.sh` | source | VERIFIED |
| `selfdrive/assets/training/step0.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step1.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step10.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step11.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step12.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step13.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step14.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step15.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step16.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step17.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step18.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step2.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step3.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step4.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step5.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step6.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step7.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step8.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/assets/training/step9.png` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/car/CARS_template.md` | documentation | VERIFIED |
| `selfdrive/car/__init__.py` | source | VERIFIED |
| `selfdrive/car/car_specific.py` | source | VERIFIED |
| `selfdrive/car/card.py` | source | VERIFIED |
| `selfdrive/car/cruise.py` | source | VERIFIED |
| `selfdrive/car/docs.py` | source | VERIFIED |
| `selfdrive/car/helpers.py` | source | VERIFIED |
| `selfdrive/car/tests/.gitignore` | test | VERIFIED |
| `selfdrive/car/tests/__init__.py` | test | VERIFIED |
| `selfdrive/car/tests/big_cars_test.sh` | test | VERIFIED |
| `selfdrive/car/tests/test_car_interfaces.py` | test | VERIFIED |
| `selfdrive/car/tests/test_cruise_speed.py` | test | VERIFIED |
| `selfdrive/car/tests/test_docs.py` | test | VERIFIED |
| `selfdrive/car/tests/test_models.py` | test | VERIFIED |
| `selfdrive/car/tests/test_models_segs.txt` | test | VERIFIED |
| `selfdrive/controls/.gitignore` | configuration | VERIFIED |
| `selfdrive/controls/__init__.py` | source | VERIFIED |
| `selfdrive/controls/controlsd.py` | source | VERIFIED |
| `selfdrive/controls/lib/__init__.py` | source | VERIFIED |
| `selfdrive/controls/lib/desire_helper.py` | source | VERIFIED |
| `selfdrive/controls/lib/drive_helpers.py` | source | VERIFIED |
| `selfdrive/controls/lib/latcontrol.py` | source | VERIFIED |
| `selfdrive/controls/lib/latcontrol_angle.py` | source | VERIFIED |
| `selfdrive/controls/lib/latcontrol_pid.py` | source | VERIFIED |
| `selfdrive/controls/lib/latcontrol_torque.py` | source | VERIFIED |
| `selfdrive/controls/lib/lateral_mpc_lib/.gitignore` | configuration | VERIFIED |
| `selfdrive/controls/lib/lateral_mpc_lib/SConscript` | configuration | VERIFIED |
| `selfdrive/controls/lib/lateral_mpc_lib/__init__.py` | source | VERIFIED |
| `selfdrive/controls/lib/lateral_mpc_lib/lat_mpc.py` | source | VERIFIED |
| `selfdrive/controls/lib/ldw.py` | source | VERIFIED |
| `selfdrive/controls/lib/longcontrol.py` | source | VERIFIED |
| `selfdrive/controls/lib/longitudinal_mpc_lib/.gitignore` | configuration | VERIFIED |
| `selfdrive/controls/lib/longitudinal_mpc_lib/SConscript` | configuration | VERIFIED |
| `selfdrive/controls/lib/longitudinal_mpc_lib/__init__.py` | source | VERIFIED |
| `selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py` | source | VERIFIED |
| `selfdrive/controls/lib/longitudinal_planner.py` | source | VERIFIED |
| `selfdrive/controls/lib/tests/__init__.py` | test | VERIFIED |
| `selfdrive/controls/lib/tests/test_latcontrol.py` | test | VERIFIED |
| `selfdrive/controls/plannerd.py` | source | VERIFIED |
| `selfdrive/controls/radard.py` | source | VERIFIED |
| `selfdrive/controls/tests/__init__.py` | test | VERIFIED |
| `selfdrive/controls/tests/test_following_distance.py` | test | VERIFIED |
| `selfdrive/controls/tests/test_lateral_mpc.py` | test | VERIFIED |
| `selfdrive/controls/tests/test_leads.py` | test | VERIFIED |
| `selfdrive/controls/tests/test_longcontrol.py` | test | VERIFIED |
| `selfdrive/debug/README.md` | documentation | VERIFIED |
| `selfdrive/debug/__init__.py` | source | VERIFIED |
| `selfdrive/debug/can_print_changes.py` | source | VERIFIED |
| `selfdrive/debug/can_printer.py` | source | VERIFIED |
| `selfdrive/debug/can_table.py` | source | VERIFIED |
| `selfdrive/debug/car/disable_ecu.py` | source | VERIFIED |
| `selfdrive/debug/car/ecu_addrs.py` | source | VERIFIED |
| `selfdrive/debug/car/fw_versions.py` | source | VERIFIED |
| `selfdrive/debug/car/vin.py` | source | VERIFIED |
| `selfdrive/debug/check_can_parser_performance.py` | source | VERIFIED |
| `selfdrive/debug/check_freq.py` | source | VERIFIED |
| `selfdrive/debug/check_lag.py` | source | VERIFIED |
| `selfdrive/debug/check_timings.py` | source | VERIFIED |
| `selfdrive/debug/clear_dtc.py` | source | VERIFIED |
| `selfdrive/debug/count_events.py` | source | VERIFIED |
| `selfdrive/debug/cpu_usage_stat.py` | source | VERIFIED |
| `selfdrive/debug/cycle_alerts.py` | source | VERIFIED |
| `selfdrive/debug/debug_fw_fingerprinting_offline.py` | source | VERIFIED |
| `selfdrive/debug/dump.py` | source | VERIFIED |
| `selfdrive/debug/dump_car_docs.py` | source | VERIFIED |
| `selfdrive/debug/filter_log_message.py` | source | VERIFIED |
| `selfdrive/debug/fingerprint_from_route.py` | source | VERIFIED |
| `selfdrive/debug/format_fingerprints.py` | source | VERIFIED |
| `selfdrive/debug/fuzz_fw_fingerprint.py` | source | VERIFIED |
| `selfdrive/debug/get_fingerprint.py` | source | VERIFIED |
| `selfdrive/debug/hyundai_enable_radar_points.py` | source | VERIFIED |
| `selfdrive/debug/live_cpu_and_temp.py` | source | VERIFIED |
| `selfdrive/debug/max_lat_accel.py` | source | VERIFIED |
| `selfdrive/debug/measure_modeld_packet_drop.py` | source | VERIFIED |
| `selfdrive/debug/measure_torque_time_to_max.py` | source | VERIFIED |
| `selfdrive/debug/print_docs_diff.py` | source | VERIFIED |
| `selfdrive/debug/print_flags.py` | source | VERIFIED |
| `selfdrive/debug/qlog_size.py` | source | VERIFIED |
| `selfdrive/debug/read_dtc_status.py` | source | VERIFIED |
| `selfdrive/debug/run_process_on_route.py` | source | VERIFIED |
| `selfdrive/debug/set_car_params.py` | source | VERIFIED |
| `selfdrive/debug/show_matching_cars.py` | source | VERIFIED |
| `selfdrive/debug/test_fw_query_on_routes.py` | test | VERIFIED |
| `selfdrive/debug/touch_replay.py` | source | VERIFIED |
| `selfdrive/debug/toyota_eps_factor.py` | source | VERIFIED |
| `selfdrive/debug/uiview.py` | source | VERIFIED |
| `selfdrive/debug/vw_mqb_config.py` | source | VERIFIED |
| `selfdrive/locationd/.gitignore` | configuration | VERIFIED |
| `selfdrive/locationd/SConscript` | configuration | VERIFIED |
| `selfdrive/locationd/__init__.py` | source | VERIFIED |
| `selfdrive/locationd/calibrationd.py` | source | VERIFIED |
| `selfdrive/locationd/helpers.py` | source | VERIFIED |
| `selfdrive/locationd/locationd.py` | source | VERIFIED |
| `selfdrive/locationd/models/.gitignore` | configuration | VERIFIED |
| `selfdrive/locationd/models/__init__.py` | source | VERIFIED |
| `selfdrive/locationd/models/car_kf.py` | source | VERIFIED |
| `selfdrive/locationd/models/constants.py` | source | VERIFIED |
| `selfdrive/locationd/models/pose_kf.py` | source | VERIFIED |
| `selfdrive/locationd/paramsd.py` | source | VERIFIED |
| `selfdrive/locationd/test/.gitignore` | test | VERIFIED |
| `selfdrive/locationd/test/__init__.py` | test | VERIFIED |
| `selfdrive/locationd/test/test_calibrationd.py` | test | VERIFIED |
| `selfdrive/locationd/test/test_locationd_scenarios.py` | test | VERIFIED |
| `selfdrive/locationd/torqued.py` | source | VERIFIED |
| `selfdrive/modeld/SConscript` | configuration | VERIFIED |
| `selfdrive/modeld/__init__.py` | source | VERIFIED |
| `selfdrive/modeld/constants.py` | source | VERIFIED |
| `selfdrive/modeld/dmonitoringmodeld.py` | source | VERIFIED |
| `selfdrive/modeld/fill_model_msg.py` | source | VERIFIED |
| `selfdrive/modeld/get_model_metadata.py` | source | VERIFIED |
| `selfdrive/modeld/modeld.py` | source | VERIFIED |
| `selfdrive/modeld/models/README.md` | documentation | VERIFIED |
| `selfdrive/modeld/models/__init__.py` | source | VERIFIED |
| `selfdrive/modeld/models/commonmodel.cc` | source | VERIFIED |
| `selfdrive/modeld/models/commonmodel.h` | source | VERIFIED |
| `selfdrive/modeld/models/commonmodel.pxd` | source | VERIFIED |
| `selfdrive/modeld/models/commonmodel_pyx.pxd` | source | VERIFIED |
| `selfdrive/modeld/models/commonmodel_pyx.pyx` | source | VERIFIED |
| `selfdrive/modeld/models/dmonitoring_model.current` | unknown | VERIFIED |
| `selfdrive/modeld/models/dmonitoring_model.onnx` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/modeld/models/driving_policy.onnx` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/modeld/models/driving_vision.onnx` | binary or Git LFS pointer | VERIFIED |
| `selfdrive/modeld/parse_model_outputs.py` | source | VERIFIED |
| `selfdrive/modeld/runners/tinygrad_helpers.py` | source | VERIFIED |
| `selfdrive/modeld/tests/__init__.py` | test | VERIFIED |
| `selfdrive/modeld/tests/test_modeld.py` | test | VERIFIED |
| `selfdrive/modeld/transforms/loadyuv.cc` | source | VERIFIED |
| `selfdrive/modeld/transforms/loadyuv.cl` | unknown | VERIFIED |
| `selfdrive/modeld/transforms/loadyuv.h` | source | VERIFIED |
| `selfdrive/modeld/transforms/transform.cc` | source | VERIFIED |
| `selfdrive/modeld/transforms/transform.cl` | unknown | VERIFIED |
| `selfdrive/modeld/transforms/transform.h` | source | VERIFIED |
| `selfdrive/monitoring/README.md` | documentation | VERIFIED |
| `selfdrive/monitoring/dmonitoringd.py` | source | VERIFIED |
| `selfdrive/monitoring/helpers.py` | source | VERIFIED |
| `selfdrive/monitoring/test_monitoring.py` | test | VERIFIED |
| `selfdrive/pandad/.gitignore` | configuration | VERIFIED |
| `selfdrive/pandad/SConscript` | configuration | VERIFIED |
| `selfdrive/pandad/__init__.py` | source | VERIFIED |
| `selfdrive/pandad/can_list_to_can_capnp.cc` | source | VERIFIED |
| `selfdrive/pandad/main.cc` | source | VERIFIED |
| `selfdrive/pandad/panda.cc` | source | VERIFIED |
| `selfdrive/pandad/panda.h` | source | VERIFIED |
| `selfdrive/pandad/panda_comms.cc` | source | VERIFIED |
| `selfdrive/pandad/panda_comms.h` | source | VERIFIED |
| `selfdrive/pandad/panda_safety.cc` | source | VERIFIED |
| `selfdrive/pandad/pandad.cc` | source | VERIFIED |
| `selfdrive/pandad/pandad.h` | source | VERIFIED |
| `selfdrive/pandad/pandad.py` | source | VERIFIED |
| `selfdrive/pandad/pandad_api_impl.pyx` | source | VERIFIED |
| `selfdrive/pandad/spi.cc` | source | VERIFIED |
| `selfdrive/pandad/tests/__init__.py` | test | VERIFIED |
| `selfdrive/pandad/tests/bootstub.panda.bin` | test | VERIFIED |
| `selfdrive/pandad/tests/bootstub.panda_h7.bin` | test | VERIFIED |
| `selfdrive/pandad/tests/bootstub.panda_h7_spiv0.bin` | test | VERIFIED |
| `selfdrive/pandad/tests/test_pandad.py` | test | VERIFIED |
| `selfdrive/pandad/tests/test_pandad_loopback.py` | test | VERIFIED |
| `selfdrive/pandad/tests/test_pandad_spi.py` | test | VERIFIED |
| `selfdrive/pandad/tests/test_pandad_usbprotocol.cc` | test | VERIFIED |
| `selfdrive/selfdrived/alertmanager.py` | source | VERIFIED |
| `selfdrive/selfdrived/alerts_offroad.json` | configuration | VERIFIED |
| `selfdrive/selfdrived/events.py` | source | VERIFIED |
| `selfdrive/selfdrived/selfdrived.py` | source | VERIFIED |
| `selfdrive/selfdrived/state.py` | source | VERIFIED |
| `selfdrive/selfdrived/tests/test_alertmanager.py` | test | VERIFIED |
| `selfdrive/selfdrived/tests/test_alerts.py` | test | VERIFIED |
| `selfdrive/selfdrived/tests/test_state_machine.py` | test | VERIFIED |
| `selfdrive/test/.gitignore` | test | VERIFIED |
| `selfdrive/test/__init__.py` | test | VERIFIED |
| `selfdrive/test/ci_shell.sh` | test | VERIFIED |
| `selfdrive/test/cpp_harness.py` | test | VERIFIED |
| `selfdrive/test/docker_build.sh` | test | VERIFIED |
| `selfdrive/test/docker_common.sh` | test | VERIFIED |
| `selfdrive/test/fuzzy_generation.py` | test | VERIFIED |
| `selfdrive/test/helpers.py` | test | VERIFIED |
| `selfdrive/test/longitudinal_maneuvers/.gitignore` | test | VERIFIED |
| `selfdrive/test/longitudinal_maneuvers/__init__.py` | test | VERIFIED |
| `selfdrive/test/longitudinal_maneuvers/maneuver.py` | test | VERIFIED |
| `selfdrive/test/longitudinal_maneuvers/plant.py` | test | VERIFIED |
| `selfdrive/test/longitudinal_maneuvers/test_longitudinal.py` | test | VERIFIED |
| `selfdrive/test/process_replay/.gitignore` | test | VERIFIED |
| `selfdrive/test/process_replay/README.md` | test | VERIFIED |
| `selfdrive/test/process_replay/__init__.py` | test | VERIFIED |
| `selfdrive/test/process_replay/capture.py` | test | VERIFIED |
| `selfdrive/test/process_replay/compare_logs.py` | test | VERIFIED |
| `selfdrive/test/process_replay/migration.py` | test | VERIFIED |
| `selfdrive/test/process_replay/model_replay.py` | test | VERIFIED |
| `selfdrive/test/process_replay/process_replay.py` | test | VERIFIED |
| `selfdrive/test/process_replay/ref_commit` | test | VERIFIED |
| `selfdrive/test/process_replay/regen.py` | test | VERIFIED |
| `selfdrive/test/process_replay/regen_all.py` | test | VERIFIED |
| `selfdrive/test/process_replay/test_fuzzy.py` | test | VERIFIED |
| `selfdrive/test/process_replay/test_processes.py` | test | VERIFIED |
| `selfdrive/test/process_replay/test_regen.py` | test | VERIFIED |
| `selfdrive/test/process_replay/vision_meta.py` | test | VERIFIED |
| `selfdrive/test/scons_build_test.sh` | test | VERIFIED |
| `selfdrive/test/setup_device_ci.sh` | test | VERIFIED |
| `selfdrive/test/setup_vsound.sh` | test | VERIFIED |
| `selfdrive/test/setup_xvfb.sh` | test | VERIFIED |
| `selfdrive/test/test_onroad.py` | test | VERIFIED |
| `selfdrive/test/test_updated.py` | test | VERIFIED |
| `selfdrive/test/update_ci_routes.py` | test | VERIFIED |
| `selfdrive/ui/.gitignore` | configuration | VERIFIED |
| `selfdrive/ui/SConscript` | configuration | VERIFIED |
| `selfdrive/ui/__init__.py` | source | VERIFIED |
| `selfdrive/ui/installer/continue_openpilot.sh` | source | VERIFIED |
| `selfdrive/ui/installer/installer.cc` | source | VERIFIED |
| `selfdrive/ui/installer/installer.h` | source | VERIFIED |
| `selfdrive/ui/main.cc` | source | VERIFIED |
| `selfdrive/ui/qt/api.cc` | source | VERIFIED |
| `selfdrive/ui/qt/api.h` | source | VERIFIED |
| `selfdrive/ui/qt/body.cc` | source | VERIFIED |
| `selfdrive/ui/qt/body.h` | source | VERIFIED |
| `selfdrive/ui/qt/home.cc` | source | VERIFIED |
| `selfdrive/ui/qt/home.h` | source | VERIFIED |
| `selfdrive/ui/qt/network/networking.cc` | source | VERIFIED |
| `selfdrive/ui/qt/network/networking.h` | source | VERIFIED |
| `selfdrive/ui/qt/network/networkmanager.h` | source | VERIFIED |
| `selfdrive/ui/qt/network/wifi_manager.cc` | source | VERIFIED |
| `selfdrive/ui/qt/network/wifi_manager.h` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/developer_panel.cc` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/developer_panel.h` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/driverview.cc` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/driverview.h` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/experimental_mode.cc` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/experimental_mode.h` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/firehose.cc` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/firehose.h` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/offroad_home.cc` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/offroad_home.h` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/onboarding.cc` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/onboarding.h` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/settings.cc` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/settings.h` | source | VERIFIED |
| `selfdrive/ui/qt/offroad/software_settings.cc` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/alerts.cc` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/alerts.h` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/annotated_camera.cc` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/annotated_camera.h` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/buttons.cc` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/buttons.h` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/driver_monitoring.cc` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/driver_monitoring.h` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/hud.cc` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/hud.h` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/model.cc` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/model.h` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/onroad_home.cc` | source | VERIFIED |
| `selfdrive/ui/qt/onroad/onroad_home.h` | source | VERIFIED |
| `selfdrive/ui/qt/prime_state.cc` | source | VERIFIED |
| `selfdrive/ui/qt/prime_state.h` | source | VERIFIED |
| `selfdrive/ui/qt/python_helpers.py` | source | VERIFIED |
| `selfdrive/ui/qt/qt_window.cc` | source | VERIFIED |
| `selfdrive/ui/qt/qt_window.h` | source | VERIFIED |
| `selfdrive/ui/qt/request_repeater.cc` | source | VERIFIED |
| `selfdrive/ui/qt/request_repeater.h` | source | VERIFIED |
| `selfdrive/ui/qt/setup/reset.cc` | source | VERIFIED |
| `selfdrive/ui/qt/setup/reset.h` | source | VERIFIED |
| `selfdrive/ui/qt/setup/setup.cc` | source | VERIFIED |
| `selfdrive/ui/qt/setup/setup.h` | source | VERIFIED |
| `selfdrive/ui/qt/setup/updater.cc` | source | VERIFIED |
| `selfdrive/ui/qt/setup/updater.h` | source | VERIFIED |
| `selfdrive/ui/qt/sidebar.cc` | source | VERIFIED |
| `selfdrive/ui/qt/sidebar.h` | source | VERIFIED |
| `selfdrive/ui/qt/spinner.cc` | source | VERIFIED |
| `selfdrive/ui/qt/spinner.h` | source | VERIFIED |
| `selfdrive/ui/qt/spinner_larch64` | source | VERIFIED |
| `selfdrive/ui/qt/text.cc` | source | VERIFIED |
| `selfdrive/ui/qt/text_larch64` | source | VERIFIED |
| `selfdrive/ui/qt/util.cc` | source | VERIFIED |
| `selfdrive/ui/qt/util.h` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/cameraview.cc` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/cameraview.h` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/controls.cc` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/controls.h` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/input.cc` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/input.h` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/keyboard.cc` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/keyboard.h` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/offroad_alerts.cc` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/offroad_alerts.h` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/prime.cc` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/prime.h` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/scrollview.cc` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/scrollview.h` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/ssh_keys.cc` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/ssh_keys.h` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/toggle.cc` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/toggle.h` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/wifi.cc` | source | VERIFIED |
| `selfdrive/ui/qt/widgets/wifi.h` | source | VERIFIED |
| `selfdrive/ui/qt/window.cc` | source | VERIFIED |
| `selfdrive/ui/qt/window.h` | source | VERIFIED |
| `selfdrive/ui/soundd.py` | source | VERIFIED |
| `selfdrive/ui/spinner` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/SConscript` | configuration | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/api.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/api.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/home.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/home.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/networking.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/networking.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/sunnylink/models/role_model.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/sunnylink/models/sponsor_role_model.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/sunnylink/models/user_model.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/sunnylink/services/base_device_service.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/sunnylink/services/base_device_service.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/sunnylink/services/role_service.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/sunnylink/services/role_service.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/sunnylink/services/user_service.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/sunnylink/services/user_service.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/sunnylink/sunnylink_client.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/network/sunnylink/sunnylink_client.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/offroad_home.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/offroad_home.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/device_panel.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/device_panel.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/lateral/lane_change_settings.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/lateral/lane_change_settings.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/lateral/mads_settings.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/lateral/mads_settings.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/lateral/neural_network_lateral_control.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/lateral/neural_network_lateral_control.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/lateral_panel.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/lateral_panel.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/settings.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/settings.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/software_panel.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/software_panel.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/sunnylink/sponsor_widget.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/sunnylink/sponsor_widget.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/sunnylink_panel.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/sunnylink_panel.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/trips_panel.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/trips_panel.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/vehicle/platform_selector.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/vehicle/platform_selector.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/vehicle_panel.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/offroad/settings/vehicle_panel.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/onroad/annotated_camera.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/onroad/annotated_camera.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/onroad/buttons.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/onroad/buttons.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/onroad/hud.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/onroad/hud.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/onroad/model.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/onroad/model.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/onroad/onroad_home.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/onroad/onroad_home.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/request_repeater.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/request_repeater.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/sidebar.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/sidebar.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/util.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/util.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/widgets/controls.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/widgets/controls.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/widgets/drive_stats.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/widgets/drive_stats.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/widgets/prime.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/widgets/prime.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/widgets/scrollview.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/widgets/scrollview.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/widgets/toggle.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/widgets/toggle.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/window.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/qt/window.h` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/quiet_mode.py` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/ui.cc` | source | VERIFIED |
| `selfdrive/ui/sunnypilot/ui.h` | source | VERIFIED |
| `selfdrive/ui/tests/.gitignore` | test | VERIFIED |
| `selfdrive/ui/tests/__init__.py` | test | VERIFIED |
| `selfdrive/ui/tests/body.py` | test | VERIFIED |
| `selfdrive/ui/tests/create_test_translations.sh` | test | VERIFIED |
| `selfdrive/ui/tests/cycle_offroad_alerts.py` | test | VERIFIED |
| `selfdrive/ui/tests/test_runner.cc` | test | VERIFIED |
| `selfdrive/ui/tests/test_soundd.py` | test | VERIFIED |
| `selfdrive/ui/tests/test_translations.cc` | test | VERIFIED |
| `selfdrive/ui/tests/test_translations.py` | test | VERIFIED |
| `selfdrive/ui/tests/test_ui/run.py` | test | VERIFIED |
| `selfdrive/ui/tests/test_ui/template.html` | test | VERIFIED |
| `selfdrive/ui/text` | source | VERIFIED |
| `selfdrive/ui/translations/README.md` | documentation | VERIFIED |
| `selfdrive/ui/translations/auto_translate.py` | source | VERIFIED |
| `selfdrive/ui/translations/create_badges.py` | source | VERIFIED |
| `selfdrive/ui/translations/languages.json` | configuration | VERIFIED |
| `selfdrive/ui/translations/main_ar.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_de.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_en.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_es.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_fr.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_ja.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_ko.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_nl.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_pl.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_pt-BR.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_th.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_tr.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_zh-CHS.ts` | source | VERIFIED |
| `selfdrive/ui/translations/main_zh-CHT.ts` | source | VERIFIED |
| `selfdrive/ui/ui.cc` | source | VERIFIED |
| `selfdrive/ui/ui.h` | source | VERIFIED |
| `selfdrive/ui/update_translations.py` | source | VERIFIED |
| `selfdrive/ui/watch3.cc` | source | VERIFIED |

## Unknowns

- UNKNOWN: Runtime execution, platform availability, and hardware-specific behavior are not proven by this file documentation phase.
