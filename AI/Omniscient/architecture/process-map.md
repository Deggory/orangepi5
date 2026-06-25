# Process Map

| Process | Type | Target | Start condition | Evidence |
|---|---|---|---|---|
| manage_athenad | DaemonProcess | `system.athena.manage_athenad` | `` | `system/manager/process_config.py:95` |
| loggerd | NativeProcess | `system/loggerd` | `logging` | `system/manager/process_config.py:97` |
| encoderd | NativeProcess | `system/loggerd` | `only_onroad, enabled=not PC` | `system/manager/process_config.py:98` |
| stream_encoderd | NativeProcess | `system/loggerd` | `notcar` | `system/manager/process_config.py:99` |
| logmessaged | PythonProcess | `system.logmessaged` | `always_run` | `system/manager/process_config.py:100` |
| camerad | NativeProcess | `system/camerad` | `driverview, enabled=not WEBCAM` | `system/manager/process_config.py:102` |
| webcamerad | PythonProcess | `tools.webcam.camerad` | `driverview, enabled=WEBCAM` | `system/manager/process_config.py:103` |
| logcatd | NativeProcess | `system/logcatd` | `only_onroad` | `system/manager/process_config.py:104` |
| proclogd | NativeProcess | `system/proclogd` | `only_onroad` | `system/manager/process_config.py:105` |
| micd | PythonProcess | `system.micd` | `iscar, enabled=not PC` | `system/manager/process_config.py:106` |
| timed | PythonProcess | `system.timed` | `always_run, enabled=not PC` | `system/manager/process_config.py:107` |
| modeld | PythonProcess | `selfdrive.modeld.modeld` | `and_(only_onroad, is_stock_model` | `system/manager/process_config.py:109` |
| dmonitoringmodeld | PythonProcess | `selfdrive.modeld.dmonitoringmodeld` | `driverview, enabled=(not NO_DM` | `system/manager/process_config.py:110` |
| sensord | NativeProcess | `system/sensord` | `only_onroad, enabled=not PC` | `system/manager/process_config.py:112` |
| ui | NativeProcess | `selfdrive/ui` | `always_run, watchdog_max_dt=(5 if not PC else None` | `system/manager/process_config.py:113` |
| soundd | PythonProcess | `selfdrive.ui.soundd` | `only_onroad, enabled=not PC` | `system/manager/process_config.py:114` |
| locationd | PythonProcess | `selfdrive.locationd.locationd` | `only_onroad` | `system/manager/process_config.py:115` |
| _pandad | NativeProcess | `selfdrive/pandad` | `always_run, enabled=False` | `system/manager/process_config.py:116` |
| calibrationd | PythonProcess | `selfdrive.locationd.calibrationd` | `only_onroad` | `system/manager/process_config.py:117` |
| torqued | PythonProcess | `selfdrive.locationd.torqued` | `only_onroad` | `system/manager/process_config.py:118` |
| controlsd | PythonProcess | `selfdrive.controls.controlsd` | `and_(not_joystick, iscar` | `system/manager/process_config.py:119` |
| joystickd | PythonProcess | `tools.joystick.joystickd` | `or_(joystick, notcar` | `system/manager/process_config.py:120` |
| selfdrived | PythonProcess | `selfdrive.selfdrived.selfdrived` | `only_onroad` | `system/manager/process_config.py:121` |
| card | PythonProcess | `selfdrive.car.card` | `only_onroad` | `system/manager/process_config.py:122` |
| deleter | PythonProcess | `system.loggerd.deleter` | `always_run` | `system/manager/process_config.py:123` |
| dmonitoringd | PythonProcess | `selfdrive.monitoring.dmonitoringd` | `driverview, enabled=(not NO_DM` | `system/manager/process_config.py:124` |
| qcomgpsd | PythonProcess | `system.qcomgpsd.qcomgpsd` | `qcomgps, enabled=TICI` | `system/manager/process_config.py:125` |
| pandad | PythonProcess | `selfdrive.pandad.pandad` | `always_run` | `system/manager/process_config.py:126` |
| paramsd | PythonProcess | `selfdrive.locationd.paramsd` | `only_onroad` | `system/manager/process_config.py:127` |
| ubloxd | NativeProcess | `system/ubloxd` | `ublox, enabled=TICI` | `system/manager/process_config.py:128` |
| pigeond | PythonProcess | `system.ubloxd.pigeond` | `ublox, enabled=TICI` | `system/manager/process_config.py:129` |
| plannerd | PythonProcess | `selfdrive.controls.plannerd` | `not_long_maneuver` | `system/manager/process_config.py:130` |
| maneuversd | PythonProcess | `tools.longitudinal_maneuvers.maneuversd` | `long_maneuver` | `system/manager/process_config.py:131` |
| radard | PythonProcess | `selfdrive.controls.radard` | `only_onroad` | `system/manager/process_config.py:132` |
| hardwared | PythonProcess | `system.hardware.hardwared` | `always_run` | `system/manager/process_config.py:133` |
| tombstoned | PythonProcess | `system.tombstoned` | `always_run, enabled=not PC` | `system/manager/process_config.py:134` |
| updated | PythonProcess | `system.updated.updated` | `only_offroad, enabled=not PC` | `system/manager/process_config.py:135` |
| uploader | PythonProcess | `system.loggerd.uploader` | `always_run, enabled=not PC` | `system/manager/process_config.py:136` |
| statsd | PythonProcess | `system.statsd` | `always_run` | `system/manager/process_config.py:137` |
| bridge | NativeProcess | `cereal/messaging` | `notcar` | `system/manager/process_config.py:140` |
| webrtcd | PythonProcess | `system.webrtc.webrtcd` | `notcar` | `system/manager/process_config.py:141` |
| webjoystick | PythonProcess | `tools.bodyteleop.web` | `notcar` | `system/manager/process_config.py:142` |
| joystick | PythonProcess | `tools.joystick.joystick_control` | `and_(joystick, iscar` | `system/manager/process_config.py:143` |
| manage_sunnylinkd | DaemonProcess | `sunnypilot.sunnylink.athena.manage_sunnylinkd` | `` | `system/manager/process_config.py:146` |
| sunnylink_registration_manager | PythonProcess | `sunnypilot.sunnylink.registration_manager` | `sunnylink_need_register_shim` | `system/manager/process_config.py:147` |
| models_manager | PythonProcess | `sunnypilot.models.manager` | `only_offroad, enabled=not PC` | `system/manager/process_config.py:153` |
| modeld_snpe | NativeProcess | `sunnypilot/modeld` | `and_(only_onroad, is_snpe_model` | `system/manager/process_config.py:154` |
| modeld_tinygrad | NativeProcess | `sunnypilot/modeld_v2` | `and_(only_onroad, is_tinygrad_model` | `system/manager/process_config.py:155` |
| backup_manager | PythonProcess | `sunnypilot.sunnylink.backups.manager` | `and_(only_offroad, sunnylink_ready_shim` | `system/manager/process_config.py:158` |
| github_runner_start | NativeProcess | `system/manager` | `and_(only_offroad, use_github_runner` | `system/manager/process_config.py:162` |
| sunnylink_uploader | PythonProcess | `sunnypilot.sunnylink.uploader` | `use_sunnylink_uploader_shim, enabled=not PC` | `system/manager/process_config.py:165` |

- VERIFIED: `USE_WEBCAM` switches from native `camerad` to Python `webcamerad` (`system/manager/process_config.py:12`, `system/manager/process_config.py:102`).
- VERIFIED: `NO_DM` disables driver monitoring model/process entries (`system/manager/process_config.py:13`, `system/manager/process_config.py:110`, `system/manager/process_config.py:124`).


## Confidence

All bullets labelled VERIFIED are direct source citations from commit `3ad69b20b2c38172ea24c8388354ee95eca8412a`. INFERRED bullets are cross-process relationships derived from matching services/params/VisionIPC names; runtime timing and hardware availability remain UNKNOWN unless separately validated on target hardware.
