# Runtime Entrypoints

- VERIFIED manager entrypoint: `system/manager/manager.py:191` calls `main()`, and `__main__` invokes it at `system/manager/manager.py:219`.
- VERIFIED manager initialization clears params, creates shm, registers the device, binds logging, and prepares all managed processes at `system/manager/manager.py:23`, `system/manager/manager.py:67`, `system/manager/manager.py:89`, `system/manager/manager.py:102`, `system/manager/manager.py:112`.
- VERIFIED process lifecycle loop subscribes to `deviceState`/`carParams`, publishes `managerState`, and calls `ensure_running` at `system/manager/manager.py:143`, `system/manager/manager.py:144`, `system/manager/manager.py:147`, `system/manager/manager.py:167`.

| Process | Type | Target | Condition/enabled text | Evidence |
|---|---|---|---|---|
| manage_athenad | DaemonProcess | `system.athena.manage_athenad` | `` | `system/manager/process_config.py:95` |
| loggerd | NativeProcess | `system/loggerd` | `logging)` | `system/manager/process_config.py:97` |
| encoderd | NativeProcess | `system/loggerd` | `only_onroad, enabled=not PC)` | `system/manager/process_config.py:98` |
| stream_encoderd | NativeProcess | `system/loggerd` | `notcar)` | `system/manager/process_config.py:99` |
| logmessaged | PythonProcess | `system.logmessaged` | `always_run)` | `system/manager/process_config.py:100` |
| camerad | NativeProcess | `system/camerad` | `driverview, enabled=not WEBCAM)` | `system/manager/process_config.py:102` |
| webcamerad | PythonProcess | `tools.webcam.camerad` | `driverview, enabled=WEBCAM)` | `system/manager/process_config.py:103` |
| logcatd | NativeProcess | `system/logcatd` | `only_onroad)` | `system/manager/process_config.py:104` |
| proclogd | NativeProcess | `system/proclogd` | `only_onroad)` | `system/manager/process_config.py:105` |
| micd | PythonProcess | `system.micd` | `iscar, enabled=not PC)` | `system/manager/process_config.py:106` |
| timed | PythonProcess | `system.timed` | `always_run, enabled=not PC)` | `system/manager/process_config.py:107` |
| modeld | PythonProcess | `selfdrive.modeld.modeld` | `and_(only_onroad, is_stock_model))` | `system/manager/process_config.py:109` |
| dmonitoringmodeld | PythonProcess | `selfdrive.modeld.dmonitoringmodeld` | `driverview, enabled=(not NO_DM))` | `system/manager/process_config.py:110` |
| sensord | NativeProcess | `system/sensord` | `only_onroad, enabled=not PC)` | `system/manager/process_config.py:112` |
| ui | NativeProcess | `selfdrive/ui` | `always_run, watchdog_max_dt=(5 if not PC else None))` | `system/manager/process_config.py:113` |
| soundd | PythonProcess | `selfdrive.ui.soundd` | `only_onroad, enabled=not PC)` | `system/manager/process_config.py:114` |
| locationd | PythonProcess | `selfdrive.locationd.locationd` | `only_onroad)` | `system/manager/process_config.py:115` |
| _pandad | NativeProcess | `selfdrive/pandad` | `always_run, enabled=False)` | `system/manager/process_config.py:116` |
| calibrationd | PythonProcess | `selfdrive.locationd.calibrationd` | `only_onroad)` | `system/manager/process_config.py:117` |
| torqued | PythonProcess | `selfdrive.locationd.torqued` | `only_onroad)` | `system/manager/process_config.py:118` |
| controlsd | PythonProcess | `selfdrive.controls.controlsd` | `and_(not_joystick, iscar))` | `system/manager/process_config.py:119` |
| joystickd | PythonProcess | `tools.joystick.joystickd` | `or_(joystick, notcar))` | `system/manager/process_config.py:120` |
| selfdrived | PythonProcess | `selfdrive.selfdrived.selfdrived` | `only_onroad)` | `system/manager/process_config.py:121` |
| card | PythonProcess | `selfdrive.car.card` | `only_onroad)` | `system/manager/process_config.py:122` |
| deleter | PythonProcess | `system.loggerd.deleter` | `always_run)` | `system/manager/process_config.py:123` |
| dmonitoringd | PythonProcess | `selfdrive.monitoring.dmonitoringd` | `driverview, enabled=(not NO_DM))` | `system/manager/process_config.py:124` |
| qcomgpsd | PythonProcess | `system.qcomgpsd.qcomgpsd` | `qcomgps, enabled=TICI)` | `system/manager/process_config.py:125` |
| pandad | PythonProcess | `selfdrive.pandad.pandad` | `always_run)` | `system/manager/process_config.py:126` |
| paramsd | PythonProcess | `selfdrive.locationd.paramsd` | `only_onroad)` | `system/manager/process_config.py:127` |
| ubloxd | NativeProcess | `system/ubloxd` | `ublox, enabled=TICI)` | `system/manager/process_config.py:128` |
| pigeond | PythonProcess | `system.ubloxd.pigeond` | `ublox, enabled=TICI)` | `system/manager/process_config.py:129` |
| plannerd | PythonProcess | `selfdrive.controls.plannerd` | `not_long_maneuver)` | `system/manager/process_config.py:130` |
| maneuversd | PythonProcess | `tools.longitudinal_maneuvers.maneuversd` | `long_maneuver)` | `system/manager/process_config.py:131` |
| radard | PythonProcess | `selfdrive.controls.radard` | `only_onroad)` | `system/manager/process_config.py:132` |
| hardwared | PythonProcess | `system.hardware.hardwared` | `always_run)` | `system/manager/process_config.py:133` |
| tombstoned | PythonProcess | `system.tombstoned` | `always_run, enabled=not PC)` | `system/manager/process_config.py:134` |
| updated | PythonProcess | `system.updated.updated` | `only_offroad, enabled=not PC)` | `system/manager/process_config.py:135` |
| uploader | PythonProcess | `system.loggerd.uploader` | `always_run, enabled=not PC)` | `system/manager/process_config.py:136` |
| statsd | PythonProcess | `system.statsd` | `always_run)` | `system/manager/process_config.py:137` |
| bridge | NativeProcess | `cereal/messaging` | `notcar)` | `system/manager/process_config.py:140` |
| webrtcd | PythonProcess | `system.webrtc.webrtcd` | `notcar)` | `system/manager/process_config.py:141` |
| webjoystick | PythonProcess | `tools.bodyteleop.web` | `notcar)` | `system/manager/process_config.py:142` |
| joystick | PythonProcess | `tools.joystick.joystick_control` | `and_(joystick, iscar))` | `system/manager/process_config.py:143` |
| models_manager | PythonProcess | `sunnypilot.models.manager` | `only_offroad, enabled=not PC)` | `system/manager/process_config.py:153` |
| modeld_snpe | NativeProcess | `sunnypilot/modeld` | `and_(only_onroad, is_snpe_model), enabled=not PC)` | `system/manager/process_config.py:154` |
| modeld_tinygrad | NativeProcess | `sunnypilot/modeld_v2` | `and_(only_onroad, is_tinygrad_model), enabled=not PC)` | `system/manager/process_config.py:155` |
| backup_manager | PythonProcess | `sunnypilot.sunnylink.backups.manager` | `and_(only_offroad, sunnylink_ready_shim), enabled=not PC)` | `system/manager/process_config.py:158` |
| github_runner_start | NativeProcess | `system/manager` | `and_(only_offroad, use_github_runner), enabled=not PC, sigkill=False)]` | `system/manager/process_config.py:162` |
| sunnylink_uploader | PythonProcess | `sunnypilot.sunnylink.uploader` | `use_sunnylink_uploader_shim, enabled=not PC)]` | `system/manager/process_config.py:165` |
