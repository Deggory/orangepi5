# COMMIT.MD - Orange Pi 5 / RK3588 Commit Reference

Version: 2.0
Status: Ordered branch-history reference
Repository: `/home/d/sunnypilot-pc`
Branch: `master-rk3588`
Target hardware: Orange Pi 5 / RK3588 / Sony IMX415 road camera
Last organized: 2026-07-04

This file explains what the `master-rk3588` branch changed, why the major commits matter, and what should be preserved when continuing the Orange Pi 5 port.

It consolidates the earlier `AI/commit.md` notes and the pasted `RK3588 Port Analysis` attachment. Exact file behavior must still be verified against current source before code edits.

---

# Latest Working State - 2026-07-04

Checkpoint:

- Orange Pi 5 / RK3588 / IMX415 live hardware validation was completed on
  `d@192.168.1.44`.
- `AI/Omniscient/pipeline.md` is the full Stage 1-19 handoff and new-repo
  porting guide. It now includes the hardware SSH session, camera fixes,
  modeld optimizations, measured stage timing, validation ledger, Super AI
  Prompt, and the full commit chain from `83b9b126` down to `f9ee8eae` plus
  upstream sunnypilot context.
- Active runtime remains FP16 RKNN split vision/policy with copy-first IMX415
  V4L2 NV12 transport, but the capture/modeld path has been tightened.

Current safe defaults:

```text
USE_WEBCAM=1
ROAD_CAM=11
NO_DM=1
IMX415_CAMERA_BACKEND=v4l2_nv12
IMX415_CAMERA_FPS=30
IMX415_V4L2_BUFFERS=3
OPENPILOT_MODELD_BACKEND=rknn
RKNN_PREPROCESS_BACKEND=cpp_remap
RKNN_CPP_PACK=1
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
RKNN_DISABLE_GC=1
RKNN_MODEL_TASKSET_CORES=4-7
RK3588_LOCK_PERFORMANCE=1
RKNN_DUPLICATE_CURRENT_FRAME=0
RKNN_TIMING_LOG_EVERY=0
RKNN_STAGE_TIMING_LOG_EVERY=0
```

Current validation facts:

```text
PASS: board SSH verified at d@192.168.1.44
PASS: /dev/video11 native 1280x720 NV12 capture
PASS: RKISP needs 3 total buffers for solid 30 FPS; 2 buffers drops to 15 FPS
PASS: select() before DQBUF reduces copy/validate/requeue from ~0.73ms to ~0.15ms
PASS: RKISP V4L2 kernel timestamps are always zero on this kernel
PASS: CameraV4L2NV12 copy-first VisionIPC producer
PASS: FP16 RKNN vision/policy artifacts load and publish fresh modelV2
PASS: inputs_pass_through enabled for persistent vision/policy RKNN inputs
PASS: pre-allocated RKNN output buffers reduce output copy to ~0.013ms
PASS: OpenCL preprocessing KeyError fixed by using dynamic vision input keys
PASS: cpp_remap preprocessing active and measured at about 3.5ms
PASS: live /dev/video11 RKNN timing validated with no over60/over70 spikes
```

Current timing / stage state:

```text
Live /dev/video11 after spike hardening:
  samples: 1000
  p50:     45.164 ms
  p95:     50.418 ms
  p99:     50.778 ms
  max:     51.396 ms
  over60:  0
  over70:  0

First stage timing, live /dev/video11 cpp_remap:
  vision_input_pack:     ~1.67 ms
  cpp_remap preprocess:  ~3.5 ms
  vision NPU:            ~36 ms, about 80% of total
  policy NPU:            ~2.7 ms
  output copies:         ~0.013 ms each
  total:                 ~45 ms

Conclusion:
  NPU vision inference is the bottleneck. Meaningful next speed levers are
  model recompile/off-device model work, OpenCL GPU preprocessing benchmark,
  NEON/ring-buffer cleanup in CPU pack, or async overlap experiments.
```

Boundary:

```text
This checkpoint still does not prove Panda/CAN actuation.
Do not road-test until live camera/model timing, calibration, overlays, full
manager/UI/Panda/CAN contention, vehicle safety path, and thermal soak are
validated on target hardware.
```

---

# Previous Working State - 2026-07-03

Checkpoint:

- Orange Pi 5 / RK3588 / IMX415 port is documented end-to-end in
  `AI/PORTING_GUIDE.md`, `AI/pipeline.md`, and `AI/Omniscient/pipeline.md`.
- Active runtime is FP16 RKNN split vision/policy with copy-first IMX415
  V4L2 NV12 camera transport.
- RKNN spike hardening is now part of the active default: RKNN auto-GC off,
  `modeld` pinned to A76 cores `4-7`, and optional RK3588 performance locks.
- Backup checkpoint:
  `AI/backups/rknn-spike-hardening-checkpoint-20260703-181956.patch`.
- Active model files are:
  - `selfdrive/modeld/models/driving_vision_rk3588.rknn`
  - `selfdrive/modeld/models/driving_policy_rk3588.rknn`

Current safe defaults:

```text
USE_WEBCAM=1
ROAD_CAM=11
NO_DM=1
IMX415_CAMERA_BACKEND=v4l2_nv12
IMX415_CAMERA_FPS=30
OPENPILOT_MODELD_BACKEND=rknn
RKNN_PREPROCESS_BACKEND=cpp_remap
RKNN_CPP_PACK=1
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
RKNN_DISABLE_GC=1
RKNN_MODEL_TASKSET_CORES=4-7
RK3588_LOCK_PERFORMANCE=1
RKNN_DUPLICATE_CURRENT_FRAME=0
RKNN_TIMING_LOG_EVERY=0
RKNN_STAGE_TIMING_LOG_EVERY=0
```

Current validation facts:

```text
PASS: /dev/video11 native 1280x720 NV12 capture
PASS: CameraV4L2NV12 copy-first VisionIPC producer
PASS: FP16 RKNN vision/policy artifacts load and publish fresh modelV2
PASS: cpp_remap preprocessing active and fast
PASS: C++ NHWC float16 pack path with RKNN_CPP_PACK=1
PASS: Qt replay and headless replay publish fresh RKNN modelV2
PASS: safety-first core default selected from longer replay spike tests
PASS: live /dev/video11 RKNN timing validated with no over60/over70 spikes
PASS: top-level AI docs now point future agents to the simplified port guide
```

Current timing / spike state:

```text
Headless replay after spike hardening:
  p50:     45.658 ms
  p95:     49.909 ms
  p99:     59.705 ms
  max:     60.996 ms

Live /dev/video11 after spike hardening:
  samples: 1000
  p50:     45.164 ms
  p95:     50.418 ms
  p99:     50.778 ms
  max:     51.396 ms
  over60:  0
  over70:  0

Conclusion:
  live camera timing is much better than replay timing; replay/injection load
  was a major p99 tail source. Next validation is full manager/UI/Panda/CAN
  and real calibration/control, not another lean live p99 proof.
```

Rejected paths:

```text
INT8 normal / FP32-before-INT8 / 300-sample INT8 / MMSE-11:
  fast but not geometry-correct enough; not road-valid.

Current-artifact NCHW/uint8 runtime swaps:
  failed replay geometry; not a safe drop-in.

fd-only external VisionIPC:
  UI proof exists, but modeld/RKNN direct-fd runtime is not active.
```

Superseded validation:

```bash
cd /home/d/sunnypilot-pc
tools/rk3588/setup_orangepi_env.sh
tools/rk3588/run_live_rknn_spike_test.sh
```

2026-07-03 result after spike hardening:

```text
live /dev/video11 p50 45.164 ms, p95 50.418 ms, p99 50.778 ms, max 51.396 ms
over60/over70: 0
```

Boundary:

```text
This checkpoint does not prove Panda/CAN actuation.
Do not road-test until live camera/model timing, calibration, overlays, and
vehicle safety path are validated on target hardware.
```

---

# Previous Backup Point - 2026-06-28

Checkpoint:

- RK3588 RKNN/OpenCL/UI pipeline backup before full Orange Pi repo sync.
- Verified sync backup tag: `backup/rk3588-orange-pi-sync-20260628`.
- Tag target after final note commit: current `master-rk3588` HEAD.

Audit before commit:

```text
PASS: git diff --check
PASS: Python syntax/compile checks for changed modeld, webcam, controls, car/card, selfdrived, locationd, RK3588 tools
PASS: shell syntax for RK3588 replay/performance scripts
PASS: static source-chain audit for modeld -> modelV2 -> planning/control -> card -> sendcan -> pandad/Panda
BLOCKED: local SCons dry-run because this PC lacks qmake
```

What this backup point contains:

```text
RKNN modeld env-gated backend
OpenCL preprocessing fix/logging
C++ preprocessing backend, still env-gated
RKNN model files replacing ONNX model files
IMX415 V4L2 NV12 camera path and fast producer updates
Guarded DMA-BUF / VisionIPC external-fd / UI EGLImage work
RK3588 tools, probes, replay bench scripts, and hardware performance scripts
Updated AI pipeline/status/memory docs
```

Operational caveat:

```text
This backup point proves source wiring and local syntax/static checks.
It does not prove physical Panda/CAN actuation.
Run Orange Pi build/live validation after sync.
```

Follow-up:

```text
After checksum verification confirmed the Orange Pi working tree matched the local repo,
the backup tag `backup/rk3588-orange-pi-sync-20260628` was created to mark this stable restore point.
```

---

# 0. Current Local Backup Point - 2026-06-27

Checkpoint:

- RKNN FP16 NPU proof and fastest first core-policy checkpoint.

Current model artifact state:

- Deleted from working model folder:
  - `selfdrive/modeld/models/driving_vision.onnx`
  - `selfdrive/modeld/models/driving_policy.onnx`
  - `selfdrive/modeld/models/dmonitoring_model.onnx`
- Added for first RKNN target:
  - `selfdrive/modeld/models/driving_vision.rknn`
  - `selfdrive/modeld/models/driving_policy.rknn`
  - `tools/rk3588/probe_split_rknn_fp16.py`

Orange Pi proof:

- `driving_vision.rknn` and `driving_policy.rknn` load and run on RK3588 NPU.
- RKNNLite/API/runtime: `2.3.2`.
- RKNN driver: `0.9.7`.
- NPU/DMC locked: `1000000000` / `2112000000`.
- Random FP16 output checks were finite.

Measured fastest first sequential policy:

- `RKNN_VISION_CORE=NPU_CORE_0`
- `RKNN_POLICY_CORE=NPU_CORE_0`
- Vision NHWC: about `22.70 ms`.
- Policy: about `1.60 ms`.
- Sequential total: about `24.30 ms`.

## 2026-06-28 cpp_remap Default Commit Notes

Change set to commit:

```text
selfdrive/modeld/modeld.py
selfdrive/modeld/models/commonmodel.cc
selfdrive/modeld/models/commonmodel.h
selfdrive/modeld/models/commonmodel.pxd
selfdrive/modeld/models/commonmodel_pyx.pyx
tools/webcam/imx415_camera.py
AI/*.md curated memory updates
```

Core behavior:

```text
RKNN_PREPROCESS_BACKEND defaults to cpp_remap for RKNN modeld.
RKNN_PREPROCESS_BACKEND=opencl remains explicit fallback.
RKNN_CPU_PREPROCESS=1 still selects python_cpu smoke path.
```

Measured result:

```text
old cpp total:       38.779 ms
OpenCL total:        37.293 ms
cpp_remap total:     29.255 ms avg
cpp_remap p95:       30.379 ms
preprocess only:      3.325 ms avg
```

Board proof:

```text
Orange Pi py_compile passed.
Orange Pi modeld default smoke logged preprocess=cpp_remap.
Orange Pi selfdrive/ui/ui rebuilt.
Live UI screenshot proof: /tmp/openpilot_cpp_remap_visible.png
```

Next step:

- Implement explicit/env-gated Python RKNN modeld path using core0/core0, finite-output checks, timing logs, and Tinygrad fallback before any C++/Cython production runner work.

---

# 1. Prime Finding

`master-rk3588` is primarily a generic Linux / Orange Pi 5 bring-up branch.

It is not yet a full RK3588 NPU production branch.

The branch mainly does this:

```text
OpenPilot/Sunnypilot
-> remove comma-hardware startup assumptions
-> add webcam/V4L2 camera support
-> allow no IMU and no driver camera
-> adapt camera geometry for 1280x720 IMX415-style input
-> adapt UI for a small display
-> reduce workload for RK3588-class hardware
-> run on Orange Pi 5 as a development platform
```

The branch does not yet prove:

```text
driving_vision.rknn
driving_policy.rknn
C++ RKNN runner
NPU core assignment
RGA / DMA-BUF zero-copy camera path
20 Hz production-quality model output
```

---

# 2. Branch Identity

Known branch facts from previous local review:

```text
Repository:      sunnypilot-pc
Local path:      /home/d/sunnypilot-pc
Branch:          master-rk3588
Remote branch:   origin/master-rk3588
Known HEAD:      3ad69b20b2c38172ea24c8388354ee95eca8412a
Known HEAD msg:  fix(lon): Change LEAD_DANGER_FACTOR
Author reviewed: mx <599590980@qq.com>
Target:          Orange Pi 5 / RK3588 / IMX415
```

Comparison note:

```text
origin/master = 5c12a7cf
comparison:    origin/master..master-rk3588
merge base:    e15974345bd41b6f9577afc03cc670280275a0b3
```

Important interpretation:

`origin/master` had a much larger and newer history than `master-rk3588` at the time of review. The raw file diff is therefore noisy. The meaningful Orange Pi 5 evidence is the small `master-rk3588` side commit chain.

Useful command:

```bash
git log --reverse --date=short --pretty=format:'%h %ad %an %s' origin/master..master-rk3588
```

---

# 3. Ordered Commit Timeline

Core timeline from the reviewed branch:

| Date | Commit | Message | Main Meaning |
|---|---:|---|---|
| 2025-03-15 | `f9ee8eae` | Remove PNG files from Git LFS tracking | Make UI/assets available without fragile LFS setup. |
| 2025-04-26 | `95af03c0` | feat(camera): Change camera focal | First camera intrinsic move toward normal 720p geometry. |
| 2025-07-12 | `b51be4e2` | feat(selfdrive): Make op run | Foundational Linux/Orange Pi bring-up commit. |
| 2025-07-12 | `6e91b9c2` | feat(tools): Support old local route | Local route/log tooling support. |
| 2025-07-12 | `cab810f0` | fix(tools): Fix tools | Tool fixes for webcam and route workflows. |
| 2025-07-12 | `28b99cc2` | feat(lon): Opt lon control | Longitudinal tuning, not RK3588 hardware enablement. |
| 2025-07-13 | `f39cc16f` | feat(more): Adapter to rk3588 | Broad RK3588 workload/rate adaptation. |
| 2025-07-13 | `bf3f07e7` | feat(ui): Adapter ui size to 800x400 | Small-display UI adaptation. |
| 2025-07-13 | `ddf8fa49` | fix(lon): Opt lon ctrl | More longitudinal tuning. |
| 2025-07-13 | `4c65f7d6` | chore(readme): Update readme | RK3588 branch documentation. |
| 2025-07-13 | `306a880c` | feat(locationd): Allow no imu | Bring-up without a physical comma-style IMU. |
| 2025-07-13 | `712bcb2b` | feat(camera): Change camera focal to imx415 | Final reviewed IMX415 focal config. |
| 2025-07-20 | `3ad69b20` | fix(lon): Change LEAD_DANGER_FACTOR | Final known tuning commit in this branch snapshot. |

Most important commit:

```text
b51be4e2 feat(selfdrive): Make op run
```

Most important final-state commit:

```text
3ad69b20 fix(lon): Change LEAD_DANGER_FACTOR
```

---

# 4. Commit-By-Commit Engineering Meaning

## 4.1 `f9ee8eae` - Remove PNG Files From Git LFS Tracking

Purpose:

- Makes image assets real repository files instead of Git LFS pointer placeholders.
- Reduces first-run failure risk on SBC setups where Git LFS may not be installed or configured.

Likely affected areas:

```text
.gitattributes
selfdrive/assets/images/*
selfdrive/assets/offroad/*
selfdrive/assets/training/*
sunnypilot/selfdrive/assets/offroad/*
tools/bodyteleop/static/poster.png
tools/cabana/assets/cabana-icon.png
```

Orange Pi value:

- Helps UI/offroad/training assets render correctly on a fresh Orange Pi checkout.
- No direct runtime performance benefit.

## 4.2 `95af03c0` - First Camera Focal Change

Purpose:

- Starts adapting camera geometry away from comma camera defaults.

Reviewed direction:

```text
old-ish assumption: 1928x1208, focal around 2648
new-ish assumption: 1280x720, focal around 1095
```

Orange Pi value:

- Moves projection/warp assumptions closer to common 720p camera input.

Caution:

- This is not yet the final IMX415 calibration. It is an intermediate step.

## 4.3 `b51be4e2` - Make Op Run

This is the foundational commit.

High-level purpose:

```text
manager starts
-> required comma hardware is missing
-> process failures would normally stop OpenPilot
-> branch relaxes hardware assumptions so sunnypilot can run on Linux SBC hardware
```

Important affected areas:

```text
selfdrive/locationd/locationd.py
selfdrive/modeld/modeld.py
selfdrive/modeld/dmonitoringmodeld.py
selfdrive/modeld/SConscript
tools/webcam/camera.py
tools/webcam/camerad.py
selfdrive/selfdrived/selfdrived.py
system/manager/process_config.py
```

### Locationd / Sensors

Purpose:

- Allows operation when standard comma-style sensors are not present.
- Helps when Orange Pi lacks an integrated IMU/GPS/sensor stack.

Risk:

- "Starts without sensors" is not the same as "localization is production-valid."

### Modeld / Driver Monitoring

Purpose:

- Allows model processes to run without the normal comma camera topology.
- Reduces dependency on road+wide+driver camera assumptions.

Orange Pi value:

- Enables single road-camera bring-up with `USE_WEBCAM` / webcam-style camera input.

### Webcam Camera Path

Purpose:

- Adds a normal Linux camera path using `/dev/video*`.
- Allows devices such as:

```text
/dev/video0
/dev/video1
/dev/video11
```

Common reviewed environment:

```bash
export USE_WEBCAM=1
export ROAD_CAM=11
export NO_DM=1
```

For `ROAD_CAM=11`, the branch constructs:

```text
/dev/video11
```

### Process Config

Purpose:

- Starts a smaller set of processes that can survive on generic Linux/Orange Pi hardware.
- Avoids blocking on missing driver camera / sensor assumptions during bring-up.

Bottom line:

This commit is the reason the branch can boot into a usable Orange Pi development environment.

## 4.4 `6e91b9c2` - Support Old Local Route

Purpose:

- Allows local logs/routes to be opened by route and analysis tools.

Orange Pi value:

- Useful for recorded Orange Pi drives and offline debugging.
- Not a runtime camera/model optimization.

## 4.5 `cab810f0` - Fix Tools

Purpose:

- Fixes/debugs local tools around webcam route workflows.
- Previous notes mention `uiview.py`, local PlotJuggler support, and route tooling.

Orange Pi value:

- Improves developer workflow while validating camera and model output.

## 4.6 `28b99cc2` - Opt Longitudinal Control

Purpose:

- Changes longitudinal tuning values such as cruise behavior, following time, stopping distance, acceleration, and MPC-related factors.

Orange Pi value:

- Not an RK3588 hardware adaptation.
- Keep separate from camera/model/NPU bring-up.

Caution:

- Longitudinal behavior is safety-sensitive. Do not treat this as performance tuning for RK3588.

## 4.7 `f39cc16f` - Adapter To RK3588

Purpose:

- Broadly adapts runtime workload to RK3588 constraints.

Key reviewed changes:

```text
model period:        0.05 s -> 0.10 s
model output:        20 Hz  -> 10 Hz
cameraOdometry:      20 Hz  -> 10 Hz
livePose:            20 Hz  -> 10 Hz
radarState:          20 Hz  -> 10 Hz
longitudinalPlan:    20 Hz  -> 10 Hz
selfdrived:          100 Hz -> 50 Hz
```

Important model behavior:

```python
prepare_only = prepare_only or run_count % 2 == 0
```

Meaning:

- The camera may still publish frames around 20 Hz.
- Heavy model inference / model outputs are reduced to around 10 Hz.

Orange Pi value:

- Probably the biggest reason the branch fits within RK3588 CPU/GPU limits.

Caution:

- 10 Hz model output adds latency and lowers temporal resolution.
- It is acceptable for bring-up, but 20 Hz is preferable for production-quality control if RKNN/NPU performance allows it.

## 4.8 `bf3f07e7` - Adapter UI Size To 800x400

Purpose:

- Rescales the Qt UI for a small Orange Pi dashboard display.

Reviewed result:

```text
small-display target: roughly 800x400 / 800x420
```

Orange Pi value:

- Makes the UI usable on a small connected display.

Caution:

- The UI is not fully responsive.
- Earlier notes mention first-run Training Guide layout/clickability issues.

## 4.9 `ddf8fa49` - Additional Longitudinal Control Tuning

Purpose:

- Further longitudinal tuning after the branch already ran on RK3588.

Reviewed examples:

```text
separate reference/safety distances
stopping distance around 6 m
maximum acceleration around 2.0 m/s^2
```

Caution:

- Keep this separate from the Orange Pi hardware port.
- Do not use longitudinal edits to hide perception/model latency problems.

## 4.10 `4c65f7d6` - README Update

Purpose:

- Documents the RK3588 branch and bring-up workflow.

Reviewed content themes:

```text
openpilot-rk branding
OpenCL
camera calibration
NO_DM
small-display notes
```

Orange Pi value:

- Helpful branch documentation.
- No direct runtime effect.

## 4.11 `306a880c` - Allow No IMU

Purpose:

- Allows operation without CAN yaw-rate or supported physical IMU input.

Reviewed behavior:

```text
NO_IMU=1
```

Orange Pi value:

- Helps generic Orange Pi hardware start without a comma-style sensor stack.

Caution:

- Removing IMU requirements is a bring-up allowance, not proof of production localization quality.

## 4.12 `712bcb2b` - Change Camera Focal To IMX415

Purpose:

- Final reviewed IMX415 camera intrinsic step.

Reviewed setting:

```text
resolution: 1280x720
fx:         900
fy:         900
cx:         640
cy:         360
```

Orange Pi value:

- Gives the single road-camera path a plausible IMX415 geometry.

Caution:

- IMX415 is only the sensor.
- Correct intrinsics depend on lens, crop, ISP scaling, mounting and final capture mode.
- `focal=900` must be validated/calibrated on the actual camera/lens.

## 4.13 `3ad69b20` - Change LEAD_DANGER_FACTOR

Purpose:

- Final known branch tuning commit.

Reviewed change:

```text
LEAD_DANGER_FACTOR: 0.95 -> 0.85
```

Caution:

- This is longitudinal/planning behavior, not RK3588 hardware enablement.
- Verify downstream safety impact before carrying it forward.

---

# 5. Resulting Runtime Architecture

Reviewed branch pipeline:

```text
IMX415 or USB/V4L2 camera
-> OpenCV VideoCapture / PyAV
-> 1280x720 at around 20 FPS
-> MJPEG or camera frame decoded to BGR
-> software BGR to NV12 conversion
-> bytes copy
-> VisionIPC
-> OpenCL loadyuv + transform
-> Tinygrad vision model
-> Tinygrad policy model
-> modelV2 / cameraOdometry
-> planner
-> controls
-> Qt UI
```

This is useful for:

```text
Orange Pi 5
IMX415 camera
Linux V4L2
single road-camera model pipeline
generic display
development and bench validation
```

It is not yet the desired production pipeline:

```text
IMX415
-> MIPI CSI
-> RKISP
-> NV12 / NV12M
-> VisionIPC copy-first path
-> later DMA-BUF zero-copy
-> RKNN NPU vision/policy inference
-> modelV2 / drivingModelData / cameraOdometry
```

---

# 6. What Is Genuinely Good For Orange Pi 5

## 6.1 Removes Comma Hardware Dependency

The branch can use a normal Linux video device and VisionIPC instead of comma-native camera hardware.

Useful environment:

```bash
USE_WEBCAM=1
ROAD_CAM=11
NO_DM=1
NO_IMU=1
```

## 6.2 Enables Single Road-Camera Bring-Up

Driver monitoring and extra camera expectations can be disabled or bypassed for early Orange Pi validation.

This matches the current project target:

```text
single IMX415 road camera
no wide camera
no driver camera for first milestone
no stereo/side cameras
```

## 6.3 Keeps OpenCL Preprocessing

The branch did not simply replace model preprocessing with slow Python math. It keeps the OpenCL load/transform path available.

Reviewed build direction:

```text
old: LLVM=1
new: GPU=1
```

This gives the Mali GPU a possible acceleration path if the correct OpenCL stack is available.

## 6.4 Reduces Load Enough To Run

The 10 Hz model/output cadence and lower process rates reduce CPU/GPU load substantially.

This is helpful for first boot, but should not be confused with production timing.

## 6.5 Provides Small Display UI Work

The UI is scaled for small Orange Pi-style displays.

This is useful for bench work and in-car display experiments, even if it needs later responsive cleanup.

---

# 7. Important Limitations

## 7.1 Not A True RK3588 NPU Port

Reviewed branch still loads Tinygrad model artifacts:

```text
driving_vision_tinygrad.pkl
driving_policy_tinygrad.pkl
```

The review found no implemented:

```text
RKNN runtime
.rknn model execution
RKNN vision runner
RKNN policy runner
C++ RKNN runner
NPU core assignment
RK3588 6-TOPS NPU use
```

## 7.2 No RGA Or Zero-Copy Camera Capture

Reviewed camera path:

```text
camera / MJPEG
-> OpenCV BGR frame
-> PyAV VideoFrame
-> NV12 NumPy buffer
-> bytes copy
-> VisionIPC
```

Missing production target:

```text
RKISP NV12 / NV12M
-> DMA-BUF
-> RGA / hardware resize path
-> VisionIPC
-> RKNN NPU
```

## 7.3 10 Hz Model Output Adds Latency

Running model inference/output at 10 Hz means one new model result about every 100 ms, before camera, preprocessing, planning, and actuation delays.

Earlier notes mention the branch increasing extra steering-delay estimate from about `0.2` to `0.3` seconds. That can compensate timing numerically, but it does not restore lost perception temporal resolution.

## 7.4 Camera Calibration Is Hard-Coded

Reviewed IMX415 defaults:

```text
1280x720
fx/fy = 900
cx/cy = 640/360
```

Risk if wrong:

```text
incorrect lane-line position
incorrect path projection
UI path misalignment
wrong geometric warp
reduced model accuracy
```

## 7.5 Some Safety Checks Were Weakened For Bring-Up

The branch allows driver monitoring to be disabled, removes physical IMU requirements, and suppresses some missing-sensor behavior.

This helps the software start. It does not prove safety, localization, or driver monitoring readiness.

---

# 8. Preserve When Editing This Branch

Preserve these branch-specific assumptions unless intentionally replacing them with a better validated Orange Pi implementation:

```text
USE_WEBCAM / webcam camera path
ROAD_CAM -> /dev/videoX mapping
single road-camera bring-up
NO_DM support
NO_IMU support
1280x720 camera geometry
focal 900.0 IMX415 provisional config
800x400-ish UI support
reduced workload/cadence as bring-up fallback
local route / PlotJuggler tooling support
```

Do not preserve these as final production truth without validation:

```text
10 Hz model output as the final target
OpenCV/PyAV copy-heavy camera path
hard-coded IMX415 focal 900.0
disabled driver monitoring for production driving
missing IMU behavior as final localization design
longitudinal tuning changes without safety review
```

---

# 9. Correct Next Direction

The branch gives a working development base. The next RK3588 production direction is:

```text
1. Keep current Linux/Orange Pi bootability.
2. Validate IMX415 V4L2 native NV12/NV12M capture.
3. Replace copy-heavy webcam path with a copy-first native V4L2 path.
4. Add RKNN backend behind an explicit env/param gate.
5. Run driving_vision.rknn and driving_policy.rknn on NPU.
6. Keep ONNX/Tinygrad fallback.
7. Slice outputs only by metadata .pkl files.
8. Validate finite outputs before publish.
9. Compare RKNN against ONNX/Tinygrad on real captured frames.
10. Only then revisit C++/Cython runner and DMA-BUF zero-copy.
```

Important combined roadmap judgment:

```text
Use cwal1220/openpilot_rk3588 branch codex/rk3588-orangepi5-port
as the practical Orange Pi 5 bring-up reference.

Use kommuai/bukapilot branch 18-6-26
as the production RKNN validation/hardening reference.

Use this master-rk3588 commit analysis
as the local branch-history reference for what this checkout already did.
```

---

# 10. Source Notes

This file consolidates:

- original `AI/commit.md` branch notes
- the pasted `RK3588 Port Analysis` attachment added on 2026-06-25
- memory notes in `AI/memory.md`
- branch-roadmap context in `AI/roadmap.md`

The pasted analysis was previously appended as a full second document. It has now been folded into this ordered reference to avoid duplicate/conflicting structure.

Final one-line summary:

```text
master-rk3588 makes sunnypilot run on Orange Pi 5-style Linux hardware; it is the bring-up base, not yet the final RKNN NPU production port.
```

---

# 11. Local Backup Checkpoint - 2026-06-26

Checkpoint name:

```text
imx415-copy-first-visionipc-20260626-213456
```

Backup patch:

```text
AI/backups/imx415-copy-first-visionipc-20260626-213456.patch
```

Validated result:

```text
IMX415 /dev/video11
-> RKISP/V4L2 native 1280x720 NV12
-> Python V4L2 mmap CameraV4L2NV12
-> tight NV12 bytes
-> VisionIPC VISION_STREAM_ROAD
-> roadCameraState
```

Orange Pi direct producer validation:

```text
IMX415_CAMERA_FPS=30
steady interval about 33.33 ms
producer FPS about 30.00
bytesused 1382400
copy/validate/requeue about 0.33-0.35 ms after warmup
```

Outcome:

```text
The copy-first /dev/video11 -> VisionIPC -> roadCameraState milestone is successful.
It did not break manager startup or HDMI UI launch in the tested Orange Pi session.
DMA-BUF/EGLImage/RKNN are still future work, not part of this checkpoint.
Next validation target is consumer-side timing: VisionIPC receive, UI paint, modeld consume, modelV2 publish, and planner consume.
```

---

# 12. Local Backup Checkpoint - 2026-06-27

Checkpoint name:

```text
imx415-dmabuf-export-copyfirst-20260627-003021
```

Backup patch:

```text
AI/backups/imx415-dmabuf-export-copyfirst-20260627-003021.patch
```

Validated result:

```text
IMX415 /dev/video11
-> RKISP/V4L2 native 1280x720 NV12
-> Python V4L2 mmap CameraV4L2NV12
-> tight NV12 bytes
-> VisionIPC VISION_STREAM_ROAD
-> roadCameraState
```

DMA-BUF status at this checkpoint:

```text
DONE: V4L2 capture buffers export DMA-BUF fds with VIDIOC_EXPBUF.
DONE: Export probe logged fds [11, 13, 15, 17] on Orange Pi.
NOT DONE: VisionIPC external-fd transport.
NOT DONE: UI EGLImage import.
NOT DONE: RKNN direct fd/direct-memory input.
```

Important boundary:

```text
The active runtime path is still copy-first.
DMA-BUF is validated only at the producer/export boundary.
This is the backup point before implementing external-fd VisionIPC/EGLImage work.
```

---

# 13. Local Backup Checkpoint - 2026-06-27 Direct UI Retry

Checkpoint name:

```text
imx415-current-status-dmabuf-retry-ui-direct-20260627-035345
```

Backup patch:

```text
AI/backups/imx415-current-status-dmabuf-retry-ui-direct-20260627-035345.patch
```

Validated result:

```text
/dev/video11 is 1280x720 one-plane NV12.
DMA-BUF export retry succeeded again.
Exported fds observed: [11, 13, 15, 17].
Camera stream stayed near 30 FPS.
copy/validate/requeue after warmup was about 0.33-0.35 ms.
```

Runtime result:

```text
Direct webcamerad launch is running.
Direct selfdrive/ui/ui launch is running.
IMX415 stream is active.
/tmp/visionipc_camerad exists.
```

Boundary:

```text
The working runtime is still copy-first.
Zero-copy is not active.
VisionIPC external-fd buffers, UI EGLImage import, and RKNN direct fd input remain future work.
Manager automatic child startup for webcamerad/UI is still not fixed.
```

---

# 14. Local Backup Checkpoint - 2026-06-27 VisionIPC External-Fd Foundation

Checkpoint name:

```text
imx415-visionipc-external-fd-20260627
```

Backup patch:

```text
AI/backups/imx415-visionipc-external-fd-20260627.patch
```

Implemented result:

```text
V4L2 DMA-BUF fd
-> external-fd-backed VisionBuf
-> VisionIPC startup fd handoff
-> per-frame buffer index + timestamps
```

Validation:

```text
Orange Pi build passed:
scons -u msgq_repo/msgq/visionipc/visionipc_pyx.so

External fd VisionIPC unit test passed:
.venv/bin/python -m pytest -q msgq_repo/msgq/visionipc/tests/test_visionipc.py::TestVisionIpc::test_send_external_buffer_index

/dev/video11 external-fd producer smoke test passed:
exported fds [11, 13, 15, 17], 1280x720 one-plane NV12, bytesused 1382400.
```

Important finding:

```text
The RKISP DMA-BUF fd exports, but CPU mmap() on that fd fails.
This makes the future path fd-only: UI must use EGLImage and modeld/RKNN must use fd/direct-memory import.
```

Boundary:

```text
Copy-first VisionIPC is still the stable fallback.
External fd mode is guarded by IMX415_VIPC_EXTERNAL_FDS=1.
UI EGLImage import is not done.
modeld/RKNN direct fd input is not done.
Consumer ACK/release for safe V4L2 QBUF lifetime is not done.
```
## 2026-07-03 RKNN spike-hardening backup point

Checkpoint:

- `rknn-spike-hardening-20260703`
- Backup patch: `AI/backups/rknn-spike-hardening-checkpoint-20260703-181956.patch`

Scope:

- `selfdrive/modeld/modeld.py`
- `tools/rk3588/run_replay_rknn_qt_bench.sh`
- `tools/rk3588/run_live_rknn_spike_test.sh`
- `tools/rk3588/run_live_webcam_rknn.py`
- `tools/rk3588/setup_orangepi_env.sh`
- AI memory/status/pipeline docs

What changed:

- RKNN `modeld` disables Python auto-GC by default (`RKNN_DISABLE_GC=1`) with
  optional `RKNN_GC_COLLECT_EVERY`.
- RK3588 live/replay helpers pin `modeld` to A76 big cores `4-7`.
- RK3588 helpers can apply CPU/DMC/GPU/NPU performance locks.
- Generated Orange Pi env now records the spike-hardening defaults.
- Replay helper no longer forces a bad Xauthority path.

Orange Pi validation:

- Manual `rk3588_performance.sh --apply --report` locked:
  A55 `1800000`, A76 `2208000`, DMC `2112000000`, GPU `1000000000`, NPU `1000000000`.
- Headless replay after hardening:
  p50 `45.658 ms`, p95 `49.909 ms`, p99 `59.705 ms`, max `60.996 ms`.
- Live `/dev/video11` 1000-sample run after hardening:
  p50 `45.164 ms`, p95 `50.418 ms`, p99 `50.778 ms`, max `51.396 ms`, over60/over70 `0`.
- `modeld` affinity changed from `0-7` to `4-7`.

Notes:

- This is a runtime timing checkpoint, not road-test approval.
- Full manager/UI/Panda/CAN and real-road calibration still need validation.

---
