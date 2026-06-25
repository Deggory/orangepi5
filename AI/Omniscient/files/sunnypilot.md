# sunnypilot

- VERIFIED analyzed commit: `3ad69b20b2c38172ea24c8388354ee95eca8412a`.
- VERIFIED tracked files in subsystem: `152`.
- VERIFIED category counts: `binary or Git LFS pointer`=8, `configuration`=6, `documentation`=2, `source`=109, `test`=20, `unknown`=7.
- INFERRED subsystem purpose: sunnypilot extensions.

## Directory Map

| Directory | Files | Category mix | Purpose | Confidence |
|---|---:|---|---|---|
| `sunnypilot/SConscript` | 1 | configuration:1 | sunnypilot extensions | INFERRED |
| `sunnypilot/__init__.py` | 1 | source:1 | sunnypilot extensions | INFERRED |
| `sunnypilot/mads` | 4 | source:3, test:1 | MADS state logic | INFERRED |
| `sunnypilot/modeld` | 47 | binary or Git LFS pointer:1, configuration:2, documentation:1, source:41, unknown:2 | SNPE/ONNX/thneed model daemon variant | INFERRED |
| `sunnypilot/modeld_v2` | 39 | binary or Git LFS pointer:2, configuration:2, documentation:1, source:24, test:7, unknown:3 | Tinygrad/ONNX model daemon variant | INFERRED |
| `sunnypilot/models` | 9 | source:5, test:4 | model manager and bundle helpers | INFERRED |
| `sunnypilot/neural_network_data` | 1 | source:1 | sunnypilot extensions | INFERRED |
| `sunnypilot/selfdrive` | 38 | binary or Git LFS pointer:5, configuration:1, source:22, test:8, unknown:2 | sunnypilot-specific selfdrive extensions | INFERRED |
| `sunnypilot/sunnylink` | 12 | source:12 | Sunnylink services, backups and uploader | INFERRED |

## Important Files

| File | Category | Role | Evidence | Confidence |
|---|---|---|---|---|
| `sunnypilot/modeld/modeld.py` | source | SNPE/ONNX/thneed model daemon variant | `sunnypilot/modeld/modeld.py`:37 | VERIFIED |
| `sunnypilot/modeld_v2/modeld.py` | source | Tinygrad/ONNX model daemon variant | `sunnypilot/modeld_v2/modeld.py`:32 | VERIFIED |
| `sunnypilot/modeld_v2/model_runner.py` | source | Tinygrad/ONNX model daemon variant | `sunnypilot/modeld_v2/model_runner.py`:25 | VERIFIED |
| `sunnypilot/modeld/fill_model_msg.py` | source | SNPE/ONNX/thneed model daemon variant | `sunnypilot/modeld/fill_model_msg.py`:12 | VERIFIED |
| `sunnypilot/modeld/parse_model_outputs.py` | source | SNPE/ONNX/thneed model daemon variant | `sunnypilot/modeld/parse_model_outputs.py`:4 | VERIFIED |
| `sunnypilot/models/helpers.py` | source | model manager and bundle helpers | `sunnypilot/models/helpers.py`:14 | VERIFIED |
| `sunnypilot/models/manager.py` | source | model manager and bundle helpers | `sunnypilot/models/manager.py`:23 | VERIFIED |
| `sunnypilot/mads/state.py` | source | MADS state logic | `sunnypilot/mads/state.py`:26 | VERIFIED |
| `sunnypilot/sunnylink/uploader.py` | source | Sunnylink services, backups and uploader | `sunnypilot/sunnylink/uploader.py`:39 | VERIFIED |
| `sunnypilot/SConscript` | configuration | sunnypilot extensions | `sunnypilot/SConscript`:1 | VERIFIED |
| `sunnypilot/modeld/SConscript` | configuration | SNPE/ONNX/thneed model daemon variant | `sunnypilot/modeld/SConscript`:1 | VERIFIED |
| `sunnypilot/modeld_v2/SConscript` | configuration | Tinygrad/ONNX model daemon variant | `sunnypilot/modeld_v2/SConscript`:1 | VERIFIED |

## Runtime And Interface Evidence


### Managed Processes

| Process | Type | Target | Condition | Evidence |
|---|---|---|---|---|
| `models_manager` | PythonProcess | `sunnypilot.models.manager` | `only_offroad, enabled=not PC)` | `system/manager/process_config.py:153` |
| `modeld_snpe` | NativeProcess | `sunnypilot/modeld` | `and_(only_onroad, is_snpe_model), enabled=not PC)` | `system/manager/process_config.py:154` |
| `modeld_tinygrad` | NativeProcess | `sunnypilot/modeld_v2` | `and_(only_onroad, is_tinygrad_model), enabled=not PC)` | `system/manager/process_config.py:155` |
| `backup_manager` | PythonProcess | `sunnypilot.sunnylink.backups.manager` | `and_(only_offroad, sunnylink_ready_shim), enabled=not PC)` | `system/manager/process_config.py:158` |
| `sunnylink_uploader` | PythonProcess | `sunnypilot.sunnylink.uploader` | `use_sunnylink_uploader_shim, enabled=not PC)]` | `system/manager/process_config.py:165` |

### Interface Counts

| Interface kind | Count | Notes |
|---|---:|---|
| publishers | 16 | Full records in `AI/Omniscient/generated/*-index.json`. |
| subscribers | 9 | Full records in `AI/Omniscient/generated/*-index.json`. |
| params | 54 | Full records in `AI/Omniscient/generated/*-index.json`. |
| env | 24 | Full records in `AI/Omniscient/generated/*-index.json`. |
| imports | 392 | Full records in `AI/Omniscient/generated/*-index.json`. |
| includes | 143 | Full records in `AI/Omniscient/generated/*-index.json`. |
| cython | 13 | Full records in `AI/Omniscient/generated/*-index.json`. |
| opencl | 4 | Full records in `AI/Omniscient/generated/*-index.json`. |
| scons | 3 | Full records in `AI/Omniscient/generated/*-index.json`. |
| models | 3 | Full records in `AI/Omniscient/generated/*-index.json`. |
| tests | 20 | Full records in `AI/Omniscient/generated/*-index.json`. |

### Publisher Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `sunnypilot/modeld/modeld.py` | 160 | `modelV2, drivingModelData, cameraOdometry` | VERIFIED |
| `sunnypilot/modeld_v2/dmonitoringmodeld.py` | 160 | `driverStateV2` | VERIFIED |
| `sunnypilot/modeld_v2/modeld.py` | 173 | `modelV2, drivingModelData, cameraOdometry` | VERIFIED |
| `sunnypilot/modeld_v2/tests/test_modeld.py` | 29 | `roadCameraState, wideRoadCameraState, liveCalibration` | VERIFIED |
| `sunnypilot/models/manager.py` | 29 | `modelManagerSP` | VERIFIED |
| `sunnypilot/sunnylink/backups/manager.py` | 37 | `backupManagerSP` | VERIFIED |
| `sunnypilot/modeld/modeld.py` | 280 | `modelV2` | VERIFIED |
| `sunnypilot/modeld/modeld.py` | 281 | `drivingModelData` | VERIFIED |
| `sunnypilot/modeld/modeld.py` | 282 | `cameraOdometry` | VERIFIED |
| `sunnypilot/modeld_v2/dmonitoringmodeld.py` | 128 | `driverStateV2` | VERIFIED |
| `sunnypilot/modeld_v2/modeld.py` | 283 | `modelV2` | VERIFIED |
| `sunnypilot/modeld_v2/modeld.py` | 284 | `drivingModelData` | VERIFIED |

### Subscriber Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `sunnypilot/modeld/modeld.py` | 161 | `deviceState, carState, roadCameraState, liveCalibration, driverMonitoringState, carControl` | VERIFIED |
| `sunnypilot/modeld_v2/dmonitoringmodeld.py` | 159 | `liveCalibration` | VERIFIED |
| `sunnypilot/modeld_v2/modeld.py` | 174 | `deviceState, carState, roadCameraState, liveCalibration, driverMonitoringState, carControl` | VERIFIED |
| `sunnypilot/modeld_v2/tests/test_modeld.py` | 28 | `modelV2, cameraOdometry` | VERIFIED |
| `sunnypilot/modeld_v2/tests/timing/benchmark.py` | 16 | `modelV2` | VERIFIED |
| `sunnypilot/models/tests/model_manager_audit.py` | 11 | `modelManagerSP` | VERIFIED |
| `sunnypilot/sunnylink/athena/sunnylinkd.py` | 39 | `deviceState` | VERIFIED |
| `sunnypilot/sunnylink/registration_manager.py` | 16 | `deviceState` | VERIFIED |
| `sunnypilot/sunnylink/uploader.py` | 262 | `deviceState` | VERIFIED |

### Param Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `sunnypilot/mads/helpers.py` | 22 | `MadsSteeringMode` | VERIFIED |
| `sunnypilot/mads/helpers.py` | 28 | `Mads` | VERIFIED |
| `sunnypilot/mads/helpers.py` | 52 | `Mads` | VERIFIED |
| `sunnypilot/mads/helpers.py` | 57 | `Mads` | VERIFIED |
| `sunnypilot/mads/mads.py` | 43 | `Mads` | VERIFIED |
| `sunnypilot/mads/mads.py` | 44 | `MadsMainCruiseAllowed` | VERIFIED |
| `sunnypilot/mads/mads.py` | 46 | `MadsUnifiedEngagementMode` | VERIFIED |
| `sunnypilot/mads/mads.py` | 49 | `MadsMainCruiseAllowed` | VERIFIED |
| `sunnypilot/mads/mads.py` | 50 | `MadsUnifiedEngagementMode` | VERIFIED |
| `sunnypilot/modeld/modeld.py` | 183 | `CarParams` | VERIFIED |
| `sunnypilot/modeld_v2/modeld.py` | 196 | `CarParams` | VERIFIED |
| `sunnypilot/models/helpers.py` | 32 | `ModelManager_ActiveBundle` | VERIFIED |

### Environment Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `sunnypilot/modeld/fill_model_msg.py` | 8 | `SEND_RAW_PRED` | VERIFIED |
| `sunnypilot/modeld/modeld.py` | 29 | `SEND_RAW_PRED` | VERIFIED |
| `sunnypilot/modeld/runners/__init__.py` | 6 | `USE_THNEED` | VERIFIED |
| `sunnypilot/modeld/runners/__init__.py` | 7 | `USE_SNPE` | VERIFIED |
| `sunnypilot/modeld/runners/onnxmodel.py` | 39 | `OMP_NUM_THREADS` | VERIFIED |
| `sunnypilot/modeld/runners/onnxmodel.py` | 40 | `OMP_WAIT_POLICY` | VERIFIED |
| `sunnypilot/modeld/runners/run_helpers.py` | 20 | `USE_ONNX` | VERIFIED |
| `sunnypilot/modeld/runners/snpemodel_pyx.pyx` | 13 | `ADSP_LIBRARY_PATH` | VERIFIED |
| `sunnypilot/modeld/thneed/thneed_pc.cc` | 11 | `THNEED_DEBUG` | VERIFIED |
| `sunnypilot/modeld/thneed/thneed_qcom2.cc` | 218 | `THNEED_DEBUG` | VERIFIED |
| `sunnypilot/modeld_v2/dmonitoringmodeld.py` | 8 | `QCOM` | VERIFIED |
| `sunnypilot/modeld_v2/dmonitoringmodeld.py` | 36 | `SEND_RAW_PRED` | VERIFIED |

## File Inventory

| File | Category | Confidence |
|---|---|---|
| `sunnypilot/SConscript` | configuration | VERIFIED |
| `sunnypilot/__init__.py` | source | VERIFIED |
| `sunnypilot/mads/helpers.py` | source | VERIFIED |
| `sunnypilot/mads/mads.py` | source | VERIFIED |
| `sunnypilot/mads/state.py` | source | VERIFIED |
| `sunnypilot/mads/tests/test_mads_state_machine.py` | test | VERIFIED |
| `sunnypilot/modeld/.gitignore` | configuration | VERIFIED |
| `sunnypilot/modeld/SConscript` | configuration | VERIFIED |
| `sunnypilot/modeld/__init__.py` | source | VERIFIED |
| `sunnypilot/modeld/constants.py` | source | VERIFIED |
| `sunnypilot/modeld/fill_model_msg.py` | source | VERIFIED |
| `sunnypilot/modeld/get_model_metadata.py` | source | VERIFIED |
| `sunnypilot/modeld/modeld` | source | VERIFIED |
| `sunnypilot/modeld/modeld.py` | source | VERIFIED |
| `sunnypilot/modeld/models/__init__.py` | source | VERIFIED |
| `sunnypilot/modeld/models/commonmodel.cc` | source | VERIFIED |
| `sunnypilot/modeld/models/commonmodel.h` | source | VERIFIED |
| `sunnypilot/modeld/models/commonmodel.pxd` | source | VERIFIED |
| `sunnypilot/modeld/models/commonmodel_pyx.pxd` | source | VERIFIED |
| `sunnypilot/modeld/models/commonmodel_pyx.pyx` | source | VERIFIED |
| `sunnypilot/modeld/models/supercombo.onnx` | binary or Git LFS pointer | VERIFIED |
| `sunnypilot/modeld/parse_model_outputs.py` | source | VERIFIED |
| `sunnypilot/modeld/runners/__init__.py` | source | VERIFIED |
| `sunnypilot/modeld/runners/onnxmodel.py` | source | VERIFIED |
| `sunnypilot/modeld/runners/run.h` | source | VERIFIED |
| `sunnypilot/modeld/runners/run_helpers.py` | source | VERIFIED |
| `sunnypilot/modeld/runners/runmodel.h` | source | VERIFIED |
| `sunnypilot/modeld/runners/runmodel.pxd` | source | VERIFIED |
| `sunnypilot/modeld/runners/runmodel_pyx.pxd` | source | VERIFIED |
| `sunnypilot/modeld/runners/runmodel_pyx.pyx` | source | VERIFIED |
| `sunnypilot/modeld/runners/snpemodel.cc` | source | VERIFIED |
| `sunnypilot/modeld/runners/snpemodel.h` | source | VERIFIED |
| `sunnypilot/modeld/runners/snpemodel.pxd` | source | VERIFIED |
| `sunnypilot/modeld/runners/snpemodel_pyx.pyx` | source | VERIFIED |
| `sunnypilot/modeld/runners/thneedmodel.cc` | source | VERIFIED |
| `sunnypilot/modeld/runners/thneedmodel.h` | source | VERIFIED |
| `sunnypilot/modeld/runners/thneedmodel.pxd` | source | VERIFIED |
| `sunnypilot/modeld/runners/thneedmodel_pyx.pyx` | source | VERIFIED |
| `sunnypilot/modeld/thneed/README` | documentation | VERIFIED |
| `sunnypilot/modeld/thneed/__init__.py` | source | VERIFIED |
| `sunnypilot/modeld/thneed/clutil_legacy.cc` | source | VERIFIED |
| `sunnypilot/modeld/thneed/clutil_legacy.h` | source | VERIFIED |
| `sunnypilot/modeld/thneed/serialize.cc` | source | VERIFIED |
| `sunnypilot/modeld/thneed/thneed.h` | source | VERIFIED |
| `sunnypilot/modeld/thneed/thneed_common.cc` | source | VERIFIED |
| `sunnypilot/modeld/thneed/thneed_pc.cc` | source | VERIFIED |
| `sunnypilot/modeld/thneed/thneed_qcom2.cc` | source | VERIFIED |
| `sunnypilot/modeld/transforms/loadyuv.cc` | source | VERIFIED |
| `sunnypilot/modeld/transforms/loadyuv.cl` | unknown | VERIFIED |
| `sunnypilot/modeld/transforms/loadyuv.h` | source | VERIFIED |
| `sunnypilot/modeld/transforms/transform.cc` | source | VERIFIED |
| `sunnypilot/modeld/transforms/transform.cl` | unknown | VERIFIED |
| `sunnypilot/modeld/transforms/transform.h` | source | VERIFIED |
| `sunnypilot/modeld_v2/.gitignore` | configuration | VERIFIED |
| `sunnypilot/modeld_v2/SConscript` | configuration | VERIFIED |
| `sunnypilot/modeld_v2/__init__.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/constants.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/dmonitoringmodeld` | source | VERIFIED |
| `sunnypilot/modeld_v2/dmonitoringmodeld.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/fill_model_msg.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/get_model_metadata.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/meta_20hz.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/meta_helper.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/model_runner.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/modeld` | source | VERIFIED |
| `sunnypilot/modeld_v2/modeld.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/models/README.md` | documentation | VERIFIED |
| `sunnypilot/modeld_v2/models/__init__.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/models/commonmodel.cc` | source | VERIFIED |
| `sunnypilot/modeld_v2/models/commonmodel.h` | source | VERIFIED |
| `sunnypilot/modeld_v2/models/commonmodel.pxd` | source | VERIFIED |
| `sunnypilot/modeld_v2/models/commonmodel_pyx.pxd` | source | VERIFIED |
| `sunnypilot/modeld_v2/models/commonmodel_pyx.pyx` | source | VERIFIED |
| `sunnypilot/modeld_v2/models/dmonitoring_model.current` | unknown | VERIFIED |
| `sunnypilot/modeld_v2/models/dmonitoring_model.onnx` | binary or Git LFS pointer | VERIFIED |
| `sunnypilot/modeld_v2/models/supercombo.onnx` | binary or Git LFS pointer | VERIFIED |
| `sunnypilot/modeld_v2/parse_model_outputs.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/runners/ort_helpers.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/runners/tinygrad_helpers.py` | source | VERIFIED |
| `sunnypilot/modeld_v2/tests/__init__.py` | test | VERIFIED |
| `sunnypilot/modeld_v2/tests/dmon_lag/repro.cc` | test | VERIFIED |
| `sunnypilot/modeld_v2/tests/test_modeld.py` | test | VERIFIED |
| `sunnypilot/modeld_v2/tests/tf_test/build.sh` | test | VERIFIED |
| `sunnypilot/modeld_v2/tests/tf_test/main.cc` | test | VERIFIED |
| `sunnypilot/modeld_v2/tests/tf_test/pb_loader.py` | test | VERIFIED |
| `sunnypilot/modeld_v2/tests/timing/benchmark.py` | test | VERIFIED |
| `sunnypilot/modeld_v2/transforms/loadyuv.cc` | source | VERIFIED |
| `sunnypilot/modeld_v2/transforms/loadyuv.cl` | unknown | VERIFIED |
| `sunnypilot/modeld_v2/transforms/loadyuv.h` | source | VERIFIED |
| `sunnypilot/modeld_v2/transforms/transform.cc` | source | VERIFIED |
| `sunnypilot/modeld_v2/transforms/transform.cl` | unknown | VERIFIED |
| `sunnypilot/modeld_v2/transforms/transform.h` | source | VERIFIED |
| `sunnypilot/models/__init__.py` | source | VERIFIED |
| `sunnypilot/models/default_model.py` | source | VERIFIED |
| `sunnypilot/models/fetcher.py` | source | VERIFIED |
| `sunnypilot/models/helpers.py` | source | VERIFIED |
| `sunnypilot/models/manager.py` | source | VERIFIED |
| `sunnypilot/models/tests/__init__.py` | test | VERIFIED |
| `sunnypilot/models/tests/model_hash` | test | VERIFIED |
| `sunnypilot/models/tests/model_manager_audit.py` | test | VERIFIED |
| `sunnypilot/models/tests/test_default_model.py` | test | VERIFIED |
| `sunnypilot/neural_network_data` | source | VERIFIED |
| `sunnypilot/selfdrive/__init__.py` | source | VERIFIED |
| `sunnypilot/selfdrive/assets/offroad/icon_firehose.svg` | unknown | VERIFIED |
| `sunnypilot/selfdrive/assets/offroad/icon_home.svg` | unknown | VERIFIED |
| `sunnypilot/selfdrive/assets/offroad/icon_lateral.png` | binary or Git LFS pointer | VERIFIED |
| `sunnypilot/selfdrive/assets/offroad/icon_software.png` | binary or Git LFS pointer | VERIFIED |
| `sunnypilot/selfdrive/assets/offroad/icon_toggle.png` | binary or Git LFS pointer | VERIFIED |
| `sunnypilot/selfdrive/assets/offroad/icon_trips.png` | binary or Git LFS pointer | VERIFIED |
| `sunnypilot/selfdrive/assets/offroad/icon_vehicle.png` | binary or Git LFS pointer | VERIFIED |
| `sunnypilot/selfdrive/car/__init__.py` | source | VERIFIED |
| `sunnypilot/selfdrive/car/car_list.json` | configuration | VERIFIED |
| `sunnypilot/selfdrive/car/car_specific.py` | source | VERIFIED |
| `sunnypilot/selfdrive/car/cruise_helpers.py` | source | VERIFIED |
| `sunnypilot/selfdrive/car/interfaces.py` | source | VERIFIED |
| `sunnypilot/selfdrive/car/tests/__init__.py` | test | VERIFIED |
| `sunnypilot/selfdrive/car/tests/test_cruise_mode.py` | test | VERIFIED |
| `sunnypilot/selfdrive/controls/__init__.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/__init__.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/auto_lane_change.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/dec/__init__.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/dec/constants.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/dec/dec.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/dec/tests/__init__.py` | test | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/dec/tests/pytest_dynamic_controller.py` | test | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/drive_helpers.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/latcontrol_torque_ext.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/latcontrol_torque_ext_base.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/longitudinal_planner.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/nnlc/__init__.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/nnlc/helpers.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/nnlc/model.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/nnlc/nnlc.py` | source | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/nnlc/tests/__init__.py` | test | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/nnlc/tests/test_fingerprint.py` | test | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/nnlc/tests/test_load_model.py` | test | VERIFIED |
| `sunnypilot/selfdrive/controls/lib/tests/test_auto_lane_change.py` | test | VERIFIED |
| `sunnypilot/selfdrive/selfdrived/__init__.py` | source | VERIFIED |
| `sunnypilot/selfdrive/selfdrived/events.py` | source | VERIFIED |
| `sunnypilot/selfdrive/selfdrived/events_base.py` | source | VERIFIED |
| `sunnypilot/sunnylink/__init__.py` | source | VERIFIED |
| `sunnypilot/sunnylink/api.py` | source | VERIFIED |
| `sunnypilot/sunnylink/athena/__init__.py` | source | VERIFIED |
| `sunnypilot/sunnylink/athena/manage_sunnylinkd.py` | source | VERIFIED |
| `sunnypilot/sunnylink/athena/sunnylinkd.py` | source | VERIFIED |
| `sunnypilot/sunnylink/backups/AESCipher.py` | source | VERIFIED |
| `sunnypilot/sunnylink/backups/__init__.py` | source | VERIFIED |
| `sunnypilot/sunnylink/backups/manager.py` | source | VERIFIED |
| `sunnypilot/sunnylink/backups/utils.py` | source | VERIFIED |
| `sunnypilot/sunnylink/registration_manager.py` | source | VERIFIED |
| `sunnypilot/sunnylink/uploader.py` | source | VERIFIED |
| `sunnypilot/sunnylink/utils.py` | source | VERIFIED |

## Unknowns

- UNKNOWN: Runtime execution, platform availability, and hardware-specific behavior are not proven by this file documentation phase.
