# Current IMX415 Pipeline

This is the current working path from the Orange Pi 5 IMX415 camera to the UI road image with AI overlays.

## Latest Handoff

Read `AI/Omniscient/pipeline.md` for the full start-to-current Orange Pi 5 port
story. The active model runtime is now FP16 RKNN with `cpp_remap`, `RKNN_CPP_PACK=1`,
spike-hardening, and safety-first core defaults:

```text
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
RKNN_CPP_PACK=1
RKNN_DISABLE_GC=1
RKNN_MODEL_TASKSET_CORES=4-7
RKNN_TIMING_LOG_EVERY=0
RKNN_STAGE_TIMING_LOG_EVERY=0
```

Latest live `/dev/video11` RKNN timing after spike hardening:

```text
modelExecutionTimeMs p50: 45.164 ms
modelExecutionTimeMs p95: 50.418 ms
modelExecutionTimeMs p99: 50.778 ms
modelExecutionTimeMs max: 51.396 ms
over60: 0
over70: 0
```

Next validation is full manager/UI/Panda/CAN and real-road calibration, not
another lean live p99 proof.

```text
/dev/video11
    |
    |-- Sony IMX415 through RKISP/RKCIF
    |-- current validated format: 1280x720 NV12
    |-- one-plane NV12
    |-- tight frame size: 1382400 bytes
    |-- camera/kernel cadence: about 30 FPS
    |
    v
tools/webcam/imx415_camera.py
CameraAuto
    |
    |-- first choice:
    |   CameraV4L2NV12
    |   - V4L2 multiplanar mmap
    |   - requests 1280x720 NV12
    |   - validates tight NV12 size
    |   - copy-first active runtime
    |
    `-- fallback only:
        CameraMJPG
        - OpenCV decodes to BGR
        - PyAV converts BGR to NV12
    |
    v
tools/webcam/camerad.py
    |
    |-- IMX415_CAMERA_FPS=30
    |-- WEBCAM_VIPC_BUFFERS=40
    |-- publishes VisionIPC stream:
    |   VISION_STREAM_ROAD
    |
    `-- publishes cereal message:
        roadCameraState
    |
    +--------------------------------------------------+
    |                                                  |
    v                                                  v
selfdrive/modeld/modeld.py                    Qt CameraWidget
    |                                          receives VISION_STREAM_ROAD
    |                                                  |
    v                                                  v
cpp_remap preprocessing                       OpenGL NV12 -> RGB display
    |
    v
512x256 model input
two-frame temporal buffer
    |
    v
FP16 RKNN split vision + policy
    |
    v
output slicing using generated model metadata
    |
    v
parse_model_outputs.py
    |
    v
fill_model_msg.py
    |
    |-- modelV2
    |-- drivingModelData
    `-- cameraOdometry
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

## Current Active Runtime

```text
Kernel V4L2 buffer
    |
    v
mmap payload
    |
    v
tight NV12 Python bytes
    |
    v
VisionIPC memcpy into VisionIPC-owned buffer
    |
    +--> modeld reads VisionIPC buffer
    |
    `--> UI reads VisionIPC buffer
```

## Confirmed On Orange Pi

```text
webcamerad: running
selfdrive/ui/ui: running
VisionIPC socket: /tmp/visionipc_camerad
camera stream: confirmed through VisionIpcClient
debug frame: 1280x720 RGB image saved from VISION_STREAM_ROAD
producer cadence: about 30 FPS
copy/validate/requeue: about 0.33-0.35 ms after warmup
```

## DMA-BUF Status

DMA-BUF export is validated. A guarded UI EGLImage consumer is wired and visually proven on Orange Pi, but it is not the default full UI/model path yet.

```text
DONE: /dev/video11 exports DMA-BUF fds with VIDIOC_EXPBUF
DONE: guarded VisionIPC external-fd foundation exists
DONE: UI EGLImage import builds on Orange Pi
DONE: visual/UI runtime EGLImage proof with QT_XCB_GL_INTEGRATION=xcb_egl QT_OPENGL=es
DONE: full UI displayed live camera behind onroad HUD in external-fd mode
NOT ACTIVE: modeld/RKNN direct fd input
NOT ACTIVE: full zero-copy camera-to-UI/model path
```

Current safe backup path remains:

```text
/dev/video11 -> V4L2 NV12 mmap -> Python copy -> VisionIPC -> modeld/UI
```

Guarded camera-to-UI DMA-BUF test path:

```text
/dev/video11
    |
    v
V4L2 one-plane NV12 DMA-BUF fd
    |
    v
VisionIPC external fd-backed buffer
    |
    v
Qt CameraWidget EGLImage import
    |
    v
road image display
```

Important limit:

```text
modeld cannot consume the fd-only external VisionIPC buffer yet.
Use copy-first mode when model overlays are required.
```

Orange Pi check:

```text
PASS: scons -u selfdrive/ui/ui builds with UI_EGL_DMABUF on Orange Pi
PASS: external-fd camerad producer exports fds [11, 13, 15, 17]
PASS: external buffer indexes stream at about 30 FPS
PASS: watch3 imported 4 VisionIPC DMA-BUF buffers into EGLImage and showed a live camera image
PASS: full UI showed the live camera image behind the onroad HUD in external-fd mode

Required UI launch env for EGLImage on the Orange Pi X11 desktop:

```text
QT_XCB_GL_INTEGRATION=xcb_egl
QT_OPENGL=es
```

## Next Set: Latency + Overlay Verification

Immediate goal:

```text
Measure real camera-to-stage latency and verify modelV2 overlays are alive.
Do this before RKNN and before making zero-copy consumers active.
```

Instrumentation switch:

```text
IMX415_LATENCY_LOG=1
IMX415_LATENCY_LOG_EVERY=30
```

Expected log stages:

```text
IMX415_LATENCY camerad_send
IMX415_LATENCY modeld_receive
IMX415_LATENCY modelV2_publish
IMX415_LATENCY ui_receive
IMX415_LATENCY ui_paint
```

Measurements:

```text
T1:
  camera_ts_ns -> camerad_send send_done_ns

T2:
  camera_ts_ns -> modeld_receive event_ns

T-model:
  camera_ts_ns -> modelV2_publish event_ns

T3:
  camera_ts_ns -> ui_receive event_ns
  ui_receive_ns -> ui_paint event_ns
```

Run shape on Orange Pi:

```text
cd ~/sunnypilot-pc

# stable camera publisher with timing logs
USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1 \
IMX415_CAMERA_BACKEND=v4l2_nv12 \
IMX415_CAMERA_FPS=30 \
IMX415_CAMERA_TIMING=1 \
IMX415_LATENCY_LOG=1 \
IMX415_LATENCY_LOG_EVERY=30 \
PYTHONPATH="$PWD" \
.venv/bin/python -m tools.webcam.camerad

# modeld with latency logs
IMX415_LATENCY_LOG=1 \
IMX415_LATENCY_LOG_EVERY=30 \
PYTHONPATH="$PWD" \
.venv/bin/python -m selfdrive.modeld.modeld --demo

# UI with latency logs
DISPLAY=:0 \
IMX415_LATENCY_LOG=1 \
IMX415_LATENCY_LOG_EVERY=30 \
PYTHONPATH="$PWD" \
./selfdrive/ui/ui
```

Overlay verification:

```text
modeld receives VISION_STREAM_ROAD
modelV2 publishes
Qt ModelRenderer receives modelV2
lane lines / road edges / predicted path appear on the road image
```

Decision after logs:

```text
If camerad_send age is high:
  optimize Python producer or move camerad to C++.

If modeld_receive is late:
  inspect VisionIPC reader scheduling/modeld wakeup.

If modelV2_publish is late:
  prioritize RKNN vision/policy inference.

If ui_receive/ui_paint is late:
  prioritize EGLImage fd import and UI render path.

If copy-first is already cheap:
  keep it as backup and optimize model/UI first.
```

## Local Audit 2026-06-27

Repo health check from the local checkout:

```text
PASS: git diff --check
PASS: git -C msgq_repo diff --check
PASS: python3 -m py_compile tools/webcam/imx415_camera.py tools/webcam/camerad.py selfdrive/modeld/modeld.py
BLOCKED LOCALLY: top-level SCons build, because qmake is not installed in this environment
BLOCKED LOCALLY: direct msgq_repo SCons build, because clang++ is not installed in this environment
BLOCKED LOCALLY: VisionIPC pytest, because pytest/venv are not available in this local checkout
```

Audit conclusion:

```text
No syntax or whitespace break was found in the local audit.
The stable active runtime remains copy-first NV12 -> VisionIPC -> modeld/UI.
External-fd VisionIPC is still experimental and must stay guarded by IMX415_VIPC_EXTERNAL_FDS=1.
Use external-fd mode only for guarded camera-to-UI EGLImage testing until Orange Pi validation passes.
Do not run model overlays/modeld on external-fd mode until direct-fd/RKNN input and buffer release policy are implemented.
```

Audit risk to verify on Orange Pi:

```text
cereal/services.py still declares roadCameraState at 20 Hz.
tools/webcam/camerad.py now defaults the IMX415 producer to 30 Hz.
This is intentional for fast camera bring-up, but the full manager/model/UI stack should be checked for dropped frames,
service frequency warnings, and model/UI behavior before treating 30 Hz as the permanent default.
```

## Current Orange Pi Board State

This is the current hardware/runtime state after the 2026-06-27 SSH work on `d@orangepi.local`.

### Performance Service

The RK3588 performance setup is installed and survives reboot.

```text
service: sunnypilot-rk3588-performance.service
state: enabled, active
script: system/hardware/rk3588/rk3588_performance.sh
installer: system/hardware/rk3588/install_performance_service.sh
```

Post-reboot verified clocks:

```text
CPU0-3 A55: performance, 1800000 Hz
CPU4-7 A76: performance, 2208000 Hz
DMC/DDR:    performance, 2112000000 Hz
GPU:        performance, 1000000000 Hz
NPU:        performance, 1000000000 Hz
```

Thermal snapshot after reboot check:

```text
SoC / CPU zones: about 50-51 C
GPU / NPU zones: about 49-50 C
```

This proves boot-time clock locking works. It does not prove sustained camera/model/RKNN thermal stability yet.

## RKNN NPU Checkpoint

Date: 2026-06-27

Historical model artifacts at that 2026-06-27 checkpoint:

```text
selfdrive/modeld/models/driving_vision.rknn
selfdrive/modeld/models/driving_policy.rknn
```

Current active artifacts are the corrected `_rk3588.rknn` files listed at the
top of this document and in `AI/PORTING_GUIDE.md`.

The old driving/dmonitoring ONNX files have been removed from the working model folder because these RKNN files came from a different repo and should not be treated as converted from the removed local ONNX files.

Orange Pi proof:

```text
RKNNLite/API/runtime: 2.3.2
RKNN driver:          0.9.7
NPU frequency:        1000000000 Hz
DMC frequency:        2112000000 Hz
Outputs:              finite on random FP16 inputs
```

Current safety-first replay-tested default:

```text
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0

reason: best replay p95/p99 behavior among tested masks after log spam removal
```

Implemented first step:

```text
selfdrive/modeld/modeld.py now has an explicit/env-gated Python RKNN backend.
```

Current behavior:

- RKNN is off by default.
- Enable with `OPENPILOT_MODELD_BACKEND=rknn` or `USE_RKNN=1`.
- Defaults are `RKNN_VISION_CORE=NPU_CORE_0_1_2` and `RKNN_POLICY_CORE=NPU_CORE_0`.
- Default vision layout is `RKNN_VISION_LAYOUT=nhwc`.
- Default input cast is `RKNN_INPUT_DTYPE=float16`.
- It runs finite-output checks before parsing/publishing.
- It logs RKNN vision/policy timing on the first run and then every `RKNN_TIMING_LOG_EVERY` runs.
- Tinygrad fallback is attempted only when its local artifacts are available; if the local Tinygrad files are missing, RKNN can still run as an explicit RKNN-only test path.
- It still uses copy-first VisionIPC buffers. Direct RKNN fd/DMA-BUF input is not implemented.

Historical next step from the 2026-06-27 checkpoint:

```text
Copy this modeld change to the Orange Pi, run live IMX415 copy-first frames
with RKNN enabled, and verify finite checks, timing logs, parser outputs,
modelV2, and UI overlays.
```

Live Orange Pi result from that checkpoint:

```text
DONE for smoke: live IMX415 copy-first frames reached RKNN vision + policy.
```

Details from `d@orangepi.local` on 2026-06-27:

- Generated split RKNN metadata for `driving_vision.rknn` and `driving_policy.rknn`.
- Copied updated `selfdrive/modeld/modeld.py`, metadata pickles, and `tools/rk3588/write_split_rknn_metadata.py` to the Orange Pi.
- Board checks passed: `rknnlite` import, `cv2` import, `modeld.py` compile, and parser metadata sanity.
- RKNN backend loaded both models with RKNNLite2 `2.3.2`.
- Live modeld connected to copy-first `VISION_STREAM_ROAD` from `/dev/video11`.
- RKNN timing logs appeared continuously with `vision_core=NPU_CORE_0` and `policy_core=NPU_CORE_0`.
- Representative timings:
  - vision: about `21.4-24.1 ms`
  - policy: about `1.8-2.6 ms`
  - model execution with Python CPU preprocess/publish path: about `39.5-48.8 ms`
- `modelV2_publish` latency logs were produced, proving the parser/publish path ran.

Caveats:

- This was an RKNN smoke path using `RKNN_CPU_PREPROCESS=1`: live NV12 bytes were resized/converted in Python/OpenCV and duplicated into the two-frame vision tensor.
- It does not yet use the final calibrated OpenCL/RGA preprocessing path.
- It does not use direct DMA-BUF/RKNN fd input.
- The existing RK OpenCL preprocessing path hit two board blockers before this smoke workaround:
  - `clEnqueueCopyBuffer` assertion in `DrivingModelFrame.prepare()`.
  - `clEnqueueReadBuffer` assertion in `ModelFrame.buffer_from_cl()`.

OpenCL fix update:

- `tools/rk3588/probe_opencl_copy_read.cpp` proved standalone Mali-G610 OpenCL copy/read/subbuffer operations work.
- `selfdrive/modeld/models/commonmodel.cc/.h` now log OpenCL error codes around modeld preprocessing operations.
- Adding `clFinish(q)` after `run_transform()` in `DrivingModelFrame::prepare()` stabilized the live modeld OpenCL path in the current smoke test.
- After rebuilding `commonmodel_pyx.so` on the Orange Pi, `RKNN_CPU_PREPROCESS=0` and `RKNN_DUPLICATE_CURRENT_FRAME=0` ran successfully.
- Clean-run stats:
  - model execution avg `37.293 ms`
  - p50 `37.395 ms`
  - p95 `39.273 ms`
  - RKNN vision avg `23.037 ms`
  - RKNN policy avg `2.217 ms`

### NVMe Status

The Orange Pi is still running from the USB pendrive:

```text
root device: /dev/sda1
transport: USB
NVMe block device: not present
lspci: no endpoint visible
/dev/nvme*: not present
```

Kernel PCIe result:

```text
rk-pcie fe190000.pcie: PCIe Linking... LTSSM is 0x3
rk-pcie fe190000.pcie: PCIe Link Fail
rk-pcie fe190000.pcie: failed to initialize host
```

What was tried:

```text
DONE: checked lsblk/lspci/dev nodes
DONE: checked dmesg and DTB/overlay config
DONE: loaded/rescanned nvme/PCIe path
DONE: tried temporary PCIe Gen1 fallback overlay for pcie2x1l2
DONE: restored boot config after Gen1 test failed
```

Current conclusion:

```text
NVMe is not detected at PCIe electrical/link-training level.
This is not a partition, filesystem, mount, or format problem yet.
Do not run mkfs, mount, or migration commands until lspci shows the drive or /dev/nvme* exists.
```

Next physical checks:

```text
Confirm the drive is NVMe PCIe M-key, not SATA M.2.
Reseat the drive and check adapter/standoff/contact/orientation.
Check power stability.
Try another known-good NVMe or test this SSD in another machine.
```

Boot config after cleanup:

```text
/boot/extlinux/extlinux.conf fdtoverlays:
  orangepi-5-imx415-c1.dtbo
```

## 2026-06-28 RKNN cpp_remap Default Checkpoint

Current safety-first RKNN modeld path:

```text
OPENPILOT_MODELD_BACKEND=rknn
RKNN_PREPROCESS_BACKEND=cpp_remap   # now default when unset
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
RKNN_VISION_LAYOUT=nhwc
RKNN_INPUT_DTYPE=float16
```

Measured on Orange Pi 5 with live `/dev/video11` IMX415 frames:

```text
cpp_remap preprocess avg:       3.325 ms
vision RKNN avg:               23.601 ms
policy RKNN avg:                2.329 ms
preprocess + vision + policy:  29.255 ms avg
combined p95:                  30.379 ms
```

Meaning:

```text
The old C++ preprocess bottleneck was removed.
The old cpp path was about 38.779 ms total.
The OpenCL fallback was about 37.293 ms total.
The new cpp_remap default is under the 30 ms average target.
```

Visual proof:

```text
Orange Pi screenshot source: /tmp/openpilot_cpp_remap_visible.xwd
Local converted proof:       /tmp/openpilot_cpp_remap_visible.png
```

The screenshot shows Qt onroad UI, live camera image, HUD, and predicted-path
overlay. Since the bench camera was pointed indoors, it proves the full
camera -> RKNN modeld -> modelV2 -> UI overlay plumbing, not real-road
lane-line correctness.

## 2026-07-05 Current Access And Model Notes

Remote access:

```text
orangepi.local currently resolves/reaches the network as 192.168.1.103 by ping.
The older verified board IP in memory is 192.168.1.44.
SSH answers on both d@orangepi.local and d@192.168.1.44, but authentication
currently fails from this host with Permission denied (publickey,password).
```

Practical meaning:

```text
Remote Pi checks are auth-blocked right now. Camera detection cannot be
re-verified until SSH auth is restored, but the auth failure alone does not
mean the IMX415, RKISP, or /dev/video11 disappeared.
```

Model dtype:

```text
The active RKNN model path is FP16/non-quantized, not INT8.
modeld defaults RKNN_INPUT_DTYPE=float16.
convert_model_to_rknn.py defaults to --no-quantize and float_dtype=float16.
INT8/MMSE remains rejected for road use until geometry parity is solved.
```
