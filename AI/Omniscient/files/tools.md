# tools

- VERIFIED analyzed commit: `3ad69b20b2c38172ea24c8388354ee95eca8412a`.
- VERIFIED tracked files in subsystem: `241`.
- VERIFIED category counts: `binary or Git LFS pointer`=4, `configuration`=26, `documentation`=14, `source`=171, `test`=15, `unknown`=11.
- INFERRED subsystem purpose: developer and simulation tools.

## Directory Map

| Directory | Files | Category mix | Purpose | Confidence |
|---|---:|---|---|---|
| `tools/CTF.md` | 1 | documentation:1 | developer and simulation tools | INFERRED |
| `tools/README.md` | 1 | documentation:1 | developer and simulation tools | INFERRED |
| `tools/__init__.py` | 1 | source:1 | developer and simulation tools | INFERRED |
| `tools/adb_shell.sh` | 1 | source:1 | developer and simulation tools | INFERRED |
| `tools/bodyteleop` | 9 | binary or Git LFS pointer:1, configuration:1, source:5, unknown:2 | developer and simulation tools | INFERRED |
| `tools/cabana` | 68 | binary or Git LFS pointer:1, configuration:3, documentation:1, source:61, test:2 | CAN analysis UI | INFERRED |
| `tools/camerastream` | 2 | documentation:1, source:1 | developer and simulation tools | INFERRED |
| `tools/car_porting` | 9 | documentation:1, source:1, test:1, unknown:6 | developer and simulation tools | INFERRED |
| `tools/install_python_dependencies.sh` | 1 | source:1 | developer and simulation tools | INFERRED |
| `tools/install_ubuntu_dependencies.sh` | 1 | source:1 | developer and simulation tools | INFERRED |
| `tools/joystick` | 3 | documentation:1, source:2 | joystick control tools | INFERRED |
| `tools/lib` | 30 | documentation:1, source:23, test:6 | developer and simulation tools | INFERRED |
| `tools/longitudinal_maneuvers` | 4 | configuration:1, documentation:1, source:2 | longitudinal maneuver test process | INFERRED |
| `tools/mac_setup.sh` | 1 | source:1 | developer and simulation tools | INFERRED |
| `tools/op.sh` | 1 | source:1 | developer and simulation tools | INFERRED |
| `tools/plotjuggler` | 19 | binary or Git LFS pointer:2, configuration:14, documentation:1, source:1, test:1 | developer and simulation tools | INFERRED |
| `tools/profiling` | 19 | configuration:4, documentation:1, source:12, unknown:2 | developer and simulation tools | INFERRED |
| `tools/replay` | 35 | configuration:2, documentation:1, source:31, test:1 | route replay and replay VisionIPC server | INFERRED |
| `tools/rerun` | 3 | documentation:1, source:2 | developer and simulation tools | INFERRED |
| `tools/scripts` | 4 | source:4 | developer and simulation tools | INFERRED |
| `tools/setup.sh` | 1 | source:1 | developer and simulation tools | INFERRED |
| `tools/sim` | 22 | configuration:1, documentation:1, source:15, test:4, unknown:1 | simulation bridge and simulated sensors | INFERRED |
| `tools/tuning` | 1 | source:1 | developer and simulation tools | INFERRED |
| `tools/ubuntu_setup.sh` | 1 | source:1 | developer and simulation tools | INFERRED |
| `tools/webcam` | 3 | documentation:1, source:2 | webcam camerad fallback | INFERRED |

## Important Files

| File | Category | Role | Evidence | Confidence |
|---|---|---|---|---|
| `tools/replay/replay.cc` | source | route replay and replay VisionIPC server | `tools/replay/replay.cc`:1 | VERIFIED |
| `tools/replay/camera.cc` | source | route replay and replay VisionIPC server | `tools/replay/camera.cc`:1 | VERIFIED |
| `tools/replay/main.cc` | source | route replay and replay VisionIPC server | `tools/replay/main.cc`:1 | VERIFIED |
| `tools/sim/lib/camerad.py` | source | simulation bridge and simulated sensors | `tools/sim/lib/camerad.py`:12 | VERIFIED |
| `tools/sim/lib/simulated_sensors.py` | source | simulation bridge and simulated sensors | `tools/sim/lib/simulated_sensors.py`:14 | VERIFIED |
| `tools/webcam/camerad.py` | source | webcam camerad fallback | `tools/webcam/camerad.py`:24 | VERIFIED |
| `tools/joystick/joystickd.py` | source | joystick control tools | `tools/joystick/joystickd.py`:16 | VERIFIED |
| `tools/longitudinal_maneuvers/maneuversd.py` | source | longitudinal maneuver test process | `tools/longitudinal_maneuvers/maneuversd.py`:13 | VERIFIED |
| `tools/cabana/SConscript` | configuration | CAN analysis UI | `tools/cabana/SConscript`:1 | VERIFIED |
| `tools/replay/SConscript` | configuration | route replay and replay VisionIPC server | `tools/replay/SConscript`:1 | VERIFIED |

## Runtime And Interface Evidence


### Managed Processes

| Process | Type | Target | Condition | Evidence |
|---|---|---|---|---|
| `webcamerad` | PythonProcess | `tools.webcam.camerad` | `driverview, enabled=WEBCAM)` | `system/manager/process_config.py:103` |
| `joystickd` | PythonProcess | `tools.joystick.joystickd` | `or_(joystick, notcar))` | `system/manager/process_config.py:120` |
| `maneuversd` | PythonProcess | `tools.longitudinal_maneuvers.maneuversd` | `long_maneuver)` | `system/manager/process_config.py:131` |
| `webjoystick` | PythonProcess | `tools.bodyteleop.web` | `notcar)` | `system/manager/process_config.py:142` |
| `joystick` | PythonProcess | `tools.joystick.joystick_control` | `and_(joystick, iscar))` | `system/manager/process_config.py:143` |

### Interface Counts

| Interface kind | Count | Notes |
|---|---:|---|
| publishers | 20 | Full records in `AI/Omniscient/generated/*-index.json`. |
| subscribers | 8 | Full records in `AI/Omniscient/generated/*-index.json`. |
| params | 10 | Full records in `AI/Omniscient/generated/*-index.json`. |
| env | 41 | Full records in `AI/Omniscient/generated/*-index.json`. |
| imports | 469 | Full records in `AI/Omniscient/generated/*-index.json`. |
| includes | 653 | Full records in `AI/Omniscient/generated/*-index.json`. |
| cython | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| opencl | 1 | Full records in `AI/Omniscient/generated/*-index.json`. |
| scons | 2 | Full records in `AI/Omniscient/generated/*-index.json`. |
| models | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| tests | 15 | Full records in `AI/Omniscient/generated/*-index.json`. |

### Publisher Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `tools/joystick/joystick_control.py` | 95 | `testJoystick` | VERIFIED |
| `tools/joystick/joystickd.py` | 23 | `carControl, controlsState` | VERIFIED |
| `tools/longitudinal_maneuvers/maneuversd.py` | 135 | `longitudinalPlan, driverAssistance, alertDebug` | VERIFIED |
| `tools/sim/lib/camerad.py` | 15 | `roadCameraState, wideRoadCameraState` | VERIFIED |
| `tools/sim/lib/simulated_car.py` | 17 | `can, pandaStates` | VERIFIED |
| `tools/sim/lib/simulated_sensors.py` | 18 | `accelerometer, gyroscope, gpsLocationExternal, driverStateV2, driverMonitoringState, peripheralState` | VERIFIED |
| `tools/webcam/camerad.py` | 26 | `` | VERIFIED |
| `tools/joystick/joystick_control.py` | 103 | `testJoystick` | VERIFIED |
| `tools/joystick/joystickd.py` | 29 | `carControl` | VERIFIED |
| `tools/joystick/joystickd.py` | 61 | `controlsState` | VERIFIED |
| `tools/longitudinal_maneuvers/maneuversd.py` | 146 | `alertDebug` | VERIFIED |
| `tools/longitudinal_maneuvers/maneuversd.py` | 149 | `longitudinalPlan` | VERIFIED |

### Subscriber Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `tools/camerastream/compressed_vipc.py` | 114 | `ENCODE_SOCKETS[s` | VERIFIED |
| `tools/joystick/joystickd.py` | 22 | `carState, onroadEvents, liveParameters, selfdriveState, testJoystick` | VERIFIED |
| `tools/longitudinal_maneuvers/maneuversd.py` | 134 | `carState, carControl, controlsState, selfdriveState, modelV2` | VERIFIED |
| `tools/replay/rp_visualization.py` | 20 | `radarState, liveTracks, modelV2` | VERIFIED |
| `tools/sim/lib/simulated_car.py` | 18 | `carControl, controlsState, carParams, selfdriveState` | VERIFIED |
| `tools/sim/tests/test_sim_bridge.py` | 28 | `selfdriveState, onroadEvents, managerState` | VERIFIED |
| `tools/tuning/measure_steering_accuracy.py` | 152 | `carControl` | VERIFIED |
| `tools/tuning/measure_steering_accuracy.py` | 153 | `carState, carControl, carOutput, controlsState, modelV2` | VERIFIED |

### Param Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `tools/joystick/joystickd.py` | 19 | `CarParams` | VERIFIED |
| `tools/lib/auth.py` | 114 | `error_description` | VERIFIED |
| `tools/longitudinal_maneuvers/maneuversd.py` | 132 | `CarParams` | VERIFIED |
| `tools/replay/api.cc` | 80 | `DongleId` | VERIFIED |
| `tools/scripts/setup_ssh_keys.py` | 18 | `SshEnabled` | VERIFIED |
| `tools/scripts/setup_ssh_keys.py` | 19 | `GithubSshKeys` | VERIFIED |
| `tools/scripts/setup_ssh_keys.py` | 20 | `GithubUsername` | VERIFIED |
| `tools/sim/bridge/common.py` | 43 | `ExperimentalLongitudinalEnabled` | VERIFIED |
| `tools/sim/lib/simulated_car.py` | 86 | `ObdMultiplexingEnabled` | VERIFIED |
| `tools/sim/lib/simulated_car.py` | 88 | `ObdMultiplexingChanged` | VERIFIED |

### Environment Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `tools/cabana/streams/replaystream.cc` | 66 | `HOME` | VERIFIED |
| `tools/camerastream/compressed_vipc.py` | 33 | `NV_LOW_LATENCY` | VERIFIED |
| `tools/camerastream/compressed_vipc.py` | 34 | `LD_LIBRARY_PATH` | VERIFIED |
| `tools/camerastream/compressed_vipc.py` | 45 | `ZMQ` | VERIFIED |
| `tools/camerastream/compressed_vipc.py` | 112 | `ZMQ` | VERIFIED |
| `tools/lib/api.py` | 3 | `API_HOST` | VERIFIED |
| `tools/lib/azure_container.py` | 13 | `AZURE_TOKEN` | VERIFIED |
| `tools/lib/cache.py` | 4 | `CACHE_ROOT` | VERIFIED |
| `tools/lib/filereader.py` | 8 | `DATA_ENDPOINT` | VERIFIED |
| `tools/lib/framereader.py` | 170 | `FFMPEG_THREADS` | VERIFIED |
| `tools/lib/framereader.py` | 171 | `FFMPEG_CUDA` | VERIFIED |
| `tools/lib/framereader.py` | 309 | `FFMPEG_THREADS` | VERIFIED |

## File Inventory

| File | Category | Confidence |
|---|---|---|
| `tools/CTF.md` | documentation | VERIFIED |
| `tools/README.md` | documentation | VERIFIED |
| `tools/__init__.py` | source | VERIFIED |
| `tools/adb_shell.sh` | source | VERIFIED |
| `tools/bodyteleop/.gitignore` | configuration | VERIFIED |
| `tools/bodyteleop/static/index.html` | unknown | VERIFIED |
| `tools/bodyteleop/static/js/controls.js` | source | VERIFIED |
| `tools/bodyteleop/static/js/jsmain.js` | source | VERIFIED |
| `tools/bodyteleop/static/js/plots.js` | source | VERIFIED |
| `tools/bodyteleop/static/js/webrtc.js` | source | VERIFIED |
| `tools/bodyteleop/static/main.css` | unknown | VERIFIED |
| `tools/bodyteleop/static/poster.png` | binary or Git LFS pointer | VERIFIED |
| `tools/bodyteleop/web.py` | source | VERIFIED |
| `tools/cabana/.gitignore` | configuration | VERIFIED |
| `tools/cabana/README.md` | documentation | VERIFIED |
| `tools/cabana/SConscript` | configuration | VERIFIED |
| `tools/cabana/assets/.gitignore` | configuration | VERIFIED |
| `tools/cabana/assets/assets.qrc` | source | VERIFIED |
| `tools/cabana/assets/cabana-icon.png` | binary or Git LFS pointer | VERIFIED |
| `tools/cabana/binaryview.cc` | source | VERIFIED |
| `tools/cabana/binaryview.h` | source | VERIFIED |
| `tools/cabana/cabana.cc` | source | VERIFIED |
| `tools/cabana/chart/chart.cc` | source | VERIFIED |
| `tools/cabana/chart/chart.h` | source | VERIFIED |
| `tools/cabana/chart/chartswidget.cc` | source | VERIFIED |
| `tools/cabana/chart/chartswidget.h` | source | VERIFIED |
| `tools/cabana/chart/signalselector.cc` | source | VERIFIED |
| `tools/cabana/chart/signalselector.h` | source | VERIFIED |
| `tools/cabana/chart/sparkline.cc` | source | VERIFIED |
| `tools/cabana/chart/sparkline.h` | source | VERIFIED |
| `tools/cabana/chart/tiplabel.cc` | source | VERIFIED |
| `tools/cabana/chart/tiplabel.h` | source | VERIFIED |
| `tools/cabana/commands.cc` | source | VERIFIED |
| `tools/cabana/commands.h` | source | VERIFIED |
| `tools/cabana/dbc/dbc.cc` | source | VERIFIED |
| `tools/cabana/dbc/dbc.h` | source | VERIFIED |
| `tools/cabana/dbc/dbcfile.cc` | source | VERIFIED |
| `tools/cabana/dbc/dbcfile.h` | source | VERIFIED |
| `tools/cabana/dbc/dbcmanager.cc` | source | VERIFIED |
| `tools/cabana/dbc/dbcmanager.h` | source | VERIFIED |
| `tools/cabana/dbc/generate_dbc_json.py` | source | VERIFIED |
| `tools/cabana/detailwidget.cc` | source | VERIFIED |
| `tools/cabana/detailwidget.h` | source | VERIFIED |
| `tools/cabana/historylog.cc` | source | VERIFIED |
| `tools/cabana/historylog.h` | source | VERIFIED |
| `tools/cabana/mainwin.cc` | source | VERIFIED |
| `tools/cabana/mainwin.h` | source | VERIFIED |
| `tools/cabana/messageswidget.cc` | source | VERIFIED |
| `tools/cabana/messageswidget.h` | source | VERIFIED |
| `tools/cabana/settings.cc` | source | VERIFIED |
| `tools/cabana/settings.h` | source | VERIFIED |
| `tools/cabana/signalview.cc` | source | VERIFIED |
| `tools/cabana/signalview.h` | source | VERIFIED |
| `tools/cabana/streams/abstractstream.cc` | source | VERIFIED |
| `tools/cabana/streams/abstractstream.h` | source | VERIFIED |
| `tools/cabana/streams/devicestream.cc` | source | VERIFIED |
| `tools/cabana/streams/devicestream.h` | source | VERIFIED |
| `tools/cabana/streams/livestream.cc` | source | VERIFIED |
| `tools/cabana/streams/livestream.h` | source | VERIFIED |
| `tools/cabana/streams/pandastream.cc` | source | VERIFIED |
| `tools/cabana/streams/pandastream.h` | source | VERIFIED |
| `tools/cabana/streams/replaystream.cc` | source | VERIFIED |
| `tools/cabana/streams/replaystream.h` | source | VERIFIED |
| `tools/cabana/streams/routes.cc` | source | VERIFIED |
| `tools/cabana/streams/routes.h` | source | VERIFIED |
| `tools/cabana/streams/socketcanstream.cc` | source | VERIFIED |
| `tools/cabana/streams/socketcanstream.h` | source | VERIFIED |
| `tools/cabana/streamselector.cc` | source | VERIFIED |
| `tools/cabana/streamselector.h` | source | VERIFIED |
| `tools/cabana/tests/test_cabana.cc` | test | VERIFIED |
| `tools/cabana/tests/test_runner.cc` | test | VERIFIED |
| `tools/cabana/tools/findsignal.cc` | source | VERIFIED |
| `tools/cabana/tools/findsignal.h` | source | VERIFIED |
| `tools/cabana/tools/findsimilarbits.cc` | source | VERIFIED |
| `tools/cabana/tools/findsimilarbits.h` | source | VERIFIED |
| `tools/cabana/utils/export.cc` | source | VERIFIED |
| `tools/cabana/utils/export.h` | source | VERIFIED |
| `tools/cabana/utils/util.cc` | source | VERIFIED |
| `tools/cabana/utils/util.h` | source | VERIFIED |
| `tools/cabana/videowidget.cc` | source | VERIFIED |
| `tools/cabana/videowidget.h` | source | VERIFIED |
| `tools/camerastream/README.md` | documentation | VERIFIED |
| `tools/camerastream/compressed_vipc.py` | source | VERIFIED |
| `tools/car_porting/README.md` | documentation | VERIFIED |
| `tools/car_porting/auto_fingerprint.py` | source | VERIFIED |
| `tools/car_porting/examples/find_segments_with_message.ipynb` | unknown | VERIFIED |
| `tools/car_porting/examples/ford_vin_fingerprint.ipynb` | unknown | VERIFIED |
| `tools/car_porting/examples/hkg_canfd_gear_message.ipynb` | unknown | VERIFIED |
| `tools/car_porting/examples/subaru_fuzzy_fingerprint.ipynb` | unknown | VERIFIED |
| `tools/car_porting/examples/subaru_long_accel.ipynb` | unknown | VERIFIED |
| `tools/car_porting/examples/subaru_steer_temp_fault.ipynb` | unknown | VERIFIED |
| `tools/car_porting/test_car_model.py` | test | VERIFIED |
| `tools/install_python_dependencies.sh` | source | VERIFIED |
| `tools/install_ubuntu_dependencies.sh` | source | VERIFIED |
| `tools/joystick/README.md` | documentation | VERIFIED |
| `tools/joystick/joystick_control.py` | source | VERIFIED |
| `tools/joystick/joystickd.py` | source | VERIFIED |
| `tools/lib/README.md` | documentation | VERIFIED |
| `tools/lib/__init__.py` | source | VERIFIED |
| `tools/lib/api.py` | source | VERIFIED |
| `tools/lib/auth.py` | source | VERIFIED |
| `tools/lib/auth_config.py` | source | VERIFIED |
| `tools/lib/azure_container.py` | source | VERIFIED |
| `tools/lib/bootlog.py` | source | VERIFIED |
| `tools/lib/cache.py` | source | VERIFIED |
| `tools/lib/comma_car_segments.py` | source | VERIFIED |
| `tools/lib/exceptions.py` | source | VERIFIED |
| `tools/lib/filereader.py` | source | VERIFIED |
| `tools/lib/framereader.py` | source | VERIFIED |
| `tools/lib/github_utils.py` | source | VERIFIED |
| `tools/lib/helpers.py` | source | VERIFIED |
| `tools/lib/kbhit.py` | source | VERIFIED |
| `tools/lib/live_logreader.py` | source | VERIFIED |
| `tools/lib/log_time_series.py` | source | VERIFIED |
| `tools/lib/logreader.py` | source | VERIFIED |
| `tools/lib/openpilotci.py` | source | VERIFIED |
| `tools/lib/openpilotcontainers.py` | source | VERIFIED |
| `tools/lib/route.py` | source | VERIFIED |
| `tools/lib/sanitizer.py` | source | VERIFIED |
| `tools/lib/tests/__init__.py` | test | VERIFIED |
| `tools/lib/tests/test_caching.py` | test | VERIFIED |
| `tools/lib/tests/test_comma_car_segments.py` | test | VERIFIED |
| `tools/lib/tests/test_logreader.py` | test | VERIFIED |
| `tools/lib/tests/test_readers.py` | test | VERIFIED |
| `tools/lib/tests/test_route_library.py` | test | VERIFIED |
| `tools/lib/url_file.py` | source | VERIFIED |
| `tools/lib/vidindex.py` | source | VERIFIED |
| `tools/longitudinal_maneuvers/.gitignore` | configuration | VERIFIED |
| `tools/longitudinal_maneuvers/README.md` | documentation | VERIFIED |
| `tools/longitudinal_maneuvers/generate_report.py` | source | VERIFIED |
| `tools/longitudinal_maneuvers/maneuversd.py` | source | VERIFIED |
| `tools/mac_setup.sh` | source | VERIFIED |
| `tools/op.sh` | source | VERIFIED |
| `tools/plotjuggler/.gitignore` | configuration | VERIFIED |
| `tools/plotjuggler/README.md` | documentation | VERIFIED |
| `tools/plotjuggler/juggle.py` | source | VERIFIED |
| `tools/plotjuggler/layouts/CAN-bus-debug.xml` | configuration | VERIFIED |
| `tools/plotjuggler/layouts/camera-timings.xml` | configuration | VERIFIED |
| `tools/plotjuggler/layouts/can-states.xml` | configuration | VERIFIED |
| `tools/plotjuggler/layouts/controls_mismatch_debug.xml` | configuration | VERIFIED |
| `tools/plotjuggler/layouts/gps_vs_llk.xml` | configuration | VERIFIED |
| `tools/plotjuggler/layouts/locationd_debug.xml` | configuration | VERIFIED |
| `tools/plotjuggler/layouts/longitudinal.xml` | configuration | VERIFIED |
| `tools/plotjuggler/layouts/max-torque-debug.xml` | configuration | VERIFIED |
| `tools/plotjuggler/layouts/system_lag_debug.xml` | configuration | VERIFIED |
| `tools/plotjuggler/layouts/thermal_debug.xml` | configuration | VERIFIED |
| `tools/plotjuggler/layouts/torque-controller.xml` | configuration | VERIFIED |
| `tools/plotjuggler/layouts/tuning.xml` | configuration | VERIFIED |
| `tools/plotjuggler/layouts/ublox-debug.xml` | configuration | VERIFIED |
| `tools/plotjuggler/pic/dir.png` | binary or Git LFS pointer | VERIFIED |
| `tools/plotjuggler/pic/juggler.png` | binary or Git LFS pointer | VERIFIED |
| `tools/plotjuggler/test_plotjuggler.py` | test | VERIFIED |
| `tools/profiling/clpeak/.gitignore` | configuration | VERIFIED |
| `tools/profiling/clpeak/build.sh` | source | VERIFIED |
| `tools/profiling/clpeak/no_print.patch` | unknown | VERIFIED |
| `tools/profiling/clpeak/run_continuously.patch` | unknown | VERIFIED |
| `tools/profiling/ftrace.sh` | source | VERIFIED |
| `tools/profiling/palanteer/.gitignore` | configuration | VERIFIED |
| `tools/profiling/palanteer/setup.sh` | source | VERIFIED |
| `tools/profiling/perfetto/.gitignore` | configuration | VERIFIED |
| `tools/profiling/perfetto/build.sh` | source | VERIFIED |
| `tools/profiling/perfetto/copy.sh` | source | VERIFIED |
| `tools/profiling/perfetto/record.sh` | source | VERIFIED |
| `tools/profiling/perfetto/server.sh` | source | VERIFIED |
| `tools/profiling/perfetto/traces.sh` | source | VERIFIED |
| `tools/profiling/py-spy/profile.sh` | source | VERIFIED |
| `tools/profiling/snapdragon/.gitignore` | configuration | VERIFIED |
| `tools/profiling/snapdragon/README.md` | documentation | VERIFIED |
| `tools/profiling/snapdragon/setup-agnos.sh` | source | VERIFIED |
| `tools/profiling/snapdragon/setup-profiler.sh` | source | VERIFIED |
| `tools/profiling/watch-irqs.sh` | source | VERIFIED |
| `tools/replay/.gitignore` | configuration | VERIFIED |
| `tools/replay/README.md` | documentation | VERIFIED |
| `tools/replay/SConscript` | configuration | VERIFIED |
| `tools/replay/__init__.py` | source | VERIFIED |
| `tools/replay/api.cc` | source | VERIFIED |
| `tools/replay/api.h` | source | VERIFIED |
| `tools/replay/camera.cc` | source | VERIFIED |
| `tools/replay/camera.h` | source | VERIFIED |
| `tools/replay/can_replay.py` | source | VERIFIED |
| `tools/replay/consoleui.cc` | source | VERIFIED |
| `tools/replay/consoleui.h` | source | VERIFIED |
| `tools/replay/filereader.cc` | source | VERIFIED |
| `tools/replay/filereader.h` | source | VERIFIED |
| `tools/replay/framereader.cc` | source | VERIFIED |
| `tools/replay/framereader.h` | source | VERIFIED |
| `tools/replay/lib/__init__.py` | source | VERIFIED |
| `tools/replay/lib/rp_helpers.py` | source | VERIFIED |
| `tools/replay/lib/ui_helpers.py` | source | VERIFIED |
| `tools/replay/logreader.cc` | source | VERIFIED |
| `tools/replay/logreader.h` | source | VERIFIED |
| `tools/replay/main.cc` | source | VERIFIED |
| `tools/replay/replay.cc` | source | VERIFIED |
| `tools/replay/replay.h` | source | VERIFIED |
| `tools/replay/route.cc` | source | VERIFIED |
| `tools/replay/route.h` | source | VERIFIED |
| `tools/replay/rp_visualization.py` | source | VERIFIED |
| `tools/replay/seg_mgr.cc` | source | VERIFIED |
| `tools/replay/seg_mgr.h` | source | VERIFIED |
| `tools/replay/tests/test_replay.cc` | test | VERIFIED |
| `tools/replay/timeline.cc` | source | VERIFIED |
| `tools/replay/timeline.h` | source | VERIFIED |
| `tools/replay/ui.py` | source | VERIFIED |
| `tools/replay/unlog_ci_segment.py` | source | VERIFIED |
| `tools/replay/util.cc` | source | VERIFIED |
| `tools/replay/util.h` | source | VERIFIED |
| `tools/rerun/README.md` | documentation | VERIFIED |
| `tools/rerun/camera_reader.py` | source | VERIFIED |
| `tools/rerun/run.py` | source | VERIFIED |
| `tools/scripts/fetch_image_from_route.py` | source | VERIFIED |
| `tools/scripts/save_ubloxraw_stream.py` | source | VERIFIED |
| `tools/scripts/serial.sh` | source | VERIFIED |
| `tools/scripts/setup_ssh_keys.py` | source | VERIFIED |
| `tools/setup.sh` | source | VERIFIED |
| `tools/sim/README.md` | documentation | VERIFIED |
| `tools/sim/__init__.py` | source | VERIFIED |
| `tools/sim/bridge/__init__.py` | source | VERIFIED |
| `tools/sim/bridge/common.py` | source | VERIFIED |
| `tools/sim/bridge/metadrive/metadrive_bridge.py` | source | VERIFIED |
| `tools/sim/bridge/metadrive/metadrive_common.py` | source | VERIFIED |
| `tools/sim/bridge/metadrive/metadrive_process.py` | source | VERIFIED |
| `tools/sim/bridge/metadrive/metadrive_world.py` | source | VERIFIED |
| `tools/sim/launch_openpilot.sh` | configuration | VERIFIED |
| `tools/sim/lib/__init__.py` | source | VERIFIED |
| `tools/sim/lib/camerad.py` | source | VERIFIED |
| `tools/sim/lib/common.py` | source | VERIFIED |
| `tools/sim/lib/keyboard_ctrl.py` | source | VERIFIED |
| `tools/sim/lib/manual_ctrl.py` | source | VERIFIED |
| `tools/sim/lib/simulated_car.py` | source | VERIFIED |
| `tools/sim/lib/simulated_sensors.py` | source | VERIFIED |
| `tools/sim/rgb_to_nv12.cl` | unknown | VERIFIED |
| `tools/sim/run_bridge.py` | source | VERIFIED |
| `tools/sim/tests/__init__.py` | test | VERIFIED |
| `tools/sim/tests/conftest.py` | test | VERIFIED |
| `tools/sim/tests/test_metadrive_bridge.py` | test | VERIFIED |
| `tools/sim/tests/test_sim_bridge.py` | test | VERIFIED |
| `tools/tuning/measure_steering_accuracy.py` | source | VERIFIED |
| `tools/ubuntu_setup.sh` | source | VERIFIED |
| `tools/webcam/README.md` | documentation | VERIFIED |
| `tools/webcam/camera.py` | source | VERIFIED |
| `tools/webcam/camerad.py` | source | VERIFIED |

## Unknowns

- UNKNOWN: Runtime execution, platform availability, and hardware-specific behavior are not proven by this file documentation phase.
