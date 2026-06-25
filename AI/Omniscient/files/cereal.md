# cereal

- VERIFIED analyzed commit: `3ad69b20b2c38172ea24c8388354ee95eca8412a`.
- VERIFIED tracked files in subsystem: `19`.
- VERIFIED category counts: `configuration`=1, `documentation`=1, `schema`=5, `source`=8, `test`=4.
- INFERRED subsystem purpose: Capn Proto schemas and service registry.

## Directory Map

| Directory | Files | Category mix | Purpose | Confidence |
|---|---:|---|---|---|
| `cereal/README.md` | 1 | documentation:1 | Capn Proto schemas and service registry | INFERRED |
| `cereal/SConscript` | 1 | configuration:1 | Capn Proto schemas and service registry | INFERRED |
| `cereal/__init__.py` | 1 | source:1 | Capn Proto schemas and service registry | INFERRED |
| `cereal/car.capnp` | 1 | schema:1 | Capn Proto schemas and service registry | INFERRED |
| `cereal/custom.capnp` | 1 | schema:1 | Capn Proto schemas and service registry | INFERRED |
| `cereal/include` | 1 | schema:1 | Capn Proto schemas and service registry | INFERRED |
| `cereal/legacy.capnp` | 1 | schema:1 | Capn Proto schemas and service registry | INFERRED |
| `cereal/log.capnp` | 1 | schema:1 | Capn Proto schemas and service registry | INFERRED |
| `cereal/messaging` | 10 | source:6, test:4 | runtime pub/sub messaging bindings and bridge | INFERRED |
| `cereal/services.py` | 1 | source:1 | Capn Proto schemas and service registry | INFERRED |

## Important Files

| File | Category | Role | Evidence | Confidence |
|---|---|---|---|---|
| `cereal/messaging/tests/test_services.py` | test | runtime pub/sub messaging bindings and bridge | `cereal/messaging/tests/test_services.py`:10 | VERIFIED |
| `cereal/services.py` | source | Capn Proto schemas and service registry | `cereal/services.py`:5 | VERIFIED |
| `cereal/log.capnp` | schema | Capn Proto schemas and service registry | `cereal/log.capnp`:1 | VERIFIED |
| `cereal/car.capnp` | schema | Capn Proto schemas and service registry | `cereal/car.capnp`:1 | VERIFIED |
| `cereal/custom.capnp` | schema | Capn Proto schemas and service registry | `cereal/custom.capnp`:1 | VERIFIED |
| `cereal/messaging/__init__.py` | source | runtime pub/sub messaging bindings and bridge | `cereal/messaging/__init__.py`:21 | VERIFIED |
| `cereal/messaging/messaging.h` | source | runtime pub/sub messaging bindings and bridge | `cereal/messaging/messaging.h`:3 | VERIFIED |
| `cereal/SConscript` | configuration | Capn Proto schemas and service registry | `cereal/SConscript`:1 | VERIFIED |
| `cereal/include/c++.capnp` | schema | Capn Proto schemas and service registry | `cereal/include/c++.capnp`:1 | VERIFIED |
| `cereal/legacy.capnp` | schema | Capn Proto schemas and service registry | `cereal/legacy.capnp`:1 | VERIFIED |

## Runtime And Interface Evidence


### Managed Processes

| Process | Type | Target | Condition | Evidence |
|---|---|---|---|---|
| `bridge` | NativeProcess | `cereal/messaging` | `notcar)` | `system/manager/process_config.py:140` |

### Interface Counts

| Interface kind | Count | Notes |
|---|---:|---|
| publishers | 1 | Full records in `AI/Omniscient/generated/*-index.json`. |
| subscribers | 5 | Full records in `AI/Omniscient/generated/*-index.json`. |
| params | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| env | 3 | Full records in `AI/Omniscient/generated/*-index.json`. |
| imports | 37 | Full records in `AI/Omniscient/generated/*-index.json`. |
| includes | 30 | Full records in `AI/Omniscient/generated/*-index.json`. |
| cython | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| opencl | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| scons | 1 | Full records in `AI/Omniscient/generated/*-index.json`. |
| models | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| tests | 4 | Full records in `AI/Omniscient/generated/*-index.json`. |

### Publisher Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `cereal/messaging/tests/test_messaging.py` | 34 | `carState` | VERIFIED |

### Subscriber Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `cereal/messaging/tests/test_pub_sub_master.py` | 41 | `` | VERIFIED |
| `cereal/messaging/tests/test_pub_sub_master.py` | 53 | `` | VERIFIED |
| `cereal/messaging/tests/test_pub_sub_master.py` | 65 | `` | VERIFIED |
| `cereal/messaging/tests/test_pub_sub_master.py` | 76 | `modelV2, carParams, carState, cameraOdometry, liveCalibration` | VERIFIED |
| `cereal/messaging/tests/test_pub_sub_master.py` | 109 | `` | VERIFIED |

### Environment Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `cereal/messaging/__init__.py` | 164 | `SIMULATION` | VERIFIED |
| `cereal/messaging/socketmaster.cc` | 9 | `SIMULATION` | VERIFIED |
| `cereal/messaging/socketmaster.cc` | 9 | `SIMULATION` | VERIFIED |

## File Inventory

| File | Category | Confidence |
|---|---|---|
| `cereal/README.md` | documentation | VERIFIED |
| `cereal/SConscript` | configuration | VERIFIED |
| `cereal/__init__.py` | source | VERIFIED |
| `cereal/car.capnp` | schema | VERIFIED |
| `cereal/custom.capnp` | schema | VERIFIED |
| `cereal/include/c++.capnp` | schema | VERIFIED |
| `cereal/legacy.capnp` | schema | VERIFIED |
| `cereal/log.capnp` | schema | VERIFIED |
| `cereal/messaging/__init__.py` | source | VERIFIED |
| `cereal/messaging/bridge.cc` | source | VERIFIED |
| `cereal/messaging/messaging.h` | source | VERIFIED |
| `cereal/messaging/msgq_to_zmq.cc` | source | VERIFIED |
| `cereal/messaging/msgq_to_zmq.h` | source | VERIFIED |
| `cereal/messaging/socketmaster.cc` | source | VERIFIED |
| `cereal/messaging/tests/__init__.py` | test | VERIFIED |
| `cereal/messaging/tests/test_messaging.py` | test | VERIFIED |
| `cereal/messaging/tests/test_pub_sub_master.py` | test | VERIFIED |
| `cereal/messaging/tests/test_services.py` | test | VERIFIED |
| `cereal/services.py` | source | VERIFIED |

## Unknowns

- UNKNOWN: Runtime execution, platform availability, and hardware-specific behavior are not proven by this file documentation phase.
