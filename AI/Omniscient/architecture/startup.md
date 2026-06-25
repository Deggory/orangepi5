# Startup

- VERIFIED: `manager_init()` starts by saving bootlog, loading build metadata, clearing param classes, and setting defaults (`system/manager/manager.py:23`, `system/manager/manager.py:28`, `system/manager/manager.py:35`, `system/manager/manager.py:45`).
- VERIFIED: It creates the msgq shared-memory folder via `Paths.shm_path()` (`system/manager/manager.py:67`).
- VERIFIED: It registers the device and exports `DONGLE_ID`, `GIT_ORIGIN`, `GIT_BRANCH`, `GIT_COMMIT`, and optionally `CLEAN` (`system/manager/manager.py:89`, `system/manager/manager.py:94`).
- VERIFIED: `manager_thread()` reads `deviceState.started`, clears transition params, writes onroad params, and invokes `ensure_running()` each loop (`system/manager/manager.py:151`, `system/manager/manager.py:154`, `system/manager/manager.py:156`, `system/manager/manager.py:167`).


## Confidence

All bullets labelled VERIFIED are direct source citations from commit `3ad69b20b2c38172ea24c8388354ee95eca8412a`. INFERRED bullets are cross-process relationships derived from matching services/params/VisionIPC names; runtime timing and hardware availability remain UNKNOWN unless separately validated on target hardware.
