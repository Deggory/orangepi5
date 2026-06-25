# Active Code Classification

This file distinguishes active, disabled, conditional, fallback, platform-specific, and test-only code from current source. Process state is derived from non-comment process entries in `system/manager/process_config.py` and does not prove runtime execution on hardware.

## Default/always managed candidates

| Process | Target | Condition | Evidence | Confidence |
|---|---|---|---|---|
| `manage_athenad` | `system.athena.manage_athenad` | `` | `system/manager/process_config.py:95` | INFERRED |
| `loggerd` | `system/loggerd` | `logging)` | `system/manager/process_config.py:97` | INFERRED |
| `stream_encoderd` | `system/loggerd` | `notcar)` | `system/manager/process_config.py:99` | INFERRED |
| `logmessaged` | `system.logmessaged` | `always_run)` | `system/manager/process_config.py:100` | INFERRED |
| `logcatd` | `system/logcatd` | `only_onroad)` | `system/manager/process_config.py:104` | INFERRED |
| `proclogd` | `system/proclogd` | `only_onroad)` | `system/manager/process_config.py:105` | INFERRED |
| `ui` | `selfdrive/ui` | `always_run, watchdog_max_dt=(5 if not PC else None))` | `system/manager/process_config.py:113` | INFERRED |
| `locationd` | `selfdrive.locationd.locationd` | `only_onroad)` | `system/manager/process_config.py:115` | INFERRED |
| `calibrationd` | `selfdrive.locationd.calibrationd` | `only_onroad)` | `system/manager/process_config.py:117` | INFERRED |
| `torqued` | `selfdrive.locationd.torqued` | `only_onroad)` | `system/manager/process_config.py:118` | INFERRED |
| `controlsd` | `selfdrive.controls.controlsd` | `and_(not_joystick, iscar))` | `system/manager/process_config.py:119` | INFERRED |
| `selfdrived` | `selfdrive.selfdrived.selfdrived` | `only_onroad)` | `system/manager/process_config.py:121` | INFERRED |
| `card` | `selfdrive.car.card` | `only_onroad)` | `system/manager/process_config.py:122` | INFERRED |
| `deleter` | `system.loggerd.deleter` | `always_run)` | `system/manager/process_config.py:123` | INFERRED |
| `pandad` | `selfdrive.pandad.pandad` | `always_run)` | `system/manager/process_config.py:126` | INFERRED |
| `paramsd` | `selfdrive.locationd.paramsd` | `only_onroad)` | `system/manager/process_config.py:127` | INFERRED |
| `plannerd` | `selfdrive.controls.plannerd` | `not_long_maneuver)` | `system/manager/process_config.py:130` | INFERRED |
| `radard` | `selfdrive.controls.radard` | `only_onroad)` | `system/manager/process_config.py:132` | INFERRED |
| `hardwared` | `system.hardware.hardwared` | `always_run)` | `system/manager/process_config.py:133` | INFERRED |
| `statsd` | `system.statsd` | `always_run)` | `system/manager/process_config.py:137` | INFERRED |

## Disabled processes

| Process | Target | Condition | Evidence | Confidence |
|---|---|---|---|---|
| `_pandad` | `selfdrive/pandad` | `always_run, enabled=False)` | `system/manager/process_config.py:116` | VERIFIED |

## Conditional/debug processes

| Process | Target | Condition | Evidence | Confidence |
|---|---|---|---|---|
| `joystickd` | `tools.joystick.joystickd` | `or_(joystick, notcar))` | `system/manager/process_config.py:120` | INFERRED |
| `maneuversd` | `tools.longitudinal_maneuvers.maneuversd` | `long_maneuver)` | `system/manager/process_config.py:131` | INFERRED |
| `bridge` | `cereal/messaging` | `notcar)` | `system/manager/process_config.py:140` | INFERRED |
| `webrtcd` | `system.webrtc.webrtcd` | `notcar)` | `system/manager/process_config.py:141` | INFERRED |
| `webjoystick` | `tools.bodyteleop.web` | `notcar)` | `system/manager/process_config.py:142` | INFERRED |
| `joystick` | `tools.joystick.joystick_control` | `and_(joystick, iscar))` | `system/manager/process_config.py:143` | INFERRED |

## Fallback/alternative processes

| Process | Target | Condition | Evidence | Confidence |
|---|---|---|---|---|
| `modeld` | `selfdrive.modeld.modeld` | `and_(only_onroad, is_stock_model))` | `system/manager/process_config.py:109` | INFERRED |

## Platform-specific processes

| Process | Target | Condition | Evidence | Confidence |
|---|---|---|---|---|
| `encoderd` | `system/loggerd` | `only_onroad, enabled=not PC)` | `system/manager/process_config.py:98` | VERIFIED |
| `camerad` | `system/camerad` | `driverview, enabled=not WEBCAM)` | `system/manager/process_config.py:102` | VERIFIED |
| `webcamerad` | `tools.webcam.camerad` | `driverview, enabled=WEBCAM)` | `system/manager/process_config.py:103` | VERIFIED |
| `micd` | `system.micd` | `iscar, enabled=not PC)` | `system/manager/process_config.py:106` | VERIFIED |
| `timed` | `system.timed` | `always_run, enabled=not PC)` | `system/manager/process_config.py:107` | VERIFIED |
| `dmonitoringmodeld` | `selfdrive.modeld.dmonitoringmodeld` | `driverview, enabled=(not NO_DM))` | `system/manager/process_config.py:110` | VERIFIED |
| `sensord` | `system/sensord` | `only_onroad, enabled=not PC)` | `system/manager/process_config.py:112` | VERIFIED |
| `soundd` | `selfdrive.ui.soundd` | `only_onroad, enabled=not PC)` | `system/manager/process_config.py:114` | VERIFIED |
| `dmonitoringd` | `selfdrive.monitoring.dmonitoringd` | `driverview, enabled=(not NO_DM))` | `system/manager/process_config.py:124` | VERIFIED |
| `qcomgpsd` | `system.qcomgpsd.qcomgpsd` | `qcomgps, enabled=TICI)` | `system/manager/process_config.py:125` | VERIFIED |
| `ubloxd` | `system/ubloxd` | `ublox, enabled=TICI)` | `system/manager/process_config.py:128` | VERIFIED |
| `pigeond` | `system.ubloxd.pigeond` | `ublox, enabled=TICI)` | `system/manager/process_config.py:129` | VERIFIED |
| `tombstoned` | `system.tombstoned` | `always_run, enabled=not PC)` | `system/manager/process_config.py:134` | VERIFIED |
| `updated` | `system.updated.updated` | `only_offroad, enabled=not PC)` | `system/manager/process_config.py:135` | VERIFIED |
| `uploader` | `system.loggerd.uploader` | `always_run, enabled=not PC)` | `system/manager/process_config.py:136` | VERIFIED |
| `models_manager` | `sunnypilot.models.manager` | `only_offroad, enabled=not PC)` | `system/manager/process_config.py:153` | VERIFIED |
| `modeld_snpe` | `sunnypilot/modeld` | `and_(only_onroad, is_snpe_model), enabled=not PC)` | `system/manager/process_config.py:154` | VERIFIED |
| `modeld_tinygrad` | `sunnypilot/modeld_v2` | `and_(only_onroad, is_tinygrad_model), enabled=not PC)` | `system/manager/process_config.py:155` | VERIFIED |
| `backup_manager` | `sunnypilot.sunnylink.backups.manager` | `and_(only_offroad, sunnylink_ready_shim), enabled=not PC)` | `system/manager/process_config.py:158` | VERIFIED |
| `github_runner_start` | `system/manager` | `and_(only_offroad, use_github_runner), enabled=not PC, sigkill=False)]` | `system/manager/process_config.py:162` | VERIFIED |
| `sunnylink_uploader` | `sunnypilot.sunnylink.uploader` | `use_sunnylink_uploader_shim, enabled=not PC)]` | `system/manager/process_config.py:165` | VERIFIED |

## Test-Only Code

- VERIFIED: `184` tracked test files were identified by path/name heuristics. Full list: `AI/Omniscient/generated/symbol-index.json`.
