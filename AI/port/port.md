# VS Code AI Prompt: First Orange Pi 5 Fork Port Step

You are working on a fresh sunnypilot/openpilot/comma-style fork. Assume it was made for comma 3/3X hardware first, not Orange Pi 5, and assume it knows nothing about RKNN unless the source already proves otherwise. Your first job is to make the fork boot and stay alive on Orange Pi 5 / RK3588 with one Sony IMX415 road camera.

Do not start with RKNN, DMA-BUF, C++ preprocessing, UI polish, control tuning, or Panda/CAN changes. First port the boot/camera/process baseline.

Before changing code, read the existing project knowledge files first:

```text
AI/memory.md
AI/questions.md
AI/decisions.md
AI/commit.md
```

Then read these focused port files:

```text
AI/port/port.md
AI/port/pipeline.md
```

`AI/port/memory.md`, `AI/port/decisions.md`, and `AI/port/questions.md` are only pointers back to the main project files. Do not duplicate durable knowledge in the port folder.

Follow `AI/port/pipeline.md` in order. It describes the edit locally -> sync to Orange Pi -> SSH -> run the smallest live test -> read logs -> fix -> repeat loop. Do not skip straight to the final RKNN target diagram.

## Target Baseline

Make this runtime mode possible:

```bash
USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1
```

Meaning:

```text
Board: Orange Pi 5 / RK3588
Road camera: Sony IMX415
Camera node: /dev/video11
Mode: one road camera only
Driver camera: disabled for first bring-up
Driver monitoring: disabled for first bring-up
```

## First Thing To Look For

Before editing, inspect these files in the new fork:

```text
system/manager/process_config.py
tools/webcam/camera.py
tools/webcam/camerad.py
selfdrive/selfdrived/selfdrived.py
selfdrive/locationd/locationd.py
selfdrive/modeld/modeld.py
selfdrive/modeld/dmonitoringmodeld.py
selfdrive/modeld/models/
cereal/services.py
common/realtime.py
```

Do not assume the new user knows this repo's old history. Instead, look for whether the new fork already has these Orange Pi bring-up behaviors:

```text
manager has a USE_WEBCAM switch
USE_WEBCAM starts tools.webcam.camerad instead of native camerad
tools.webcam.camerad reads ROAD_CAM and opens /dev/video${ROAD_CAM}
ROAD_CAM=11 can open /dev/video11 for the IMX415 road camera
the first bring-up can run with only roadCameraState
NO_DM=1 disables driverCameraState requirements
NO_DM=1 disables dmonitoringmodeld / dmonitoringd requirements
selfdrived does not block startup on missing driver monitoring in NO_DM mode
selfdrived does not block bench startup on missing GPS/accelerometer/gyroscope
locationd can run without a comma-style IMU for first bench bring-up
modeld can connect to webcam camerad's road VisionIPC stream
modeld does not assume comma 3X hardware-only model runtime when running on Orange Pi
modeld fails clearly if no usable non-comma model backend/artifacts exist yet
RKNN/NPU is treated as new future work, not as something the fresh fork already knows
PC/SBC mode disables comma-only services that fail without comma hardware
```

If those behaviors are missing, add them first. Only after the app can start should you add RK3588 workload reductions such as lower model rate, lower message rates, or alternate-frame model skipping.

## First Thing To Change

Implement the smallest patch that lets manager start on Orange Pi/Linux SBC with one `/dev/video11` road camera.

Required first changes:

```text
1. Add/verify USE_WEBCAM process selection.
2. Make manager start tools.webcam.camerad when USE_WEBCAM=1.
3. Make tools/webcam/camerad.py open /dev/video${ROAD_CAM}, with ROAD_CAM=11 supported.
4. Add/verify NO_DM=1 so driverCameraState, dmonitoringmodeld, dmonitoringd, and driverMonitoringState do not block first bring-up.
5. Relax selfdrived startup checks so missing driver camera, driver monitoring, GPS, accelerometer, and gyroscope do not stop bench startup in NO_DM / SBC mode.
6. Relax locationd enough for no comma-style IMU during first bench bring-up.
7. Verify modeld can consume the road VisionIPC stream from webcam camerad.
8. Make modeld avoid silent comma-hardware-only assumptions on Orange Pi.
9. Disable comma-only services on PC/SBC if they fail without comma hardware and are not required for first camera/model/UI bring-up.
```

Expected result:

```text
manager starts
webcamerad starts
/dev/video11 opens
roadCameraState publishes
VisionIPC VISION_STREAM_ROAD publishes
modeld can connect to the road stream
modeld either uses an existing non-comma backend/artifact path or exits with a clear message that model backend porting is still needed
UI can show the road camera path later
```

## What Not To Change Yet

Do not change these in the first patch unless the boot/camera/process baseline already works:

```text
RKNN model runner
driving_vision.rknn / driving_policy.rknn
cpp_remap preprocessing
DMA-BUF / external fd VisionIPC
RGA
Panda/CAN safety path
planner/control tuning
longitudinal tuning
UI redesign
camera intrinsics beyond the minimum needed for /dev/video11 bring-up
```

## Model Backend Rule For A Comma-First Fresh Fork

A fresh sunnypilot/openpilot/comma-style fork is usually designed around comma 3/3X assumptions: TICI hardware, Qualcomm/SNPE/thneed/tinygrad paths, comma camera topology, and model artifacts chosen for that platform. It does not automatically know Orange Pi CPU, Mali GPU, or RK3588 NPU. It probably does not know RKNN at all.

Do not make model loading depend on guessed Orange Pi hardware.

Use this rule:

```text
Phase 1 model goal:
  Prove camera -> VisionIPC -> modeld connection.
  Do not require RKNN.
  Do not pretend the comma 3X model runtime automatically works on Orange Pi.

Phase 1 safe default:
  Keep the fork's existing model code as unchanged as possible.
  If the fork already has a PC/non-TICI path, use it only as a bring-up path.
  If the fork only has comma 3X/TICI-specific runtime, do not fake it.
  Add a clear message that says model backend porting is still needed for Orange Pi.
  The app should fail clearly instead of crashing mysteriously or silently choosing the wrong runtime.

Never silently select RKNN/NPU in Phase 1.
```

Before changing model loading, make the agent inspect:

```text
selfdrive/modeld/modeld.py
selfdrive/modeld/models/
selfdrive/modeld/runners/
sunnypilot/modeld_v2/        if the fork has it
sunnypilot/models/helpers.py if the fork has it
system/manager/process_config.py modeld process selection
```

Look for:

```text
Which model process actually starts?
Which model artifacts exist: .pkl, .onnx, .thneed, .dlc, .rknn?
Which environment variables select backend/runtime?
Is modeld hardcoded for TICI/comma 3X?
Does non-TICI modeld exist at all?
Does non-TICI modeld force CPU/LLVM, GPU/OpenCL, tinygrad, ONNX, SNPE, or something else?
Does the fork have fallback behavior if model files/runtime are missing?
```

Only after Phase 1 starts should the agent add hardware discovery for stability and future work:

```text
CPU:
  detect RK3588 big/little cores later for scheduling, not for first model load

GPU:
  check OpenCL/Mali availability before using GPU/OpenCL as a required path
  if OpenCL fails, keep a clear fallback or fail-fast message

NPU:
  do not assume the fork has NPU/RKNN code
  record whether the Orange Pi has RKNN runtime available for future backend work
  leave actual RKNN model loading for the later "create RKNN backend" phase
```

RKNN is not a switch to enable in a normal comma-first fork. It is a new backend to create later.

Future RKNN backend knobs may eventually look like this, but only after the backend exists:

```text
OPENPILOT_MODELD_BACKEND=rknn
USE_RKNN=1
RKNN_PREPROCESS_BACKEND=cpp_remap
RKNN_VISION_CORE=NPU_CORE_0
RKNN_POLICY_CORE=NPU_CORE_0
```

Do not add or use those in Phase 1. A comma-first fork will not have these concepts until you implement them.

## Prompt Version Of The Old Branch Work

Use this as the coding prompt for the first port phase:

```text
Port Phase 1: Make the fork run on Orange Pi/Linux SBC.

Goal:
  Start manager, webcamerad, modeld, and the road-camera path with:
  USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1

In process_config.py:
  - Add a USE_WEBCAM switch.
  - When USE_WEBCAM=1, start tools.webcam.camerad.
  - Add a NO_DM switch.
  - When NO_DM=1, do not require driver-camera or driver-monitoring processes.
  - Disable or gate comma-only services that fail on PC/SBC hardware and are not needed for first camera/model/UI bring-up.

In tools/webcam/camera.py and tools/webcam/camerad.py:
  - Add or verify a Linux /dev/video* camera path.
  - Read ROAD_CAM from the environment.
  - Open /dev/video${ROAD_CAM}; for this project ROAD_CAM=11 means /dev/video11.
  - Support one road camera first.
  - Publish roadCameraState.
  - Publish VisionIPC VISION_STREAM_ROAD.
  - Convert frames to the format expected by VisionIPC/modeld.

In selfdrive/selfdrived/selfdrived.py:
  - Allow a road-camera-only startup path.
  - When NO_DM=1, skip driver-monitoring events/checks that would block startup.
  - Do not block bench startup on missing GPS, accelerometer, or gyroscope.

In selfdrive/locationd/locationd.py:
  - Relax the comma-style accelerometer/gyroscope dependency for first bench bring-up.
  - Let locationd run with the available car/camera odometry inputs enough to keep the stack alive.

In selfdrive/modeld/modeld.py:
  - Verify modeld can connect to webcam camerad's road VisionIPC stream.
  - Assume the fork may only know comma 3X/TICI model runtime.
  - Do not guess CPU/GPU/NPU. Inspect the model artifacts and backend selector first.
  - If a PC/non-TICI path already exists, use it only as the first bring-up path.
  - If the model cannot load on Orange Pi, fail with a clear message naming that Orange Pi model backend porting is still needed.
  - Do not add RKNN here. The fork does not know RKNN yet; that is later backend work.

Do not add RKNN, DMA-BUF, RGA, cpp_remap, Panda/CAN changes, UI redesign, or control tuning in Phase 1.
```

Use this as the coding prompt only after Phase 1 starts successfully.

Phase 2 means "make the Orange Pi bring-up stable enough to measure." It does not mean RKNN. It does not mean speed tuning first.

```text
Port Phase 2: Stabilize and measure the Orange Pi bring-up.

Goal:
  Keep the Phase 1 stack alive long enough to see what actually fails or overloads.

Required Phase 2 checks:
  - Confirm Phase 1 starts.
  - Confirm /dev/video11 publishes road frames.
  - Confirm modeld connects to the road stream.
  - Confirm UI can show the road camera if UI is part of the test.
  - Confirm missing dependencies/build outputs are named clearly.
  - Confirm logs show whether failures are camera, modeld, UI, calibration, planner, or dependency problems.
  - Add timing/logging around camera publish, VisionIPC receive, modeld receive, model publish, and UI paint if possible.

Allowed Phase 2 fixes:
  - Fix missing Python imports or built extension outputs needed for startup.
  - Fix process selection so only the intended bring-up processes run.
  - Fix camera cadence only after checking actual FPS and dropped frames.
  - Add clear logging for model backend missing/unsupported on Orange Pi.
  - Add hardware discovery logs for CPU/GPU/NPU availability, but do not make model loading depend on guessed hardware.

Only if measured overload proves it is necessary:
  - Lower model cycle timing as a temporary bring-up compromise.
  - Lower modelV2 / drivingModelData output rate as a temporary bring-up compromise.
  - Lower cameraOdometry / livePose / longitudinalPlan rates only if needed for stability.
  - Lower selfdrived loop rate only if the fork needs that workload reduction.
  - Add alternate-frame model evaluation skipping only as a temporary performance compromise.

Before any rate reduction:
  - Record the log symptom that proves it is needed.
  - Keep the change easy to revert.
  - Do not hide a broken model backend by lowering rates.
```

Use this as the coding prompt only after Phase 2 is stable and the Orange Pi model runtime is being ported from scratch:

```text
Port Phase 3: Create a new RKNN/NPU model backend for Orange Pi.

Assume the original fork does not know RKNN.
Do not "enable RKNN"; implement a new backend.
Do not auto-detect and silently switch to the new backend.
Add an explicit gate only after the backend code exists, such as:
  OPENPILOT_MODELD_BACKEND=rknn
  or USE_RKNN=1

Before writing the backend:
  - Study the current fork's modeld input/output contract.
  - Identify the active model process and parser/fill_model_msg path.
  - Identify the model artifacts the fork currently ships.
  - Decide where RKNN artifacts will live.
  - Decide how vision output feeds policy input.
  - Decide how policy output maps into the existing parser.

When creating the backend:
  - Add rknnlite.api import only inside the explicit RKNN path.
  - Add clear error messages if rknnlite is missing.
  - Add driving_vision.rknn and driving_policy.rknn only when the models are converted and validated.
  - Add or generate split metadata that matches parser expectations.
  - Confirm input layout: NHWC/NCHW, dtype, tensor shape.
  - Confirm preprocessing parity on saved real IMX415 frames.
  - Add finite-output and max-abs sanity checks.
  - Add timing logs for preprocess, vision, policy, and total model execution.
  - Keep the old backend fallback if it exists, or keep a clean failure path.

Do not claim RKNN works until it runs on Orange Pi with real /dev/video11 frames and publishes sane model messages.
```

So the first-port rule is:

```text
First port the boot/camera/process support behaviors listed above.
Only after it starts, stabilize and measure the Orange Pi bring-up.
Only after that, create a new RKNN/NPU model backend behind an explicit gate.
```

## Validation For The First Patch

After editing, run the narrowest useful checks available in the fork:

```bash
python3 -m py_compile system/manager/process_config.py tools/webcam/camerad.py tools/webcam/camera.py selfdrive/selfdrived/selfdrived.py selfdrive/locationd/locationd.py selfdrive/modeld/modeld.py
git diff --check
```

On Orange Pi 5, the first real runtime check should prove:

```bash
USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1
```

with `/dev/video11` publishing road camera frames before any RKNN work begins.

Use `AI/port/pipeline.md` only as the final target reference. Do not try to implement the whole final pipeline in the first patch.
