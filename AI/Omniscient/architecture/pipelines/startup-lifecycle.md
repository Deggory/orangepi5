# Startup Lifecycle Pipeline

## Entry And Initialization

1. VERIFIED: `system/manager/manager.py` enters `main()` from its `__main__` block and calls `manager_init()` before the process loop (`system/manager/manager.py:191`, `system/manager/manager.py:219`).
2. VERIFIED: `manager_init()` saves bootlog, loads build metadata, creates a `Params` object, and clears manager/onroad/offroad param classes (`system/manager/manager.py:23`, `system/manager/manager.py:24`, `system/manager/manager.py:26`, `system/manager/manager.py:28`, `system/manager/manager.py:29`).
3. VERIFIED: default openpilot and sunnypilot params are set if absent, including `OpenpilotEnabledToggle`, `LongitudinalPersonality`, MADS toggles, model-manager cache params, NNLC and quiet mode (`system/manager/manager.py:35`, `system/manager/manager.py:45`, `system/manager/manager.py:62`).
4. VERIFIED: manager creates the msgq shared-memory path, registers the device, exports logging identity env vars, initializes sentry/cloudlog, and prepares all process entries (`system/manager/manager.py:67`, `system/manager/manager.py:89`, `system/manager/manager.py:94`, `system/manager/manager.py:102`, `system/manager/manager.py:112`).

## Process Definition And Preparation

1. VERIFIED: process definitions are built in `system/manager/process_config.py` as `DaemonProcess`, `NativeProcess`, and `PythonProcess` entries (`system/manager/process_config.py:94`, `system/manager/process_config.py:150`, `system/manager/process_config.py:167`).
2. VERIFIED: `PythonProcess.prepare()` preimports enabled modules; `NativeProcess.prepare()` is a no-op; `DaemonProcess.prepare()` is a no-op (`system/manager/process.py:201`, `system/manager/process.py:211`, `system/manager/process.py:171`, `system/manager/process.py:182`, `system/manager/process.py:235`, `system/manager/process.py:249`).
3. INFERRED: preimport failures surface before onroad process transitions, reducing runtime surprise, because `manager_init()` iterates all `managed_processes` and calls `prepare()` before `manager_thread()` starts (`system/manager/manager.py:112`).

## Runtime Loop

1. VERIFIED: `manager_thread()` binds logging, creates `SubMaster(['deviceState', 'carParams'])`, creates `PubMaster(['managerState'])`, and initially calls `ensure_running(..., started=False)` (`system/manager/manager.py:129`, `system/manager/manager.py:143`, `system/manager/manager.py:144`, `system/manager/manager.py:146`).
2. VERIFIED: each loop updates `deviceState`, derives `started`, clears transition-scoped params, writes onroad params, and calls `ensure_running(..., started)` (`system/manager/manager.py:151`, `system/manager/manager.py:154`, `system/manager/manager.py:156`, `system/manager/manager.py:161`, `system/manager/manager.py:167`).
3. VERIFIED: manager publishes `managerState.processes` from each process state object (`system/manager/manager.py:175`, `system/manager/manager.py:176`, `system/manager/process.py:160`).
4. VERIFIED: shutdown is driven by `DoUninstall`, `DoShutdown`, or `DoReboot` params (`system/manager/manager.py:179`, `system/manager/manager.py:181`, `system/manager/manager.py:207`).

## Process Launch And Stop Semantics

1. VERIFIED: Python process launch imports the module, resets messaging context, binds daemon logging metadata, and calls `mod.main()` (`system/manager/process.py:25`, `system/manager/process.py:28`, `system/manager/process.py:34`, `system/manager/process.py:37`, `system/manager/process.py:41`).
2. VERIFIED: native process launch sets `MANAGER_DAEMON`, changes cwd, and `execvp`s the configured command line (`system/manager/process.py:51`, `system/manager/process.py:52`, `system/manager/process.py:55`, `system/manager/process.py:56`).
3. VERIFIED: stop sends SIGINT unless the process is configured for SIGKILL, then escalates to SIGKILL after a join timeout if needed (`system/manager/process.py:113`, `system/manager/process.py:120`, `system/manager/process.py:128`, `system/manager/process.py:130`).
4. VERIFIED: watchdog support reads per-process files under `Paths.shm_path()/wd_` and restarts timed-out processes when watchdog is enabled (`system/manager/process.py:21`, `system/manager/process.py:92`, `system/manager/process.py:96`, `system/manager/process.py:106`).

## Unknowns

- UNKNOWN: Actual process start order and failures on a device require running manager on target hardware.
- UNKNOWN: Process watchdog behavior was inferred from source and not triggered in this analysis.

