# Orange Pi 5 IMX415 Sunnypilot Porting Guide

Purpose: teach an AI agent the shortest correct path for making a sunnypilot or
openpilot-derived repo run on Orange Pi 5 / RK3588 with one Sony IMX415 road
camera and RKNN driving models.

Use this file first for a new repo. Use the larger files only when a step needs
more evidence or history.

## New Repo Port Protocol

If the user asks the AI folder to make a different sunnypilot/openpilot-derived
repo work on Orange Pi 5 RKNN, the agent should be able to port it from this
folder alone plus the target repo source.

Workflow:

```text
1. Read this guide, then AI/ORANGE_PI_INSTALL.md, AI/pipeline.md,
   AI/Omniscient/pipeline.md, AI/status.md, latest AI/memory.md, and latest
   AI/decisions.md.

2. Inspect the target repo source before editing:
   - process manager table
   - camerad/webcam/camera path
   - modeld runner/model metadata path
   - VisionIPC message contracts
   - UI camera widget/onroad overlay path
   - calibration/planner/control/Panda safety path

3. Port in the smallest safe order:
   - Orange Pi/Linux process/env gates
   - IMX415 /dev/video11 native NV12 camera path
   - copy-first VisionIPC road stream
   - FP16 split RKNN modeld backend behind an explicit env gate
   - metadata/output slicing and finite-output checks
   - cpp_remap preprocessing and C++ NHWC FP16 pack
   - RK3588 performance lock/taskset/GC defaults
   - replay geometry validation
   - lean live /dev/video11 p50/p95/p99 validation
   - only then full manager/UI/Panda/CAN validation

4. Verify every transplanted idea against the target repo's current APIs.
   Do not paste code blindly if names, paths, message fields, process names, or
   model contracts differ.

5. Keep the active baseline FP16. Do not promote INT8, direct NCHW/uint8,
   zero-copy camera-to-model, or C++ RKNN API work until the FP16 replay and
   live validation gates pass.
```

Minimum success definition for a new repo:

```text
PASS: /dev/video11 IMX415 captures 1280x720 tight NV12 at about 30 FPS
PASS: roadCameraState and VisionIPC road stream publish from copy-first camera
PASS: RKNNLite loads FP16 vision/policy artifacts and metadata matches outputs
PASS: replay with recorded model messages blocked shows fresh RKNN modelV2 path/lane
PASS: lean live /dev/video11 RKNN timing is measured with p50/p95/p99/max
PASS: UI can display live road video with overlays in a controlled bench run
PENDING: full manager/UI/Panda/CAN, real-road calibration, thermal soak, actuation
```

## Current Target

```text
Board:        Orange Pi 5 / RK3588 or RK3588S
Camera:       Sony IMX415
Road node:    /dev/video11
Camera mode:  1280x720 NV12, one plane, tight 1382400 bytes
Model:        split FP16 RKNN vision + policy
Runtime:      RKNNLite first, C++ RKNN bridge later if needed
UI:           Qt/OpenGL display with modelV2 overlays
Safe path:    copy-first VisionIPC, not full zero-copy
```

Do not replace `/dev/video11` with generic webcam discovery unless the hardware
target changes.

## Minimal Reading Order

For a fresh agent or fresh fork, read only these first:

1. `AI/PORTING_GUIDE.md`
2. `AI/ORANGE_PI_INSTALL.md`
3. `AI/current.md`
4. `AI/pipeline.md`
5. `AI/Omniscient/pipeline.md`
6. `AI/decisions.md` latest entries
7. `AI/memory.md` latest entries

Use the rest as references, not first-pass reading.

## Porting Stages

### 1. Make The Repo Run On Orange Pi Linux

Goal:

```text
manager starts
Qt UI starts
processes do not assume comma hardware
webcam/camera path is selectable
driver monitoring can be disabled for road-camera-only bring-up
```

Required defaults:

```bash
USE_WEBCAM=1
ROAD_CAM=11
NO_DM=1
```

Preserve:

```text
planner/control/Panda safety semantics
cereal service contracts
VisionIPC contracts
modelV2 schema
calibration gating
logging enough to debug failures
```

### 2. Bring Up IMX415 As Native V4L2 NV12

Goal:

```text
/dev/video11 -> native NV12 -> VisionIPC road stream -> roadCameraState
```

Validated target contract:

```text
width:       1280
height:      720
format:      NV12
planes:      1
size:        1382400 bytes
cadence:     about 30 FPS
```

Implementation pattern:

```text
tools/webcam/imx415_camera.py
  CameraAuto
    first: CameraV4L2NV12
    fallback: CameraMJPG only when native NV12 fails

tools/webcam/camerad.py
  ROAD_CAM=11 -> /dev/video11
  validate tight NV12
  send copy-first VisionIPC
  publish roadCameraState
```

Do not make generic USB webcam behavior the default for this target.

### 3. Keep Camera-To-UI Copy-First Until Zero-Copy Is Truly Safe

Current safe runtime:

```text
V4L2 mmap payload
-> tight NV12 bytes
-> VisionIPC-owned buffer
-> UI/modeld consumers
```

DMA-BUF status:

```text
DONE: /dev/video11 can export DMA-BUF fds
DONE: guarded VisionIPC external-fd foundation exists
DONE: Qt EGLImage UI proof exists
NOT DONE: modeld/RKNN direct fd input
NOT DONE: consumer ACK/release policy for V4L2 buffer lifetime
```

Rule:

```text
Use copy-first for real model overlays and control pipeline.
Use external-fd only for guarded UI experiments.
```

### 4. Add RKNN Behind An Explicit Modeld Gate

Required env:

```bash
OPENPILOT_MODELD_BACKEND=rknn
MODELD_VISION_RKNN_PATH=driving_vision_rk3588.rknn
MODELD_POLICY_RKNN_PATH=driving_policy_rk3588.rknn
RKNN_PREPROCESS_BACKEND=cpp_remap
RKNN_VISION_LAYOUT=nhwc
RKNN_INPUT_DTYPE=float16
RKNN_CPP_PACK=1
RKNN_DUPLICATE_CURRENT_FRAME=0
```

Current safe NPU core choice:

```bash
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
```

Why:

```text
The split-core setting had a slightly faster median but worse p99/max spikes.
Driving needs stable p95/p99/max more than a pretty p50.
```

Modeld must:

```text
load RKNN models explicitly
use metadata for output slices
preserve feature-buffer/history semantics
check finite outputs
publish modelV2 / drivingModelData / cameraOdometry
refuse fd-only VisionIPC buffers until direct-fd RKNN is implemented
```

### 5. Use The Proven FP16 Artifacts First

Current active artifacts:

```text
selfdrive/modeld/models/driving_vision_rk3588.rknn
selfdrive/modeld/models/driving_policy_rk3588.rknn
selfdrive/modeld/models/driving_vision_metadata.pkl
selfdrive/modeld/models/driving_policy_metadata.pkl
```

Do not make INT8 default:

```text
INT8, FP32-before-INT8, mixed FP16/INT8, and MMSE-11 were faster but failed
replay geometry with quantized/steppy path or lane outputs.
```

### 6. Validate Replay Geometry Before Road Use

Use replay to prove the UI/model path:

```bash
tools/rk3588/run_replay_rknn_qt_bench.sh --demo --start 60
```

This bench must block recorded model output:

```text
modelV2
drivingModelData
cameraOdometry
```

Then local RKNN `modeld` must publish fresh `modelV2`, and Qt should draw path,
lanes, road edges, and lead from that fresh NPU output.

Replay caveat:

```text
Replay is good for visual geometry and message plumbing.
Replay p99 can be worse than live camera p99.
Do not optimize only against replay p99.
```

### 7. Validate Live Camera Timing Separately

Current spike-hardened defaults:

```bash
RKNN_DISABLE_GC=1
RKNN_MODEL_TASKSET_CORES=4-7
RKNN_TIMING_LOG_EVERY=0
RKNN_STAGE_TIMING_LOG_EVERY=0
```

Performance lock target:

```text
A55: 1800000
A76: 2208000
DMC: 2112000000
GPU: 1000000000
NPU: 1000000000
```

Current validated live result after spike hardening:

```text
live /dev/video11, 1000 samples:
  p50: 45.164 ms
  p95: 50.418 ms
  p99: 50.778 ms
  max: 51.396 ms
  over60: 0
  over70: 0
```

This is lean live mode (`webcamerad`, `modeld`, `calibrationd`), not road-test
approval.

### 8. Only After This, Test Full Runtime

Still required before driving:

```text
full manager + UI contention
Panda/CAN availability
real vehicle interface
real road calibration
planner/control behavior
thermal stability over longer runs
logging and recovery behavior
```

## Files To Use

Essential files:

```text
AI/PORTING_GUIDE.md
AI/current.md
AI/pipeline.md
AI/Omniscient/pipeline.md
AI/status.md
AI/decisions.md
AI/memory.md
AI/questions.md
```

Hardware/camera references:

```text
AI/Omniscient_Orange_Pi_5.md
AI/MX415_PIPELINE.md
AI/imx415_probe_latest.md
AI/imx415_controls_latest.md
root imx415/
```

Repo architecture references:

```text
AI/sunnypilot.md
AI/Omniscient/THE_OMNISCIENT.md
AI/Omniscient/architecture/
AI/Omniscient/current/runtime-entrypoints.md
```

Historical/research references:

```text
AI/commit.md
AI/roadmap.md
AI/BRAIN.md
AI/rk3588.md
AI/step.md
```

Raw/archive files:

```text
AI/ramdom.md
AI/repomix.md
AI/Omniscient/current/repomix.md
AI/backups/
```

Use raw/archive files only with targeted `rg`.

## Candidate Simplification Later

Do not delete now. Suggested future cleanup:

```text
Keep active:
  PORTING_GUIDE.md, README.md, current.md, pipeline.md, status.md,
  memory.md, questions.md, decisions.md, Omniscient/pipeline.md

Move to AI/archive/ later:
  vscode_shutdown_checkpoint.md
  ramdom.md
  older one-off probe/control notes after their facts are summarized
  duplicated old status sections

Keep but mark reference:
  BRAIN.md
  roadmap.md
  rk3588.md
  MX415_PIPELINE.md
  Omniscient_Orange_Pi_5.md
  sunnypilot.md
  commit.md
```

Reason:

```text
The AI should learn from a small active set first, then use larger history only
when a specific question needs it.
```

## Hard Rules For Future Agents

```text
Do not trade away safety, validation, calibration, Panda/control checks, or
logging to reduce code size.

Do not make RKNN/INT8/zero-copy default unless replay geometry and live timing
both pass.

Do not assume replay p99 equals live p99.

Do not use another camera node or generic webcam discovery as default unless the
hardware target changes.

Do not bypass calibration gating to make overlays look good.
```
