# New Fork Orange Pi 5 Port Pipeline

Current reference for this repo's completed-to-date port:

```text
AI/Omniscient/pipeline.md
```

The final target in this file should be read as a fresh-fork execution plan.
For the current `sunnypilot-pc` checkout, the active safe RKNN defaults are
`RKNN_CPP_PACK=1`, `RKNN_VISION_CORE=NPU_CORE_0_1_2`, and
`RKNN_POLICY_CORE=NPU_CORE_0`.

Need to tell AI what the mission is? -> port.md
Need to know what step to run next? -> pipeline.md
Need final target picture? -> bottom of pipeline.md

Use this file as the execution order for a new sunnypilot/openpilot/comma-style fork.

The goal is to work the way this repo was brought up:

```text
read AI knowledge
-> edit locally
-> run local syntax/static checks
-> sync or copy to Orange Pi
-> SSH into Orange Pi
-> run the smallest live test
-> read logs/errors
-> fix one thing
-> repeat
-> only then move to the next phase
```

Do not jump straight to the final RKNN diagram below. The final diagram is the target, not the first task.

## Board Connection Variables

Set these for the new fork/session before running commands:

```bash
OPI_HOST=d@orangepi.local
OPI_REPO=/home/d/sunnypilot-pc
LOCAL_REPO=/home/d/sunnypilot-pc
```

If the board uses a different user, host, or path, change only these values:

```bash
OPI_HOST=orangepi@192.168.x.x
OPI_REPO=/home/orangepi/openpilot
LOCAL_REPO=/path/to/new/fork
```

## Phase 0: Read Context

Before changing code in a new fork, read:

```text
AI/memory.md
AI/questions.md
AI/decisions.md
AI/commit.md
AI/port/port.md
AI/port/pipeline.md
```

Then inspect the fork's actual code. Do not assume file paths or model backends are identical.

## Phase 1: Boot, Camera, Process Baseline

Purpose:

```text
Make the comma-first fork start on Orange Pi/Linux SBC with one road camera.
Do not add RKNN yet.
Do not optimize yet.
```

Target runtime:

```bash
USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1
```

First local edit targets:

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

Local check after each focused edit:

```bash
python3 -m py_compile system/manager/process_config.py tools/webcam/camerad.py tools/webcam/camera.py selfdrive/selfdrived/selfdrived.py selfdrive/locationd/locationd.py selfdrive/modeld/modeld.py
git diff --check
```

If a file does not exist in the fork, inspect the equivalent file instead. Do not create unnecessary compatibility layers just to match this repo's paths.

Sync/copy to Orange Pi:

```bash
rsync -az --delete \
  --exclude='.git/' \
  --exclude='.venv/' \
  --exclude='__pycache__/' \
  "$LOCAL_REPO/" "$OPI_HOST:$OPI_REPO/"
```

SSH into Orange Pi:

```bash
ssh "$OPI_HOST"
cd "$OPI_REPO"
```

Board-side first checks:

```bash
git status --short || true
python3 -m py_compile system/manager/process_config.py tools/webcam/camerad.py tools/webcam/camera.py selfdrive/selfdrived/selfdrived.py selfdrive/locationd/locationd.py selfdrive/modeld/modeld.py
```

If the board uses a project venv:

```bash
.venv/bin/python -m py_compile system/manager/process_config.py tools/webcam/camerad.py tools/webcam/camera.py selfdrive/selfdrived/selfdrived.py selfdrive/locationd/locationd.py selfdrive/modeld/modeld.py
```

Board camera proof before manager:

```bash
v4l2-ctl -d /dev/video11 --list-formats-ext
v4l2-ctl -d /dev/video11 --get-fmt-video
v4l2-ctl -d /dev/video11 --get-parm
```

If `v4l2-ctl` is missing, install/use it only after confirming with the user or use the fork's existing camera probe. Do not switch to another camera node unless the hardware plan changes.

Board first live process test:

```bash
USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1 \
PYTHONPATH="$PWD" \
.venv/bin/python -m tools.webcam.camerad
```

Expected Phase 1 proof:

```text
/dev/video11 opens
roadCameraState publishes
VisionIPC VISION_STREAM_ROAD publishes
modeld can connect to the road stream or fails clearly with "model backend porting needed"
driver camera / driver monitoring do not block startup with NO_DM=1
```

If it fails:

```text
copy the exact error
identify the failing subsystem: process config, camera, dependency, modeld, UI, calibration
fix only that subsystem
rerun local checks
sync again
SSH again
rerun the same smallest live test
```

## Phase 2: Stabilize And Measure

Purpose:

```text
Keep the Phase 1 stack alive long enough to know what actually fails.
Do not add RKNN yet.
Do not lower rates unless logs prove overload.
```

Typical board loop:

```bash
ssh "$OPI_HOST"
cd "$OPI_REPO"
USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1 \
PYTHONPATH="$PWD" \
.venv/bin/python -m tools.webcam.camerad
```

In another SSH session, run the smallest consumer that exists in the fork:

```bash
ssh "$OPI_HOST"
cd "$OPI_REPO"
USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1 \
PYTHONPATH="$PWD" \
.venv/bin/python -m selfdrive.modeld.modeld
```

If the fork has a controlled runner, use it. If it does not, do not invent a large manager wrapper first; start the smallest processes needed to prove the failing link.

Add/log these measurements when possible:

```text
camera open result
camera format / stride / FPS
roadCameraState frame id and timestamp cadence
VisionIPC send/receive success
modeld receive frame id and latency
model backend selected or missing
modelV2 publish or clear model-backend failure
UI road image visible or exact UI failure
```

Allowed fixes:

```text
missing Python dependency or built extension
wrong PYTHONPATH / venv invocation
process selection starts unwanted comma-only services
NO_DM still lets driver monitoring block startup
camera FPS/format request is wrong for /dev/video11
modeld error message is unclear
```

Temporary rate reductions are allowed only after logs prove overload:

```text
model loop rate
modelV2 / drivingModelData rate
cameraOdometry / livePose / longitudinalPlan rate
selfdrived loop rate
alternate-frame model eval skip
```

Record why any temporary rate reduction was needed in `AI/decisions.md`.

## Phase 3: Create Orange Pi RKNN Backend

Purpose:

```text
Create RKNN support from scratch for a comma-first fork.
Do not "enable RKNN" as if the fork already knows it.
```

Preconditions:

```text
Phase 1 boot/camera/process baseline works
Phase 2 logs are stable enough to diagnose model/runtime failures
/dev/video11 real IMX415 frames reach modeld
the current modeld parser/fill_model_msg contract is understood
```

Implementation order:

```text
1. Identify active modeld process and model artifacts.
2. Decide where RKNN artifacts will live.
3. Convert/generate driving_vision.rknn and driving_policy.rknn outside the first boot patch.
4. Add RKNN metadata generation/checking.
5. Add explicit env gate only after backend code exists:
   OPENPILOT_MODELD_BACKEND=rknn or USE_RKNN=1
6. Import rknnlite only inside that explicit RKNN path.
7. Add clear failure messages for missing rknnlite, missing .rknn files, bad core masks, bad metadata, or bad tensor layout.
8. Add finite-output and max-abs sanity checks.
9. Add timing logs for preprocess, vision, policy, and total model execution.
10. Compare saved real IMX415-frame preprocessing and outputs before trusting live overlays.
```

Do not claim RKNN works until:

```text
it runs on the Orange Pi
it uses real /dev/video11 frames
it publishes sane modelV2 / drivingModelData / cameraOdometry
timing logs are visible
fallback or clean failure exists
```

## Phase 4: Final Target Pipeline

Only after Phases 1-3 work should the new fork aim for the final pipeline below.

# Current Final RK3588 Pipeline Target

This is the target path for a fresh fork. In this checkout, the current
road-candidate model artifacts are FP16 `_rk3588.rknn` files, and the current
safety-first core policy is all-core vision with core0 policy.

Measured live IMX415 RKNN result on Orange Pi:

```text
cpp_remap preprocess avg:       3.325 ms
RKNN vision avg:               23.601 ms
RKNN policy avg:                2.329 ms
preprocess + vision + policy:  29.255 ms avg
p95:                           30.379 ms
```

```text
/dev/video11
    |
    |-- Sony IMX415 through RKISP/RKCIF
    |-- validated format: 1280x720 NV12
    |-- one-plane tight NV12 payload
    |-- bytesused / sizeimage: 1382400 bytes
    |-- kernel stream test: about 30 FPS
    |
    v
tools/webcam/imx415_camera.py
CameraAuto -> CameraV4L2NV12
    |
    |-- V4L2 mmap capture
    |-- requests 1280x720 NV12
    |-- validates tight NV12 frame size
    |-- active runtime is copy-first, not full zero-copy
    |
    v
tools/webcam/camerad.py
    |
    |-- IMX415_CAMERA_FPS=30
    |-- WEBCAM_VIPC_BUFFERS=40
    |-- publishes VisionIPC VISION_STREAM_ROAD
    `-- publishes cereal roadCameraState
    |
    +-------------------------------------------------------------+
    |                                                             |
    v                                                             v
selfdrive/modeld/modeld.py                               Qt CameraWidget
    |                                                     receives VISION_STREAM_ROAD
    |                                                             |
    |                                                             v
    |                                                     road image display
    |
    v
modeld preprocessing
RKNN_PREPROCESS_BACKEND=cpp_remap
    |
    |-- C++ calibrated bilinear homography
    |-- projection-keyed remap/source-index/weight tables
    |-- tables rebuild only when projection/frame layout changes
    |-- copy-first VisionIPC input
    |
    v
512x256 model input
two-frame temporal buffer
    |
    v
RKNN driving model path
    |
    |-- enabled by:
    |   OPENPILOT_MODELD_BACKEND=rknn
    |   or USE_RKNN=1
    |
    |-- models:
    |   selfdrive/modeld/models/driving_vision_rk3588.rknn
    |   selfdrive/modeld/models/driving_policy_rk3588.rknn
    |
    |-- NPU core policy:
    |   RKNN_CPP_PACK=1
    |   RKNN_VISION_CORE=NPU_CORE_0_1_2
    |   RKNN_POLICY_CORE=NPU_CORE_0
    |
    |-- tensor settings:
    |   RKNN_VISION_LAYOUT=nhwc
    |   RKNN_INPUT_DTYPE=float16
    |
    `-- output checks:
        finite values
        non-empty outputs
        max-abs sanity limits
    |
    v
generated split RKNN metadata
    |
    |-- driving_vision_metadata.pkl
    |   - vision output shape: (1,1576)
    |   - hidden_state slice: 1064:1576
    |
    `-- driving_policy_metadata.pkl
        - policy output shape: (1,1000)
        - plan: 0:990
        - desire_state: 990:998
        - desired_curvature: 998:1000
    |
    v
selfdrive/modeld/parse_model_outputs.py
    |
    v
selfdrive/modeld/fill_model_msg.py
    |
    |-- publishes modelV2
    |-- publishes drivingModelData
    `-- publishes cameraOdometry
    |
    +-------------------------------------------------------------+
    |                                                             |
    v                                                             v
Qt ModelRenderer                                      Driving/control consumers
    |                                                 |
    |-- lane lines                                   |-- plannerd
    |-- road edges                                   |   - polls modelV2
    |-- predicted path                               |   - publishes longitudinalPlan
    `-- radar-fused lead markers                     |   - publishes driverAssistance
    |                                                 |
    v                                                 |-- radard
AnnotatedCameraWidget                                |   - polls modelV2
    |                                                 |   - publishes radarState
    v                                                 |
Road image + AI overlays + HUD                       |-- calibrationd / locationd
                                                      |   - poll cameraOdometry
                                                      |   - publish liveCalibration / livePose
                                                      |
                                                      |-- selfdrived
                                                      |   - watches modelV2, camera, Panda, controls
                                                      |
                                                      `-- controlsd
                                                          - reads modelV2.action.desiredCurvature
                                                          - reads longitudinalPlan
                                                          - publishes carControl / controlsState
                                                              |
                                                              v
                                                          selfdrive/car/card.py
                                                              |
                                                              |-- CI.apply(carControl, carControlSP)
                                                              `-- publishes sendcan
                                                                  |
                                                                  v
                                                              selfdrive/pandad native
                                                                  |
                                                                  |-- subscribes sendcan
                                                                  |-- panda->can_send(...)
                                                                  |-- publishes can / pandaStates
                                                                  |
                                                                  v
                                                              Panda / CAN bus
                                                                  |
                                                                  v
                                                              Vehicle actuators
```

Current status:

```text
FINAL ACTIVE MODEL PATH: /dev/video11 -> CameraV4L2NV12 -> VisionIPC copy-first
                         -> cpp_remap -> RKNN vision all-core / policy core0
                         -> modelV2/drivingModelData/cameraOdometry

UNDER-30 MS TARGET:      passed on average at 29.255 ms

UI PROOF:               live camera + HUD + predicted-path overlay shown
                         on the Orange Pi bench screenshot

NOT CLAIMED HERE:       full zero-copy model runtime, RGA preprocess runtime,
                         replay validation, or physical Panda/CAN actuation


                         Confirmed the final path:/dev/video11
  -> CameraV4L2NV12
  -> VisionIPC copy-first
  -> cpp_remap preprocess
  -> RKNN vision all-core / policy core0
  -> modelV2 / drivingModelData / cameraOdometry
  -> Qt overlays

Ran the live RKNN test on Orange Pi.
Confirmed /dev/video11 native V4L2 NV12 works.
Confirmed RKNN loads with:preprocess=cpp_remap
vision_core=NPU_CORE_0_1_2
policy_core=NPU_CORE_0
layout=nhwc
dtype=float16

Headless RKNN path stayed fast:preprocess: ~3.3 ms
vision:     ~21-24 ms
policy:     ~1.7-2.7 ms
total:      around 29 ms average
