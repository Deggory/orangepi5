# Orange Pi 5 RK3588 Pipeline Handoff

Status: current handoff for the `sunnypilot-pc` Orange Pi 5 / RK3588 /
IMX415 / RKNN work. Last updated 2026-07-05.

Purpose: a new person or new repo should be able to read this file and understand
what was changed, why it was changed, what is fast already, what is still risky,
and what steps to follow to port sunnypilot to Orange Pi 5 / RK3588 / IMX415.

Safety note: this is not road-test approval. Live `/dev/video11` RKNN timing is
now validated in lean mode, but Panda/CAN actuation, full manager/UI contention,
real-road calibration, and real-road overlay/control behavior still need
target-hardware validation before driving.

## Latest Checkpoint - 2026-07-05 Access + Model Sanity

This checkpoint does not change the validated FP16 RKNN pipeline. It records the
latest access/model sanity facts so future agents do not confuse an SSH auth
problem with a camera or model failure.

```text
Pi network:
  orangepi.local answered ping at 192.168.1.103 with 0% packet loss

SSH:
  d@orangepi.local reached sshd but failed auth
  d@192.168.1.44 reached sshd but failed auth
  error: Permission denied (publickey,password)

Interpretation:
  Remote checks are currently blocked by SSH auth from this host.
  This is not evidence that the Pi, IMX415, RKISP, or /dev/video11 failed.

Active model dtype:
  driving_vision_rk3588.rknn and driving_policy_rk3588.rknn are the active
  non-quantized FP16 RKNN baseline, not INT8.
  INT8/MMSE remains research-only until replay geometry parity is solved.
```

## Previous Checkpoint - 2026-07-04 Camera + modeld Optimization Session

This is the current backup point.

What changed 2026-07-04:

```text
Camera (tools/webcam/imx415_camera.py):
  select() before DQBUF replaces sleep(0.001) busy-poll
  Buffer count default 4 -> 3 (2 causes RKISP ping-pong starvation = 15 FPS)
  select() added to read_external_frames() as well
  Redundant validate_tight_nv12 removed from camerad.camera_runner for V4L2 path

modeld (selfdrive/modeld/modeld.py AND openpilot/selfdrive/modeld/modeld.py):
  inputs_pass_through=[1,1] added to vision inference (nhwc+fp16 path)
  policy inputs_pass_through changed from [0]*n to [1]*n
  Pre-allocated _vision_out_buf and _policy_out_buf in RKNNModelRuntime
  OpenCL path KeyError bug fixed: hardcoded 'input_imgs' key replaced with
    vision_input_key / vision_big_input_key to support all model naming schemes

Hardware confirmed on d@192.168.1.44:
  board: orangepi / RK3588 aarch64 / kernel 6.1.0-1025-rockchip
  /dev/video11 solid 30 FPS with 3 buffers (was dropping to 15 FPS with 2)
  copy/validate/requeue: 0.15 ms after warmup (was 0.73 ms with busy-poll)
  RKNN pipeline: webcamerad + modeld + calibrationd all alive
```

First-ever measured stage timing breakdown (cpp_remap, live /dev/video11):

```text
vision_input_pack_ms:    1.670  (C++ NHWC float16 pack, dominant CPU stage)
vision_output_copy_ms:   0.013  (pre-allocated output buffer copy)
vision_parse_ms:         0.398  (parse_vision_outputs)
feature_buffer_update_ms:0.059  (hidden_state roll into full_features_buffer)
policy_input_pack_ms:    0.071  (policy float16 cast)
policy_output_copy_ms:   0.012  (pre-allocated output buffer copy)
policy_parse_ms:         0.156  (parse_rknn_policy_outputs)
prev_curv_update_ms:     0.011  (prev_desired_curv roll)
All Python overhead:     ~2.4 ms total
preprocess (cpp_remap):  ~3.5 ms
vision NPU:              ~36 ms
policy NPU:              ~2.7 ms
--- Total ---            ~45 ms  (matches measured p50 = 45.164 ms)
```

---

## Previous Checkpoint - 2026-07-03 RKNN Spike Hardening

This was the backup point before the 2026-07-04 session.

What changed:

```text
RKNN modeld:
  RKNN_DISABLE_GC=1 by default for RKNN runs
  RKNN_GC_COLLECT_EVERY optional manual collection interval

RK3588 helper scripts:
  RKNN_MODEL_TASKSET_CORES=4-7 pins modeld to A76 big cores
  RK3588_LOCK_PERFORMANCE can apply CPU/DMC/GPU/NPU governor locks
  replay/live helpers keep safety-first NPU cores:
    RKNN_VISION_CORE=NPU_CORE_0_1_2
    RKNN_POLICY_CORE=NPU_CORE_0

Orange Pi env:
  records GC/taskset/performance-lock defaults

Display launch:
  Xauthority selection is conditional; the script no longer forces a bad
  /run/user/1000/gdm/Xauthority path.
```

Why:

```text
The slightly faster split-core median was a trap.
Driving needs stable p95/p99/max timing, not the prettiest p50.

Likely avoidable spike sources:
  Python auto-GC pauses
  Linux moving modeld away from big cores
  DMC/NPU/GPU/CPU frequency scaling
  replay/UI/injection load
```

Validated on Orange Pi:

```text
Manual performance lock:
  A55: 1800000
  A76: 2208000
  DMC: 2112000000
  GPU: 1000000000
  NPU: 1000000000

Headless RKNN replay after hardening:
  model_execution_ms p50: 45.658
  model_execution_ms p95: 49.909
  model_execution_ms p99: 59.705
  model_execution_ms max: 60.996

Live /dev/video11 after hardening, 1000 samples:
  modelExecutionTimeMs p50: 45.164
  modelExecutionTimeMs p95: 50.418
  modelExecutionTimeMs p99: 50.778
  modelExecutionTimeMs max: 51.396
  over60: 0
  over70: 0

Taskset proof:
  modeld affinity changed from 0-7 to 4-7.
```

Interpretation:

```text
Replay p99 is useful but pessimistic.
Live /dev/video11 timing is now controlled around 50-51 ms p99/max in lean mode.
Do not claim road readiness until full manager/UI/Panda/CAN and real-road
calibration are validated.
```

## Top-Level Vision Flow Chart

This is the current practical picture of the IMX415 road camera, VisionIPC,
RKNN model path, and UI overlay path. Read this before the stage history if you
want the system shape first.

```text
/dev/video11
    |
    |  Kernel/media side:
    |  IMX415 sensor -> MIPI/RKCIF/RKISP -> V4L2 video node
    |  Python does not configure RKISP directly.
    |  RKISP is used because /dev/video11 exposes native NV12.
    |
    v
tools/webcam/imx415_camera.py
CameraAuto
    |
    |-- first choice:
    |   CameraV4L2NV12
    |   - V4L2 multiplanar mmap
    |   - uses VIDIOC_QUERYCAP / VIDIOC_S_FMT / REQBUFS / QUERYBUF
    |   - queues buffers with QBUF, receives completed frames with DQBUF
    |   - requests 1280x720 NV12
    |   - validated tight NV12 size: 1382400 bytes
    |   - kernel/user stream test: about 30 FPS
    |   - camera frame period: about 33.33 ms
    |   - copy/validate/requeue after warmup: about 0.33-0.35 ms
    |   - camera capture does not use GPU/OpenCL
    |   - optional timing: IMX415_CAMERA_TIMING=1
    |   - optional frame dumps: IMX415_DUMP_FRAMES_DIR=...
    |   - optional DMA-BUF export probe: IMX415_CAMERA_DMABUF_EXPORT=1
    |   - DMA-BUF export validated with VIDIOC_EXPBUF
    |   - exported fds were seen from /dev/video11, such as [11, 13, 15, 17]
    |   - VisionIPC external-fd producer is guarded behind IMX415_VIPC_EXTERNAL_FDS=1
    |   - UI EGLImage consumer code builds
    |   - on-screen UI EGLImage proof passed when Qt used xcb_egl
    |   - modeld/RKNN direct fd input is not implemented
    |   - safe full runtime remains copy-first, not zero-copy
    |
    `-- fallback only:
        CameraMJPGValidated / CameraMJPG
        - only used if native V4L2 NV12 is unavailable or forced
        - OpenCV captures/decodes MJPG/BGR
        - PyAV converts BGR to NV12
        - validates the same tight NV12 contract
        - slower and less desirable than native V4L2 NV12
    |
    v
tools/webcam/camerad.py
    |
    |-- project road-camera default:
    |   ROAD_CAM=11
    |   camera_device -> /dev/video11
    |
    |-- fast producer mode:
    |   IMX415_CAMERA_FPS=30
    |   WEBCAM_VIPC_BUFFERS=40
    |   timestampSof/timestampEof use monotonic/camera timestamps
    |
    |-- copy-first active runtime:
    |   validate_tight_nv12()
    |   VisionIpcServer.send(...)
    |   cereal PubMaster roadCameraState
    |
    |-- guarded external-fd runtime:
    |   IMX415_VIPC_EXTERNAL_FDS=1
    |   VisionIpcServer.send_buffer_idx(...)
    |   not the default full model runtime
    |
    |-- VisionIPC: VISION_STREAM_ROAD
    `-- cereal: roadCameraState
    |
    +-------------------------------------------------------------+
    |                                                             |
    | raw road image stream                                       | same stream + roadCameraState
    v                                                             v
Qt CameraWidget                                      selfdrive/modeld/modeld.py
receives latest NV12 VisionIPC frame                 receives VisionIPC from "camerad"
    |                                                             |
    |                                                             |-- current active model mode:
    |                                                             |   OPENPILOT_MODELD_BACKEND=rknn
    |                                                             |   or USE_RKNN=1
    |                                                             |
    |                                                             |-- frame handling:
    |                                                             |   VisionBuf.data copy-first input
    |                                                             |   normal/wide stream compatibility
    |                                                             |   fd-only external buffers refused for modeld
    |                                                             |
    v                                                             v
OpenGL NV12 -> RGB display                            cpp_remap preprocessing
GPU is used here for display                          calibrated C++ bilinear homography
not for camera capture                                projection-keyed remap tables
    |                                                             |
    |                                                             v
    |                                                512x256 model input
    |                                                two-frame temporal buffer
    |                                                NCHW uint8 tensor layout before pack
    |                                                             |
    |                                                             v
    |                                                C++ NHWC float16 pack
    |                                                RKNN_CPP_PACK=1
    |                                                reusable output buffers
    |                                                             |
    |                                                             v
    |                                                FP16 RKNN split vision + policy
    |                                                RKNNLite on RK3588 NPU
    |                                                vision: driving_vision_rk3588.rknn
    |                                                policy: driving_policy_rk3588.rknn
    |                                                current safe cores:
    |                                                  RKNN_VISION_CORE=NPU_CORE_0_1_2
    |                                                  RKNN_POLICY_CORE=NPU_CORE_0
    |                                                             |
    |                                                             v
    |                                                vision hidden_state / features_buffer
    |                                                policy inputs:
    |                                                - desire
    |                                                - traffic_convention
    |                                                - lateral_control_params
    |                                                - prev_desired_curv
    |                                                - features_buffer
    |                                                             |
    |                                                             v
    |                                                output slicing using generated metadata
    |                                                finite-output and max-abs checks
    |                                                             |
    |                                                             v
    |                                                parse_model_outputs.py
    |                                                             |
    |                                                             v
    |                                                fill_model_msg.py
    |                                                             |
    |                                                             |-- modelV2
    |                                                             |-- drivingModelData
    |                                                             `-- cameraOdometry
    |                                                             |
    +-------------------------------------------------------------+
                                  |
                                  v
                         Qt ModelRenderer
                                  |
                                  |-- lane lines
                                  |-- road edges
                                  |-- predicted path
                                  `-- radar-fused lead markers
                                  |
                                  v
                         AnnotatedCameraWidget
                                  |
                                  v
                         Road image + AI overlays + HUD
```

What this flow chart means:

```text
Camera capture path:
  RKISP/V4L2/mmap + CPU copy. No GPU.

Display path:
  Qt/OpenGL converts NV12 to RGB and draws the road image. GPU is used here.

Model path:
  copy-first VisionIPC -> cpp_remap CPU preprocessing -> C++ pack ->
  RKNNLite FP16 vision/policy on the RK3588 NPU.

Zero-copy status:
  DMA-BUF export and UI EGLImage proof exist behind guards.
  Full model runtime is still copy-first.
  modeld/RKNN direct fd input is future work.
```

## Start Here - Whole Project Story

This section is the top-level history. Read it first. The later sections explain
each stage in more detail.

### A. The First Repo/Branch Made Sunnypilot Boot On Orange Pi 5

The starting point was not a finished RKNN port. The first useful repo/branch
work was a Linux / Orange Pi 5 bring-up chain on `master-rk3588`. That chain made
openpilot/sunnypilot run far enough on RK3588-class Linux that camera, UI, and
model work could begin.

Read the commit chain like this:

```text
The first repo/branch was a bring-up base.
It made sunnypilot start on Orange Pi-style Linux.
It reduced missing-hardware blockers.
It made the UI roughly fit a small display.
It pointed the camera assumptions toward IMX415.
It did not finish RKNN, native V4L2 NV12, replay validation, or road safety.
```

Commit timeline in understandable format:

| Commit | Plain Meaning | Why It Helped Orange Pi 5 | Preserve / Caution |
|---|---|---|---|
| `f9ee8eae` Remove PNG files from Git LFS tracking | Put important image assets directly in the repo instead of depending on Git LFS pointers. | Fresh Orange Pi checkouts can show UI/offroad/training images without LFS setup failures. | No speed benefit; this is asset reliability. |
| `95af03c0` First camera focal change | Started moving camera geometry away from comma camera assumptions toward 720p-style geometry. | Early step toward using non-comma road-camera input. | Intermediate only; not final IMX415 calibration. |
| `b51be4e2` Make op run | The foundational "make openpilot/sunnypilot run on Linux SBC hardware" commit. | Relaxed enough comma hardware assumptions for manager, camera, model, and process startup work to begin. | Starting without hardware is not the same as validated driving. |
| `6e91b9c2` Support old local route | Made route/log tooling work with older local data. | Useful for offline Orange Pi route debugging and replay-style workflows. | Tooling support, not runtime speed. |
| `cab810f0` Fix tools | Fixed local tools around webcam/route/UI workflows. | Made debugging camera and UI easier during bring-up. | Tooling support, not a driving-behavior change. |
| `28b99cc2` Opt lon control | Changed longitudinal tuning values. | Not an RK3588 hardware enablement commit. | Safety-sensitive; do not mix with camera/RKNN performance work. |
| `f39cc16f` Adapter to rk3588 | Broad RK3588 workload adaptation, including reduced process/model rates. | Helped the branch survive on RK3588 CPU/GPU limits. | Lower rates reduce load but add latency and lower temporal resolution. |
| `bf3f07e7` Adapter UI size to 800x400 | First small-display Qt UI adaptation. | Made UI usable on an Orange Pi dashboard-style display. | Later corrected target to native 800x480; old 800x400 is not final. |
| `ddf8fa49` Opt lon ctrl | More longitudinal tuning. | Not central to Orange Pi camera/RKNN bring-up. | Safety-sensitive; keep separate from hardware acceleration. |
| `4c65f7d6` Update readme | Documented the RK3588 branch direction. | Helped humans understand how to run the branch. | Documentation only. |
| `306a880c` Allow no imu | Allowed startup without the normal comma-style IMU/sensor stack. | Orange Pi bench hardware can start even when comma sensors are missing. | Missing IMU is acceptable for bench bring-up, not final localization proof. |
| `712bcb2b` Change camera focal to imx415 | Pointed camera geometry toward the intended IMX415 road camera. | Connected the branch to the real project camera target. | Still needs real calibration and the later `/dev/video11` V4L2/RKISP work. |
| `3ad69b20` Change LEAD_DANGER_FACTOR | Final known tuning commit in the reviewed branch snapshot. | Marks the reviewed branch endpoint. | Tuning/history commit, not core RKNN or camera transport. |

Most important commit for bootability:

```text
b51be4e2 feat(selfdrive): Make op run
```

Why a new person should care:

```text
Before b51be4e2, the repo is mostly a comma-oriented codebase.
After b51be4e2, the repo can be treated as an Orange Pi Linux bring-up base.
Almost every later project step depends on this bootable/process-starting base.
```

Most important commit for broad RK3588 workload reduction:

```text
f39cc16f feat(more): Adapter to rk3588
```

What it means in plain English:

```text
The branch reduced workload so RK3588 could keep up during bring-up.
The most important behavior was effectively running heavy model outputs at about
10 Hz instead of 20 Hz by preparing/skipping alternate frames.
This helped performance but is not ideal for final driving latency.
```

Most important commit for the first UI adaptation:

```text
bf3f07e7 feat(ui): Adapter ui size to 800x400
```

What happened later:

```text
The first repo targeted an 800x400-ish layout.
Our Orange Pi HDMI panel reported 800x480.
We later corrected the UI/window behavior to native 800x480 fullscreen.
```

Most important commit for the camera direction:

```text
712bcb2b feat(camera): Change camera focal to imx415
```

What happened later:

```text
This commit pointed at IMX415 geometry.
Our later project locked the actual camera target to Sony IMX415 on /dev/video11.
Then we validated native 1280x720 NV12 from the RKISP/RKCIF V4L2 node and built
CameraV4L2NV12 around it.
```

Full branch commit chain (HEAD to oldest, as of 2026-07-04):

```text
83b9b126  docs: keep final rk3588 pipeline only
fdaf127e  docs: record rk3588 pipeline audit
b26b89c1  rk3588: default RKNN modeld to cpp remap preprocess
e40347d0  record rk3588 orange pi backup tag
ed714ba3  record orange pi sync verification
3baabb59  rk3588 rknn modeld backup point
d63d41f7  Checkpoint IMX415 VisionIPC latency path
62571c95  Backup after validated IMX415 NV12 capture
fa592f85  Backup after IMX415 camera wrapper split
87ab3e89  Backup before IMX415 camera transport changes
30714ab3  Bypass intro onboarding screens
3ad69b20  fix(lon): Change LEAD_DANGER_FACTOR
712bcb2b  feat(camera): Change camera focal to imx415
306a880c  feat(locationd): Allow no imu
4c65f7d6  chore(readme): Update readme
ddf8fa49  fix(lon): Opt lon ctrl
bf3f07e7  feat(ui): Adapter ui size to 800x400
95af03c0  feat(camera): Change camera focal
f39cc16f  feat(more): Adapter to rk3588
28b99cc2  feat(lon): Opt lon control
cab810f0  fix(tools): Fix tools
6e91b9c2  feat(tools): Support old local route
b51be4e2  feat(selfdrive): Make op run
f9ee8eae  Remove PNG files from Git LFS tracking
[... upstream sunnypilot history below ...]
```

Prompt for an agent reading this commit chain:

```text
You are reading the original master-rk3588 bring-up commits. Treat them as the
bootable Orange Pi base, not the final RKNN port.

Preserve:
- Linux/Orange Pi manager startup behavior.
- USE_WEBCAM-style camera selection.
- Ability to run with NO_DM=1 for road-camera-only bench work.
- Missing-IMU relaxation for bench bring-up.
- Small-display UI lessons.
- IMX415 camera direction.

Do not assume:
- The first branch already used native /dev/video11 NV12.
- The first branch already used RKNN correctly.
- 800x400 is the final UI target.
- Reduced 10 Hz model output is production-quality.
- Longitudinal tuning commits are safe to modify for performance.
- Booting on Orange Pi equals road-safe driving.

When porting to a new repo, apply the ideas in order:
1. Make manager/process startup work on generic Linux/RK3588.
2. Add explicit camera selection for IMX415 /dev/video11.
3. Keep driver monitoring optional for road-camera-only bench tests.
4. Make UI match the actual HDMI panel.
5. Validate native V4L2 NV12 before optimizing.
6. Add RKNN only behind an explicit gate.
7. Validate replay/live geometry before speed changes.
```

What this first branch did not do:

```text
It did not make a complete RKNN production runner.
It did not prove IMX415 /dev/video11 native NV12 in this checkout.
It did not solve UI native 800x480 fullscreen.
It did not solve RKNN conversion correctness.
It did not prove Panda/CAN actuation.
It was the bootable Orange Pi base, not the finished port.
```

### B. Then We Built A Repo Memory System So Agents Do Not Forget

What we added:

```text
AGENTS.md
AI/memory.md
AI/questions.md
AI/decisions.md
AI/commit.md
AI/sunnypilot.md
AI/MX415_PIPELINE.md
AI/Omniscient/*
```

Why:

```text
This project has many connected hardware, camera, model, UI, replay, and timing
facts. Agents must not rediscover or contradict them every session.
```

Rule:

```text
For repo-understanding questions, check AI/ memory and Omniscient before broad
source search. After answering, update memory/questions/decisions.
```

### C. We Locked The Hardware Plan

Decision:

```text
Road camera is Sony IMX415 on /dev/video11.
The root imx415/ folder is the hardware/device-tree reference.
USE_WEBCAM=1 ROAD_CAM=11 is the baseline.
NO_DM=1 is used for road-camera-only bench runs.
Do not substitute a generic webcam or another /dev/video node by default.
```

Meaning of RKISP:

```text
IMX415 sensor -> MIPI/RKCIF/RKISP kernel media pipeline -> /dev/video11.
The Python camera code does not configure RKISP directly.
It consumes the V4L2 node that RKISP/RKCIF exposes.
```

### D. We Replaced The Slow Generic Webcam Path With Native NV12

Original fallback path:

```text
/dev/videoX -> OpenCV/MJPG -> BGR -> PyAV -> NV12 -> VisionIPC
```

Current active camera path:

```text
/dev/video11 -> V4L2 NV12 mmap -> tight NV12 bytes -> camerad.py -> VisionIPC
```

What we added:

```text
tools/webcam/imx415_camera.py
CameraAuto
CameraV4L2NV12
CameraMJPGValidated fallback
ROAD_CAM default 11
IMX415_CAMERA_FPS default 30
WEBCAM_VIPC_BUFFERS default 40
NV12 validation
camera timing logs
DMA-BUF export probe
guarded external-fd VisionIPC path
```

Camera-side result:

```text
/dev/video11 accepts 1280x720 NV12.
One frame is tight 1382400 bytes.
Camera producer runs about 30 FPS.
Frame period is about 33.33 ms.
V4L2 copy/validate/requeue is about 0.33-0.35 ms after warmup.
Camera capture does not use GPU.
```

### E. We Fixed HDMI/UI Enough To See The System

What the first branch did:

```text
Scaled UI toward an 800x400-ish small display.
```

What we later learned:

```text
Orange Pi HDMI-1 reports native/preferred 800x480@60.11.
GNOME/Mutter/X11 wrapping/scaling could make the UI blurry or incorrectly sized.
```

What we changed:

```text
DEVICE_SCREEN_SIZE moved to 800x480.
Native 800x480 screen match uses frameless fullscreen.
Orange Pi UI window was verified at 800x480+0+0.
Onroad overlay drawing is treated carefully because fake/bench calibration can
make correct data look wrong.
UI HUD gained RKNN timing display when schema/UI are rebuilt.
```

Guardrail:

```text
Do not trust lane/path/road-edge overlay geometry until liveCalibration is
calibrated and the replay/live model data has been validated.
```

### F. We Proved Camera Display And Guarded DMA-BUF UI Import

Stable active display path:

```text
copy-first VisionIPC NV12 -> Qt CameraWidget -> OpenGL NV12-to-RGB shader
```

Guarded proof path:

```text
/dev/video11 VIDIOC_EXPBUF exported fds such as [11, 13, 15, 17].
VisionIPC external-fd buffer support was added behind a guard.
Qt EGLImage import displayed the live IMX415 camera in guarded mode.
```

Important boundary:

```text
External-fd/DMA-BUF is not the default driving path.
modeld/RKNN direct-fd input is not implemented.
V4L2 buffer lifetime still needs a safe consumer release/ACK design.
```

### G. We Added Replay So UI And RKNN Could Be Tested Without Driving

What replay work added:

```text
tools/replay UI helpers
Orange Pi replay build/use
run_replay_overlay_bench-style validation
run_replay_rknn_qt_bench.sh
state injection for Qt onroad replay
blocking recorded modelV2/drivingModelData/cameraOdometry so fresh RKNN modeld
can publish its own model outputs
modelV2 stats collection
headless replay options
Qt replay screenshots for visual checks
```

Why replay matters:

```text
It lets us test:
  UI projection
  modelV2 publishing
  fresh RKNN output replacing recorded model output
  timing HUD
  p50/p95/p99 modelExecutionTime
  geometry sanity before any road use
```

Replay warning:

```text
Replay p99 is not the same as live /dev/video11 p99.
Replay itself may add load or scheduling behavior.
Live camera p99 proof is now done in lean mode:
  p50 45.164 ms, p95 50.418 ms, p99 50.778 ms, max 51.396 ms.
Full manager/UI/Panda/CAN contention is the remaining runtime proof.
```

### H. We Added The First RKNN Runner Inside modeld

What we chose:

```text
Use selfdrive/modeld/modeld.py as the first active RKNN runtime.
Keep it explicit/env-gated with OPENPILOT_MODELD_BACKEND=rknn or USE_RKNN=1.
Use Python RKNNLite first.
Reuse existing parser, hidden-state, policy queue, fill_model_msg, and modelV2
publish path.
Keep Tinygrad fallback only when configured/artifacts allow it.
```

Why not jump straight to a separate production C++ runner:

```text
Correctness was not proven yet.
Camera transport was still being validated.
Model metadata and output slices changed.
It was safer to keep RKNN behind a small modeld gate and preserve openpilot
message contracts.
```

Current runner status:

```text
Active: Python RKNNLite backend in selfdrive/modeld/modeld.py.
Active: C++ cpp_remap preprocessing helper.
Active: C++ NHWC float16 pack helper when RKNN_CPP_PACK=1.
Future: native C++ RKNN API bridge after live p99 source is known.
Future: direct-fd/DMA-BUF RKNN input after buffer lifetime is solved.
```

### I. We Converted Models, Found Bad Artifacts, And Rebuilt Correct FP16

What happened:

```text
Early RKNN artifacts were fast but geometrically wrong.
Some used stale assumptions about input count, hidden state, output slices, or
dtype/layout.
Replay exposed bad path/lane behavior even when the pipeline ran.
```

Correct current-style FP16 artifact flow:

```text
driving_vision.onnx
  -> driving_vision_rk3588.onnx
  -> driving_vision_rk3588.rknn

driving_policy.onnx
  -> driving_policy_rk3588.onnx
  -> driving_policy_rk3588.rknn
```

Important active contract discovered:

```text
vision output: (1, 632)
vision hidden_state slice: 117:-3
policy output: (1, 5884)
policy inputs:
  desire
  traffic_convention
  lateral_control_params
  prev_desired_curv
  features_buffer
metadata regenerated from ONNX output_slices
```

INT8/MMSE status:

```text
Tried normal INT8, FP32-before-INT8, mixed FP16/INT8, 300-sample calibration,
and MMSE-11.
They improved speed but broke geometry.
INT8 is not road-candidate.
```

POPv2 trial:

```text
Downloaded POPv2 ONNX from Deggory/openpilot-models-onnx.
Backed up previous artifacts.
Converted POPv2 to FP16 RKNN with the older split contract.
Added runtime support for that older 2-input vision / 3-input policy style.
Headless replay produced better timing, but visual/parity validation is still
needed before trusting geometry.
```

### J. We Made RKNN Faster In Measured Steps

Speed work in order:

```text
1. Proved RKNNLite loads and runs.
2. Added CPU preprocess smoke mode for first live proof.
3. Repaired/stabilized OpenCL preprocessing enough to compare.
4. Added cpp_remap calibrated C++ preprocessing.
5. Added stage timing.
6. Found Python vision pack was expensive.
7. Added C++ NCHW uint8 -> NHWC float16 pack.
8. Reused pack buffers to reduce allocation churn.
9. Swept NPU core masks.
10. Removed per-frame timing log spam before judging p99.
11. Picked safety-first all-core vision/core0 policy default.
12. Added live RKNN spike-test helper.
```

Key current timings:

```text
Camera producer copy/validate/requeue: about 0.33-0.35 ms
cpp_remap preprocess: about 3.325 ms avg
C++ vision pack: about 1.46-1.66 ms p50
FP16 live preprocess+vision+policy: about 29.255 ms avg, p95 30.379 ms
Replay/headless modelExecution p50: about 46 ms
Replay/headless modelExecution p99: about 70-71 ms
```

Current default chosen for tail safety:

```bash
RKNN_CPP_PACK=1
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
RKNN_TIMING_LOG_EVERY=0
RKNN_STAGE_TIMING_LOG_EVERY=0
```

### K. What Is Still Missing

Do not call the port finished until these are done:

```text
Live /dev/video11 p99 after safe-core default.
Real-road calibration and overlay sanity.
Panda/CAN physical actuation proof.
Long thermal/frequency stability under camera + model + UI.
Decision on whether POPv2 or current FP16 artifact is geometry-valid.
C++ RKNN API bridge only if Python/RKNNLite overhead is proven to matter.
Zero-copy camera-to-model only after direct-fd input and buffer lifetime are safe.
```

## Current Target

```text
Board:          Orange Pi 5 / RK3588
Road camera:   Sony IMX415 on /dev/video11
Camera format: 1280x720 NV12, one-plane, tight 1382400 bytes
Camera path:   RKISP/RKCIF kernel media pipeline -> V4L2 /dev/video11
Userspace:     tools/webcam/camerad.py with CameraV4L2NV12
Model path:    selfdrive/modeld/modeld.py RKNNLite backend
Models:        driving_vision_rk3588.rknn
               driving_policy_rk3588.rknn
UI:            Qt on HDMI 800x480
First scope:   one road camera, no driver camera, no generic webcam default
```

Current safe environment:

```bash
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
RKNN_DUPLICATE_CURRENT_FRAME=0
RKNN_TIMING_LOG_EVERY=0
RKNN_STAGE_TIMING_LOG_EVERY=0
```

Current runtime shape:

```text
IMX415 sensor
  -> MIPI/RKCIF/RKISP in kernel
  -> /dev/video11 V4L2 NV12
  -> CameraV4L2NV12 mmap capture
  -> tools/webcam/camerad.py
  -> VisionIPC VISION_STREAM_ROAD + roadCameraState
  -> selfdrive/modeld/modeld.py
  -> cpp_remap preprocessing
  -> NCHW uint8 model tensors
  -> C++ pack to NHWC float16 when RKNN_CPP_PACK=1
  -> RKNNLite driving_vision_rk3588.rknn
  -> hidden_state / features_buffer
  -> RKNNLite driving_policy_rk3588.rknn
  -> parse_model_outputs.py
  -> fill_model_msg.py
  -> modelV2 + drivingModelData + cameraOdometry
  -> UI overlays, planner, controls consumers
```

## Important Mental Model

Camera capture is not using the GPU.

```text
Camera capture = RKISP kernel pipeline + V4L2 mmap + CPU copy
Model inference = RKNNLite on RK3588 NPU
Current model preprocess = C++ cpp_remap on CPU
UI display = Qt/OpenGL/GPU
Legacy/fallback preprocess = OpenCL/GPU
```

RKISP is used indirectly. Python does not configure RKISP tuning, sensor
registers, or media-controller links. The kernel/media pipeline exposes
RKISP-produced NV12 frames at `/dev/video11`; our code opens that V4L2 node and
copies the frame into the existing VisionIPC contract.

## Stage 1 - Make Sunnypilot Start On Orange Pi Linux

What we did:

```text
Started from master-rk3588 Linux/PC bring-up work.
Removed or relaxed comma-hardware assumptions enough for Orange Pi bench runs.
Allowed webcam/V4L2-style camera input.
Relaxed missing IMU and missing driver-camera paths for bench startup.
Adapted the UI to the small HDMI panel.
Kept the normal modeld -> planner -> controls -> Panda message chain.
```

Why it matters:

```text
The first milestone was not speed.
The first milestone was making the openpilot process graph start on RK3588-class
Linux without replacing the whole driving stack.
```

Files and notes to inspect:

```text
system/manager/process_config.py
system/hardware/hw.py
selfdrive/ui/*
AI/commit.md
AI/memory.md
```

Validation:

```text
Manager can start the intended processes.
UI can run on the Orange Pi HDMI panel.
Bench startup can run with NO_DM=1 for road-camera-only work.
```

## Stage 2 - Lock The Camera Target To IMX415 /dev/video11

What we did:

```text
Made Sony IMX415 on /dev/video11 the required road-camera target.
Stopped treating /dev/video11 as a generic webcam placeholder.
Kept USE_WEBCAM=1 ROAD_CAM=11 as the baseline.
Kept NO_DM=1 for road-camera-only bench runs.
```

Why it matters:

```text
Changing camera nodes during debugging makes every timing and geometry result
hard to trust. The project target is one fixed road camera: IMX415 through the
RKISP/V4L2 node at /dev/video11.
```

What was proven:

```text
/dev/video11 exposes native NV12.
/dev/video11 accepts 1280x720 NV12.
bytesperline == 1280.
sizeimage == 1382400.
1280 * 720 * 3 / 2 == 1382400, so the frame is tight NV12.
Kernel streaming cadence is about 30 FPS.
```

Validation commands:

```bash
v4l2-ctl -d /dev/video11 --all
v4l2-ctl -d /dev/video11 --list-formats-ext
v4l2-ctl -d /dev/video11 --set-fmt-video=width=1280,height=720,pixelformat=NV12 --stream-mmap --stream-count=200
```

## Stage 3 - Replace Generic Webcam Capture With Native V4L2 NV12

What we did:

```text
Added tools/webcam/imx415_camera.py.
Added CameraAuto.
Added CameraV4L2NV12 as the first-choice backend.
Kept CameraMJPGValidated as fallback only.
Changed tools/webcam/camerad.py to default ROAD_CAM=11.
Changed camerad cadence to IMX415_CAMERA_FPS / WEBCAM_FPS, default 30 FPS.
Changed VisionIPC buffer count default to 40 for this path.
Added tight NV12 validation.
Added optional timing logs and frame dumps.
```

How the active camera backend works:

```text
open /dev/video11
VIDIOC_QUERYCAP
VIDIOC_S_FMT to 1280x720 NV12
VIDIOC_REQBUFS
VIDIOC_QUERYBUF
mmap V4L2 buffers
VIDIOC_QBUF all buffers
VIDIOC_STREAMON
loop:
  VIDIOC_DQBUF completed frame
  read bytesused from the one NV12 payload
  copy/restride to tight NV12 if needed
  validate 1382400 bytes
  VIDIOC_QBUF buffer back to driver
  yield NV12 bytes to camerad.py
```

Current camera-only speed:

```text
Frame cadence: about 30 FPS
Frame period:  about 33.33 ms
Python V4L2 copy/validate/requeue after warmup: about 0.33-0.35 ms
```

What this does not mean:

```text
The full driving pipeline is not 0.35 ms.
This number is only the producer-side userspace work after the kernel gives us
an NV12 capture buffer.
```

Files:

```text
tools/webcam/imx415_camera.py
tools/webcam/camerad.py
```

Validation command:

```bash
cd /home/d/sunnypilot-pc
env ROAD_CAM=11 NO_DM=1 IMX415_CAMERA_BACKEND=v4l2_nv12 IMX415_CAMERA_TIMING=1 IMX415_CAMERA_FPS=30 PYTHONPATH="$PWD" python -m tools.webcam.camerad
```

Pass criteria:

```text
CameraAuto selected CameraV4L2NV12 for /dev/video11.
Frames are 1280x720 NV12.
bytesused is 1382400.
FPS is about 30.
copy/validate/requeue remains below 1 ms after warmup.
```

## Stage 4 - Keep Copy-First VisionIPC As The Stable Runtime

What we did:

```text
Kept the active runtime copy-first:
  V4L2 mmap payload -> tight NV12 Python bytes -> VisionIPC-owned buffer.

Added guarded DMA-BUF experiments:
  IMX415_CAMERA_DMABUF_EXPORT=1
  IMX415_VIPC_EXTERNAL_FDS=1
  UI EGLImage import proof path
```

Why we did it this way:

```text
Copy-first is not the final fastest design, but it is understandable and stable.
It lets modeld and UI consume normal VisionIPC frames while we validate RKNN
correctness and timing.
```

What was proven:

```text
/dev/video11 can export DMA-BUF fds.
External producer smoke test exported fds such as [11, 13, 15, 17].
UI EGLImage import can display the camera in guarded mode.
```

What is not active yet:

```text
Full zero-copy camera-to-model.
RKNN direct-fd input.
Safe V4L2 buffer lifetime with consumer ACKs.
Default external-fd VisionIPC for driving.
```

Rule:

```text
Use copy-first for model overlays and RKNN validation.
Do not make fd-only external buffers the default until modeld/RKNN direct-fd
input and buffer lifetime are solved.
```

## Stage 5 - Fix HDMI UI And Overlay Trust

What we did:

```text
Validated Orange Pi HDMI native mode as 800x480@60.11.
Updated UI screen size from 800x420 to 800x480.
Made native 800x480 screens use frameless fullscreen.
Verified the Qt UI window at 800x480+0+0.
Added/used UI timing and RKNN timing HUD support.
Prevented uncalibrated model overlays from being trusted.
```

Why it matters:

```text
Bad UI scaling can make camera and overlays look blurry or shifted.
Bad calibration can make lane/path overlays look wrong even when model messages
are being published correctly.
```

Validation:

```text
xwininfo shows the UI at 800x480+0+0.
Road image is visible.
HUD is visible.
Model overlays are not trusted until liveCalibration is calibrated.
```

Files:

```text
selfdrive/ui/qt/qt_window.cc
selfdrive/ui/qt/onroad/annotated_camera.cc
selfdrive/ui/qt/onroad/model.cc
selfdrive/ui/qt/onroad/hud.cc
```

## Stage 6 - Add Explicit RKNN Backend To modeld

What we did:

```text
Added an env-gated RKNN backend in selfdrive/modeld/modeld.py.
Enabled it only with OPENPILOT_MODELD_BACKEND=rknn or USE_RKNN=1.
Loaded split vision and policy RKNN artifacts.
Reused existing parser, hidden-state queue, policy queue, fill_model_msg, and
modelV2 publishing path.
Added finite-output and max-abs checks before publish.
Kept Tinygrad fallback only when artifacts and settings allow it.
```

Why it matters:

```text
The RKNN work stays behind an explicit gate. The normal openpilot message
contract remains modelV2/drivingModelData/cameraOdometry, so planner, controls,
and UI do not need a new architecture.
```

Current model files:

```text
selfdrive/modeld/models/driving_vision_rk3588.rknn
selfdrive/modeld/models/driving_policy_rk3588.rknn
```

Current RKNN contract:

```text
vision layout: NHWC
vision input dtype: float16
policy inputs:
  desire
  traffic_convention
  lateral_control_params
  prev_desired_curv
  features_buffer
```

Files:

```text
selfdrive/modeld/modeld.py
selfdrive/modeld/parse_model_outputs.py
selfdrive/modeld/fill_model_msg.py
cereal/log.capnp
```

Pass criteria:

```text
RKNNLite imports.
Both RKNN files load.
init_runtime succeeds with selected NPU core masks.
Outputs are finite.
modelV2 publishes fresh frames.
UI/replay shows moving path/lane values, not fixed or quantized output.
```

## Stage 7 - Rebuild Correct FP16 RKNN Artifacts

What went wrong first:

```text
Some early artifacts were fast but geometrically wrong.
Some old assumptions used the wrong policy input count.
Some output slices did not match the active ONNX/RKNN contract.
```

What we fixed:

```text
Rebuilt FP16 split artifacts from the correct ONNX models.
Regenerated metadata/output_slices.
Verified vision and policy tensor shapes.
Verified hidden_state / features_buffer wiring.
Validated replay geometry against recorded/model expectations.
```

Corrected artifact flow:

```text
driving_vision.onnx
  -> driving_vision_rk3588.onnx
  -> driving_vision_rk3588.rknn

driving_policy.onnx
  -> driving_policy_rk3588.onnx
  -> driving_policy_rk3588.rknn
```

Important discovered contract:

```text
vision output: (1, 632)
vision hidden_state slice: 117:-3
policy output: (1, 5884)
policy inputs: 5 inputs
policy metadata comes from ONNX output_slices
```

Road rule:

```text
FP16 RKNN artifacts are the only current road-candidate RKNN artifacts.
They still need live-road validation before driving.
```

## Stage 8 - Reject Fast But Wrong INT8 Paths

What we tried:

```text
normal INT8
FP32-before-INT8
mixed FP16 vision + INT8 policy
mixed INT8 vision + FP16 policy
300-sample replay calibration
MMSE-11 conversion
current-artifact NCHW/uint8 runtime swaps
```

Why rejected:

```text
They were faster, but geometry failed.
Path/lane output became quantized, stepped, collapsed, or drifted.
Fast wrong lanes are worse than slower correct lanes.
```

Rule:

```text
Do not road-test INT8.
Do not make INT8 default.
Only revisit INT8 after layer/intermediate parity tooling proves it preserves
geometry on representative live/replay frames.
```

## Stage 9 - Replace Slow Preprocessing With cpp_remap

What we changed:

```text
Added RKNN_PREPROCESS_BACKEND=cpp_remap.
Implemented calibrated C++ bilinear homography preprocessing.
Built projection-keyed remap/source-index/weight tables.
Rebuild tables only when projection/frame layout changes.
Prepare both input_imgs and big_input_imgs.
Kept OpenCL as explicit fallback.
```

Why it matters:

```text
The model cannot be fast if the camera frame spends too long becoming the model
tensor. cpp_remap removed a large part of the preprocessing cost while keeping
the calibrated warp behavior.
```

Measured Orange Pi live timing:

```text
old C++ total:       about 38.779 ms
OpenCL total:        about 37.293 ms
cpp_remap total:     about 29.255 ms avg
cpp_remap p95:       about 30.379 ms
preprocess only:     about 3.325 ms avg
```

Current decision:

```text
cpp_remap is the active RKNN preprocess default.
OpenCL remains an explicit fallback.
RGA/DMA-BUF optimization is future work after parity and live p99 are clear.
```

Files:

```text
selfdrive/modeld/modeld.py
selfdrive/modeld/models/commonmodel.cc
selfdrive/modeld/models/commonmodel.h
selfdrive/modeld/models/commonmodel_pyx.pyx
```

## Stage 10 - Move Vision Pack From Python To C++

What we found:

```text
Stage timing showed Python vision packing was expensive.
Old Python pack p50 was about 5.6 ms.
```

What we added:

```text
RKNN_CPP_PACK=1.
C++ helper in commonmodel_pyx.
NCHW uint8 -> C-contiguous NHWC float16.
256-entry uint8-to-fp16 lookup table.
Reusable output buffers.
Optional import/fallback if the extension is stale.
```

Result:

```text
C++ pack p50:         about 1.46-1.66 ms
Saved vs Python pack: about 4 ms
Replay modelExecution p50: about 46-47 ms
```

Rule:

```text
Keep RKNN_CPP_PACK=1 in the safe default.
If commonmodel_pyx is stale, rebuild on the Orange Pi instead of silently
accepting slower Python pack for performance measurements.
```

## Stage 11 - Tune NPU Core Masks For Tail Latency, Not Only Median

What we tested:

```text
vision=NPU_CORE_0,     policy=NPU_CORE_0: vision 32.013 ms, policy 9.114 ms, full 48.138 ms
vision=NPU_CORE_0_1_2, policy=NPU_CORE_0: vision 30.149 ms, policy 8.946 ms, full 46.380 ms
vision=NPU_CORE_0_1,   policy=NPU_CORE_2: vision 29.610 ms, policy 8.939 ms, full 45.770 ms
```

What changed the decision:

```text
The split core setting had the best median but worse p99/max spikes in longer
Qt replay.

core0/core0 was slower and had worse p95/p99.

all-core vision plus core0 policy was the safest replay-tested mask after
removing per-frame log spam.
```

Current default:

```bash
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
```

Rule:

```text
Optimize for p95/p99 and max spikes, not only p50.
Driving needs stable frame timing more than a pretty median.
```

2026-07-03 update:

```text
Keep this default.
After spike hardening and performance lock, live /dev/video11 p99 is about
50.778 ms with max about 51.396 ms over 1000 samples.
The split-core median is still not worth promoting until it beats this p99/max
on live camera, not only replay p50.
```

## Stage 12 - Remove Timing Log Spam Before Judging Speed

What happened:

```text
Per-frame RKNN/stage timing logs created false huge latency spikes.
```

Current default:

```bash
RKNN_TIMING_LOG_EVERY=0
RKNN_STAGE_TIMING_LOG_EVERY=0
```

Clean replay results:

```text
Qt replay:
  samples: 2825
  p50: 42.111 ms
  p95: 62.933 ms
  p99: 70.389 ms
  max: 79.717 ms

Headless replay:
  samples: 2800
  p50: 46.172 ms
  p95: 50.493 ms
  p99: 70.901 ms
  max: 82.692 ms
```

Conclusion:

```text
Qt UI is not the only source of spikes.
Log spam made things worse, but replay/headless still has a real ~70 ms p99.
The next proof was live /dev/video11, without replay load; that proof is now
done and showed much better p99 than replay.
```

## Stage 14 - Hardware SSH And Live Validation On Real Board

What we did:

```text
Established SSH access to the real Orange Pi board.
Ran camera, RKNN, and pipeline tests directly on hardware.
Discovered and fixed the RKISP V4L2 buffer count bug.
```

Orange Pi board access:

```text
Host: 192.168.1.44
User: d
Password: stored in AI/memory.md only
```

Board configuration confirmed:

```text
Board:  orangepi hostname / RK3588 aarch64
Kernel: 6.1.0-1025-rockchip
RKNNLite: 2.3.2
A76 locked at 2208000 Hz OK
NPU locked at 1000000000 Hz OK
DMC locked at 2112000000 Hz OK
/dev/video11 present and streaming at 30 FPS
```

Critical discovery - RKISP ping-pong buffer minimum:

```text
With IMX415_V4L2_BUFFERS=2 (tried as a latency optimization):
  RKISP starves: every other frame is dropped
  Symptom: alternating 33ms / 66ms DQBUF intervals = effective 15 FPS

With IMX415_V4L2_BUFFERS=3:
  RKISP always has 2 buffers in queue while userspace holds one
  Result: solid 33.33ms intervals = 30 FPS
  Verified on hardware.

Rule: default is now 3. Do not go below 3 for /dev/video11.
```

Both modeld.py copies exist on the board:

```text
selfdrive/modeld/modeld.py          <- this is the ACTIVE one (process_config uses it)
openpilot/selfdrive/modeld/modeld.py <- same content after sync
Always sync BOTH when updating modeld.
```

Important: RKISP V4L2 kernel timestamp is always zero:

```text
buf.timestamp.tv_sec = 0, buf.timestamp.tv_usec = 0 on every frame.
The RKISP/RKCIF driver on this kernel does not populate V4L2 buffer timestamps.
last_capture_ns falls back to dequeue monotonic time automatically.
Do not rely on kernel_ts for precise SOF/EOF timing.
```

## Stage 15 - RKNN inputs_pass_through Optimization

What we found:

```text
RKNNLite.inference() makes an internal copy of input arrays by default.
For vision: copies 2 x (1,12,128,256) FP16 NHWC = ~800KB per inference.
For policy: copies 5 input arrays totaling a few KB.
```

What we added:

```text
Vision: kwargs['inputs_pass_through'] = [1, 1]  when NHWC+FP16 path
Policy: inputs_pass_through=[1]*len(inputs)  replacing [0]*len(inputs)

Safe because:
  vision_nhwc_buffers are persistent pre-allocated per-name arrays
  policy_float16_inputs are persistent pre-allocated per-name arrays
  Both outlive the inference() call.

Not applied to the else-branch (non-NHWC paths) because those create
temporaries that would not persist.
```

Expected savings: 1-3ms per inference frame.

Files changed:

```text
selfdrive/modeld/modeld.py
openpilot/selfdrive/modeld/modeld.py
```

## Stage 16 - Pre-Allocated RKNN Output Buffers

What we found:

```text
np.asarray(outputs[0], dtype=np.float32).reshape(-1) creates a new numpy
float32 array on every inference call.
For vision: 632 float32 elements allocated + GC'd at 20Hz.
For policy: 5884 float32 elements allocated + GC'd at 20Hz.
With RKNN_DISABLE_GC=1 (CPython reference counting still works), these
objects are freed immediately on scope exit, but the allocation still costs.
```

What we added:

```text
self._vision_out_buf: pre-allocated float32 array, sized lazily on first call
self._policy_out_buf: pre-allocated float32 array, sized lazily on first call

Each inference now uses np.copyto(out_buf, raw_output) instead of allocating.
Result: stage timing shows vision_output_copy_ms=0.013 and
        policy_output_copy_ms=0.012 (very fast, no allocation).
```

Files changed:

```text
selfdrive/modeld/modeld.py
openpilot/selfdrive/modeld/modeld.py
```

## Stage 17 - Camera Pipeline Improvements

What we improved:

### 17.1 select() Before DQBUF

```text
Old: O_NONBLOCK fd + sleep(0.001) retry loop in _xioctl.
  Adds up to 1ms of overshoot latency per frame.
  On wake from sleep, frame may have been ready for 0-1ms already.

New: select.select([self.fd], [], [], 1.0) before DQBUF.
  Wakes within microseconds of kernel signalling frame ready.
  Hardware measurement: copy/validate/requeue 0.73ms -> 0.15ms after warmup.

Applied to both read_frames() and read_external_frames().
```

### 17.2 Buffer Count Fix (4 -> 3)

```text
Old default: IMX415_V4L2_BUFFERS=4
  Max stale-frame age: 4 x 33ms = 132ms
  Tolerable but wasteful.

Tried: IMX415_V4L2_BUFFERS=2
  RKISP ping-pong starvation (see Stage 14).
  Result: 15 FPS effective (50% frame drops).

New default: IMX415_V4L2_BUFFERS=3
  RKISP always has 2 free buffers while userspace holds 1.
  Max stale-frame age: 3 x 33ms = 99ms.
  Hardware confirmed: solid 30 FPS, no drops.
```

### 17.3 Removed Redundant validate_tight_nv12

```text
CameraV4L2NV12.read_frames() already validates every frame before yielding.
The extra call in camerad.camera_runner() was redundant for V4L2 path.
Kepped only for CameraMJPG fallback path.
```

Files changed:

```text
tools/webcam/imx415_camera.py
tools/webcam/camerad.py
```

## Stage 18 - First Real Stage Timing Breakdown

What we measured (hardware live /dev/video11, RKNN_STAGE_TIMING_LOG_EVERY=10):

```text
Stage breakdown for run=10 (cpp_remap backend):
  vision_input_pack_ms:     1.670  <- C++ NHWC FP16 pack (dominant CPU stage)
  vision_output_copy_ms:    0.013  <- pre-allocated output buffer np.copyto
  vision_parse_ms:          0.398  <- parse_vision_outputs / rknn_split_parser
  feature_buffer_update_ms: 0.059  <- hidden_state roll into full_features_buffer
  policy_input_pack_ms:     0.071  <- policy float16 cast via _policy_float16
  policy_output_copy_ms:    0.012  <- pre-allocated output buffer np.copyto
  policy_parse_ms:          0.156  <- parse_rknn_policy_outputs
  prev_curv_update_ms:      0.011  <- prev_desired_curv roll

Separately measured per-frame timings:
  cpp_remap preprocessing:  ~3.5 ms avg
  C++ vision pack:          ~1.67 ms (= vision_input_pack above)
  Vision NPU (all 3 cores): ~36 ms avg (range 32-41 ms)
  Policy NPU (core 0):      ~2.7 ms avg
  All Python overhead:      ~2.4 ms
  Total:                    ~45 ms  (matches p50 = 45.164 ms)
```

Interpretation:

```text
The NPU vision inference (~36ms) owns 80% of total latency.
The remaining ~9ms is Python overhead and preprocessing.
The only way to significantly reduce total time is:
  1. Recompile .rknn with optimization_level=3 (off-device, RKNN Toolkit)
  2. Use OpenCL preprocessing to offload the 3.5ms+1.67ms = 5ms CPU work to GPU
  3. Async inference to overlap preprocessing with NPU (complex threading)
All other optimizations are in the sub-0.5ms range.
```

How to re-run stage timing:

```bash
export RKNN_STAGE_TIMING_LOG_EVERY=30  # log every 30 frames
export RKNN_TIMING_LOG_EVERY=30
# run live test, look for 'RKNN stage timing run=30 ...'
# disable again after profiling:
export RKNN_STAGE_TIMING_LOG_EVERY=0
```

## Stage 19 - Fix OpenCL Preprocessing KeyError Bug

What we found:

```text
The OpenCL preprocessing path in modeld.py had hardcoded 'input_imgs' and
'big_input_imgs' as dictionary keys. This fails with models that use the
older 'img' / 'big_img' naming scheme (e.g. POPv2 style).
Error: KeyError: 'input_imgs' when RKNN_PREPROCESS_BACKEND=opencl.
```

What we fixed:

```text
Replaced hardcoded key strings with:
  self.vision_input_key      (set from model metadata: 'input_imgs' or 'img')
  self.vision_big_input_key  (set from model metadata: 'big_input_imgs' or 'big_img')

Added _frame_keys mapping list so buffer_from_cl() still accesses
self.frames['input_imgs'] (always keyed this way) while vision_numpy_inputs
uses the model-correct key name.
```

OpenCL not yet benchmarked:

```text
Historical data: OpenCL total was ~37ms vs cpp_remap ~29ms total pipeline.
However OpenCL handles both preprocessing AND format conversion on GPU.
With stage timing now available, a fair comparison:
  cpp_remap + vision_input_pack = 3.5 + 1.67 = 5.17ms CPU total
  OpenCL would replace both with one GPU pass.
Benchmark OpenCL on next live run with RKNN_PREPROCESS_BACKEND=opencl.
Compare vision_input_pack_ms + preprocess with OpenCL equivalent.
Do NOT promote OpenCL over cpp_remap until geometry parity is confirmed.
```

Files changed:

```text
selfdrive/modeld/modeld.py
openpilot/selfdrive/modeld/modeld.py
```

## Stage 13 - Add Orange Pi Preflight And Run Helpers

What we added:

```text
tools/rk3588/setup_orangepi_env.sh
tools/rk3588/start_orangepi_sunnypilot.sh
tools/rk3588/preflight_orangepi.sh
tools/rk3588/run_replay_rknn_qt_bench.sh
tools/rk3588/run_live_rknn_spike_test.sh
tools/rk3588/collect_modelv2_stats.py
```

What preflight checks:

```text
/dev/video11 exists.
CameraV4L2NV12 captures one frame.
rknnlite imports.
RKNN model files exist.
RKNN metadata exists.
Performance/frequency state is visible.
Compiled extensions and UI binary are present or warned.
```

Why it matters:

```text
Orange Pi startup has more moving pieces than comma hardware. Preflight makes
camera, RKNN, NPU, model-file, and build-artifact failures visible before the
manager starts.
```

Recommended next command on the Orange Pi:

```bash
cd /home/d/sunnypilot-pc
tools/rk3588/setup_orangepi_env.sh
tools/rk3588/run_live_rknn_spike_test.sh
```

Measured result after spike hardening:

```text
Live /dev/video11, 1000 samples:
  p50: 45.164 ms
  p95: 50.418 ms
  p99: 50.778 ms
  max: 51.396 ms
  over60: 0
  over70: 0

This confirms replay/injection load was a large part of the older ~70 ms p99
tail. Continue to use live timing, not replay p99 alone, for runtime decisions.
```

## Current Fast/Slow Map

Already fast / done:

```text
Camera DQBUF select() wait:         0.15 ms (was 0.73 ms with busy-poll)
Camera producer copy/requeue:       0.15 ms after warmup
V4L2 buffer count:                  3 (minimum safe for RKISP ping-pong)
cpp_remap preprocessing:            ~3.5 ms avg
C++ NHWC FP16 pack:                 ~1.67 ms avg
Vision NPU (NPU_CORE_0_1_2):        ~36 ms avg, range 32-41 ms
Policy NPU (NPU_CORE_0):            ~2.7 ms avg
All Python stages combined:         ~2.4 ms
Pre-allocated output buffers:       0.013/0.012 ms copy (no allocation)
inputs_pass_through=[1,1] vision:   skip ~800KB internal RKNN copy
inputs_pass_through=[1]*n policy:   skip internal RKNN copy
Live modelExecution after hardening:p50=45.164 ms, p99=50.778 ms, max=51.396 ms
over60=0, over70=0 (1000-sample live run)
```

Still suspicious:

```text
Replay p99 can still be harsher than live timing.
Full manager + UI + Panda/CAN contention is not measured yet.
OpenCL preprocessing benefit vs cpp_remap not yet benchmarked after bug fix.
INT8 road-valid geometry is unsolved.
```

Do not optimize yet:

```text
INT8 default: geometry failed repeatedly, research only.
Full DMA-BUF zero-copy model: buffer lifetime and direct RKNN input not solved.
Road-driving control behavior: Panda/CAN and real-road calibration not proven.
OpenCL preprocessing: bug fixed but not yet benchmarked against cpp_remap.
```

Next meaningful speed levers:

```text
1. RKNN model recompile with optimization_level=3 on desktop (RKNN Toolkit).
   Could reduce vision NPU ~36ms. Off-device work required.
2. OpenCL preprocessing: try RKNN_PREPROCESS_BACKEND=opencl.
   Replaces 3.5ms cpp_remap + 1.67ms vision_input_pack with one GPU pass.
   Test with RKNN_STAGE_TIMING_LOG_EVERY=10, compare preprocess+pack total.
3. Async inference: overlap preprocessing for frame N+1 while NPU runs frame N.
   Could hide ~5ms preprocessing behind ~36ms NPU. Requires threading.
```

## Super AI Prompt For The Next Agent

Copy this prompt when asking an agent to continue the Orange Pi 5 / RK3588 /
IMX415 / RKNN work. It is intentionally strict. The goal is to make the next
agent act like an all-context project engineer, not a narrow code generator.

```text
You are working in /home/d/sunnypilot-pc on the Orange Pi 5 / RK3588 /
IMX415 / RKNN sunnypilot port.

Your job is to continue the project without losing any prior context. Treat
AI/Omniscient/pipeline.md as the top-level handoff. It explains the first
Orange Pi repo/branch commits, UI work, camera/RKISP work, replay work, RKNN
runner work, conversion history, timing results, and the current safe defaults.

Before touching code, read:
1. AGENTS.md
2. AI/memory.md
3. AI/questions.md
4. AI/decisions.md
5. AI/commit.md
6. AI/Omniscient/pipeline.md
7. AI/MX415_PIPELINE.md if camera details matter
8. AI/Omniscient/THE_OMNISCIENT.md if architecture/files/subsystems matter
9. Relevant current source files before making safety-critical claims

Do not replace the hardware target. The road camera is Sony IMX415 on
/dev/video11. The baseline is USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1.

Remember the core project history:
- The first master-rk3588 branch made sunnypilot boot on Orange Pi/Linux.
- Its key commits were b51be4e2 Make op run, f39cc16f Adapter to rk3588,
  bf3f07e7 UI 800x400, 306a880c Allow no IMU, 712bcb2b IMX415 focal, and
  3ad69b20 LEAD_DANGER_FACTOR.
- That first branch was the bring-up base, not a finished RKNN port.
- We later locked /dev/video11 IMX415, added native V4L2 NV12 capture, fixed
  HDMI UI to 800x480, added replay/RKNN bench tools, added an env-gated RKNNLite
  modeld backend, rebuilt FP16 RKNN artifacts, rejected broken INT8 attempts,
  added cpp_remap preprocessing, added C++ NHWC float16 pack, tested NPU masks,
  and selected all-core vision/core0 policy as the safest replay-tested default.

Use the current safe RKNN defaults unless the task explicitly changes them:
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
RKNN_DUPLICATE_CURRENT_FRAME=0
RKNN_DISABLE_GC=1
RKNN_MODEL_TASKSET_CORES=4-7
RKNN_TIMING_LOG_EVERY=0
RKNN_STAGE_TIMING_LOG_EVERY=0

Board access (for hardware testing):
  SSH: d@192.168.1.44, password in AI/memory.md
  ALWAYS sync BOTH:
    selfdrive/modeld/modeld.py (active process)
    openpilot/selfdrive/modeld/modeld.py (same content)

Known hardware facts (verified 2026-07-04):
  /dev/video11 is /dev/video11 - no dynamics needed.
  RKISP V4L2 kernel timestamp = 0 always. Do not rely on it.
  RKISP needs >= 3 V4L2 buffers (2 causes RKISP starvation = 15 FPS).
  select() before DQBUF wakes in microseconds vs 1ms sleep loop.

Stage timing facts (measured 2026-07-04):
  vision_input_pack ~1.67ms, cpp_remap ~3.5ms, vision NPU ~36ms
  policy NPU ~2.7ms, all Python ~2.4ms, total ~45ms
  NPU vision owns 80% of total. Main speed lever = model recompile.

Your goal is to make RKNN faster without breaking correctness.

Work in this order:
1. Verify the current baseline before changing anything. Record git status and
   avoid overwriting unrelated user changes.
2. Run or inspect preflight: /dev/video11, CameraV4L2NV12, rknnlite, model files,
   metadata, compiled extensions, UI binary, performance service.
3. Measure live /dev/video11 modelV2 timing with per-frame logs off.
4. Record p50/p95/p99/max and over-50/60/70-ms counts.
5. Compare live timing with replay timing. Do not assume replay p99 equals live p99.
6. Optimize only one bottleneck at a time.
7. After each change, verify output correctness:
   finite outputs, plausible modelV2, lane/path values move, no quantized/stepped
   geometry, no stale frame publishing, no calibration-trust regression.
8. Preserve copy-first camera runtime unless specifically working on guarded
   DMA-BUF/direct-fd paths.
9. Do not make INT8 default unless parity and geometry are proven.
10. Do not road-test or claim driving-safe until live timing, calibration,
    overlays, Panda/CAN, thermal/frequency stability, and safety path are proven.

Be especially careful with these boundaries:
- Camera capture does not use GPU. It is RKISP/V4L2/mmap plus CPU copy.
- GPU/OpenGL is for UI display. OpenCL is fallback/legacy preprocessing.
- RKNN inference runs on the RK3588 NPU.
- DMA-BUF export and UI EGLImage proof exist, but modeld/RKNN direct-fd input is
  not active.
- Replay is useful but can distort p99 timing. Live /dev/video11 p99 is required.
- INT8 has repeatedly produced bad geometry. Speed without correct lanes/path is
  a failure.
- Do not trust uncalibrated overlays.

When converting or testing models:
- Confirm model input names, shapes, dtypes, layout, output shapes, metadata,
  and output_slices before editing runtime code.
- Check vision hidden_state/features_buffer wiring.
- Check policy input count. Current main contract is 5 policy inputs; POPv2 uses
  an older contract.
- Run finite-output checks.
- Compare replay geometry and route/modelV2 stats.
- Treat POPv2 as a trial until visual/parity validation passes.

When optimizing speed:
- Use p95/p99/max and over-threshold counts, not just p50.
- Turn off per-frame RKNN/stage log spam during p99 tests.
- Rebuild stale Cython/C++ extensions before blaming Python.
- Check CPU/NPU/DMC/GPU frequency state and thermals.
- Prefer small reversible changes behind env gates.
- Update docs/memory after every durable result.

Use source priority:
current source code > AI memory/docs > Omniscient indexes > external notes.

When done, update:
AI/memory.md for durable facts
AI/questions.md for questions answered
AI/decisions.md for implementation choices and why
AI/Omniscient/pipeline.md if the pipeline or speed status changed
```

## Step-By-Step RKNN Speed Plan

Follow these steps in order. Do not skip correctness checks.

### Step 1 - Freeze The Baseline

Goal:

```text
Know exactly what current runtime, commit, env, model artifacts, and timing are.
```

Commands:

```bash
cd /home/d/sunnypilot-pc
git status --short
tools/rk3588/setup_orangepi_env.sh
tools/rk3588/preflight_orangepi.sh --timeout 20 --mode strict
```

Record:

```text
git commit/branch
active env
model artifact names and checksums if available
preflight PASS/WARN/FAIL
camera FPS and bytesused
compiled extension status
```

Do not optimize if preflight fails.

### Step 2 - Measure Live Camera RKNN p99

Goal:

```text
Find real live /dev/video11 p50/p95/p99/max without replay load.
```

Command:

```bash
tools/rk3588/run_live_rknn_spike_test.sh
```

Record:

```text
modelExecutionTime p50/p95/p99/max
count over 50 ms
count over 60 ms
count over 70 ms
rknnVisionExecutionTime
rknnPolicyExecutionTime
rknnPreprocessExecutionTime
camera FPS
temperature/frequency state
```

Decision:

```text
2026-07-03 result: live p99 is much better than the older replay p99.
Replay/injection load was causing much of the tail.

Continue to Step 3 only when changing runtime internals or if full-manager live
testing shows a new high p99.
```

### Step 3 - Separate Camera, Preprocess, NPU, Pack, And Publish

Goal:

```text
Know which stage owns p95/p99.
```

Use:

```text
IMX415_CAMERA_TIMING=1 only for short camera checks.
RKNN_STAGE_TIMING_LOG_EVERY should stay 0 for normal p99 tests.
Use collected modelV2 timing fields instead of per-frame log spam.
```

Look for:

```text
camera producer > 1 ms after warmup
preprocess above expected ~3-4 ms
pack above expected ~1.5-2 ms
vision inference spikes
policy inference spikes
publish/parser spikes
thermal or frequency drops
```

### Step 4 - Rebuild Stale Extensions Before Blaming Python

Goal:

```text
Ensure RKNN_CPP_PACK=1 is really using the C++ helper.
```

Check:

```text
commonmodel_pyx.so exists for the board Python ABI.
modeld logs do not say C++ pack helper is missing.
```

If stale:

```text
Rebuild on the Orange Pi.
Rerun preflight.
Rerun live p99.
```

### Step 5 - Tune Runtime Scheduling Before Rewriting Algorithms

Goal:

```text
Reduce tail latency without changing model math.
```

Check:

```text
CPU governor/performance service
A55/A76 frequency locks
NPU frequency
DMC/DDR frequency
thermal throttling
CPU affinity for modeld/camerad/UI
SCHED_FIFO permissions if used
```

Expected policy from notes:

```text
camerad on a stable core
modeld on A76 big cores
UI away from modeld if it contends
NPU and DMC locked if thermals allow
```

After every scheduling change:

```text
Rerun live p99 with per-frame logs off.
Compare p95/p99/max, not only p50.
```

### Step 6 - Test NPU Core Masks By Tail, Not Median

Goal:

```text
Find the safest core mask for live p99.
```

Candidates:

```bash
RKNN_VISION_CORE=NPU_CORE_0     RKNN_POLICY_CORE=NPU_CORE_0
RKNN_VISION_CORE=NPU_CORE_0_1_2 RKNN_POLICY_CORE=NPU_CORE_0
RKNN_VISION_CORE=NPU_CORE_0_1   RKNN_POLICY_CORE=NPU_CORE_2
```

Current replay-tested default:

```bash
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
```

Promote a new mask only if:

```text
p95 improves
p99 improves
max does not get worse
over-70-ms count drops
model output stays correct
run length is long enough to expose spikes
```

### Step 7 - Keep cpp_remap Unless A Replacement Proves Parity

Goal:

```text
Do not break calibrated geometry while chasing speed.
```

Current baseline:

```text
RKNN_PREPROCESS_BACKEND=cpp_remap
preprocess avg about 3.325 ms
```

Only replace it if the candidate:

```text
matches tensor parity against cpp_remap/OpenCL reference
preserves lane/path geometry
improves p95/p99, not just one microbench
does not add unstable tail spikes
```

Future candidates:

```text
more C++ inner-loop tuning
RGA-assisted resize/format staging
DMA-BUF/direct import path
native C++ RKNN API bridge
```

### Step 8 - Avoid INT8 Until Geometry Parity Exists

Goal:

```text
Prevent fast but wrong driving outputs.
```

INT8 can be revisited only after:

```text
representative live/replay calibration set exists
vision hidden-state parity is checked
policy output slices are checked
lane/path distributions are compared
rare bad frames are inspected
visual replay looks correct
real-road validation is planned but not assumed
```

Until then:

```text
FP16 remains the road-candidate format.
INT8 remains research only.
```

### Step 9 - Consider C++ RKNN API Bridge After p99 Source Is Known

Goal:

```text
Remove Python/RKNNLite overhead only if it is proven to matter.
```

Do this after:

```text
live p99 is measured
scheduling/frequency is stable
cpp_remap and C++ pack are confirmed active
NPU core masks are tested live
geometry is correct
```

Bridge requirements:

```text
same inputs as Python RKNNLite path
same metadata/output slicing
finite-output checks
same modelV2 publishing contract
side-by-side parity tool
fallback to Python path
clear env gate
```

### Step 10 - Only Then Work On Zero-Copy Camera-To-Model

Goal:

```text
Remove camera/VisionIPC copies without breaking buffer lifetime.
```

Current status:

```text
/dev/video11 DMA-BUF export works.
UI EGLImage proof exists in guarded mode.
modeld direct-fd/RKNN input is not active.
V4L2 buffer lifetime still needs consumer ACK or another safe policy.
```

Do not make this default until:

```text
modeld can consume fd-backed frames safely
RKNN/direct memory import path is proven
V4L2 buffers are not requeued while consumers still use them
copy-first fallback remains available
UI and model both work
long-run timing and correctness pass
```

## Validation Ledger

Passed:

```text
/dev/video11 native NV12 stream at 1280x720 (hardware validated)
CameraV4L2NV12 copy-first VisionIPC producer (hardware validated)
Orange Pi board accessible at d@192.168.1.44 (verified 2026-07-04)
RKISP V4L2 minimum 3 kernel buffers required (verified via frame-drop test)
select() DQBUF: 0.15ms copy/requeue vs 0.73ms busy-poll (hardware verified)
Orange Pi UI visible at 800x480
RKNNLite loads FP16 vision and policy artifacts
FP16 replay geometry is plausible enough to be current reference
cpp_remap preprocessing is fast and active
C++ pack parity is exact against Python pack
headless replay and Qt replay publish fresh modelV2
stage timing measured on hardware: NPU vision ~36ms owns 80% of total
inputs_pass_through=[1,1] safe for nhwc+fp16 path (verified buffer lifetimes)
pre-allocated output buffers working: 0.013ms copy per frame
OpenCL KeyError bug fixed (input key name hardcoding removed)
```

Rejected:

```text
INT8 normal, FP32-before-INT8, 300-sample INT8, and MMSE-11 for road geometry
direct current-artifact NCHW/uint8 runtime swaps
trusting uncalibrated UI overlays
making fd-only external VisionIPC the model runtime
IMX415_V4L2_BUFFERS=2 (causes RKISP starvation and 15 FPS)
```

Still required before driving:

```text
Full manager + UI + Panda/CAN p99 timing (lean mode only so far)
Real-road calibration and overlay sanity proof
Panda/CAN physical actuation proof
30-min thermal soak under live camera + RKNN modeld + UI
OpenCL preprocessing benchmark to confirm vs cpp_remap
Long-duration manager/watchdog behavior and logging health
C++ RKNN API bridge only after live p99 source is known
```

## Files To Know

Camera:

```text
tools/webcam/imx415_camera.py
tools/webcam/camerad.py
tools/webcam/imx415_probe.py
```

Model:

```text
selfdrive/modeld/modeld.py
selfdrive/modeld/models/commonmodel.cc
selfdrive/modeld/models/commonmodel.h
selfdrive/modeld/models/commonmodel.pxd
selfdrive/modeld/models/commonmodel_pyx.pyx
selfdrive/modeld/parse_model_outputs.py
selfdrive/modeld/fill_model_msg.py
```

UI:

```text
selfdrive/ui/qt/qt_window.cc
selfdrive/ui/qt/onroad/annotated_camera.cc
selfdrive/ui/qt/onroad/model.cc
selfdrive/ui/qt/onroad/hud.cc
```

Orange Pi tools:

```text
tools/rk3588/setup_orangepi_env.sh
tools/rk3588/start_orangepi_sunnypilot.sh
tools/rk3588/preflight_orangepi.sh
tools/rk3588/run_replay_rknn_qt_bench.sh
tools/rk3588/run_live_rknn_spike_test.sh
tools/rk3588/collect_modelv2_stats.py
```

Memory and decisions:

```text
AI/memory.md
AI/questions.md
AI/decisions.md
AI/commit.md
AI/MX415_PIPELINE.md
```
