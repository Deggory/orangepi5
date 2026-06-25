# system

- VERIFIED analyzed commit: `3ad69b20b2c38172ea24c8388354ee95eca8412a`.
- VERIFIED tracked files in subsystem: `222`.
- VERIFIED category counts: `configuration`=13, `documentation`=1, `generated file`=6, `source`=144, `test`=52, `unknown`=6.
- INFERRED subsystem purpose: system daemons.

## Directory Map

| Directory | Files | Category mix | Purpose | Confidence |
|---|---:|---|---|---|
| `system/__init__.py` | 1 | source:1 | system daemons | INFERRED |
| `system/athena` | 9 | source:4, test:5 | Athena remote/service integration | INFERRED |
| `system/camerad` | 35 | configuration:1, source:24, test:10 | native camera capture and VisionIPC server | INFERRED |
| `system/hardware` | 36 | configuration:3, source:23, test:8, unknown:2 | hardware abstraction and hardwared | INFERRED |
| `system/logcatd` | 3 | configuration:2, source:1 | system daemons | INFERRED |
| `system/loggerd` | 34 | configuration:2, source:23, test:9 | logging, encoding, upload/deletion support | INFERRED |
| `system/logmessaged.py` | 1 | source:1 | system daemons | INFERRED |
| `system/manager` | 9 | source:7, test:2 | process lifecycle manager | INFERRED |
| `system/micd.py` | 1 | source:1 | system daemons | INFERRED |
| `system/proclogd` | 6 | configuration:1, source:3, test:2 | system daemons | INFERRED |
| `system/qcomgpsd` | 5 | source:4, test:1 | Qualcomm GNSS | INFERRED |
| `system/sensord` | 27 | configuration:2, source:22, test:3 | sensor daemons | INFERRED |
| `system/sentry.py` | 1 | source:1 | system daemons | INFERRED |
| `system/statsd.py` | 1 | source:1 | system daemons | INFERRED |
| `system/tests` | 2 | test:2 | system daemons | INFERRED |
| `system/timed.py` | 1 | source:1 | system daemons | INFERRED |
| `system/tombstoned.py` | 1 | source:1 | system daemons | INFERRED |
| `system/ubloxd` | 21 | configuration:2, generated file:6, source:4, test:5, unknown:4 | u-blox GNSS | INFERRED |
| `system/ui` | 12 | documentation:1, source:11 | system daemons | INFERRED |
| `system/updated` | 8 | source:5, test:3 | update daemon | INFERRED |
| `system/version.py` | 1 | source:1 | system daemons | INFERRED |
| `system/webrtc` | 7 | source:5, test:2 | WebRTC service | INFERRED |

## Important Files

| File | Category | Role | Evidence | Confidence |
|---|---|---|---|---|
| `system/manager/manager.py` | source | process lifecycle manager | `system/manager/manager.py`:23 | VERIFIED |
| `system/manager/process_config.py` | source | process lifecycle manager | `system/manager/process_config.py`:15 | VERIFIED |
| `system/manager/process.py` | source | process lifecycle manager | `system/manager/process.py`:25 | VERIFIED |
| `system/camerad/main.cc` | source | native camera capture and VisionIPC server | `system/camerad/main.cc`:1 | VERIFIED |
| `system/camerad/cameras/camera_common.cc` | source | native camera capture and VisionIPC server | `system/camerad/cameras/camera_common.cc`:1 | VERIFIED |
| `system/camerad/cameras/camera_qcom2.cc` | source | native camera capture and VisionIPC server | `system/camerad/cameras/camera_qcom2.cc`:1 | VERIFIED |
| `system/loggerd/loggerd.cc` | source | logging, encoding, upload/deletion support | `system/loggerd/loggerd.cc`:1 | VERIFIED |
| `system/loggerd/encoderd.cc` | source | logging, encoding, upload/deletion support | `system/loggerd/encoderd.cc`:1 | VERIFIED |
| `system/hardware/hardwared.py` | source | hardware abstraction and hardwared | `system/hardware/hardwared.py`:58 | VERIFIED |
| `system/updated/updated.py` | source | update daemon | `system/updated/updated.py`:37 | VERIFIED |
| `system/camerad/SConscript` | configuration | native camera capture and VisionIPC server | `system/camerad/SConscript`:1 | VERIFIED |
| `system/logcatd/SConscript` | configuration | system daemons | `system/logcatd/SConscript`:1 | VERIFIED |
| `system/loggerd/SConscript` | configuration | logging, encoding, upload/deletion support | `system/loggerd/SConscript`:1 | VERIFIED |
| `system/proclogd/SConscript` | configuration | system daemons | `system/proclogd/SConscript`:1 | VERIFIED |
| `system/sensord/SConscript` | configuration | sensor daemons | `system/sensord/SConscript`:1 | VERIFIED |
| `system/ubloxd/SConscript` | configuration | u-blox GNSS | `system/ubloxd/SConscript`:1 | VERIFIED |

## Runtime And Interface Evidence


### Managed Processes

| Process | Type | Target | Condition | Evidence |
|---|---|---|---|---|
| `manage_athenad` | DaemonProcess | `system.athena.manage_athenad` | `` | `system/manager/process_config.py:95` |
| `loggerd` | NativeProcess | `system/loggerd` | `logging)` | `system/manager/process_config.py:97` |
| `encoderd` | NativeProcess | `system/loggerd` | `only_onroad, enabled=not PC)` | `system/manager/process_config.py:98` |
| `stream_encoderd` | NativeProcess | `system/loggerd` | `notcar)` | `system/manager/process_config.py:99` |
| `logmessaged` | PythonProcess | `system.logmessaged` | `always_run)` | `system/manager/process_config.py:100` |
| `camerad` | NativeProcess | `system/camerad` | `driverview, enabled=not WEBCAM)` | `system/manager/process_config.py:102` |
| `logcatd` | NativeProcess | `system/logcatd` | `only_onroad)` | `system/manager/process_config.py:104` |
| `proclogd` | NativeProcess | `system/proclogd` | `only_onroad)` | `system/manager/process_config.py:105` |
| `micd` | PythonProcess | `system.micd` | `iscar, enabled=not PC)` | `system/manager/process_config.py:106` |
| `timed` | PythonProcess | `system.timed` | `always_run, enabled=not PC)` | `system/manager/process_config.py:107` |
| `sensord` | NativeProcess | `system/sensord` | `only_onroad, enabled=not PC)` | `system/manager/process_config.py:112` |
| `deleter` | PythonProcess | `system.loggerd.deleter` | `always_run)` | `system/manager/process_config.py:123` |
| `qcomgpsd` | PythonProcess | `system.qcomgpsd.qcomgpsd` | `qcomgps, enabled=TICI)` | `system/manager/process_config.py:125` |
| `ubloxd` | NativeProcess | `system/ubloxd` | `ublox, enabled=TICI)` | `system/manager/process_config.py:128` |
| `pigeond` | PythonProcess | `system.ubloxd.pigeond` | `ublox, enabled=TICI)` | `system/manager/process_config.py:129` |
| `hardwared` | PythonProcess | `system.hardware.hardwared` | `always_run)` | `system/manager/process_config.py:133` |
| `tombstoned` | PythonProcess | `system.tombstoned` | `always_run, enabled=not PC)` | `system/manager/process_config.py:134` |
| `updated` | PythonProcess | `system.updated.updated` | `only_offroad, enabled=not PC)` | `system/manager/process_config.py:135` |
| `uploader` | PythonProcess | `system.loggerd.uploader` | `always_run, enabled=not PC)` | `system/manager/process_config.py:136` |
| `statsd` | PythonProcess | `system.statsd` | `always_run)` | `system/manager/process_config.py:137` |
| `webrtcd` | PythonProcess | `system.webrtc.webrtcd` | `notcar)` | `system/manager/process_config.py:141` |
| `github_runner_start` | NativeProcess | `system/manager` | `and_(only_offroad, use_github_runner), enabled=not PC, sigkill=False)]` | `system/manager/process_config.py:162` |

### Interface Counts

| Interface kind | Count | Notes |
|---|---:|---|
| publishers | 23 | Full records in `AI/Omniscient/generated/*-index.json`. |
| subscribers | 14 | Full records in `AI/Omniscient/generated/*-index.json`. |
| params | 132 | Full records in `AI/Omniscient/generated/*-index.json`. |
| env | 67 | Full records in `AI/Omniscient/generated/*-index.json`. |
| imports | 770 | Full records in `AI/Omniscient/generated/*-index.json`. |
| includes | 424 | Full records in `AI/Omniscient/generated/*-index.json`. |
| cython | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| opencl | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| scons | 6 | Full records in `AI/Omniscient/generated/*-index.json`. |
| models | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| tests | 52 | Full records in `AI/Omniscient/generated/*-index.json`. |

### Publisher Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `system/athena/tests/test_athenad.py` | 119 | `deviceState` | VERIFIED |
| `system/hardware/hardwared.py` | 67 | `touch` | VERIFIED |
| `system/hardware/hardwared.py` | 166 | `deviceState` | VERIFIED |
| `system/loggerd/tests/test_loggerd.py` | 150 | `roadCameraState, driverCameraState, wideRoadCameraState` | VERIFIED |
| `system/logmessaged.py` | 21 | `logMessage` | VERIFIED |
| `system/logmessaged.py` | 22 | `errorLogMessage` | VERIFIED |
| `system/manager/manager.py` | 144 | `managerState` | VERIFIED |
| `system/micd.py` | 47 | `microphone` | VERIFIED |
| `system/qcomgpsd/qcomgpsd.py` | 265 | `qcomGnss, gpsLocation` | VERIFIED |
| `system/timed.py` | 39 | `clocks` | VERIFIED |
| `system/ubloxd/pigeond.py` | 267 | `ubloxRaw` | VERIFIED |
| `system/athena/tests/test_athenad.py` | 123 | `deviceState` | VERIFIED |

### Subscriber Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `system/athena/athenad.py` | 231 | `deviceState` | VERIFIED |
| `system/hardware/hardwared.py` | 167 | `peripheralState, gpsLocationExternal, selfdriveState, pandaStates` | VERIFIED |
| `system/loggerd/uploader.py` | 247 | `deviceState` | VERIFIED |
| `system/manager/manager.py` | 143 | `deviceState, carParams` | VERIFIED |
| `system/qcomgpsd/tests/test_qcomgpsd.py` | 31 | `qcomGnss, gpsLocation, gnssMeasurements` | VERIFIED |
| `system/sensord/tests/ttff_test.py` | 20 | `ubloxGnss` | VERIFIED |
| `system/statsd.py` | 103 | `deviceState` | VERIFIED |
| `system/tests/test_logmessaged.py` | 18 | `logMessage` | VERIFIED |
| `system/tests/test_logmessaged.py` | 19 | `logMessage` | VERIFIED |
| `system/timed.py` | 40 | `gps_location_service` | VERIFIED |
| `system/ubloxd/tests/print_gps_stats.py` | 6 | `ubloxGnss, gpsLocationExternal` | VERIFIED |
| `system/ubloxd/tests/test_pigeond.py` | 21 | `ubloxRaw` | VERIFIED |

### Param Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `system/athena/athenad.py` | 123 | `AthenadUploadQueue` | VERIFIED |
| `system/athena/athenad.py` | 456 | `AthenadRecentlyViewedRoutes` | VERIFIED |
| `system/athena/athenad.py` | 463 | `AthenadRecentlyViewedRoutes` | VERIFIED |
| `system/athena/athenad.py` | 478 | `DongleId` | VERIFIED |
| `system/athena/athenad.py` | 519 | `GithubSshKeys` | VERIFIED |
| `system/athena/athenad.py` | 524 | `GithubUsername` | VERIFIED |
| `system/athena/athenad.py` | 824 | `IsOnroad` | VERIFIED |
| `system/athena/athenad.py` | 853 | `DongleId` | VERIFIED |
| `system/athena/athenad.py` | 885 | `LastAthenaPingTime` | VERIFIED |
| `system/athena/athenad.py` | 890 | `LastAthenaPingTime` | VERIFIED |
| `system/athena/registration.py` | 20 | `DongleId` | VERIFIED |
| `system/athena/registration.py` | 36 | `DongleId` | VERIFIED |

### Environment Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `system/athena/athenad.py` | 44 | `ATHENA_HOST` | VERIFIED |
| `system/athena/athenad.py` | 45 | `HANDLER_THREADS` | VERIFIED |
| `system/camerad/cameras/camera_qcom2.cc` | 32 | `DEBUG_FRAMES` | VERIFIED |
| `system/camerad/cameras/camera_qcom2.cc` | 33 | `LOG_RAW_FRAMES` | VERIFIED |
| `system/camerad/cameras/camera_qcom2.cc` | 34 | `CTRL_EXP_FROM_PARAMS` | VERIFIED |
| `system/camerad/cameras/hw.h` | 38 | `DISABLE_WIDE_ROAD` | VERIFIED |
| `system/camerad/cameras/hw.h` | 50 | `DISABLE_ROAD` | VERIFIED |
| `system/camerad/cameras/hw.h` | 62 | `DISABLE_DRIVER` | VERIFIED |
| `system/camerad/cameras/spectra.h` | 208 | `SPECTRA_ERROR_PROB` | VERIFIED |
| `system/camerad/cameras/spectra.h` | 209 | `SPECTRA_ERROR_DT` | VERIFIED |
| `system/camerad/test/test_camerad.py` | 90 | `SPECTRA_ERROR_PROB` | VERIFIED |
| `system/hardware/hw.h` | 18 | `OPENPILOT_PREFIX` | VERIFIED |

## File Inventory

| File | Category | Confidence |
|---|---|---|
| `system/__init__.py` | source | VERIFIED |
| `system/athena/__init__.py` | source | VERIFIED |
| `system/athena/athenad.py` | source | VERIFIED |
| `system/athena/manage_athenad.py` | source | VERIFIED |
| `system/athena/registration.py` | source | VERIFIED |
| `system/athena/tests/__init__.py` | test | VERIFIED |
| `system/athena/tests/helpers.py` | test | VERIFIED |
| `system/athena/tests/test_athenad.py` | test | VERIFIED |
| `system/athena/tests/test_athenad_ping.py` | test | VERIFIED |
| `system/athena/tests/test_registration.py` | test | VERIFIED |
| `system/camerad/SConscript` | configuration | VERIFIED |
| `system/camerad/__init__.py` | source | VERIFIED |
| `system/camerad/cameras/bps_blobs.h` | source | VERIFIED |
| `system/camerad/cameras/camera_common.cc` | source | VERIFIED |
| `system/camerad/cameras/camera_common.h` | source | VERIFIED |
| `system/camerad/cameras/camera_qcom2.cc` | source | VERIFIED |
| `system/camerad/cameras/cdm.cc` | source | VERIFIED |
| `system/camerad/cameras/cdm.h` | source | VERIFIED |
| `system/camerad/cameras/hw.h` | source | VERIFIED |
| `system/camerad/cameras/ife.h` | source | VERIFIED |
| `system/camerad/cameras/spectra.cc` | source | VERIFIED |
| `system/camerad/cameras/spectra.h` | source | VERIFIED |
| `system/camerad/main.cc` | source | VERIFIED |
| `system/camerad/sensors/ar0231.cc` | source | VERIFIED |
| `system/camerad/sensors/ar0231_cl.h` | source | VERIFIED |
| `system/camerad/sensors/ar0231_registers.h` | source | VERIFIED |
| `system/camerad/sensors/os04c10.cc` | source | VERIFIED |
| `system/camerad/sensors/os04c10_cl.h` | source | VERIFIED |
| `system/camerad/sensors/os04c10_registers.h` | source | VERIFIED |
| `system/camerad/sensors/ox03c10.cc` | source | VERIFIED |
| `system/camerad/sensors/ox03c10_cl.h` | source | VERIFIED |
| `system/camerad/sensors/ox03c10_registers.h` | source | VERIFIED |
| `system/camerad/sensors/sensor.h` | source | VERIFIED |
| `system/camerad/snapshot/__init__.py` | source | VERIFIED |
| `system/camerad/snapshot/snapshot.py` | source | VERIFIED |
| `system/camerad/test/.gitignore` | test | VERIFIED |
| `system/camerad/test/check_skips.py` | test | VERIFIED |
| `system/camerad/test/debug.sh` | test | VERIFIED |
| `system/camerad/test/get_thumbnails_for_segment.py` | test | VERIFIED |
| `system/camerad/test/icp_debug.sh` | test | VERIFIED |
| `system/camerad/test/intercept.sh` | test | VERIFIED |
| `system/camerad/test/stress_restart.sh` | test | VERIFIED |
| `system/camerad/test/test_ae_gray.cc` | test | VERIFIED |
| `system/camerad/test/test_camerad.py` | test | VERIFIED |
| `system/camerad/test/test_exposure.py` | test | VERIFIED |
| `system/hardware/.gitignore` | configuration | VERIFIED |
| `system/hardware/__init__.py` | source | VERIFIED |
| `system/hardware/base.h` | source | VERIFIED |
| `system/hardware/base.py` | source | VERIFIED |
| `system/hardware/fan_controller.py` | source | VERIFIED |
| `system/hardware/hardwared.py` | source | VERIFIED |
| `system/hardware/hw.h` | source | VERIFIED |
| `system/hardware/hw.py` | source | VERIFIED |
| `system/hardware/pc/__init__.py` | source | VERIFIED |
| `system/hardware/pc/hardware.h` | source | VERIFIED |
| `system/hardware/pc/hardware.py` | source | VERIFIED |
| `system/hardware/power_monitoring.py` | source | VERIFIED |
| `system/hardware/tests/__init__.py` | test | VERIFIED |
| `system/hardware/tests/test_fan_controller.py` | test | VERIFIED |
| `system/hardware/tests/test_power_monitoring.py` | test | VERIFIED |
| `system/hardware/tici/__init__.py` | source | VERIFIED |
| `system/hardware/tici/agnos.json` | configuration | VERIFIED |
| `system/hardware/tici/agnos.py` | source | VERIFIED |
| `system/hardware/tici/all-partitions.json` | configuration | VERIFIED |
| `system/hardware/tici/amplifier.py` | source | VERIFIED |
| `system/hardware/tici/esim.nmconnection` | unknown | VERIFIED |
| `system/hardware/tici/esim.py` | source | VERIFIED |
| `system/hardware/tici/hardware.h` | source | VERIFIED |
| `system/hardware/tici/hardware.py` | source | VERIFIED |
| `system/hardware/tici/id_rsa` | unknown | VERIFIED |
| `system/hardware/tici/iwlist.py` | source | VERIFIED |
| `system/hardware/tici/pins.py` | source | VERIFIED |
| `system/hardware/tici/power_monitor.py` | source | VERIFIED |
| `system/hardware/tici/precise_power_measure.py` | source | VERIFIED |
| `system/hardware/tici/restart_modem.sh` | source | VERIFIED |
| `system/hardware/tici/tests/__init__.py` | test | VERIFIED |
| `system/hardware/tici/tests/compare_casync_manifest.py` | test | VERIFIED |
| `system/hardware/tici/tests/test_agnos_updater.py` | test | VERIFIED |
| `system/hardware/tici/tests/test_amplifier.py` | test | VERIFIED |
| `system/hardware/tici/tests/test_power_draw.py` | test | VERIFIED |
| `system/hardware/tici/updater` | source | VERIFIED |
| `system/logcatd/.gitignore` | configuration | VERIFIED |
| `system/logcatd/SConscript` | configuration | VERIFIED |
| `system/logcatd/logcatd_systemd.cc` | source | VERIFIED |
| `system/loggerd/.gitignore` | configuration | VERIFIED |
| `system/loggerd/SConscript` | configuration | VERIFIED |
| `system/loggerd/__init__.py` | source | VERIFIED |
| `system/loggerd/bootlog.cc` | source | VERIFIED |
| `system/loggerd/config.py` | source | VERIFIED |
| `system/loggerd/deleter.py` | source | VERIFIED |
| `system/loggerd/encoder/encoder.cc` | source | VERIFIED |
| `system/loggerd/encoder/encoder.h` | source | VERIFIED |
| `system/loggerd/encoder/ffmpeg_encoder.cc` | source | VERIFIED |
| `system/loggerd/encoder/ffmpeg_encoder.h` | source | VERIFIED |
| `system/loggerd/encoder/jpeg_encoder.cc` | source | VERIFIED |
| `system/loggerd/encoder/jpeg_encoder.h` | source | VERIFIED |
| `system/loggerd/encoder/v4l_encoder.cc` | source | VERIFIED |
| `system/loggerd/encoder/v4l_encoder.h` | source | VERIFIED |
| `system/loggerd/encoderd.cc` | source | VERIFIED |
| `system/loggerd/logger.cc` | source | VERIFIED |
| `system/loggerd/logger.h` | source | VERIFIED |
| `system/loggerd/loggerd.cc` | source | VERIFIED |
| `system/loggerd/loggerd.h` | source | VERIFIED |
| `system/loggerd/tests/__init__.py` | test | VERIFIED |
| `system/loggerd/tests/loggerd_tests_common.py` | test | VERIFIED |
| `system/loggerd/tests/test_deleter.py` | test | VERIFIED |
| `system/loggerd/tests/test_encoder.py` | test | VERIFIED |
| `system/loggerd/tests/test_logger.cc` | test | VERIFIED |
| `system/loggerd/tests/test_loggerd.py` | test | VERIFIED |
| `system/loggerd/tests/test_runner.cc` | test | VERIFIED |
| `system/loggerd/tests/test_uploader.py` | test | VERIFIED |
| `system/loggerd/tests/test_zstd_writer.cc` | test | VERIFIED |
| `system/loggerd/uploader.py` | source | VERIFIED |
| `system/loggerd/video_writer.cc` | source | VERIFIED |
| `system/loggerd/video_writer.h` | source | VERIFIED |
| `system/loggerd/xattr_cache.py` | source | VERIFIED |
| `system/loggerd/zstd_writer.cc` | source | VERIFIED |
| `system/loggerd/zstd_writer.h` | source | VERIFIED |
| `system/logmessaged.py` | source | VERIFIED |
| `system/manager/__init__.py` | source | VERIFIED |
| `system/manager/build.py` | source | VERIFIED |
| `system/manager/github_runner.sh` | source | VERIFIED |
| `system/manager/helpers.py` | source | VERIFIED |
| `system/manager/manager.py` | source | VERIFIED |
| `system/manager/process.py` | source | VERIFIED |
| `system/manager/process_config.py` | source | VERIFIED |
| `system/manager/test/__init__.py` | test | VERIFIED |
| `system/manager/test/test_manager.py` | test | VERIFIED |
| `system/micd.py` | source | VERIFIED |
| `system/proclogd/SConscript` | configuration | VERIFIED |
| `system/proclogd/main.cc` | source | VERIFIED |
| `system/proclogd/proclog.cc` | source | VERIFIED |
| `system/proclogd/proclog.h` | source | VERIFIED |
| `system/proclogd/tests/.gitignore` | test | VERIFIED |
| `system/proclogd/tests/test_proclog.cc` | test | VERIFIED |
| `system/qcomgpsd/modemdiag.py` | source | VERIFIED |
| `system/qcomgpsd/nmeaport.py` | source | VERIFIED |
| `system/qcomgpsd/qcomgpsd.py` | source | VERIFIED |
| `system/qcomgpsd/structs.py` | source | VERIFIED |
| `system/qcomgpsd/tests/test_qcomgpsd.py` | test | VERIFIED |
| `system/sensord/.gitignore` | configuration | VERIFIED |
| `system/sensord/SConscript` | configuration | VERIFIED |
| `system/sensord/__init__.py` | source | VERIFIED |
| `system/sensord/sensors/bmx055_accel.cc` | source | VERIFIED |
| `system/sensord/sensors/bmx055_accel.h` | source | VERIFIED |
| `system/sensord/sensors/bmx055_gyro.cc` | source | VERIFIED |
| `system/sensord/sensors/bmx055_gyro.h` | source | VERIFIED |
| `system/sensord/sensors/bmx055_magn.cc` | source | VERIFIED |
| `system/sensord/sensors/bmx055_magn.h` | source | VERIFIED |
| `system/sensord/sensors/bmx055_temp.cc` | source | VERIFIED |
| `system/sensord/sensors/bmx055_temp.h` | source | VERIFIED |
| `system/sensord/sensors/constants.h` | source | VERIFIED |
| `system/sensord/sensors/i2c_sensor.cc` | source | VERIFIED |
| `system/sensord/sensors/i2c_sensor.h` | source | VERIFIED |
| `system/sensord/sensors/lsm6ds3_accel.cc` | source | VERIFIED |
| `system/sensord/sensors/lsm6ds3_accel.h` | source | VERIFIED |
| `system/sensord/sensors/lsm6ds3_gyro.cc` | source | VERIFIED |
| `system/sensord/sensors/lsm6ds3_gyro.h` | source | VERIFIED |
| `system/sensord/sensors/lsm6ds3_temp.cc` | source | VERIFIED |
| `system/sensord/sensors/lsm6ds3_temp.h` | source | VERIFIED |
| `system/sensord/sensors/mmc5603nj_magn.cc` | source | VERIFIED |
| `system/sensord/sensors/mmc5603nj_magn.h` | source | VERIFIED |
| `system/sensord/sensors/sensor.h` | source | VERIFIED |
| `system/sensord/sensors_qcom2.cc` | source | VERIFIED |
| `system/sensord/tests/__init__.py` | test | VERIFIED |
| `system/sensord/tests/test_sensord.py` | test | VERIFIED |
| `system/sensord/tests/ttff_test.py` | test | VERIFIED |
| `system/sentry.py` | source | VERIFIED |
| `system/statsd.py` | source | VERIFIED |
| `system/tests/__init__.py` | test | VERIFIED |
| `system/tests/test_logmessaged.py` | test | VERIFIED |
| `system/timed.py` | source | VERIFIED |
| `system/tombstoned.py` | source | VERIFIED |
| `system/ubloxd/.gitignore` | configuration | VERIFIED |
| `system/ubloxd/SConscript` | configuration | VERIFIED |
| `system/ubloxd/generated/glonass.cpp` | generated file | VERIFIED |
| `system/ubloxd/generated/glonass.h` | generated file | VERIFIED |
| `system/ubloxd/generated/gps.cpp` | generated file | VERIFIED |
| `system/ubloxd/generated/gps.h` | generated file | VERIFIED |
| `system/ubloxd/generated/ubx.cpp` | generated file | VERIFIED |
| `system/ubloxd/generated/ubx.h` | generated file | VERIFIED |
| `system/ubloxd/glonass.ksy` | unknown | VERIFIED |
| `system/ubloxd/glonass_fix.patch` | unknown | VERIFIED |
| `system/ubloxd/gps.ksy` | unknown | VERIFIED |
| `system/ubloxd/pigeond.py` | source | VERIFIED |
| `system/ubloxd/tests/print_gps_stats.py` | test | VERIFIED |
| `system/ubloxd/tests/test_glonass_kaitai.cc` | test | VERIFIED |
| `system/ubloxd/tests/test_glonass_runner.cc` | test | VERIFIED |
| `system/ubloxd/tests/test_pigeond.py` | test | VERIFIED |
| `system/ubloxd/tests/ubloxd.py` | test | VERIFIED |
| `system/ubloxd/ublox_msg.cc` | source | VERIFIED |
| `system/ubloxd/ublox_msg.h` | source | VERIFIED |
| `system/ubloxd/ubloxd.cc` | source | VERIFIED |
| `system/ubloxd/ubx.ksy` | unknown | VERIFIED |
| `system/ui/README.md` | documentation | VERIFIED |
| `system/ui/lib/__init__.py` | source | VERIFIED |
| `system/ui/lib/application.py` | source | VERIFIED |
| `system/ui/lib/button.py` | source | VERIFIED |
| `system/ui/lib/label.py` | source | VERIFIED |
| `system/ui/lib/scroll_panel.py` | source | VERIFIED |
| `system/ui/lib/utils.py` | source | VERIFIED |
| `system/ui/reset.py` | source | VERIFIED |
| `system/ui/spinner.py` | source | VERIFIED |
| `system/ui/text.py` | source | VERIFIED |
| `system/ui/widgets/confirm_dialog.py` | source | VERIFIED |
| `system/ui/widgets/keyboard.py` | source | VERIFIED |
| `system/updated/casync/casync.py` | source | VERIFIED |
| `system/updated/casync/common.py` | source | VERIFIED |
| `system/updated/casync/tar.py` | source | VERIFIED |
| `system/updated/casync/tests/test_casync.py` | test | VERIFIED |
| `system/updated/common.py` | source | VERIFIED |
| `system/updated/tests/test_base.py` | test | VERIFIED |
| `system/updated/tests/test_git.py` | test | VERIFIED |
| `system/updated/updated.py` | source | VERIFIED |
| `system/version.py` | source | VERIFIED |
| `system/webrtc/__init__.py` | source | VERIFIED |
| `system/webrtc/device/audio.py` | source | VERIFIED |
| `system/webrtc/device/video.py` | source | VERIFIED |
| `system/webrtc/schema.py` | source | VERIFIED |
| `system/webrtc/tests/test_stream_session.py` | test | VERIFIED |
| `system/webrtc/tests/test_webrtcd.py` | test | VERIFIED |
| `system/webrtc/webrtcd.py` | source | VERIFIED |

## Unknowns

- UNKNOWN: Runtime execution, platform availability, and hardware-specific behavior are not proven by this file documentation phase.
