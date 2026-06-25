# common

- VERIFIED analyzed commit: `3ad69b20b2c38172ea24c8388354ee95eca8412a`.
- VERIFIED tracked files in subsystem: `84`.
- VERIFIED category counts: `configuration`=4, `documentation`=1, `source`=66, `test`=13.
- INFERRED subsystem purpose: shared utilities and native helper libraries.

## Directory Map

| Directory | Files | Category mix | Purpose | Confidence |
|---|---:|---|---|---|
| `common/.gitignore` | 1 | configuration:1 | shared utilities and native helper libraries | INFERRED |
| `common/SConscript` | 1 | configuration:1 | shared utilities and native helper libraries | INFERRED |
| `common/__init__.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/api` | 3 | source:3 | shared utilities and native helper libraries | INFERRED |
| `common/basedir.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/clutil.cc` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/clutil.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/conversions.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/dict_helpers.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/ffi_wrapper.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/file_helpers.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/filter_simple.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/git.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/gpio.cc` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/gpio.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/gpio.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/gps.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/i2c.cc` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/i2c.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/logging_extra.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/markdown.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/mat.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/mock` | 2 | source:2 | shared utilities and native helper libraries | INFERRED |
| `common/model.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/params.cc` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/params.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/params.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/params_keys.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/params_pyx.pyx` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/pid.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/prefix.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/prefix.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/queue.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/ratekeeper.cc` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/ratekeeper.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/realtime.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/retry.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/run.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/simple_kalman.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/spinner.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/stat_live.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/swaglog.cc` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/swaglog.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/swaglog.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/tests` | 10 | test:10 | shared utilities and native helper libraries | INFERRED |
| `common/text_window.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/time_helpers.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/timeout.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/timing.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/transformations` | 17 | configuration:2, documentation:1, source:11, test:3 | camera/model coordinate transforms | INFERRED |
| `common/util.cc` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/util.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/util.py` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/version.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/watchdog.cc` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |
| `common/watchdog.h` | 1 | source:1 | shared utilities and native helper libraries | INFERRED |

## Important Files

| File | Category | Role | Evidence | Confidence |
|---|---|---|---|---|
| `common/params.cc` | source | shared utilities and native helper libraries | `common/params.cc`:1 | VERIFIED |
| `common/tests/test_params.cc` | test | shared utilities and native helper libraries | `common/tests/test_params.cc`:1 | VERIFIED |
| `common/params_keys.h` | source | shared utilities and native helper libraries | `common/params_keys.h`:3 | VERIFIED |
| `common/params.py` | source | shared utilities and native helper libraries | `common/params.py`:1 | VERIFIED |
| `common/tests/test_params.py` | test | shared utilities and native helper libraries | `common/tests/test_params.py`:9 | VERIFIED |
| `common/transformations/camera.py` | source | camera/model coordinate transforms | `common/transformations/camera.py`:9 | VERIFIED |
| `common/transformations/model.py` | source | camera/model coordinate transforms | `common/transformations/model.py`:65 | VERIFIED |
| `common/realtime.py` | source | shared utilities and native helper libraries | `common/realtime.py`:19 | VERIFIED |
| `common/swaglog.cc` | source | shared utilities and native helper libraries | `common/swaglog.cc`:1 | VERIFIED |
| `common/tests/test_swaglog.cc` | test | shared utilities and native helper libraries | `common/tests/test_swaglog.cc`:1 | VERIFIED |
| `common/SConscript` | configuration | shared utilities and native helper libraries | `common/SConscript`:32 | VERIFIED |
| `common/transformations/SConscript` | configuration | camera/model coordinate transforms | `common/transformations/SConscript`:1 | VERIFIED |

## Runtime And Interface Evidence


### Interface Counts

| Interface kind | Count | Notes |
|---|---:|---|
| publishers | 1 | Full records in `AI/Omniscient/generated/*-index.json`. |
| subscribers | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| params | 34 | Full records in `AI/Omniscient/generated/*-index.json`. |
| env | 15 | Full records in `AI/Omniscient/generated/*-index.json`. |
| imports | 117 | Full records in `AI/Omniscient/generated/*-index.json`. |
| includes | 148 | Full records in `AI/Omniscient/generated/*-index.json`. |
| cython | 3 | Full records in `AI/Omniscient/generated/*-index.json`. |
| opencl | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| scons | 2 | Full records in `AI/Omniscient/generated/*-index.json`. |
| models | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| tests | 13 | Full records in `AI/Omniscient/generated/*-index.json`. |

### Publisher Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `common/mock/generators.py` | 5 | `livePose` | VERIFIED |

### Param Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `common/gps.py` | 5 | `UbloxAvailable` | VERIFIED |
| `common/tests/test_params.py` | 14 | `DongleId` | VERIFIED |
| `common/tests/test_params.py` | 15 | `DongleId` | VERIFIED |
| `common/tests/test_params.py` | 19 | `CarParams` | VERIFIED |
| `common/tests/test_params.py` | 20 | `CarParams` | VERIFIED |
| `common/tests/test_params.py` | 23 | `CarParams` | VERIFIED |
| `common/tests/test_params.py` | 24 | `DongleId` | VERIFIED |
| `common/tests/test_params.py` | 25 | `CarParams` | VERIFIED |
| `common/tests/test_params.py` | 33 | `CarParams` | VERIFIED |
| `common/tests/test_params.py` | 34 | `DongleId` | VERIFIED |
| `common/tests/test_params.py` | 38 | `DongleId` | VERIFIED |
| `common/tests/test_params.py` | 39 | `AthenadPid` | VERIFIED |

### Environment Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `common/api/comma_connect.py` | 5 | `API_HOST` | VERIFIED |
| `common/params.cc` | 95 | `OPENPILOT_PREFIX` | VERIFIED |
| `common/prefix.h` | 29 | `COMMA_CACHE` | VERIFIED |
| `common/prefix.py` | 20 | `OPENPILOT_PREFIX` | VERIFIED |
| `common/prefix.py` | 28 | `COMMA_CACHE` | VERIFIED |
| `common/prefix.py` | 36 | `OPENPILOT_PREFIX` | VERIFIED |
| `common/prefix.py` | 38 | `OPENPILOT_PREFIX` | VERIFIED |
| `common/swaglog.cc` | 33 | `LOGPRINT` | VERIFIED |
| `common/swaglog.cc` | 44 | `DONGLE_ID` | VERIFIED |
| `common/swaglog.cc` | 47 | `GIT_ORIGIN` | VERIFIED |
| `common/swaglog.cc` | 50 | `GIT_BRANCH` | VERIFIED |
| `common/swaglog.cc` | 53 | `GIT_COMMIT` | VERIFIED |

## File Inventory

| File | Category | Confidence |
|---|---|---|
| `common/.gitignore` | configuration | VERIFIED |
| `common/SConscript` | configuration | VERIFIED |
| `common/__init__.py` | source | VERIFIED |
| `common/api/__init__.py` | source | VERIFIED |
| `common/api/base.py` | source | VERIFIED |
| `common/api/comma_connect.py` | source | VERIFIED |
| `common/basedir.py` | source | VERIFIED |
| `common/clutil.cc` | source | VERIFIED |
| `common/clutil.h` | source | VERIFIED |
| `common/conversions.py` | source | VERIFIED |
| `common/dict_helpers.py` | source | VERIFIED |
| `common/ffi_wrapper.py` | source | VERIFIED |
| `common/file_helpers.py` | source | VERIFIED |
| `common/filter_simple.py` | source | VERIFIED |
| `common/git.py` | source | VERIFIED |
| `common/gpio.cc` | source | VERIFIED |
| `common/gpio.h` | source | VERIFIED |
| `common/gpio.py` | source | VERIFIED |
| `common/gps.py` | source | VERIFIED |
| `common/i2c.cc` | source | VERIFIED |
| `common/i2c.h` | source | VERIFIED |
| `common/logging_extra.py` | source | VERIFIED |
| `common/markdown.py` | source | VERIFIED |
| `common/mat.h` | source | VERIFIED |
| `common/mock/__init__.py` | source | VERIFIED |
| `common/mock/generators.py` | source | VERIFIED |
| `common/model.h` | source | VERIFIED |
| `common/params.cc` | source | VERIFIED |
| `common/params.h` | source | VERIFIED |
| `common/params.py` | source | VERIFIED |
| `common/params_keys.h` | source | VERIFIED |
| `common/params_pyx.pyx` | source | VERIFIED |
| `common/pid.py` | source | VERIFIED |
| `common/prefix.h` | source | VERIFIED |
| `common/prefix.py` | source | VERIFIED |
| `common/queue.h` | source | VERIFIED |
| `common/ratekeeper.cc` | source | VERIFIED |
| `common/ratekeeper.h` | source | VERIFIED |
| `common/realtime.py` | source | VERIFIED |
| `common/retry.py` | source | VERIFIED |
| `common/run.py` | source | VERIFIED |
| `common/simple_kalman.py` | source | VERIFIED |
| `common/spinner.py` | source | VERIFIED |
| `common/stat_live.py` | source | VERIFIED |
| `common/swaglog.cc` | source | VERIFIED |
| `common/swaglog.h` | source | VERIFIED |
| `common/swaglog.py` | source | VERIFIED |
| `common/tests/.gitignore` | test | VERIFIED |
| `common/tests/__init__.py` | test | VERIFIED |
| `common/tests/test_file_helpers.py` | test | VERIFIED |
| `common/tests/test_markdown.py` | test | VERIFIED |
| `common/tests/test_params.cc` | test | VERIFIED |
| `common/tests/test_params.py` | test | VERIFIED |
| `common/tests/test_runner.cc` | test | VERIFIED |
| `common/tests/test_simple_kalman.py` | test | VERIFIED |
| `common/tests/test_swaglog.cc` | test | VERIFIED |
| `common/tests/test_util.cc` | test | VERIFIED |
| `common/text_window.py` | source | VERIFIED |
| `common/time_helpers.py` | source | VERIFIED |
| `common/timeout.py` | source | VERIFIED |
| `common/timing.h` | source | VERIFIED |
| `common/transformations/.gitignore` | configuration | VERIFIED |
| `common/transformations/README.md` | documentation | VERIFIED |
| `common/transformations/SConscript` | configuration | VERIFIED |
| `common/transformations/__init__.py` | source | VERIFIED |
| `common/transformations/camera.py` | source | VERIFIED |
| `common/transformations/coordinates.cc` | source | VERIFIED |
| `common/transformations/coordinates.hpp` | source | VERIFIED |
| `common/transformations/coordinates.py` | source | VERIFIED |
| `common/transformations/model.py` | source | VERIFIED |
| `common/transformations/orientation.cc` | source | VERIFIED |
| `common/transformations/orientation.hpp` | source | VERIFIED |
| `common/transformations/orientation.py` | source | VERIFIED |
| `common/transformations/tests/__init__.py` | test | VERIFIED |
| `common/transformations/tests/test_coordinates.py` | test | VERIFIED |
| `common/transformations/tests/test_orientation.py` | test | VERIFIED |
| `common/transformations/transformations.pxd` | source | VERIFIED |
| `common/transformations/transformations.pyx` | source | VERIFIED |
| `common/util.cc` | source | VERIFIED |
| `common/util.h` | source | VERIFIED |
| `common/util.py` | source | VERIFIED |
| `common/version.h` | source | VERIFIED |
| `common/watchdog.cc` | source | VERIFIED |
| `common/watchdog.h` | source | VERIFIED |

## Unknowns

- UNKNOWN: Runtime execution, platform availability, and hardware-specific behavior are not proven by this file documentation phase.
