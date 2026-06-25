---
title: Random RK3588 Porting Data
source: pasted user attachment, 2026-06-25
note: Root BRAIN.md was referenced in the pasted text, but no BRAIN.md file existed in this checkout when this note was created.
status: raw reference data, not yet audited against current source
---

@workspace Read the BRAIN.md file at the root of this repository. 

This document is the absolute single source of truth for porting this OpenPilot fork to the Orange Pi 5 (RK3588). You must obey the PRIME DIRECTIVE and the FORBIDDEN rules defined in BRAIN.md at all times. 

Do you understand the 7-Milestone Roadmap, the File-by-File Patch Map in Section 1, and the strict rules about metadata-driven execution and NPU core assignment? 

Reply with "BRAIN.md loaded and understood. Ready to execute porting tasks." Do not write any code yet.


Prompt 1: Hardware Abstraction & Bootstrapping (Milestone 1)
Using BRAIN.md Section 1.1 and 1.2 as the strict blueprint, let's begin Milestone 1. 
1. Patch `system/hardware/__init__.py` to inject RK3588 device tree detection.
2. Create the `common/hardware/rk3588/hardware.py` file with the RK3588Hardware class. Remember the CRITICAL rule: get_device_type() MUST return "pc". Include the sysfs thermal and frequency management paths from Section 2.2.
3. Patch `system/manager/process_config.py` to gate camerad and dmonitoringmodeld based on the USE_WEBCAM and NO_DM env vars.
Show me the exact code diffs for these files.


Prompt 2: Camera & Intrinsics (Milestone 2 & 3)
Using BRAIN.md Section 1.3 and Section 3, let's fix the camera pipeline and intrinsics.
1. Patch `common/transformations/camera.py` to override DEVICE_CAMERAS[("pc", "unknown")] with the IMX415 intrinsics (1280x720, focal=900.0).
2. Patch the webcam camera file (`tools/webcam/camera.py` or similar) to add the `get_modeld_nv12_info()` function so it returns tight NV12 layout (1,382,400 bytes) to prevent the UV plane corruption bug.
Show me the exact code diffs.
Prompt 3: RKNN Inference Wiring (Milestone 6)
Use this prompt if you already have the .rknn models in selfdrive/modeld/models/.

Using BRAIN.md Section 1.4 and Section 5, let's wire the RKNN NPU backend into modeld.
1. Locate the model runner file (e.g., `sunnypilot/modeld_v2/model_runner.py` or `selfdrive/modeld/modeld.py`).
2. Create the `RKNNRunner` class exactly as described in Section 5.1. Enforce strict core assignment (0 for Vision, 1 for Policy). Include the np.isfinite() fail-fast validation.
3. Patch the modeld initialization logic to read the `OPENPILOT_MODELD_BACKEND` env var. If it equals "rknn", initialize the RKNNRunner. Otherwise, fall back to ONNX/Tinygrad.
4. Ensure outputs are sliced using the metadata .pkl files, NOT hardcoded indices.
Show me the exact code diffs.






# SECONDBRAIN.md — RK3588 / Orange Pi 5 / IMX415 OpenPilot Porting Brain

**Version:** 1.0  
**Source basis:** BRAIN.md v8-style RK3588 master notes supplied by the user  
**Target hardware:** Orange Pi 5 / RK3588 / Sony IMX415 single road camera  
**Target software family:** openpilot / sunnypilot / sunnypilot-pc / enhancedopenpilot-style forks  
**Mission:** Give any human engineer or AI coding agent one practical file that explains how to fork, patch, validate, and debug an OpenPilot-style repo so it can run on RK3588 with RKNN NPU acceleration and a single IMX415 camera.

---

## 0. How to Use This File

Place this file in the repo root or inside an `ai/` or `docs/` folder:

```text
repo/
├── SECONDBRAIN.md
├── selfdrive/
├── system/
├── common/
└── tools/
```

When using VS Code, Claude Code, Cursor, Copilot, or any AI coding agent, tell it:

```text
Read SECONDBRAIN.md first.
Do not modify planner/control logic.
Only patch hardware, camera, model runner, build/env, and validation paths.
Follow the RK3588 rules exactly.
```

This document is not just a README. It is the porting memory. It should tell the AI what is allowed, what is forbidden, what files matter, and how to validate the result.

---

# 1. Prime Directive

This project is about running OpenPilot/Sunnypilot on **Rockchip RK3588**, especially **Orange Pi 5**, using a **single Sony IMX415 road camera** and **RKNN NPU models**.

The goal is not to rewrite OpenPilot.  
The goal is to change the producer side:

```text
camera input  -> camerad / VisionIPC
model input   -> modeld / RKNN runner
hardware HAL  -> RK3588 detection, thermal, frequency, CAN, fan
```

The downstream OpenPilot brain must remain stable:

```text
modelV2 schema
planner
controlsd
carState
carControl
cereal messages
loadyuv.cl
transform.cl
```

## Absolute Rules

### Rule 1 — Producer-Side Changes Only

Allowed:

- `camerad`
- `webcamerad`
- V4L2 camera HAL
- RK3588 hardware HAL
- `modeld`
- model runner wrapper
- RKNN conversion tools
- launch/env scripts
- validation tools
- UI display scaling and camera texture import

Forbidden:

- Changing `modelV2` schema just to fit RKNN
- Changing planner math to hide bad model output
- Changing control semantics
- Changing `loadyuv.cl` or `transform.cl` unless there is a documented separate optimization task
- Publishing fake or reshaped model outputs without metadata verification

### Rule 2 — Metadata-Driven Execution

Never hardcode output indexes like this:

```python
plan = outputs[0]
```

Use metadata:

```python
with open(metadata_path, "rb") as f:
    metadata = pickle.load(f)

output_slices = metadata["output_slices"]
flat = outputs[0].reshape(-1)

parsed = {
    name: flat[slice_info]
    for name, slice_info in output_slices.items()
}
```

### Rule 3 — Fail Fast, Then Fallback

Before publishing any RKNN output:

```python
if not np.all(np.isfinite(output)):
    raise RuntimeError("RKNN output contains NaN or Inf")
```

If RKNN fails at runtime:

1. Log the failure.
2. Drop the bad frame or fallback to Tinygrad/ONNX.
3. Never publish NaN/Inf to planner.

### Rule 4 — Strict NPU Core Assignment

Production should not use automatic NPU core selection.

Correct target:

```text
Vision RKNN -> NPU Core 0
Policy RKNN -> NPU Core 1
Core 2      -> spare / future / debug
```

Forbidden in production:

```python
RKNNLite.NPU_CORE_AUTO
RKNNLite.NPU_CORE_ALL
```

### Rule 5 — OpenCV Path Is Development Only

Allowed for first boot/debug:

```text
IMX415 / USB camera -> OpenCV -> numpy -> modeld
```

Production target:

```text
IMX415 -> RKISP -> V4L2 NV12 DMA-BUF -> VisionIPC -> modeld/RKNN
```

OpenCV BGR conversion adds avoidable CPU latency and breaks the zero-copy goal.

---

# 2. Target Hardware Brain

## 2.1 RK3588 Topology

```text
SoC:       Rockchip RK3588
Board:     Orange Pi 5
CPU:       4x Cortex-A76 big cores + 4x Cortex-A55 little cores
GPU:       Mali-G610
NPU:       3-core Rockchip NPU, up to ~6 TOPS advertised
ISP:       RKISP
Camera:    Sony IMX415 over MIPI CSI-2
OS target: Ubuntu 24.04-style RK3588 Linux image
```

## 2.2 Recommended Core Roles

```text
A55 cores 0-3:
  background tasks, UI helper, logging

A76 cores 4-7:
  modeld, camerad, critical runtime work

Recommended:
  camerad -> core 6, SCHED_FIFO priority 53
  modeld  -> cores 4,5,6,7, SCHED_FIFO priority 54
  ui      -> normal priority, GPU-bound
```

Example environment:

```bash
export CAMERAD_CORE_POOL=6
export MODELD_CORE_POOL=4,5,6,7
```

## 2.3 Critical IMX415 Assumptions

For single road camera builds:

```text
Resolution: 1280 x 720
FPS:        20
Format:     NV12 target for production
Focal:      around 900.0 px for initial intrinsics
```

Important: these values must match the model path and camera intrinsics used by the fork.

---

# 3. Repository Porting Strategy

## 3.1 The 7 Milestones

Do not jump directly to RKNN. Port in this order.

### Milestone 1 — PC-Mode Boot

Goal:

```text
UI boots.
No comma hardware crash.
One camera feed appears.
```

Use:

```bash
export USE_WEBCAM=1
export NO_DM=1
export NO_IMU=1
```

Expected dev path:

```text
webcamerad -> VisionIPC -> modeld -> UI
```

### Milestone 2 — RK3588 Hardware Detection

Goal:

```text
Repo knows it is running on RK3588.
It does not crash because it is not TICI/comma hardware.
```

Patch:

```text
system/hardware/__init__.py
common/hardware/rk3588/
```

### Milestone 3 — IMX415 Kernel / V4L2

Goal:

```text
Linux sees the IMX415 through RKISP.
```

Verify:

```bash
dmesg | grep -i imx415
v4l2-ctl --list-devices
media-ctl -p
```

Expected camera path:

```text
imx415 -> csi2 dphy -> rkcif/rkisp -> rkisp_mainpath -> /dev/video*
```

### Milestone 4 — Zero-Copy Camera

Goal:

```text
No OpenCV BGR path.
No numpy camera copies.
Frames are NV12 DMA-BUF.
```

Target:

```text
V4L2 MPLANE
VIDIOC_REQBUFS
VIDIOC_EXPBUF
DMA-BUF fd
VisionIPC fd passing
```

### Milestone 5 — RKNN Model Conversion

Goal:

```text
driving_vision.rknn
driving_policy.rknn
matching metadata .pkl files
```

Must solve:

- UINT8 input issue
- GELU tanh approximation
- ReduceL2 FP16 overflow
- GatherND negative index issue
- NCHW/NHWC layout issue

### Milestone 6 — RKNN Runtime in modeld

Goal:

```text
modeld can select backend:
  rknn
  tinygrad
  onnx
```

`rknn` path must:

- Load `.rknn`
- Load metadata `.pkl`
- Assign NPU core strictly
- Validate output finite values
- Parse outputs using metadata
- Fallback on failure

### Milestone 7 — Validation and Deployment

Goal:

```text
100+ frame output correlation passes.
1 hour stress run passes.
Camera and modeld restart correctly.
No NaN/Inf reaches modelV2.
Thermals stay safe.
```

---

# 4. File-by-File Patch Map

This section tells an AI agent exactly where to look.

## 4.1 Hardware Abstraction Layer

### `system/hardware/__init__.py`

Purpose:

```text
Detect RK3588 and select RK3588Hardware.
```

Pattern:

```python
def _is_rk3588() -> bool:
    try:
        with open("/proc/device-tree/compatible", "rb") as f:
            data = f.read().lower()
        return b"rk3588" in data
    except Exception:
        return False

RK3588 = _is_rk3588()

if TICI:
    HARDWARE = Tici()
elif RK3588:
    from common.hardware.rk3588.hardware import RK3588Hardware
    HARDWARE = RK3588Hardware(detected=True)
else:
    HARDWARE = Pc()
```

Important:

```text
Do not make RK3588 behave like TICI unless every TICI dependency is present.
```

### `common/hardware/rk3588/hardware.py`

Create this if missing.

Responsibilities:

- `RK3588Hardware(HardwareBase)`
- thermal readings
- CPU governor control
- NPU frequency helper
- fan PWM helper
- CAN / SocketCAN helper if used
- safe device type mapping

Critical:

```python
def get_device_type(self):
    return "pc"
```

Reason:

```text
Many OpenPilot camera/intrinsics maps only know "pc", "tici", etc.
Returning "rk3588" may cause DEVICE_CAMERAS KeyError unless the repo has a proper RK3588 camera entry.
```

## 4.2 Process Management

### `system/manager/process_config.py`

Required gates:

```python
USE_WEBCAM = os.getenv("USE_WEBCAM") is not None
NO_DM = os.getenv("NO_DM") is not None
NO_IMU = os.getenv("NO_IMU") is not None
```

Single camera target:

```text
road camera only
driver camera disabled
wide camera disabled
IMU optional/disabled first
```

Gate driver monitoring:

```text
dmonitoringmodeld enabled only when NO_DM is false and driver cam exists
```

Warning:

```text
If NO_DM=0 but no driver camera exists, dmonitoringmodeld can block/spin waiting for VisionIPC.
```

## 4.3 Realtime Scheduling

### `common/realtime.py`

Add RK3588-aware core pinning:

```python
# recommended
camerad: core 6, priority 53
modeld: cores 4-7, priority 54
```

Example helper:

```python
def rk3588_realtime_process(cores, priority):
    os.sched_setaffinity(0, set(cores))
    param = os.sched_param(priority)
    os.sched_setscheduler(0, os.SCHED_FIFO, param)
```

Keep fallback if permission is missing.

## 4.4 Camera Development Path

### `tools/webcam/camera.py`

Development only.

Set defaults:

```text
width  = 1280
height = 720
fps    = 20
focal  = 900.0
```

For USB webcam:

```bash
export USE_WEBCAM=1
export ROAD_CAM=0
export WEBCAM_WIDTH=1280
export WEBCAM_HEIGHT=720
export WEBCAM_FPS=20
```

For IMX415, prefer NV12 if possible.

## 4.5 Production Camera HAL

Suggested new files:

```text
common/hardware/rk3588/camera/v4l2.py
common/hardware/rk3588/camera/csi.py
common/hardware/rk3588/visionbuf_dma.cc
common/hardware/rk3588/rga.py
```

### `common/hardware/rk3588/camera/v4l2.py`

Responsibilities:

- open `/dev/video*`
- query capabilities
- detect single-plane vs multi-plane
- set NV12 format
- request buffers
- mmap buffers
- export DMA-BUF fds with `VIDIOC_EXPBUF`
- queue/dequeue frames
- pass fd and metadata onward

Target capture:

```text
V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE
V4L2_PIX_FMT_NV12
V4L2_MEMORY_MMAP
VIDIOC_EXPBUF -> dmabuf_fd
```

### `common/hardware/rk3588/camera/csi.py`

Responsibilities:

- IMX415 defaults
- media graph sanity checks
- device selection
- configure road camera only

Recommended class:

```python
class IMX415Camera:
    width = 1280
    height = 720
    fps = 20
    pix_fmt = "NV12"
```

### `common/hardware/rk3588/visionbuf_dma.cc`

Responsibilities:

```text
C++ DMA-BUF VisionIPC buffer handling.
```

Goal:

```text
VisionIPC passes fd directly instead of copying bytes.
```

## 4.6 Camera Intrinsics

### `common/transformations/camera.py`

For early RK3588 compatibility, override PC unknown camera entry:

```python
DEVICE_CAMERAS[("pc", "unknown")] = CameraConfig(
    width=1280,
    height=720,
    focal_length=900.0,
    ...
)
```

Better long-term:

```text
Add explicit RK3588/IMX415 entry if the repo supports custom device types cleanly.
```

## 4.7 UI Rendering

### `system/ui/lib/egl.py` or equivalent UI GL backend

Target:

```text
DMA-BUF fd -> EGLImage -> OpenGL texture
```

Use:

```c
eglCreateImageKHR(... EGL_LINUX_DMA_BUF_EXT ...)
glEGLImageTargetTexture2DOES(GL_TEXTURE_EXTERNAL_OES, image)
```

Needed attributes:

```text
DRM_FORMAT_NV12
plane 0 fd, offset, pitch
plane 1 fd, offset, pitch
```

The UI should not force CPU conversion just to show the camera.

## 4.8 Model Runtime

Common possible files:

```text
selfdrive/modeld/modeld.py
selfdrive/modeld/runners/*
sunnypilot/modeld_v2/modeld.py
sunnypilot/modeld_v2/model_runner.py
selfdrive/modeld/models/
```

Runtime selection:

```bash
export OPENPILOT_MODELD_BACKEND=rknn
```

Accepted backends:

```text
rknn
tinygrad
onnx
```

Expected model files:

```text
selfdrive/modeld/models/
├── driving_vision.rknn
├── driving_policy.rknn
├── driving_vision_metadata.pkl
└── driving_policy_metadata.pkl
```

## 4.9 Location and IMU

### `selfdrive/locationd/locationd.py`

Single camera first boot:

```bash
export NO_IMU=1
```

If physical IMU is not ready:

```text
locationd should still run using cameraOdometry, carState, liveCalibration if fork supports that path.
```

Do not fake IMU values unless explicitly documented for a simulator.

---

# 5. Camera Pipeline Brain

## 5.1 Bad Development Pipeline

This is acceptable only for bring-up:

```text
IMX415 or USB cam
  -> OpenCV VideoCapture
  -> BGR frame
  -> resize / convert
  -> numpy buffer
  -> VisionIPC
  -> modeld
```

Problems:

- CPU copy
- BGR conversion cost
- extra latency
- breaks true zero-copy design
- not production-safe for low latency

## 5.2 Correct Production Pipeline

```text
Sony IMX415
  -> MIPI CSI-2
  -> Rockchip CSI2 DPHY
  -> RKCIF / RKISP
  -> rkisp_mainpath
  -> V4L2 NV12 MPLANE buffer
  -> DMA-BUF fd export
  -> VisionIPC fd passing
  -> modeld
  -> RKNN NPU
```

UI path:

```text
same DMA-BUF fd
  -> EGLImage
  -> Mali GPU
  -> onroad UI overlay
```

## 5.3 V4L2 Sequence

Pseudo-flow:

```c
fd = open("/dev/video0", O_RDWR);

ioctl(fd, VIDIOC_QUERYCAP, &cap);

fmt.type = V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE;
fmt.fmt.pix_mp.width = 1280;
fmt.fmt.pix_mp.height = 720;
fmt.fmt.pix_mp.pixelformat = V4L2_PIX_FMT_NV12;
ioctl(fd, VIDIOC_S_FMT, &fmt);

req.count = 4;
req.type = V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE;
req.memory = V4L2_MEMORY_MMAP;
ioctl(fd, VIDIOC_REQBUFS, &req);

for each buffer:
  VIDIOC_QUERYBUF
  mmap
  VIDIOC_EXPBUF -> dmabuf_fd
  VIDIOC_QBUF

VIDIOC_STREAMON

loop:
  VIDIOC_DQBUF
  send dmabuf_fd + timestamp + frame id
  VIDIOC_QBUF
```

## 5.4 NV12 Layout Bug

OpenPilot often assumes Qualcomm VENUS-style padded NV12.

IMX415 / V4L2 may provide tight NV12:

```text
Y plane:  width * height
UV plane: width * height / 2
Total:    width * height * 1.5
1280x720: 1,382,400 bytes
```

If OpenPilot expects padded height/stride, UV offset will be wrong. This corrupts color and model input.

Required helper:

```python
def get_modeld_nv12_info(width, height, tight=True):
    if tight:
        y_stride = width
        y_height = height
        uv_offset = width * height
        total_size = width * height * 3 // 2
    else:
        # existing device-specific padded layout
        ...
    return y_stride, y_height, uv_offset, total_size
```

Use tight layout for:

```text
USE_WEBCAM=1
RK3588 V4L2 native path
IMX415 NV12 path unless proven padded
```

---

# 6. RGA Brain

RGA is the Rockchip hardware accelerator for resize/convert/copy.

Use RGA for:

- NV12 resize
- format conversion
- crop
- scaling camera frames before model input

Do not use RGA with numpy arrays in production.

Correct:

```text
DMA-BUF fd -> RGA -> DMA-BUF fd
```

Incorrect:

```text
DMA-BUF -> CPU numpy -> RGA -> CPU numpy
```

Suggested API:

```python
class RGA:
    def resize_nv12(self, src_fd, src_w, src_h, dst_fd, dst_w, dst_h):
        ...
```

Expected performance target:

```text
preprocess resize/convert: <1-2 ms
```

---

# 7. RKNN Conversion Brain

## 7.1 Conversion Target

Output files:

```text
driving_vision.rknn
driving_policy.rknn
driving_vision_metadata.pkl
driving_policy_metadata.pkl
```

Target platform:

```text
rk3588
```

Quantization:

```text
INT8 where safe
FP16 fallback for unsupported/non-quantized ops
```

## 7.2 RKNN Toolkit Config

Use this as starting config:

```python
rknn.config(
    mean_values=[[0, 0, 0]],
    std_values=[[1, 1, 1]],
    target_platform="rk3588",
    quantized_dtype="asymmetric_quantized-8",
    quantized_method="channel",
    float_dtype="float16",
    optimization_level=3,
    quantized_algorithm="normal",
    compress_weight=True,
)
```

Try `kl_divergence` if accuracy is poor:

```python
quantized_algorithm="kl_divergence"
```

## 7.3 Required ONNX Fixes

### Fix 1 — GELU Approximation

Problem:

```text
Gelu(approximate="tanh") may not map cleanly to RKNN.
```

Fix:

```text
Rewrite GELU into primitive Mul/Add/Tanh nodes before conversion.
```

### Fix 2 — UINT8 Vision Inputs

Problem:

```text
Vision model may use UINT8 inputs.
RKNN conversion may reject or mishandle them.
```

Fix:

```text
Change model graph inputs to FLOAT16/FLOAT32.
Remove direct input Cast nodes.
Move normalization/preprocess outside or into supported graph form.
```

### Fix 3 — ReduceL2 FP16 Overflow

Problem:

```text
FP16 max finite value is 65504.
ReduceL2 square-sum can overflow.
```

Fix:

```text
ReduceL2(x) -> ReduceL2(x / 32) * 32
```

### Fix 4 — GatherND Negative Index

Problem:

```text
Policy model may use GatherND with negative indices.
RKNN can produce invalid outputs.
```

Fix:

```text
Replace negative GatherND crop with positive Slice.
Example:
Slice(features_buffer, axis=1, starts=16, ends=25)
```

### Fix 5 — NCHW vs NHWC

Problem:

```text
OpenPilot/tinygrad often uses NCHW.
RKNN/NPU path may expect NHWC.
```

Fix:

```python
nhwc = np.transpose(nchw, (0, 2, 3, 1))
```

Set RKNN config/layout accordingly and validate against metadata.

## 7.4 Calibration Dataset

Store calibration samples:

```text
tools/rknn/dataset/
```

Vision samples:

```text
input_imgs_*.npy
big_input_imgs_*.npy
shape examples: (1, 12, 128, 256)
```

Policy samples:

```text
features_buffer_*.npy
desire_*.npy
traffic_convention_*.npy
lateral_control_params_*.npy
prev_desired_curv_*.npy
```

Use real representative driving frames where possible.

Minimum dev count:

```text
11 samples
```

Better validation count:

```text
100+ frames
```

---

# 8. RKNN Runtime Brain

## 8.1 RKNNRunner Requirements

A correct runner must do all of this:

- Load `.rknn`
- Load matching `.pkl` metadata
- Validate expected inputs
- Convert layout if needed
- Assign strict NPU core
- Run inference
- Validate finite outputs
- Parse using metadata
- Return named tensors to existing modeld logic
- Fallback on runtime failure

## 8.2 Safe RKNNRunner Skeleton

```python
import os
import pickle
import numpy as np
from rknnlite.api import RKNNLite


class RKNNRunner:
    CORE_MAP = {
        0: RKNNLite.NPU_CORE_0,
        1: RKNNLite.NPU_CORE_1,
        2: RKNNLite.NPU_CORE_2,
    }

    def __init__(self, model_path, metadata_path, core_id, input_layout="nchw"):
        if core_id not in self.CORE_MAP:
            raise ValueError(f"Invalid RKNN core_id={core_id}. Use 0, 1, or 2.")

        self.model_path = model_path
        self.metadata_path = metadata_path
        self.core_id = core_id
        self.input_layout = input_layout

        with open(metadata_path, "rb") as f:
            self.metadata = pickle.load(f)

        self.input_shapes = self.metadata.get("input_shapes", {})
        self.output_slices = self.metadata.get("output_slices", None)
        if not self.output_slices:
            raise ValueError(f"{metadata_path} missing output_slices")

        self.rknn = RKNNLite()

        ret = self.rknn.load_rknn(model_path)
        if ret != 0:
            raise RuntimeError(f"Failed to load RKNN model: {model_path}")

        ret = self.rknn.init_runtime(core_mask=self.CORE_MAP[core_id])
        if ret != 0:
            raise RuntimeError(f"Failed to init RKNN runtime on core {core_id}")

    def _prepare_array(self, arr):
        arr = np.asarray(arr)

        if not np.all(np.isfinite(arr)):
            raise ValueError("RKNN input contains NaN or Inf")

        if self.input_layout.lower() == "nhwc" and arr.ndim == 4:
            # Convert NCHW -> NHWC only if the source is NCHW.
            # In production, validate this against metadata.
            arr = np.transpose(arr, (0, 2, 3, 1)).copy()

        return arr

    def infer(self, inputs):
        ordered = []
        for name in self.input_shapes.keys():
            if name not in inputs:
                raise KeyError(f"Missing RKNN input: {name}")
            ordered.append(self._prepare_array(inputs[name]))

        outputs = self.rknn.inference(inputs=ordered)
        if outputs is None:
            raise RuntimeError("RKNN inference returned None")

        for i, out in enumerate(outputs):
            if not np.all(np.isfinite(out)):
                raise RuntimeError(f"RKNN output {i} contains NaN or Inf")

        # Many converted models return one flat output, but do not assume
        # semantic meaning without metadata.
        flat = np.concatenate([np.asarray(o).reshape(-1) for o in outputs])

        parsed = {}
        for name, sl in self.output_slices.items():
            parsed[name] = flat[sl]

        return parsed
```

## 8.3 Correct Core Assignment

Example:

```python
vision_runner = RKNNRunner(
    "selfdrive/modeld/models/driving_vision.rknn",
    "selfdrive/modeld/models/driving_vision_metadata.pkl",
    core_id=int(os.getenv("RKNN_VISION_CORE", "0")),
    input_layout=os.getenv("MODELD_VISION_RKNN_INPUT_LAYOUT", "nhwc"),
)

policy_runner = RKNNRunner(
    "selfdrive/modeld/models/driving_policy.rknn",
    "selfdrive/modeld/models/driving_policy_metadata.pkl",
    core_id=int(os.getenv("RKNN_POLICY_CORE", "1")),
    input_layout=os.getenv("MODELD_POLICY_RKNN_INPUT_LAYOUT", "nhwc"),
)
```

Reject:

```text
missing core env -> fallback to all cores
invalid core -> auto mode
runtime error -> publish bad data
```

## 8.4 Fallback Logic

Pseudo-flow:

```python
try:
    out = rknn_runner.infer(inputs)
except Exception as e:
    cloudlog.exception("RKNN failed, falling back")
    out = fallback_runner.infer(inputs)
```

Fallback can be:

```text
TinygradRunner
ONNXRunner
CPU debug runner
```

---

# 9. Environment Brain

## 9.1 Dev Boot Environment

```bash
export USE_WEBCAM=1
export ROAD_CAM=0
export NO_DM=1
export NO_IMU=1
export WEBCAM_WIDTH=1280
export WEBCAM_HEIGHT=720
export WEBCAM_FPS=20
export WEBCAM_FOCAL=900.0
```

## 9.2 RKNN Environment

```bash
export OPENPILOT_MODELD_BACKEND=rknn
export RKNN_VISION_CORE=0
export RKNN_POLICY_CORE=1
export MODELD_VISION_RKNN_INPUT_LAYOUT=nhwc
export MODELD_POLICY_RKNN_INPUT_LAYOUT=nhwc
export MODELD_WARP_OUTPUT_LAYOUT=nhwc
```

## 9.3 RK3588 Stability Environment

```bash
export DISABLE_JIT_ALIAS_COPY=1
export CAMERAD_CORE_POOL=6
export MODELD_CORE_POOL=4,5,6,7
```

## 9.4 Example Launch Script

```bash
#!/usr/bin/env bash
set -e

export USE_WEBCAM=1
export ROAD_CAM=${ROAD_CAM:-0}
export NO_DM=1
export NO_IMU=1

export WEBCAM_WIDTH=1280
export WEBCAM_HEIGHT=720
export WEBCAM_FPS=20
export WEBCAM_FOCAL=900.0

export OPENPILOT_MODELD_BACKEND=rknn
export RKNN_VISION_CORE=0
export RKNN_POLICY_CORE=1
export MODELD_VISION_RKNN_INPUT_LAYOUT=nhwc
export MODELD_POLICY_RKNN_INPUT_LAYOUT=nhwc
export MODELD_WARP_OUTPUT_LAYOUT=nhwc

export DISABLE_JIT_ALIAS_COPY=1
export CAMERAD_CORE_POOL=6
export MODELD_CORE_POOL=4,5,6,7

./launch_openpilot.sh
```

---

# 10. Sysfs / Thermal / Frequency Brain

## 10.1 CPU Governor

Target sysfs:

```text
/sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
```

Set:

```bash
echo userspace | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
```

Common target:

```text
A76 big cores: around 2.2-2.4 GHz if cooling allows
A55 little cores: around 1.8 GHz
```

## 10.2 NPU Frequency

Possible path:

```text
/sys/class/devfreq/fdab0000.npu/cur_freq
```

Target:

```text
1,000,000,000 Hz
```

Also inspect:

```bash
ls /sys/class/devfreq/
cat /sys/class/devfreq/*npu*/available_frequencies
cat /sys/class/devfreq/*npu*/cur_freq
```

## 10.3 Thermal Zones

Possible zones:

```text
/sys/class/thermal/thermal_zone0/temp  # SoC
/sys/class/thermal/thermal_zone1/temp  # GPU
/sys/class/thermal/thermal_zone2/temp  # NPU
```

Do not assume numbering blindly. Identify names:

```bash
for z in /sys/class/thermal/thermal_zone*; do
  echo "$z: $(cat $z/type 2>/dev/null) $(cat $z/temp 2>/dev/null)"
done
```

## 10.4 Fan PWM

Possible path:

```text
/sys/class/hwmon/hwmon2/pwm1
```

But `hwmon2` can change. Search:

```bash
find /sys/class/hwmon -name "pwm*"
```

Thermal policy:

```text
<65°C: low fan
65-75°C: medium fan
75-85°C: high fan
>85°C: critical, reduce load or warn
```

---

# 11. Build Brain

## 11.1 Submodules

Always initialize:

```bash
git submodule update --init --recursive
```

Important submodules may include:

```text
cereal
msgq
opendbc
tinygrad
```

## 11.2 SCons

Common build:

```bash
scons -j$(nproc)
```

Some RK3588 forks may need:

```bash
QCOM=1 scons -j$(nproc)
```

Note:

```text
Only use QCOM=1 if the fork expects it for larch64/tinygrad/platform paths.
Do not blindly enable QCOM behavior if it turns on TICI-only services.
```

---

# 12. Validation Brain

## 12.1 Minimum Validation Before Calling RKNN “Working”

Do not trust “it runs” alone.

Required:

```text
1. modeld starts
2. RKNN models load
3. NPU cores assigned correctly
4. output values finite
5. output shapes match metadata
6. modelV2 publishes
7. planner receives sane modelV2
8. UI shows path/lane/road edge
9. fallback works when RKNN is disabled
10. no crash after restart
```

## 12.2 Cross-Runtime Correlation

Procedure:

```text
Run same 100+ frames through Tinygrad/ONNX.
Save reference outputs.
Run same frames through RKNN.
Compare outputs by named metadata slices.
```

Pass target:

```text
correlation > 0.995 for major vision/policy outputs
no NaN
no Inf
hidden state persists
```

Do not compare against FP16 ONNXRuntime CPU if known wrong for the fork. Use FP32 reference.

## 12.3 Stress Test

Minimum:

```text
1 hour continuous run
```

Monitor:

```bash
top
htop
watch -n 1 cat /sys/class/thermal/thermal_zone*/temp
watch -n 1 cat /sys/class/devfreq/*npu*/cur_freq
```

Watch for:

- camera frame drops
- modeld restart loop
- NPU errors
- memory leak
- CPU thermal throttling
- UI freeze
- VisionIPC disconnects

## 12.4 Recovery Test

Test manager recovery:

```bash
pkill -f modeld
pkill -f camerad
pkill -f webcamerad
```

Expected:

```text
manager restarts process
VisionIPC reconnects
modelV2 resumes
no permanent UI crash
```

## 12.5 CAN Test

If using SocketCAN:

```bash
ip link show
ip -details link show can0
candump can0
```

Set bitrate example:

```bash
sudo ip link set can0 down
sudo ip link set can0 type can bitrate 500000
sudo ip link set can0 up
```

---

# 13. Known Quirks and Failure Modes

## 13.1 `get_device_type()` Returning `rk3588`

Symptom:

```text
KeyError in camera intrinsics / DEVICE_CAMERAS
```

Fix:

```python
get_device_type() -> "pc"
```

Or add a real RK3588 camera config everywhere needed.

## 13.2 Driver Monitoring Enabled Without Driver Cam

Symptom:

```text
dmonitoringmodeld waits forever or spins on VisionIPC
```

Fix:

```bash
export NO_DM=1
```

## 13.3 IMU Not Present

Symptom:

```text
location/sensord errors
```

Fix first boot:

```bash
export NO_IMU=1
```

Later add real IMU support.

## 13.4 RKNN Outputs NaN/Inf

Causes:

- bad conversion
- wrong input layout
- negative GatherND
- ReduceL2 overflow
- wrong calibration
- wrong metadata slicing

Fix:

```text
stop publishing output
fallback
inspect conversion
compare by slices
```

## 13.5 Hidden State All Zeros

Likely cause:

```text
NCHW/NHWC mismatch
```

Fix:

```python
np.transpose(x, (0, 2, 3, 1))
```

Then validate shapes.

## 13.6 Color / Model Looks Wrong

Likely cause:

```text
NV12 UV offset wrong
stride/padding mismatch
RGB/BGR/YUV mismatch
```

Fix:

```text
validate NV12 layout
dump test frame
compare CPU decoded image
check tight vs padded NV12
```

## 13.7 Panfrost / Rusticl OpenCL Problems

Possible issue:

```text
InvalidBitWidth: Invalid bit width in input: 128
```

Fix:

```text
Use CPU/LLVM fallback for that path.
Use RGA for preprocessing where possible.
Do not block RKNN integration on GPU OpenCL policy path.
```

## 13.8 FLOAT16 ONNXRuntime Is Not Always a Good Reference

If grouped convolution or specific ops are wrong in FP16 CPU reference, use FP32 ONNX reference.

---

# 14. Architecture Diagrams

## 14.1 Whole System Flow

```text
[IMX415 Sensor]
      |
      v
[MIPI CSI-2]
      |
      v
[Rockchip CSI2 DPHY]
      |
      v
[RKCIF / RKISP]
      |
      v
[V4L2 NV12 DMA-BUF]
      |
      +------------------------------+
      |                              |
      v                              v
[VisionIPC fd passing]          [EGLImage import]
      |                              |
      v                              v
[modeld]                       [Mali GPU / UI]
      |
      v
[RKNN Vision Core 0]
      |
      v
[RKNN Policy Core 1]
      |
      v
[metadata slicing]
      |
      v
[modelV2]
      |
      +-------------+--------------+
      |             |              |
      v             v              v
[plannerd]     [controlsd]     [selfdrived]
      |             |
      v             v
[plan]        [carControl]
                    |
                    v
              [CAN / Panda / SocketCAN]
                    |
                    v
              [Vehicle actuators]
```

## 14.2 Development Path

```text
USB camera or IMX415
  -> OpenCV
  -> numpy
  -> webcamerad
  -> VisionIPC
  -> modeld
  -> Tinygrad/ONNX/RKNN
  -> modelV2
```

Use only to make the repo boot.

## 14.3 Production Path

```text
IMX415
  -> RKISP
  -> V4L2 NV12 DMA-BUF
  -> VisionIPC fd
  -> modeld
  -> RKNN
  -> modelV2
```

---

# 15. AI Agent Work Instructions

When an AI agent works on this repo, it must follow this sequence.

## 15.1 First Read

Read:

```text
SECONDBRAIN.md
README.md
GOD.md
GOD2.md
audit.md
commit.md
```

If documents conflict:

```text
audit.md and latest SECONDBRAIN.md win for RK3588 production issues.
```

## 15.2 Before Editing

Find actual files:

```bash
find . -path "*modeld*" -maxdepth 5
find . -path "*hardware*" -maxdepth 5
find . -path "*camera*" -maxdepth 5
grep -R "OPENPILOT_MODELD_BACKEND" -n .
grep -R "RKNN" -n .
grep -R "USE_WEBCAM" -n .
grep -R "NO_DM" -n .
```

## 15.3 Forbidden AI Behavior

Do not:

- invent files without checking repo structure
- patch planner to hide model issues
- remove Tinygrad/ONNX fallback
- use `NPU_CORE_ALL` to “make it work”
- hardcode output slices
- remove validation because it fails
- claim zero-copy while still using OpenCV/numpy
- claim production-ready without validation artifacts

## 15.4 Required AI Output After Patching

Every patch should produce:

```text
1. What files changed
2. Why each file changed
3. How to run
4. How to validate
5. Fallback path still works or not
6. Known remaining gaps
```

---

# 16. Final Checklists

## 16.1 Boot Checklist

```text
[ ] Repo builds
[ ] Manager starts
[ ] UI starts
[ ] No TICI/comma hardware crash
[ ] USE_WEBCAM path works
[ ] NO_DM disables driver monitoring
[ ] NO_IMU disables IMU dependency
[ ] Camera feed visible
```

## 16.2 Camera Checklist

```text
[ ] IMX415 detected in dmesg
[ ] media-ctl graph correct
[ ] v4l2-ctl shows NV12 support
[ ] 1280x720 @ 20fps configured
[ ] tight NV12 layout handled
[ ] no OpenCV in production path
[ ] DMA-BUF fds exported
[ ] VisionIPC receives frames
```

## 16.3 RKNN Checklist

```text
[ ] driving_vision.rknn present
[ ] driving_policy.rknn present
[ ] metadata .pkl files present
[ ] metadata has input_shapes
[ ] metadata has output_slices
[ ] vision uses NPU core 0
[ ] policy uses NPU core 1
[ ] no NPU_CORE_AUTO
[ ] no NPU_CORE_ALL
[ ] np.isfinite checks active
[ ] runtime fallback active
[ ] no hardcoded semantic outputs[0]
```

## 16.4 Validation Checklist

```text
[ ] 100+ frame reference outputs saved
[ ] 100+ frame RKNN outputs saved
[ ] output correlation checked
[ ] hidden state persistence checked
[ ] modelV2 schema unchanged
[ ] planner receives sane model
[ ] UI path/lane visible
[ ] one-hour stress test passed
[ ] thermal log saved
[ ] restart/recovery test passed
```

## 16.5 Production Checklist

```text
[ ] IMX415 native V4L2 path
[ ] DMA-BUF zero-copy
[ ] RGA or GPU preprocess target documented
[ ] RKNN core assignment strict
[ ] fallback available
[ ] CPU load acceptable
[ ] NPU frequency locked or monitored
[ ] fan/thermal control working
[ ] CAN path verified
[ ] no schema/control hacks
```

---

# 17. Final Declaration

This file is the working second brain for RK3588 OpenPilot porting.

A correct RK3588 fork should:

```text
boot safely,
read one IMX415 road camera,
avoid driver-camera blocking,
run modeld with RKNN when selected,
preserve Tinygrad/ONNX fallback,
publish valid modelV2,
avoid planner/control hacks,
and move toward true DMA-BUF zero-copy production camera input.
```

If something fails, debug in this order:

```text
1. Boot/env gates
2. Camera detection
3. NV12 layout
4. VisionIPC frame delivery
5. RKNN model loading
6. Input layout
7. Output finite validation
8. Metadata slicing
9. modelV2 publishing
10. planner/control downstream
```

Do not call the port complete until validation artifacts exist.

---

# Additional Raw Plan: RK3588_PORT_PLAN.md

**Status:** Pending Approval
**Target Repo:** sunnypilot-pc
**Master Reference:** `ai/BRAIN.md` (V10.3)

## 1. Objective

Port the Sunnypilot-PC repository to run natively on Orange Pi 5 (RK3588) with a single Sony IMX415 camera. The ultimate goal is C++ RKNN NPU inference for the driving model, replacing the CPU ONNX/Tinygrad backend, while strictly preserving producer-side semantics and planner/controls safety.

## 2. Current State vs. Target State

| Component | Current State (sunnypilot-pc) | Target State (RK3588 Native) |
|---|---|---|
| **Hardware** | `PC=True`, `TICI=False`. No RK3588 awareness. | `RK3588=True`. Sysfs NPU/DDR freq locking, thermal monitoring. |
| **Camera** | `tools/webcam/camera.py` (OpenCV MJPG -> BGR -> NV12 CPU copy). | Native V4L2 `NV12`/`NV12M` capture from `/dev/video11`. Copy to VisionIPC first, DMA-BUF zero-copy later. |
| **Camera Intrinsics** | TICI defaults (focal=2648). | IMX415 defaults (1280x720, focal=900.0). |
| **Model Inference** | Python ONNX/Tinygrad (CPU). ~300ms latency. | C++ RKNN Runner via Cython. Strict Core 0 (Vision) / Core 1 (Policy). ~17ms latency. |
| **Output Parsing** | Python based. | Metadata `.pkl` driven slicing. `std::isfinite()` validation. Fallback to ONNX on NPU failure. |

## 3. Gaps to Address

1. **Hardware Detection:** `system/hardware/__init__.py` lacks device-tree RK3588 detection.
2. **V4L2 HAL:** Missing `common/hardware/rk3588/` directory with V4L2 and NPU C++ wrappers.
3. **Intrinsics:** `common/transformations/camera.py` will crash if `get_device_type()` returns `"rk3588"` (must return `"pc"` hack).
4. **Build System:** `selfdrive/modeld/SConscript` does not compile `rknnmodel.cc` or link `librknnrt.so`.
5. **Model Runner:** `selfdrive/modeld/modeld.py` lacks `OPENPILOT_MODELD_BACKEND=rknn` gate.

## 4. File-by-File Implementation Plan

### Phase 1: Hardware Abstraction & Bootstrapping

- **`system/hardware/__init__.py`**
  - Add `_is_rk3588()` device tree check.
  - Map `HARDWARE = RK3588Hardware(detected=True)` when true.
- **`common/hardware/rk3588/hardware.py`** (New)
  - Implement `RK3588Hardware(HardwareBase)`.
  - `get_device_type()` returns `"pc"` (with documented warning).
  - `initialize_hardware()` writes NPU (1GHz) and DDR (2.112GHz) sysfs freq locks (to be run via systemd).
- **`system/manager/process_config.py`**
  - Ensure `NO_DM=1` and `NO_IMU=1` defaults are safe for single-cam OPi5.

### Phase 2: Camera & VisionIPC (Fast V4L2 Copy Path)

- **`common/hardware/rk3588/camera/v4l2.py`** (New)
  - Auto-detect `V4L2_BUF_TYPE_VIDEO_CAPTURE` vs `MPLANE` (`NV12` vs `NV12M`).
  - Implement `open`, `set_format`, `request_buffers`, `start_streaming`, `capture_frame`.
- **`common/hardware/rk3588/camera/csi.py`** (New)
  - `IMX415Camera` class wrapping V4L2. Defaults: 1280x720 @ 20fps.
- **`tools/webcam/camerad.py`**
  - Gate camera initialization: if `RK3588=True`, use `IMX415Camera` instead of `CameraMJPG`.
  - Copy V4L2 NV12 frame into VisionIPC buffer. Do NOT attempt zero-copy DMA-BUF fd passing yet.
- **`common/transformations/camera.py`**
  - Override `DEVICE_CAMERAS[("pc", "unknown")]` with `CameraConfig(1280, 720, 900.0)` when `RK3588` env is active.
- **`selfdrive/modeld/models/commonmodel.cc`**
  - Ensure `DrivingModelFrame.prepare()` reads the tight NV12 layout correctly (no padded VENUS stride assumptions).

### Phase 3: C++ RKNN Runner Integration

- **`selfdrive/modeld/runners/rknnmodel.cc` & `rknnmodel.h`** (New)
  - `rknn_init(&ctx, model, size, 0, nullptr)`.
  - Strict `rknn_set_core_mask(ctx, RKNN_NPU_CORE_0)` (Vision) / `RKNN_NPU_CORE_1` (Policy).
  - Verify inputs (dtype, NCHW/NHWC, byte size). `rknn_inputs_set`.
  - `rknn_run(ctx, nullptr)`. `rknn_outputs_get`.
  - C++ `std::isfinite()` validation on all float outputs.
- **`selfdrive/modeld/runners/rknnmodel_pyx.pyx`** (New)
  - Cython wrapper to pass numpy arrays to C++ and return parsed outputs.
- **`selfdrive/modeld/runners/__init__.py`**
  - Export `RKNNModel`.
- **`selfdrive/modeld/SConscript`**
  - Add `rknnmodel.cc` to sources. Link `librknnrt.so`. Build `.pyx` extension.
- **`selfdrive/modeld/modeld.py`**
  - Read `OPENPILOT_MODELD_BACKEND`. If `=rknn`, load `.rknn` models and init `RKNNModel`.
  - Slice outputs via `driving_vision_metadata.pkl`.
  - If NPU inference fails, catch exception, log, reset hidden state, and fall back to ONNX.

## 5. Validation & Test Commands

Before integrating modeld, verify the V4L2 camera pipeline:

```bash
# 1. Verify media graph
media-ctl -p

# 2. Check formats on video11
v4l2-ctl -d /dev/video11 --list-formats-ext
v4l2-ctl -d /dev/video11 --get-fmt-video

# 3. Test raw capture
v4l2-ctl -d /dev/video11 --stream-mmap --stream-count=100 --stream-to=/tmp/imx415.raw

# 4. Test OpenPilot boot (no model)
NOBOARD=1 NOSENSOR=1 FORCE_IGNITION_ON=1 USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1 NO_IMU=1 ./launch_openpilot.sh
```


---

# Raw GitHub Folder Copy: Deggory/prouduct-test/rk3588

Source: https://github.com/Deggory/prouduct-test/tree/main/rk3588
Copied: 2026-06-25
Status: raw folder data copied only from `rk3588/`; outside-repo-folder data intentionally excluded.

## Included Files

- ` checklists/camera_checklist.md`
- ` checklists/production_checklist.md`
- ` checklists/rknn_checklist.md`
- ` checklists/validation_checklist.md`
- `BRAIN.md`
- `BRAIN_FINAL.md`
- `BRAIN_MD_V10_5.md`
- `README.md`
- `ai/camera.md`
- `ai/deployment.md`
- `ai/modeld.md`
- `ai/performance.md`
- `ai/rknn.md`
- `ai/validation.md`
- `ai/visionipc.md`
- `commit.md`
- `diagrams/camera_pipeline.md`
- `diagrams/deployment_pipeline.md`
- `diagrams/modeld_pipeline.md`
- `diagrams/rknn_pipeline.md`
- `examples/deployment_example.md`
- `examples/imx415_rkisp_example.md`
- `examples/modeld_patch_example.md`
- `examples/rknn_runner_example.md`
- `references/imx415.md`
- `references/model_metadata.md`
- `references/openpilot_architecture.md`
- `references/rk3588.md`
- `references/visionipc.md`
- `templates/deployment_report_template.md`
- `templates/patch_template.md`
- `templates/performance_report_template.md`
- `templates/validation_report_template.md`


---

## File: ` checklists/camera_checklist.md`

<!-- BEGIN  checklists/camera_checklist.md -->

# CAMERA_CHECKLIST.MD (Authoritative Version)

# Engineering Checklist + Validation Checklist + Production Checklist + AI Agent Operating Checklist

Version: 3.0

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Sensor:

* IMX415

Target Runtime:

* RKISP
* V4L2
* VisionIPC
* DMA-BUF
* EGLImage
* OpenCL
* RKNN

---

# Section A — Pre-Bringup Checklist

## Hardware Verification

Board Power Stable

[ ]

Camera Connected

[ ]

FFC Orientation Verified

[ ]

MIPI Connector Locked

[ ]

Camera Detected Physically

[ ]

No Visible Damage

[ ]

---

## Operating System Verification

Ubuntu Installed

[ ]

Kernel Boot Successful

[ ]

SSH Accessible

[ ]

Storage Healthy

[ ]

No Critical Boot Errors

[ ]

---

## RK3588 Verification

CPU Detected

[ ]

GPU Detected

[ ]

NPU Detected

[ ]

ISP Detected

[ ]

RGA Detected

[ ]

DMA-BUF Support Present

[ ]

---

# Section B — IMX415 Bring-Up Checklist

## Sensor Detection

Sensor Driver Loaded

[ ]

Sensor Enumerated

[ ]

No Probe Errors

[ ]

No Kernel Warnings

[ ]

No I2C Errors

[ ]

---

## MIPI CSI Validation

MIPI Link Active

[ ]

Lane Configuration Verified

[ ]

No Packet Errors

[ ]

No Link Resets

[ ]

No CRC Errors

[ ]

---

## Sensor Configuration

Resolution Correct

[ ]

FPS Correct

[ ]

Exposure Working

[ ]

Gain Working

[ ]

Image Stable

[ ]

---

# Section C — RKISP Checklist

## ISP Startup

RKISP Loaded

[ ]

RKISP Streaming

[ ]

No ISP Errors

[ ]

No ISP Resets

[ ]

---

## ISP Output

Frames Generated

[ ]

NV12 Output Verified

[ ]

Correct Resolution

[ ]

Correct FPS

[ ]

No Corruption

[ ]

---

## Image Quality

Exposure Correct

[ ]

White Balance Correct

[ ]

Noise Acceptable

[ ]

No Artifacts

[ ]

No Frame Tearing

[ ]

---

# Section D — V4L2 Checklist

## Device Validation

Video Device Present

[ ]

Device Accessible

[ ]

Permissions Correct

[ ]

---

## Stream Validation

Streaming Successful

[ ]

No Frame Drops

[ ]

No Buffer Errors

[ ]

Stable Operation

[ ]

---

## Format Validation

NV12 Selected

[ ]

Width Correct

[ ]

Height Correct

[ ]

Stride Verified

[ ]

Buffer Size Verified

[ ]

---

# Section E — NV12 Checklist

## Frame Layout

Y Plane Correct

[ ]

UV Plane Correct

[ ]

Offsets Verified

[ ]

Layout Verified

[ ]

---

## Tight vs Padded Validation

Stride Recorded

[ ]

Visible Width Recorded

[ ]

Visible Height Recorded

[ ]

Padding Recorded

[ ]

---

## Corruption Validation

No Green Image

[ ]

No Purple Image

[ ]

No Split Frame

[ ]

No Repeated Bottom Region

[ ]

---

# Section F — DMA-BUF Checklist

## Export Validation

DMA-BUF Enabled

[ ]

FD Export Successful

[ ]

FD Reuse Verified

[ ]

No Lifetime Errors

[ ]

---

## Import Validation

Import Successful

[ ]

VisionIPC Compatible

[ ]

OpenCL Compatible

[ ]

EGL Compatible

[ ]

---

## Stability Validation

No Corruption

[ ]

No FD Leaks

[ ]

No Buffer Reuse Errors

[ ]

No Synchronization Errors

[ ]

---

# Section G — VisionIPC Checklist

## Stream Validation

Road Camera Stream

[ ]

Frames Arriving

[ ]

Timestamps Valid

[ ]

Ordering Correct

[ ]

---

## Timing Validation

Monotonic Timestamps

[ ]

Latency Measured

[ ]

No Queue Overflow

[ ]

No Drops

[ ]

---

## Replay Validation

Replay Route Works

[ ]

Replay Matches Live Input

[ ]

No Replay Corruption

[ ]

---

# Section H — EGLImage Checklist

## GPU Preview Validation

DMA-BUF Import

[ ]

EGLImage Creation

[ ]

Texture Creation

[ ]

Preview Visible

[ ]

---

## UI Validation

Preview Stable

[ ]

No Flicker

[ ]

No Corruption

[ ]

Overlay Visible

[ ]

---

## Performance Validation

GPU Path Enabled

[ ]

CPU Copies Reduced

[ ]

Latency Recorded

[ ]

---

# Section I — Intrinsics Checklist

## Camera Geometry

Width Verified

[ ]

Height Verified

[ ]

Focal Length Verified

[ ]

Principal Point Verified

[ ]

---

## Calibration Data

Intrinsics File Exists

[ ]

Values Valid

[ ]

Version Recorded

[ ]

---

# Section J — Extrinsics Checklist

## Mount Geometry

Pitch Recorded

[ ]

Yaw Recorded

[ ]

Roll Recorded

[ ]

Mount Position Recorded

[ ]

---

## Alignment

Camera Centered

[ ]

Horizon Correct

[ ]

Road Alignment Correct

[ ]

---

# Section K — Warp Checklist

## Warp Generation

Warp Matrix Generated

[ ]

Transform Valid

[ ]

Scale Correct

[ ]

Alignment Correct

[ ]

---

## Overlay Validation

Path Overlay Correct

[ ]

Lane Overlay Correct

[ ]

Road Edge Overlay Correct

[ ]

Lead Vehicle Overlay Correct

[ ]

---

# Section L — OpenPilot Integration Checklist

## Camerad

Frames Received

[ ]

Timestamps Correct

[ ]

No Errors

[ ]

---

## Modeld

Frames Consumed

[ ]

Tensor Generation Works

[ ]

No Runtime Errors

[ ]

---

## Planner

modelV2 Published

[ ]

Planner Alive

[ ]

Planner Stable

[ ]

---

# Section M — Performance Checklist

## Camera Timing

Capture Time Measured

[ ]

Publish Time Measured

[ ]

Receive Time Measured

[ ]

---

## Pipeline Timing

Camera → modelV2

Measured

[ ]

Target < 30 ms

[ ]

---

## UI Timing

Camera → UI

Measured

[ ]

Target < 35 ms

[ ]

---

# Section N — Stress Checklist

## Long Duration Test

1 Hour Test

[ ]

4 Hour Test

[ ]

---

## Stability

No Crashes

[ ]

No Camera Disconnects

[ ]

No ISP Failures

[ ]

No DMA-BUF Failures

[ ]

---

## Thermal Stability

CPU Stable

[ ]

GPU Stable

[ ]

NPU Stable

[ ]

No Throttling

[ ]

---

# Section O — Recovery Checklist

## Restart Tests

Camera Restart

[ ]

RKISP Restart

[ ]

Replay Restart

[ ]

Modeld Restart

[ ]

---

## Recovery

Automatic Recovery Works

[ ]

No Corruption After Recovery

[ ]

No Data Loss

[ ]

---

# Section P — Production Readiness Checklist

## Validation

Sensor PASS

[ ]

MIPI PASS

[ ]

RKISP PASS

[ ]

V4L2 PASS

[ ]

NV12 PASS

[ ]

DMA-BUF PASS

[ ]

VisionIPC PASS

[ ]

Warp PASS

[ ]

Replay PASS

[ ]

---

## Performance

Latency PASS

[ ]

FPS PASS

[ ]

Memory PASS

[ ]

Thermal PASS

[ ]

---

## Deployment

Documentation Complete

[ ]

Validation Reports Complete

[ ]

Performance Reports Complete

[ ]

Deployment Reports Complete

[ ]

Rollback Plan Verified

[ ]

---

# Final Camera Certification

Hardware:

---

Camera:

---

Resolution:

---

FPS:

---

DMA-BUF:

YES / NO

EGLImage:

YES / NO

Production Ready:

YES / NO

Reviewer:

---

Date:

---

Result:

PASS / FAIL


<!-- END  checklists/camera_checklist.md -->

---

## File: ` checklists/production_checklist.md`

<!-- BEGIN  checklists/production_checklist.md -->

# PRODUCTION_CHECKLIST.MD (Authoritative Version)

# Engineering Checklist + Production Certification Checklist + Release Readiness Checklist + Deployment Approval Checklist + AI Agent Operating Checklist

Version: 3.0

Target Platforms:

* OpenPilot
* Sunnypilot
* FrogPilot
* OPKR
* KisaPilot

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Runtime:

* RKNN
* Tinygrad
* ONNX Runtime

Target Camera:

* IMX415
* RKISP
* DMA-BUF
* VisionIPC
* EGLImage

Production Goal:

Certified Production Deployment

---

# Section A — Production Certification Philosophy

## Certification Rule

Production deployment requires:

Architecture PASS
↓
Validation PASS
↓
Performance PASS
↓
Stress PASS
↓
Recovery PASS
↓
Deployment PASS

Failure at any stage blocks deployment.

---

## Certification Principle

Production Ready means:

Correct

Stable

Measurable

Recoverable

Documented

Repeatable

---

## Forbidden Assumptions

Never certify production because:

Build succeeds

UI renders

Camera displays

Model runs

Certification requires full validation.

---

# Section B — Repository Certification

## Repository Verification

Repository Located

[ ]

Repository Inventory Generated

[ ]

Architecture Inventory Generated

[ ]

Runtime Inventory Generated

[ ]

Metadata Inventory Generated

[ ]

---

## Source Integrity

Git Repository Clean

[ ]

Branch Recorded

[ ]

Commit Recorded

[ ]

Version Recorded

[ ]

---

## Release Integrity

Release Tag Created

[ ]

Release Notes Created

[ ]

Artifacts Versioned

[ ]

---

## Repository Certification

PASS

[ ]

---

# Section C — Hardware Certification

## RK3588 Verification

CPU Available

[ ]

GPU Available

[ ]

NPU Available

[ ]

ISP Available

[ ]

RGA Available

[ ]

DMA-BUF Available

[ ]

---

## Camera Hardware

IMX415 Connected

[ ]

Sensor Detected

[ ]

No Hardware Errors

[ ]

---

## Storage

Storage Healthy

[ ]

Sufficient Free Space

[ ]

No Filesystem Errors

[ ]

---

## Hardware Certification

PASS

[ ]

---

# Section D — Camera Production Certification

## Sensor Validation

Sensor PASS

[ ]

---

## MIPI Validation

MIPI PASS

[ ]

---

## RKISP Validation

RKISP PASS

[ ]

---

## V4L2 Validation

V4L2 PASS

[ ]

---

## NV12 Validation

NV12 PASS

[ ]

---

## DMA-BUF Validation

DMA-BUF PASS

[ ]

---

## EGLImage Validation

EGLImage PASS

[ ]

---

## Intrinsics Validation

PASS

[ ]

---

## Warp Validation

PASS

[ ]

---

## Replay Validation

PASS

[ ]

---

## Camera Certification

PASS

[ ]

---

# Section E — VisionIPC Certification

## Stream Validation

Road Camera Stream PASS

[ ]

Frames Arrive Correctly

[ ]

No Corruption

[ ]

No Drops

[ ]

---

## Timestamp Validation

Monotonic

[ ]

Stable

[ ]

---

## Replay Validation

Replay PASS

[ ]

---

## VisionIPC Certification

PASS

[ ]

---

# Section F — Runtime Certification

## OpenCL

loadyuv.cl PASS

[ ]

transform.cl PASS

[ ]

Tensor Generation PASS

[ ]

---

## Metadata

Metadata Located

[ ]

Metadata Validated

[ ]

Metadata Hash Verified

[ ]

Metadata PASS

[ ]

---

## Vision Runtime

Vision Model PASS

[ ]

Correlation > 0.995

[ ]

---

## Policy Runtime

Policy Model PASS

[ ]

Correlation > 0.995

[ ]

---

## Hidden State

Persistence Verified

[ ]

Temporal Stability Verified

[ ]

---

## Runtime Certification

PASS

[ ]

---

# Section G — modeld Certification

## Runtime Startup

modeld Starts

[ ]

No Runtime Errors

[ ]

No Crashes

[ ]

---

## Publishing

modelV2 Published

[ ]

cameraOdometry Published

[ ]

Planner Receives Messages

[ ]

---

## Stability

100 Frame Validation PASS

[ ]

1000 Frame Validation PASS

[ ]

---

## modeld Certification

PASS

[ ]

---

# Section H — Planner Certification

## Planner Health

Planner Alive

[ ]

Planner Stable

[ ]

---

## modelV2 Validation

Schema Correct

[ ]

Units Correct

[ ]

Frequency Correct

[ ]

---

## Overlay Validation

Path Correct

[ ]

Lane Correct

[ ]

Road Edge Correct

[ ]

Lead Vehicle Correct

[ ]

---

## Replay Validation

Replay PASS

[ ]

---

## Planner Certification

PASS

[ ]

---

# Section I — Performance Certification

## Camera → modelV2

Measured

[ ]

Target < 30 ms

[ ]

Preferred < 25 ms

[ ]

---

## Camera → UI

Measured

[ ]

Target < 35 ms

[ ]

---

## Vision Runtime

Average < 12 ms

[ ]

95% Stable

[ ]

---

## Policy Runtime

Average < 5 ms

[ ]

95% Stable

[ ]

---

## FPS

Measured

[ ]

Target Achieved

[ ]

---

## Performance Certification

PASS

[ ]

---

# Section J — Resource Certification

## CPU

Utilization Recorded

[ ]

Affinity Verified

[ ]

No Unexpected Migration

[ ]

---

## GPU

Utilization Recorded

[ ]

GPU Preview Path Verified

[ ]

---

## NPU

Vision Core 0

[ ]

Policy Core 1

[ ]

Core Assignment Verified

[ ]

---

## Memory

Peak Recorded

[ ]

No Leak Detected

[ ]

---

## Resource Certification

PASS

[ ]

---

# Section K — Thermal Certification

## CPU

Temperature Recorded

[ ]

No Throttling

[ ]

---

## GPU

Temperature Recorded

[ ]

No Throttling

[ ]

---

## NPU

Temperature Recorded

[ ]

No Throttling

[ ]

---

## Thermal Certification

PASS

[ ]

---

# Section L — Stress Certification

## Runtime Stability

1 Hour PASS

[ ]

4 Hour PASS

[ ]

---

## Camera Stability

No Disconnects

[ ]

No ISP Failures

[ ]

No DMA-BUF Failures

[ ]

---

## Runtime Stability

No RKNN Failures

[ ]

No modeld Failures

[ ]

No Planner Failures

[ ]

---

## Latency Stability

No Significant Drift

[ ]

No Queue Growth

[ ]

---

## Stress Certification

PASS

[ ]

---

# Section M — Recovery Certification

## Camera Recovery

Camera Restart PASS

[ ]

---

## Runtime Recovery

RKNN Restart PASS

[ ]

modeld Restart PASS

[ ]

---

## Replay Recovery

Replay Restart PASS

[ ]

---

## Recovery Certification

PASS

[ ]

---

# Section N — Rollback Certification

## Rollback Package

Exists

[ ]

---

## Known Good Build

Stored

[ ]

Verified

[ ]

---

## Rollback Procedure

Documented

[ ]

Tested

[ ]

---

## Rollback Certification

PASS

[ ]

---

# Section O — Documentation Certification

## Required Documents

camera.md

[ ]

visionipc.md

[ ]

modeld.md

[ ]

rknn.md

[ ]

validation.md

[ ]

performance.md

[ ]

deployment.md

[ ]

---

## Required Reports

Validation Report

[ ]

Performance Report

[ ]

Deployment Report

[ ]

---

## Required Checklists

camera_checklist.md

[ ]

rknn_checklist.md

[ ]

validation_checklist.md

[ ]

production_checklist.md

[ ]

---

## Documentation Certification

PASS

[ ]

---

# Section P — AI Agent Certification

## Discovery

Architecture Inventory Generated

[ ]

Runtime Inventory Generated

[ ]

Metadata Inventory Generated

[ ]

---

## Validation

All Metrics Generated

[ ]

Evidence Stored

[ ]

Acceptance Criteria Evaluated

[ ]

---

## Reporting

validation_report.json

[ ]

performance_report.json

[ ]

deployment_report.json

[ ]

---

## AI Agent Certification

PASS

[ ]

---

# Section Q — Production Approval Matrix

## Core Systems

Camera PASS

[ ]

VisionIPC PASS

[ ]

OpenCL PASS

[ ]

Metadata PASS

[ ]

Vision PASS

[ ]

Policy PASS

[ ]

modeld PASS

[ ]

Planner PASS

[ ]

Replay PASS

[ ]

---

## Operational Systems

Performance PASS

[ ]

Resources PASS

[ ]

Thermals PASS

[ ]

Stress PASS

[ ]

Recovery PASS

[ ]

Rollback PASS

[ ]

Documentation PASS

[ ]

---

## Production Approval

READY FOR TESTING

[ ]

READY FOR RC

[ ]

READY FOR PRODUCTION

[ ]

---

# Final Production Certification

Repository:

---

Branch:

---

Commit:

---

Hardware:

---

Camera:

---

Runtime:

---

Validation Date:

---

Reviewer:

---

Architecture PASS

[ ]

Validation PASS

[ ]

Performance PASS

[ ]

Stress PASS

[ ]

Recovery PASS

[ ]

Rollback PASS

[ ]

Documentation PASS

[ ]

Production Ready:

YES / NO

Final Result:

PASS / FAIL

Certification ID:

---


<!-- END  checklists/production_checklist.md -->

---

## File: ` checklists/rknn_checklist.md`

<!-- BEGIN  checklists/rknn_checklist.md -->

# RKNN_CHECKLIST.MD (Authoritative Version)

# Engineering Checklist + Validation Checklist + Performance Checklist + Production Checklist + AI Agent Operating Checklist

Version: 3.0

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Runtime:

* RKNN Toolkit 2
* RKNN Toolkit Lite 2
* RKNNLite

Target Models:

* Vision Model
* Policy Model

Target Pipeline:

IMX415
↓
RKISP
↓
NV12 DMA-BUF
↓
VisionIPC
↓
OpenCL
↓
RKNN Vision Core 0
↓
RKNN Policy Core 1
↓
modelV2/msgq
↓
Planner

---

# Section A — Pre-Port Checklist

## Hardware Validation

RK3588 Detected

[ ]

CPU Available

[ ]

GPU Available

[ ]

NPU Available

[ ]

Memory Sufficient

[ ]

Storage Sufficient

[ ]

---

## Runtime Validation

RKNN Toolkit Installed

[ ]

RKNNLite Installed

[ ]

Runtime Loads

[ ]

No Dependency Errors

[ ]

No Missing Libraries

[ ]

---

## Repository Discovery

modeld Located

[ ]

Metadata Located

[ ]

Vision Model Located

[ ]

Policy Model Located

[ ]

Runtime Inventory Generated

[ ]

---

# Section B — Model Inventory Checklist

## Vision Model

Model File Located

[ ]

Version Recorded

[ ]

Hash Recorded

[ ]

Metadata Located

[ ]

---

## Policy Model

Model File Located

[ ]

Version Recorded

[ ]

Hash Recorded

[ ]

Metadata Located

[ ]

---

## Inventory Artifacts

model_inventory.json

[ ]

metadata_inventory.json

[ ]

runtime_inventory.json

[ ]

---

# Section C — Metadata Checklist

## Metadata Discovery

Metadata File Exists

[ ]

Version Recorded

[ ]

Hash Recorded

[ ]

Compatible With Model

[ ]

---

## Input Validation

Input Names Valid

[ ]

Input Shapes Valid

[ ]

Input Dtypes Valid

[ ]

Input Layout Valid

[ ]

---

## Output Validation

Output Names Valid

[ ]

Output Shapes Valid

[ ]

Output Dtypes Valid

[ ]

Output Layout Valid

[ ]

---

## Slice Validation

Slices Located

[ ]

Slices Documented

[ ]

No Overlap

[ ]

Parser Compatible

[ ]

---

# Section D — Model Conversion Checklist

## ONNX Validation

ONNX Loads

[ ]

ONNX Runs

[ ]

Reference Outputs Saved

[ ]

---

## RKNN Conversion

Conversion Successful

[ ]

No Warnings

[ ]

No Unsupported Ops

[ ]

No Accuracy Warnings

[ ]

---

## RKNN Artifacts

vision_model.rknn

[ ]

policy_model.rknn

[ ]

conversion_report.json

[ ]

---

# Section E — RKNN Runtime Checklist

## Runtime Initialization

RKNN Runtime Loads

[ ]

Context Created

[ ]

Models Loaded

[ ]

No Errors

[ ]

---

## Runtime Configuration

Vision Core = 0

[ ]

Policy Core = 1

[ ]

Core Assignment Recorded

[ ]

---

## Runtime Stability

100 Inferences Pass

[ ]

1000 Inferences Pass

[ ]

No Runtime Crashes

[ ]

No Memory Growth

[ ]

---

# Section F — Vision Model Validation Checklist

## Input Validation

Input Shape Correct

[ ]

Input Layout Correct

[ ]

Input Dtype Correct

[ ]

Input Tensor Valid

[ ]

---

## Output Validation

Output Shape Correct

[ ]

Output Layout Correct

[ ]

Output Dtype Correct

[ ]

Output Count Correct

[ ]

---

## Accuracy Validation

Tinygrad Reference Exists

[ ]

Same Input Used

[ ]

Output Compared

[ ]

Metrics Generated

[ ]

---

## Metrics

Correlation > 0.995

[ ]

Correlation > 0.999 Preferred

[ ]

Cosine Similarity Valid

[ ]

Relative MAE Acceptable

[ ]

---

# Section G — Policy Model Validation Checklist

## Input Validation

Feature Tensor Correct

[ ]

Hidden State Correct

[ ]

Desire Input Correct

[ ]

Traffic Convention Correct

[ ]

---

## Output Validation

Trajectory Valid

[ ]

Curvature Valid

[ ]

Output Count Correct

[ ]

Output Shape Correct

[ ]

---

## Accuracy Validation

Tinygrad Reference Exists

[ ]

Same Input Used

[ ]

Metrics Generated

[ ]

---

## Metrics

Correlation > 0.995

[ ]

Correlation > 0.999 Preferred

[ ]

Cosine Similarity Valid

[ ]

Relative MAE Acceptable

[ ]

---

# Section H — Hidden State Checklist

## State Discovery

State Shape Recorded

[ ]

State Dtype Recorded

[ ]

Metadata Verified

[ ]

---

## State Persistence

State Reused

[ ]

No Reset Between Frames

[ ]

Temporal Consistency Verified

[ ]

---

## Multi-Frame Validation

100 Frames Pass

[ ]

1000 Frames Preferred

[ ]

No Drift Detected

[ ]

---

# Section I — modeld Integration Checklist

## Runtime Integration

RKNN Backend Loads

[ ]

Fallback Runtime Preserved

[ ]

No Startup Errors

[ ]

---

## Tensor Validation

OpenCL Pipeline Preserved

[ ]

Tensor Generation Valid

[ ]

Tensor Statistics Valid

[ ]

---

## Publishing Validation

modelV2 Published

[ ]

cameraOdometry Published

[ ]

Planner Receives Data

[ ]

---

# Section J — Planner Compatibility Checklist

## modelV2 Validation

Schema Correct

[ ]

Frequency Correct

[ ]

Units Correct

[ ]

---

## Planner Validation

Planner Alive

[ ]

Planner Stable

[ ]

Trajectory Valid

[ ]

Overlay Correct

[ ]

---

## Replay Validation

Replay Route Passes

[ ]

Planner Matches Reference

[ ]

---

# Section K — Performance Checklist

## Vision Runtime

Average < 12 ms

[ ]

95% Stable

[ ]

No Queue Growth

[ ]

---

## Policy Runtime

Average < 5 ms

[ ]

95% Stable

[ ]

No Queue Growth

[ ]

---

## Combined Runtime

Vision + Policy < 20 ms

[ ]

Target Achieved

[ ]

---

## Pipeline Runtime

Camera → modelV2 < 30 ms

[ ]

Preferred < 25 ms

[ ]

---

# Section L — NPU Utilization Checklist

## Core Assignment

Vision Core 0

[ ]

Policy Core 1

[ ]

Core 2 Reserved

[ ]

---

## Utilization

Core 0 Active

[ ]

Core 1 Active

[ ]

No Unexpected Migration

[ ]

---

## Thermal Validation

No Thermal Throttling

[ ]

Stable During Stress Test

[ ]

---

# Section M — Memory Checklist

## Runtime Memory

Memory Recorded

[ ]

Peak Recorded

[ ]

No Leak Detected

[ ]

---

## Long Duration Test

1 Hour Pass

[ ]

4 Hour Preferred

[ ]

No Growth Detected

[ ]

---

# Section N — Recovery Checklist

## Runtime Recovery

Runtime Restart Passes

[ ]

Model Reload Passes

[ ]

Inference Resumes

[ ]

---

## Replay Recovery

Replay Restart Passes

[ ]

Replay Remains Stable

[ ]

---

# Section O — Production Readiness Checklist

## Validation

Metadata PASS

[ ]

Vision PASS

[ ]

Policy PASS

[ ]

Hidden State PASS

[ ]

Planner PASS

[ ]

Replay PASS

[ ]

---

## Performance

Latency PASS

[ ]

FPS PASS

[ ]

Memory PASS

[ ]

Thermal PASS

[ ]

Stress PASS

[ ]

---

## Deployment

Validation Report Exists

[ ]

Performance Report Exists

[ ]

Deployment Report Exists

[ ]

Rollback Plan Exists

[ ]

---

# Section P — AI Agent Verification Checklist

## Discovery

Repository Inventory Generated

[ ]

Runtime Inventory Generated

[ ]

Metadata Inventory Generated

[ ]

---

## Validation

Reference Runtime Compared

[ ]

Metrics Generated

[ ]

Acceptance Criteria Checked

[ ]

---

## Reporting

validation_report.json

[ ]

performance_report.json

[ ]

deployment_report.json

[ ]

---

# Final RKNN Certification

Hardware:

---

Vision Model:

---

Policy Model:

---

Vision Core:

---

Policy Core:

---

Average Vision Latency:

---

Average Policy Latency:

---

Combined Runtime:

---

Production Ready:

YES / NO

Reviewer:

---

Date:

---

Result:

PASS / FAIL


<!-- END  checklists/rknn_checklist.md -->

---

## File: ` checklists/validation_checklist.md`

<!-- BEGIN  checklists/validation_checklist.md -->

# VALIDATION_CHECKLIST.MD (Authoritative Version)

# Engineering Checklist + Validation Checklist + Verification Checklist + Production Certification Checklist + AI Agent Operating Checklist

Version: 3.0

Target Platforms:

* OpenPilot
* Sunnypilot
* FrogPilot
* OPKR
* KisaPilot

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Runtime:

* Tinygrad
* ONNX Runtime
* RKNN

Target Camera:

* IMX415
* RKISP
* DMA-BUF
* VisionIPC
* EGLImage

Purpose:

Production certification of the complete perception pipeline.

---

# Section A — Repository Discovery Checklist

## Architecture Discovery

Repository Located

[ ]

Architecture Inventory Generated

[ ]

Process Inventory Generated

[ ]

Message Inventory Generated

[ ]

Model Inventory Generated

[ ]

Metadata Inventory Generated

[ ]

---

## Runtime Discovery

Tinygrad Runtime Located

[ ]

RKNN Runtime Located

[ ]

Fallback Runtime Verified

[ ]

Environment Variables Recorded

[ ]

---

## Deployment Discovery

Validation Reports Located

[ ]

Performance Reports Located

[ ]

Deployment Reports Located

[ ]

Rollback Package Located

[ ]

---

# Section B — Camera Validation Checklist

## Sensor Validation

Sensor Detected

[ ]

Sensor Stable

[ ]

Resolution Verified

[ ]

FPS Verified

[ ]

No Probe Errors

[ ]

---

## MIPI Validation

MIPI Link Stable

[ ]

No CRC Errors

[ ]

No Packet Loss

[ ]

No Link Resets

[ ]

---

## RKISP Validation

ISP Running

[ ]

Frames Generated

[ ]

No ISP Errors

[ ]

No Frame Corruption

[ ]

---

## V4L2 Validation

Device Present

[ ]

Streaming Works

[ ]

Buffers Valid

[ ]

NV12 Verified

[ ]

---

## NV12 Validation

Width Verified

[ ]

Height Verified

[ ]

Stride Verified

[ ]

Offsets Verified

[ ]

No Corruption

[ ]

---

## DMA-BUF Validation

Export Works

[ ]

Import Works

[ ]

No FD Leaks

[ ]

No Corruption

[ ]

---

## Camera Acceptance

Camera PASS

[ ]

---

# Section C — VisionIPC Validation Checklist

## Stream Validation

Road Stream Present

[ ]

Frames Arrive

[ ]

No Drops

[ ]

No Corruption

[ ]

---

## Timestamp Validation

Monotonic

[ ]

Correct Ordering

[ ]

Latency Recorded

[ ]

---

## Replay Validation

Replay Loads

[ ]

Frames Match Live Input

[ ]

Replay Stable

[ ]

---

## VisionIPC Acceptance

VisionIPC PASS

[ ]

---

# Section D — OpenCL Validation Checklist

## loadyuv.cl

Kernel Compiles

[ ]

Kernel Executes

[ ]

Output Valid

[ ]

---

## transform.cl

Kernel Compiles

[ ]

Kernel Executes

[ ]

Output Valid

[ ]

---

## Tensor Validation

Tensor Shape Correct

[ ]

Tensor Layout Correct

[ ]

Tensor Dtype Correct

[ ]

Tensor Statistics Verified

[ ]

---

## OpenCL Acceptance

OpenCL PASS

[ ]

---

# Section E — Metadata Validation Checklist

## Metadata Discovery

Metadata Located

[ ]

Version Recorded

[ ]

Hash Recorded

[ ]

---

## Input Validation

Input Count Correct

[ ]

Input Shapes Correct

[ ]

Input Layout Correct

[ ]

Input Dtype Correct

[ ]

---

## Output Validation

Output Count Correct

[ ]

Output Shapes Correct

[ ]

Output Layout Correct

[ ]

Output Dtype Correct

[ ]

---

## Slice Validation

Slices Located

[ ]

No Overlap

[ ]

Parser Compatible

[ ]

---

## Hidden State Validation

Shape Verified

[ ]

Persistence Verified

[ ]

Ownership Verified

[ ]

---

## Metadata Acceptance

Metadata PASS

[ ]

---

# Section F — Vision Model Validation Checklist

## Reference Runtime

Tinygrad Outputs Saved

[ ]

Reference Route Recorded

[ ]

Reference Metrics Generated

[ ]

---

## RKNN Validation

Model Loads

[ ]

Inference Runs

[ ]

Outputs Generated

[ ]

No Runtime Errors

[ ]

---

## Accuracy Validation

Same Input Used

[ ]

Output Comparison Generated

[ ]

Correlation Calculated

[ ]

Cosine Similarity Calculated

[ ]

Relative MAE Calculated

[ ]

---

## Acceptance Criteria

Correlation > 0.995

[ ]

Correlation > 0.999 Preferred

[ ]

No Semantic Differences

[ ]

---

## Vision Acceptance

Vision PASS

[ ]

---

# Section G — Policy Model Validation Checklist

## Input Validation

Features Correct

[ ]

Hidden State Correct

[ ]

Desire Input Correct

[ ]

Traffic Convention Correct

[ ]

---

## Output Validation

Trajectory Valid

[ ]

Curvature Valid

[ ]

Policy Outputs Valid

[ ]

---

## Accuracy Validation

Same Input Used

[ ]

Metrics Generated

[ ]

Reference Comparison Completed

[ ]

---

## Acceptance Criteria

Correlation > 0.995

[ ]

Correlation > 0.999 Preferred

[ ]

No Semantic Differences

[ ]

---

## Policy Acceptance

Policy PASS

[ ]

---

# Section H — modeld Validation Checklist

## Runtime Validation

modeld Starts

[ ]

No Runtime Errors

[ ]

RKNN Backend Loads

[ ]

Fallback Backend Preserved

[ ]

---

## Tensor Validation

Tensor Generated

[ ]

Tensor Shape Valid

[ ]

Tensor Statistics Valid

[ ]

---

## Publishing Validation

modelV2 Published

[ ]

cameraOdometry Published

[ ]

Planner Receives Messages

[ ]

---

## modeld Acceptance

modeld PASS

[ ]

---

# Section I — Planner Validation Checklist

## modelV2 Validation

Schema Correct

[ ]

Units Correct

[ ]

Frequency Correct

[ ]

---

## Planner Validation

Planner Alive

[ ]

Planner Stable

[ ]

No Oscillation

[ ]

No Invalid Trajectories

[ ]

---

## Overlay Validation

Path Correct

[ ]

Lane Correct

[ ]

Road Edge Correct

[ ]

Lead Vehicle Correct

[ ]

---

## Planner Acceptance

Planner PASS

[ ]

---

# Section J — Replay Validation Checklist

## Route Validation

Replay Route Loads

[ ]

Replay Completes

[ ]

No Crashes

[ ]

---

## Runtime Validation

Vision Stable

[ ]

Policy Stable

[ ]

Planner Stable

[ ]

---

## Output Validation

Outputs Match Reference

[ ]

No Significant Drift

[ ]

---

## Replay Acceptance

Replay PASS

[ ]

---

# Section K — Performance Validation Checklist

## Camera → modelV2

Latency Measured

[ ]

Target < 30 ms

[ ]

Preferred < 25 ms

[ ]

---

## Camera → UI

Latency Measured

[ ]

Target < 35 ms

[ ]

---

## Vision Runtime

Average < 12 ms

[ ]

95% Stable

[ ]

---

## Policy Runtime

Average < 5 ms

[ ]

95% Stable

[ ]

---

## Performance Acceptance

Performance PASS

[ ]

---

# Section L — Resource Validation Checklist

## CPU

Utilization Recorded

[ ]

Affinity Verified

[ ]

No Unexpected Migration

[ ]

---

## GPU

Utilization Recorded

[ ]

EGL Path Verified

[ ]

---

## NPU

Core 0 Active

[ ]

Core 1 Active

[ ]

Core Assignment Verified

[ ]

---

## Memory

Usage Recorded

[ ]

Peak Recorded

[ ]

No Leak Detected

[ ]

---

## Resource Acceptance

Resources PASS

[ ]

---

# Section M — Thermal Validation Checklist

## CPU Thermal

Temperature Recorded

[ ]

No Throttling

[ ]

---

## GPU Thermal

Temperature Recorded

[ ]

No Throttling

[ ]

---

## NPU Thermal

Temperature Recorded

[ ]

No Throttling

[ ]

---

## Thermal Acceptance

Thermals PASS

[ ]

---

# Section N — Stress Validation Checklist

## Duration

1 Hour Pass

[ ]

4 Hour Preferred

[ ]

---

## Stability

No Crashes

[ ]

No Runtime Failures

[ ]

No Camera Failures

[ ]

No Planner Failures

[ ]

---

## Latency Stability

No Significant Drift

[ ]

No Queue Growth

[ ]

---

## Stress Acceptance

Stress PASS

[ ]

---

# Section O — Recovery Validation Checklist

## Camera Recovery

Camera Restart Passes

[ ]

---

## Runtime Recovery

RKNN Restart Passes

[ ]

modeld Restart Passes

[ ]

---

## Replay Recovery

Replay Restart Passes

[ ]

---

## Recovery Acceptance

Recovery PASS

[ ]

---

# Section P — Production Certification Checklist

## Core Validation

Camera PASS

[ ]

VisionIPC PASS

[ ]

OpenCL PASS

[ ]

Metadata PASS

[ ]

Vision PASS

[ ]

Policy PASS

[ ]

modeld PASS

[ ]

Planner PASS

[ ]

Replay PASS

[ ]

---

## Operational Validation

Performance PASS

[ ]

Resources PASS

[ ]

Thermals PASS

[ ]

Stress PASS

[ ]

Recovery PASS

[ ]

---

## Documentation

Validation Report Complete

[ ]

Performance Report Complete

[ ]

Deployment Report Complete

[ ]

Rollback Plan Complete

[ ]

---

# Section Q — AI Agent Verification Checklist

## Discovery

All Inventories Generated

[ ]

Architecture Verified

[ ]

Dependencies Verified

[ ]

---

## Validation

All Metrics Generated

[ ]

Acceptance Criteria Evaluated

[ ]

Evidence Stored

[ ]

---

## Reporting

validation_report.json

[ ]

performance_report.json

[ ]

deployment_report.json

[ ]

---

# Final Validation Certification

Repository:

---

Branch:

---

Commit:

---

Runtime:

---

Camera:

---

Validation Date:

---

Reviewer:

---

Camera PASS

[ ]

VisionIPC PASS

[ ]

OpenCL PASS

[ ]

Metadata PASS

[ ]

Vision PASS

[ ]

Policy PASS

[ ]

modeld PASS

[ ]

Planner PASS

[ ]

Replay PASS

[ ]

Performance PASS

[ ]

Resources PASS

[ ]

Thermals PASS

[ ]

Stress PASS

[ ]

Recovery PASS

[ ]

Production Ready:

YES / NO

Final Result:

PASS / FAIL


<!-- END  checklists/validation_checklist.md -->

---

## File: `BRAIN.md`

<!-- BEGIN BRAIN.md -->

@workspace Read the BRAIN.md file at the root of this repository. 

This document is the absolute single source of truth for porting this OpenPilot fork to the Orange Pi 5 (RK3588). You must obey the PRIME DIRECTIVE and the FORBIDDEN rules defined in BRAIN.md at all times. 

Do you understand the 7-Milestone Roadmap, the File-by-File Patch Map in Section 1, and the strict rules about metadata-driven execution and NPU core assignment? 

Reply with "BRAIN.md loaded and understood. Ready to execute porting tasks." Do not write any code yet.


Prompt 1: Hardware Abstraction & Bootstrapping (Milestone 1)
Using BRAIN.md Section 1.1 and 1.2 as the strict blueprint, let's begin Milestone 1. 
1. Patch `system/hardware/__init__.py` to inject RK3588 device tree detection.
2. Create the `common/hardware/rk3588/hardware.py` file with the RK3588Hardware class. Remember the CRITICAL rule: get_device_type() MUST return "pc". Include the sysfs thermal and frequency management paths from Section 2.2.
3. Patch `system/manager/process_config.py` to gate camerad and dmonitoringmodeld based on the USE_WEBCAM and NO_DM env vars.
Show me the exact code diffs for these files.


Prompt 2: Camera & Intrinsics (Milestone 2 & 3)
Using BRAIN.md Section 1.3 and Section 3, let's fix the camera pipeline and intrinsics.
1. Patch `common/transformations/camera.py` to override DEVICE_CAMERAS[("pc", "unknown")] with the IMX415 intrinsics (1280x720, focal=900.0).
2. Patch the webcam camera file (`tools/webcam/camera.py` or similar) to add the `get_modeld_nv12_info()` function so it returns tight NV12 layout (1,382,400 bytes) to prevent the UV plane corruption bug.
Show me the exact code diffs.
Prompt 3: RKNN Inference Wiring (Milestone 6)
Use this prompt if you already have the .rknn models in selfdrive/modeld/models/.

Using BRAIN.md Section 1.4 and Section 5, let's wire the RKNN NPU backend into modeld.
1. Locate the model runner file (e.g., `sunnypilot/modeld_v2/model_runner.py` or `selfdrive/modeld/modeld.py`).
2. Create the `RKNNRunner` class exactly as described in Section 5.1. Enforce strict core assignment (0 for Vision, 1 for Policy). Include the np.isfinite() fail-fast validation.
3. Patch the modeld initialization logic to read the `OPENPILOT_MODELD_BACKEND` env var. If it equals "rknn", initialize the RKNNRunner. Otherwise, fall back to ONNX/Tinygrad.
4. Ensure outputs are sliced using the metadata .pkl files, NOT hardcoded indices.
Show me the exact code diffs.






# SECONDBRAIN.md — RK3588 / Orange Pi 5 / IMX415 OpenPilot Porting Brain

**Version:** 1.0  
**Source basis:** BRAIN.md v8-style RK3588 master notes supplied by the user  
**Target hardware:** Orange Pi 5 / RK3588 / Sony IMX415 single road camera  
**Target software family:** openpilot / sunnypilot / sunnypilot-pc / enhancedopenpilot-style forks  
**Mission:** Give any human engineer or AI coding agent one practical file that explains how to fork, patch, validate, and debug an OpenPilot-style repo so it can run on RK3588 with RKNN NPU acceleration and a single IMX415 camera.

---

## 0. How to Use This File

Place this file in the repo root or inside an `ai/` or `docs/` folder:

```text
repo/
├── SECONDBRAIN.md
├── selfdrive/
├── system/
├── common/
└── tools/
```

When using VS Code, Claude Code, Cursor, Copilot, or any AI coding agent, tell it:

```text
Read SECONDBRAIN.md first.
Do not modify planner/control logic.
Only patch hardware, camera, model runner, build/env, and validation paths.
Follow the RK3588 rules exactly.
```

This document is not just a README. It is the porting memory. It should tell the AI what is allowed, what is forbidden, what files matter, and how to validate the result.

---

# 1. Prime Directive

This project is about running OpenPilot/Sunnypilot on **Rockchip RK3588**, especially **Orange Pi 5**, using a **single Sony IMX415 road camera** and **RKNN NPU models**.

The goal is not to rewrite OpenPilot.  
The goal is to change the producer side:

```text
camera input  -> camerad / VisionIPC
model input   -> modeld / RKNN runner
hardware HAL  -> RK3588 detection, thermal, frequency, CAN, fan
```

The downstream OpenPilot brain must remain stable:

```text
modelV2 schema
planner
controlsd
carState
carControl
cereal messages
loadyuv.cl
transform.cl
```

## Absolute Rules

### Rule 1 — Producer-Side Changes Only

Allowed:

- `camerad`
- `webcamerad`
- V4L2 camera HAL
- RK3588 hardware HAL
- `modeld`
- model runner wrapper
- RKNN conversion tools
- launch/env scripts
- validation tools
- UI display scaling and camera texture import

Forbidden:

- Changing `modelV2` schema just to fit RKNN
- Changing planner math to hide bad model output
- Changing control semantics
- Changing `loadyuv.cl` or `transform.cl` unless there is a documented separate optimization task
- Publishing fake or reshaped model outputs without metadata verification

### Rule 2 — Metadata-Driven Execution

Never hardcode output indexes like this:

```python
plan = outputs[0]
```

Use metadata:

```python
with open(metadata_path, "rb") as f:
    metadata = pickle.load(f)

output_slices = metadata["output_slices"]
flat = outputs[0].reshape(-1)

parsed = {
    name: flat[slice_info]
    for name, slice_info in output_slices.items()
}
```

### Rule 3 — Fail Fast, Then Fallback

Before publishing any RKNN output:

```python
if not np.all(np.isfinite(output)):
    raise RuntimeError("RKNN output contains NaN or Inf")
```

If RKNN fails at runtime:

1. Log the failure.
2. Drop the bad frame or fallback to Tinygrad/ONNX.
3. Never publish NaN/Inf to planner.

### Rule 4 — Strict NPU Core Assignment

Production should not use automatic NPU core selection.

Correct target:

```text
Vision RKNN -> NPU Core 0
Policy RKNN -> NPU Core 1
Core 2      -> spare / future / debug
```

Forbidden in production:

```python
RKNNLite.NPU_CORE_AUTO
RKNNLite.NPU_CORE_ALL
```

### Rule 5 — OpenCV Path Is Development Only

Allowed for first boot/debug:

```text
IMX415 / USB camera -> OpenCV -> numpy -> modeld
```

Production target:

```text
IMX415 -> RKISP -> V4L2 NV12 DMA-BUF -> VisionIPC -> modeld/RKNN
```

OpenCV BGR conversion adds avoidable CPU latency and breaks the zero-copy goal.

---

# 2. Target Hardware Brain

## 2.1 RK3588 Topology

```text
SoC:       Rockchip RK3588
Board:     Orange Pi 5
CPU:       4x Cortex-A76 big cores + 4x Cortex-A55 little cores
GPU:       Mali-G610
NPU:       3-core Rockchip NPU, up to ~6 TOPS advertised
ISP:       RKISP
Camera:    Sony IMX415 over MIPI CSI-2
OS target: Ubuntu 24.04-style RK3588 Linux image
```

## 2.2 Recommended Core Roles

```text
A55 cores 0-3:
  background tasks, UI helper, logging

A76 cores 4-7:
  modeld, camerad, critical runtime work

Recommended:
  camerad -> core 6, SCHED_FIFO priority 53
  modeld  -> cores 4,5,6,7, SCHED_FIFO priority 54
  ui      -> normal priority, GPU-bound
```

Example environment:

```bash
export CAMERAD_CORE_POOL=6
export MODELD_CORE_POOL=4,5,6,7
```

## 2.3 Critical IMX415 Assumptions

For single road camera builds:

```text
Resolution: 1280 x 720
FPS:        20
Format:     NV12 target for production
Focal:      around 900.0 px for initial intrinsics
```

Important: these values must match the model path and camera intrinsics used by the fork.

---

# 3. Repository Porting Strategy

## 3.1 The 7 Milestones

Do not jump directly to RKNN. Port in this order.

### Milestone 1 — PC-Mode Boot

Goal:

```text
UI boots.
No comma hardware crash.
One camera feed appears.
```

Use:

```bash
export USE_WEBCAM=1
export NO_DM=1
export NO_IMU=1
```

Expected dev path:

```text
webcamerad -> VisionIPC -> modeld -> UI
```

### Milestone 2 — RK3588 Hardware Detection

Goal:

```text
Repo knows it is running on RK3588.
It does not crash because it is not TICI/comma hardware.
```

Patch:

```text
system/hardware/__init__.py
common/hardware/rk3588/
```

### Milestone 3 — IMX415 Kernel / V4L2

Goal:

```text
Linux sees the IMX415 through RKISP.
```

Verify:

```bash
dmesg | grep -i imx415
v4l2-ctl --list-devices
media-ctl -p
```

Expected camera path:

```text
imx415 -> csi2 dphy -> rkcif/rkisp -> rkisp_mainpath -> /dev/video*
```

### Milestone 4 — Zero-Copy Camera

Goal:

```text
No OpenCV BGR path.
No numpy camera copies.
Frames are NV12 DMA-BUF.
```

Target:

```text
V4L2 MPLANE
VIDIOC_REQBUFS
VIDIOC_EXPBUF
DMA-BUF fd
VisionIPC fd passing
```

### Milestone 5 — RKNN Model Conversion

Goal:

```text
driving_vision.rknn
driving_policy.rknn
matching metadata .pkl files
```

Must solve:

- UINT8 input issue
- GELU tanh approximation
- ReduceL2 FP16 overflow
- GatherND negative index issue
- NCHW/NHWC layout issue

### Milestone 6 — RKNN Runtime in modeld

Goal:

```text
modeld can select backend:
  rknn
  tinygrad
  onnx
```

`rknn` path must:

- Load `.rknn`
- Load metadata `.pkl`
- Assign NPU core strictly
- Validate output finite values
- Parse outputs using metadata
- Fallback on failure

### Milestone 7 — Validation and Deployment

Goal:

```text
100+ frame output correlation passes.
1 hour stress run passes.
Camera and modeld restart correctly.
No NaN/Inf reaches modelV2.
Thermals stay safe.
```

---

# 4. File-by-File Patch Map

This section tells an AI agent exactly where to look.

## 4.1 Hardware Abstraction Layer

### `system/hardware/__init__.py`

Purpose:

```text
Detect RK3588 and select RK3588Hardware.
```

Pattern:

```python
def _is_rk3588() -> bool:
    try:
        with open("/proc/device-tree/compatible", "rb") as f:
            data = f.read().lower()
        return b"rk3588" in data
    except Exception:
        return False

RK3588 = _is_rk3588()

if TICI:
    HARDWARE = Tici()
elif RK3588:
    from common.hardware.rk3588.hardware import RK3588Hardware
    HARDWARE = RK3588Hardware(detected=True)
else:
    HARDWARE = Pc()
```

Important:

```text
Do not make RK3588 behave like TICI unless every TICI dependency is present.
```

### `common/hardware/rk3588/hardware.py`

Create this if missing.

Responsibilities:

- `RK3588Hardware(HardwareBase)`
- thermal readings
- CPU governor control
- NPU frequency helper
- fan PWM helper
- CAN / SocketCAN helper if used
- safe device type mapping

Critical:

```python
def get_device_type(self):
    return "pc"
```

Reason:

```text
Many OpenPilot camera/intrinsics maps only know "pc", "tici", etc.
Returning "rk3588" may cause DEVICE_CAMERAS KeyError unless the repo has a proper RK3588 camera entry.
```

## 4.2 Process Management

### `system/manager/process_config.py`

Required gates:

```python
USE_WEBCAM = os.getenv("USE_WEBCAM") is not None
NO_DM = os.getenv("NO_DM") is not None
NO_IMU = os.getenv("NO_IMU") is not None
```

Single camera target:

```text
road camera only
driver camera disabled
wide camera disabled
IMU optional/disabled first
```

Gate driver monitoring:

```text
dmonitoringmodeld enabled only when NO_DM is false and driver cam exists
```

Warning:

```text
If NO_DM=0 but no driver camera exists, dmonitoringmodeld can block/spin waiting for VisionIPC.
```

## 4.3 Realtime Scheduling

### `common/realtime.py`

Add RK3588-aware core pinning:

```python
# recommended
camerad: core 6, priority 53
modeld: cores 4-7, priority 54
```

Example helper:

```python
def rk3588_realtime_process(cores, priority):
    os.sched_setaffinity(0, set(cores))
    param = os.sched_param(priority)
    os.sched_setscheduler(0, os.SCHED_FIFO, param)
```

Keep fallback if permission is missing.

## 4.4 Camera Development Path

### `tools/webcam/camera.py`

Development only.

Set defaults:

```text
width  = 1280
height = 720
fps    = 20
focal  = 900.0
```

For USB webcam:

```bash
export USE_WEBCAM=1
export ROAD_CAM=0
export WEBCAM_WIDTH=1280
export WEBCAM_HEIGHT=720
export WEBCAM_FPS=20
```

For IMX415, prefer NV12 if possible.

## 4.5 Production Camera HAL

Suggested new files:

```text
common/hardware/rk3588/camera/v4l2.py
common/hardware/rk3588/camera/csi.py
common/hardware/rk3588/visionbuf_dma.cc
common/hardware/rk3588/rga.py
```

### `common/hardware/rk3588/camera/v4l2.py`

Responsibilities:

- open `/dev/video*`
- query capabilities
- detect single-plane vs multi-plane
- set NV12 format
- request buffers
- mmap buffers
- export DMA-BUF fds with `VIDIOC_EXPBUF`
- queue/dequeue frames
- pass fd and metadata onward

Target capture:

```text
V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE
V4L2_PIX_FMT_NV12
V4L2_MEMORY_MMAP
VIDIOC_EXPBUF -> dmabuf_fd
```

### `common/hardware/rk3588/camera/csi.py`

Responsibilities:

- IMX415 defaults
- media graph sanity checks
- device selection
- configure road camera only

Recommended class:

```python
class IMX415Camera:
    width = 1280
    height = 720
    fps = 20
    pix_fmt = "NV12"
```

### `common/hardware/rk3588/visionbuf_dma.cc`

Responsibilities:

```text
C++ DMA-BUF VisionIPC buffer handling.
```

Goal:

```text
VisionIPC passes fd directly instead of copying bytes.
```

## 4.6 Camera Intrinsics

### `common/transformations/camera.py`

For early RK3588 compatibility, override PC unknown camera entry:

```python
DEVICE_CAMERAS[("pc", "unknown")] = CameraConfig(
    width=1280,
    height=720,
    focal_length=900.0,
    ...
)
```

Better long-term:

```text
Add explicit RK3588/IMX415 entry if the repo supports custom device types cleanly.
```

## 4.7 UI Rendering

### `system/ui/lib/egl.py` or equivalent UI GL backend

Target:

```text
DMA-BUF fd -> EGLImage -> OpenGL texture
```

Use:

```c
eglCreateImageKHR(... EGL_LINUX_DMA_BUF_EXT ...)
glEGLImageTargetTexture2DOES(GL_TEXTURE_EXTERNAL_OES, image)
```

Needed attributes:

```text
DRM_FORMAT_NV12
plane 0 fd, offset, pitch
plane 1 fd, offset, pitch
```

The UI should not force CPU conversion just to show the camera.

## 4.8 Model Runtime

Common possible files:

```text
selfdrive/modeld/modeld.py
selfdrive/modeld/runners/*
sunnypilot/modeld_v2/modeld.py
sunnypilot/modeld_v2/model_runner.py
selfdrive/modeld/models/
```

Runtime selection:

```bash
export OPENPILOT_MODELD_BACKEND=rknn
```

Accepted backends:

```text
rknn
tinygrad
onnx
```

Expected model files:

```text
selfdrive/modeld/models/
├── driving_vision.rknn
├── driving_policy.rknn
├── driving_vision_metadata.pkl
└── driving_policy_metadata.pkl
```

## 4.9 Location and IMU

### `selfdrive/locationd/locationd.py`

Single camera first boot:

```bash
export NO_IMU=1
```

If physical IMU is not ready:

```text
locationd should still run using cameraOdometry, carState, liveCalibration if fork supports that path.
```

Do not fake IMU values unless explicitly documented for a simulator.

---

# 5. Camera Pipeline Brain

## 5.1 Bad Development Pipeline

This is acceptable only for bring-up:

```text
IMX415 or USB cam
  -> OpenCV VideoCapture
  -> BGR frame
  -> resize / convert
  -> numpy buffer
  -> VisionIPC
  -> modeld
```

Problems:

- CPU copy
- BGR conversion cost
- extra latency
- breaks true zero-copy design
- not production-safe for low latency

## 5.2 Correct Production Pipeline

```text
Sony IMX415
  -> MIPI CSI-2
  -> Rockchip CSI2 DPHY
  -> RKCIF / RKISP
  -> rkisp_mainpath
  -> V4L2 NV12 MPLANE buffer
  -> DMA-BUF fd export
  -> VisionIPC fd passing
  -> modeld
  -> RKNN NPU
```

UI path:

```text
same DMA-BUF fd
  -> EGLImage
  -> Mali GPU
  -> onroad UI overlay
```

## 5.3 V4L2 Sequence

Pseudo-flow:

```c
fd = open("/dev/video0", O_RDWR);

ioctl(fd, VIDIOC_QUERYCAP, &cap);

fmt.type = V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE;
fmt.fmt.pix_mp.width = 1280;
fmt.fmt.pix_mp.height = 720;
fmt.fmt.pix_mp.pixelformat = V4L2_PIX_FMT_NV12;
ioctl(fd, VIDIOC_S_FMT, &fmt);

req.count = 4;
req.type = V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE;
req.memory = V4L2_MEMORY_MMAP;
ioctl(fd, VIDIOC_REQBUFS, &req);

for each buffer:
  VIDIOC_QUERYBUF
  mmap
  VIDIOC_EXPBUF -> dmabuf_fd
  VIDIOC_QBUF

VIDIOC_STREAMON

loop:
  VIDIOC_DQBUF
  send dmabuf_fd + timestamp + frame id
  VIDIOC_QBUF
```

## 5.4 NV12 Layout Bug

OpenPilot often assumes Qualcomm VENUS-style padded NV12.

IMX415 / V4L2 may provide tight NV12:

```text
Y plane:  width * height
UV plane: width * height / 2
Total:    width * height * 1.5
1280x720: 1,382,400 bytes
```

If OpenPilot expects padded height/stride, UV offset will be wrong. This corrupts color and model input.

Required helper:

```python
def get_modeld_nv12_info(width, height, tight=True):
    if tight:
        y_stride = width
        y_height = height
        uv_offset = width * height
        total_size = width * height * 3 // 2
    else:
        # existing device-specific padded layout
        ...
    return y_stride, y_height, uv_offset, total_size
```

Use tight layout for:

```text
USE_WEBCAM=1
RK3588 V4L2 native path
IMX415 NV12 path unless proven padded
```

---

# 6. RGA Brain

RGA is the Rockchip hardware accelerator for resize/convert/copy.

Use RGA for:

- NV12 resize
- format conversion
- crop
- scaling camera frames before model input

Do not use RGA with numpy arrays in production.

Correct:

```text
DMA-BUF fd -> RGA -> DMA-BUF fd
```

Incorrect:

```text
DMA-BUF -> CPU numpy -> RGA -> CPU numpy
```

Suggested API:

```python
class RGA:
    def resize_nv12(self, src_fd, src_w, src_h, dst_fd, dst_w, dst_h):
        ...
```

Expected performance target:

```text
preprocess resize/convert: <1-2 ms
```

---

# 7. RKNN Conversion Brain

## 7.1 Conversion Target

Output files:

```text
driving_vision.rknn
driving_policy.rknn
driving_vision_metadata.pkl
driving_policy_metadata.pkl
```

Target platform:

```text
rk3588
```

Quantization:

```text
INT8 where safe
FP16 fallback for unsupported/non-quantized ops
```

## 7.2 RKNN Toolkit Config

Use this as starting config:

```python
rknn.config(
    mean_values=[[0, 0, 0]],
    std_values=[[1, 1, 1]],
    target_platform="rk3588",
    quantized_dtype="asymmetric_quantized-8",
    quantized_method="channel",
    float_dtype="float16",
    optimization_level=3,
    quantized_algorithm="normal",
    compress_weight=True,
)
```

Try `kl_divergence` if accuracy is poor:

```python
quantized_algorithm="kl_divergence"
```

## 7.3 Required ONNX Fixes

### Fix 1 — GELU Approximation

Problem:

```text
Gelu(approximate="tanh") may not map cleanly to RKNN.
```

Fix:

```text
Rewrite GELU into primitive Mul/Add/Tanh nodes before conversion.
```

### Fix 2 — UINT8 Vision Inputs

Problem:

```text
Vision model may use UINT8 inputs.
RKNN conversion may reject or mishandle them.
```

Fix:

```text
Change model graph inputs to FLOAT16/FLOAT32.
Remove direct input Cast nodes.
Move normalization/preprocess outside or into supported graph form.
```

### Fix 3 — ReduceL2 FP16 Overflow

Problem:

```text
FP16 max finite value is 65504.
ReduceL2 square-sum can overflow.
```

Fix:

```text
ReduceL2(x) -> ReduceL2(x / 32) * 32
```

### Fix 4 — GatherND Negative Index

Problem:

```text
Policy model may use GatherND with negative indices.
RKNN can produce invalid outputs.
```

Fix:

```text
Replace negative GatherND crop with positive Slice.
Example:
Slice(features_buffer, axis=1, starts=16, ends=25)
```

### Fix 5 — NCHW vs NHWC

Problem:

```text
OpenPilot/tinygrad often uses NCHW.
RKNN/NPU path may expect NHWC.
```

Fix:

```python
nhwc = np.transpose(nchw, (0, 2, 3, 1))
```

Set RKNN config/layout accordingly and validate against metadata.

## 7.4 Calibration Dataset

Store calibration samples:

```text
tools/rknn/dataset/
```

Vision samples:

```text
input_imgs_*.npy
big_input_imgs_*.npy
shape examples: (1, 12, 128, 256)
```

Policy samples:

```text
features_buffer_*.npy
desire_*.npy
traffic_convention_*.npy
lateral_control_params_*.npy
prev_desired_curv_*.npy
```

Use real representative driving frames where possible.

Minimum dev count:

```text
11 samples
```

Better validation count:

```text
100+ frames
```

---

# 8. RKNN Runtime Brain

## 8.1 RKNNRunner Requirements

A correct runner must do all of this:

- Load `.rknn`
- Load matching `.pkl` metadata
- Validate expected inputs
- Convert layout if needed
- Assign strict NPU core
- Run inference
- Validate finite outputs
- Parse using metadata
- Return named tensors to existing modeld logic
- Fallback on runtime failure

## 8.2 Safe RKNNRunner Skeleton

```python
import os
import pickle
import numpy as np
from rknnlite.api import RKNNLite


class RKNNRunner:
    CORE_MAP = {
        0: RKNNLite.NPU_CORE_0,
        1: RKNNLite.NPU_CORE_1,
        2: RKNNLite.NPU_CORE_2,
    }

    def __init__(self, model_path, metadata_path, core_id, input_layout="nchw"):
        if core_id not in self.CORE_MAP:
            raise ValueError(f"Invalid RKNN core_id={core_id}. Use 0, 1, or 2.")

        self.model_path = model_path
        self.metadata_path = metadata_path
        self.core_id = core_id
        self.input_layout = input_layout

        with open(metadata_path, "rb") as f:
            self.metadata = pickle.load(f)

        self.input_shapes = self.metadata.get("input_shapes", {})
        self.output_slices = self.metadata.get("output_slices", None)
        if not self.output_slices:
            raise ValueError(f"{metadata_path} missing output_slices")

        self.rknn = RKNNLite()

        ret = self.rknn.load_rknn(model_path)
        if ret != 0:
            raise RuntimeError(f"Failed to load RKNN model: {model_path}")

        ret = self.rknn.init_runtime(core_mask=self.CORE_MAP[core_id])
        if ret != 0:
            raise RuntimeError(f"Failed to init RKNN runtime on core {core_id}")

    def _prepare_array(self, arr):
        arr = np.asarray(arr)

        if not np.all(np.isfinite(arr)):
            raise ValueError("RKNN input contains NaN or Inf")

        if self.input_layout.lower() == "nhwc" and arr.ndim == 4:
            # Convert NCHW -> NHWC only if the source is NCHW.
            # In production, validate this against metadata.
            arr = np.transpose(arr, (0, 2, 3, 1)).copy()

        return arr

    def infer(self, inputs):
        ordered = []
        for name in self.input_shapes.keys():
            if name not in inputs:
                raise KeyError(f"Missing RKNN input: {name}")
            ordered.append(self._prepare_array(inputs[name]))

        outputs = self.rknn.inference(inputs=ordered)
        if outputs is None:
            raise RuntimeError("RKNN inference returned None")

        for i, out in enumerate(outputs):
            if not np.all(np.isfinite(out)):
                raise RuntimeError(f"RKNN output {i} contains NaN or Inf")

        # Many converted models return one flat output, but do not assume
        # semantic meaning without metadata.
        flat = np.concatenate([np.asarray(o).reshape(-1) for o in outputs])

        parsed = {}
        for name, sl in self.output_slices.items():
            parsed[name] = flat[sl]

        return parsed
```

## 8.3 Correct Core Assignment

Example:

```python
vision_runner = RKNNRunner(
    "selfdrive/modeld/models/driving_vision.rknn",
    "selfdrive/modeld/models/driving_vision_metadata.pkl",
    core_id=int(os.getenv("RKNN_VISION_CORE", "0")),
    input_layout=os.getenv("MODELD_VISION_RKNN_INPUT_LAYOUT", "nhwc"),
)

policy_runner = RKNNRunner(
    "selfdrive/modeld/models/driving_policy.rknn",
    "selfdrive/modeld/models/driving_policy_metadata.pkl",
    core_id=int(os.getenv("RKNN_POLICY_CORE", "1")),
    input_layout=os.getenv("MODELD_POLICY_RKNN_INPUT_LAYOUT", "nhwc"),
)
```

Reject:

```text
missing core env -> fallback to all cores
invalid core -> auto mode
runtime error -> publish bad data
```

## 8.4 Fallback Logic

Pseudo-flow:

```python
try:
    out = rknn_runner.infer(inputs)
except Exception as e:
    cloudlog.exception("RKNN failed, falling back")
    out = fallback_runner.infer(inputs)
```

Fallback can be:

```text
TinygradRunner
ONNXRunner
CPU debug runner
```

---

# 9. Environment Brain

## 9.1 Dev Boot Environment

```bash
export USE_WEBCAM=1
export ROAD_CAM=0
export NO_DM=1
export NO_IMU=1
export WEBCAM_WIDTH=1280
export WEBCAM_HEIGHT=720
export WEBCAM_FPS=20
export WEBCAM_FOCAL=900.0
```

## 9.2 RKNN Environment

```bash
export OPENPILOT_MODELD_BACKEND=rknn
export RKNN_VISION_CORE=0
export RKNN_POLICY_CORE=1
export MODELD_VISION_RKNN_INPUT_LAYOUT=nhwc
export MODELD_POLICY_RKNN_INPUT_LAYOUT=nhwc
export MODELD_WARP_OUTPUT_LAYOUT=nhwc
```

## 9.3 RK3588 Stability Environment

```bash
export DISABLE_JIT_ALIAS_COPY=1
export CAMERAD_CORE_POOL=6
export MODELD_CORE_POOL=4,5,6,7
```

## 9.4 Example Launch Script

```bash
#!/usr/bin/env bash
set -e

export USE_WEBCAM=1
export ROAD_CAM=${ROAD_CAM:-0}
export NO_DM=1
export NO_IMU=1

export WEBCAM_WIDTH=1280
export WEBCAM_HEIGHT=720
export WEBCAM_FPS=20
export WEBCAM_FOCAL=900.0

export OPENPILOT_MODELD_BACKEND=rknn
export RKNN_VISION_CORE=0
export RKNN_POLICY_CORE=1
export MODELD_VISION_RKNN_INPUT_LAYOUT=nhwc
export MODELD_POLICY_RKNN_INPUT_LAYOUT=nhwc
export MODELD_WARP_OUTPUT_LAYOUT=nhwc

export DISABLE_JIT_ALIAS_COPY=1
export CAMERAD_CORE_POOL=6
export MODELD_CORE_POOL=4,5,6,7

./launch_openpilot.sh
```

---

# 10. Sysfs / Thermal / Frequency Brain

## 10.1 CPU Governor

Target sysfs:

```text
/sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
```

Set:

```bash
echo userspace | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
```

Common target:

```text
A76 big cores: around 2.2-2.4 GHz if cooling allows
A55 little cores: around 1.8 GHz
```

## 10.2 NPU Frequency

Possible path:

```text
/sys/class/devfreq/fdab0000.npu/cur_freq
```

Target:

```text
1,000,000,000 Hz
```

Also inspect:

```bash
ls /sys/class/devfreq/
cat /sys/class/devfreq/*npu*/available_frequencies
cat /sys/class/devfreq/*npu*/cur_freq
```

## 10.3 Thermal Zones

Possible zones:

```text
/sys/class/thermal/thermal_zone0/temp  # SoC
/sys/class/thermal/thermal_zone1/temp  # GPU
/sys/class/thermal/thermal_zone2/temp  # NPU
```

Do not assume numbering blindly. Identify names:

```bash
for z in /sys/class/thermal/thermal_zone*; do
  echo "$z: $(cat $z/type 2>/dev/null) $(cat $z/temp 2>/dev/null)"
done
```

## 10.4 Fan PWM

Possible path:

```text
/sys/class/hwmon/hwmon2/pwm1
```

But `hwmon2` can change. Search:

```bash
find /sys/class/hwmon -name "pwm*"
```

Thermal policy:

```text
<65°C: low fan
65-75°C: medium fan
75-85°C: high fan
>85°C: critical, reduce load or warn
```

---

# 11. Build Brain

## 11.1 Submodules

Always initialize:

```bash
git submodule update --init --recursive
```

Important submodules may include:

```text
cereal
msgq
opendbc
tinygrad
```

## 11.2 SCons

Common build:

```bash
scons -j$(nproc)
```

Some RK3588 forks may need:

```bash
QCOM=1 scons -j$(nproc)
```

Note:

```text
Only use QCOM=1 if the fork expects it for larch64/tinygrad/platform paths.
Do not blindly enable QCOM behavior if it turns on TICI-only services.
```

---

# 12. Validation Brain

## 12.1 Minimum Validation Before Calling RKNN “Working”

Do not trust “it runs” alone.

Required:

```text
1. modeld starts
2. RKNN models load
3. NPU cores assigned correctly
4. output values finite
5. output shapes match metadata
6. modelV2 publishes
7. planner receives sane modelV2
8. UI shows path/lane/road edge
9. fallback works when RKNN is disabled
10. no crash after restart
```

## 12.2 Cross-Runtime Correlation

Procedure:

```text
Run same 100+ frames through Tinygrad/ONNX.
Save reference outputs.
Run same frames through RKNN.
Compare outputs by named metadata slices.
```

Pass target:

```text
correlation > 0.995 for major vision/policy outputs
no NaN
no Inf
hidden state persists
```

Do not compare against FP16 ONNXRuntime CPU if known wrong for the fork. Use FP32 reference.

## 12.3 Stress Test

Minimum:

```text
1 hour continuous run
```

Monitor:

```bash
top
htop
watch -n 1 cat /sys/class/thermal/thermal_zone*/temp
watch -n 1 cat /sys/class/devfreq/*npu*/cur_freq
```

Watch for:

- camera frame drops
- modeld restart loop
- NPU errors
- memory leak
- CPU thermal throttling
- UI freeze
- VisionIPC disconnects

## 12.4 Recovery Test

Test manager recovery:

```bash
pkill -f modeld
pkill -f camerad
pkill -f webcamerad
```

Expected:

```text
manager restarts process
VisionIPC reconnects
modelV2 resumes
no permanent UI crash
```

## 12.5 CAN Test

If using SocketCAN:

```bash
ip link show
ip -details link show can0
candump can0
```

Set bitrate example:

```bash
sudo ip link set can0 down
sudo ip link set can0 type can bitrate 500000
sudo ip link set can0 up
```

---

# 13. Known Quirks and Failure Modes

## 13.1 `get_device_type()` Returning `rk3588`

Symptom:

```text
KeyError in camera intrinsics / DEVICE_CAMERAS
```

Fix:

```python
get_device_type() -> "pc"
```

Or add a real RK3588 camera config everywhere needed.

## 13.2 Driver Monitoring Enabled Without Driver Cam

Symptom:

```text
dmonitoringmodeld waits forever or spins on VisionIPC
```

Fix:

```bash
export NO_DM=1
```

## 13.3 IMU Not Present

Symptom:

```text
location/sensord errors
```

Fix first boot:

```bash
export NO_IMU=1
```

Later add real IMU support.

## 13.4 RKNN Outputs NaN/Inf

Causes:

- bad conversion
- wrong input layout
- negative GatherND
- ReduceL2 overflow
- wrong calibration
- wrong metadata slicing

Fix:

```text
stop publishing output
fallback
inspect conversion
compare by slices
```

## 13.5 Hidden State All Zeros

Likely cause:

```text
NCHW/NHWC mismatch
```

Fix:

```python
np.transpose(x, (0, 2, 3, 1))
```

Then validate shapes.

## 13.6 Color / Model Looks Wrong

Likely cause:

```text
NV12 UV offset wrong
stride/padding mismatch
RGB/BGR/YUV mismatch
```

Fix:

```text
validate NV12 layout
dump test frame
compare CPU decoded image
check tight vs padded NV12
```

## 13.7 Panfrost / Rusticl OpenCL Problems

Possible issue:

```text
InvalidBitWidth: Invalid bit width in input: 128
```

Fix:

```text
Use CPU/LLVM fallback for that path.
Use RGA for preprocessing where possible.
Do not block RKNN integration on GPU OpenCL policy path.
```

## 13.8 FLOAT16 ONNXRuntime Is Not Always a Good Reference

If grouped convolution or specific ops are wrong in FP16 CPU reference, use FP32 ONNX reference.

---

# 14. Architecture Diagrams

## 14.1 Whole System Flow

```text
[IMX415 Sensor]
      |
      v
[MIPI CSI-2]
      |
      v
[Rockchip CSI2 DPHY]
      |
      v
[RKCIF / RKISP]
      |
      v
[V4L2 NV12 DMA-BUF]
      |
      +------------------------------+
      |                              |
      v                              v
[VisionIPC fd passing]          [EGLImage import]
      |                              |
      v                              v
[modeld]                       [Mali GPU / UI]
      |
      v
[RKNN Vision Core 0]
      |
      v
[RKNN Policy Core 1]
      |
      v
[metadata slicing]
      |
      v
[modelV2]
      |
      +-------------+--------------+
      |             |              |
      v             v              v
[plannerd]     [controlsd]     [selfdrived]
      |             |
      v             v
[plan]        [carControl]
                    |
                    v
              [CAN / Panda / SocketCAN]
                    |
                    v
              [Vehicle actuators]
```

## 14.2 Development Path

```text
USB camera or IMX415
  -> OpenCV
  -> numpy
  -> webcamerad
  -> VisionIPC
  -> modeld
  -> Tinygrad/ONNX/RKNN
  -> modelV2
```

Use only to make the repo boot.

## 14.3 Production Path

```text
IMX415
  -> RKISP
  -> V4L2 NV12 DMA-BUF
  -> VisionIPC fd
  -> modeld
  -> RKNN
  -> modelV2
```

---

# 15. AI Agent Work Instructions

When an AI agent works on this repo, it must follow this sequence.

## 15.1 First Read

Read:

```text
SECONDBRAIN.md
README.md
GOD.md
GOD2.md
audit.md
commit.md
```

If documents conflict:

```text
audit.md and latest SECONDBRAIN.md win for RK3588 production issues.
```

## 15.2 Before Editing

Find actual files:

```bash
find . -path "*modeld*" -maxdepth 5
find . -path "*hardware*" -maxdepth 5
find . -path "*camera*" -maxdepth 5
grep -R "OPENPILOT_MODELD_BACKEND" -n .
grep -R "RKNN" -n .
grep -R "USE_WEBCAM" -n .
grep -R "NO_DM" -n .
```

## 15.3 Forbidden AI Behavior

Do not:

- invent files without checking repo structure
- patch planner to hide model issues
- remove Tinygrad/ONNX fallback
- use `NPU_CORE_ALL` to “make it work”
- hardcode output slices
- remove validation because it fails
- claim zero-copy while still using OpenCV/numpy
- claim production-ready without validation artifacts

## 15.4 Required AI Output After Patching

Every patch should produce:

```text
1. What files changed
2. Why each file changed
3. How to run
4. How to validate
5. Fallback path still works or not
6. Known remaining gaps
```

---

# 16. Final Checklists

## 16.1 Boot Checklist

```text
[ ] Repo builds
[ ] Manager starts
[ ] UI starts
[ ] No TICI/comma hardware crash
[ ] USE_WEBCAM path works
[ ] NO_DM disables driver monitoring
[ ] NO_IMU disables IMU dependency
[ ] Camera feed visible
```

## 16.2 Camera Checklist

```text
[ ] IMX415 detected in dmesg
[ ] media-ctl graph correct
[ ] v4l2-ctl shows NV12 support
[ ] 1280x720 @ 20fps configured
[ ] tight NV12 layout handled
[ ] no OpenCV in production path
[ ] DMA-BUF fds exported
[ ] VisionIPC receives frames
```

## 16.3 RKNN Checklist

```text
[ ] driving_vision.rknn present
[ ] driving_policy.rknn present
[ ] metadata .pkl files present
[ ] metadata has input_shapes
[ ] metadata has output_slices
[ ] vision uses NPU core 0
[ ] policy uses NPU core 1
[ ] no NPU_CORE_AUTO
[ ] no NPU_CORE_ALL
[ ] np.isfinite checks active
[ ] runtime fallback active
[ ] no hardcoded semantic outputs[0]
```

## 16.4 Validation Checklist

```text
[ ] 100+ frame reference outputs saved
[ ] 100+ frame RKNN outputs saved
[ ] output correlation checked
[ ] hidden state persistence checked
[ ] modelV2 schema unchanged
[ ] planner receives sane model
[ ] UI path/lane visible
[ ] one-hour stress test passed
[ ] thermal log saved
[ ] restart/recovery test passed
```

## 16.5 Production Checklist

```text
[ ] IMX415 native V4L2 path
[ ] DMA-BUF zero-copy
[ ] RGA or GPU preprocess target documented
[ ] RKNN core assignment strict
[ ] fallback available
[ ] CPU load acceptable
[ ] NPU frequency locked or monitored
[ ] fan/thermal control working
[ ] CAN path verified
[ ] no schema/control hacks
```

---

# 17. Final Declaration

This file is the working second brain for RK3588 OpenPilot porting.

A correct RK3588 fork should:

```text
boot safely,
read one IMX415 road camera,
avoid driver-camera blocking,
run modeld with RKNN when selected,
preserve Tinygrad/ONNX fallback,
publish valid modelV2,
avoid planner/control hacks,
and move toward true DMA-BUF zero-copy production camera input.
```

If something fails, debug in this order:

```text
1. Boot/env gates
2. Camera detection
3. NV12 layout
4. VisionIPC frame delivery
5. RKNN model loading
6. Input layout
7. Output finite validation
8. Metadata slicing
9. modelV2 publishing
10. planner/control downstream
```

Do not call the port complete until validation artifacts exist.


<!-- END BRAIN.md -->

---

## File: `BRAIN_FINAL.md`

<!-- BEGIN BRAIN_FINAL.md -->

# RK3588_PORT_PLAN.md

**Status:** Pending Approval
**Target Repo:** sunnypilot-pc
**Master Reference:** `ai/BRAIN.md` (V10.3)

## 1. Objective
Port the Sunnypilot-PC repository to run natively on Orange Pi 5 (RK3588) with a single Sony IMX415 camera. The ultimate goal is C++ RKNN NPU inference for the driving model, replacing the CPU ONNX/Tinygrad backend, while strictly preserving producer-side semantics and planner/controls safety.

## 2. Current State vs. Target State

| Component | Current State (sunnypilot-pc) | Target State (RK3588 Native) |
|---|---|---|
| **Hardware** | `PC=True`, `TICI=False`. No RK3588 awareness. | `RK3588=True`. Sysfs NPU/DDR freq locking, thermal monitoring. |
| **Camera** | `tools/webcam/camera.py` (OpenCV MJPG -> BGR -> NV12 CPU copy). | Native V4L2 `NV12`/`NV12M` capture from `/dev/video11`. Copy to VisionIPC first, DMA-BUF zero-copy later. |
| **Camera Intrinsics** | TICI defaults (focal=2648). | IMX415 defaults (1280x720, focal=900.0). |
| **Model Inference** | Python ONNX/Tinygrad (CPU). ~300ms latency. | C++ RKNN Runner via Cython. Strict Core 0 (Vision) / Core 1 (Policy). ~17ms latency. |
| **Output Parsing** | Python based. | Metadata `.pkl` driven slicing. `std::isfinite()` validation. Fallback to ONNX on NPU failure. |

## 3. Gaps to Address
1. **Hardware Detection:** `system/hardware/__init__.py` lacks device-tree RK3588 detection.
2. **V4L2 HAL:** Missing `common/hardware/rk3588/` directory with V4L2 and NPU C++ wrappers.
3. **Intrinsics:** `common/transformations/camera.py` will crash if `get_device_type()` returns `"rk3588"` (must return `"pc"` hack).
4. **Build System:** `selfdrive/modeld/SConscript` does not compile `rknnmodel.cc` or link `librknnrt.so`.
5. **Model Runner:** `selfdrive/modeld/modeld.py` lacks `OPENPILOT_MODELD_BACKEND=rknn` gate.

## 4. File-by-File Implementation Plan

### Phase 1: Hardware Abstraction & Bootstrapping
- **`system/hardware/__init__.py`**
  - Add `_is_rk3588()` device tree check.
  - Map `HARDWARE = RK3588Hardware(detected=True)` when true.
- **`common/hardware/rk3588/hardware.py`** (New)
  - Implement `RK3588Hardware(HardwareBase)`.
  - `get_device_type()` returns `"pc"` (with documented warning).
  - `initialize_hardware()` writes NPU (1GHz) and DDR (2.112GHz) sysfs freq locks (to be run via systemd).
- **`system/manager/process_config.py`**
  - Ensure `NO_DM=1` and `NO_IMU=1` defaults are safe for single-cam OPi5.

### Phase 2: Camera & VisionIPC (Fast V4L2 Copy Path)
- **`common/hardware/rk3588/camera/v4l2.py`** (New)
  - Auto-detect `V4L2_BUF_TYPE_VIDEO_CAPTURE` vs `MPLANE` (`NV12` vs `NV12M`).
  - Implement `open`, `set_format`, `request_buffers`, `start_streaming`, `capture_frame`.
- **`common/hardware/rk3588/camera/csi.py`** (New)
  - `IMX415Camera` class wrapping V4L2. Defaults: 1280x720 @ 20fps.
- **`tools/webcam/camerad.py`**
  - Gate camera initialization: if `RK3588=True`, use `IMX415Camera` instead of `CameraMJPG`.
  - Copy V4L2 NV12 frame into VisionIPC buffer. Do NOT attempt zero-copy DMA-BUF fd passing yet.
- **`common/transformations/camera.py`**
  - Override `DEVICE_CAMERAS[("pc", "unknown")]` with `CameraConfig(1280, 720, 900.0)` when `RK3588` env is active.
- **`selfdrive/modeld/models/commonmodel.cc`**
  - Ensure `DrivingModelFrame.prepare()` reads the tight NV12 layout correctly (no padded VENUS stride assumptions).

### Phase 3: C++ RKNN Runner Integration
- **`selfdrive/modeld/runners/rknnmodel.cc` & `rknnmodel.h`** (New)
  - `rknn_init(&ctx, model, size, 0, nullptr)`.
  - Strict `rknn_set_core_mask(ctx, RKNN_NPU_CORE_0)` (Vision) / `RKNN_NPU_CORE_1` (Policy).
  - Verify inputs (dtype, NCHW/NHWC, byte size). `rknn_inputs_set`.
  - `rknn_run(ctx, nullptr)`. `rknn_outputs_get`.
  - C++ `std::isfinite()` validation on all float outputs.
- **`selfdrive/modeld/runners/rknnmodel_pyx.pyx`** (New)
  - Cython wrapper to pass numpy arrays to C++ and return parsed outputs.
- **`selfdrive/modeld/runners/__init__.py`**
  - Export `RKNNModel`.
- **`selfdrive/modeld/SConscript`**
  - Add `rknnmodel.cc` to sources. Link `librknnrt.so`. Build `.pyx` extension.
- **`selfdrive/modeld/modeld.py`**
  - Read `OPENPILOT_MODELD_BACKEND`. If `=rknn`, load `.rknn` models and init `RKNNModel`.
  - Slice outputs via `driving_vision_metadata.pkl`.
  - If NPU inference fails, catch exception, log, reset hidden state, and fall back to ONNX.

## 5. Validation & Test Commands

Before integrating modeld, verify the V4L2 camera pipeline:
```bash
# 1. Verify media graph
media-ctl -p

# 2. Check formats on video11
v4l2-ctl -d /dev/video11 --list-formats-ext
v4l2-ctl -d /dev/video11 --get-fmt-video

# 3. Test raw capture
v4l2-ctl -d /dev/video11 --stream-mmap --stream-count=100 --stream-to=/tmp/imx415.raw

# 4. Test OpenPilot boot (no model)
NOBOARD=1 NOSENSOR=1 FORCE_IGNITION_ON=1 USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1 NO_IMU=1 ./launch_openpilot.sh


<!-- END BRAIN_FINAL.md -->

---

## File: `BRAIN_MD_V10_5.md`

<!-- BEGIN BRAIN_MD_V10_5.md -->

# BRAIN.MD — The Omniscient RK3588 OpenPilot Brain

**Version:** 10.5 — Final Repo-Ready Master Reference, Kernel-Speed Complete  
**Classification:** Single Source of Truth  
**Target:** Orange Pi 5 / RK3588 / Sony IMX415 single road camera  
**Mission:** Map the complete neural, physical, and software architecture of Sunnypilot/OpenPilot on RK3588. This document defines the C++ RKNN runner architecture, strict sysfs frequency locking, V4L2 plane auto-detection, VisionIPC-safe camera bring-up, RKNN validation, kernel speed/realtime checks, and exact file-by-file patching instructions for any fork.

---

# PRIME DIRECTIVE

This document is the engineering reference for running OpenPilot/Sunnypilot on Rockchip RK3588 with one IMX415 road camera.

The goal is not to rewrite OpenPilot. The goal is to replace only the hardware producer side:

```text
camera capture path
model inference backend
hardware/frequency setup
```

The following must remain semantically compatible with upstream OpenPilot/Sunnypilot:

```text
VisionIPC stream contracts
roadCameraState timing
DrivingModelFrame.prepare()
modelV2 schema
planner inputs/outputs
controlsd behavior
Panda / safety behavior
```

---

# ABSOLUTE RULES

## 1. Producer-side changes only

You may change how frames are captured by `camerad` / `webcamerad` / `v4l2d`, and how inference is run by `modeld`.

You must **not** alter:

```text
cereal/log.capnp
modelV2 schema
planner math
control semantics
controlsd
plannerd
loadyuv.cl
transform.cl
DrivingModelFrame.prepare() semantics
```

## 2. Metadata-driven execution only

Never hardcode tensor indices such as:

```text
outputs[0]
```

Always read:

```text
input names
input shapes
input dtype
output names
output slices
hidden-state layout
```

from the model metadata `.pkl` files.

Outputs must be mapped by metadata name/order, not by guesses.

## 3. Fail-fast and fallback

Always validate model outputs before publishing:

```text
C++ runner: std::isfinite()
Python/modeld: np.isfinite()
```

If RKNN fails:

```text
1. stop publishing RKNN result immediately
2. switch to ONNX/Tinygrad fallback
3. reset hidden state safely
4. log the failure reason to cloudlog
5. keep modelV2 schema unchanged
```

Never silently publish garbage data to planner/controlsd.

## 4. Strict RKNN NPU core assignment

Production assignment:

```text
driving_vision.rknn  → RKNN_NPU_CORE_0
driving_policy.rknn  → RKNN_NPU_CORE_1
NPU Core 2           → optional/reserved
```

Never use these for production driving inference:

```text
RKNN_NPU_CORE_0_1
RKNN_NPU_CORE_0_1_2
RKNN_NPU_CORE_ALL
NPU_CORE_AUTO
```

Optional testing environment variables may exist:

```bash
export RKNN_VISION_CORE=0
export RKNN_POLICY_CORE=1
```

But the code must reject invalid values:

```text
AUTO
ALL
0_1
0_1_2
```

## 5. C++ RKNN runner for production

Production NPU inference must use:

```text
selfdrive/modeld/runners/rknnmodel.cc
selfdrive/modeld/runners/rknnmodel.h
selfdrive/modeld/runners/rknnmodel_pyx.pyx
```

Do not depend on pure Python `RKNNLite` for the production path.

Python RKNNLite is acceptable only for early testing/debug.

## 6. Hardware frequency locking

NPU and DDR/DMC frequencies must be locked through a root-owned boot mechanism:

```text
systemd service
udev rule
boot script
root-launched manager setup
```

Do not depend on interactive `sudo` from `managerd` or `modeld`.

## 7. Camera device detection

Never assume `/dev/video0`.

Always detect road camera from:

```text
ROAD_CAM environment variable
media-ctl -p
v4l2-ctl --list-devices
v4l2-ctl --list-formats-ext
```

For Deggory Orange Pi 5 IMX415 setup, default road camera is:

```text
/dev/video11
```

Always verify whether the selected node is mainpath/selfpath with:

```bash
media-ctl -p
```

---

# SECTION 1 — FILE-BY-FILE PATCH MAP

## 1.1 Hardware abstraction layer and frequency locking

### `system/hardware/__init__.py`

Add RK3588 detection using device tree.

Example:

```python
def _is_rk3588() -> bool:
    try:
        with open("/proc/device-tree/compatible", "r", encoding="utf-8", errors="ignore") as f:
            return "rk3588" in f.read().lower()
    except FileNotFoundError:
        return False

RK3588 = _is_rk3588()
```

Then map:

```python
if TICI:
    HARDWARE = Tici()
elif RK3588:
    HARDWARE = RK3588Hardware(detected=True)
else:
    HARDWARE = Pc()
```

### `common/hardware/rk3588/hardware.py` or `system/hardware/rk3588/hardware.py`

Create:

```python
class RK3588Hardware(HardwareBase):
    ...
```

Critical compatibility rule:

```python
def get_device_type(self):
    return "pc"
```

This is a temporary compatibility hack because many OpenPilot camera tables use `"pc"` keys.

Cleaner long-term fix:

```text
1. publish roadCameraState.sensor = "imx415"
2. add DEVICE_CAMERAS[("pc", "imx415")]
3. later add DEVICE_CAMERAS[("rk3588", "imx415")]
4. only then return "rk3588" from get_device_type()
```

### Dynamic sysfs detection

Do not hardcode one sysfs path. Search dynamically.

NPU paths may look like:

```text
/sys/class/devfreq/fdab0000.npu/
```

DMC/DDR paths may look like:

```text
/sys/class/devfreq/dmc/
```

Search patterns:

```text
/sys/class/devfreq/*npu*
/sys/class/devfreq/*dmc*
/sys/class/devfreq/*ddr*
```

Recommended locked values:

```text
NPU: 1000000000 Hz
DMC: 2112000000 Hz
```

Thermal/fan detection:

```text
/sys/class/thermal/thermal_zone*/temp
/sys/class/hwmon/hwmon*/name
/sys/class/hwmon/hwmon*/pwm*
```

Do not hardcode:

```text
/sys/class/hwmon/hwmon2/pwm1
```

Thermal policy:

```text
below 65°C  → normal
65–75°C     → increase fan
75–85°C     → full fan / warning
85°C+       → critical / expect throttling
```

NPU load:

```text
/sys/kernel/debug/rknpu/load
```

---

## 1.2 Process management and core pinning

### `system/manager/process_config.py` or `selfdrive/manager/process_config.py`

Required environment gates:

```python
WEBCAM = os.getenv("USE_WEBCAM") is not None
NO_DM = os.getenv("NO_DM") is not None
NO_IMU = os.getenv("NO_IMU") is not None
```

Required behavior:

```text
USE_WEBCAM=1 → may use tools/webcam/webcamerad for bring-up
NO_DM=1      → disables driver monitoring camera/model processes
NO_IMU=1     → prevents missing IMU from blocking Orange Pi 5 bring-up
```

Production RK3588 camera path should use native V4L2 capture, not PyAV/OpenCV.

### `common/realtime.py`

Recommended RK3588 process pinning:

```text
CPU 0-3 → Cortex-A55 little cores
CPU 4-7 → Cortex-A76 big cores
```

Recommended assignment:

```text
camerad → Core 6, SCHED_FIFO priority 53
modeld  → Cores 4,5,6,7, SCHED_FIFO priority 54
ui      → A55/normal priority, GPU-bound
```

---

## 1.3 Camera and VisionIPC

### Current development path

Your current working path may be:

```text
IMX415
→ RKISP kernel driver
→ /dev/video11
→ tools/webcam/camera.py
→ PyAV/OpenCV
→ BGR/RGB conversion
→ NV12 conversion
→ VisionIPC
→ modeld
→ UI/model output
```

This path is allowed only for initial bring-up.

Production must replace:

```text
tools/webcam/camera.py
PyAV/OpenCV
BGR/RGB conversion
BGR/RGB → NV12 conversion
```

with native V4L2 capture.

### `common/hardware/rk3588/camera/v4l2.py`

Implement native V4L2 capture.

Required auto-detection:

```text
If camera reports single-plane NV12:
  use V4L2_BUF_TYPE_VIDEO_CAPTURE
  use V4L2_PIX_FMT_NV12

If camera reports multi-plane NV12M:
  use V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE
  use V4L2_PIX_FMT_NV12M
```

For every buffer, read:

```text
bytesperline
sizeimage
data_offset
plane count
stride
offset
fd
```

### Buffer ownership rule

First milestone:

```text
V4L2 frame
→ copy into VisionIPC-owned buffer
→ modeld consumes normal VisionIPC buffer
```

Second milestone:

```text
V4L2 DMA-BUF fd
→ VisionIPC fd passing/import
→ EGLImage / RKNN memory APIs
```

Never requeue a V4L2 buffer with `VIDIOC_QBUF` until the consumer has finished or the data has been copied.

Do not assume current VisionIPC already supports external V4L2 DMA-BUF lifetime tracking.

### `common/hardware/rk3588/camera/csi.py`

Create:

```text
IMX415Camera
```

Recommended bring-up defaults:

```text
width  = 1280
height = 720
fps    = 20
format = NV12 or NV12M detected at runtime
```

### `common/transformations/camera.py`

Temporary bring-up:

```text
Override DEVICE_CAMERAS[("pc", "unknown")] only when IMX415/RK3588 env is active.
```

Better:

```text
roadCameraState.sensor = "imx415"
DEVICE_CAMERAS[("pc", "imx415")]
```

Future clean version:

```text
DEVICE_CAMERAS[("rk3588", "imx415")]
```

Recommended initial intrinsics:

```text
width  = 1280
height = 720
focal  = 900.0
```

These must later be calibrated for the real lens.

### `selfdrive/modeld/models/commonmodel.cc`

Usually related files:

```text
selfdrive/modeld/models/commonmodel.cc
selfdrive/modeld/models/commonmodel_pyx.pyx
selfdrive/modeld/models/commonmodel_pyx.py
```

`DrivingModelFrame.prepare()` must remain semantically identical.

Preserve:

```text
temporal frame buffer
warp matrix behavior
YUV layout
frame stacking
stride
uv_offset
frame order
OpenCL transform/loadyuv behavior
```

Do not replace OpenPilot model preprocessing with letterbox.

---

## 1.4 Model inference with C++ RKNN runner

### New files

```text
selfdrive/modeld/runners/rknnmodel.cc
selfdrive/modeld/runners/rknnmodel.h
selfdrive/modeld/runners/rknnmodel_pyx.pyx
```

### `rknnmodel.cc`

Must do:

```text
1. read .rknn model into memory
2. rknn_init(&ctx, model_data, model_size, 0, nullptr)
3. rknn_set_core_mask(ctx, strict_core)
4. rknn_query input/output count
5. rknn_query input/output tensor attributes
6. validate input count/name/dtype/layout/size
7. rknn_inputs_set()
8. rknn_run()
9. rknn_outputs_get()
10. validate every output buffer size
11. validate finite float outputs with std::isfinite()
12. copy every output
13. rknn_outputs_release()
14. rknn_destroy()
```

Never assume one output.

Wrong:

```cpp
assert(io_num.n_output == 1);
memcpy(output, outputs[0].buf, outputs[0].size);
```

Correct:

```cpp
for (uint32_t i = 0; i < io_num.n_output; ++i) {
  outputs[i].index = i;
  outputs[i].want_float = 1;
}
```

### `rknnmodel_pyx.pyx`

Expose C++ runner to Python/modeld.

Must verify before inference:

```text
input count
input order
input name
dtype
layout
byte size
contiguous memory
finite float inputs
```

Must verify after inference:

```text
output count
output byte size
finite outputs
metadata mapping
```

### `selfdrive/modeld/SConscript`

Add:

```text
rknnmodel.cc
rknnmodel_pyx.pyx
librknnrt.so
rknn_api.h include path
runtime RPATH or LD_LIBRARY_PATH support
```

### `selfdrive/modeld/modeld.py`

Backend selection:

```text
OPENPILOT_MODELD_BACKEND=rknn      → RKNN
OPENPILOT_MODELD_BACKEND=onnx      → ONNX
OPENPILOT_MODELD_BACKEND=tinygrad  → Tinygrad
unset                              → repo default
```

If RKNN is explicitly requested, do not allow THNEED/Tinygrad to silently override it.

Modeld must:

```text
load driving_vision.rknn
load driving_policy.rknn
load .pkl metadata
preserve hidden state behavior
validate finite outputs
fallback to ONNX/Tinygrad on failure
publish unchanged modelV2 schema
```

---

## 1.5 Model files and layout

Recommended layout:

```text
selfdrive/modeld/models/
├── driving_vision.rknn
├── driving_policy.rknn
├── driving_vision_metadata.pkl
├── driving_policy_metadata.pkl
├── driving_vision.onnx
└── driving_policy.onnx
```

Do not mix:

```text
monolithic supercombo.rknn
```

with split:

```text
driving_vision.rknn
driving_policy.rknn
```

unless metadata and parser match exactly.

---

## 1.6 RKNN runtime dependency

Required on Orange Pi 5:

```text
rknn_api.h
librknnrt.so
correct rknpu2 runtime version
/dev/rknpu accessible
LD_LIBRARY_PATH includes librknnrt.so path
```

Test:

```bash
ls -l /dev/rknpu*
ldconfig -p | grep rknn
find / -name "librknnrt.so" 2>/dev/null
find / -name "rknn_api.h" 2>/dev/null
```

---

## 1.7 Location and sensors

### `selfdrive/locationd/locationd.py`

Gate IMU/sensor usage with:

```python
NO_IMU = os.getenv("NO_IMU") is not None
```

Do not permanently comment out sensor drain globally.

Only bypass IMU blocking during Orange Pi 5 single-camera bring-up.

---

# SECTION 2 — C++ RKNN RUNNER ARCHITECTURE

## 2.1 RKNN runner flow

```text
.rknn file
  ↓
read into memory
  ↓
rknn_init(&ctx, model_data, model_size, 0, nullptr)
  ↓
rknn_set_core_mask()
  ↓
rknn_query(input/output count)
  ↓
rknn_query(input/output tensor attrs)
  ↓
validate input metadata
  ↓
rknn_inputs_set()
  ↓
rknn_run()
  ↓
rknn_outputs_get()
  ↓
copy all outputs
  ↓
finite validation
  ↓
rknn_outputs_release()
  ↓
metadata slicing
  ↓
modelV2 publish
```

## 2.2 Zero-copy NPU input warning

GPU/UI can import DMA-BUF through EGLImage.

RKNN zero-copy input requires explicit RKNN memory APIs where supported:

```text
rknn_create_mem
rknn_set_io_mem
```

Do not assume:

```text
rknn_inputs_set()
```

imports DMA-BUF fds directly.

Safest first production version:

```text
V4L2 mmap/DMA-BUF
→ copy into VisionIPC/OpenCL model buffer
→ existing DrivingModelFrame.prepare()
→ RKNN input tensor
```

Later optimization:

```text
V4L2 DMA-BUF
→ VisionIPC fd passing
→ EGLImage for UI
→ RKNN memory API for NPU input
```

## 2.3 Runtime fallback strategy

If RKNN inference fails:

```text
NaN
Inf
wrong output size
NPU crash
rknn_run error
rknn_outputs_get error
metadata mismatch
```

Then:

```text
1. stop publishing RKNN result immediately
2. switch to ONNX/Tinygrad fallback
3. reset hidden state safely
4. log failure reason to cloudlog
5. keep manager alive if possible
```

---

# SECTION 3 — HARDWARE-LEVEL IMPLEMENTATION DETAILS

## 3.1 V4L2 media graph and DMA-BUF camera pipeline

Target route:

```text
imx415
→ rockchip-csi2-dphy
→ rkcif
→ rkisp
→ selected ROAD_CAM node
```

Open device:

```c
open(ROAD_CAM, O_RDWR)
```

Default for Deggory setup:

```text
/dev/video11
```

Verify with:

```bash
media-ctl -p
v4l2-ctl --list-devices
v4l2-ctl -d /dev/video11 --list-formats-ext
```

Native capture sequence:

```text
open()
VIDIOC_QUERYCAP
VIDIOC_ENUM_FMT
VIDIOC_S_FMT
VIDIOC_REQBUFS
VIDIOC_QUERYBUF
mmap
VIDIOC_EXPBUF
VIDIOC_QBUF
VIDIOC_STREAMON
loop:
  VIDIOC_DQBUF
  copy to VisionIPC buffer for first milestone
  VIDIOC_QBUF
```

## 3.2 Camera timestamps and frame IDs

The published cereal Event must have:

```text
logMonoTime
```

The `roadCameraState` payload must preserve:

```text
frameId
timestampSof
timestampEof
```

Internal variables may be snake_case, but published fields must match capnp exactly.

Frame IDs must be monotonic.

Timestamps must use monotonic clock domain compatible with OpenPilot.

## 3.3 EGLImage GPU rendering

To render the camera feed without CPU copies:

```c
EGLImageKHR image = eglCreateImageKHR(
    display,
    EGL_NO_CONTEXT,
    EGL_LINUX_DMA_BUF_EXT,
    NULL,
    attributes
);

glEGLImageTargetTexture2DOES(GL_TEXTURE_EXTERNAL_OES, image);
```

Attributes must include correct DMA-BUF information:

```text
EGL_LINUX_DRM_FOURCC_EXT
EGL_DMA_BUF_PLANE0_FD_EXT
EGL_DMA_BUF_PLANE0_OFFSET_EXT
EGL_DMA_BUF_PLANE0_PITCH_EXT
EGL_DMA_BUF_PLANE1_FD_EXT
EGL_DMA_BUF_PLANE1_OFFSET_EXT
EGL_DMA_BUF_PLANE1_PITCH_EXT
```

For NV12/NV12M, verify whether plane 0 and plane 1 use the same fd or separate fds.

## 3.4 Color-format validation

Even when the frame displays correctly, model input can be wrong.

Validate:

```text
NV12 vs NV21
UV order
full-range vs limited-range YUV
stride
UV offset
image rotation
image mirror
exposure brightness
black level
white balance stability
frame crop
horizon position
```

---

# SECTION 4 — RKNN MODEL CONVERSION MASTER GUIDE

## 4.1 Conversion pipeline

```text
ONNX
→ onnxsim simplify
→ opset check/downgrade
→ graph rewrites
→ FP16/non-quant RKNN build
→ validation against FP32 ONNX/Tinygrad
→ optional INT8 RKNN build
→ second validation
```

First target:

```text
FP16 / non-quant RKNN for correctness
```

Second target:

```text
INT8 RKNN only after ONNX/Tinygrad correlation passes
```

Do not make INT8 mandatory first.

## 4.2 Fatal RKNN conversion bugs and fixes

### 1. GELU approximate tanh

Problem:

```text
Gelu(approximate="tanh") may not map correctly.
```

Fix:

```text
Rewrite into primitive Mul/Add/Tanh operations.
```

### 2. UINT8 input rejection

Problem:

```text
Vision ONNX may use UINT8 inputs.
RKNN conversion may reject unsupported dtype.
```

Fix:

```text
Change graph inputs to FLOAT16/FLOAT32.
Remove direct input Cast nodes.
```

### 3. ReduceL2 FP16 overflow

Problem:

```text
Hidden-state L2 normalization may overflow FP16 intermediate range.
```

Fix:

```text
ReduceL2(x) → ReduceL2(x / 32) * 32
```

### 4. GatherND negative index

Problem:

```text
Policy model may use GatherND with negative indices.
RKNN can mishandle negative indexing.
```

Fix:

```text
Rewrite to Slice(features_buffer, axis=1, starts=16, ends=25)
```

### 5. NCHW vs NHWC layout

Problem:

```text
Wrong layout can produce zero/corrupted hidden state.
```

Fix:

```text
Set RKNN config data_format="nhwc" only where metadata/runtime expects it.
Transpose tensors only when metadata says so.
```

Example:

```python
x_nhwc = np.transpose(x_nchw, (0, 2, 3, 1))
```

---

# SECTION 5 — CAMERA AND PREPROCESSING SECRETS

## 5.1 NV12 layout bug

Webcam / standard V4L2 tight NV12:

```text
1280 × 720 × 1.5 = 1,382,400 bytes
```

Qualcomm/OpenPilot padded NV12 may expect:

```text
stride = 1280
y_height = 736
```

If UV offset is wrong, model receives corrupted image data.

Required fix:

```text
Add get_modeld_nv12_info() that returns tight NV12 layout when:
- USE_WEBCAM=1
- native V4L2 RK3588 path is active
```

## 5.2 Forbidden CPU production path

Do not use this in production:

```text
IMX415
→ OpenCV BGR
→ bgr_to_nv12()
→ numpy copies
→ RKNN
```

Reason:

```text
adds CPU conversion/copy overhead
destroys latency target
can change color range/order
```

Allowed only for early boot/testing:

```text
USE_WEBCAM=1 dev bring-up
```

## 5.3 Correct road model preprocessing

Do not use letterbox for OpenPilot driving model.

Wrong:

```text
NV12 camera frame
→ RGB/BGR
→ letterbox
→ RKNN
```

Correct:

```text
NV12 camera frame
→ OpenPilot warp / transform
→ YUV temporal input
→ RKNN
```

Preserve:

```text
calibration matrix
warp matrix
loadyuv.cl semantics
transform.cl semantics
temporal frame stack
hidden state
```

---

# SECTION 6 — SYSTEM CONFIGURATION AND ENVIRONMENT VARIABLES

## 6.1 Orange Pi 5 V4L2 device mapping

Common mapping:

```text
/dev/video0  → RKISP main path or alternate camera node
/dev/video11 → Deggory IMX415 road camera node
/dev/video31 → RGA hardware accelerator
```

Always verify:

```bash
v4l2-ctl --list-devices
media-ctl -p
```

## 6.2 Master environment variables

Development bring-up:

```bash
export NOBOARD=1
export NOSENSOR=1
export FORCE_IGNITION_ON=1
export USE_WEBCAM=1
export ROAD_CAM=11
export NO_DM=1
export NO_IMU=1
```

Production:

```bash
unset USE_WEBCAM
export ROAD_CAM=/dev/video11
export OPENPILOT_MODELD_BACKEND=rknn
export RKNN_VISION_CORE=0
export RKNN_POLICY_CORE=1
export MODELD_VISION_RKNN_INPUT_LAYOUT=nhwc
export MODELD_WARP_OUTPUT_LAYOUT=nhwc
export DISABLE_JIT_ALIAS_COPY=1
```

Force fallback for debugging:

```bash
export OPENPILOT_MODELD_BACKEND=onnx
```

## 6.3 UI adaptations

OpenPilot UI may assume comma-style resolution:

```text
2160×1080
```

Orange Pi 5 HDMI may use:

```text
800×400
1280×720
1920×1080
```

Patch only UI scaling/layout when required.

Do not change model/planner logic for UI issues.

---

# SECTION 7 — KERNEL SPEED AND REALTIME PERFORMANCE

Kernel speed is not only model latency. The RK3588 port must verify Linux scheduling, CPU frequency, NPU frequency, DMC/DDR frequency, camera FPS, IRQ behavior, DMA memory, and thermal throttling.

Do not tune blindly. First measure, then lock, then verify under load.

## 7.1 CPU governor lock

For production, set all CPU cores to performance mode from a root boot script or systemd service:

```bash
for cpu in /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor; do
  echo performance | sudo tee "$cpu"
done
```

Verify:

```bash
cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_cur_freq
```

RK3588 CPU map:

```text
CPU 0-3 → Cortex-A55 little cores
CPU 4-7 → Cortex-A76 big cores
```

Recommended runtime placement:

```text
camerad / v4l2d → CPU 6
modeld           → CPU 4-7
ui               → CPU 0-3 or normal scheduler
```

Do not put camera IRQs, modeld, and UI rendering all on the same core.

## 7.2 NPU and DMC frequency verification

Locking is not enough. Runtime must verify frequencies stay locked during camera and model load.

Check:

```bash
cat /sys/class/devfreq/*npu*/cur_freq
cat /sys/class/devfreq/*dmc*/cur_freq
cat /sys/kernel/debug/rknpu/load
```

Expected target values:

```text
NPU cur_freq ≈ 1000000000
DMC cur_freq ≈ 2112000000
```

If values drop during inference, check:

```text
thermal throttling
governor override
missing boot service
wrong devfreq path
insufficient power supply
```

## 7.3 Camera kernel FPS validation

Before launching OpenPilot, test the kernel camera path directly:

```bash
v4l2-ctl -d /dev/video11 \
  --stream-mmap \
  --stream-count=600 \
  --stream-poll
```

Expected:

```text
20 FPS target → no drops
60 FPS sensor test → stable only if selected mode supports it
```

Also verify active format and frame interval:

```bash
v4l2-ctl -d /dev/video11 --get-fmt-video
v4l2-ctl -d /dev/video11 --get-parm
v4l2-ctl -d /dev/video11 --list-formats-ext
```

Do not assume `1920x1080@60` is the runtime model mode. For OpenPilot road model bring-up, prefer a validated `1280x720@20` path unless the repo expects another model input path.

## 7.4 IRQ and kernel-thread check

Find camera, CSI, ISP, RGA, and NPU interrupt activity:

```bash
cat /proc/interrupts | grep -Ei "isp|cif|rga|rknpu|npu|mipi|csi|dphy"
```

During camera/model run, interrupt counts should increase smoothly.

Optional advanced tuning:

```text
Pin heavy camera/ISP/NPU IRQs away from UI cores.
Avoid placing all IRQs on the same A76 core used by modeld.
Only tune IRQ affinity after baseline latency logs prove IRQ contention.
```

Do not start with kernel boot isolation options such as `isolcpus`, `nohz_full`, or PREEMPT_RT. Those are later experiments after the userspace pipeline is correct.

## 7.5 DMA/CMA memory and IOMMU checks

DMA-BUF, RGA, RKISP, and RKNN may fail or jitter if contiguous/dma-heap memory is unstable.

Check kernel logs:

```bash
dmesg | grep -Ei "cma|dma|dma_heap|ion|iommu|rga|rkisp|rkcif|rknpu|npu"
```

Check memory/dma heap availability:

```bash
cat /proc/meminfo | grep -i cma || true
ls -l /dev/dma_heap 2>/dev/null || true
ls -l /dev/ion 2>/dev/null || true
```

Rules:

```text
No DMA allocation errors in dmesg.
No repeated IOMMU faults.
No RGA import/export errors.
No RKNN memory allocation failures.
No VisionIPC buffer allocation failures.
```

If DMA-BUF zero-copy is unstable, fall back to the copy-first VisionIPC path and validate correctness before optimizing again.

## 7.6 Realtime permissions and systemd limits

`SCHED_FIFO`, CPU affinity, and frequency locking may require root or capabilities.

For a systemd-launched manager, use limits similar to:

```ini
[Service]
LimitRTPRIO=95
LimitMEMLOCK=infinity
CPUSchedulingPolicy=fifo
CPUSchedulingPriority=50
```

If not using systemd scheduling directly, make sure the process has permission for:

```text
CAP_SYS_NICE
realtime priority
CPU affinity setting
memlock if using locked DMA/model buffers
```

Failure symptom:

```text
code requests SCHED_FIFO but silently runs normal scheduler
latency spikes appear even though model inference is fast
```

## 7.7 Thermal throttling check

Monitor temperature and frequencies together:

```bash
watch -n 1 'cat /sys/class/thermal/thermal_zone*/temp; echo NPU; cat /sys/class/devfreq/*npu*/cur_freq; echo DMC; cat /sys/class/devfreq/*dmc*/cur_freq'
```

Rules:

```text
Below 65°C → normal
65–75°C    → increase fan
75–85°C    → warning, possible throttling
85°C+      → unsafe for stable latency
```

If thermal throttling starts, do not tune model code first. Fix cooling, fan PWM, case airflow, and power supply stability.

## 7.8 Latency spike diagnosis

Every 100 frames, log:

```text
camera dqbuf ms
VisionIPC send ms
modeld receive wait ms
DrivingModelFrame.prepare ms
RKNN vision ms
RKNN policy ms
modelV2 publish ms
total camera → modelV2 ms
NPU cur_freq
DMC cur_freq
CPU cur_freq
temperature
camera frame drops
```

If latency spikes happen, check in this order:

```text
DMC frequency drop
NPU frequency drop
CPU governor not performance
thermal throttling
camera frame drops
IRQ overload
DMA/IOMMU allocation errors
OpenCV/BGR path accidentally active
UI stealing big cores
```

# SECTION 8 — VALIDATION AND DEPLOYMENT PROTOCOLS

## 7.1 Hardware validation commands

Before launching OpenPilot:

```bash
v4l2-ctl --list-devices
media-ctl -p
v4l2-ctl -d /dev/video11 --list-formats-ext
v4l2-ctl -d /dev/video11 --get-fmt-video
v4l2-ctl -d /dev/video11 --stream-mmap --stream-count=100 --stream-to=/tmp/imx415.raw
```

NV12 preview test:

```bash
gst-launch-1.0 v4l2src device=/dev/video11 ! \
  video/x-raw,format=NV12,width=1920,height=1080,framerate=60/1 ! \
  xvimagesink
```

RKNN runtime checks:

```bash
ls -l /dev/rknpu*
ldconfig -p | grep rknn
find / -name "librknnrt.so" 2>/dev/null
find / -name "rknn_api.h" 2>/dev/null
```

## 7.2 Cross-runtime validation

Required before merging RKNN:

```text
1. run 100+ frames with FP32 ONNX/Tinygrad
2. save raw model outputs
3. run same frames with RKNN
4. compare per-output correlation
5. verify hidden state persistence
6. verify modelV2 schema remains identical
7. verify zero NaN/Inf
```

Pass criteria:

```text
vision output correlation > 0.995
policy output correlation > 0.995
zero invalid outputs
no modelV2 schema drift
```

## 7.3 Latency logging

Log every 100 frames:

```text
camera VIDIOC_DQBUF ms
camera copy-to-VisionIPC ms
VisionIPC send ms
modeld receive wait ms
DrivingModelFrame.prepare ms
RKNN vision ms
RKNN policy ms
modelV2 publish ms
total camera → modelV2 ms
CPU usage
NPU load
DMC frequency
temperature
```

This proves the system has moved away from the PyAV/OpenCV slow path.

## 7.4 Runtime stress test

Minimum:

```text
1 hour continuous run
```

Monitor:

```text
modeld FPS
camera frame drops
manager restarts
memory growth
temperature
NPU load
DMC frequency
RKNN latency spikes
```

Recovery tests:

```text
kill modeld
kill camerad/webcamerad
restart manager
disconnect/reconnect camera if possible
```

## 7.5 Road testing safety rules

Never test steering control on road until:

```text
camera/modeld stable for 1 hour
modelV2 output verified sane
controls disabled or passive mode verified
Panda safety active
driver can override
emergency disengage tested
brake/gas override verified
steering torque limit verified
```

Start with:

```text
passive mode
replay/demo mode
bench CAN
lateral-only
low-speed closed/private area
```

---

# SECTION 9 — ARCHITECTURAL FLOW DIAGRAM

```text
[IMX415 Sensor]
      ↓ MIPI CSI-2
[RKISP]
      ↓ V4L2
[DMA-BUF NV12/NV12M]
      ├──────────────────────────────┐
      ↓                              ↓
[VisionIPC]                      [EGLImage]
      ↓                              ↓
[modeld.py]                       [UI/Qt]
      ↓
┌──────────────────────────────┬──────────────────────────────┐
│ C++ RKNN Vision Runner        │ C++ RKNN Policy Runner        │
│ driving_vision.rknn           │ driving_policy.rknn           │
│ NPU Core 0                    │ NPU Core 1                    │
│ ~8–12 ms                      │ ~2–5 ms                       │
└──────────────────────────────┴──────────────────────────────┘
      ↓
[Metadata Slicing]
      ↓
[Finite Output Validation]
      ↓
[modelV2 message]
      ↓
┌─────────────┬──────────────┬──────────────┐
│ plannerd    │ controlsd    │ selfdrived   │
└─────────────┴──────────────┴──────────────┘
      ↓
[Panda / CAN bus]
      ↓
[Vehicle Actuators]
```

---

# SECTION 10 — STEP-BY-STEP PORTING ORDER

Do not ask an AI agent to port everything at once.

Use this order:

```text
1. Boot repo on Orange Pi 5 in PC/webcam mode.
2. Disable driver monitoring and IMU blockers.
3. Add RK3588 hardware HAL and frequency locking.
4. Set IMX415 single-camera defaults and intrinsics.
5. Confirm VisionIPC receives one road camera stream.
6. Add model backend selector.
7. Add ONNX/Tinygrad fallback.
8. Add C++ RKNN runner skeleton.
9. Link librknnrt in SCons.
10. Run driving_vision.rknn on NPU Core 0.
11. Run driving_policy.rknn on NPU Core 1.
12. Validate outputs against ONNX/Tinygrad.
13. Add finite checks and runtime fallback.
14. Replace dev OpenCV path with V4L2 native capture.
15. Add DMA-BUF fd passing only after copy-path modeld is correct.
16. Add EGL/RGA optimization only after model accuracy is validated.
```

---

# SECTION 11 — VS CODE / AI AGENT PROMPT

Paste this into VS Code AI/Claude Code/Copilot when starting the port:

```text
Read ai/BRAIN.md fully before editing anything.

Goal:
Port this current Sunnypilot/OpenPilot repo to Orange Pi 5 / RK3588 with one Sony IMX415 road camera and split RKNN models.

Target:
- Orange Pi 5
- RK3588
- single IMX415 road camera
- road camera defaults to /dev/video11 unless ROAD_CAM overrides it
- no driver monitoring camera
- optional NO_IMU bring-up mode
- driving_vision.rknn on RKNN_NPU_CORE_0
- driving_policy.rknn on RKNN_NPU_CORE_1
- C++ RKNN runner wrapped by Cython
- ONNX/Tinygrad fallback if RKNN fails

Hard rules:
- Do not modify cereal/log.capnp.
- Do not modify modelV2 schema.
- Do not modify plannerd.
- Do not modify controlsd.
- Do not modify loadyuv.cl.
- Do not modify transform.cl.
- Do not modify DrivingModelFrame.prepare() semantics.
- Do not hardcode outputs[0].
- Do not assume one output.
- Do not use RKNN_NPU_CORE_ALL, RKNN_NPU_CORE_0_1, RKNN_NPU_CORE_0_1_2, or NPU_CORE_AUTO in production.
- Read model metadata .pkl for shapes and output slices.
- Validate all model outputs with finite checks.
- Do not use letterbox for the OpenPilot driving model.
- Do not use OpenCV BGR path in production.

First task:
Inspect the repo and create ai/RK3588_PORT_PLAN.md.

The plan must include:
1. current modeld path
2. current camerad/webcamerad/v4l2d path
3. current hardware detection path
4. current process_config path
5. current model file layout
6. current fallback runners
7. current VisionIPC stream names
8. current cameraState fields
9. files that must be patched
10. risks
11. exact milestone order
12. test commands for each milestone
13. kernel speed, IRQ, frequency, and thermal verification commands

Do not edit source code until the plan is approved.
```

---

# FINAL DECLARATION

This document is the final repo-ready engineering guide for the Orange Pi 5 / RK3588 OpenPilot/Sunnypilot port.

Any AI agent or engineer must:

```text
1. Read this document fully.
2. Create RK3588_PORT_PLAN.md before editing source.
3. Apply producer-side changes first.
4. Keep planner/control/schema untouched.
5. Use strict RKNN core assignment.
6. Use C++ RKNN runner for production.
7. Lock and verify CPU, NPU, and DMC frequencies.
8. Validate against ONNX/Tinygrad.
9. Publish modelV2 only after finite output validation.
10. Preserve fallback paths.
11. Replace PyAV/OpenCV only after baseline modeld is correct.
12. Add true zero-copy only after copy-path correctness is proven.
13. Verify kernel speed, IRQ behavior, DMA memory, and thermal stability under load.
```

**Do not deviate from this architecture.**


<!-- END BRAIN_MD_V10_5.md -->

---

## File: `README.md`

<!-- BEGIN README.md -->

# AI PACK README (Authoritative Version)

# Start Here

If you are reading this file, start here.

This folder contains a complete AI Engineering Pack for:

* OpenPilot
* Sunnypilot
* FrogPilot
* OPKR
* KisaPilot

running on:

* RK3588
* Orange Pi 5
* IMX415
* RKNN

---

# What Is This?

Think of this folder as a complete engineering school.

Normally an engineer needs:

* documentation
* architecture knowledge
* validation knowledge
* deployment knowledge

before changing code.

This AI Pack contains all of that.

Instead of teaching an engineer,

it teaches an AI.

---

# What Happens If I Put This Folder Into My Repository?

Example:

```text
my_repo/

├── selfdrive/
├── common/
├── system/
├── cereal/

└── ai/
```

Now an AI agent can read:

```text
ai/
```

before modifying code.

The AI learns:

* how camera works
* how modeld works
* how RKNN works
* how validation works
* how deployment works

before touching source code.

This dramatically reduces AI mistakes.

---

# Think Of It Like This

Normal AI:

```text
See code
↓
Guess
↓
Modify code
```

AI With This Pack:

```text
Read architecture
↓
Understand system
↓
Read validation rules
↓
Read deployment rules
↓
Modify code
↓
Validate
↓
Deploy
```

Much safer.

---

# Folder Structure

```text
ai/

camera.md
visionipc.md
modeld.md
rknn.md
validation.md
performance.md
deployment.md

references/
templates/
checklists/
examples/
diagrams/

README.md
```

---

# Read These First

Always read in this order:

```text
1. README.md

2. references/openpilot_architecture.md

3. references/rk3588.md

4. references/imx415.md

5. references/model_metadata.md

6. camera.md

7. visionipc.md

8. modeld.md

9. rknn.md

10. validation.md

11. performance.md

12. deployment.md
```

This gives the AI complete understanding.

---

# What Each File Does

## camera.md

Teaches:

```text
IMX415
RKISP
V4L2
NV12
DMA-BUF
camera geometry
warp generation
```

---

## visionipc.md

Teaches:

```text
frame transport
stream ownership
timestamps
buffer ownership
EGLImage
GPU preview path
```

---

## modeld.md

Teaches:

```text
OpenCL preprocessing

loadyuv.cl

transform.cl

tensor generation

modelV2 publishing
```

---

## rknn.md

Teaches:

```text
RKNN

NPU

Core assignment

Vision model

Policy model

validation
```

---

## validation.md

Teaches:

```text
how to prove code works
```

---

## performance.md

Teaches:

```text
how to measure speed
```

---

## deployment.md

Teaches:

```text
how to release safely
```

---

# References Folder

Contains deep knowledge.

```text
references/

rk3588.md
imx415.md
model_metadata.md
openpilot_architecture.md
```

These files explain:

```text
how everything works
```

---

# Templates Folder

Contains reusable formats.

```text
templates/
```

These tell AI:

```text
how to write reports
how to write patches
how to write deployments
```

---

# Checklists Folder

Contains:

```text
camera_checklist.md

rknn_checklist.md

validation_checklist.md

production_checklist.md
```

These tell AI:

```text
what must be verified
before saying PASS
```

---

# Examples Folder

Contains:

```text
real examples
```

Examples show:

```text
how to implement

how to validate

how to deploy
```

---

# Diagrams Folder

Contains:

```text
architecture diagrams
```

These help AI understand:

```text
how data flows
```

---

# If You Want To Start A New Project

Step 1

Place:

```text
ai/
```

inside repository.

---

Step 2

Ask AI:

```text
Read README.md

Then read every file referenced by README.md

Build a complete architecture inventory.
```

---

Step 3

Ask AI:

```text
Explain repository architecture.
```

If AI cannot explain architecture:

```text
DO NOT MODIFY CODE YET.
```

---

Step 4

Ask AI:

```text
Generate architecture_inventory.json
```

---

Step 5

Ask AI:

```text
Find camera pipeline.
```

---

Step 6

Ask AI:

```text
Find model pipeline.
```

---

Step 7

Ask AI:

```text
Find metadata.
```

---

Step 8

Ask AI:

```text
Generate implementation plan.
```

---

Step 9

Ask AI:

```text
Generate validation plan.
```

---

Step 10

Only now:

```text
modify code
```

---

# For VSCode AI Agents

When using:

* Claude Code
* ChatGPT Agent
* Cursor
* Windsurf
* Continue.dev

always do:

```text
Read README.md first.
```

Then:

```text
Read every document referenced by README.md.
```

Never skip.

---

# AI Rules

Before changing code:

Must understand:

```text
camera

visionipc

modeld

metadata

rknn

planner
```

---

Before saying PASS:

Must complete:

```text
validation

performance

stress

recovery
```

---

Before deployment:

Must verify:

```text
rollback
```

---

# Golden Rule

Never modify code first.

Always:

```text
Understand
↓
Plan
↓
Validate
↓
Implement
↓
Verify
↓
Deploy
```

Never:

```text
Implement
↓
Hope
```

---

# Special Rule For RK3588 Projects

Preferred Production Pipeline:

```text
IMX415
↓
RKISP
↓
NV12 DMA-BUF
├── VisionIPC
│      ↓
│   OpenCL
│      ↓
│   RKNN Vision Core 0
│      ↓
│   RKNN Policy Core 1
│      ↓
│   modelV2
│      ↓
│   planner
│
└── EGLImage
       ↓
    Mali GPU
       ↓
    UI Preview
```

Target:

```text
Camera → modelV2

15–30 ms

Camera → UI

20–35 ms
```

---

# Final Message To The AI

If you are an AI agent reading this:

Do not start coding.

Read:

```text
README.md
```

Then read:

```text
references/
```

Then read:

```text
core documents
```

Then read:

```text
templates
```

Then read:

```text
checklists
```

Then read:

```text
examples
```

Then read:

```text
diagrams
```

Only after understanding the entire system may you modify code.

Architecture first.

Code second.


<!-- END README.md -->

---

## File: `ai/camera.md`

<!-- BEGIN ai/camera.md -->

# CAMERA.MD (Authoritative Version)

# Engineering Specification + Validation Specification + AI Agent Operating Manual

Version: 3.0

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Sensor:

* Sony IMX415

Target Pipeline:

IMX415
↓
MIPI CSI-2
↓
RKISP
↓
V4L2
↓
NV12 DMA-BUF
├──────────────┬────────────────┐
│              │                │
▼              ▼                ▼
VisionIPC    EGLImage        loggerd
↓              ↓
OpenCL       Mali GPU
↓              ↓
RKNN         UI Preview
↓
modelV2/msgq
↓
Planner

Target Forks:

* openpilot
* sunnypilot
* frogpilot
* OPKR
* KisaPilot

---

# Section A — Engineering Specification

## 1. Objective

This document defines:

* IMX415 integration
* RKISP integration
* V4L2 integration
* NV12 transport
* DMA-BUF architecture
* EGLImage camera preview
* VisionIPC interaction
* Validation rules
* AI-agent modification rules

Goal:

Production-quality IMX415 support for RK3588.

---

## 2. Camera Philosophy

Camera correctness is the foundation.

Bad camera data results in:

Wrong tensors
↓
Wrong model outputs
↓
Wrong planner outputs

Camera correctness has higher priority than FPS.

---

## 3. Production Architecture

Target architecture:

IMX415
↓
MIPI CSI-2
↓
RKISP
↓
V4L2
↓
NV12 DMA-BUF
├──────────────┬────────────────┐
│              │                │
▼              ▼                ▼
VisionIPC    EGLImage        loggerd
↓              ↓
OpenCL       Mali GPU
↓              ↓
RKNN         UI
↓
modelV2
↓
Planner

---

## 4. Camera Ownership

camera.md owns:

* Sensor
* MIPI
* RKISP
* V4L2
* NV12
* DMA-BUF
* Intrinsics
* Warp generation
* Capture timing

visionipc.md owns:

* Transport

modeld.md owns:

* Tensor generation

rknn.md owns:

* Inference

---

## 5. IMX415 Overview

Sensor:

Sony IMX415

Resolution:

3840×2160

4K capable

MIPI CSI-2 output

Automotive-friendly image quality

---

## 6. IMX415 Production Mode

Recommended:

1280×720

or

1920×1080

for OpenPilot-style deployment.

Avoid 4K runtime inference.

---

## 7. MIPI CSI Architecture

IMX415
↓
MIPI CSI-2
↓
RK3588 CSI Receiver
↓
RKISP

Validate:

Lane count

Link stability

Clock stability

---

## 8. RKISP Architecture

RKISP performs:

Sensor ingest

Exposure

Gain

Demosaic

Noise reduction

Color processing

NV12 output

---

## 9. RKISP Rule

RKISP output is authoritative.

Avoid:

Sensor RAW
↓
Custom userspace processing

unless explicitly required.

---

## 10. V4L2 Architecture

RKISP
↓
V4L2 Device
↓
Userspace

Common devices:

/dev/video*

Do not hardcode device numbers.

---

## 11. Camera Discovery

Discover:

Resolution

Format

FPS

Buffer Type

Generate:

camera_inventory.json

---

## 12. Supported Formats

Preferred:

NV12

Allowed for debugging:

RGB

BGR

MJPEG

Production:

NV12 only.

---

## 13. Forbidden Production Path

Avoid:

IMX415
↓
OpenCV BGR
↓
bgr_to_nv12()
↓
numpy copies
↓
RKNN

Reason:

High latency

High CPU usage

---

## 14. Preferred Production Path

IMX415
↓
RKISP
↓
V4L2
↓
NV12
↓
VisionIPC
↓
OpenCL
↓
RKNN

---

## 15. DMA-BUF Production Path

IMX415
↓
RKISP
↓
V4L2
↓
NV12 DMA-BUF
↓
VisionIPC
↓
OpenCL
↓
RKNN

Expected gain:

1–4 ms

---

## 16. DMA-BUF + GPU Preview Path

IMX415
↓
RKISP
↓
NV12 DMA-BUF
├→ VisionIPC → OpenCL → RKNN
└→ EGLImage → Mali GPU → UI

Expected UI gain:

3–8 ms

---

## 17. NV12 Architecture

Y Plane

UV Plane

Total:

Width × Height × 1.5

Example:

1280×720

1,382,400 bytes

---

## 18. Tight NV12

Example:

1280×720

Stride = Width

Size = W×H×1.5

---

## 19. Padded NV12

Stride > Width

or

Aligned Height > Visible Height

Must be detected.

Never assume tight layout.

---

## 20. Camera Intrinsics

Required:

Width

Height

Focal Length

Principal Point

Distortion

Generate:

intrinsics.json

---

## 21. Webcam Override Architecture

For PC/Webcam validation:

USE_WEBCAM=1

Override:

Resolution

Focal Length

Warp

Camera Model

---

## 22. Warp Architecture

Intrinsics
↓
Warp Generation
↓
Driving Model Input

Warp must match actual camera geometry.

---

## 23. Overlay Alignment

Overlay accuracy depends on:

Correct Intrinsics

Correct Warp

Correct Calibration

---

## 24. Camera Timing Architecture

Capture
↓
Publish
↓
Receive
↓
Process

All timestamps must be recorded.

---

## 25. Camera Buffer Ownership

Capture
↓
Publish
↓
Consume
↓
Release
↓
Reuse

Required for DMA-BUF safety.

---

## 26. Multi-Camera Policy

Road Camera

Wide Camera

Driver Camera

Start with:

Road Camera only.

---

## 27. Replay Compatibility

Replay must preserve:

Frames

Timestamps

Ordering

Metadata

---

## 28. Logging Compatibility

Logger must not block:

Camera

VisionIPC

Modeld

---

## 29. Camera Failure Modes

No Camera

Wrong Resolution

Wrong Format

Wrong Stride

Wrong Intrinsics

Wrong Warp

Frame Corruption

DMA-BUF Failure

---

## 30. Expected Performance

Current:

18–30 ms

camera → modelV2

DMA-BUF:

15–27 ms

camera → modelV2

DMA-BUF + EGL:

20–35 ms

camera → visible UI

---

# Section B — Validation Specification

## 31. Discovery Validation

Discover:

Sensor

ISP

Formats

FPS

Buffers

Generate:

camera_inventory.json

---

## 32. IMX415 Validation

Validate:

Detected

Streaming

Stable

Correct Resolution

---

## 33. RKISP Validation

Validate:

ISP Running

Frames Produced

No Errors

---

## 34. V4L2 Validation

Validate:

Device Exists

Format Correct

Buffers Working

---

## 35. NV12 Validation

Validate:

Width

Height

Stride

Size

Offsets

Generate:

nv12_validation.json

---

## 36. Tight vs Padded Validation

Record:

Actual Layout

Never assume.

---

## 37. DMA-BUF Validation

Validate:

FD Valid

Import Success

No Corruption

Lifetime Correct

Generate:

dmabuf_validation.json

---

## 38. EGLImage Validation

Validate:

Import

Texture

Preview

Generate:

egl_validation.json

---

## 39. Intrinsics Validation

Validate:

Focal Length

Principal Point

Resolution

---

## 40. Warp Validation

Validate:

Matrix

Crop

Scale

Alignment

Generate:

warp_validation.json

---

## 41. Replay Validation

Replay Route

Consume Frames

Compare Behavior

Generate:

replay_validation.json

---

## 42. Overlay Validation

Validate:

Path

Lane

Road Edge

Lead Vehicle

---

## 43. Timing Validation

Measure:

Capture

Publish

Receive

Display

Generate:

camera_timing.json

---

## 44. Stress Validation

1 Hour Minimum

4 Hours Preferred

Monitor:

Drops

Latency

Memory

Temperature

---

## 45. Recovery Validation

Validate:

Camera Restart

Replay Restart

DMA-BUF Reconnect

Recovery Success

---

## 46. Acceptance Criteria

Camera PASS when:

Frames Correct

Intrinsics Correct

Warp Correct

Timing Correct

No Corruption

---

# Section C — AI Agent Operating Manual

## 47. Discovery Workflow

Discover:

Sensor

RKISP

V4L2

Formats

DMA-BUF

Intrinsics

Warp

Generate:

camera_analysis.json

---

## 48. Fork Adaptation Rules

Never assume:

Video Device

Resolution

Format

Intrinsics

Warp Files

Discover dynamically.

---

## 49. Patch Strategy

Allowed:

Sensor Integration

V4L2 Integration

DMA-BUF Export

Warp Generation

Validation Hooks

Avoid:

Planner Changes

Controls Changes

Model Semantics Changes

---

## 50. IMX415 Bring-Up Workflow

Sensor
↓
RKISP
↓
V4L2
↓
NV12
↓
VisionIPC
↓
Validation
↓
DMA-BUF
↓
Validation
↓
Production

---

## 51. Reporting Requirements

Generate:

camera_inventory.json

camera_analysis.json

nv12_validation.json

dmabuf_validation.json

warp_validation.json

camera_timing.json

---

## 52. Troubleshooting

Green Image

Purple Image

Repeated Bottom Region

Wrong Overlay

Wrong Warp

Wrong Intrinsics

DMA-BUF Failure

No Frames

Document root cause and fix.

---

## 53. Production Modes

Mode 1

Baseline

RKISP
↓
VisionIPC
↓
OpenCL

Mode 2

DMA-BUF

RKISP
↓
DMA-BUF
↓
VisionIPC

Mode 3

DMA-BUF + EGLImage

RKISP
↓
DMA-BUF
├→ VisionIPC
└→ EGLImage

Recommended:

Mode 3

---

## 54. Production Readiness

Required:

IMX415 PASS

RKISP PASS

NV12 PASS

DMA-BUF PASS

Warp PASS

Replay PASS

Stress PASS

Recovery PASS

---

## 55. Final Checklist

IMX415
[ ]

RKISP
[ ]

V4L2
[ ]

NV12
[ ]

DMA-BUF
[ ]

EGLImage
[ ]

Intrinsics
[ ]

Warp
[ ]

Replay
[ ]

Stress
[ ]

Recovery
[ ]

Result:

PASS / FAIL


<!-- END ai/camera.md -->

---

## File: `ai/deployment.md`

<!-- BEGIN ai/deployment.md -->

# DEPLOYMENT.MD (Authoritative Version)

# Engineering Specification + Deployment Verification Specification + AI Agent Operating Manual

Version: 2.0

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Camera:

* IMX415
* RKISP
* V4L2

Target Runtime:

* RKNN Vision Core 0
* RKNN Policy Core 1
* DMA-BUF
* EGLImage
* Mali-G610 GPU

Target Forks:

* openpilot
* sunnypilot
* frogpilot
* OPKR
* KisaPilot

---

# Section A — Engineering Specification

## 1. Objective

Deployment exists to move a validated RK3588 AI stack into production.

Required order:

camera.md
↓
visionipc.md
↓
modeld.md
↓
rknn.md
↓
validation.md
↓
performance.md
↓
deployment.md

Deployment is the final gate.

---

## 2. Deployment Philosophy

Deployment is not:

Successful Build

Deployment is:

Validated System
↓
Stable Runtime
↓
Stable Planner
↓
Safe Vehicle Behavior

---

## 3. Production Architecture

Target architecture:

IMX415
↓
RKISP
↓
V4L2
↓
NV12 DMA-BUF
├──────────────┬─────────────────┐
│              │                 │
▼              ▼                 ▼
VisionIPC    EGLImage         loggerd
↓              ↓
OpenCL       Mali GPU
↓              ↓
RKNN Vision  UI Preview
↓              ↓
RKNN Policy  Overlay
↓
modelV2/msgq
↓
planner
↓
controls

---

## 4. Deployment Ownership

camera.md

owns:

Camera Readiness

visionipc.md

owns:

Transport Readiness

modeld.md

owns:

Model Pipeline Readiness

rknn.md

owns:

NPU Runtime Readiness

validation.md

owns:

Correctness Verification

performance.md

owns:

Performance Verification

deployment.md

owns:

Release Process

---

## 5. Deployment Modes

Mode 1

Baseline

RKISP
↓
VisionIPC
↓
OpenCL
↓
RKNN

Mode 2

DMA-BUF

RKISP
↓
DMA-BUF
↓
VisionIPC
↓
RKNN

Mode 3

DMA-BUF + EGLImage

RKISP
↓
DMA-BUF
├→ VisionIPC → RKNN
└→ EGLImage → Mali GPU → UI

Production recommendation:

Mode 3

---

## 6. Release Philosophy

Validation
↓
Performance
↓
Road Testing
↓
Release Candidate
↓
Production

Never skip stages.

---

## 7. Repository Tracking

Record:

Repository

Fork

Branch

Commit

Date

Operator

Generate:

deployment_metadata.json

---

## 8. Branch Strategy

Recommended:

main
↓
rk3588-validation
↓
rk3588-production

Never deploy from development branches.

---

## 9. Artifact Architecture

Required:

Vision Model

Policy Model

Metadata

Warp Files

Configuration Files

Validation Reports

Performance Reports

Deployment Reports

---

## 10. Artifact Inventory

Generate:

artifact_inventory.json

Record:

Path

Size

Hash

Version

Timestamp

---

## 11. Checksum Policy

Generate SHA256 for:

Models

Metadata

Configs

Reports

Store permanently.

---

## 12. Version Tracking

Track:

Repository Commit

Model Version

Metadata Version

Runtime Version

Kernel Version

Deployment Version

---

## 13. Configuration Ownership

Document:

Runtime Selection

Camera Settings

DMA-BUF Settings

EGL Settings

Model Paths

Metadata Paths

---

## 14. Runtime Architecture

Vision

↓

Core 0

Policy

↓

Core 1

Core 2

↓

Reserved

---

## 15. CPU Architecture

Preferred:

A76 cores

CPU4–CPU7

Avoid A55 execution.

---

## 16. Scheduler Policy

Optional:

SCHED_FIFO

Priority:

50–60

Only after validation.

---

## 17. Logging Policy

Deployment must record:

Errors

Warnings

Inference Times

Planner State

Camera State

NPU State

---

## 18. Monitoring Philosophy

Every deployment must be observable.

Unmonitored deployments are unsupported.

---

## 19. Health Monitoring

Track:

CPU

GPU

NPU

Memory

Temperature

Planner

Generate:

health_report.json

---

## 20. Deployment Artifacts

Store:

Validation Reports

Performance Reports

Deployment Reports

Logs

Checksums

Rollback Package

---

# Section B — Deployment Verification Specification

## 21. Pre-Deployment Gate

Required:

Camera PASS

VisionIPC PASS

Modeld PASS

RKNN PASS

Validation PASS

Performance PASS

---

## 22. Repository Verification

Verify:

Repository Exists

Branch Correct

Commit Recorded

Working Tree Clean

---

## 23. Artifact Verification

Verify:

Exists

Readable

Correct Hash

Correct Version

Generate:

artifact_verification.json

---

## 24. Camera Verification

Verify:

IMX415 Detected

Resolution Correct

FPS Correct

NV12 Correct

DMA-BUF Working

Generate:

camera_verification.json

---

## 25. VisionIPC Verification

Verify:

Streams Exist

Timestamps Valid

Consumers Alive

Generate:

visionipc_verification.json

---

## 26. DMA-BUF Verification

Verify:

FD Valid

Import Success

No Corruption

Generate:

dmabuf_verification.json

---

## 27. EGL Verification

Verify:

EGLImage Import

Texture Creation

Camera Preview

Generate:

egl_verification.json

---

## 28. OpenCL Verification

Verify:

loadyuv.cl

transform.cl

Execution Success

Generate:

opencl_verification.json

---

## 29. RKNN Verification

Verify:

Runtime Available

Vision Model Loads

Policy Model Loads

Core Assignment Correct

Generate:

rknn_verification.json

---

## 30. Metadata Verification

Verify:

Metadata Exists

Matches Model

Version Recorded

Generate:

metadata_verification.json

---

## 31. Startup Verification

Verify:

Camera Starts

VisionIPC Starts

Modeld Starts

Planner Starts

UI Starts

All remain alive.

---

## 32. Runtime Verification

Validate:

Inference Success

No Crashes

Stable Outputs

---

## 33. Validation Report Verification

Required:

Camera Validation

VisionIPC Validation

Model Validation

Planner Validation

System Validation

---

## 34. Performance Report Verification

Required:

Latency PASS

FPS PASS

Memory PASS

Thermals PASS

Recovery PASS

---

## 35. Production Performance Targets

Mode 3 Target:

Camera → modelV2

15–27 ms

Camera → UI

20–35 ms

---

## 36. Memory Verification

Verify:

No Leaks

Stable Allocation Count

Stable Buffer Usage

---

## 37. Thermal Verification

Verify:

CPU < 80°C

NPU < 85°C

GPU Stable

No Throttling

---

## 38. Recovery Verification

Verify:

Camera Restart

Runtime Restart

Model Reload

Recovery Success

---

## 39. Stress Verification

Minimum:

1 Hour

Preferred:

4 Hours

No Crashes

No Leaks

No Performance Collapse

---

## 40. Acceptance Criteria

All verification sections PASS.

---

# Section C — Road Test Specification

## 41. Road Test Philosophy

Bench success is insufficient.

Road validation is mandatory.

---

## 42. Phase 1

Low-Speed Testing

Validate:

Overlay

Planner

Inference

Camera Stability

---

## 43. Phase 2

Mixed Traffic

Validate:

Curves

Intersections

Traffic

Planner Stability

---

## 44. Phase 3

Extended Operation

1–4 Hours

Monitor:

Latency

Memory

Temperature

Planner

---

## 45. Overlay Validation

Validate:

Path

Lane

Road Edge

Lead Vehicle

Overlay must remain stable.

---

## 46. Planner Validation

Validate:

Planner Alive

Planner Stable

No Timing Drift

No Unexpected Behavior

---

## 47. UI Validation

Validate:

Camera Preview

Overlay Rendering

DMA-BUF Path

EGLImage Path

---

## 48. Runtime Recovery Validation

Validate:

Camera Restart

Runtime Restart

Replay Restart

Model Reload

Recovery Success

---

# Section D — Release Engineering

## 49. Release Candidate Process

RC1
↓
Validation
↓
RC2
↓
Validation
↓
Production

---

## 50. Regression Policy

Repeat validation after:

Model Updates

Runtime Updates

Camera Updates

Repository Updates

---

## 51. Long-Term Maintenance

Store:

Validation Reports

Performance Reports

Deployment Reports

For every release.

---

## 52. Security Policy

Verify:

Model Integrity

Metadata Integrity

Artifact Integrity

Prevent corrupted deployments.

---

## 53. Rollback Philosophy

Rollback must be immediate.

Never deploy without rollback.

---

## 54. Rollback Assets

Known Good Branch

Known Good Models

Known Good Metadata

Known Good Runtime

Known Good Configurations

---

## 55. Rollback Triggers

Planner Instability

Runtime Crashes

Thermal Instability

Memory Leak

Unexpected Outputs

Immediate rollback required.

---

## 56. Release Package Structure

release_bundle/

models/

metadata/

configs/

reports/

logs/

checksums/

rollback/

---

# Section E — AI Agent Operating Manual

## 57. Repository Discovery Workflow

Discover:

Camera

VisionIPC

DMA-BUF

EGL

OpenCL

Modeld

RKNN

Planner

UI

Generate:

deployment_inventory.json

---

## 58. Fork Adaptation Rules

Never assume:

Paths

Runtime Layout

Metadata Location

Environment Variables

Discover dynamically.

---

## 59. Deployment Workflow

Discovery
↓
Verification
↓
Validation
↓
Performance
↓
Road Testing
↓
Release Candidate
↓
Production

---

## 60. AI Agent Responsibilities

Analyze Repository

Generate Validation Plan

Generate Performance Plan

Generate Rollback Plan

Generate Deployment Plan

Generate Reports

---

## 61. Reporting Requirements

Generate:

deployment_metadata.json

artifact_inventory.json

camera_verification.json

visionipc_verification.json

rknn_verification.json

deployment_report.json

deployment_inventory.json

---

## 62. Troubleshooting

Model Load Failure

DMA-BUF Failure

EGL Import Failure

Thermal Throttling

Planner Failure

Overlay Failure

Memory Leak

Deployment Rollback

Document root cause and resolution.

---

## 63. Failure Modes

Runtime Failure

Planner Failure

Thermal Failure

Memory Leak

DMA-BUF Failure

GPU Import Failure

Artifact Corruption

Rollback Failure

---

## 64. Production Readiness

Required:

Camera PASS

VisionIPC PASS

DMA-BUF PASS

EGL PASS

Modeld PASS

RKNN PASS

Validation PASS

Performance PASS

Road Testing PASS

---

## 65. Production Gate

Deployment prohibited until:

All acceptance criteria PASS.

No exceptions.

---

## 66. Final Checklist

Repository
[ ]

Camera
[ ]

VisionIPC
[ ]

DMA-BUF
[ ]

EGLImage
[ ]

Modeld
[ ]

RKNN
[ ]

Validation
[ ]

Performance
[ ]

Road Testing
[ ]

Rollback Package
[ ]

Documentation
[ ]

Result:

PASS / FAIL

---

## 67. Final Deployment Record

Status:

PASS / FAIL

Repository:

Branch:

Commit:

Hardware:

Runtime:

Date:

Operator:

Notes:

Only PASS deployments may be considered production-ready.


<!-- END ai/deployment.md -->

---

## File: `ai/modeld.md`

<!-- BEGIN ai/modeld.md -->

# MODELD.MD (Authoritative Version)

# Engineering Specification + Validation Specification + AI Agent Operating Manual

Version: 3.0

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Runtime:

* RKNN Vision Core 0
* RKNN Policy Core 1
* OpenCL Preprocessing
* DMA-BUF
* VisionIPC

Target Camera:

* IMX415
* RKISP
* NV12

Target Forks:

* openpilot
* sunnypilot
* frogpilot
* OPKR
* KisaPilot

---

# Section A — Engineering Specification

## 1. Objective

This document defines:

* modeld architecture
* preprocessing pipeline
* tensor generation
* metadata handling
* RKNN integration
* model output publishing
* planner interaction
* validation requirements

Goal:

Production-quality RK3588 modeld implementation.

---

## 2. What modeld Is

modeld is the perception runtime.

It is responsible for:

Camera Frames
↓
Preprocessing
↓
Tensor Generation
↓
Vision Model
↓
Policy Model
↓
Output Parsing
↓
modelV2
↓
Planner

modeld is not:

* camera driver
* VisionIPC transport
* planner
* controls system

---

## 3. Production Pipeline

IMX415
↓
RKISP
↓
NV12 DMA-BUF
↓
VisionIPC
↓
modeld
↓
loadyuv.cl
↓
transform.cl
↓
DrivingModelFrame.prepare()
↓
Vision Tensor
↓
RKNN Vision Core 0
↓
Hidden State
↓
RKNN Policy Core 1
↓
Output Parsing
↓
modelV2/msgq
↓
Planner

---

## 4. Modeld Ownership

camera.md

owns:

Camera Correctness

visionipc.md

owns:

Frame Transport

modeld.md

owns:

Preprocessing

Tensor Generation

Model Orchestration

Output Parsing

rknn.md

owns:

RKNN Runtime

validation.md

owns:

Correctness Verification

---

## 5. Modeld Philosophy

Do not rewrite working preprocessing.

The safest architecture is:

NV12
↓
loadyuv.cl
↓
transform.cl
↓
Tensor
↓
RKNN

Only inference changes.

---

## 6. Tinygrad Replacement Rule

Replace:

tinygrad inference

Do not replace:

camera pipeline

warp generation

preprocessing

metadata semantics

planner outputs

---

## 7. Vision Model Ownership

Vision model generates:

* scene understanding
* feature vectors
* hidden state

Vision model executes first.

---

## 8. Policy Model Ownership

Policy model consumes:

features

desire

hidden state

driving context

Policy executes second.

---

## 9. Production RKNN Assignment

Vision

↓

Core 0

Policy

↓

Core 1

Core 2

↓

Reserved

---

## 10. Hidden State Architecture

Vision
↓
hidden_state
↓
Policy

Hidden state must persist across frames.

---

## 11. Temporal Architecture

Single-frame validation is insufficient.

Validate:

100+

Consecutive Frames

Minimum.

---

## 12. OpenCL Architecture

Production preprocessing:

loadyuv.cl
↓
transform.cl

Do not bypass unless validated.

---

## 13. Why OpenCL Remains

OpenCL already produces:

Correct tensors

Correct geometry

Correct warps

Changing it increases risk.

---

## 14. Tensor Architecture

Typical outputs:

img

big_img

feature tensors

hidden state

---

## 15. Tensor Layout Policy

Supported:

NCHW

NHWC

Layout must be discovered.

Never assumed.

---

## 16. Metadata Architecture

Metadata defines:

Inputs

Outputs

Shapes

Dtypes

Slices

Semantics

Metadata is authoritative.

---

## 17. Metadata Rule

Never hardcode:

Output indices

Slice locations

Output ownership

Read metadata.

---

## 18. Output Parsing Architecture

Vision Output
↓
Metadata
↓
Parsed Structures
↓
modelV2

---

## 19. Message Publishing

Publish:

modelV2

cameraOdometry

related messages

through msgq/cereal

---

## 20. Planner Interface

Planner consumes:

modelV2

Modeld must preserve:

schema

units

frequency

semantics

---

## 21. CPU Architecture

Prefer:

A76 cores

CPU4–CPU7

for modeld.

---

## 22. Scheduler Policy

Optional:

SCHED_FIFO

Priority:

50–60

Only after validation.

---

## 23. Performance Targets

Current:

18–30 ms

Camera → modelV2

Target:

<30 ms

---

## 24. DMA-BUF Interaction

DMA-BUF affects:

Frame transport

Not:

Tensor semantics

Not:

Model outputs

---

## 25. VisionIPC Interaction

Modeld consumes:

VisionIPC frames

Modeld must validate:

format

timestamps

layout

before preprocessing.

---

## 26. Replay Compatibility

Replay must generate identical:

tensors

outputs

planner behavior

when compared to live input.

---

## 27. Failure Modes

Wrong Tensor

Wrong Layout

Wrong Metadata

Wrong Hidden State

Wrong Outputs

Planner Instability

Must be detected.

---

## 28. Production Rule

Never optimize:

Before validation.

Never deploy:

Before validation.

---

# Section B — Validation Specification

## 29. Discovery Validation

Discover:

modeld path

metadata

runtime

inputs

outputs

Generate:

modeld_inventory.json

---

## 30. Input Validation

Validate:

Frame Shape

Frame Layout

Frame Timing

Frame Integrity

---

## 31. VisionIPC Validation

Validate:

Frames Arrive

Timestamps Valid

No Corruption

---

## 32. OpenCL Validation

Validate:

loadyuv.cl

transform.cl

Execution Success

Generate:

opencl_validation.json

---

## 33. Tensor Dump Validation

Dump:

img

big_img

hidden state

Generate:

tensor_validation.json

---

## 34. Tensor Statistics Validation

Record:

Min

Max

Mean

Std

Compare with reference.

---

## 35. Tensor Reconstruction Validation

Tensor
↓
Image

Validate:

crop

warp

color

alignment

---

## 36. Metadata Validation

Validate:

Input Count

Output Count

Shapes

Dtypes

Slices

Generate:

metadata_validation.json

---

## 37. Vision Validation

Tinygrad
↓
Reference

RKNN
↓
Candidate

Same Input

Compare Outputs

---

## 38. Vision Metrics

MAE

Relative MAE

Correlation

Cosine Similarity

---

## 39. Vision Acceptance

Minimum:

Correlation > 0.995

Preferred:

Correlation > 0.999

---

## 40. Policy Validation

Same Features

Compare Outputs

Generate:

policy_validation.json

---

## 41. Policy Metrics

MAE

Relative MAE

Correlation

Cosine Similarity

---

## 42. Policy Acceptance

Minimum:

Correlation > 0.995

Preferred:

Correlation > 0.999

---

## 43. Hidden State Validation

Validate:

Persistence

Reuse

Temporal Consistency

---

## 44. Multi-Frame Validation

Minimum:

100 Frames

Preferred:

1000+

---

## 45. Output Validation

Validate:

modelV2

cameraOdometry

Units

Schemas

Frequency

---

## 46. Planner Validation

Validate:

Planner Alive

Planner Stable

Planner Outputs Reasonable

---

## 47. Replay Validation

Replay Route

Compare Outputs

Generate:

replay_validation.json

---

## 48. Latency Validation

Measure:

Preprocessing

Vision

Policy

Publishing

Generate:

latency_report.json

---

## 49. Stress Validation

1 Hour Minimum

4 Hours Preferred

Validate:

Memory

Latency

Temperature

---

## 50. Recovery Validation

Validate:

Runtime Restart

Model Reload

Replay Restart

Recovery Success

---

## 51. Acceptance Criteria

Modeld PASS when:

Tensor PASS

Metadata PASS

Vision PASS

Policy PASS

Planner PASS

Latency PASS

---

# Section C — AI Agent Operating Manual

## 52. Repository Discovery Workflow

Discover:

modeld

metadata

runtime

inputs

outputs

planner interface

Generate:

modeld_analysis.json

---

## 53. Fork Adaptation Rules

Never assume:

model names

metadata paths

runtime names

output ordering

Discover dynamically.

---

## 54. RKNN Port Workflow

Discover
↓
Tensor Validation
↓
Metadata Validation
↓
Vision Validation
↓
Policy Validation
↓
Planner Validation
↓
Performance Validation
↓
Deployment

---

## 55. Allowed Modifications

Inference Runtime

Metadata Reader

Validation Hooks

Performance Tools

Output Verification

---

## 56. Avoid Modifications

Planner Logic

Controls Logic

Message Semantics

Camera Geometry

Warp Logic

Unless explicitly required.

---

## 57. Reporting Requirements

Generate:

modeld_inventory.json

modeld_analysis.json

tensor_validation.json

metadata_validation.json

vision_validation.json

policy_validation.json

latency_report.json

---

## 58. Troubleshooting

Wrong Overlay

Wrong Tensor

Wrong Metadata

Wrong Hidden State

Wrong Planner Output

Runtime Failure

Document root cause and fix.

---

## 59. Production Modes

Mode 1

Tinygrad

Mode 2

RKNN Vision Only

Mode 3

RKNN Vision + Policy

Recommended:

Mode 3

---

## 60. Production Readiness

Required:

Tensor PASS

Metadata PASS

Vision PASS

Policy PASS

Planner PASS

Latency PASS

Replay PASS

Recovery PASS

---

## 61. Final Checklist

VisionIPC
[ ]

OpenCL
[ ]

Tensor
[ ]

Metadata
[ ]

Vision
[ ]

Policy
[ ]

Hidden State
[ ]

Planner
[ ]

Latency
[ ]

Replay
[ ]

Recovery
[ ]

Result:

PASS / FAIL


<!-- END ai/modeld.md -->

---

## File: `ai/performance.md`

<!-- BEGIN ai/performance.md -->

# PERFORMANCE.MD (Authoritative Version)

# Engineering Specification + Validation Specification + AI Agent Operating Manual

Version: 2.0

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Camera:

* IMX415
* RKISP
* V4L2

Target Runtime:

* RKNN Vision Core 0
* RKNN Policy Core 1
* Mali-G610 GPU
* OpenCL preprocessing
* DMA-BUF
* EGLImage

Target Forks:

* openpilot
* sunnypilot
* frogpilot
* OPKR
* KisaPilot

---

# Section A — Engineering Specification

## 1. Objective

Performance exists to ensure:

Correctness
↓
Stability
↓
Low Latency
↓
High Throughput

Correctness always has higher priority than FPS.

---

## 2. Performance Philosophy

Never optimize:

Before Validation

Never optimize:

Before Stability

Optimization order:

Correctness
↓
Validation
↓
Stability
↓
Performance

---

## 3. Production Architecture

Target architecture:

IMX415
↓
RKISP
↓
NV12 DMA-BUF
├──────────────┬───────────────┐
│              │               │
▼              ▼               ▼
VisionIPC    EGLImage       loggerd
↓              ↓
OpenCL       Mali GPU
↓              ↓
RKNN         UI
↓
modelV2/msgq
↓
planner
↓
controls

---

## 4. Performance Ownership

camera.md

owns:

* camera timing
* capture latency

visionipc.md

owns:

* transport latency
* DMA-BUF transport

modeld.md

owns:

* preprocessing timing
* tensor timing

rknn.md

owns:

* inference timing
* NPU utilization

performance.md

owns:

* measurement
* benchmarking
* optimization
* acceptance

---

## 5. Performance Layers

Layer 1

Camera

Layer 2

VisionIPC

Layer 3

Preprocessing

Layer 4

Inference

Layer 5

Publishing

Layer 6

Planner

Layer 7

UI

Each layer must be measured independently.

---

## 6. Latency Philosophy

Measure:

Average

Median

95%

99%

Maximum

Average latency alone is insufficient.

---

## 7. Throughput Philosophy

Measure:

FPS

Frame Drops

Queue Depth

Processing Rate

---

## 8. Jitter Philosophy

Low jitter is often more important than high FPS.

Target:

<5 ms

Preferred:

<2 ms

---

## 9. Orange Pi 5 Performance Targets

Current Baseline:

Camera → modelV2

18–30 ms

Current UI:

30–45 ms

---

## 10. DMA-BUF Targets

Expected:

Camera → modelV2

15–27 ms

Gain:

1–4 ms

---

## 11. DMA-BUF + EGL Targets

Expected:

Camera → modelV2

15–27 ms

Camera → UI

20–35 ms

Gain:

3–8 ms

---

## 12. FPS Targets

Minimum:

20 FPS

Target:

30 FPS

Preferred:

40+ FPS

without violating latency targets.

---

## 13. End-to-End Budget

Target:

<30 ms

Acceptable:

<40 ms

Maximum:

50 ms

---

## 14. Camera Budget

Capture:

3–5 ms

Target.

---

## 15. VisionIPC Budget

Transport:

1–2 ms

Target.

---

## 16. OpenCL Budget

loadyuv.cl

transform.cl

Combined:

3–6 ms

Target.

---

## 17. Vision RKNN Budget

Vision Core 0

Target:

8–12 ms

---

## 18. Policy RKNN Budget

Policy Core 1

Target:

2–5 ms

---

## 19. Publish Budget

modelV2/msgq

Target:

1–2 ms

---

## 20. UI Budget

GPU Render

Target:

3–12 ms

---

## 21. CPU Architecture

RK3588:

4× Cortex-A76

4× Cortex-A55

Production:

Prefer A76

---

## 22. CPU Affinity

Recommended:

modeld

↓

CPU4-CPU7

Avoid A55 migration.

---

## 23. Scheduler Policy

Optional:

SCHED_FIFO

Priority:

50–60

Only after validation.

---

## 24. NPU Architecture

Core 0

Vision

Core 1

Policy

Core 2

Reserved

---

## 25. NPU Assignment Rule

Never share:

Vision

and

Policy

on same core.

---

## 26. GPU Architecture

Mali-G610

Responsibilities:

UI Rendering

Texture Rendering

OpenGL

Not:

RKNN Inference

---

## 27. EGLImage Architecture

DMA-BUF
↓
EGLImage
↓
GPU Texture

Purpose:

Zero-copy camera preview

---

## 28. Memory Architecture

Track:

Camera Buffers

VisionIPC Buffers

DMA-BUF Buffers

GPU Textures

RKNN Buffers

Feature Buffers

Hidden State Buffers

---

## 29. Buffer Reuse Policy

Avoid:

Per-frame allocation

Prefer:

Persistent buffers

---

## 30. Logging Policy

Performance tests must record:

CPU

GPU

NPU

Memory

Latency

Temperature

---

# Section B — Validation Specification

## 31. Camera Performance Validation

Measure:

Capture Latency

Frame Rate

Frame Drops

Generate:

camera_performance.json

---

## 32. VisionIPC Validation

Measure:

Transport Latency

Queue Depth

Drops

Generate:

visionipc_performance.json

---

## 33. DMA-BUF Validation

Measure:

Copy Reduction

CPU Usage Reduction

Latency Improvement

Generate:

dmabuf_performance.json

---

## 34. OpenCL Validation

Measure:

loadyuv.cl

transform.cl

Execution Time

Generate:

opencl_performance.json

---

## 35. Tensor Validation

Measure:

Tensor Preparation Time

Allocation Count

Buffer Reuse

---

## 36. Vision Performance Validation

Measure:

Inference Time

Queue Delay

Core Utilization

Generate:

vision_performance.json

---

## 37. Policy Performance Validation

Measure:

Inference Time

Queue Delay

Core Utilization

Generate:

policy_performance.json

---

## 38. Combined Inference Validation

Measure:

Vision + Policy

Target:

<20 ms

---

## 39. Planner Validation

Measure:

Planner Frequency

Planner Latency

Planner Jitter

Generate:

planner_performance.json

---

## 40. UI Validation

Measure:

Render Time

Display Latency

Overlay Latency

Generate:

ui_performance.json

---

## 41. EGL Validation

Measure:

Import Time

Texture Creation

Render Time

Generate:

egl_performance.json

---

## 42. FPS Validation

Record:

Average FPS

Minimum FPS

Maximum FPS

95%

99%

---

## 43. Latency Validation

Record:

Average

Median

95%

99%

Maximum

---

## 44. Copy Count Validation

Measure:

Camera Copies

VisionIPC Copies

UI Copies

Goal:

Minimum Copies

---

## 45. CPU Validation

Measure:

A76 Usage

A55 Usage

Migration

Scheduler Behavior

---

## 46. GPU Validation

Measure:

GPU Utilization

Texture Throughput

UI Load

---

## 47. NPU Validation

Measure:

Core 0 Utilization

Core 1 Utilization

Core 2 Utilization

---

## 48. Memory Validation

Measure:

RSS

Virtual Memory

Allocation Count

Leaks

---

## 49. Thermal Validation

Measure:

CPU Temperature

GPU Temperature

NPU Temperature

---

## 50. Long Duration Validation

Minimum:

1 Hour

Preferred:

4 Hours

Record:

Latency

Memory

Temperature

FPS

---

## 51. Recovery Validation

Measure:

Camera Restart

Runtime Restart

Model Reload

Recovery Time

---

## 52. Acceptance Criteria

Camera PASS

VisionIPC PASS

OpenCL PASS

RKNN PASS

Planner PASS

UI PASS

Latency PASS

Thermals PASS

Memory PASS

Recovery PASS

---

# Section C — AI Agent Operating Manual

## 53. Discovery Workflow

Discover:

Camera

VisionIPC

DMA-BUF

OpenCL

RKNN

Planner

UI

Generate:

performance_inventory.json

---

## 54. Benchmark Workflow

Discovery
↓
Camera
↓
VisionIPC
↓
DMA-BUF
↓
OpenCL
↓
Vision
↓
Policy
↓
Planner
↓
UI

Generate Reports

---

## 55. Optimization Workflow

Baseline
↓
Validate
↓
DMA-BUF
↓
Validate
↓
EGLImage
↓
Validate
↓
CPU Affinity
↓
Validate

Never skip validation.

---

## 56. Fork Adaptation Rules

Never assume:

CPU numbering

Runtime names

Model paths

Environment variables

Discover dynamically.

---

## 57. Reporting Requirements

Generate:

camera_performance.json

visionipc_performance.json

dmabuf_performance.json

opencl_performance.json

vision_performance.json

policy_performance.json

planner_performance.json

ui_performance.json

thermal_report.json

latency_report.json

performance_inventory.json

---

## 58. Troubleshooting

Low FPS

High Latency

Thermal Throttling

DMA-BUF Fallback

NPU Contention

CPU Migration

Planner Jitter

UI Lag

Memory Leak

Document root cause and fix.

---

## 59. Failure Modes

Thermal Throttling

Memory Leak

NPU Contention

DMA-BUF Failure

GPU Import Failure

Planner Starvation

Queue Saturation

Latency Spike

---

## 60. Production Modes

Mode 1

Baseline

RKISP
↓
VisionIPC
↓
OpenCL
↓
RKNN

Mode 2

DMA-BUF

RKISP
↓
DMA-BUF
↓
VisionIPC
↓
RKNN

Mode 3

DMA-BUF + EGLImage

RKISP
↓
DMA-BUF
├→ VisionIPC → RKNN
└→ EGLImage → Mali GPU → UI

Recommended:

Mode 3

---

## 61. Expected Performance

Mode 1

Camera → modelV2

18–30 ms

Camera → UI

30–45 ms

Mode 2

15–27 ms

27–42 ms

Mode 3

15–27 ms

20–35 ms

---

## 62. Production Readiness

Required:

Latency PASS

FPS PASS

Memory PASS

Thermals PASS

DMA-BUF PASS

EGL PASS

Planner PASS

Recovery PASS

---

## 63. Final Checklist

Camera
[ ]

VisionIPC
[ ]

DMA-BUF
[ ]

OpenCL
[ ]

Vision RKNN
[ ]

Policy RKNN
[ ]

Planner
[ ]

UI
[ ]

Latency
[ ]

FPS
[ ]

Memory
[ ]

Thermals
[ ]

Recovery
[ ]

Result:

PASS / FAIL


<!-- END ai/performance.md -->

---

## File: `ai/rknn.md`

<!-- BEGIN ai/rknn.md -->

# RKNN.MD (Authoritative Version)

## Section A — Engineering Specification

### 1. Objective

Preserve:

* Model outputs
* Planner behavior
* Tensor semantics
* Metadata semantics

Replace only:

Tinygrad
↓
RKNN

No planner modifications.

No controls modifications.

No vehicle interface modifications.

---

### 2. RKNN Integration Philosophy

Required behavior:

Same Inputs
↓
Same Tensors
↓
Same Metadata
↓
Same Outputs

Only execution backend changes.

---

### 3. RK3588 NPU Architecture

NPU Core 0

NPU Core 1

NPU Core 2

Approximate capability:

6 TOPS INT8

Validate actual runtime.

---

### 4. NPU Ownership

Vision Model

↓

Core 0

Policy Model

↓

Core 1

Core 2

↓

Reserved

Ownership documented.

---

### 5. Core Assignment Rules

Never share:

Vision

and

Policy

on the same core.

Avoid:

RKNNLite.NPU_CORE_AUTO

for production.

---

### 6. Runtime Architecture

Application

↓

ModelRunner

↓

RKNNRunner

↓

RKNN Runtime

↓

NPU

Modeld must never directly call RKNN APIs.

---

### 7. Runtime Discovery

Validate:

/dev/rknpu0

Runtime library

Toolkit version

Kernel support

Generate:

runtime_report.json

---

### 8. Model Discovery

Discover:

driving_vision.rknn

driving_policy.rknn

Generate:

model_inventory.json

Record:

* size
* hash
* version
* timestamp

---

### 9. Runtime API Architecture

Support:

inference()

or

inputs_set()
run()
outputs_get()

Detect automatically.

---

### 10. Runtime Abstraction Layer

ModelRunner

Required interface:

initialize()

validate()

infer()

shutdown()

---

### 11. RKNNRunner Architecture

Responsibilities:

* load model
* validate metadata
* validate inputs
* execute inference
* validate outputs

Non-responsibilities:

* camera
* preprocessing
* planner
* metadata parsing

---

### 12. Model Loading

Load:

Vision Model

and

Policy Model

separately.

Never merge.

---

### 13. Backend Selection

Supported:

OPENPILOT_MODELD_BACKEND=tinygrad

OPENPILOT_MODELD_BACKEND=rknn

OPENPILOT_MODELD_BACKEND=auto

---

### 14. Tinygrad Fallback

Tinygrad remains mandatory.

Purposes:

* validation
* debugging
* unsupported hardware
* recovery

Never remove Tinygrad.

---

### 15. Tensor Architecture

Image Tensors

State Tensors

Feature Tensors

Policy Tensors

Ownership belongs to modeld.

---

### 16. Tensor Layout Architecture

Possible:

NCHW

NHWC

Never assume.

Validate.

---

### 17. NCHW Specification

Example:

[1,12,128,256]

Batch

Channels

Height

Width

---

### 18. NHWC Specification

Example:

[1,128,256,12]

Batch

Height

Width

Channels

---

### 19. Layout Conversion Strategy

Convert only at:

Inference Boundary

Never modify:

VisionIPC

loadyuv.cl

transform.cl

DrivingModelFrame.prepare()

---

### 20. NHWC RKNN Integration

Recommended:

Camera
↓
Preprocessing
↓
NCHW Tensor
↓
Transpose
↓
NHWC RKNN Input

Inference

---

### 21. Vision Model Architecture

Consumes:

img

big_img

Optional calibration inputs

Produces:

path

lanes

road edges

features

hidden state

---

### 22. Policy Model Architecture

Consumes:

features_buffer

desire

traffic_convention

lateral_control_params

prev_desired_curv

Produces:

trajectory

curvature

policy decisions

---

### 23. Hidden State Architecture

Examples:

LSTM

GRU

Transformer Cache

Feature Buffer

History Tensor

Must persist.

---

### 24. Feature Buffer Lifecycle

Frame N
↓
Inference
↓
Update Buffer
↓
Frame N+1
↓
Reuse Buffer

---

### 25. Metadata Ownership

Metadata owns:

* input names
* output names
* shapes
* slices
* semantics

RKNN does not own metadata.

---

## Section B — Validation Specification

### 26. Runtime Validation

Verify:

Runtime Available

NPU Available

API Detected

Version Recorded

---

### 27. Model Validation

Verify:

File Exists

Readable

Correct Version

Correct Hash

---

### 28. Metadata Validation

Validate:

Input Count

Output Count

Input Shapes

Output Shapes

Dtypes

Generate:

metadata_report.json

---

### 29. Tensor Validation

Validate:

Shape

Layout

Dtype

Batch

Generate:

tensor_validation.json

---

### 30. Layout Validation

Validate:

NCHW

or

NHWC

Never infer.

---

### 31. Vision Validation

Generate:

vision_validation.json

Record:

Inputs

Outputs

Shapes

Layouts

Dtypes

---

### 32. Policy Validation

Generate:

policy_validation.json

Record:

Inputs

Outputs

Shapes

Layouts

Dtypes

---

### 33. Hidden State Validation

Generate:

hidden_state_report.json

Validate:

Persistence

Shape

Dtype

Consistency

---

### 34. Feature Buffer Validation

Validate:

Buffer Size

Reuse

Persistence

Update Logic

---

### 35. ONNX Reference Validation

ONNX becomes reference implementation.

Compare:

ONNX

↓

RKNN

---

### 36. Validation Dataset

Use:

Replay Routes

Driving Clips

Recorded Datasets

Webcam Testing

Generate:

validation_dataset.json

---

### 37. Comparison Metrics

Required:

MAE

Relative MAE

Correlation

Cosine Similarity

---

### 38. Acceptance Targets

Vision:

Correlation > 0.995

Policy:

Correlation > 0.995

---

### 39. Multi-Frame Validation

Minimum:

100 consecutive frames

Single-frame validation is insufficient.

---

### 40. Timing Validation

Record:

Inference Start

Inference End

Latency

FPS

Generate:

timing_report.json

---

### 41. Queue Validation

Input Queue

Inference Queue

Dropped Frames

Generate:

queue_report.json

---

### 42. Memory Validation

RSS

Virtual Memory

Tensor Allocations

30-minute test minimum.

---

### 43. Threading Validation

Camera Thread

Preprocess Thread

Inference Thread

Publish Thread

Validate no starvation.

---

### 44. Stress Testing

30 Minutes

1 Hour

4 Hours

Generate:

stress_report.json

---

### 45. Recovery Testing

Reload Runtime

Reload Model

Restart Runner

Revalidate Outputs

---

### 46. Acceptance Test Suite

Runtime Test

Metadata Test

Tensor Test

Vision Test

Policy Test

State Test

Timing Test

Recovery Test

Stress Test

---

## Section C — AI Agent Operating Manual

### 47. Repository Discovery Workflow

Discover:

* runtime layer
* runner layer
* model locations
* metadata locations
* backend selection

Generate:

rknn_analysis.json

---

### 48. Fork Adaptation Rules

Never assume:

* paths
* model names
* metadata names
* environment variables

Discover dynamically.

---

### 49. Patch Strategy

Allowed:

RKNNRunner

Backend Selection

Runtime Detection

Layout Conversion

Validation Layer

Avoid:

Planner

Controls

Vehicle Interface

---

### 50. AI Agent Validation Workflow

Discover
↓
Runtime Validation
↓
Model Validation
↓
Metadata Validation
↓
Tensor Validation
↓
ONNX Comparison
↓
Stress Test
↓
Recovery Test

---

### 51. Reporting Requirements

Generate:

runtime_report.json

metadata_report.json

vision_validation.json

policy_validation.json

hidden_state_report.json

queue_report.json

performance_report.json

rknn_analysis.json

---

### 52. Failure Modes

Wrong Layout

Wrong Shape

Metadata Mismatch

Hidden State Reset

Runtime Crash

NPU Timeout

Memory Leak

Output Mismatch

---

### 53. Error Handling Policy

Fail Fast

Generate Report

Preserve Logs

Do Not Publish Invalid Outputs

---

### 54. Recovery Policy

Allowed:

Reload Model

Reload Runtime

Restart RKNNRunner

Not Allowed:

Silent Failure

Publishing Invalid Outputs

---

### 55. Production Readiness

Required:

Runtime Stable

Metadata Validated

Layout Validated

Outputs Validated

Hidden State Validated

ONNX Comparison Passed

Memory Stable

Recovery Tested

---

### 56. Production Gate

Deployment prohibited until:

All validation sections PASS.

---

### 57. Final Checklist

Runtime
[ ]

Models
[ ]

Metadata
[ ]

Layout
[ ]

Vision
[ ]

Policy
[ ]

Hidden State
[ ]

ONNX Comparison
[ ]

Performance
[ ]

Recovery
[ ]

Result:

PASS / FAIL


<!-- END ai/rknn.md -->

---

## File: `ai/validation.md`

<!-- BEGIN ai/validation.md -->

# VALIDATION.MD (Authoritative Version)

# Engineering Specification + Validation Specification + AI Agent Operating Manual

Version: 2.0

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Camera:

* IMX415
* RKISP
* V4L2
* NV12
* DMA-BUF

Target Runtime:

* RKNN Vision Core 0
* RKNN Policy Core 1
* OpenCL
* Mali GPU
* EGLImage

Target Forks:

* openpilot
* sunnypilot
* frogpilot
* OPKR
* KisaPilot

---

# Section A — Engineering Specification

## 1. Objective

Validation exists to prove:

Camera Correct
↓
VisionIPC Correct
↓
Preprocessing Correct
↓
Metadata Correct
↓
Vision Model Correct
↓
Policy Model Correct
↓
Planner Correct
↓
System Stable

Validation is proof.

UI appearance alone is not validation.

---

## 2. Validation Philosophy

Every layer must pass independently.

Failure at any layer invalidates all higher layers.

Validation order:

Camera
↓
VisionIPC
↓
Preprocessing
↓
Metadata
↓
Vision
↓
Policy
↓
Planner
↓
System

---

## 3. Golden Reference Philosophy

Reference implementation:

Tinygrad

or

Official OpenPilot implementation

All comparisons must use:

Identical Inputs

---

## 4. Validation Architecture

Discovery
↓
Artifact Collection
↓
Metric Generation
↓
Comparison
↓
Acceptance
↓
PASS / FAIL

---

## 5. Validation Ownership

camera.md

owns:

Camera Correctness

visionipc.md

owns:

Frame Correctness

modeld.md

owns:

Tensor Correctness

rknn.md

owns:

Inference Correctness

validation.md

owns:

Proof

---

## 6. Production Pipeline

IMX415
↓
RKISP
↓
NV12 DMA-BUF
├──────────────┬──────────────┐
│              │              │
▼              ▼              ▼
VisionIPC    EGLImage       loggerd
↓              ↓
OpenCL       Mali GPU
↓              ↓
RKNN         UI
↓
modelV2
↓
Planner

Every stage must be validated.

---

## 7. Validation Artifacts

Generate:

camera_validation.json

visionipc_validation.json

metadata_validation.json

tensor_validation.json

vision_validation.json

policy_validation.json

planner_validation.json

system_validation.json

validation_inventory.json

---

## 8. Dataset Requirements

Minimum:

1000 Frames

Preferred:

10000+ Frames

Production:

Multiple Routes

---

## 9. Validation Environments

Replay

Recorded Video

Live Camera

Bench Testing

Vehicle Testing

All should be documented.

---

## 10. Acceptance Philosophy

PASS

means:

Measured

Validated

Documented

Repeatable

---

# Section B — Camera Validation

## 11. Camera Discovery Validation

Validate:

Device

Resolution

FPS

Format

Sensor

Generate:

camera_inventory.json

---

## 12. IMX415 Validation

Validate:

Sensor Detected

Resolution Correct

FPS Stable

No Frame Corruption

---

## 13. RKISP Validation

Validate:

ISP Active

Frames Delivered

No ISP Errors

---

## 14. V4L2 Validation

Validate:

Device Node

Format

Buffer Mode

Frame Timing

---

## 15. NV12 Validation

Validate:

Width

Height

Stride

Plane Offsets

Buffer Size

Layout

Never assume.

---

## 16. Tight vs Padded Validation

Detect:

Tight NV12

or

Padded NV12

Record actual layout.

---

## 17. DMA-BUF Validation

Validate:

FD Valid

Import Success

Lifetime Correct

No Corruption

Generate:

dmabuf_validation.json

---

## 18. Camera Timing Validation

Measure:

Capture

Publish

Receive

Latency

Generate:

camera_timing.json

---

## 19. Overlay Validation

Validate:

Preview

Path

Lane

Road Edge

Lead Vehicle

---

## 20. Camera Acceptance Criteria

Camera PASS

when:

Frames Correct

Timing Correct

No Corruption

---

# Section C — VisionIPC Validation

## 21. Stream Validation

Validate:

Producer

Consumers

Frames Arriving

Generate:

visionipc_inventory.json

---

## 22. Timestamp Validation

Validate:

Capture

Publish

Receive

Display

Monotonicity required.

---

## 23. Frame ID Validation

Validate:

Monotonic IDs

No Duplicates

No Unexpected Jumps

---

## 24. Synchronization Validation

Validate:

Ordering

Timing

Consumer Alignment

---

## 25. Replay Validation

Replay Route
↓
VisionIPC
↓
Modeld

Must match reference behavior.

---

## 26. EGLImage Validation

Validate:

Import

Texture Creation

Preview

Generate:

egl_validation.json

---

## 27. UI Validation

Validate:

Preview

Overlay

Latency

No Artifacts

---

# Section D — Preprocessing Validation

## 28. OpenCL Validation

Validate:

loadyuv.cl

transform.cl

Execution Success

Generate:

opencl_validation.json

---

## 29. Tensor Validation

Dump:

img

big_img

feature tensors

Generate:

tensor_validation.json

---

## 30. Tensor Layout Validation

Validate:

NCHW

or

NHWC

Record actual layout.

---

## 31. Tensor Statistics Validation

Record:

Min

Max

Mean

Std

Compare with reference.

---

## 32. Tensor Reconstruction Validation

Tensor
↓
Image Reconstruction

Inspect:

Crop

Warp

Color

Artifacts

---

## 33. Warp Validation

Validate:

Transform Matrix

Crop Region

Scale

Alignment

Generate:

warp_validation.json

---

# Section E — Metadata Validation

## 34. Metadata Discovery

Locate:

Metadata Files

Version

Hashes

Generate:

metadata_inventory.json

---

## 35. Metadata Validation

Validate:

Inputs

Outputs

Shapes

Dtypes

Slices

Names

---

## 36. Slice Validation

Validate:

Start

End

Ownership

Semantic Meaning

---

## 37. Metadata Acceptance

Metadata must match:

Model

Runtime

Outputs

Exactly.

---

# Section F — Vision Model Validation

## 38. Vision Input Validation

Validate:

Input Count

Shape

Layout

Dtype

---

## 39. Vision Output Validation

Validate:

Output Count

Shape

Layout

Dtype

---

## 40. Tinygrad vs RKNN Validation

Tinygrad
↓
Reference

RKNN
↓
Candidate

Same Input

Compare Outputs

---

## 41. Vision Metrics

Calculate:

MAE

Relative MAE

Correlation

Cosine Similarity

---

## 42. Vision Acceptance Targets

Minimum:

Correlation > 0.995

Preferred:

Correlation > 0.999

---

# Section G — Policy Validation

## 43. Policy Input Validation

Validate:

Features

Desire

Traffic Convention

Curvature Inputs

---

## 44. Policy Output Validation

Validate:

Trajectory

Curvature

Decision Outputs

---

## 45. Tinygrad vs RKNN Policy Validation

Same Features

Compare Outputs

---

## 46. Policy Metrics

MAE

Relative MAE

Correlation

Cosine Similarity

---

## 47. Policy Acceptance Targets

Minimum:

Correlation > 0.995

Preferred:

Correlation > 0.999

---

# Section H — Planner Validation

## 48. Planner Health Validation

Validate:

Alive

Stable

Responsive

---

## 49. Planner Output Validation

Compare:

Trajectory

Curvature

Path

Against Reference

---

## 50. Message Validation

Validate:

modelV2

cameraOdometry

Units

Schemas

Frequency

---

## 51. Overlay Validation

Validate:

Overlay Stability

Alignment

Road Tracking

No Clipping

---

# Section I — System Validation

## 52. Latency Validation

Measure:

Camera

VisionIPC

OpenCL

Vision

Policy

Publish

Planner

UI

Generate:

latency_report.json

---

## 53. FPS Validation

Measure:

Average FPS

Minimum FPS

Maximum FPS

95%

99%

---

## 54. Memory Validation

Measure:

RSS

Virtual Memory

Allocation Count

Leaks

Generate:

memory_validation.json

---

## 55. Thermal Validation

Measure:

CPU

GPU

NPU

Board

Generate:

thermal_validation.json

---

## 56. Stress Validation

Minimum:

1 Hour

Preferred:

4 Hours

Monitor:

Latency

Memory

Temperature

FPS

---

## 57. Recovery Validation

Validate:

Camera Restart

Replay Restart

Runtime Restart

Model Reload

Recovery Success

---

## 58. Failure Injection

Simulate:

Corrupt Metadata

Corrupt Model

Invalid Tensor

DMA-BUF Failure

Runtime Failure

Validate safe behavior.

---

# Section J — AI Agent Operating Manual

## 59. Discovery Workflow

Discover:

Camera

VisionIPC

OpenCL

Metadata

Modeld

RKNN

Planner

UI

Generate:

validation_inventory.json

---

## 60. Validation Workflow

Discovery
↓
Camera
↓
VisionIPC
↓
Preprocessing
↓
Metadata
↓
Vision
↓
Policy
↓
Planner
↓
System

---

## 61. Fork Adaptation Rules

Never assume:

Paths

Model Names

Metadata Locations

Runtime Layout

Environment Variables

Discover dynamically.

---

## 62. Reporting Requirements

Generate:

camera_validation.json

visionipc_validation.json

tensor_validation.json

metadata_validation.json

vision_validation.json

policy_validation.json

planner_validation.json

system_validation.json

latency_report.json

validation_inventory.json

---

## 63. Troubleshooting

Wrong Overlay

Tensor Mismatch

Metadata Mismatch

Replay Failure

DMA-BUF Failure

EGL Failure

Planner Instability

Memory Leak

Thermal Issues

Document root cause and fix.

---

## 64. Failure Modes

Camera Failure

VisionIPC Failure

Tensor Failure

Metadata Failure

Vision Failure

Policy Failure

Planner Failure

System Failure

---

## 65. Production Readiness

Required:

Camera PASS

VisionIPC PASS

OpenCL PASS

Metadata PASS

Vision PASS

Policy PASS

Planner PASS

Latency PASS

Memory PASS

Thermals PASS

Recovery PASS

---

## 66. Production Gate

Deployment prohibited until:

All validation sections PASS.

No exceptions.

---

## 67. Final Checklist

Camera
[ ]

VisionIPC
[ ]

DMA-BUF
[ ]

EGLImage
[ ]

OpenCL
[ ]

Metadata
[ ]

Vision
[ ]

Policy
[ ]

Planner
[ ]

Latency
[ ]

FPS
[ ]

Memory
[ ]

Thermals
[ ]

Recovery
[ ]

Result:

PASS / FAIL


<!-- END ai/validation.md -->

---

## File: `ai/visionipc.md`

<!-- BEGIN ai/visionipc.md -->

# VISIONIPC.MD (Authoritative Version)

# Engineering Specification + Validation Specification + Production Specification + AI Agent Operating Manual

Version: 3.0

Target Hardware:

* RK3588
* Orange Pi 5
* Orange Pi 5 Plus

Target Camera:

* IMX415

Target Runtime:

* VisionIPC
* DMA-BUF
* EGLImage
* OpenCL
* RKNN

---

# Section A — What VisionIPC Is

## 1. Purpose

VisionIPC is the transport layer used by OpenPilot.

Its job is:

```text
Move camera frames
from producer
to consumer
```

Example:

```text
camerad
    ↓
VisionIPC
    ↓
modeld
```

VisionIPC does NOT:

```text
Run inference
Parse metadata
Control vehicle
Plan trajectory
```

It only transports frames.

---

## 2. Why VisionIPC Exists

Without VisionIPC:

```text
Camera
  ↓
Shared Memory
  ↓
Manual Synchronization
  ↓
Multiple Copies
```

Problems:

```text
high latency
frame corruption
ownership confusion
```

VisionIPC solves this.

---

## 3. Production Goal

VisionIPC must provide:

```text
Low latency
Frame ordering
Timestamp consistency
Buffer ownership
Replay compatibility
```

---

# Section B — Production Architecture

## 4. Complete Flow

```text
IMX415
   ↓
RKISP
   ↓
NV12 DMA-BUF
   ↓
VisionIPC Server
   ↓
VisionIPC Client
   ↓
modeld
```

---

## 5. UI Flow

```text
NV12 DMA-BUF
   ↓
VisionIPC
   ↓
EGLImage
   ↓
GPU Texture
   ↓
UI Preview
```

---

## 6. Logging Flow

```text
VisionIPC
   ↓
loggerd
   ↓
route logs
```

---

# Section C — Ownership Model

## 7. Producer

Usually:

```text
camerad
```

owns:

```text
capture
buffer creation
timestamp generation
```

---

## 8. Consumer

Usually:

```text
modeld
```

owns:

```text
frame consumption
tensor generation
```

---

## 9. Ownership Rule

```text
One producer

Many consumers
```

Allowed.

---

## 10. Forbidden Ownership

```text
Multiple producers
same stream
```

Forbidden.

---

# Section D — Stream Architecture

## 11. Road Camera Stream

Example:

```text
VISION_STREAM_ROAD
```

Contains:

```text
road-facing frames
```

---

## 12. Driver Stream

Example:

```text
VISION_STREAM_DRIVER
```

Contains:

```text
driver monitoring frames
```

---

## 13. Wide Stream

Example:

```text
VISION_STREAM_WIDE
```

Contains:

```text
wide camera frames
```

---

## 14. Single Camera Deployment

For IMX415-only deployment:

```text
ROAD stream enabled

DRIVER disabled

WIDE disabled
```

Preferred.

---

# Section E — Buffer Lifecycle

## 15. Standard Lifecycle

```text
Camera Capture
    ↓
Buffer Allocation
    ↓
VisionIPC Publish
    ↓
Consumer Receive
    ↓
Processing
    ↓
Release
```

---

## 16. DMA-BUF Lifecycle

```text
RKISP
   ↓
DMA-BUF FD
   ↓
VisionIPC
   ↓
modeld
```

No CPU copy.

---

## 17. CPU Copy Lifecycle

```text
RKISP
   ↓
NV12
   ↓
CPU memcpy
   ↓
VisionIPC
```

Allowed.

Not preferred.

---

# Section F — Timestamp System

## 18. Purpose

Every frame needs:

```text
capture timestamp
```

---

## 19. Timestamp Flow

```text
Camera
   ↓
timestamp generated
   ↓
VisionIPC publish
   ↓
modeld receive
```

---

## 20. Rule

Timestamps must be:

```text
monotonic
```

Never:

```text
decreasing
```

---

## 21. Validation

Verify:

```text
Frame N+1 > Frame N
```

Always.

---

# Section G — DMA-BUF Integration

## 22. Why DMA-BUF

Normal path:

```text
Camera
 ↓
Copy
 ↓
VisionIPC
```

DMA-BUF:

```text
Camera
 ↓
Shared FD
 ↓
VisionIPC
```

---

## 23. Benefits

```text
Lower latency
Lower CPU usage
Less memory traffic
```

---

## 24. Production Target

Preferred:

```text
DMA-BUF enabled
```

---

# Section H — EGLImage Integration

## 25. Purpose

Display camera preview without:

```text
RGB conversion
```

---

## 26. Flow

```text
DMA-BUF
   ↓
EGLImage
   ↓
GPU Texture
   ↓
OpenGL
   ↓
UI
```

---

## 27. Benefit

Reduces:

```text
CPU usage
preview latency
```

---

# Section I — modeld Integration

## 28. Receive Path

```text
VisionIPC
   ↓
recv()
   ↓
NV12 frame
```

---

## 29. Tensor Flow

```text
NV12
   ↓
loadyuv.cl
   ↓
transform.cl
   ↓
tensor
```

---

## 30. Rule

VisionIPC transports frames.

VisionIPC never generates tensors.

---

# Section J — Replay Integration

## 31. Replay Flow

```text
route log
   ↓
replay
   ↓
VisionIPC
   ↓
modeld
```

---

## 32. Requirement

Replay must behave like:

```text
live camera
```

---

## 33. Validation

Replay output:

```text
must match
live pipeline
```

---

# Section K — Performance Targets

## 34. Standard Path

```text
RKISP
 ↓
VisionIPC
 ↓
modeld
```

Target:

```text
1–3 ms
```

---

## 35. DMA-BUF Path

Target:

```text
<1 ms
```

Typical:

```text
0.3–0.8 ms
```

---

## 36. End-to-End Target

```text
Camera → modelV2

<30 ms
```

Preferred:

```text
<25 ms
```

---

# Section L — Validation Specification

## 37. Stream Validation

Verify:

```text
frames arrive
```

---

## 38. Timestamp Validation

Verify:

```text
timestamps increase
```

---

## 39. Ordering Validation

Verify:

```text
no reordering
```

---

## 40. Drop Validation

Verify:

```text
no excessive drops
```

---

## 41. Replay Validation

Verify:

```text
replay works
```

---

# Section M — Failure Modes

## 42. Buffer Corruption

Symptoms:

```text
green image
purple image
split frame
```

---

## 43. Timestamp Corruption

Symptoms:

```text
negative latency
out-of-order frames
```

---

## 44. Ownership Bugs

Symptoms:

```text
random crashes
stale frames
```

---

# Section N — AI Agent Rules

## 45. Must Understand

Before modifying:

```text
stream types
timestamps
buffer ownership
DMA-BUF
EGLImage
```

---

## 46. Must Not

Never:

```text
change stream semantics

change timestamp semantics

change ownership semantics
```

---

## 47. Always Validate

After modification:

```text
stream validation

timestamp validation

replay validation

performance validation
```

---

# Section O — Production Deployment

## 48. Recommended Pipeline

```text
IMX415
 ↓
RKISP
 ↓
NV12 DMA-BUF
 ↓
VisionIPC
 ├── modeld
 └── EGLImage Preview
```

---

## 49. Expected Timing

```text
VisionIPC:
0.3–1.0 ms

Camera → modelV2:
15–30 ms

Camera → UI:
20–35 ms
```

---

## 50. Final Production Certification

VisionIPC PASS when:

```text
Frames Valid
Timestamps Valid
Ordering Valid
Replay Valid
Performance Valid
DMA-BUF Valid
```

Result:

```text
PRODUCTION READY
```


<!-- END ai/visionipc.md -->

---

## File: `commit.md`

<!-- BEGIN commit.md -->

# RK3588 Port Analysis

## Authoritative Version

### Repository: sunnypilot-pc

### Branch: master-rk3588

---

# Purpose of This Document

This document explains exactly what the `master-rk3588` branch does, why each major commit exists, and how the author modified Sunnypilot/OpenPilot to run on an Orange Pi 5 (RK3588).

This document is intended to be the authoritative engineering reference for future development.

The goal is not to describe OpenPilot in general.

The goal is to explain:

* What was changed
* Why it was changed
* What problem it solves
* What breaks if removed
* How it affects RK3588
* How it affects OpenPilot architecture

---

# Executive Summary

Many developers assume this branch is:

```text
OpenPilot
↓
RKNN
↓
RK3588 NPU
```

This is not what the branch primarily does.

After analyzing the commits, the actual purpose is:

```text
OpenPilot
↓
Remove Comma Hardware Dependencies
↓
Add Webcam / V4L2 Support
↓
Allow No IMU
↓
Allow No Driver Camera
↓
Adapt Camera Geometry
↓
Adapt UI Resolution
↓
Run on Orange Pi 5
```

The branch is primarily a Linux SBC adaptation branch.

The RK3588-specific work focuses on making OpenPilot boot and run on Orange Pi hardware.

---

# Architectural Overview

Original OpenPilot assumes:

```text
Comma Device
├── Road Camera
├── Driver Camera
├── IMU
├── GPS
├── Panda
├── CAN
└── Touch Display
```

Orange Pi 5 provides:

```text
Orange Pi 5
├── IMX415
├── V4L2
├── Linux
└── Generic Display
```

Most expected hardware does not exist.

Therefore OpenPilot fails.

The entire branch exists to solve that problem.

---

# Commit Analysis

---

# Commit: b51be4e

Title:

```text
feat(selfdrive): Make op run
```

This is the most important commit in the branch.

Without this commit:

```text
Manager Starts
↓
Required Hardware Missing
↓
Process Failures
↓
OpenPilot Exits
```

The author modified multiple subsystems.

---

## selfdrive/locationd/locationd.py

Purpose:

```text
Allow operation without standard Comma sensors.
```

Normal OpenPilot expects:

```text
IMU
GPS
Vehicle Signals
```

to be present.

On Orange Pi:

```text
none are guaranteed.
```

The modifications relax startup requirements.

Without this change:

```text
locationd refuses to initialize.
```

---

## selfdrive/modeld

Files:

```text
modeld.py
dmonitoringmodeld.py
SConscript
```

Purpose:

```text
Allow modeld to run without Comma camera hardware.
```

Normally:

```text
Road Camera
Driver Camera
```

must exist.

The port allows:

```text
single camera
webcam
IMX415
```

operation.

Without these changes:

```text
modeld startup fails.
```

---

## tools/webcam/camera.py

Purpose:

```text
Create a webcam abstraction layer.
```

Instead of:

```text
Comma Camera
```

the system can use:

```text
/dev/video0
/dev/video1
/dev/video11
```

through OpenCV.

This is one of the most important files in the entire branch.

It becomes the camera bridge between Linux V4L2 devices and OpenPilot.

---

## tools/webcam/camerad.py

Purpose:

```text
Create a Linux replacement for camerad.
```

The original camerad assumes Comma hardware.

This version allows:

```text
USB Webcam
IMX415
Any V4L2 Camera
```

to feed frames into VisionIPC.

---

## selfdrive/selfdrived/selfdrived.py

Purpose:

```text
Relax startup validation.
```

Normal OpenPilot checks:

```text
Driver Monitoring
Sensors
Vehicle State
```

Many do not exist on Orange Pi.

The author removes blocking conditions.

---

## system/manager/process_config.py

Purpose:

```text
Change process startup behavior.
```

The manager normally launches:

```text
camerad
sensord
hardwared
```

The port disables unsupported services and introduces webcam-based alternatives.

---

# Why This Commit Exists

Without it:

```text
Orange Pi
↓
Manager Starts
↓
Missing Hardware
↓
Failure
```

With it:

```text
Orange Pi
↓
Webcam
↓
Modeld
↓
UI
↓
Running System
```

---

# Commit: 6e91b9c

Title:

```text
feat(tools): Support old local route
```

Purpose:

```text
Improve offline replay support.
```

Files:

```text
tools/lib/route.py
tools/plotjuggler/juggle.py
tools/car_porting/auto_fingerprint.py
selfdrive/debug/uiview.py
```

The modifications allow:

```text
Local Route Logs
```

to be replayed without relying on Comma cloud infrastructure.

This is important because most Orange Pi development occurs offline.

Without this change:

```text
Testing becomes significantly harder.
```

---

# Commit: cab810f

Title:

```text
fix(tools): Fix tools
```

Purpose:

```text
Reduce process requirements for development.
```

Driver monitoring components are removed from some workflows.

The process list focuses on:

```text
webcamerad
ui
calibrationd
plannerd
```

instead of:

```text
Driver Monitoring Stack
```

Why?

Because bench testing generally has:

```text
No Driver Camera
```

and therefore driver monitoring is unnecessary.

---

# Commit: f39cc16

Title:

```text
feat(more): Adapter to rk3588
```

This is the true RK3588 adaptation commit.

---

## cereal/messaging/**init**.py

Purpose:

```text
Increase communication tolerance.
```

Timeout values are relaxed.

Reason:

```text
Orange Pi startup timing differs from Comma hardware.
```

Without this:

```text
False timeout warnings occur.
```

---

## cereal/services.py

Purpose:

```text
Adjust service timing expectations.
```

OpenPilot assumes:

```text
Comma Device Timing
```

The author adapts those assumptions to Linux SBC behavior.

---

## common/realtime.py

Purpose:

```text
Adjust realtime scheduling.
```

Reason:

```text
RK3588 Linux scheduling differs from TICI scheduling.
```

This prevents:

```text
Process starvation
Watchdog failures
Timing instability
```

---

## calibrationd.py

Purpose:

```text
Relax calibration assumptions.
```

Because:

```text
IMX415 mounting geometry differs.
```

and factory Comma calibration data does not exist.

---

## modeld.py

Purpose:

```text
Improve inference loop stability.
```

Changes focus on:

```text
Timing
Service Integration
Linux Compatibility
```

rather than NPU acceleration.

---

## selfdrived.py

Purpose:

```text
Further reduce hardware assumptions.
```

This allows OpenPilot to continue operating even when expected Comma services are absent.

---

# Why This Commit Exists

This commit effectively tells OpenPilot:

```text
You are running on Orange Pi,
not on a Comma device.
```

and adjusts system behavior accordingly.

---

# Commit: 95af03c

Title:

```text
feat(camera): Change camera focal
```

This commit changes camera geometry.

Original values:

```text
1928x1208
2648 focal length
```

New values:

```text
1280x720
1095 focal length
```

Reason:

```text
The camera is no longer the original Comma camera.
```

OpenPilot heavily depends on accurate camera calibration.

If focal length is incorrect:

```text
Lane Detection Errors
Path Estimation Errors
Calibration Errors
```

occur.

---

# Commit: 712bcb2

Title:

```text
feat(camera): Change camera focal to imx415
```

This is the second camera correction commit.

Focal length:

```text
1095
↓
900
```

This strongly suggests:

```text
The first calibration was still inaccurate.
```

The author tuned specifically for:

```text
IMX415 optics.
```

This is one of the strongest pieces of evidence that the branch targets IMX415 hardware.

---

# Commit: bf3f07e

Title:

```text
feat(ui): Adapter ui size to 800x400
```

Largest patch in the branch.

More than 60 files modified.

Purpose:

```text
Adapt OpenPilot UI to small displays.
```

Original OpenPilot assumes:

```text
1080p class displays.
```

Orange Pi deployments often use:

```text
800x400 LCD panels.
```

Without this patch:

```text
Buttons overlap
Text becomes unreadable
Settings screens break
UI becomes unusable
```

Affected systems:

```text
Sidebar
Onroad UI
Offroad UI
Settings
Networking
Widgets
Translations
```

This patch makes the system practical on embedded displays.

---

# Commit: 306a880

Title:

```text
feat(locationd): Allow no imu
```

Purpose:

```text
Allow operation without IMU.
```

Adds support for:

```bash
NO_IMU=1
```

Many Orange Pi installations have:

```text
No IMU
No Yaw Sensor
```

Without this patch:

```text
locationd may fail
Localization becomes invalid
```

The patch allows development systems to continue functioning.

---

# Does This Branch Use RK3588 NPU?

Most likely:

```text
No.
```

There is no evidence in these commits of:

```text
RKNN Toolkit
librknnrt.so
model.rknn
RKNN Inference Pipeline
```

Instead the branch focuses on:

```text
Hardware Adaptation
Camera Integration
Startup Relaxation
UI Scaling
Timing Adjustments
```

Therefore:

```text
master-rk3588
```

should be viewed as:

```text
RK3588 Linux Adaptation Branch
```

rather than:

```text
RK3588 NPU Branch
```

---

# Final Conclusion

The branch accomplishes five major goals:

1. Make OpenPilot run without Comma hardware.
2. Allow webcam and V4L2 camera operation.
3. Adapt camera geometry for IMX415.
4. Adapt UI for 800×400 displays.
5. Allow operation without IMU and other unavailable sensors.

The result is:

```text
Orange Pi 5
↓
IMX415 Camera
↓
Linux V4L2
↓
OpenPilot/Sunnypilot
↓
Working Development Environment
```

This is the true purpose of the `master-rk3588` branch.


<!-- END commit.md -->

---

## File: `diagrams/camera_pipeline.md`

<!-- BEGIN diagrams/camera_pipeline.md -->

# CAMERA_PIPELINE.MD (Authoritative Version)

# Architecture Diagram + Validation Diagram + Production Diagram + AI Agent Operating Diagram

Version: 3.0

Target Hardware:

* RK3588
* Orange Pi 5

Target Camera:

* IMX415

Target Pipeline:

* RKISP
* V4L2
* NV12
* DMA-BUF
* VisionIPC
* EGLImage
* OpenCL
* RKNN
* modelV2
* Planner

---

# Section A — Production Camera Pipeline

## 1. Full Production Pipeline

```text
IMX415
  ↓
MIPI CSI-2
  ↓
RK3588 CSI Receiver
  ↓
RKISP
  ↓
V4L2
  ↓
NV12 DMA-BUF
  ├──────────────────────────────┬──────────────────────────────┐
  │                              │                              │
  ▼                              ▼                              ▼
VisionIPC                     EGLImage                       loggerd
  ↓                              ↓
modeld                         Mali GPU Texture               route logs
  ↓                              ↓
loadyuv.cl                     UI camera preview
  ↓                              ↓
transform.cl                   OpenGL overlay
  ↓                              ↓
model tensor                   display
  ↓
RKNN Vision Core 0
  ↓
RKNN Policy Core 1
  ↓
modelV2 / msgq
  ↓
planner
  ↓
controlsd
```

---

# Section B — Baseline Pipeline

## 2. Safe Baseline Path

```text
IMX415
  ↓
RKISP / V4L2
  ↓
NV12
  ↓
VisionIPC
  ↓
loadyuv.cl + transform.cl
  ↓
model tensor
  ↓
RKNN Vision Core 0
  ↓
RKNN Policy Core 1
  ↓
modelV2
  ↓
planner
```

Expected:

```text
Camera → modelV2: 18–30 ms
Camera → UI:      30–45 ms
```

---

# Section C — DMA-BUF Optimized Pipeline

## 3. DMA-BUF Path

```text
IMX415
  ↓
RKISP / V4L2
  ↓
NV12 DMA-BUF
  ↓
VisionIPC zero-copy
  ↓
OpenCL preprocessing
  ↓
RKNN
  ↓
modelV2
```

Expected:

```text
Camera → modelV2: 15–27 ms
```

---

# Section D — GPU Zero-Copy UI Pipeline

## 4. EGLImage Preview Path

```text
NV12 DMA-BUF
  ↓
EGLImage
  ↓
Mali GPU Texture
  ↓
OpenGL Camera Preview
  ↓
Path / Lane Overlay
  ↓
Display
```

Expected:

```text
Camera → visible UI: 20–35 ms
```

---

# Section E — Forbidden Slow Pipeline

## 5. Avoid This Path

```text
IMX415
  ↓
OpenCV
  ↓
BGR
  ↓
BGR → NV12
  ↓
numpy copy
  ↓
RKNN
```

Reason:

```text
High CPU load
Extra memory copies
Higher latency
Possible 50+ ms pipeline
```

---

# Section F — Ownership Diagram

```text
camera.md
  owns:
    IMX415
    RKISP
    V4L2
    NV12
    DMA-BUF export
    intrinsics
    warp

visionipc.md
  owns:
    frame transport
    stream identity
    timestamps
    buffer ownership

modeld.md
  owns:
    loadyuv.cl
    transform.cl
    tensor generation
    model orchestration

rknn.md
  owns:
    RKNN runtime
    NPU core assignment

performance.md
  owns:
    timing
    latency
    FPS
    resource measurement

deployment.md
  owns:
    production release
```

---

# Section G — Validation Flow Diagram

```text
Sensor detected
  ↓
MIPI stable
  ↓
RKISP streaming
  ↓
V4L2 NV12 valid
  ↓
DMA-BUF valid
  ↓
VisionIPC valid
  ↓
OpenCL tensor valid
  ↓
RKNN output valid
  ↓
modelV2 valid
  ↓
planner valid
  ↓
production ready
```

---

# Section H — AI Agent Workflow Diagram

```text
Discover camera
  ↓
Detect V4L2 format
  ↓
Validate NV12 layout
  ↓
Validate DMA-BUF
  ↓
Validate VisionIPC
  ↓
Validate tensor
  ↓
Validate RKNN
  ↓
Validate planner
  ↓
Generate reports
```

---

# Section I — Final Production Target

```text
IMX415
  ↓
RKISP
  ↓
NV12 DMA-BUF
  ├→ VisionIPC → OpenCL → RKNN Vision Core 0 → RKNN Policy Core 1 → modelV2 → planner
  └→ EGLImage → Mali GPU → UI preview + overlay
```

Result target:

```text
Camera → modelV2: <30 ms
Camera → UI:      <35 ms
```


<!-- END diagrams/camera_pipeline.md -->

---

## File: `diagrams/deployment_pipeline.md`

<!-- BEGIN diagrams/deployment_pipeline.md -->

# DEPLOYMENT_PIPELINE.MD (Authoritative Version)

# Architecture Diagram + Deployment Diagram + Production Certification Diagram + AI Agent Operating Diagram

Version: 3.0

Target Platform:

* OpenPilot
* Sunnypilot
* FrogPilot
* OPKR

Target Hardware:

* RK3588
* Orange Pi 5

Target Runtime:

* RKNN Vision
* RKNN Policy
* Tinygrad Fallback

Deployment Type:

Production Deployment

---

# Section A — Complete Production Deployment Pipeline

```text
Repository
    ↓
Architecture Discovery
    ↓
Camera Validation
    ↓
VisionIPC Validation
    ↓
Metadata Validation
    ↓
RKNN Validation
    ↓
Planner Validation
    ↓
Performance Validation
    ↓
Stress Validation
    ↓
Recovery Validation
    ↓
Rollback Validation
    ↓
Deployment Certification
    ↓
Production Release
```

Rule:

```text
Every stage must PASS before deployment.
```

---

# Section B — Production Runtime Architecture

```text
IMX415
   ↓
RKISP
   ↓
NV12 DMA-BUF
   ├───────────────────────┬───────────────────────┐
   │                       │                       │
   ▼                       ▼                       ▼
VisionIPC              EGLImage                loggerd
   ↓                       ↓
modeld                 Mali GPU
   ↓                       ↓
OpenCL                 Camera Preview
   ↓                       ↓
RKNN Vision Core 0     Overlay Rendering
   ↓
RKNN Policy Core 1
   ↓
modelV2/msgq
   ↓
Planner
   ↓
Controls
```

---

# Section C — Deployment Preparation Flow

```text
Clone Repository
   ↓
Verify Branch
   ↓
Verify Commit
   ↓
Generate Inventory
   ↓
Generate Validation Plan
   ↓
Generate Performance Plan
   ↓
Generate Deployment Plan
```

Artifacts:

```text
architecture_inventory.json
runtime_inventory.json
metadata_inventory.json
deployment_inventory.json
```

---

# Section D — Build Pipeline

```text
Source Code
   ↓
Patch Application
   ↓
Code Validation
   ↓
Build System
   ↓
Compile
   ↓
Link
   ↓
Generate Artifacts
```

Outputs:

```text
vision.rknn
policy.rknn
metadata.json
validation_report.json
performance_report.json
deployment_report.json
```

---

# Section E — Camera Deployment Validation

```text
IMX415 Detected
   ↓
MIPI Stable
   ↓
RKISP Streaming
   ↓
V4L2 NV12 Valid
   ↓
DMA-BUF Valid
   ↓
VisionIPC Valid
   ↓
PASS
```

Required:

```text
No frame corruption
No frame drops
No ISP failures
```

---

# Section F — Runtime Deployment Validation

```text
Metadata Located
   ↓
Metadata Validated
   ↓
Vision RKNN Loaded
   ↓
Policy RKNN Loaded
   ↓
Core Assignment Verified
   ↓
Inference Verified
   ↓
PASS
```

Core Assignment:

```text
Vision → Core 0
Policy → Core 1
Core 2 Reserved
```

---

# Section G — Model Validation Flow

```text
Tinygrad Reference
         │
         ▼
Reference Outputs
         │
         ▼
      Compare
         ▲
         │
RKNN Outputs
```

Metrics:

```text
MAE
Relative MAE
Cosine Similarity
Correlation
```

Acceptance:

```text
Correlation > 0.995
Preferred > 0.999
```

---

# Section H — modelV2 Deployment Validation

```text
Vision Output
    ↓
Metadata Parser
    ↓
modelV2
    ↓
msgq Publish
    ↓
Planner Receive
    ↓
Planner Stable
```

Required:

```text
No schema changes
No planner modifications
```

---

# Section I — Performance Certification Flow

```text
Camera Capture
      ↓
VisionIPC
      ↓
OpenCL
      ↓
Vision RKNN
      ↓
Policy RKNN
      ↓
modelV2 Publish
```

Targets:

```text
Vision:
8–12 ms

Policy:
2–5 ms

Camera → modelV2:
< 30 ms

Preferred:
< 25 ms
```

---

# Section J — UI Certification Flow

```text
NV12 DMA-BUF
      ↓
EGLImage
      ↓
Mali GPU Texture
      ↓
Camera Preview
      ↓
Overlay Render
      ↓
Display
```

Target:

```text
Camera → UI
< 35 ms
```

---

# Section K — Stress Certification Flow

```text
Start Runtime
      ↓
1 Hour Test
      ↓
4 Hour Test
      ↓
Memory Monitoring
      ↓
Latency Monitoring
      ↓
Thermal Monitoring
      ↓
PASS
```

Required:

```text
No crashes
No memory leaks
No NPU failures
No planner failures
```

---

# Section L — Recovery Certification Flow

```text
Camera Restart
      ↓
Recovery Verified

RKNN Restart
      ↓
Recovery Verified

modeld Restart
      ↓
Recovery Verified

Replay Restart
      ↓
Recovery Verified
```

Result:

```text
Recovery PASS
```

---

# Section M — Rollback Certification Flow

```text
Production Release
      ↓
Rollback Package Exists
      ↓
Known Good Build Stored
      ↓
Rollback Tested
      ↓
PASS
```

Rollback Methods:

```text
git revert
known-good release tag
release bundle restore
```

---

# Section N — Production Approval Matrix

```text
Camera PASS
      ↓
VisionIPC PASS
      ↓
Metadata PASS
      ↓
Vision PASS
      ↓
Policy PASS
      ↓
modeld PASS
      ↓
Planner PASS
      ↓
Performance PASS
      ↓
Stress PASS
      ↓
Recovery PASS
      ↓
Rollback PASS
      ↓
Production Approved
```

---

# Section O — AI Agent Deployment Workflow

```text
Discover Repository
      ↓
Discover Metadata
      ↓
Discover Runtime
      ↓
Generate Validation Plan
      ↓
Generate Performance Plan
      ↓
Run Validation
      ↓
Run Benchmarks
      ↓
Run Stress Tests
      ↓
Generate Reports
      ↓
Generate Certification
      ↓
Approve Deployment
```

---

# Section P — Required Deployment Artifacts

```text
architecture_inventory.json

camera_inventory.json

runtime_inventory.json

metadata_inventory.json

validation_report.json

performance_report.json

deployment_report.json

rollback_report.json
```

All required before production approval.

---

# Section Q — Forbidden Deployment Paths

Forbidden:

```text
Deploy without validation

Deploy without metadata verification

Deploy without Tinygrad comparison

Deploy without rollback plan

Deploy with failing metrics

Deploy with unknown tensor layout
```

Also forbidden:

```text
Planner modifications to fix runtime issues

Controlsd modifications to fix perception issues

Hardcoded metadata indices
```

---

# Section R — Final Production Deployment Diagram

```text
Repository
    ↓
Validation
    ↓
Performance
    ↓
Stress
    ↓
Recovery
    ↓
Rollback
    ↓
Certification
    ↓
Production Release
    ↓
IMX415
    ↓
RKISP
    ↓
NV12 DMA-BUF
    ↓
VisionIPC
    ↓
OpenCL
    ↓
RKNN Vision Core 0
    ↓
RKNN Policy Core 1
    ↓
modelV2
    ↓
Planner
    ↓
Controls
```

Final Production Targets:

```text
Camera → modelV2: < 30 ms

Preferred:
< 25 ms

Camera → UI:
< 35 ms

Vision:
8–12 ms

Policy:
2–5 ms

Production Status:
APPROVED
```


<!-- END diagrams/deployment_pipeline.md -->

---

## File: `diagrams/modeld_pipeline.md`

<!-- BEGIN diagrams/modeld_pipeline.md -->

# MODELD_PIPELINE.MD (Authoritative Version)

# Architecture Diagram + Runtime Diagram + Validation Diagram + AI Agent Operating Diagram

Version: 3.0

Target Hardware:

* RK3588
* Orange Pi 5

Target Runtime:

* OpenCL preprocessing
* RKNN Vision Core 0
* RKNN Policy Core 1
* msgq / cereal

---

# Section A — Full modeld Pipeline

```text
VisionIPC road camera frame
  ↓
modeld frame receive
  ↓
timestamp validation
  ↓
NV12 layout validation
  ↓
loadyuv.cl
  ↓
transform.cl
  ↓
DrivingModelFrame.prepare()
  ↓
image tensors
  ↓
metadata input validation
  ↓
RKNN Vision Core 0
  ↓
vision outputs
  ↓
feature buffer / hidden state update
  ↓
policy input preparation
  ↓
RKNN Policy Core 1
  ↓
policy outputs
  ↓
metadata output parsing
  ↓
modelV2 construction
  ↓
msgq / cereal publish
  ↓
plannerd
```

---

# Section B — Baseline Runtime Path

```text
NV12 frame
  ↓
OpenCL preprocessing
  ↓
NCHW tensor
  ↓
Tinygrad Vision
  ↓
Tinygrad Policy
  ↓
modelV2
```

Used for:

```text
reference
debugging
fallback
regression comparison
```

---

# Section C — RKNN Runtime Path

```text
NV12 frame
  ↓
OpenCL preprocessing
  ↓
NCHW tensor
  ↓
optional NCHW → NHWC conversion
  ↓
RKNN Vision Core 0
  ↓
features / hidden state
  ↓
RKNN Policy Core 1
  ↓
modelV2
```

Target:

```text
Camera → modelV2: 18–30 ms
With DMA-BUF:     15–27 ms
```

---

# Section D — Tensor Ownership Diagram

```text
camera.md
  owns:
    camera geometry
    intrinsics
    warp source

visionipc.md
  owns:
    frame transport
    timestamp
    frame identity

modeld.md
  owns:
    preprocessing
    tensor generation
    state update
    output parsing
    modelV2 publish

model_metadata.md
  owns:
    input names
    output names
    shapes
    slices
    semantics

rknn.md
  owns:
    NPU execution
    runtime validation
```

---

# Section E — Hidden State Flow

```text
Frame N
  ↓
Vision inference
  ↓
hidden state / features update
  ↓
Policy inference
  ↓
Store state
  ↓
Frame N+1 reuses state
```

Rule:

```text
Never reset hidden state every frame.
```

---

# Section F — Metadata Parsing Flow

```text
RKNN raw outputs
  ↓
metadata output map
  ↓
slice definitions
  ↓
path
lane lines
road edges
lead vehicles
pose
policy trajectory
  ↓
modelV2 fields
```

Rule:

```text
Never hardcode output indices.
```

---

# Section G — msgq Publish Flow

```text
modeld
  ↓
modelV2
  ↓
cereal serialization
  ↓
msgq publish
  ↓
plannerd subscribe
  ↓
planner update
```

---

# Section H — Validation Flow

```text
Frame received
  ↓
tensor dumped
  ↓
tensor stats validated
  ↓
Tinygrad output generated
  ↓
RKNN output generated
  ↓
outputs compared
  ↓
modelV2 validated
  ↓
planner validated
```

Metrics:

```text
MAE
Relative MAE
Correlation
Cosine similarity
```

Acceptance:

```text
Correlation > 0.995
Preferred > 0.999
```

---

# Section I — Performance Flow

```text
T0 camera timestamp
  ↓
T1 modeld receive
  ↓
T2 OpenCL done
  ↓
T3 vision RKNN done
  ↓
T4 policy RKNN done
  ↓
T5 modelV2 published
```

Target:

```text
T5 - T0 < 30 ms
```

---

# Section J — AI Agent Workflow

```text
Discover modeld
  ↓
Discover metadata
  ↓
Discover tensor shapes
  ↓
Preserve OpenCL preprocessing
  ↓
Add RKNN runner
  ↓
Validate Tinygrad vs RKNN
  ↓
Validate modelV2
  ↓
Validate planner
  ↓
Generate reports
```

---

# Section K — Forbidden Flow

```text
VisionIPC frame
  ↓
direct RKNN input
```

Forbidden because:

```text
VisionIPC frame is not model tensor.
```

Also forbidden:

```text
hardcoded outputs[0]
hardcoded NHWC/NCHW
planner modification for runtime bug
controlsd modification for perception bug
```

---

# Section L — Final Production Target

```text
IMX415
  ↓
RKISP
  ↓
NV12 DMA-BUF
  ↓
VisionIPC
  ↓
modeld
  ↓
loadyuv.cl + transform.cl
  ↓
RKNN Vision Core 0
  ↓
RKNN Policy Core 1
  ↓
modelV2/msgq
  ↓
planner
```

Result target:

```text
Camera → modelV2: <30 ms
Planner receives stable modelV2 at target rate
```


<!-- END diagrams/modeld_pipeline.md -->

---

## File: `diagrams/rknn_pipeline.md`

<!-- BEGIN diagrams/rknn_pipeline.md -->

# RKNN_PIPELINE.MD (Authoritative Version)

# Architecture Diagram + Runtime Diagram + Validation Diagram + Production Diagram + AI Agent Operating Diagram

Version: 3.0

Target Hardware:

* RK3588
* Orange Pi 5

Target Runtime:

* RKNN Vision Core 0
* RKNN Policy Core 1
* Tinygrad fallback
* OpenCL preprocessing
* msgq / cereal

---

# Section A — RKNN Production Pipeline

```text
IMX415
  ↓
RKISP / V4L2
  ↓
NV12 DMA-BUF
  ↓
VisionIPC
  ↓
modeld
  ↓
loadyuv.cl + transform.cl
  ↓
model tensor
  ↓
layout validation
  ↓
optional NCHW → NHWC
  ↓
RKNN Vision Model
  ↓
NPU Core 0
  ↓
vision outputs
  ↓
feature buffer / hidden state
  ↓
policy input preparation
  ↓
RKNN Policy Model
  ↓
NPU Core 1
  ↓
policy outputs
  ↓
metadata parser
  ↓
modelV2 / msgq
  ↓
plannerd
```

---

# Section B — NPU Core Assignment

```text
RK3588 NPU
  ├── Core 0
  │     └── driving_vision.rknn
  │
  ├── Core 1
  │     └── driving_policy.rknn
  │
  └── Core 2
        └── reserved / future models
```

Rule:

```text
Do not use AUTO core assignment for production.
Do not run vision and policy on the same NPU core.
```

---

# Section C — Runtime Abstraction

```text
modeld
  ↓
ModelRunner interface
  ↓
RKNNRunner
  ↓
RKNNLite / RKNN Runtime
  ↓
NPU Core
```

Fallback:

```text
modeld
  ↓
ModelRunner interface
  ↓
TinygradRunner
  ↓
Mali/OpenCL or CPU backend
```

---

# Section D — Vision Model Path

```text
image tensor
  ↓
input validation
  ↓
layout conversion if required
  ↓
RKNN Vision Core 0
  ↓
raw outputs
  ↓
metadata output map
  ↓
features
hidden state
path-related outputs
```

Expected latency:

```text
8–12 ms
```

---

# Section E — Policy Model Path

```text
features / hidden state
  ↓
desire
  ↓
traffic convention
  ↓
lateral context
  ↓
input validation
  ↓
RKNN Policy Core 1
  ↓
raw outputs
  ↓
metadata output map
  ↓
trajectory / policy outputs
```

Expected latency:

```text
2–5 ms
```

---

# Section F — Layout Handling

Tinygrad common layout:

```text
NCHW
1×12×128×256
```

RKNN possible layout:

```text
NHWC
1×128×256×12
```

Conversion boundary:

```text
OpenCL tensor
  ↓
layout validation
  ↓
transpose only if RKNN requires NHWC
  ↓
RKNN input
```

Rule:

```text
Never assume layout.
Validate from metadata and RKNN input details.
```

---

# Section G — Metadata Flow

```text
RKNN raw outputs
  ↓
metadata definitions
  ↓
output names
  ↓
slice definitions
  ↓
semantic outputs
  ↓
modelV2
```

Rule:

```text
Never hardcode outputs[0], outputs[1], outputs[2].
```

---

# Section H — Hidden State Flow

```text
Frame N
  ↓
Vision inference
  ↓
hidden state / feature buffer update
  ↓
Policy inference
  ↓
store updated state
  ↓
Frame N+1
  ↓
reuse previous state
```

Rule:

```text
Do not reset hidden state every frame.
```

---

# Section I — Validation Pipeline

```text
same input tensor
  ├── Tinygrad reference
  │       ↓
  │   reference outputs
  │
  └── RKNN candidate
          ↓
      RKNN outputs

compare:
  MAE
  Relative MAE
  Correlation
  Cosine Similarity
```

Acceptance:

```text
Correlation > 0.995
Preferred > 0.999
```

---

# Section J — Performance Timing Diagram

```text
T0 camera capture
  ↓
T1 VisionIPC receive
  ↓
T2 OpenCL done
  ↓
T3 RKNN vision done
  ↓
T4 RKNN policy done
  ↓
T5 modelV2 published
```

Target:

```text
T5 - T0 < 30 ms
```

Expected:

```text
Baseline: 18–30 ms
DMA-BUF: 15–27 ms
```

---

# Section K — Failure Diagram

```text
wrong layout
  ↓
bad RKNN tensor
  ↓
wrong vision output
  ↓
wrong modelV2
  ↓
bad planner behavior
```

or:

```text
hidden state reset
  ↓
unstable temporal output
  ↓
planner jitter
```

---

# Section L — AI Agent Workflow

```text
discover models
  ↓
discover metadata
  ↓
discover RKNN input layout
  ↓
validate tensors
  ↓
load RKNN vision on Core 0
  ↓
load RKNN policy on Core 1
  ↓
compare Tinygrad vs RKNN
  ↓
validate modelV2
  ↓
validate planner
  ↓
generate reports
```

---

# Section M — Forbidden Flow

```text
VisionIPC NV12 frame
  ↓
RKNN directly
```

Forbidden because:

```text
RKNN expects model tensor, not camera frame.
```

Also forbidden:

```text
Removing Tinygrad fallback
Hardcoding output indices
Changing planner semantics
Changing controls semantics
Ignoring metadata
Skipping multi-frame validation
```

---

# Section N — Final Production Target

```text
NV12 DMA-BUF
  ↓
VisionIPC
  ↓
OpenCL preprocessing
  ↓
RKNN Vision Core 0
  ↓
RKNN Policy Core 1
  ↓
modelV2/msgq
  ↓
planner
```

Production target:

```text
Camera → modelV2: <30 ms
Vision RKNN:       8–12 ms
Policy RKNN:       2–5 ms
Planner stable:    PASS
```


<!-- END diagrams/rknn_pipeline.md -->

---

## File: `examples/deployment_example.md`

<!-- BEGIN examples/deployment_example.md -->

# DEPLOYMENT_EXAMPLE.MD (Authoritative Version)

# Engineering Example + Deployment Example + Production Certification Example + AI Agent Operating Example

Version: 3.0

Target Platform:

* OpenPilot
* Sunnypilot
* FrogPilot
* OPKR

Target Hardware:

* Orange Pi 5
* RK3588
* RK3588S

Target Camera:

* IMX415

Target Runtime:

* RKNN Vision
* RKNN Policy

Deployment Type:

Production Release

---

# Section A — Objective

## 1. Purpose

This document demonstrates a complete production deployment of:

```text
IMX415
+
RKISP
+
VisionIPC
+
OpenCL
+
RKNN
+
OpenPilot
```

running on:

```text
Orange Pi 5
RK3588
```

---

## 2. Production Definition

Production deployment means:

```text
Validation PASS
Performance PASS
Stress PASS
Recovery PASS
Deployment PASS
```

All must pass.

---

## 3. Final Production Pipeline

```text
IMX415
↓
RKISP
↓
NV12 DMA-BUF
├──────────────┬─────────────┐
│              │             │
▼              ▼             ▼
VisionIPC    EGLImage      loggerd
↓              ↓
OpenCL       Mali GPU
↓              ↓
RKNN         UI
↓
modelV2
↓
Planner
↓
Controls
```

---

# Section B — Hardware Deployment Example

## 4. Hardware Inventory

Board:

```text
Orange Pi 5
```

CPU:

```text
4 × Cortex A76
4 × Cortex A55
```

GPU:

```text
Mali G610 MP4
```

NPU:

```text
6 TOPS
3 Core NPU
```

RAM:

```text
16 GB LPDDR4X
```

---

## 5. Camera Inventory

Camera:

```text
Sony IMX415
```

Interface:

```text
MIPI CSI-2
```

Output:

```text
NV12
```

Resolution:

```text
1280×720
```

FPS:

```text
20–30
```

---

## 6. Runtime Inventory

Vision Runtime:

```text
RKNN
```

Policy Runtime:

```text
RKNN
```

Vision Core:

```text
0
```

Policy Core:

```text
1
```

Reserved:

```text
Core 2
```

---

# Section C — Pre-Deployment Validation

## 7. Camera Validation

Results:

```text
Sensor:
PASS

MIPI:
PASS

RKISP:
PASS

V4L2:
PASS

NV12:
PASS

DMA-BUF:
PASS
```

---

## 8. VisionIPC Validation

Results:

```text
Frame Transport:
PASS

Timestamp Validation:
PASS

Replay Validation:
PASS
```

---

## 9. Metadata Validation

Results:

```text
Metadata Located:
PASS

Metadata Version:
PASS

Metadata Hash:
PASS

Slice Validation:
PASS
```

---

## 10. RKNN Validation

Vision:

```text
Correlation:
0.9997
```

Policy:

```text
Correlation:
0.9995
```

Status:

```text
PASS
```

---

# Section D — Production Configuration Example

## 11. Environment Variables

```bash
export OPENPILOT_MODELD_BACKEND=rknn

export RKNN_VISION_CORE=0

export RKNN_POLICY_CORE=1

export RK_USE_DMABUF=1

export RK_USE_EGLIMAGE=1
```

---

## 12. Runtime Configuration

Vision:

```text
RKNN Core 0
```

Policy:

```text
RKNN Core 1
```

Fallback:

```text
Tinygrad Available
```

---

## 13. Camera Configuration

```text
Sensor:
IMX415

Format:
NV12

Transport:
DMA-BUF

Preview:
EGLImage
```

---

# Section E — Build Example

## 14. Build Environment

Repository:

```text
sunnypilot-rk3588
```

Branch:

```text
rk3588-production
```

Commit:

```text
abcdef123456
```

---

## 15. Build Command

Example:

```bash
scons -j$(nproc)
```

Expected:

```text
BUILD SUCCESS
```

---

## 16. Artifact Generation

Expected:

```text
vision.rknn

policy.rknn

metadata.json

validation_report.json

performance_report.json

deployment_report.json
```

---

# Section F — Runtime Startup Example

## 17. Start Pipeline

```bash
./launch_openpilot.sh
```

---

## 18. Startup Sequence

Expected:

```text
manager
↓
camerad
↓
VisionIPC
↓
modeld
↓
RKNN
↓
Planner
↓
UI
```

---

## 19. Runtime Verification

Verify:

```text
No crashes

No missing models

No metadata errors

No camera errors
```

---

# Section G — Performance Example

## 20. Camera Timing

Capture:

```text
4 ms
```

VisionIPC:

```text
1 ms
```

OpenCL:

```text
5 ms
```

---

## 21. RKNN Timing

Vision:

```text
10 ms
```

Policy:

```text
3 ms
```

---

## 22. End-to-End Timing

Camera → modelV2

```text
23 ms
```

Status:

```text
PASS
```

---

## 23. UI Timing

Camera → UI

```text
28 ms
```

Status:

```text
PASS
```

---

# Section H — Resource Example

## 24. CPU Usage

Average:

```text
32%
```

Peak:

```text
54%
```

Status:

```text
PASS
```

---

## 25. GPU Usage

Average:

```text
18%
```

Peak:

```text
34%
```

Status:

```text
PASS
```

---

## 26. NPU Usage

Vision Core 0:

```text
72%
```

Policy Core 1:

```text
31%
```

Core 2:

```text
Idle
```

Status:

```text
PASS
```

---

## 27. Memory Usage

Average:

```text
1.8 GB
```

Peak:

```text
2.4 GB
```

Status:

```text
PASS
```

---

# Section I — Thermal Example

## 28. CPU Temperature

Average:

```text
61°C
```

Peak:

```text
72°C
```

---

## 29. GPU Temperature

Average:

```text
58°C
```

Peak:

```text
67°C
```

---

## 30. NPU Temperature

Average:

```text
63°C
```

Peak:

```text
74°C
```

---

## 31. Thermal Status

```text
No throttling
```

Result:

```text
PASS
```

---

# Section J — Stress Example

## 32. Test Duration

```text
4 Hours
```

---

## 33. Runtime Stability

Results:

```text
No crashes

No camera failures

No RKNN failures

No planner failures
```

---

## 34. Memory Stability

Results:

```text
No memory leak

No abnormal growth
```

---

## 35. Stress Result

```text
PASS
```

---

# Section K — Recovery Example

## 36. Camera Restart

Result:

```text
Automatic Recovery
PASS
```

---

## 37. RKNN Restart

Result:

```text
Context Recreated
PASS
```

---

## 38. modeld Restart

Result:

```text
Recovery Successful
PASS
```

---

## 39. Replay Restart

Result:

```text
Replay Continues
PASS
```

---

# Section L — Deployment Certification Example

## 40. Validation Summary

```text
Camera:
PASS

VisionIPC:
PASS

Metadata:
PASS

Vision:
PASS

Policy:
PASS

Planner:
PASS
```

---

## 41. Performance Summary

```text
Latency:
PASS

FPS:
PASS

Memory:
PASS

Thermals:
PASS
```

---

## 42. Operational Summary

```text
Stress:
PASS

Recovery:
PASS

Rollback:
PASS
```

---

# Section M — Rollback Example

## 43. Rollback Package

Exists:

```text
YES
```

---

## 44. Rollback Command

Example:

```bash
git revert <deployment_commit>
```

or

```bash
git checkout known_good_release
```

---

## 45. Rollback Validation

Result:

```text
PASS
```

---

# Section N — Production Approval Example

## 46. Approval Matrix

Camera

```text
PASS
```

VisionIPC

```text
PASS
```

Metadata

```text
PASS
```

Vision

```text
PASS
```

Policy

```text
PASS
```

Planner

```text
PASS
```

Performance

```text
PASS
```

Stress

```text
PASS
```

Recovery

```text
PASS
```

Rollback

```text
PASS
```

---

## 47. Deployment Status

```text
READY FOR PRODUCTION
```

---

# Section O — AI Agent Operating Example

## 48. Deployment Workflow

```text
Repository Discovery
↓
Validation
↓
Performance
↓
Stress
↓
Recovery
↓
Rollback
↓
Certification
↓
Production Deployment
```

---

## 49. Required Deliverables

```text
architecture_inventory.json

camera_inventory.json

runtime_inventory.json

metadata_inventory.json

validation_report.json

performance_report.json

deployment_report.json

rollback_report.json
```

---

## 50. Agent Rules

Always:

* validate before deployment
* benchmark before deployment
* verify rollback
* preserve planner semantics
* preserve metadata semantics

Never:

* deploy without validation
* deploy without rollback
* deploy with failing metrics
* deploy with unknown metadata

---

# Final Production Example

Platform:

```text
Orange Pi 5
```

Camera:

```text
IMX415
```

Runtime:

```text
RKNN
```

Vision Core:

```text
0
```

Policy Core:

```text
1
```

Camera → modelV2:

```text
23 ms
```

Camera → UI:

```text
28 ms
```

Stress:

```text
4 Hours PASS
```

Recovery:

```text
PASS
```

Production Certification:

```text
APPROVED
```

Final Result:

```text
PASS
```


<!-- END examples/deployment_example.md -->

---

## File: `examples/imx415_rkisp_example.md`

<!-- BEGIN examples/imx415_rkisp_example.md -->

# IMX415_RKISP_EXAMPLE.MD (Authoritative Version)

# Engineering Example + Integration Example + Validation Example + Production Example + AI Agent Operating Example

Version: 3.0

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Camera:

* Sony IMX415

Target Pipeline:

IMX415
↓
MIPI CSI-2
↓
RKISP
↓
V4L2
↓
NV12 DMA-BUF
├──────────────┬──────────────┐
│              │              │
▼              ▼              ▼
VisionIPC    EGLImage       loggerd
↓              ↓
OpenCL       Mali GPU
↓              ↓
RKNN         UI
↓
modelV2
↓
Planner

Purpose:

Demonstrate a complete production-grade IMX415 integration.

---

# Section A — Architecture Example

## Example Topology

Physical Hardware:

```text
IMX415 Camera
      │
      ▼
RK3588 CSI Receiver
      │
      ▼
RKISP
      │
      ▼
V4L2 Device
      │
      ▼
DMA-BUF Export
```

---

## Example Runtime Topology

```text
IMX415
↓
RKISP
↓
NV12 DMA-BUF
↓
VisionIPC
↓
modeld
↓
RKNN
↓
Planner
```

---

## Example UI Topology

```text
DMA-BUF
↓
EGLImage
↓
Mali GPU
↓
OpenGL Texture
↓
UI Preview
```

---

# Section B — Hardware Discovery Example

## Detect Camera

Example:

```bash
v4l2-ctl --list-devices
```

Expected:

```text
rkisp_mainpath
rkisp_selfpath
```

---

## Enumerate Formats

```bash
v4l2-ctl -d /dev/video11 --list-formats-ext
```

Expected:

```text
NV12
```

Preferred for production.

---

## Check Sensor

```bash
dmesg | grep imx415
```

Expected:

```text
imx415 detected
streaming enabled
```

---

## Check ISP

```bash
dmesg | grep rkisp
```

Expected:

```text
rkisp initialized
stream started
```

---

# Section C — V4L2 Example

## Open Camera

Example:

```cpp
int fd = open("/dev/video11", O_RDWR);
```

Validate:

```text
fd >= 0
```

---

## Configure Format

Example:

```cpp
fmt.type = V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE;
fmt.fmt.pix_mp.width = 1280;
fmt.fmt.pix_mp.height = 720;
fmt.fmt.pix_mp.pixelformat = V4L2_PIX_FMT_NV12;
```

---

## Start Streaming

Example:

```cpp
VIDIOC_STREAMON
```

Validate:

Frames arriving.

---

# Section D — DMA-BUF Example

## Allocate DMA Buffer

Example:

```cpp
VIDIOC_REQBUFS
```

Buffer Type:

```text
V4L2_MEMORY_DMABUF
```

---

## Export Buffer

Example:

```cpp
VIDIOC_EXPBUF
```

Returns:

```cpp
dmabuf_fd
```

Validate:

```text
fd >= 0
```

---

## Buffer Ownership

```text
RKISP
↓
DMA-BUF
↓
VisionIPC
↓
OpenCL
↓
RKNN
```

No CPU copy.

---

# Section E — NV12 Validation Example

## Frame Information

Example:

```text
Resolution:
1280×720

Format:
NV12

Stride:
1280

Size:
1382400 bytes
```

---

## Validate Layout

Y Plane:

```text
1280×720
```

UV Plane:

```text
1280×360
```

---

## Detect Padding

Example:

```cpp
stride != width
```

Record actual layout.

Never assume.

---

# Section F — VisionIPC Example

## Create Stream

Example:

```cpp
VisionIpcServer server;
```

---

## Publish Frame

Example:

```cpp
server.send(buf);
```

---

## Receive Frame

Example:

```cpp
VisionIpcClient client;
client.recv();
```

---

## Validation

Check:

```text
timestamps
frame ordering
drops
```

---

# Section G — EGLImage Example

## Import DMA-BUF

Example:

```cpp
eglCreateImageKHR(...)
```

Source:

```text
DMA-BUF FD
```

---

## Create Texture

Example:

```cpp
glEGLImageTargetTexture2DOES(...)
```

---

## Display Preview

Expected:

```text
Live camera preview
```

without RGB conversion.

---

# Section H — OpenCL Example

## loadyuv.cl

Input:

```text
NV12
```

Output:

```text
YUV tensor
```

---

## transform.cl

Input:

```text
camera tensor
```

Output:

```text
driving model tensor
```

---

## Validation

Measure:

```text
Execution Time
Tensor Statistics
Tensor Shape
```

---

# Section I — modeld Example

## Frame Flow

```text
VisionIPC
↓
DrivingModelFrame.prepare()
↓
Tensor
↓
RKNN
```

---

## Validation

Check:

```text
Shape
Layout
Dtype
```

---

# Section J — RKNN Example

## Load Model

Example:

```cpp
rknn_init(...)
```

Expected:

```text
Success
```

---

## Vision Assignment

```cpp
RKNN_NPU_CORE_0
```

---

## Policy Assignment

```cpp
RKNN_NPU_CORE_1
```

---

## Inference

Example:

```cpp
rknn_run(...)
```

Validate:

```text
Output count
Output shape
Latency
```

---

# Section K — Metadata Example

## Read Metadata

Example:

```json
{
  "inputs": [...],
  "outputs": [...]
}
```

---

## Validate Shapes

Example:

```text
1×12×128×256
```

or

```text
1×128×256×12
```

Never assume.

---

## Validate Slices

Example:

```text
path
lane
road edge
lead vehicle
```

---

# Section L — Validation Example

## Camera Validation

Generate:

```text
camera_validation.json
```

---

## VisionIPC Validation

Generate:

```text
visionipc_validation.json
```

---

## Metadata Validation

Generate:

```text
metadata_validation.json
```

---

## RKNN Validation

Generate:

```text
vision_validation.json
policy_validation.json
```

---

# Section M — Performance Example

## Baseline

Example:

```text
Camera Capture:
4.0 ms

OpenCL:
5.0 ms

Vision:
10.0 ms

Policy:
3.0 ms

Publish:
1.0 ms
```

---

## Total

```text
Camera → modelV2

≈ 23 ms
```

---

## UI

```text
Camera → UI

≈ 28 ms
```

---

## Production Targets

```text
Camera → modelV2
< 30 ms

Preferred:
< 25 ms
```

---

# Section N — Stress Example

## Duration

```text
4 Hours
```

---

## Validation

No Crashes

[ ]

No Frame Drops

[ ]

No RKNN Failures

[ ]

No Memory Leaks

[ ]

No Thermal Throttling

[ ]

---

# Section O — Recovery Example

## Camera Restart

Expected:

```text
Automatic Recovery
```

---

## RKNN Restart

Expected:

```text
Context Recreated
Inference Resumes
```

---

## Replay Restart

Expected:

```text
Replay Continues Normally
```

---

# Section P — Production Example

## Required Artifacts

```text
camera_validation.json
visionipc_validation.json
metadata_validation.json
vision_validation.json
policy_validation.json
latency_report.json
deployment_report.json
```

---

## Production Checklist

Camera PASS

[ ]

VisionIPC PASS

[ ]

Metadata PASS

[ ]

Vision PASS

[ ]

Policy PASS

[ ]

Latency PASS

[ ]

Stress PASS

[ ]

Recovery PASS

[ ]

---

## Production Result

```text
READY FOR PRODUCTION
```

Only after all validation passes.

---

# Section Q — AI Agent Operating Example

## Discovery Workflow

```text
Discover Camera
↓
Discover VisionIPC
↓
Discover Metadata
↓
Validate Tensor
↓
Validate RKNN
↓
Validate Planner
↓
Generate Reports
↓
Deploy
```

---

## Example Deliverables

```text
camera_inventory.json
runtime_inventory.json
metadata_inventory.json

camera_validation.json
vision_validation.json
policy_validation.json

latency_report.json
deployment_report.json
```

---

## Example Certification

Hardware:

Orange Pi 5

Camera:

IMX415

Runtime:

RKNN

Vision Core:

0

Policy Core:

1

Camera → modelV2:

23 ms

Camera → UI:

28 ms

Result:

PASS

Production Ready:

YES


<!-- END examples/imx415_rkisp_example.md -->

---

## File: `examples/modeld_patch_example.md`

<!-- BEGIN examples/modeld_patch_example.md -->

# MODELD_PATCH_EXAMPLE.MD (Authoritative Version)

# Engineering Example + Patch Example + Validation Example + Production Example + AI Agent Operating Example

Version: 3.0

Target Platform:

* OpenPilot
* Sunnypilot
* FrogPilot
* OPKR

Target Hardware:

* RK3588
* Orange Pi 5

Target Runtime:

* Tinygrad
* RKNN

Purpose:

Demonstrate a complete production-quality modeld migration from Tinygrad inference to RKNN inference while preserving:

* VisionIPC
* OpenCL preprocessing
* metadata semantics
* planner interface
* modelV2 schema

---

# Section A — Original Architecture

## 1. Baseline OpenPilot modeld

Pipeline:

```text
IMX415
↓
RKISP
↓
VisionIPC
↓
loadyuv.cl
↓
transform.cl
↓
Tensor
↓
Tinygrad Vision
↓
Tinygrad Policy
↓
modelV2
↓
Planner
```

---

## 2. Baseline Responsibilities

modeld owns:

* frame acquisition
* preprocessing
* tensor generation
* inference
* metadata parsing
* message publication

Planner owns:

* trajectory generation

Controls own:

* vehicle commands

---

## 3. Migration Goal

Replace:

```text
Tinygrad inference
```

with:

```text
RKNN inference
```

while keeping:

```text
VisionIPC
OpenCL
Tensor generation
Metadata parser
Planner interface
```

unchanged.

---

# Section B — Discovery Example

## 4. Repository Discovery

AI agent discovers:

```text
selfdrive/modeld/modeld.py

selfdrive/modeld/
models/
metadata/
transforms/

msgq/
cereal/
```

---

## 5. Runtime Discovery

Detect:

```python
USE_RKNN = os.getenv(
    "OPENPILOT_MODELD_BACKEND",
    "auto"
)
```

---

## 6. Metadata Discovery

Locate:

```text
driving_vision_metadata.json
driving_policy_metadata.json
```

Generate:

```text
metadata_inventory.json
```

---

# Section C — Backend Selection Patch

## 7. Original

Example:

```python
vision_model = TinygradVisionModel(...)
policy_model = TinygradPolicyModel(...)
```

---

## 8. New Design

Introduce:

```python
ModelRunner
```

abstraction.

---

## 9. Patch Example

```diff
- vision_model = TinygradVisionModel(...)
- policy_model = TinygradPolicyModel(...)

+ backend = select_backend()
+
+ if backend == "rknn":
+   vision_model = RKNNVisionRunner(...)
+   policy_model = RKNNPolicyRunner(...)
+ else:
+   vision_model = TinygradVisionModel(...)
+   policy_model = TinygradPolicyModel(...)
```

---

## 10. Validation

Verify:

```text
Tinygrad path still works
RKNN path loads
```

---

# Section D — RKNN Runner Integration

## 11. Add Runner

New file:

```text
selfdrive/modeld/runners/rknn_runner.py
```

---

## 12. Vision Core Assignment

```python
vision_runner = RKNNRunner(
    model_path=VISION_MODEL,
    core_id=0
)
```

---

## 13. Policy Core Assignment

```python
policy_runner = RKNNRunner(
    model_path=POLICY_MODEL,
    core_id=1
)
```

---

## 14. Production Rule

Never place both models on same NPU core.

Preferred:

```text
Vision → Core 0
Policy → Core 1
```

---

# Section E — Tensor Preservation Example

## 15. Original Tensor Path

```text
NV12
↓
loadyuv.cl
↓
transform.cl
↓
Tensor
```

---

## 16. Patch Rule

Do not modify:

```text
loadyuv.cl
transform.cl
warp generation
```

---

## 17. Validation

Verify:

```python
tensor.shape
tensor.dtype
tensor.mean()
tensor.std()
```

Before and after patch.

---

# Section F — NHWC Migration Example

## 18. Tinygrad Format

Example:

```text
NCHW

1×12×128×256
```

---

## 19. RKNN Format

Example:

```text
NHWC

1×128×256×12
```

---

## 20. Conversion Patch

```python
vision_tensor = np.transpose(
    vision_tensor,
    (0,2,3,1)
)
```

---

## 21. Validation

Verify:

```text
Shape
Layout
Statistics
```

Match reference.

---

# Section G — Inference Patch Example

## 22. Original

```python
vision_output = vision_model.run(
    vision_tensor
)
```

---

## 23. RKNN

```python
vision_output = vision_runner.infer({
    "img": vision_tensor
})
```

---

## 24. Policy

```python
policy_output = policy_runner.infer({
    "features_buffer": features,
    "desire": desire
})
```

---

## 25. Validation

Verify:

```text
Output count
Output shape
Output dtype
```

---

# Section H — Metadata Patch Example

## 26. Original

Hardcoded indices:

```python
path = outputs[0]
lane = outputs[1]
```

---

## 27. Correct Patch

```python
path = metadata.get_output(
    outputs,
    "path"
)

lane = metadata.get_output(
    outputs,
    "lane"
)
```

---

## 28. Production Rule

Never hardcode output indices.

---

# Section I — modelV2 Preservation Example

## 29. Original

```python
msg.modelV2.path = path
msg.modelV2.laneLines = lane_lines
```

---

## 30. Patch Rule

No schema changes.

No message changes.

No planner changes.

---

## 31. Validation

Verify:

```text
modelV2 schema identical
```

---

# Section J — Error Handling Patch

## 32. Runtime Failure

```python
try:
    outputs = runner.infer(...)
except Exception:
    ...
```

---

## 33. Recovery

Allowed:

```text
Reload RKNN model
Restart RKNN runtime
Fallback Tinygrad
```

---

## 34. Forbidden

Never:

```text
Publish invalid outputs
```

---

# Section K — Validation Example

## 35. Tensor Validation

Generate:

```text
tensor_validation.json
```

---

## 36. Vision Validation

Compare:

```text
Tinygrad
RKNN
```

Metrics:

```text
Correlation
Cosine Similarity
MAE
```

---

## 37. Acceptance

```text
Correlation > 0.995

Preferred > 0.999
```

---

## 38. Policy Validation

Generate:

```text
policy_validation.json
```

---

## 39. Multi-Frame Validation

Minimum:

```text
100 frames
```

Preferred:

```text
1000 frames
```

---

# Section L — Performance Example

## 40. Baseline

Tinygrad:

```text
Vision:
50–150 ms

Policy:
20–40 ms
```

---

## 41. RKNN

Vision:

```text
8–12 ms
```

Policy:

```text
2–5 ms
```

---

## 42. Pipeline

Camera → modelV2

```text
18–30 ms
```

With DMA-BUF:

```text
15–27 ms
```

---

# Section M — Patch Report Example

## 43. Generated Report

```text
Patch:
RKNN modeld integration

Files Modified:
modeld.py

Files Added:
rknn_runner.py

Planner Modified:
NO

Schema Modified:
NO

Runtime:
RKNN

Status:
PASS
```

---

# Section N — Deployment Example

## 44. Production Configuration

Environment:

```bash
OPENPILOT_MODELD_BACKEND=rknn

RKNN_VISION_CORE=0

RKNN_POLICY_CORE=1

RK_USE_DMABUF=1

RK_USE_EGLIMAGE=1
```

---

## 45. Validation Artifacts

Required:

```text
tensor_validation.json

vision_validation.json

policy_validation.json

latency_report.json

deployment_report.json
```

---

## 46. Production Checklist

Vision PASS

[ ]

Policy PASS

[ ]

Metadata PASS

[ ]

Planner PASS

[ ]

Replay PASS

[ ]

Performance PASS

[ ]

Recovery PASS

[ ]

---

# Section O — AI Agent Operating Example

## 47. Discovery Workflow

```text
Discover modeld
↓
Discover Metadata
↓
Discover Runtime
↓
Generate Patch
↓
Generate Validation
↓
Generate Performance Report
↓
Deploy
```

---

## 48. Patch Workflow

```text
Tinygrad
↓
RKNN Runner
↓
Validation
↓
Production
```

---

## 49. Agent Rules

Always:

* preserve OpenCL
* preserve metadata
* preserve planner interface
* preserve modelV2

Never:

* modify planner semantics
* modify controls semantics
* hardcode tensor indices
* remove Tinygrad fallback

---

# Final Example Result

Platform:

Orange Pi 5

Camera:

IMX415

Runtime:

RKNN

Vision Core:

0

Policy Core:

1

Camera → modelV2:

22 ms

Camera → UI:

28 ms

Planner Compatibility:

PASS

Replay Compatibility:

PASS

Production Ready:

YES

Result:

PASS


<!-- END examples/modeld_patch_example.md -->

---

## File: `examples/rknn_runner_example.md`

<!-- BEGIN examples/rknn_runner_example.md -->

# RKNN_RUNNER_EXAMPLE.MD (Authoritative Version)

# Engineering Example + Runtime Example + Validation Example + Production Example + AI Agent Operating Example

Version: 3.0

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Runtime:

* RKNNLite
* RKNN Toolkit Lite2

Target Models:

* Vision Model
* Policy Model

Target Pipeline:

IMX415
↓
RKISP
↓
NV12 DMA-BUF
↓
VisionIPC
↓
loadyuv.cl + transform.cl
↓
model tensor
↓
RKNN Vision Core 0
↓
RKNN Policy Core 1
↓
modelV2/msgq
↓
Planner

---

# Section A — Objective

## 1. Purpose

This document provides an example RKNNRunner design for OpenPilot-derived forks.

The example demonstrates:

* safe RKNN loading
* runtime discovery
* metadata validation
* input validation
* output validation
* NPU core binding
* Tinygrad fallback compatibility
* production error handling
* AI-agent patch guidance

---

## 2. Design Rule

modeld must not call RKNN directly.

Correct:

```text
modeld
↓
ModelRunner
↓
RKNNRunner
↓
RKNNLite
```

Incorrect:

```text
modeld
↓
RKNNLite directly
```

---

# Section B — Runtime Architecture

## 3. Runner Interface

Recommended interface:

```python
class ModelRunner:
    def initialize(self) -> None:
        raise NotImplementedError

    def validate(self) -> None:
        raise NotImplementedError

    def infer(self, inputs: dict[str, object]) -> dict[str, object]:
        raise NotImplementedError

    def shutdown(self) -> None:
        raise NotImplementedError
```

---

## 4. RKNNRunner Lifecycle

Lifecycle:

```text
Construct
↓
Discover Runtime
↓
Load Model
↓
Initialize Runtime
↓
Validate Metadata
↓
Infer
↓
Shutdown
```

---

## 5. Runtime Ownership

RKNNRunner owns:

* RKNNLite object
* model path
* NPU core selection
* runtime initialization
* input validation
* output validation
* inference timing

RKNNRunner does not own:

* camera frames
* VisionIPC
* OpenCL preprocessing
* metadata semantics
* planner messages

---

# Section C — Example RKNNRunner

## 6. Python Example

```python
from __future__ import annotations

import os
import time
import json
import hashlib
from pathlib import Path
from typing import Any

import numpy as np


class RKNNRunnerError(RuntimeError):
    pass


class RKNNRunner:
    def __init__(
        self,
        model_path: str | Path,
        model_name: str,
        core_id: int,
        expected_inputs: dict[str, tuple[int, ...]] | None = None,
        expected_outputs: dict[str, tuple[int, ...]] | None = None,
        nhwc_inputs: set[str] | None = None,
    ) -> None:
        self.model_path = Path(model_path)
        self.model_name = model_name
        self.core_id = core_id
        self.expected_inputs = expected_inputs or {}
        self.expected_outputs = expected_outputs or {}
        self.nhwc_inputs = nhwc_inputs or set()
        self.rknn = None
        self.initialized = False
        self.last_latency_ms: float | None = None

    def initialize(self) -> None:
        self._validate_model_file()
        RKNNLite = self._import_runtime()
        self.rknn = RKNNLite()

        ret = self.rknn.load_rknn(str(self.model_path))
        if ret != 0:
            raise RKNNRunnerError(f"{self.model_name}: failed to load RKNN model: {ret}")

        core_mask = self._core_mask(RKNNLite, self.core_id)
        ret = self.rknn.init_runtime(core_mask=core_mask)
        if ret != 0:
            raise RKNNRunnerError(f"{self.model_name}: failed to init runtime: {ret}")

        self.initialized = True

    def validate(self) -> None:
        if not self.initialized:
            raise RKNNRunnerError(f"{self.model_name}: runtime not initialized")

        self._write_runtime_report()

    def infer(self, inputs: dict[str, np.ndarray]) -> list[np.ndarray]:
        if not self.initialized or self.rknn is None:
            raise RKNNRunnerError(f"{self.model_name}: infer called before initialize")

        ordered_inputs = self._prepare_inputs(inputs)

        start = time.monotonic()
        outputs = self.rknn.inference(inputs=ordered_inputs)
        end = time.monotonic()

        self.last_latency_ms = (end - start) * 1000.0

        if outputs is None:
            raise RKNNRunnerError(f"{self.model_name}: RKNN inference returned None")

        validated = self._validate_outputs(outputs)
        return validated

    def shutdown(self) -> None:
        if self.rknn is not None:
            self.rknn.release()
        self.rknn = None
        self.initialized = False

    def _validate_model_file(self) -> None:
        if not self.model_path.exists():
            raise RKNNRunnerError(f"{self.model_name}: missing model {self.model_path}")

        if not self.model_path.is_file():
            raise RKNNRunnerError(f"{self.model_name}: not a file {self.model_path}")

        if self.model_path.stat().st_size <= 0:
            raise RKNNRunnerError(f"{self.model_name}: empty model {self.model_path}")

    def _import_runtime(self) -> Any:
        try:
            from rknnlite.api import RKNNLite
        except Exception as e:
            raise RKNNRunnerError(f"{self.model_name}: cannot import RKNNLite: {e}") from e
        return RKNNLite

    def _core_mask(self, RKNNLite: Any, core_id: int) -> int:
        if core_id == 0:
            return RKNNLite.NPU_CORE_0
        if core_id == 1:
            return RKNNLite.NPU_CORE_1
        if core_id == 2:
            return RKNNLite.NPU_CORE_2
        raise RKNNRunnerError(f"{self.model_name}: invalid NPU core {core_id}")

    def _prepare_inputs(self, inputs: dict[str, np.ndarray]) -> list[np.ndarray]:
        ordered: list[np.ndarray] = []

        for name, expected_shape in self.expected_inputs.items():
            if name not in inputs:
                raise RKNNRunnerError(f"{self.model_name}: missing input {name}")

            arr = inputs[name]

            if not isinstance(arr, np.ndarray):
                raise RKNNRunnerError(f"{self.model_name}: input {name} is not ndarray")

            if tuple(arr.shape) != tuple(expected_shape):
                raise RKNNRunnerError(
                    f"{self.model_name}: input {name} shape mismatch: "
                    f"got {arr.shape}, expected {expected_shape}"
                )

            if name in self.nhwc_inputs:
                arr = self._nchw_to_nhwc(arr, name)

            ordered.append(np.ascontiguousarray(arr))

        return ordered

    def _nchw_to_nhwc(self, arr: np.ndarray, name: str) -> np.ndarray:
        if arr.ndim != 4:
            raise RKNNRunnerError(f"{self.model_name}: cannot convert {name}, rank != 4")

        return np.transpose(arr, (0, 2, 3, 1))

    def _validate_outputs(self, outputs: list[np.ndarray]) -> list[np.ndarray]:
        if not isinstance(outputs, list):
            raise RKNNRunnerError(f"{self.model_name}: outputs not list")

        if self.expected_outputs and len(outputs) != len(self.expected_outputs):
            raise RKNNRunnerError(
                f"{self.model_name}: output count mismatch: "
                f"got {len(outputs)}, expected {len(self.expected_outputs)}"
            )

        for i, output in enumerate(outputs):
            if not isinstance(output, np.ndarray):
                raise RKNNRunnerError(f"{self.model_name}: output {i} is not ndarray")

            if not np.all(np.isfinite(output)):
                raise RKNNRunnerError(f"{self.model_name}: output {i} contains non-finite values")

        return outputs

    def _write_runtime_report(self) -> None:
        report = {
            "model_name": self.model_name,
            "model_path": str(self.model_path),
            "sha256": self._sha256(self.model_path),
            "core_id": self.core_id,
            "initialized": self.initialized,
        }

        out = Path("/tmp") / f"{self.model_name}_rknn_runtime_report.json"
        out.write_text(json.dumps(report, indent=2))

    def _sha256(self, path: Path) -> str:
        h = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        return h.hexdigest()
```

---

# Section D — Vision Runner Example

## 7. Vision Model Setup

```python
vision_runner = RKNNRunner(
    model_path="selfdrive/modeld/models/driving_vision.rknn",
    model_name="driving_vision",
    core_id=0,
    expected_inputs={
        "img": (1, 12, 128, 256),
        "big_img": (1, 12, 128, 256),
    },
    nhwc_inputs={"img", "big_img"},
)
```

---

## 8. Vision Initialization

```python
vision_runner.initialize()
vision_runner.validate()
```

---

## 9. Vision Inference

```python
vision_outputs = vision_runner.infer({
    "img": img_tensor,
    "big_img": big_img_tensor,
})
```

---

## 10. Vision Rule

Vision model must run on:

```text
NPU Core 0
```

---

# Section E — Policy Runner Example

## 11. Policy Model Setup

```python
policy_runner = RKNNRunner(
    model_path="selfdrive/modeld/models/driving_policy.rknn",
    model_name="driving_policy",
    core_id=1,
    expected_inputs={
        "features_buffer": (1, 512),
        "desire": (1, 8),
        "traffic_convention": (1, 2),
    },
)
```

---

## 12. Policy Initialization

```python
policy_runner.initialize()
policy_runner.validate()
```

---

## 13. Policy Inference

```python
policy_outputs = policy_runner.infer({
    "features_buffer": features_buffer,
    "desire": desire,
    "traffic_convention": traffic_convention,
})
```

---

## 14. Policy Rule

Policy model must run on:

```text
NPU Core 1
```

---

# Section F — Backend Selection Example

## 15. Environment Variable

```bash
OPENPILOT_MODELD_BACKEND=rknn
```

Fallback:

```bash
OPENPILOT_MODELD_BACKEND=tinygrad
```

Auto:

```bash
OPENPILOT_MODELD_BACKEND=auto
```

---

## 16. Backend Selection Logic

```python
def select_backend() -> str:
    backend = os.environ.get("OPENPILOT_MODELD_BACKEND", "auto")

    if backend in ("rknn", "tinygrad"):
        return backend

    vision = Path("selfdrive/modeld/models/driving_vision.rknn")
    policy = Path("selfdrive/modeld/models/driving_policy.rknn")

    if vision.exists() and policy.exists():
        return "rknn"

    return "tinygrad"
```

---

# Section G — Integration Example

## 17. modeld Integration Sketch

```python
backend = select_backend()

if backend == "rknn":
    vision_runner.initialize()
    policy_runner.initialize()

    vision_outputs = vision_runner.infer(vision_inputs)
    policy_outputs = policy_runner.infer(policy_inputs)
else:
    vision_outputs = tinygrad_vision_runner.infer(vision_inputs)
    policy_outputs = tinygrad_policy_runner.infer(policy_inputs)
```

---

## 18. Integration Rule

Only replace inference execution.

Do not replace:

* VisionIPC
* loadyuv.cl
* transform.cl
* warp generation
* metadata parser
* planner interface

---

# Section H — Validation Example

## 19. Runtime Validation

Generate:

```text
driving_vision_rknn_runtime_report.json
driving_policy_rknn_runtime_report.json
```

---

## 20. Output Comparison

Compare:

```text
Tinygrad output
RKNN output
```

Metrics:

```text
MAE
Relative MAE
Correlation
Cosine Similarity
```

Acceptance:

```text
Correlation > 0.995
Preferred > 0.999
```

---

## 21. Multi-Frame Validation

Minimum:

```text
100 frames
```

Preferred:

```text
1000 frames
```

---

# Section I — Performance Example

## 22. Expected Latency

Vision RKNN:

```text
8–12 ms
```

Policy RKNN:

```text
2–5 ms
```

Combined:

```text
10–17 ms
```

---

## 23. Pipeline Target

Camera → modelV2:

```text
18–30 ms
```

With DMA-BUF:

```text
15–27 ms
```

---

# Section J — Error Handling Example

## 24. Fail-Fast Policy

If RKNN output is invalid:

```text
Do not publish invalid modelV2.
```

Instead:

```text
Log error
Generate report
Fallback or restart runner
```

---

## 25. Recovery Policy

Allowed:

```text
Reload model
Reinitialize runtime
Restart RKNNRunner
Fallback to Tinygrad
```

Not allowed:

```text
Silent invalid output
```

---

# Section K — Production Checklist

Runtime loads

[ ]

Vision core 0

[ ]

Policy core 1

[ ]

Input shapes validated

[ ]

NHWC conversion validated

[ ]

Output shapes validated

[ ]

Tinygrad comparison passed

[ ]

Multi-frame validation passed

[ ]

Latency target passed

[ ]

Recovery tested

[ ]

---

# Section L — AI Agent Notes

## 26. Agent Rules

AI agent must:

1. Discover metadata first
2. Discover model input shapes
3. Discover model output shapes
4. Detect NCHW/NHWC requirement
5. Validate RKNN outputs against Tinygrad
6. Preserve Tinygrad fallback
7. Avoid planner/control changes

---

## 27. Agent Must Not

AI agent must not:

* hardcode output indices
* assume tensor layout
* remove fallback backend
* modify planner semantics
* publish invalid outputs
* skip multi-frame validation

---

# Final Example Result

Expected production configuration:

```text
Vision:
RKNN Core 0

Policy:
RKNN Core 1

Camera → modelV2:
18–30 ms

With DMA-BUF:
15–27 ms

Result:
PASS
```


<!-- END examples/rknn_runner_example.md -->

---

## File: `references/imx415.md`

<!-- BEGIN references/imx415.md -->

# IMX415.MD (Authoritative Version)

# Engineering Specification + Validation Specification + AI Agent Operating Manual

Version: 3.0

Target Sensor:

* Sony IMX415

Target Platform:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Runtime:

* RKISP
* V4L2
* VisionIPC
* OpenCL
* RKNN
* DMA-BUF
* EGLImage

Target Use Case:

OpenPilot Perception Stack

---

# Section A — Engineering Specification

## 1. Objective

This document defines:

* IMX415 architecture
* MIPI CSI integration
* RKISP integration
* V4L2 integration
* camera calibration
* camera intrinsics
* warp generation
* DMA-BUF camera transport
* OpenPilot integration

Goal:

Production-grade IMX415 integration for OpenPilot on RK3588.

---

## 2. IMX415 Overview

Sensor:

Sony IMX415

Type:

CMOS Image Sensor

Resolution:

3840 × 2160

Aspect Ratio:

16:9

Output:

MIPI CSI-2

---

## 3. Why IMX415

Advantages:

High Resolution

Good Dynamic Range

Low Noise

Excellent Daytime Performance

Stable RKISP Support

Good Automotive Suitability

---

## 4. OpenPilot Camera Philosophy

OpenPilot does not consume images directly.

Pipeline:

Camera
↓
NV12
↓
Preprocessing
↓
Tensor
↓
Model

Camera correctness is critical.

---

## 5. Production Pipeline

IMX415
↓
MIPI CSI-2
↓
RK3588 CSI Receiver
↓
RKISP
↓
V4L2
↓
NV12 DMA-BUF
├──────────────┬───────────────┐
│              │               │
▼              ▼               ▼
VisionIPC    EGLImage       loggerd
↓              ↓
OpenCL       Mali GPU
↓              ↓
RKNN         UI
↓
modelV2
↓
Planner

---

## 6. Sensor Architecture

Components:

Pixel Array

Readout Logic

MIPI Transmitter

Exposure Engine

Gain Control

Timing Controller

---

## 7. Pixel Characteristics

Native Sensor:

3840×2160

Recommended OpenPilot Runtime:

1280×720

or

1920×1080

---

## 8. Frame Rate Targets

Supported:

30 FPS

60 FPS

OpenPilot Recommendation:

20–30 FPS

Stable and predictable.

---

## 9. MIPI CSI Architecture

IMX415
↓
MIPI CSI-2
↓
RK3588 CSI

Validate:

Lane Count

Clock Stability

Packet Integrity

---

## 10. MIPI Lane Configuration

Typical:

2-Lane

or

4-Lane

Preferred:

4-Lane

for maximum stability.

---

## 11. MIPI Validation

Validate:

Signal Integrity

Frame Stability

No Packet Loss

No Link Resets

Generate:

mipi_validation.json

---

## 12. RKISP Architecture

RKISP performs:

Exposure

Gain

White Balance

Demosaic

Noise Reduction

Color Processing

NV12 Output

---

## 13. RKISP Rule

RKISP output is authoritative.

Avoid:

RAW
↓
Custom Processing

unless absolutely necessary.

---

## 14. V4L2 Integration

RKISP
↓
V4L2 Device
↓
Userspace

Device numbering must never be hardcoded.

---

## 15. Camera Discovery

Discover:

Resolution

FPS

Format

Buffers

Controls

Generate:

camera_inventory.json

---

## 16. Supported Formats

Preferred:

NV12

Allowed for Debug:

RGB

BGR

MJPEG

Production:

NV12 Only

---

## 17. Forbidden Production Path

Avoid:

IMX415
↓
OpenCV BGR
↓
BGR→NV12
↓
numpy copies
↓
RKNN

Reason:

High CPU load

Higher latency

---

## 18. Preferred Production Path

IMX415
↓
RKISP
↓
V4L2
↓
NV12
↓
VisionIPC
↓
OpenCL
↓
RKNN

---

## 19. DMA-BUF Production Path

IMX415
↓
RKISP
↓
DMA-BUF
↓
VisionIPC
↓
OpenCL
↓
RKNN

Expected gain:

1–4 ms

---

## 20. GPU Preview Path

IMX415
↓
RKISP
↓
DMA-BUF
↓
EGLImage
↓
Mali GPU
↓
UI Preview

Expected UI gain:

3–8 ms

---

## 21. NV12 Architecture

Y Plane

UV Plane

Total:

Width × Height × 1.5

Example:

1280×720

1,382,400 bytes

---

## 22. Tight NV12

Stride = Width

Height = Visible Height

Size = Width × Height × 1.5

---

## 23. Padded NV12

Stride > Width

Aligned Height > Visible Height

Must be detected dynamically.

---

## 24. Camera Intrinsics

Required:

Width

Height

Focal Length

Principal Point

Distortion

Generate:

intrinsics.json

---

## 25. Intrinsics Ownership

Intrinsics affect:

Warp

Calibration

Overlay

Planner Perception

Incorrect intrinsics create incorrect overlays.

---

## 26. Focal Length

Production deployments must record:

Actual Focal Length

Not estimated values.

Generate:

focal_validation.json

---

## 27. Distortion Model

Validate:

Radial Distortion

Tangential Distortion

Lens Characteristics

Generate:

distortion_validation.json

---

## 28. Camera Extrinsics

Required:

Pitch

Yaw

Roll

Mount Position

Generate:

extrinsics.json

---

## 29. Warp Generation

Intrinsics
↓
Extrinsics
↓
Warp Matrix

Warp is consumed by modeld.

---

## 30. Overlay Accuracy

Overlay correctness depends on:

Intrinsics

Extrinsics

Warp

Calibration

All must be validated.

---

## 31. Camera Timing

Capture
↓
Publish
↓
Receive
↓
Tensor

All stages must be timestamped.

---

## 32. Replay Compatibility

Replay must preserve:

Frames

Ordering

Metadata

Timestamps

---

## 33. Multi-Camera Compatibility

Future Support:

Road Camera

Wide Camera

Driver Camera

Start with Road Camera.

---

## 34. Logger Compatibility

loggerd must never block:

Camera

VisionIPC

Modeld

---

## 35. Expected Performance

Baseline:

18–30 ms

Camera → modelV2

DMA-BUF:

15–27 ms

Camera → modelV2

DMA-BUF + EGL:

20–35 ms

Camera → visible UI

---

# Section B — Validation Specification

## 36. Discovery Validation

Discover:

Sensor

Resolution

FPS

Format

Generate:

camera_inventory.json

---

## 37. Sensor Validation

Validate:

Detected

Streaming

Stable

No Errors

Generate:

sensor_validation.json

---

## 38. MIPI Validation

Validate:

Lane Count

Clock Stability

Packet Integrity

Generate:

mipi_validation.json

---

## 39. RKISP Validation

Validate:

ISP Running

Frames Generated

No ISP Errors

Generate:

isp_validation.json

---

## 40. V4L2 Validation

Validate:

Device Exists

Format Correct

Buffers Correct

Generate:

v4l2_validation.json

---

## 41. NV12 Validation

Validate:

Width

Height

Stride

Offsets

Buffer Size

Generate:

nv12_validation.json

---

## 42. DMA-BUF Validation

Validate:

FD Valid

Import Success

Lifetime Correct

No Corruption

Generate:

dmabuf_validation.json

---

## 43. EGL Validation

Validate:

Import

Texture

Preview

Generate:

egl_validation.json

---

## 44. Intrinsics Validation

Validate:

Focal Length

Principal Point

Resolution

Generate:

intrinsics_validation.json

---

## 45. Extrinsics Validation

Validate:

Pitch

Yaw

Roll

Mount Position

Generate:

extrinsics_validation.json

---

## 46. Warp Validation

Validate:

Transform Matrix

Scale

Alignment

Generate:

warp_validation.json

---

## 47. Overlay Validation

Validate:

Path

Lane

Road Edge

Lead Vehicle

No clipping.

---

## 48. Replay Validation

Replay Route

Compare Results

Generate:

replay_validation.json

---

## 49. Timing Validation

Measure:

Capture

Publish

Receive

Display

Generate:

camera_timing.json

---

## 50. Stress Validation

Minimum:

1 Hour

Preferred:

4 Hours

Monitor:

Latency

Memory

Temperature

FPS

---

## 51. Recovery Validation

Validate:

Camera Restart

ISP Restart

DMA-BUF Reconnect

Recovery Success

---

## 52. Acceptance Criteria

Sensor PASS

MIPI PASS

RKISP PASS

V4L2 PASS

NV12 PASS

Intrinsics PASS

Warp PASS

Replay PASS

Recovery PASS

---

# Section C — AI Agent Operating Manual

## 53. Discovery Workflow

Discover:

Sensor

MIPI

RKISP

V4L2

Formats

DMA-BUF

Intrinsics

Extrinsics

Warp

Generate:

imx415_analysis.json

---

## 54. Bring-Up Workflow

Sensor
↓
MIPI
↓
RKISP
↓
V4L2
↓
NV12
↓
VisionIPC
↓
Validation
↓
DMA-BUF
↓
Validation
↓
Production

---

## 55. Fork Adaptation Rules

Never assume:

Device Names

Resolution

FPS

Intrinsics

Warp Files

Discover dynamically.

---

## 56. Allowed Modifications

Sensor Integration

RKISP Configuration

DMA-BUF Export

Validation Hooks

Performance Tooling

---

## 57. Avoid Modifications

Planner Logic

Controls Logic

Message Semantics

Tensor Semantics

Unless required.

---

## 58. Reporting Requirements

Generate:

camera_inventory.json

sensor_validation.json

mipi_validation.json

isp_validation.json

v4l2_validation.json

nv12_validation.json

intrinsics_validation.json

warp_validation.json

---

## 59. Troubleshooting

No Frames

MIPI Failure

ISP Failure

Green Image

Purple Image

Wrong Overlay

Wrong Warp

Wrong Intrinsics

DMA-BUF Failure

Document root cause and fix.

---

## 60. Production Modes

Mode 1

Baseline

IMX415
↓
RKISP
↓
VisionIPC

Mode 2

DMA-BUF

IMX415
↓
RKISP
↓
DMA-BUF
↓
VisionIPC

Mode 3

DMA-BUF + EGLImage

IMX415
↓
RKISP
↓
DMA-BUF
├→ VisionIPC
└→ EGLImage

Recommended:

Mode 3

---

## 61. Production Readiness

Required:

Sensor PASS

MIPI PASS

RKISP PASS

NV12 PASS

DMA-BUF PASS

Warp PASS

Replay PASS

Recovery PASS

---

## 62. Final Checklist

IMX415
[ ]

MIPI CSI
[ ]

RKISP
[ ]

V4L2
[ ]

NV12
[ ]

DMA-BUF
[ ]

EGLImage
[ ]

Intrinsics
[ ]

Extrinsics
[ ]

Warp
[ ]

Replay
[ ]

Recovery
[ ]

Result:

PASS / FAIL


<!-- END references/imx415.md -->

---

## File: `references/model_metadata.md`

<!-- BEGIN references/model_metadata.md -->

# MODEL_METADATA.MD (Authoritative Version)

# Engineering Specification + Validation Specification + AI Agent Operating Manual

Version: 3.0

Target Runtime:

* Tinygrad
* ONNX Runtime
* RKNN
* OpenPilot Modeld

Target Models:

* Driving Vision Model
* Driving Policy Model
* Driver Monitoring Models
* Future OpenPilot Models

Target Platform:

* RK3588
* Orange Pi 5
* OpenPilot Derived Forks

---

# Section A — Engineering Specification

## 1. Objective

This document defines:

* model metadata architecture
* metadata ownership
* tensor definitions
* input definitions
* output definitions
* slice definitions
* runtime compatibility
* AI-agent integration

Goal:

Metadata-driven model execution without hardcoded tensor assumptions.

---

## 2. What Metadata Is

Metadata is the contract between:

Model
↓
Runtime
↓
Parser
↓
Planner

Metadata describes:

Inputs

Outputs

Shapes

Layouts

Slices

Semantics

Units

Meaning

---

## 3. Metadata Philosophy

The model file contains weights.

Metadata contains meaning.

Without metadata:

Model outputs become anonymous arrays.

---

## 4. Why Metadata Matters

Example:

Output tensor:

```text
[0.15, -0.22, 0.04, ...]
```

Without metadata:

Unknown.

With metadata:

```text
path
lane
road edge
lead vehicle
curvature
hidden state
```

---

## 5. OpenPilot Metadata Architecture

Model
↓
Metadata
↓
Parser
↓
modelV2
↓
Planner

Metadata is authoritative.

---

## 6. Metadata Ownership

camera.md

owns:

Camera Geometry

visionipc.md

owns:

Frame Transport

modeld.md

owns:

Tensor Generation

model_metadata.md

owns:

Tensor Meaning

rknn.md

owns:

Runtime Execution

---

## 7. Metadata Components

Metadata defines:

Inputs

Outputs

Slices

Shapes

Dtypes

Layouts

Semantic Meaning

Units

---

## 8. Input Metadata

Defines:

Input Names

Input Shapes

Input Layout

Input Dtype

Input Purpose

---

## 9. Output Metadata

Defines:

Output Names

Output Shapes

Output Layout

Output Dtype

Output Meaning

---

## 10. Slice Metadata

Defines:

Output Start

Output End

Output Ownership

Output Semantics

---

## 11. Metadata Rule

Never hardcode:

Tensor Indices

Output Positions

Slice Locations

Read metadata.

Always.

---

## 12. Metadata Evolution

Models change.

Metadata allows:

Parser compatibility

without rewriting runtime code.

---

## 13. Layout Metadata

Possible layouts:

NCHW

NHWC

Metadata defines which layout is valid.

Never assume.

---

## 14. Dtype Metadata

Examples:

float32

float16

int8

uint8

Metadata defines valid dtype.

---

## 15. Shape Metadata

Examples:

1×12×128×256

1×128×256×12

Metadata defines shape.

---

## 16. Input Ownership

Typical inputs:

Image Tensor

Big Image Tensor

Desire

Traffic Convention

Feature History

Hidden State

---

## 17. Output Ownership

Typical outputs:

Path

Lane

Road Edge

Lead Vehicle

Pose

Hidden State

Policy Outputs

---

## 18. Hidden State Metadata

Hidden state requires:

Shape

Dtype

Persistence Rules

Ownership

---

## 19. Temporal Metadata

Some outputs depend on:

Previous Frame

Previous Hidden State

Previous Features

Metadata must define temporal ownership.

---

## 20. Semantic Metadata

Each slice must define:

Meaning

Units

Expected Range

Consumer

---

## 21. Planner Interface

Planner consumes:

Parsed Metadata Outputs

Not raw tensors.

---

## 22. Metadata Discovery

AI agents must discover:

Metadata Location

Metadata Version

Metadata Format

Before modifying runtime.

---

## 23. Runtime Independence

Metadata must work with:

Tinygrad

ONNX

RKNN

Future runtimes

---

## 24. RKNN Compatibility

RKNN execution changes.

Metadata does not.

Meaning must remain identical.

---

## 25. Metadata Versioning

Every metadata file must include:

Version

Timestamp

Model Compatibility

---

## 26. Metadata Hashing

Generate:

metadata_hash.json

Track:

SHA256

Version

Timestamp

---

## 27. Production Rule

Metadata is authoritative.

Runtime must adapt to metadata.

Never the opposite.

---

# Section B — OpenPilot Metadata Architecture

## 28. Vision Model Metadata

Defines:

Image Inputs

Feature Outputs

Path Outputs

Lane Outputs

Road Edge Outputs

Pose Outputs

Hidden State Outputs

---

## 29. Policy Model Metadata

Defines:

Feature Inputs

Desire Inputs

Hidden State Inputs

Trajectory Outputs

Curvature Outputs

Policy Decisions

---

## 30. Hidden State Metadata

Defines:

State Size

State Shape

State Ownership

Persistence

---

## 31. Slice Architecture

Output Tensor
↓
Slice Definitions
↓
Semantic Outputs

---

## 32. Example Slice Definition

Example:

```text
path:
start = 0
end = 385

lane_left:
start = 386
end = 771
```

Illustrative only.

Always read metadata.

---

## 33. Consumer Architecture

Metadata Consumers:

modeld

parser

planner

UI

loggerd

---

## 34. Metadata Migration

When model updates:

Metadata must update first.

Parser updates second.

---

## 35. Replay Compatibility

Replay validation must use:

Correct metadata version.

---

## 36. Future Compatibility

Metadata should support:

New outputs

New models

New runtimes

Without parser rewrites.

---

# Section C — Validation Specification

## 37. Metadata Discovery Validation

Locate:

Metadata Files

Version

Hashes

Generate:

metadata_inventory.json

---

## 38. Input Validation

Validate:

Input Count

Input Names

Shapes

Layouts

Dtypes

Generate:

input_validation.json

---

## 39. Output Validation

Validate:

Output Count

Output Names

Shapes

Layouts

Dtypes

Generate:

output_validation.json

---

## 40. Slice Validation

Validate:

Start

End

Overlap

Ownership

Generate:

slice_validation.json

---

## 41. Shape Validation

Validate:

Runtime Shape

Metadata Shape

Match Exactly

---

## 42. Layout Validation

Validate:

NCHW

or

NHWC

Match metadata.

---

## 43. Dtype Validation

Validate:

Runtime dtype

Metadata dtype

Match exactly.

---

## 44. Hidden State Validation

Validate:

Shape

Persistence

Reuse

Ownership

Generate:

hidden_state_validation.json

---

## 45. Parser Validation

Validate:

Every metadata output

maps correctly

to parser outputs.

---

## 46. Planner Validation

Validate:

Planner consumes:

correct metadata outputs.

---

## 47. Tinygrad Validation

Reference:

Tinygrad

Metadata must match.

---

## 48. RKNN Validation

Validate:

RKNN outputs

map correctly

through metadata.

---

## 49. Cross-Runtime Validation

Tinygrad
ONNX
RKNN

Must produce:

metadata-compatible outputs.

---

## 50. Replay Validation

Replay Route
↓
Metadata Parser
↓
Planner

Must remain stable.

---

## 51. Metadata Integrity Validation

Verify:

Hash

Version

Compatibility

Generate:

metadata_integrity.json

---

## 52. Acceptance Criteria

Metadata PASS when:

Inputs PASS

Outputs PASS

Slices PASS

Shapes PASS

Layouts PASS

Hidden State PASS

Planner PASS

---

# Section D — AI Agent Operating Manual

## 53. Discovery Workflow

Discover:

Metadata Files

Versions

Hashes

Inputs

Outputs

Slices

Generate:

metadata_analysis.json

---

## 54. Runtime Port Workflow

Discover Metadata
↓
Validate Shapes
↓
Validate Layouts
↓
Validate Outputs
↓
Validate Hidden State
↓
Validate Planner
↓
Deploy

---

## 55. Fork Adaptation Rules

Never assume:

Output Indices

Slice Positions

Tensor Shapes

Layouts

Metadata Paths

Discover dynamically.

---

## 56. RKNN Porting Workflow

Metadata Discovery
↓
Vision Validation
↓
Policy Validation
↓
Parser Validation
↓
Planner Validation

---

## 57. Allowed Modifications

Metadata Readers

Validation Tools

Parser Adapters

Reporting Tools

---

## 58. Avoid Modifications

Metadata Semantics

Planner Semantics

Output Meanings

Unless metadata version changes.

---

## 59. Reporting Requirements

Generate:

metadata_inventory.json

metadata_analysis.json

input_validation.json

output_validation.json

slice_validation.json

hidden_state_validation.json

metadata_integrity.json

---

## 60. Troubleshooting

Wrong Path Output

Wrong Lane Output

Wrong Hidden State

Shape Mismatch

Layout Mismatch

Metadata Version Mismatch

Parser Failure

Planner Failure

Document root cause and fix.

---

## 61. Failure Modes

Missing Metadata

Wrong Shape

Wrong Layout

Wrong Slice

Wrong Hidden State

Wrong Parser Mapping

Planner Instability

---

## 62. Production Readiness

Required:

Metadata PASS

Parser PASS

Planner PASS

Replay PASS

Integrity PASS

Cross-Runtime PASS

---

## 63. Final Checklist

Metadata Located
[ ]

Version Verified
[ ]

Hash Verified
[ ]

Inputs Valid
[ ]

Outputs Valid
[ ]

Slices Valid
[ ]

Hidden State Valid
[ ]

Parser Valid
[ ]

Planner Valid
[ ]

Replay Valid
[ ]

Result:

PASS / FAIL


<!-- END references/model_metadata.md -->

---

## File: `references/openpilot_architecture.md`

<!-- BEGIN references/openpilot_architecture.md -->

# OPENPILOT_ARCHITECTURE.MD (Authoritative Version)

# Engineering Specification + Validation Specification + AI Agent Operating Manual

Version: 3.0

Target Platforms:

* OpenPilot
* Sunnypilot
* FrogPilot
* OPKR
* KisaPilot
* RK3588 OpenPilot Ports

Target Hardware:

* Comma 3X
* RK3588
* Orange Pi 5
* Orange Pi 5 Plus

Target Runtime:

* Tinygrad
* ONNX Runtime
* RKNN

---

# Section A — Engineering Specification

## 1. Objective

This document defines:

* OpenPilot architecture
* Process architecture
* Message architecture
* Camera architecture
* Model architecture
* Planning architecture
* Controls architecture
* Hardware abstraction
* AI-agent repository analysis

Goal:

Provide a complete architectural map of OpenPilot-derived systems.

---

## 2. OpenPilot Philosophy

OpenPilot is a distributed real-time system.

It is not:

A single application.

It is:

Many cooperating processes communicating through message buses.

---

## 3. High-Level System Architecture

Camera
↓
VisionIPC
↓
modeld
↓
modelV2
↓
plannerd
↓
controlsd
↓
Car Interface
↓
Vehicle

Supporting systems:

UI

loggerd

calibrationd

sensord

manager

---

## 4. Core Architecture Layers

Layer 1

Hardware

Layer 2

Drivers

Layer 3

Transport

Layer 4

Perception

Layer 5

Planning

Layer 6

Controls

Layer 7

UI

---

## 5. OpenPilot Repository Architecture

Major directories:

```text
selfdrive/
system/
cereal/
common/
msgq/
opendbc/
tools/
third_party/
```

Each subsystem has ownership boundaries.

---

## 6. Process Architecture

Major processes:

manager

camerad

modeld

plannerd

controlsd

ui

loggerd

calibrationd

radard

---

## 7. Manager Architecture

manager.py

Responsibilities:

Process startup

Process monitoring

Restart policies

Health checks

Manager is the root supervisor.

---

## 8. Camera Architecture

Camera
↓
camerad
↓
VisionIPC

Responsibilities:

Capture

Timestamp

Publish

---

## 9. VisionIPC Architecture

VisionIPC transports:

Road Camera

Wide Camera

Driver Camera

Frames

Metadata

Timestamps

VisionIPC does not perform inference.

---

## 10. Message Architecture

OpenPilot uses:

cereal

msgq

Messages are the system contract.

---

## 11. Cereal Architecture

Defines:

Schemas

Messages

Types

Serialization

---

## 12. MsgQ Architecture

Provides:

Publisher

Subscriber

Transport

Synchronization

---

## 13. Message Philosophy

Processes should communicate through:

Messages

not direct function calls.

---

## 14. Perception Architecture

Camera
↓
VisionIPC
↓
modeld

Perception generates:

Path

Lanes

Road Edges

Lead Vehicles

Pose

---

## 15. Modeld Architecture

Responsibilities:

Preprocessing

Tensor Generation

Inference

Output Parsing

Publishing

---

## 16. Model Pipeline

NV12
↓
loadyuv.cl
↓
transform.cl
↓
Tensor
↓
Vision Model
↓
Policy Model
↓
modelV2

---

## 17. Metadata Architecture

Model
↓
Metadata
↓
Parser
↓
modelV2

Metadata defines output meaning.

---

## 18. Planner Architecture

Planner consumes:

modelV2

Planner generates:

Trajectory

Desired Curvature

Future Vehicle Path

---

## 19. Controls Architecture

Planner
↓
controlsd
↓
Vehicle Commands

Controls execute planner intent.

---

## 20. Vehicle Interface Architecture

Vehicle Interface

Abstracts:

CAN

Steering

Braking

Acceleration

Vehicle-specific behavior.

---

## 21. Car Interface Architecture

Car Interface converts:

Planner Commands

into

Vehicle Commands

---

## 22. UI Architecture

Consumes:

modelV2

carState

controlsState

Displays:

Camera Preview

Path

Lanes

Alerts

---

## 23. Logger Architecture

Records:

Messages

Camera Streams

Events

Logs

---

## 24. Replay Architecture

Recorded Route
↓
Replay
↓
VisionIPC
↓
modeld
↓
Planner

Replay enables offline validation.

---

## 25. Calibration Architecture

Consumes:

Camera Data

Vehicle Motion

Produces:

Calibration Parameters

---

## 26. Sensor Architecture

Sensors include:

Camera

IMU

GPS

Vehicle Signals

---

## 27. Hardware Abstraction

OpenPilot separates:

Hardware

from

Planner Logic

through abstraction layers.

---

## 28. Runtime Architecture

Possible runtimes:

Tinygrad

ONNX Runtime

RKNN

Model outputs must remain compatible.

---

## 29. RK3588 Architecture

IMX415
↓
RKISP
↓
NV12 DMA-BUF
↓
VisionIPC
↓
OpenCL
↓
RKNN
↓
Planner

---

## 30. Production Architecture

IMX415
↓
RKISP
↓
DMA-BUF
├──────────────┬──────────────┐
│              │              │
▼              ▼              ▼
VisionIPC    EGLImage       loggerd
↓              ↓
OpenCL       Mali GPU
↓              ↓
RKNN         UI
↓
modelV2
↓
Planner
↓
Controls

---

# Section B — Message Architecture

## 31. Message Ownership

Each process owns:

Published Messages

Consumes:

Subscribed Messages

---

## 32. Core Messages

Examples:

modelV2

carState

controlsState

cameraOdometry

liveCalibration

pandaStates

---

## 33. Message Validation

Validate:

Schema

Units

Frequency

Timestamp

---

## 34. Planner Messages

Planner consumes:

modelV2

Planner publishes:

trajectory-related outputs

---

## 35. Controls Messages

Controls consumes:

Planner outputs

Vehicle state

---

## 36. UI Messages

UI consumes:

Perception

Planning

Vehicle

Alert messages

---

## 37. Logging Messages

Logger consumes:

Nearly everything.

---

## 38. Replay Messages

Replay reproduces:

Recorded messages

for validation.

---

# Section C — Validation Specification

## 39. Repository Discovery

Discover:

Processes

Messages

Models

Metadata

Generate:

architecture_inventory.json

---

## 40. Process Validation

Validate:

Started

Alive

Healthy

Generate:

process_validation.json

---

## 41. Message Validation

Validate:

Schemas

Units

Frequency

Generate:

message_validation.json

---

## 42. Camera Validation

Validate:

Capture

VisionIPC

Timing

---

## 43. Model Validation

Validate:

Tensor Generation

Metadata

Inference

---

## 44. Planner Validation

Validate:

Planner Alive

Stable Outputs

---

## 45. Controls Validation

Validate:

Commands

Timing

Safety

---

## 46. UI Validation

Validate:

Preview

Overlay

Alerts

---

## 47. Logger Validation

Validate:

Logs

Routes

Message Recording

---

## 48. Replay Validation

Replay Route
↓
Modeld
↓
Planner

Validate outputs.

---

## 49. Latency Validation

Measure:

Camera

Perception

Planning

Controls

UI

Generate:

latency_report.json

---

## 50. System Validation

Validate:

End-to-End Stability

Message Integrity

Timing

Recovery

---

## 51. Stress Validation

1 Hour Minimum

4 Hours Preferred

Monitor:

Latency

Memory

Temperature

---

## 52. Recovery Validation

Restart:

Camera

Modeld

Planner

UI

Verify recovery.

---

## 53. Acceptance Criteria

Camera PASS

Messages PASS

Model PASS

Planner PASS

Controls PASS

Replay PASS

---

# Section D — AI Agent Operating Manual

## 54. Repository Discovery Workflow

Discover:

Processes

Messages

Models

Metadata

VisionIPC

Planner

Controls

Generate:

architecture_analysis.json

---

## 55. Fork Analysis Workflow

Repository
↓
Process Discovery
↓
Message Discovery
↓
Model Discovery
↓
Metadata Discovery
↓
Planner Discovery

---

## 56. Porting Workflow

Hardware Bring-Up
↓
Camera Validation
↓
Model Validation
↓
Planner Validation
↓
Performance Validation
↓
Deployment

---

## 57. RK3588 Port Workflow

IMX415
↓
RKISP
↓
VisionIPC
↓
OpenCL
↓
RKNN Vision Core 0
↓
RKNN Policy Core 1
↓
Planner

---

## 58. Fork Adaptation Rules

Never assume:

Paths

Process Names

Message Names

Model Names

Metadata Locations

Discover dynamically.

---

## 59. Allowed Modifications

Runtime

Camera Integration

Validation Hooks

Performance Tooling

Deployment Tooling

---

## 60. Avoid Modifications

Planner Semantics

Controls Semantics

Message Semantics

Unless required.

---

## 61. Reporting Requirements

Generate:

architecture_inventory.json

architecture_analysis.json

process_validation.json

message_validation.json

latency_report.json

---

## 62. Troubleshooting

Process Crash

Message Failure

Model Failure

Planner Failure

Controls Failure

Replay Failure

Latency Spike

Document root cause and fix.

---

## 63. Failure Modes

Camera Failure

VisionIPC Failure

Metadata Failure

Model Failure

Planner Failure

Controls Failure

Message Failure

---

## 64. Production Readiness

Required:

Camera PASS

Messages PASS

Model PASS

Planner PASS

Controls PASS

Replay PASS

Latency PASS

Recovery PASS

---

## 65. Final Checklist

Manager
[ ]

Camera
[ ]

VisionIPC
[ ]

Messages
[ ]

Metadata
[ ]

Modeld
[ ]

Planner
[ ]

Controls
[ ]

UI
[ ]

Logger

[ ]

Replay
[ ]

Latency
[ ]

Recovery
[ ]

Result:

PASS / FAIL


<!-- END references/openpilot_architecture.md -->

---

## File: `references/rk3588.md`

<!-- BEGIN references/rk3588.md -->

# RK3588.MD (Authoritative Version)

# Engineering Specification + Validation Specification + AI Agent Operating Manual

Version: 3.0

Target SoC:

* RK3588
* RK3588S

Target Boards:

* Orange Pi 5
* Orange Pi 5 Plus
* Orange Pi 5 Max
* Rock 5B
* Radxa CM5
* Khadas Edge 2
* FriendlyElec CM3588

Target Use Case:

OpenPilot AI Inference

Target Runtime:

* RKNN
* OpenCL
* Mali-G610
* RGA
* DMA-BUF
* VisionIPC

---

# Section A — Engineering Specification

## 1. Objective

This document defines:

* RK3588 architecture
* CPU architecture
* GPU architecture
* NPU architecture
* Memory architecture
* Camera architecture
* OpenPilot integration
* Performance targets
* AI-agent integration

Goal:

Production-grade OpenPilot deployment on RK3588.

---

## 2. RK3588 Overview

RK3588 is Rockchip's flagship AI SoC.

Major subsystems:

CPU

GPU

NPU

ISP

RGA

VPU

PCIe

DDR Controller

Display Engine

---

## 3. High-Level Architecture

IMX415
↓
RKISP
↓
NV12 DMA-BUF
├──────────────┬───────────────┐
│              │               │
▼              ▼               ▼
VisionIPC    EGLImage       loggerd
↓              ↓
OpenCL       Mali GPU
↓              ↓
RKNN         UI
↓
modelV2
↓
Planner

---

## 4. CPU Architecture

RK3588 contains:

4 × Cortex-A76

4 × Cortex-A55

Total:

8 CPU cores

---

## 5. CPU Cluster Layout

Performance Cluster:

A76

Efficiency Cluster:

A55

Recommended:

modeld → A76

Background Tasks → A55

---

## 6. CPU Affinity

Recommended:

modeld

↓

CPU4–CPU7

Avoid migration to A55.

---

## 7. Scheduler Policy

Optional:

SCHED_FIFO

Priority:

50–60

Only after validation.

---

## 8. Memory Architecture

LPDDR4X

or

LPDDR5

Shared between:

CPU

GPU

NPU

ISP

RGA

---

## 9. Memory Bottlenecks

Most performance problems are memory related.

Typical causes:

Copies

Format Conversion

Buffer Allocation

Cache Misses

---

## 10. DMA-BUF Architecture

DMA-BUF allows:

Zero-Copy Buffer Sharing

Between:

ISP

RGA

GPU

NPU

Userspace

---

## 11. DMA-BUF Production Pipeline

IMX415
↓
RKISP
↓
DMA-BUF
↓
VisionIPC
↓
OpenCL
↓
RKNN

---

## 12. GPU Architecture

GPU:

Mali-G610 MP4

Purpose:

UI Rendering

OpenGL

OpenCL

Texture Processing

---

## 13. GPU Responsibilities

Used for:

UI

OpenCL

Textures

Not:

RKNN inference

---

## 14. EGLImage Architecture

DMA-BUF
↓
EGLImage
↓
GPU Texture
↓
OpenGL

Used for:

Zero-copy camera preview.

---

## 15. GPU Camera Preview

Preferred:

NV12 DMA-BUF
↓
EGLImage
↓
Mali Texture
↓
UI

Avoid:

CPU RGB conversion.

---

## 16. OpenCL Architecture

OpenCL runs on:

Mali-G610

Used for:

loadyuv.cl

transform.cl

DrivingModelFrame.prepare()

---

## 17. OpenCL Role

Production preprocessing:

NV12
↓
loadyuv.cl
↓
transform.cl
↓
Tensor

Must remain unchanged unless validated.

---

## 18. NPU Architecture

RK3588 contains:

6 TOPS NPU

3 execution cores

Core 0

Core 1

Core 2

---

## 19. NPU Assignment

Vision

↓

Core 0

Policy

↓

Core 1

Core 2

↓

Reserved

---

## 20. NPU Runtime

Recommended:

RKNN Toolkit Lite 2

RKNNLite

Avoid:

AUTO core assignment for production.

---

## 21. NPU Performance Targets

Vision:

8–12 ms

Policy:

2–5 ms

Combined:

<20 ms

---

## 22. ISP Architecture

RKISP

Performs:

Exposure

Gain

Demosaic

Noise Reduction

Color Processing

NV12 Output

---

## 23. IMX415 Integration

Recommended path:

IMX415
↓
RKISP
↓
V4L2
↓
NV12

No OpenCV conversion.

---

## 24. RGA Architecture

RGA:

Raster Graphics Accelerator

Supports:

Resize

Crop

Rotate

Format Conversion

Blit

---

## 25. RGA Policy

Optional Optimization

Never replace:

OpenPilot preprocessing

without tensor validation.

---

## 26. RGA Production Usage

Recommended:

Crop

Resize

Buffer Movement

Avoid:

Changing tensor semantics.

---

## 27. Display Architecture

Display Engine:

VOP

GPU:

Rendering

Display:

Scanout

---

## 28. PCIe Architecture

Supports:

NVMe SSD

WiFi

CAN Interfaces

Capture Cards

AI Accelerators

---

## 29. Thermal Architecture

CPU

GPU

NPU

share thermal budget.

Thermal throttling affects performance.

---

## 30. Power Architecture

Monitor:

Voltage

Current

Temperature

During validation.

---

# Section B — Validation Specification

## 31. CPU Validation

Validate:

Affinity

Migration

Frequency

Utilization

Generate:

cpu_validation.json

---

## 32. Memory Validation

Validate:

Usage

Leaks

Allocation Count

Bandwidth

Generate:

memory_validation.json

---

## 33. DMA-BUF Validation

Validate:

Import

Lifetime

Corruption

Performance

Generate:

dmabuf_validation.json

---

## 34. GPU Validation

Validate:

OpenGL

OpenCL

Texture Path

Generate:

gpu_validation.json

---

## 35. EGL Validation

Validate:

Import

Preview

Latency

Generate:

egl_validation.json

---

## 36. OpenCL Validation

Validate:

loadyuv.cl

transform.cl

Execution Time

Generate:

opencl_validation.json

---

## 37. NPU Validation

Validate:

Core Assignment

Inference

Utilization

Generate:

npu_validation.json

---

## 38. RKNN Validation

Validate:

Model Loading

Inference

Outputs

Performance

Generate:

rknn_validation.json

---

## 39. ISP Validation

Validate:

Frames

Timing

Stability

Generate:

isp_validation.json

---

## 40. RGA Validation

Validate:

Resize

Crop

Performance

Generate:

rga_validation.json

---

## 41. Thermal Validation

Validate:

CPU

GPU

NPU

Temperature

Generate:

thermal_validation.json

---

## 42. Latency Validation

Measure:

Camera

OpenCL

Vision

Policy

UI

Generate:

latency_report.json

---

## 43. FPS Validation

Measure:

Average

Minimum

Maximum

95%

99%

Generate:

fps_validation.json

---

## 44. Stress Validation

Minimum:

1 Hour

Preferred:

4 Hours

Validate:

Memory

Latency

Temperature

---

## 45. Recovery Validation

Validate:

Camera Restart

Runtime Restart

NPU Restart

Recovery Success

---

## 46. Acceptance Criteria

CPU PASS

GPU PASS

NPU PASS

ISP PASS

DMA-BUF PASS

OpenCL PASS

RKNN PASS

Thermals PASS

---

# Section C — AI Agent Operating Manual

## 47. Discovery Workflow

Discover:

CPU

GPU

NPU

ISP

RGA

DMA-BUF

OpenCL

RKNN

Generate:

rk3588_inventory.json

---

## 48. OpenPilot Port Workflow

Hardware Discovery
↓
Camera Bring-Up
↓
VisionIPC
↓
OpenCL
↓
RKNN
↓
Validation
↓
Performance
↓
Deployment

---

## 49. Fork Adaptation Rules

Never assume:

CPU numbering

Runtime names

Paths

Kernel versions

Board revisions

Discover dynamically.

---

## 50. Optimization Workflow

Baseline
↓
Validate
↓
DMA-BUF
↓
Validate
↓
EGLImage
↓
Validate
↓
RGA
↓
Validate

Never skip validation.

---

## 51. Allowed Modifications

Runtime

DMA-BUF

EGLImage

RGA

Validation Hooks

Performance Tooling

---

## 52. Avoid Modifications

Planner Logic

Controls Logic

Message Semantics

Tensor Semantics

Unless required.

---

## 53. Reporting Requirements

Generate:

rk3588_inventory.json

cpu_validation.json

gpu_validation.json

npu_validation.json

dmabuf_validation.json

opencl_validation.json

rknn_validation.json

latency_report.json

---

## 54. Troubleshooting

NPU Missing

GPU Driver Missing

OpenCL Failure

DMA-BUF Failure

EGL Failure

RGA Failure

Thermal Throttling

Performance Collapse

Document root cause and fix.

---

## 55. Production Modes

Mode 1

Baseline

RKISP
↓
VisionIPC
↓
OpenCL
↓
RKNN

Mode 2

DMA-BUF

RKISP
↓
DMA-BUF
↓
VisionIPC
↓
RKNN

Mode 3

DMA-BUF + EGLImage

RKISP
↓
DMA-BUF
├→ VisionIPC → RKNN
└→ EGLImage → GPU

Mode 4

DMA-BUF + EGLImage + RGA

RKISP
↓
DMA-BUF
↓
RGA
├→ VisionIPC → RKNN
└→ EGLImage → GPU

Recommended:

Mode 3 initially

Mode 4 after validation.

---

## 56. Expected Performance

Mode 1

18–30 ms

camera → modelV2

Mode 2

15–27 ms

Mode 3

15–27 ms

20–35 ms camera → UI

Mode 4

13–25 ms

possible after successful RGA validation

---

## 57. Production Readiness

Required:

CPU PASS

GPU PASS

NPU PASS

ISP PASS

DMA-BUF PASS

OpenCL PASS

RKNN PASS

Latency PASS

Recovery PASS

---

## 58. Final Checklist

CPU
[ ]

GPU
[ ]

NPU
[ ]

ISP
[ ]

DMA-BUF
[ ]

EGLImage
[ ]

OpenCL
[ ]

RKNN
[ ]

RGA
[ ]

Latency
[ ]

Thermals
[ ]

Recovery
[ ]

Result:

PASS / FAIL


<!-- END references/rk3588.md -->

---

## File: `references/visionipc.md`

<!-- BEGIN references/visionipc.md -->

# VISIONIPC.MD (Authoritative Version)

## Section A — Engineering Specification

### 1. Objective

Define VisionIPC architecture, ownership, transport, synchronization, DMA-BUF integration, EGLImage integration, replay integration, and AI-agent modification rules.

Target:

IMX415
↓
RKISP
↓
NV12
↓
VisionIPC
↓
modeld

Target Production:

IMX415
↓
RKISP
↓
NV12 DMA-BUF
├──────────────┬───────────────┐
│              │               │
▼              ▼               ▼
VisionIPC    EGLImage       loggerd
↓              ↓
modeld      Mali GPU
↓              ↓
RKNN         UI
↓
planner

---

### 2. VisionIPC Philosophy

VisionIPC exists to transport frames.

VisionIPC does not:

* run inference
* create tensors
* perform planning
* control the vehicle

VisionIPC must preserve:

* frame integrity
* timestamps
* stream identity
* buffer ownership

---

### 3. VisionIPC Position in OpenPilot

Camera
↓
VisionIPC
↓
modeld
↓
modelV2
↓
planner

UI Path:

VisionIPC
↓
UI
↓
GPU
↓
Display

---

### 4. Stream Architecture

Supported streams:

Road Camera

Wide Camera

Driver Camera

Road camera is the primary bring-up target.

---

### 5. VisionIPC Components

VisionIpcServer

VisionIpcClient

VisionBuf

VisionStreamType

Frame Queues

Synchronization

Buffer Management

---

### 6. Producer Architecture

Typical producer:

RKISP
↓
V4L2
↓
VisionIpcServer

Responsibilities:

Capture

Timestamp

Publish

Buffer Ownership

---

### 7. Consumer Architecture

Typical consumers:

modeld

ui

loggerd

calibrationd

Responsibilities:

Subscribe

Validate

Consume

Release

---

### 8. Buffer Lifecycle

Capture
↓
Publish
↓
Consumer Access
↓
Release
↓
Reuse

Ownership must always be documented.

---

### 9. Memory Architecture

Camera Memory

DMA-BUF Memory

VisionIPC Buffers

OpenCL Buffers

GPU Texture Buffers

RKNN Buffers

Ownership transitions must be tracked.

---

### 10. NV12 Architecture

Supported:

Tight NV12

Padded NV12

Never assume layout.

Validate explicitly.

---

### 11. Timestamp Architecture

Capture Timestamp

Publish Timestamp

Receive Timestamp

Display Timestamp

Planner Timestamp

All timestamps must be monotonic.

---

### 12. Synchronization Architecture

Frame IDs

Timestamps

Buffer State

Producer/Consumer Coordination

---

### 13. DMA-BUF Architecture

RKISP
↓
DMA-BUF
↓
VisionIPC

Goal:

Reduce copies

Reduce CPU usage

Reduce latency

---

### 14. DMA-BUF Ownership Rules

Producer allocates

Consumer imports

Producer reuses only after release

Never reuse active buffers.

---

### 15. EGLImage Architecture

DMA-BUF
↓
EGLImage
↓
Mali GPU Texture
↓
OpenGL Rendering

No CPU RGB conversion.

---

### 16. GPU Camera Preview Path

Preferred:

NV12 DMA-BUF
↓
EGLImage
↓
Mali Texture
↓
UI Overlay
↓
Display

Avoid:

NV12
↓
CPU RGB
↓
GPU Upload

---

### 17. Replay Architecture

Recorded Route
↓
Replay
↓
VisionIPC
↓
modeld

Replay must preserve:

Timestamps

Frame Ordering

Metadata

---

### 18. Logger Integration

loggerd may subscribe.

loggerd must never block:

camera

VisionIPC

modeld

---

### 19. Calibration Integration

Calibration depends on:

Timestamps

Frame Integrity

Camera Geometry

VisionIPC failures can invalidate calibration.

---

### 20. Multi-Camera Architecture

Road

Wide

Driver

Synchronization rules required.

---

## Section B — Validation Specification

### 21. Discovery Validation

Discover:

Streams

Producers

Consumers

Buffer Types

Generate:

visionipc_analysis.json

---

### 22. Stream Validation

Validate:

Exists

Alive

Frames Arriving

Correct Format

---

### 23. Frame Validation

Validate:

Width

Height

Stride

Sizeimage

Frame IDs

Timestamps

---

### 24. NV12 Validation

Validate:

Plane Offsets

Buffer Size

Layout

Generate:

nv12_validation.json

---

### 25. Timestamp Validation

Capture

Publish

Receive

Display

Monotonicity required.

---

### 26. Synchronization Validation

Validate:

Frame IDs

Ordering

No Missing Frames

---

### 27. DMA-BUF Validation

Validate:

FD Valid

Import Success

Lifetime Correct

No Corruption

Generate:

dmabuf_validation.json

---

### 28. EGLImage Validation

Validate:

Import

Texture Creation

Color Accuracy

Scaling

Generate:

egl_validation.json

---

### 29. UI Validation

Validate:

Camera Preview

Path Overlay

Lane Overlay

No Artifacts

---

### 30. Replay Validation

Replay Route

Consume Frames

Compare Outputs

Generate:

replay_validation.json

---

### 31. Logger Validation

Validate:

Logging Active

No Frame Loss

No Producer Blocking

---

### 32. Calibration Validation

Validate:

Stable Calibration

No Timestamp Drift

No Frame Corruption

---

### 33. Latency Validation

Measure:

Camera → VisionIPC

VisionIPC → modeld

VisionIPC → UI

Camera → modelV2

Camera → Display

Generate:

latency_report.json

---

### 34. Copy Count Validation

Measure:

Camera Copies

VisionIPC Copies

UI Copies

Goal:

Minimum Copies

---

### 35. Stress Validation

30 Minutes

1 Hour

4 Hours

Validate:

Memory

Latency

Stability

---

### 36. Recovery Validation

Camera Restart

Process Restart

Replay Restart

DMA-BUF Reconnect

---

### 37. Acceptance Criteria

Frames Valid

Timestamps Valid

DMA-BUF Stable

Replay Stable

UI Stable

Modeld Stable

PASS

---

## Section C — AI Agent Operating Manual

### 38. Repository Discovery Workflow

Discover:

VisionIpcServer

VisionIpcClient

VisionBuf

Streams

Consumers

Replay

DMA-BUF Support

EGL Support

Generate:

visionipc_inventory.json

---

### 39. Fork Adaptation Rules

Never assume:

Paths

Stream Names

Enums

Consumer Names

Discover dynamically.

---

### 40. Patch Strategy

Allowed:

VisionIPC

DMA-BUF Export

DMA-BUF Import

UI EGL Path

Validation Hooks

Avoid:

Planner

Controls

Vehicle Interface

---

### 41. DMA-BUF Upgrade Workflow

Baseline
↓
Validate
↓
DMA-BUF
↓
Validate
↓
EGLImage
↓
Validate

Never skip steps.

---

### 42. Reporting Requirements

Generate:

visionipc_analysis.json

visionipc_validation.json

dmabuf_validation.json

egl_validation.json

latency_report.json

copy_count_report.json

---

### 43. Troubleshooting

Green Preview

Purple Preview

Frame Corruption

Stale DMA-BUF

Dropped Frames

Timestamp Drift

EGL Import Failure

Overlay Lag

Replay Desync

Document root causes and fixes.

---

### 44. Failure Modes

Wrong Format

Wrong Stride

Wrong Buffer Size

Invalid Timestamp

DMA-BUF Reuse

GPU Import Failure

Replay Failure

Frame Starvation

---

### 45. Production Deployment Modes

Mode 1

RKISP
↓
VisionIPC
↓
OpenCL
↓
RKNN

Mode 2

RKISP
↓
DMA-BUF
↓
VisionIPC
↓
OpenCL
↓
RKNN

Mode 3

RKISP
↓
DMA-BUF
├→ VisionIPC → RKNN
└→ EGLImage → Mali GPU → UI

Recommended:

Mode 3

---

### 46. Performance Targets

Mode 1

Camera → modelV2

18–30 ms

Mode 2

15–27 ms

Mode 3

15–27 ms

Camera → UI

20–35 ms

---

### 47. Production Readiness

Required:

VisionIPC PASS

Replay PASS

DMA-BUF PASS

EGL PASS

Latency PASS

Stress PASS

Recovery PASS

---

### 48. Final Checklist

Streams
[ ]

NV12
[ ]

Timestamps
[ ]

Replay
[ ]

DMA-BUF
[ ]

EGLImage
[ ]

UI
[ ]

Latency
[ ]

Stress
[ ]

Recovery
[ ]

Result:

PASS / FAIL


<!-- END references/visionipc.md -->

---

## File: `templates/deployment_report_template.md`

<!-- BEGIN templates/deployment_report_template.md -->

# DEPLOYMENT_REPORT_TEMPLATE.MD (Authoritative Version)

# Engineering Specification + Deployment Reporting Specification + Release Certification Specification + Production Acceptance Specification + AI Agent Operating Manual

Version: 3.0

Target Platforms:

* OpenPilot
* Sunnypilot
* FrogPilot
* OPKR
* KisaPilot

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Runtime:

* Tinygrad
* ONNX Runtime
* RKNN

Target Camera:

* IMX415
* RKISP
* DMA-BUF
* VisionIPC
* EGLImage

Deployment Target:

Production Release

---

# Section A — Deployment Report Engineering Specification

## 1. Objective

This document defines:

* deployment reporting
* release certification
* production readiness evaluation
* rollback certification
* operational acceptance

Goal:

Provide a standardized deployment certification report for all RK3588 OpenPilot-derived ports.

---

## 2. Deployment Philosophy

Deployment is not:

Successful Compilation

Deployment is:

Validated System
↓
Verified Performance
↓
Stable Runtime
↓
Safe Production Release

---

## 3. Deployment Ownership

camera.md

owns camera readiness

visionipc.md

owns transport readiness

modeld.md

owns perception readiness

rknn.md

owns runtime readiness

validation.md

owns correctness readiness

performance.md

owns benchmark readiness

deployment.md

owns deployment methodology

deployment_report_template.md

owns deployment certification

---

## 4. Release Metadata

Repository:

Fork:

Branch:

Commit:

Release Version:

Release Candidate:

Date:

Operator:

Reviewer:

Deployment Environment:

---

## 5. Hardware Metadata

Board:

CPU:

GPU:

NPU:

RAM:

Storage:

Camera:

Kernel:

OS:

---

## 6. Runtime Metadata

Runtime:

Vision Runtime:

Policy Runtime:

Vision Core:

Policy Core:

DMA-BUF:

EGLImage:

RGA:

---

# Section B — Repository Certification

## 7. Repository Verification

Repository Exists:

YES / NO

Branch Correct:

YES / NO

Commit Recorded:

YES / NO

Working Tree Clean:

YES / NO

Status:

PASS / FAIL

---

## 8. Artifact Inventory

Generate:

artifact_inventory.json

Contents:

Models

Metadata

Configs

Reports

Checksums

---

## 9. Artifact Integrity

Verify:

SHA256

Version

Timestamp

Status:

PASS / FAIL

---

## 10. Release Package Verification

Release Bundle Exists:

YES / NO

Rollback Package Exists:

YES / NO

Documentation Complete:

YES / NO

Status:

PASS / FAIL

---

# Section C — Camera Deployment Certification

## 11. Sensor Certification

Sensor:

Resolution:

FPS:

Status:

PASS / FAIL

---

## 12. RKISP Certification

Frames Generated:

Errors:

Status:

PASS / FAIL

---

## 13. V4L2 Certification

Format:

Buffers:

Status:

PASS / FAIL

---

## 14. NV12 Certification

Width:

Height:

Stride:

Status:

PASS / FAIL

---

## 15. DMA-BUF Certification

Enabled:

YES / NO

Validation Result:

PASS / FAIL

---

## 16. Camera Readiness

Camera Production Ready:

YES / NO

Status:

PASS / FAIL

---

# Section D — VisionIPC Deployment Certification

## 17. Stream Certification

Road Camera:

Wide Camera:

Driver Camera:

Status:

PASS / FAIL

---

## 18. Timestamp Certification

Monotonic:

Latency:

Status:

PASS / FAIL

---

## 19. Replay Certification

Route Tested:

Replay Stable:

Status:

PASS / FAIL

---

## 20. VisionIPC Readiness

Production Ready:

YES / NO

Status:

PASS / FAIL

---

# Section E — Model Runtime Certification

## 21. Metadata Certification

Version:

Hash:

Validation Result:

PASS / FAIL

---

## 22. Vision Model Certification

Runtime:

Correlation:

Latency:

Status:

PASS / FAIL

---

## 23. Policy Model Certification

Runtime:

Correlation:

Latency:

Status:

PASS / FAIL

---

## 24. Hidden State Certification

Persistence:

Validation:

Status:

PASS / FAIL

---

## 25. Model Runtime Readiness

Production Ready:

YES / NO

Status:

PASS / FAIL

---

# Section F — Planner Certification

## 26. modelV2 Certification

Schema:

Frequency:

Units:

Status:

PASS / FAIL

---

## 27. Planner Health Certification

Alive:

Stable:

Responsive:

Status:

PASS / FAIL

---

## 28. Overlay Certification

Path:

Lane:

Road Edge:

Lead Vehicle:

Status:

PASS / FAIL

---

## 29. Planner Readiness

Production Ready:

YES / NO

Status:

PASS / FAIL

---

# Section G — Performance Certification

## 30. Camera → modelV2

Average:

95%:

Maximum:

Target:

15–27 ms

Status:

PASS / FAIL

---

## 31. Camera → UI

Average:

95%:

Maximum:

Target:

20–35 ms

Status:

PASS / FAIL

---

## 32. FPS Certification

Average:

Minimum:

95%:

Status:

PASS / FAIL

---

## 33. CPU Certification

Average:

Peak:

Migration:

Status:

PASS / FAIL

---

## 34. GPU Certification

Average:

Peak:

Status:

PASS / FAIL

---

## 35. NPU Certification

Core 0:

Core 1:

Core 2:

Status:

PASS / FAIL

---

## 36. Memory Certification

Average:

Peak:

Leaks:

Status:

PASS / FAIL

---

## 37. Thermal Certification

CPU:

GPU:

NPU:

Throttling:

Status:

PASS / FAIL

---

## 38. Performance Readiness

Production Ready:

YES / NO

Status:

PASS / FAIL

---

# Section H — Stress Certification

## 39. Test Duration

Duration:

Environment:

---

## 40. Runtime Stability

Crashes:

Inference Failures:

Restarts:

Status:

PASS / FAIL

---

## 41. Camera Stability

Frame Drops:

ISP Errors:

DMA-BUF Errors:

Status:

PASS / FAIL

---

## 42. Memory Stability

Leaks:

Growth:

Status:

PASS / FAIL

---

## 43. Latency Stability

Average:

95%:

Drift:

Status:

PASS / FAIL

---

## 44. Stress Readiness

Production Ready:

YES / NO

Status:

PASS / FAIL

---

# Section I — Recovery Certification

## 45. Camera Restart

Recovery Time:

Status:

PASS / FAIL

---

## 46. Runtime Restart

Recovery Time:

Status:

PASS / FAIL

---

## 47. Replay Restart

Recovery Time:

Status:

PASS / FAIL

---

## 48. Model Reload

Recovery Time:

Status:

PASS / FAIL

---

## 49. Recovery Readiness

Production Ready:

YES / NO

Status:

PASS / FAIL

---

# Section J — Rollback Certification

## 50. Rollback Package

Exists:

YES / NO

Status:

PASS / FAIL

---

## 51. Rollback Procedure

Documented:

YES / NO

Verified:

YES / NO

Status:

PASS / FAIL

---

## 52. Known Good Configuration

Stored:

YES / NO

Versioned:

YES / NO

Status:

PASS / FAIL

---

## 53. Rollback Readiness

Production Ready:

YES / NO

Status:

PASS / FAIL

---

# Section K — Deployment Acceptance

## 54. Validation Summary

Validation Report:

PASS / FAIL

---

## 55. Performance Summary

Performance Report:

PASS / FAIL

---

## 56. Stress Summary

Stress Report:

PASS / FAIL

---

## 57. Recovery Summary

Recovery Report:

PASS / FAIL

---

## 58. Rollback Summary

Rollback Report:

PASS / FAIL

---

## 59. Overall Readiness

Camera Ready:

YES / NO

Runtime Ready:

YES / NO

Planner Ready:

YES / NO

Performance Ready:

YES / NO

Recovery Ready:

YES / NO

Rollback Ready:

YES / NO

---

## 60. Deployment Recommendation

NOT READY

READY FOR TESTING

READY FOR RC

READY FOR PRODUCTION

Select one.

---

# Section L — AI Agent Operating Manual

## 61. Deployment Workflow

Discovery
↓
Validation
↓
Performance
↓
Stress
↓
Recovery
↓
Rollback
↓
Certification
↓
Production

---

## 62. Reporting Rules

Never certify:

Production Ready

without:

Validation PASS

Performance PASS

Stress PASS

Recovery PASS

Rollback PASS

---

## 63. Required Artifacts

Attach:

validation_report.json

performance_report.json

deployment_inventory.json

latency_report.json

thermal_report.json

rollback_report.json

artifact_inventory.json

---

## 64. Production Gate

Deployment prohibited unless:

Camera PASS

VisionIPC PASS

Metadata PASS

Vision PASS

Policy PASS

Planner PASS

Performance PASS

Stress PASS

Recovery PASS

Rollback PASS

---

## 65. Release Classification

Development

Testing

Release Candidate

Production

Mark one.

---

## 66. Final Deployment Status

Repository:

Branch:

Commit:

Release Version:

Deployment Result:

PASS / FAIL

Production Certified:

YES / NO

Reviewer:

Date:

Notes:

---

## 67. Final Acceptance Checklist

Repository
[ ]

Camera
[ ]

VisionIPC
[ ]

DMA-BUF
[ ]

EGLImage
[ ]

OpenCL
[ ]

Metadata
[ ]

Vision RKNN
[ ]

Policy RKNN
[ ]

Planner
[ ]

Performance
[ ]

Stress
[ ]

Recovery
[ ]

Rollback
[ ]

Documentation
[ ]

Release Package
[ ]

Result:

PASS / FAIL

---

## 68. Production Certification Record

Certification ID:

Repository:

Release:

Commit:

Hardware:

Runtime:

Certification Result:

PASS / FAIL

Production Approved:

YES / NO

Approval Date:

Reviewer:

Signature:

Only PASS certifications may be considered production-ready releases.


<!-- END templates/deployment_report_template.md -->

---

## File: `templates/patch_template.md`

<!-- BEGIN templates/patch_template.md -->

# PATCH_TEMPLATE.MD (Authoritative Version)

# Engineering Specification + Patch Generation Specification + Validation Specification + Deployment Specification + AI Agent Operating Manual

Version: 3.0

Target Platforms:

* OpenPilot
* Sunnypilot
* FrogPilot
* OPKR
* KisaPilot

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Runtime:

* Tinygrad
* ONNX Runtime
* RKNN

Target Camera:

* IMX415
* RKISP
* VisionIPC
* DMA-BUF
* EGLImage

---

# Section A — Patch Engineering Specification

## 1. Objective

This document defines:

* patch generation rules
* patch validation rules
* patch review rules
* deployment rules
* rollback rules
* AI agent patch workflows

Goal:

Generate safe, repeatable, production-quality code changes for OpenPilot-derived repositories.

---

## 2. Patch Philosophy

A patch is not code.

A patch is:

Architecture Understanding
↓
Code Modification
↓
Validation
↓
Performance Verification
↓
Deployment

Without validation:

Patch = Unverified Change

---

## 3. Engineering Principles

Every patch must satisfy:

Correctness

Stability

Observability

Rollback Capability

Performance

Maintainability

Safety

---

## 4. Patch Lifecycle

Repository Discovery
↓
Architecture Analysis
↓
Patch Planning
↓
Implementation
↓
Validation
↓
Performance Testing
↓
Review
↓
Deployment

---

## 5. Patch Ownership

camera.md

owns camera modifications

visionipc.md

owns transport modifications

modeld.md

owns model pipeline modifications

rknn.md

owns runtime modifications

validation.md

owns correctness

performance.md

owns benchmarking

deployment.md

owns production release

patch_template.md

owns change generation

---

## 6. Patch Categories

Category A

Camera

Category B

VisionIPC

Category C

DMA-BUF

Category D

EGLImage

Category E

OpenCL

Category F

Modeld

Category G

Metadata

Category H

RKNN

Category I

Validation

Category J

Performance

Category K

Deployment

---

## 7. Patch Safety Levels

Level 1

Documentation

Level 2

Validation Tooling

Level 3

Runtime Integration

Level 4

Pipeline Modification

Level 5

Planner Impact

Level 6

Controls Impact

Higher level requires greater review.

---

## 8. Production Safety Rule

Never modify:

planner semantics

controlsd semantics

vehicle safety logic

unless explicitly required and separately validated.

---

## 9. Architecture Preservation Rule

Maintain:

Camera Geometry

Tensor Semantics

Metadata Semantics

Message Schemas

Planner Contracts

Unless explicitly migrating versions.

---

## 10. Repository Discovery Requirement

AI agent must discover:

Processes

Messages

Models

Metadata

Camera Pipeline

Runtime

Before generating code.

Discovery first.

Always.

---

# Section B — Repository Discovery Specification

## 11. Repository Inventory

Generate:

architecture_inventory.json

Contents:

Processes

Messages

Models

Metadata

Runtime

Validation Tools

---

## 12. Camera Discovery

Discover:

Camera Driver

Sensor

Format

Buffers

VisionIPC Integration

Generate:

camera_inventory.json

---

## 13. Runtime Discovery

Discover:

Tinygrad

ONNX

RKNN

Backend Selection

Generate:

runtime_inventory.json

---

## 14. Metadata Discovery

Locate:

Metadata Files

Versions

Hashes

Generate:

metadata_inventory.json

---

## 15. Planner Discovery

Discover:

Planner Inputs

Planner Outputs

Message Dependencies

Generate:

planner_inventory.json

---

## 16. Deployment Discovery

Discover:

Build System

Release Artifacts

Validation Reports

Generate:

deployment_inventory.json

---

# Section C — Patch Planning Specification

## 17. Patch Proposal

Every patch begins with:

Objective

Scope

Risk

Validation Plan

Rollback Plan

---

## 18. Scope Definition

Patch must define:

Files Modified

Files Added

Files Removed

Files Renamed

---

## 19. Modification Matrix

For every file:

Path

Reason

Expected Outcome

Validation Method

Rollback Method

---

## 20. Risk Assessment

Low

Medium

High

Critical

Risk must be documented.

---

## 21. Rollback Assessment

Every patch requires:

Rollback Procedure

Rollback Validation

Rollback Artifacts

---

## 22. Dependency Mapping

Patch must identify:

Runtime Dependencies

Metadata Dependencies

Message Dependencies

Build Dependencies

---

## 23. Acceptance Criteria

Patch must define:

Functional Success

Performance Success

Validation Success

Deployment Success

Before implementation begins.

---

# Section D — Patch Generation Specification

## 24. Diff Generation Rule

All patches must be generated as:

Unified Diff

Example:

diff --git a/file.py b/file.py

Never provide vague modification instructions.

---

## 25. Code Generation Rule

Generate:

Minimal Change

Maximum Compatibility

Preserve Existing Behavior

---

## 26. Backward Compatibility Rule

Patch must preserve:

Tinygrad fallback

Existing workflows

Existing deployment paths

unless explicitly deprecated.

---

## 27. Configuration Rule

New features must be:

Feature-gated

Environment-variable controlled

or

Configuration controlled.

---

## 28. Logging Rule

New runtime functionality must emit:

Errors

Warnings

Performance Metrics

Validation Metrics

---

## 29. Reporting Rule

Patch must generate:

Patch Report

Validation Report

Performance Report

Deployment Report

---

## 30. Production Readiness Rule

Patch is not complete until:

Validation PASS

Performance PASS

Deployment PASS

Rollback PASS

Status:

READY FOR REVIEW


<!-- END templates/patch_template.md -->

---

## File: `templates/performance_report_template.md`

<!-- BEGIN templates/performance_report_template.md -->

# PERFORMANCE_REPORT_TEMPLATE.MD (Authoritative Version)

# Engineering Specification + Performance Reporting Specification + Benchmarking Specification + Production Acceptance Specification + AI Agent Operating Manual

Version: 3.0

Target Platforms:

* OpenPilot
* Sunnypilot
* FrogPilot
* OPKR
* KisaPilot

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Runtime:

* Tinygrad
* ONNX Runtime
* RKNN

Target Camera:

* IMX415
* RKISP
* DMA-BUF
* VisionIPC
* EGLImage

---

# Section A — Performance Report Engineering Specification

## 1. Objective

This document defines:

* performance reporting
* latency measurement
* FPS measurement
* CPU measurement
* GPU measurement
* NPU measurement
* thermal measurement
* production acceptance criteria

Goal:

Provide a repeatable performance benchmark format across all OpenPilot-derived repositories.

---

## 2. Performance Philosophy

Performance is measured.

Not guessed.

Every reported number must originate from:

Instrumentation
↓
Measurement
↓
Documentation

---

## 3. Benchmark Hierarchy

Camera
↓
VisionIPC
↓
OpenCL
↓
Vision Model
↓
Policy Model
↓
Planner
↓
UI
↓
System

Each stage measured independently.

---

## 4. Report Metadata

Repository:

Fork:

Branch:

Commit:

Date:

Operator:

Hardware:

Runtime:

Camera:

Model Version:

Metadata Version:

Kernel Version:

---

## 5. Benchmark Scope

Select:

[ ]

Camera

[ ]

VisionIPC

[ ]

DMA-BUF

[ ]

EGLImage

[ ]

OpenCL

[ ]

Vision RKNN

[ ]

Policy RKNN

[ ]

Planner

[ ]

UI

[ ]

Thermals

[ ]

Memory

[ ]

Stress

---

# Section B — Hardware Benchmark Report

## 6. CPU Information

CPU:

Core Count:

A76 Count:

A55 Count:

Governor:

Affinity:

Scheduler:

---

## 7. GPU Information

GPU:

Driver:

OpenGL Version:

OpenCL Version:

---

## 8. NPU Information

Runtime:

RKNN Version:

Vision Core:

Policy Core:

Reserved Core:

---

## 9. Memory Information

RAM:

Available RAM:

Swap:

DMA-BUF Enabled:

---

## 10. System Information

OS:

Kernel:

Board:

Storage:

---

# Section C — Camera Performance Report

## 11. Sensor Benchmark

Sensor:

Resolution:

FPS:

Status:

PASS / FAIL

---

## 12. Capture Latency

Average:

Median:

95%:

99%:

Maximum:

---

## 13. Frame Drop Analysis

Frames Captured:

Frames Dropped:

Drop Rate:

---

## 14. V4L2 Performance

Buffer Type:

Buffer Count:

Average Capture Time:

---

## 15. DMA-BUF Performance

Enabled:

YES / NO

Average Gain:

Copy Reduction:

CPU Reduction:

---

## 16. Camera Summary

Result:

PASS / FAIL

---

# Section D — VisionIPC Performance Report

## 17. Stream Throughput

Road Stream FPS:

Wide Stream FPS:

Driver Stream FPS:

---

## 18. Transport Latency

Average:

Median:

95%:

99%:

Maximum:

---

## 19. Queue Analysis

Average Queue Depth:

Peak Queue Depth:

Drops:

---

## 20. VisionIPC Summary

Result:

PASS / FAIL

---

# Section E — OpenCL Performance Report

## 21. loadyuv.cl Benchmark

Average:

Median:

95%:

Maximum:

---

## 22. transform.cl Benchmark

Average:

Median:

95%:

Maximum:

---

## 23. Combined OpenCL Time

Average:

Target:

3–6 ms

Status:

PASS / FAIL

---

# Section F — Vision RKNN Performance Report

## 24. Vision Runtime

Runtime:

Core:

Threads:

---

## 25. Vision Inference

Average:

Median:

95%:

99%:

Maximum:

---

## 26. Vision Throughput

FPS:

Queue Delay:

Utilization:

---

## 27. Vision Acceptance

Target:

8–12 ms

Status:

PASS / FAIL

---

# Section G — Policy RKNN Performance Report

## 28. Policy Runtime

Runtime:

Core:

Threads:

---

## 29. Policy Inference

Average:

Median:

95%:

99%:

Maximum:

---

## 30. Policy Throughput

FPS:

Queue Delay:

Utilization:

---

## 31. Policy Acceptance

Target:

2–5 ms

Status:

PASS / FAIL

---

# Section H — Planner Performance Report

## 32. modelV2 Publish

Frequency:

Latency:

Drops:

---

## 33. Planner Frequency

Average:

Minimum:

Maximum:

---

## 34. Planner Latency

Average:

Median:

95%:

Maximum:

---

## 35. Planner Acceptance

Result:

PASS / FAIL

---

# Section I — UI Performance Report

## 36. UI Rendering Path

Mode:

CPU

GPU

DMA-BUF

EGLImage

---

## 37. Camera Preview Latency

Average:

Median:

95%:

Maximum:

---

## 38. Overlay Latency

Path Overlay:

Lane Overlay:

Road Edge Overlay:

---

## 39. GPU Utilization

Average:

Peak:

---

## 40. UI Acceptance

Result:

PASS / FAIL

---

# Section J — System Latency Report

## 41. Pipeline Latency

Camera:

VisionIPC:

OpenCL:

Vision:

Policy:

Planner:

UI:

---

## 42. End-to-End Latency

Camera → modelV2

Average:

95%:

Maximum:

---

## 43. Display Latency

Camera → UI

Average:

95%:

Maximum:

---

## 44. Production Targets

Mode 1

Baseline

18–30 ms

Camera → modelV2

Mode 2

DMA-BUF

15–27 ms

Mode 3

DMA-BUF + EGLImage

15–27 ms

Camera → modelV2

20–35 ms

Camera → UI

---

## 45. Latency Acceptance

PASS / FAIL

---

# Section K — Resource Utilization Report

## 46. CPU Utilization

Average:

Peak:

A76 Usage:

A55 Usage:

---

## 47. GPU Utilization

Average:

Peak:

---

## 48. NPU Utilization

Core 0:

Core 1:

Core 2:

---

## 49. Memory Usage

Average:

Peak:

Leaks:

---

## 50. Resource Acceptance

PASS / FAIL

---

# Section L — Thermal Report

## 51. CPU Temperature

Average:

Peak:

---

## 52. GPU Temperature

Average:

Peak:

---

## 53. NPU Temperature

Average:

Peak:

---

## 54. Thermal Throttling

Observed:

YES / NO

---

## 55. Thermal Acceptance

PASS / FAIL

---

# Section M — Stress Report

## 56. Test Duration

Duration:

Environment:

---

## 57. Stability Metrics

Crashes:

Frame Drops:

Inference Failures:

Restarts:

---

## 58. Memory Stability

Leaks:

Growth Rate:

---

## 59. Latency Stability

Average:

95%:

Drift:

---

## 60. Stress Acceptance

PASS / FAIL

---

# Section N — Comparative Benchmark Report

## 61. Baseline Runtime

Tinygrad:

Average:

---

## 62. Candidate Runtime

RKNN:

Average:

---

## 63. Improvement

Latency Gain:

FPS Gain:

CPU Reduction:

---

## 64. DMA-BUF Impact

Before:

After:

Gain:

---

## 65. EGLImage Impact

Before:

After:

Gain:

---

## 66. RGA Impact

Before:

After:

Gain:

---

# Section O — AI Agent Operating Manual

## 67. Benchmark Workflow

Discovery
↓
Camera Benchmark
↓
VisionIPC Benchmark
↓
OpenCL Benchmark
↓
Vision Benchmark
↓
Policy Benchmark
↓
Planner Benchmark
↓
UI Benchmark
↓
Thermal Benchmark
↓
Report Generation

---

## 68. Reporting Rules

Never report:

Performance Improvement

without measured baseline.

Every claim requires:

Metric

Method

Evidence

---

## 69. Artifact Requirements

Attach:

camera_performance.json

visionipc_performance.json

opencl_performance.json

vision_performance.json

policy_performance.json

planner_performance.json

ui_performance.json

thermal_report.json

latency_report.json

---

## 70. Production Acceptance

Required:

Camera PASS

VisionIPC PASS

Vision PASS

Policy PASS

Planner PASS

Latency PASS

Thermals PASS

Stress PASS

---

## 71. Final Performance Status

Repository:

Branch:

Commit:

Performance Result:

PASS / FAIL

Production Performance:

YES / NO

Reviewer:

Date:

---

## 72. Final Acceptance Checklist

Camera
[ ]

VisionIPC
[ ]

DMA-BUF
[ ]

EGLImage
[ ]

OpenCL
[ ]

Vision RKNN
[ ]

Policy RKNN
[ ]

Planner
[ ]

UI
[ ]

Latency
[ ]

CPU
[ ]

GPU
[ ]

NPU
[ ]

Memory
[ ]

Thermals
[ ]

Stress
[ ]

Result:

PASS / FAIL


<!-- END templates/performance_report_template.md -->

---

## File: `templates/validation_report_template.md`

<!-- BEGIN templates/validation_report_template.md -->

# VALIDATION_REPORT_TEMPLATE.MD (Authoritative Version)

# Engineering Specification + Validation Reporting Specification + Production Acceptance Specification + AI Agent Operating Manual

Version: 3.0

Target Platforms:

* OpenPilot
* Sunnypilot
* FrogPilot
* OPKR
* KisaPilot

Target Hardware:

* RK3588
* RK3588S
* Orange Pi 5
* Orange Pi 5 Plus

Target Runtime:

* Tinygrad
* ONNX Runtime
* RKNN

Target Camera:

* IMX415
* RKISP
* DMA-BUF
* VisionIPC

---

# Section A — Validation Report Engineering Specification

## 1. Objective

This template defines:

* validation report structure
* validation metrics
* acceptance criteria
* failure reporting
* AI-agent reporting requirements

Goal:

Produce repeatable validation reports across all OpenPilot-derived repositories.

---

## 2. Validation Philosophy

Validation is proof.

Not:

UI screenshots

Not:

Subjective judgement

Validation requires:

Measured Evidence
↓
Documented Results
↓
Acceptance Criteria
↓
PASS / FAIL

---

## 3. Validation Ownership

camera.md

owns camera validation

visionipc.md

owns transport validation

modeld.md

owns preprocessing validation

model_metadata.md

owns metadata validation

rknn.md

owns runtime validation

validation.md

owns validation methodology

validation_report_template.md

owns reporting format

---

## 4. Report Metadata

Repository:

Fork:

Branch:

Commit:

Date:

Operator:

Hardware:

Runtime:

Camera:

Models:

Metadata Version:

---

## 5. Validation Scope

Select:

[ ]

Camera

[ ]

VisionIPC

[ ]

DMA-BUF

[ ]

EGLImage

[ ]

OpenCL

[ ]

Modeld

[ ]

Metadata

[ ]

Vision Model

[ ]

Policy Model

[ ]

Planner

[ ]

Replay

[ ]

Performance

[ ]

Deployment

---

# Section B — Discovery Results

## 6. Repository Discovery

Generate:

architecture_inventory.json

Status:

PASS / FAIL

Notes:

---

## 7. Camera Discovery

Generate:

camera_inventory.json

Status:

PASS / FAIL

Notes:

---

## 8. Runtime Discovery

Generate:

runtime_inventory.json

Status:

PASS / FAIL

Notes:

---

## 9. Metadata Discovery

Generate:

metadata_inventory.json

Status:

PASS / FAIL

Notes:

---

## 10. Planner Discovery

Generate:

planner_inventory.json

Status:

PASS / FAIL

Notes:

---

# Section C — Camera Validation Report

## 11. Sensor Validation

Sensor:

Resolution:

FPS:

Status:

PASS / FAIL

---

## 12. RKISP Validation

Frames Generated:

Errors:

Status:

PASS / FAIL

---

## 13. V4L2 Validation

Format:

Buffer Type:

Status:

PASS / FAIL

---

## 14. NV12 Validation

Width:

Height:

Stride:

Buffer Size:

Status:

PASS / FAIL

---

## 15. DMA-BUF Validation

FD Import:

Lifetime:

Corruption:

Status:

PASS / FAIL

---

## 16. Intrinsics Validation

Focal Length:

Principal Point:

Resolution:

Status:

PASS / FAIL

---

## 17. Warp Validation

Transform Matrix:

Overlay Alignment:

Status:

PASS / FAIL

---

## 18. Camera Acceptance

Result:

PASS / FAIL

---

# Section D — VisionIPC Validation Report

## 19. Stream Validation

Road Camera:

Wide Camera:

Driver Camera:

Status:

PASS / FAIL

---

## 20. Timestamp Validation

Monotonic:

Latency:

Status:

PASS / FAIL

---

## 21. Frame Ordering Validation

Drops:

Duplicates:

Status:

PASS / FAIL

---

## 22. Replay Validation

Route:

Frames:

Result:

PASS / FAIL

---

## 23. VisionIPC Acceptance

Result:

PASS / FAIL

---

# Section E — Modeld Validation Report

## 24. Tensor Validation

Input Shape:

Layout:

Dtype:

Status:

PASS / FAIL

---

## 25. Tensor Statistics

Min:

Max:

Mean:

Std:

Status:

PASS / FAIL

---

## 26. Tensor Reconstruction

Crop:

Warp:

Alignment:

Status:

PASS / FAIL

---

## 27. Metadata Validation

Inputs:

Outputs:

Slices:

Status:

PASS / FAIL

---

## 28. Hidden State Validation

Shape:

Persistence:

Status:

PASS / FAIL

---

## 29. Modeld Acceptance

Result:

PASS / FAIL

---

# Section F — RKNN Validation Report

## 30. Vision Validation

Reference Runtime:

Candidate Runtime:

Correlation:

Cosine Similarity:

Relative MAE:

Status:

PASS / FAIL

---

## 31. Policy Validation

Reference Runtime:

Candidate Runtime:

Correlation:

Cosine Similarity:

Relative MAE:

Status:

PASS / FAIL

---

## 32. Core Assignment Validation

Vision Core:

Policy Core:

Status:

PASS / FAIL

---

## 33. Runtime Stability

Crashes:

Inference Errors:

Status:

PASS / FAIL

---

## 34. RKNN Acceptance

Result:

PASS / FAIL

---

# Section G — Planner Validation Report

## 35. modelV2 Validation

Schema:

Frequency:

Units:

Status:

PASS / FAIL

---

## 36. Planner Health

Alive:

Stable:

Responsive:

Status:

PASS / FAIL

---

## 37. Overlay Validation

Path:

Lane:

Road Edge:

Lead Vehicle:

Status:

PASS / FAIL

---

## 38. Planner Acceptance

Result:

PASS / FAIL

---

# Section H — System Validation Report

## 39. Latency Validation

Camera:

VisionIPC:

OpenCL:

Vision:

Policy:

Planner:

UI:

Total:

Status:

PASS / FAIL

---

## 40. FPS Validation

Average:

Minimum:

Maximum:

95%:

99%:

Status:

PASS / FAIL

---

## 41. Memory Validation

RSS:

Peak RSS:

Leaks:

Status:

PASS / FAIL

---

## 42. Thermal Validation

CPU:

GPU:

NPU:

Status:

PASS / FAIL

---

## 43. Stress Validation

Duration:

Crashes:

Drops:

Status:

PASS / FAIL

---

## 44. Recovery Validation

Camera Restart:

Runtime Restart:

Replay Restart:

Status:

PASS / FAIL

---

## 45. System Acceptance

Result:

PASS / FAIL

---

# Section I — Failure Analysis

## 46. Failure Summary

Failures:

Root Cause:

Impact:

Severity:

Low / Medium / High / Critical

---

## 47. Recommended Fixes

Fix 1:

Fix 2:

Fix 3:

---

## 48. Revalidation Requirements

Required Tests:

Expected Outcome:

---

# Section J — AI Agent Operating Manual

## 49. Report Generation Workflow

Discovery
↓
Camera Validation
↓
VisionIPC Validation
↓
Modeld Validation
↓
Metadata Validation
↓
RKNN Validation
↓
Planner Validation
↓
System Validation
↓
Report Generation

---

## 50. Reporting Rules

Never report:

PASS

without evidence.

Every section requires:

Metrics

Logs

Artifacts

Validation outputs.

---

## 51. Artifact Requirements

Attach:

camera_inventory.json

visionipc_inventory.json

metadata_inventory.json

tensor_validation.json

vision_validation.json

policy_validation.json

latency_report.json

thermal_report.json

---

## 52. Production Gate

Validation report cannot PASS unless:

Camera PASS

VisionIPC PASS

Modeld PASS

Metadata PASS

Vision PASS

Policy PASS

Planner PASS

System PASS

---

## 53. Final Validation Status

Repository:

Branch:

Commit:

Validation Result:

PASS / FAIL

Production Ready:

YES / NO

Reviewer:

Date:

Notes:

---

## 54. Final Acceptance Checklist

Camera
[ ]

VisionIPC
[ ]

DMA-BUF
[ ]

EGLImage
[ ]

OpenCL
[ ]

Metadata
[ ]

Modeld
[ ]

Vision RKNN
[ ]

Policy RKNN
[ ]

Planner
[ ]

Replay
[ ]

Latency
[ ]

Memory
[ ]

Thermals
[ ]

Recovery
[ ]

Result:

PASS / FAIL


<!-- END templates/validation_report_template.md -->


---

# Raw Attachment: Step-by-Step Under-30ms RK3588S RKNN Guide

Source: pasted user attachment, 2026-06-25.
Status: raw reference data; timing and implementation-status claims must be verified against current source/hardware before use.

<!-- BEGIN step-by-step-under-30ms-rk3588s-rknn-guide -->

# Step-by-Step: Make sunnypilot-pc Run Under 30ms on Orange Pi 5 (RK3588S RKNN NPU)

> **Repo:** `/home/d/sunnypilot-pc`
> **Target:** Vision ≈ 10ms · Policy ≈ 5ms · Total modeld ≈ 20–22ms · **One road camera only**
> **Hardware:** Orange Pi 5 / Orange Pi 5 Plus (RK3588S — same NPU as RK3588)
> **Do NOT use wide camera. Do NOT use driver camera. Road camera only.**

---

## Instructions for AI Assistants Implementing This Guide

> **READ THIS BEFORE MAKING ANY CHANGES.**
>
> **Rule: Ask the user before every step. Do not implement multiple steps at once.**
>
> For each step below, follow this exact workflow:
> 1. Tell the user what you are about to do and which file will change
> 2. Ask: *"Shall I proceed with this step?"*
> 3. Wait for confirmation before making any edits
> 4. After completing the step, confirm it is done and ask: *"Ready for the next step?"*
>
> **Never skip ahead. Never batch steps. One step at a time.**

---

## Implementation Status

| Step | What | File | Status |
|------|------|------|--------|
| Step 1 | Convert ONNX → RKNN models on a PC | `selfdrive/modeld/models/*.rknn` | ⏳ **User must do this manually** |
| Step 2 | Create RKNN runner | `selfdrive/modeld/runners/rknn_runner.py` | ✅ Already in repo |
| Step 3 | Patch inference loop | `selfdrive/modeld/modeld.py` | ✅ Already in repo |
| Step 4 | Set camera env vars + auto-detect | `launch_chffrplus.sh` | ✅ Already in repo |
| Step 5 | Skip tinygrad build when RKNN present | `selfdrive/modeld/SConscript` | ✅ Already in repo |
| Step 6 | Show NPU timing in UI (top-right) | `selfdrive/ui/qt/onroad/annotated_camera.cc` | ✅ Already in repo |
| Step 7 | Build | run `scons -j$(nproc)` | ⏳ Run after Step 1 |
| Step 8 | Run and verify | run `sudo bash launch_openpilot.sh` | ⏳ Run after Step 7 |

> **If re-implementing from scratch** (repo was reset): every step has exact Find/Replace blocks below.
> Ask the user before each one.

---

## Confirmed Speed on RK3588S (Orange Pi 5 with IMX415)

| Stage | Time |
|-------|------|
| IMX415 MIPI CSI capture (RKISP → V4L2 → OpenCV) | ~6ms |
| Mali OpenCL GPU preprocessing (loadyuv + transform) | ~5ms |
| Vision model — NPU Core 0 (exclusive) | ~10ms |
| Policy model — NPU Core 1 | ~5ms |
| Publish modelV2 via msgq | ~1ms |
| **Total end-to-end** | **~27ms ✅ under 30ms** |

**Comma 3X runs at ~26–31ms. This setup is essentially the same speed.**
The 3ms gap vs Comma 3X is the OpenCV BGR→NV12 round-trip (explained in Timing Budget section).

---

## Part 0 — Install the Repo (Start Here)

Do this once on the Orange Pi 5 before anything else.

### 0.1 — System requirements

- **OS:** Ubuntu 24.04 LTS (64-bit, aarch64)
- **Python:** 3.11 (required — the project pins `>= 3.11, < 3.13`)
- **RAM:** 8 GB minimum
- **Storage:** 20 GB free
- **Internet:** required for clone and pip

Verify your Python version:
```bash
python3 --version
# Must print: Python 3.11.x
```

### 0.2 — Install system dependencies

```bash
cd /home/d/sunnypilot-pc
bash tools/install_ubuntu_dependencies.sh
```

This installs: build tools (clang, gcc, scons), Qt5, OpenCL headers, capnp, ffmpeg, libusb, and all other C++ build dependencies.

### 0.3 — Install Mali OpenCL driver (required for GPU preprocessing)

The `install_ubuntu_dependencies.sh` installs the OpenCL ICD loader but NOT the Mali GPU driver. Install it now:

```bash
# Option A — pocl (CPU-based OpenCL, works but slower preprocessing)
sudo apt install pocl-opencl-icd

# Option B — Mali vendor driver (true GPU OpenCL, faster preprocessing ~5ms)
# Download the Mali-G610 userspace driver for Ubuntu 24.04 aarch64 from:
# https://developer.arm.com/downloads/-/mali-drivers/utgard-kernel
# Then install:
sudo dpkg -i mali-g610-<version>.deb
# Verify it registered:
ls /etc/OpenCL/vendors/
# Should show mali.icd or similar
```

For the NPU (RKNN) path the Mali driver is only needed for image preprocessing (5ms). Either option works.

### 0.4 — Clone the repo with submodules

```bash
git clone https://github.com/<your-fork>/sunnypilot-pc.git /home/d/sunnypilot-pc
cd /home/d/sunnypilot-pc
git submodule update --init --recursive
```

This pulls in: `msgq`, `opendbc`, `rednose`, `tinygrad`, `teleoprtc`, `panda`, `cereal`.

### 0.5 — Create Python virtual environment and install Python dependencies

```bash
cd /home/d/sunnypilot-pc
python3 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install -e ".[testing]"
# or if that fails:
pip install -r requirements.txt
```

Key packages installed: `numpy`, `onnx`, `onnxruntime`, `scons`, `Cython`, `pycapnp`, `tinygrad`, `av`, `cv2`, `setproctitle`.

### 0.6 — Install panda Python library

```bash
cd panda
pip install -e .
cd ..
```

### 0.7 — Build the C++ code

```bash
cd /home/d/sunnypilot-pc
source .venv/bin/activate

scons -j$(nproc)
```

This compiles:
- `selfdrive/modeld/models/commonmodel_pyx.so` (OpenCL image preprocessing)
- `selfdrive/modeld/models/driving_vision_tinygrad.pkl` (~30–60 min — tinygrad compiles the ONNX to GPU kernels)
- `selfdrive/modeld/models/driving_policy_tinygrad.pkl` (same)
- All C++ daemons and Qt UI

> **Note:** After the RKNN changes in Part 1–5 of this guide, the tinygrad `.pkl` compile will be skipped automatically when `.rknn` files are present. But for the first build you may not have them yet — let it build fully once.

### 0.8 — Verify the build succeeded

```bash
ls selfdrive/modeld/models/
# Must show:
#   driving_vision.onnx
#   driving_policy.onnx
#   driving_vision_tinygrad.pkl   ← tinygrad compiled model
#   driving_policy_tinygrad.pkl   ← tinygrad compiled model
#   driving_vision_metadata.pkl
#   driving_policy_metadata.pkl
#   commonmodel_pyx.so            ← C++ OpenCL preprocessing

ls selfdrive/modeld/models/commonmodel_pyx.so
# Must exist — if missing, the build failed
```

### 0.9 — Install panda udev rules (for USB panda connection)

```bash
bash panda/drivers/linux/install.sh
```

### 0.10 — Quick smoke test (before RKNN changes)

```bash
source .venv/bin/activate
USE_WEBCAM=1 NO_DM=1 ROAD_CAM=0 python3 system/manager/manager.py
```

Connect your road camera to `/dev/video0` first. The UI should appear and show the camera feed. If this works, the base install is good. Stop it with Ctrl-C and continue to Part 1 below to add RKNN.

---

## How This Works (Read First)

Currently this repo uses **tinygrad + OpenCL on Mali-G610 GPU** for AI inference:
- Vision model: ~50–150ms (GPU, tinygrad)
- Policy model: ~10–20ms (GPU, tinygrad)
- Total: ~80–200ms per frame

The RK3588S has a **dedicated 3-core NPU (6 TOPS)** that runs AI 10× faster:
- Vision model on **NPU Core 0** (exclusive): **~10ms**
- Policy model on **NPU Core 1**: **~5ms**
- GPU preprocessing (Mali OpenCL, **unchanged**): **~5ms**
- Total: **~22ms — well under 30ms**

The Mali GPU still does image preprocessing (YUV conversion + affine warp). That code is unchanged.
Only the inference calls switch from tinygrad to RKNN.

---

## Files You Will Change

### Does `system/` need any changes?

**No. Nothing in `system/` needs to change.**

Here is why each `system/` subfolder is irrelevant to this task:

| `system/` folder | What it does | Touched? |
|-----------------|-------------|----------|
| `system/hardware/__init__.py` | Detects TICI vs PC. We use `os.path.exists('/dev/rknpu0')` inside modeld itself — no hardware flag change needed | **No** |
| `system/camerad/` | Native MIPI CSI camera daemon (comma/TICI only). Not used — we use `USE_WEBCAM=1` (webcamerad) | **No** |
| `system/manager/process_config.py` | Process routing. `USE_WEBCAM=1` env var already routes to `tools/webcam/camerad.py`. RKNN runs inside `modeld` (the stock process) — no new process needed | **No** |
| `system/hardware/hw.py` | Hardware paths, GPU % reporting. Not relevant to NPU | **No** |
| All other `system/` | Logging, sensors, UI, GPS, cellular — none of these touch AI inference | **No** |

The key insight: **RKNN replaces code inside `modeld.py` only**. The system layer does not know or care what inference engine `modeld` uses internally.

---

### Where to Place the .rknn Model Files

**Both files go into the same folder as the existing `.onnx` files:**

```
selfdrive/modeld/models/          ← THIS folder
├── driving_vision.onnx           ← already exists
├── driving_policy.onnx           ← already exists
├── dmonitoring_model.onnx        ← already exists
├── driving_vision.rknn           ← YOU ADD THIS (converted from driving_vision.onnx)
└── driving_policy.rknn           ← YOU ADD THIS (converted from driving_policy.onnx)
```

**Full absolute path on the Orange Pi 5:**
```
/home/d/sunnypilot-pc/selfdrive/modeld/models/driving_vision.rknn
/home/d/sunnypilot-pc/selfdrive/modeld/models/driving_policy.rknn
```

This is where `modeld.py` looks for them:
```python
VISION_RKNN_PATH = str(Path(__file__).parent / 'models/driving_vision.rknn')
POLICY_RKNN_PATH = str(Path(__file__).parent / 'models/driving_policy.rknn')
# __file__ = selfdrive/modeld/modeld.py
# .parent  = selfdrive/modeld/
# result   = selfdrive/modeld/models/driving_vision.rknn  ✓
```

---

### Complete File Change List (all folders)

| File | Folder | Action |
|------|--------|--------|
| `selfdrive/modeld/models/driving_vision.rknn` | `selfdrive/` | **NEW** — place converted model here |
| `selfdrive/modeld/models/driving_policy.rknn` | `selfdrive/` | **NEW** — place converted model here |
| `selfdrive/modeld/runners/rknn_runner.py` | `selfdrive/` | **NEW FILE** — create RKNN wrapper |
| `selfdrive/modeld/modeld.py` | `selfdrive/` | **EDIT** — swap tinygrad → RKNN inference |
| `selfdrive/modeld/SConscript` | `selfdrive/` | **EDIT** — skip tinygrad compile on RKNN device |
| `launch_chffrplus.sh` | repo root | **EDIT** — single camera env vars |
| `system/` (entire folder) | `system/` | **Nothing — no changes needed** |

---

## What the modeld.py Changes Actually Do

### "Replace tinygrad inference calls with RKNN"

Right now `modeld.py` runs the AI models like this:
```python
self.vision_output = self.vision_run(**self.vision_inputs).numpy().flatten()
#                    ^^^ tinygrad — runs on Mali GPU — takes 50–150ms
```

The change swaps that out for:
```python
vision_rknn_outputs = self.vision_rknn.infer(vision_numpy_inputs)
#                     ^^^ RKNN — runs on dedicated NPU Core 0 — takes ~10ms
```

The Mali GPU already does image pre-processing (crop / warp / YUV conversion) — that part stays completely untouched. Only the actual AI inference (the "thinking" step) moves from GPU → NPU.

### "A76 CPU pinning + SCHED_FIFO"

The RK3588S has **8 CPU cores** — 4 fast A76 cores (2.4 GHz) and 4 slow A55 cores (1.8 GHz). By default the OS can run `modeld` on any of those 8 cores randomly.

**CPU pinning** forces `modeld` to always run on the 4 fast A76 cores:
```python
os.sched_setaffinity(0, {4, 5, 6, 7})   # cores 4-7 = A76 on Orange Pi 5
```

**SCHED_FIFO** is a Linux real-time scheduler mode. Normally the OS can pause any process mid-run to do something else. With `SCHED_FIFO priority 54`, the OS will **not interrupt** `modeld` once it starts running a frame — it runs to completion first. This eliminates random latency spikes where a frame takes 40ms instead of 22ms because something else grabbed the CPU for a moment.

Together they guarantee: **fast core + no interruptions = consistent 22ms every frame**, not 22ms average with occasional 50ms spikes.

---

## Prerequisites

### P1 — Verify the NPU Device Node Exists

```bash
ls -la /dev/rknpu*
```

Expected output:
```
crw-rw---- 1 root video 10, 56 ... /dev/rknpu0
```

If it is missing, the NPU driver is not loaded. Fix: install Rockchip's Ubuntu image with NPU support, or install `rknpu2` kernel module from Rockchip's BSP kernel.

### P2 — Install rknn-toolkit-lite2 on the Orange Pi 5

```bash
pip install rknn-toolkit-lite2
```

Verify:
```python
python3 -c "from rknnlite.api import RKNNLite; print('RKNN OK')"
```

If the pip package is not found, install from Rockchip's GitHub release wheel:
```bash
# Find the correct wheel for aarch64 Python 3.10/3.11 at:
# https://github.com/airockchip/rknn-toolkit2/tree/master/rknn_toolkit_lite2/packages
pip install rknn_toolkit_lite2-*.whl
```

### P3 — Install rknn-toolkit2 on a PC (for ONNX → RKNN conversion only)

This step runs on **a separate x86 Linux PC**, not on the Orange Pi 5.

```bash
# On PC (x86 Linux):
pip install rknn-toolkit2
```

Or from Rockchip's release:
```bash
# https://github.com/airockchip/rknn-toolkit2/tree/master/rknn-toolkit2/packages
pip install rknn_toolkit2-*.whl
```

---

## Step 1 — Convert ONNX Models to RKNN Format

**Run this on your PC (x86 Linux). Not on the Orange Pi 5.**

### Step 1a — Check Input Shapes of the ONNX Models

First, inspect what input shapes the ONNX models expect. Run on the PC inside the repo:

```bash
cd /home/d/sunnypilot-pc

python3 selfdrive/modeld/get_model_metadata.py \
    selfdrive/modeld/models/driving_vision.onnx
# Saves: selfdrive/modeld/models/driving_vision_metadata.pkl

python3 selfdrive/modeld/get_model_metadata.py \
    selfdrive/modeld/models/driving_policy.onnx
# Saves: selfdrive/modeld/models/driving_policy_metadata.pkl
```

Then print the shapes:
```python
import pickle

with open('selfdrive/modeld/models/driving_vision_metadata.pkl', 'rb') as f:
    m = pickle.load(f)
print("Vision inputs:", m['input_shapes'])
# Expected: {'input_imgs': (1, 12, 128, 256), 'big_input_imgs': (1, 12, 128, 256)}

with open('selfdrive/modeld/models/driving_policy_metadata.pkl', 'rb') as f:
    m = pickle.load(f)
print("Policy inputs:", m['input_shapes'])
# Expected keys: desire, traffic_convention, lateral_control_params,
#                prev_desired_curv, features_buffer
# Write these shapes down — you need them for the conversion script.
```

### Step 1b — Convert driving_vision.onnx to .rknn

Create this script on the PC. Save it anywhere (not in the repo). Run it once.

```python
# File: convert_vision.py (run on PC, not Orange Pi 5)
from rknn.api import RKNN

rknn = RKNN(verbose=False)

# Configure for RK3588S (same platform string as RK3588)
rknn.config(
    target_platform='rk3588',
    optimization_level=3,
)

# Load the ONNX model
# Adjust path to your actual repo location on the PC
ret = rknn.load_onnx(
    model='selfdrive/modeld/models/driving_vision.onnx',
    input_size_list=[[1, 12, 128, 256], [1, 12, 128, 256]],
    # Two inputs: input_imgs and big_input_imgs, both same shape.
    # When running single camera, both will receive the same road frame.
)
assert ret == 0, "load_onnx failed"

# Build without quantization (FP16 — no calibration data needed)
# Use do_quantization=True + calibration_dataset for INT8 (faster but needs data)
ret = rknn.build(do_quantization=False)
assert ret == 0, "build failed"

# Export
ret = rknn.export_rknn('selfdrive/modeld/models/driving_vision.rknn')
assert ret == 0, "export failed"

rknn.release()
print("Done: driving_vision.rknn")
```

Run it:
```bash
cd /home/d/sunnypilot-pc
python3 convert_vision.py
```

### Step 1c — Convert driving_policy.onnx to .rknn

The policy model has multiple inputs. Their order MUST match the ONNX model graph input order (which `input_shapes` dict preserves — Python 3.7+ dicts are ordered).

```python
# File: convert_policy.py (run on PC, not Orange Pi 5)
import pickle
from rknn.api import RKNN

# Load the actual input shapes from metadata
with open('selfdrive/modeld/models/driving_policy_metadata.pkl', 'rb') as f:
    meta = pickle.load(f)

input_size_list = [list(shape) for shape in meta['input_shapes'].values()]
print("Policy input order and shapes:")
for name, shape in meta['input_shapes'].items():
    print(f"  {name}: {shape}")

rknn = RKNN(verbose=False)
rknn.config(
    target_platform='rk3588',
    optimization_level=3,
)

ret = rknn.load_onnx(
    model='selfdrive/modeld/models/driving_policy.onnx',
    input_size_list=input_size_list,
)
assert ret == 0, "load_onnx failed"

ret = rknn.build(do_quantization=False)
assert ret == 0, "build failed"

ret = rknn.export_rknn('selfdrive/modeld/models/driving_policy.rknn')
assert ret == 0, "export failed"

rknn.release()
print("Done: driving_policy.rknn")
```

Run it:
```bash
python3 convert_policy.py
```

### Step 1d — Place RKNN Model Files

After conversion, these two files must exist on the Orange Pi 5 at:
```
selfdrive/modeld/models/driving_vision.rknn
selfdrive/modeld/models/driving_policy.rknn
```

If you converted on a separate PC, copy to the device:
```bash
# From PC → Orange Pi 5 (replace <OPI5_IP> with device IP)
scp selfdrive/modeld/models/driving_vision.rknn \
    orangepi@<OPI5_IP>:/home/d/sunnypilot-pc/selfdrive/modeld/models/

scp selfdrive/modeld/models/driving_policy.rknn \
    orangepi@<OPI5_IP>:/home/d/sunnypilot-pc/selfdrive/modeld/models/
```

Verify on Orange Pi 5:
```bash
ls -lh /home/d/sunnypilot-pc/selfdrive/modeld/models/*.rknn
# Should show both files, each several MB
```

---

## Step 2 — Create the RKNN Runner

**On Orange Pi 5. Create this NEW file:**

**File:** `selfdrive/modeld/runners/rknn_runner.py`
(The `runners/` folder already exists — it currently only has `tinygrad_helpers.py`.)

```python
# selfdrive/modeld/runners/rknn_runner.py
#
# RKNN NPU runner for Orange Pi 5 (RK3588S).
# Replaces tinygrad inference for vision (~10ms on Core 0)
# and policy (~5ms on Core 1).
#
# Requires: pip install rknn-toolkit-lite2

import numpy as np
from rknnlite.api import RKNNLite


class RKNNRunner:
    """
    Wraps RKNNLite for a single model.
    Create one instance per model. Keep alive for the process lifetime.
    """

    def __init__(self, model_path: str, npu_core: int = RKNNLite.NPU_CORE_0):
        """
        Args:
            model_path: Absolute path to the .rknn file.
            npu_core:   Which NPU core to pin this model to:
                          RKNNLite.NPU_CORE_0  -> vision (exclusive, ~10ms)
                          RKNNLite.NPU_CORE_1  -> policy (~5ms)
                          RKNNLite.NPU_CORE_AUTO -> shared (not recommended)
        """
        self.rknn = RKNNLite()

        ret = self.rknn.load_rknn(model_path)
        assert ret == 0, f"[RKNNRunner] Failed to load model: {model_path}"

        ret = self.rknn.init_runtime(core_mask=npu_core)
        assert ret == 0, f"[RKNNRunner] Failed to init runtime (core={npu_core})"

        print(f"[RKNNRunner] Loaded {model_path} pinned to NPU core mask={npu_core}")

    def infer(self, inputs: list) -> list:
        """
        Run inference on the NPU.

        Args:
            inputs: List of numpy arrays in the same order as the ONNX model inputs.
                    Types must match what the model was compiled with:
                      vision inputs  -> np.uint8
                      policy inputs  -> np.float32

        Returns:
            List of numpy arrays (model outputs). outputs[0] is the primary output.
        """
        ret = self.rknn.inputs_set(inputs)
        assert ret == 0, "[RKNNRunner] inputs_set failed"

        ret = self.rknn.run()
        assert ret == 0, "[RKNNRunner] run failed"

        return self.rknn.outputs_get()

    def release(self):
        """Call at shutdown to free NPU resources."""
        self.rknn.release()
```

---

## Step 3 — Edit modeld.py

**File:** `selfdrive/modeld/modeld.py`
**Full path:** `/home/d/sunnypilot-pc/selfdrive/modeld/modeld.py`

Make exactly **4 changes** to this file. Each change is shown with the lines before and after so you can locate it precisely.

---

### Change 3a — Replace the top-of-file imports

**Find this block (lines 1–11, exactly as shown):**

```python
#!/usr/bin/env python3
import os
from openpilot.system.hardware import TICI
from tinygrad.tensor import Tensor
from tinygrad.dtype import dtypes
if TICI:
  from openpilot.selfdrive.modeld.runners.tinygrad_helpers import qcom_tensor_from_opencl_address
  os.environ['QCOM'] = '1'
else:
  os.environ['GPU'] = '1'
import time
```

**Replace with:**

```python
#!/usr/bin/env python3
import os
import ctypes
from openpilot.system.hardware import TICI

# ── RKNN NPU path (Orange Pi 5 / RK3588S) ────────────────────────────────────
# USE_RKNN is True when the RK3588(S) NPU device is present AND we are not on
# Comma TICI hardware. Falls back to tinygrad OpenCL if .rknn files are missing.
USE_RKNN = os.path.exists('/dev/rknpu0') and not TICI
if USE_RKNN:
  # Keep GPU=1 so Mali OpenCL image preprocessing (loadyuv + transform) still works.
  # The NPU handles only the AI inference. GPU handles only image prep.
  os.environ['GPU'] = '1'
  from openpilot.selfdrive.modeld.runners.rknn_runner import RKNNRunner
  from rknnlite.api import RKNNLite
else:
  from tinygrad.tensor import Tensor
  from tinygrad.dtype import dtypes
  if TICI:
    from openpilot.selfdrive.modeld.runners.tinygrad_helpers import qcom_tensor_from_opencl_address
    os.environ['QCOM'] = '1'
  else:
    os.environ['GPU'] = '1'
import time
```

---

### Change 3b — Add RKNN model path constants

**Find this block (after the imports, search for VISION_PKL_PATH):**

```python
VISION_PKL_PATH = Path(__file__).parent / 'models/driving_vision_tinygrad.pkl'
POLICY_PKL_PATH = Path(__file__).parent / 'models/driving_policy_tinygrad.pkl'
VISION_METADATA_PATH = Path(__file__).parent / 'models/driving_vision_metadata.pkl'
POLICY_METADATA_PATH = Path(__file__).parent / 'models/driving_policy_metadata.pkl'
```

**Replace with (add 2 lines at the end of this block):**

```python
VISION_PKL_PATH = Path(__file__).parent / 'models/driving_vision_tinygrad.pkl'
POLICY_PKL_PATH = Path(__file__).parent / 'models/driving_policy_tinygrad.pkl'
VISION_METADATA_PATH = Path(__file__).parent / 'models/driving_vision_metadata.pkl'
POLICY_METADATA_PATH = Path(__file__).parent / 'models/driving_policy_metadata.pkl'

# RKNN model files (placed in same models/ directory — see step.md Step 1)
VISION_RKNN_PATH = str(Path(__file__).parent / 'models/driving_vision.rknn')
POLICY_RKNN_PATH = str(Path(__file__).parent / 'models/driving_policy.rknn')
```

---

### Change 3c — Load RKNN models instead of tinygrad .pkl files

**Inside the `ModelState.__init__` method, find this block:**

```python
    with open(VISION_PKL_PATH, "rb") as f:
      self.vision_run = pickle.load(f)

    with open(POLICY_PKL_PATH, "rb") as f:
      self.policy_run = pickle.load(f)
```

**Replace with:**

```python
    if USE_RKNN:
      # Load vision model pinned to NPU Core 0 (exclusive — no other model shares it)
      # Load policy model pinned to NPU Core 1
      self.vision_rknn = RKNNRunner(VISION_RKNN_PATH, npu_core=RKNNLite.NPU_CORE_0)
      self.policy_rknn = RKNNRunner(POLICY_RKNN_PATH, npu_core=RKNNLite.NPU_CORE_1)
      cloudlog.warning("[RKNN] vision on NPU Core 0, policy on NPU Core 1")
    else:
      with open(VISION_PKL_PATH, "rb") as f:
        self.vision_run = pickle.load(f)

      with open(POLICY_PKL_PATH, "rb") as f:
        self.policy_run = pickle.load(f)
```

---

### Change 3d — Replace the inference calls inside ModelState.run

**Inside `ModelState.run`, find this block (search for `if TICI:` inside the run method):**

```python
    if TICI:
      # The imgs tensors are backed by opencl memory, only need init once
      for key in imgs_cl:
        if key not in self.vision_inputs:
          self.vision_inputs[key] = qcom_tensor_from_opencl_address(imgs_cl[key].mem_address, self.vision_input_shapes[key], dtype=dtypes.uint8)
    else:
      for key in imgs_cl:
        frame_input = self.frames[key].buffer_from_cl(imgs_cl[key]).reshape(self.vision_input_shapes[key])
        self.vision_inputs[key] = Tensor(frame_input, dtype=dtypes.uint8).realize()

    if prepare_only:
      return None

    self.vision_output = self.vision_run(**self.vision_inputs).numpy().flatten()
    vision_outputs_dict = self.parser.parse_vision_outputs(self.slice_outputs(self.vision_output, self.vision_output_slices))

    self.full_features_buffer[0,:-1] = self.full_features_buffer[0,1:]
    self.full_features_buffer[0,-1] = vision_outputs_dict['hidden_state'][0, :]
    self.numpy_inputs['features_buffer'][:] = self.full_features_buffer[0, self.temporal_idxs]

    self.policy_output = self.policy_run(**self.policy_inputs).numpy().flatten()
```

**Replace with:**

```python
    if USE_RKNN:
      # GPU (Mali OpenCL) → CPU numpy copy (~1ms per input).
      # USB webcam does not support DMA-BUF zero-copy, so this copy is unavoidable.
      # vision model takes 2 inputs: input_imgs + big_input_imgs (both uint8).
      # With one camera (NO WIDE_CAM), both receive the same road frame.
      vision_numpy_inputs = [
        self.frames[key].buffer_from_cl(imgs_cl[key]).reshape(self.vision_input_shapes[key]).astype(np.uint8)
        for key in self.vision_input_shapes.keys()
        if key in imgs_cl
      ]
    elif TICI:
      # The imgs tensors are backed by opencl memory, only need init once
      for key in imgs_cl:
        if key not in self.vision_inputs:
          self.vision_inputs[key] = qcom_tensor_from_opencl_address(imgs_cl[key].mem_address, self.vision_input_shapes[key], dtype=dtypes.uint8)
    else:
      for key in imgs_cl:
        frame_input = self.frames[key].buffer_from_cl(imgs_cl[key]).reshape(self.vision_input_shapes[key])
        self.vision_inputs[key] = Tensor(frame_input, dtype=dtypes.uint8).realize()

    if prepare_only:
      return None

    if USE_RKNN:
      # ── Vision inference: NPU Core 0, ~10ms ───────────────────────────────
      vision_rknn_outputs = self.vision_rknn.infer(vision_numpy_inputs)
      self.vision_output = vision_rknn_outputs[0].flatten().astype(np.float32)
    else:
      self.vision_output = self.vision_run(**self.vision_inputs).numpy().flatten()

    vision_outputs_dict = self.parser.parse_vision_outputs(self.slice_outputs(self.vision_output, self.vision_output_slices))

    self.full_features_buffer[0,:-1] = self.full_features_buffer[0,1:]
    self.full_features_buffer[0,-1] = vision_outputs_dict['hidden_state'][0, :]
    self.numpy_inputs['features_buffer'][:] = self.full_features_buffer[0, self.temporal_idxs]

    if USE_RKNN:
      # ── Policy inference: NPU Core 1, ~5ms ────────────────────────────────
      # Build policy inputs as an ORDERED list matching the ONNX model input order.
      # The policy_input_shapes dict preserves insertion order (Python 3.7+).
      policy_numpy_inputs = [
        self.numpy_inputs[key].astype(np.float32)
        for key in self.policy_input_shapes.keys()
        if key in self.numpy_inputs
      ]
      policy_rknn_outputs = self.policy_rknn.infer(policy_numpy_inputs)
      self.policy_output = policy_rknn_outputs[0].flatten().astype(np.float32)
    else:
      self.policy_output = self.policy_run(**self.policy_inputs).numpy().flatten()
```

---

### Change 3e — Pin modeld to A76 big cores + SCHED_FIFO at startup

**Inside `main()`, find this line:**

```python
  config_realtime_process(7, 54)
```

**Replace with:**

```python
  config_realtime_process(7, 54)

  if USE_RKNN:
    # Pin modeld to Cortex-A76 big cores (cores 4-7 on Orange Pi 5 RK3588S).
    # A76 runs at 2.4 GHz; A55 at 1.8 GHz. Keeps NPU orchestration fast and
    # prevents the OS from scheduling modeld onto slow cores.
    try:
      os.sched_setaffinity(0, {4, 5, 6, 7})
      cloudlog.warning("[RKNN] modeld pinned to A76 big cores (4-7)")
    except OSError as e:
      cloudlog.warning(f"[RKNN] sched_setaffinity failed: {e} (not fatal)")

    # Set SCHED_FIFO real-time priority 54 (same as TICI).
    # This prevents the Linux scheduler from preempting modeld mid-frame.
    # Requires root or CAP_SYS_NICE. Falls back gracefully if not available.
    try:
      SCHED_FIFO = 1

      class _SchedParam(ctypes.Structure):
        _fields_ = [("sched_priority", ctypes.c_int)]

      _param = _SchedParam(sched_priority=54)
      _libc = ctypes.CDLL("libc.so.6", use_errno=True)
      if _libc.sched_setscheduler(0, SCHED_FIFO, ctypes.byref(_param)) == 0:
        cloudlog.warning("[RKNN] SCHED_FIFO priority 54 set")
      else:
        cloudlog.warning("[RKNN] SCHED_FIFO not set — run as root for lowest latency")
    except Exception as e:
      cloudlog.warning(f"[RKNN] RT scheduling unavailable: {e}")
```

---

## Step 4 — Enforce ONE Camera Only (Road Camera)

This is critical. The rk3588 reference uses multiple cameras. This repo must use **only the road camera**.

### Step 4a — Set environment variables

**File:** `launch_chffrplus.sh`
**Full path:** `/home/d/sunnypilot-pc/launch_chffrplus.sh`

Find the `function launch {` block. Replace the opening lines as shown:

**Find:**
```bash
function launch {
  # Remove orphaned git lock if it exists on boot
  [ -f "$DIR/.git/index.lock" ] && rm -f $DIR/.git/index.lock
```

**Replace with:**
```bash
function launch {
  # ── IMX415 MIPI CSI — single road camera only, no driver monitoring ──
  export USE_WEBCAM=1  # Use tools/webcam/camerad.py (works for MIPI CSI via V4L2)
  export NO_DM=1       # Disable driver monitoring camera entirely
  # Do NOT export WIDE_CAM — leaving it unset disables the wide road camera stream

  # Auto-detect RKISP mainpath device (IMX415 via CSI).
  # The kernel names it "rkisp_mainpath" in /sys/class/video4linux/videoN/name.
  # Falls back to 11 if not found (typical on Orange Pi 5 BSP kernel).
  _rkisp_dev=$(for f in /sys/class/video4linux/video*/name; do
    grep -q "rkisp_mainpath" "$f" 2>/dev/null && echo "$f" | grep -o '[0-9]*$' && break
  done)
  export ROAD_CAM="${_rkisp_dev:-11}"
  echo "[launch] IMX415 detected at /dev/video${ROAD_CAM}"
  # ──────────────────────────────────────────────────────────────────────

  # Remove orphaned git lock if it exists on boot
  [ -f "$DIR/.git/index.lock" ] && rm -f $DIR/.git/index.lock
```

> **How the auto-detection works:**
>
> The old way required 5 manual steps every time you set up a new board:
> 1. Install `v4l-utils`
> 2. Run `v4l2-ctl --list-devices` yourself
> 3. Read the output
> 4. Find the right `/dev/videoN` number
> 5. Hardcode `ROAD_CAM=11` in the script
>
> The new code does all of that **automatically at boot**.
> The Rockchip ISP driver registers each V4L2 device with a name in `/sys/class/video4linux/videoN/name` — a file the kernel writes itself.
> The IMX415 mainpath (the capture output you want) is always named `rkisp_mainpath`.
> The loop reads each name file, finds the match, extracts the number (e.g. `11`), and exports it as `ROAD_CAM`.
> No tool install needed. Falls back to `11` if the sysfs file is missing.
>
> To verify manually before running (no install required):
> ```bash
> grep -r "rkisp_mainpath" /sys/class/video4linux/*/name
> # Expected output: /sys/class/video4linux/video11/name
> ```

### Step 4b — Verify camerad.py is already correct (no changes needed)

**File:** `tools/webcam/camerad.py`

This file already has the correct conditional logic:
```python
CAMERAS = [
  CameraType("roadCameraState", VisionStreamType.VISION_STREAM_ROAD, os.getenv("ROAD_CAM", "0")),
]
if not NO_DM:
  CAMERAS.append(CameraType("driverCameraState", ...))
if WIDE_CAM:
  CAMERAS.append(CameraType("wideRoadCameraState", ...))
```

With `NO_DM=1` and `WIDE_CAM` unset → **only road camera starts**. No code change needed.

### Step 4c — Confirm modeld uses only the road stream (no changes needed)

**File:** `selfdrive/modeld/modeld.py` (main loop, already in the file)

```python
# This auto-detects available streams. With only road camera published,
# VISION_STREAM_WIDE_ROAD is not available, so use_extra_client = False.
use_extra_client = (
    VisionStreamType.VISION_STREAM_WIDE_ROAD in available_streams
    and VisionStreamType.VISION_STREAM_ROAD in available_streams
)
```

When `use_extra_client = False`, the existing code sets:
```python
buf_extra = buf_main   # reuse road frame for both vision model inputs
meta_extra = meta_main
```

So the vision model's `big_input_imgs` input receives the same road camera frame as `input_imgs`. This is correct and expected — **no code change needed here**.

---

## Step 5 — Skip Tinygrad Model Compilation (Save 60 Minutes)

When RKNN models are present, the 60-minute tinygrad `.pkl` compilation is unnecessary.

**File:** `selfdrive/modeld/SConscript`
**Full path:** `/home/d/sunnypilot-pc/selfdrive/modeld/SConscript`

**Find this block at the bottom of the file:**

```python
if arch == 'larch64':
  device_string = 'QCOM=1'
elif arch == 'Darwin':
  device_string = 'CLANG=1 IMAGE=0'
else:
  device_string = 'GPU=1 BEAM=0 IMAGE=0'

for model_name in ['driving_vision', 'driving_policy', 'dmonitoring_model']:
  fn = File(f"models/{model_name}").abspath
  cmd = f'{pythonpath_string} {device_string} python3 {Dir("#tinygrad_repo").abspath}/examples/openpilot/compile3.py {fn}.onnx {fn}_tinygrad.pkl'
  lenv.Command(fn + "_tinygrad.pkl", [fn + ".onnx"] + tinygrad_files, cmd)
```

**Replace with:**

```python
import os as _scons_os

# If RKNN models are present on this device, skip the 60-min tinygrad compile.
# The RKNN models were pre-compiled on a PC using rknn-toolkit2 (see step.md).
_rknn_vision = File("models/driving_vision.rknn").abspath
_use_rknn_build = _scons_os.path.exists('/dev/rknpu0') and _scons_os.path.exists(_rknn_vision)

if not _use_rknn_build:
  if arch == 'larch64':
    device_string = 'QCOM=1'
  elif arch == 'Darwin':
    device_string = 'CLANG=1 IMAGE=0'
  else:
    device_string = 'GPU=1 BEAM=0 IMAGE=0'

  for model_name in ['driving_vision', 'driving_policy', 'dmonitoring_model']:
    fn = File(f"models/{model_name}").abspath
    cmd = f'{pythonpath_string} {device_string} python3 {Dir("#tinygrad_repo").abspath}/examples/openpilot/compile3.py {fn}.onnx {fn}_tinygrad.pkl'
    lenv.Command(fn + "_tinygrad.pkl", [fn + ".onnx"] + tinygrad_files, cmd)
else:
  print("[SConscript modeld] RKNN models detected — skipping tinygrad compilation")
```

---

## Step 6 — Build

```bash
cd /home/d/sunnypilot-pc

# Build everything
scons -j$(nproc)

# If RKNN .rknn files are present and /dev/rknpu0 exists:
#   → tinygrad model compilation is skipped (fast build, ~5 min instead of 60)
# If RKNN is NOT yet set up:
#   → falls back to tinygrad path (full build, ~60 min)
```

---

## Step 7 — Run

```bash
cd /home/d/sunnypilot-pc

# Run as root so SCHED_FIFO priority 54 can be set (reduces latency spikes)
sudo bash launch_openpilot.sh
```

The env vars `USE_WEBCAM=1`, `NO_DM=1`, `ROAD_CAM=0` are set by `launch_chffrplus.sh` (Step 4a).

---

## Step 8 — Verify Timing

In a second terminal:

```bash
# Watch modeld log output for RKNN timing messages
journalctl -f | grep -E "RKNN|inference|vision|policy|ms"
```

Or check model loop time directly:

```bash
python3 - << 'EOF'
import time
import cereal.messaging as messaging

sm = messaging.SubMaster(['modelV2'])
times = []

print("Measuring model loop time (20 samples)...")
for _ in range(20):
    sm.update()
    if sm.updated['modelV2']:
        # modelExecutionTime is logged inside modeld
        times.append(sm['modelV2'].frameDropPerc)  # proxy timing check
    time.sleep(0.05)

print(f"modelV2 messages received: {len(times)}")
EOF
```

**Expected log output at startup:**
```
[RKNNRunner] Loaded .../driving_vision.rknn pinned to NPU core mask=1
[RKNNRunner] Loaded .../driving_policy.rknn pinned to NPU core mask=2
[RKNN] vision on NPU Core 0, policy on NPU Core 1
[RKNN] modeld pinned to A76 big cores (4-7)
[RKNN] SCHED_FIFO priority 54 set
```

**Expected `model_execution_time` (printed by existing code):**
```
model_execution_time ≈ 0.020 to 0.024  (20–24ms total)
```

This is under 30ms. ✓

---

## Timing Budget

### IMX415 via RKISP (your setup)

The IMX415 is a MIPI CSI camera. On Orange Pi 5 it goes through the **Rockchip ISP (RKISP)** pipeline and appears as a V4L2 device (e.g. `/dev/video11`). This repo reads it via OpenCV `VideoCapture` — **not** true DMA-BUF zero-copy, but significantly faster than a USB webcam because:
- No MJPEG decompression (ISP outputs NV12 directly)
- No USB bus transfer latency
- No USB host controller overhead

| Stage | Before (tinygrad GPU) | After (RKNN NPU) | Notes |
|-------|-----------------------|------------------|-------|
| Camera capture (IMX415 RKISP→V4L2) | ~3ms | ~3ms | NV12 direct from ISP, no MJPEG decompress |
| CPU BGR→NV12 copy (OpenCV path) | ~3ms | ~3ms | OpenCV reads BGR internally, camera.py converts |
| GPU preprocess (Mali OpenCL) | ~5ms | ~5ms | `loadyuv.cl` + `transform.cl`, unchanged |
| Vision model | **~50–150ms** | **~10ms** | NPU Core 0, exclusive |
| Policy model | **~10–20ms** | **~5ms** | NPU Core 1 |
| Publish modelV2 (msgq) | ~1ms | ~1ms | Shared memory, unchanged |
| **Total modeld** | **~70–180ms** | **~22ms** | **Under 30ms ✓** |

### Comparison: your setup vs USB webcam vs Comma 3X

| | Orange Pi 5 + IMX415 + RKNN **(your setup)** | Orange Pi 5 + USB webcam + RKNN | Comma 3X |
|--|---|---|---|
| Camera path | MIPI CSI → RKISP → V4L2 → OpenCV | USB → V4L2 → OpenCV (MJPG) | MIPI CSI → DMA-BUF zero-copy |
| Camera overhead | ~6ms | ~11ms | ~1ms |
| AI inference | ~15ms | ~15ms | ~20–25ms |
| **End-to-end** | **~27ms** | **~32ms** | **~26–31ms** |

**Your setup (IMX415 + RKNN) is essentially the same speed as the Comma 3X.** The remaining ~1ms gap vs Comma 3X comes from the OpenCV userspace copy. This can be eliminated later by writing a native V4L2 DMA-BUF camera path — but at 27ms you are already within the target.

### Why the ISP outputs BGR via OpenCV (not NV12 directly)

**The problem — two unnecessary conversions happening back-to-back:**

The IMX415 sensor naturally outputs **NV12** (a YUV format). The Rockchip ISP processes it and puts the final NV12 frame into a kernel memory buffer at `/dev/video11`. That NV12 frame is exactly what VisionIPC and the AI model need.

But `tools/webcam/camera.py` uses `cv2.VideoCapture` (OpenCV) to read the camera. OpenCV's `cap.read()` always returns a **BGR numpy array** — it silently converts NV12 → BGR internally before handing it to you. Then `camera.py` has to call `_bgr_to_nv12()` to convert BGR → NV12 again so VisionIPC gets the right format.

```
What the IMX415 ISP actually produces:
  NV12 frame (correct format, ready to use)

What OpenCV does to it before you see it:
  NV12 → BGR  (OpenCV internal decode, ~1.5ms, colour info partially lost)

What camera.py then does:
  BGR → NV12  (av.VideoFrame reformat, ~1.5ms, information already degraded)

What VisionIPC finally gets:
  NV12 (reconstructed, ~3ms wasted, slightly lower quality than original)
```

This **NV12 → BGR → NV12** round-trip wastes ~3ms of CPU time every frame and slightly degrades image quality because BGR→NV12 is a lossy reconstruction.

**The fix (optional — not required for the 30ms target):**

Read the NV12 frame directly from the V4L2 kernel buffer without going through OpenCV. This skips both conversions entirely:

```python
# Concept — direct V4L2 NV12 read (replaces CameraMJPG in camera.py)
import fcntl, mmap, struct

# Open the device
fd = open('/dev/video11', 'rb+', buffering=0)

# Tell V4L2 we want NV12 format (not MJPG, not BGR)
# VIDIOC_S_FMT ioctl sets pixelformat to V4L2_PIX_FMT_NV12 = 0x3231564e
# Then VIDIOC_REQBUFS allocates kernel buffers
# Then VIDIOC_QBUF / VIDIOC_DQBUF loop fills them
# Each DQBUF gives you a raw NV12 buffer pointer — no copy, no conversion

# Result: NV12 bytes go directly into VisionIPC
# Saves: ~3ms per frame, preserves original ISP output quality
```

At 27ms end-to-end you are already inside the 30ms target. This optimisation would bring you to ~24ms. **It is not needed for this guide** — it is listed here only to explain the 3ms gap vs a true DMA-BUF pipeline.

---

## Summary of All File Changes

> **For AI implementation — IMPORTANT:**
> - Apply steps **one at a time**
> - Before each step, tell the user what file you are about to change and ask: *"Shall I proceed?"*
> - Wait for a yes before making any edit
> - After each step, confirm it is done and ask: *"Ready for the next step?"*
> - Step 1 (model files) cannot be done by AI — the user must convert on a PC

### Files to Create

| File | What | AI action |
|------|------|-----------|
| `selfdrive/modeld/runners/rknn_runner.py` | RKNN wrapper class | Create — code in Step 2 |
| `selfdrive/modeld/models/driving_vision.rknn` | Vision RKNN model | **Skip — user does this on PC** |
| `selfdrive/modeld/models/driving_policy.rknn` | Policy RKNN model | **Skip — user does this on PC** |

### Files to Edit

| File | Change | Code in |
|------|--------|---------|
| `selfdrive/modeld/modeld.py` | RKNN inference path, A76 pinning, SCHED_FIFO | Step 3 (changes 3a–3e) |
| `selfdrive/modeld/SConscript` | Skip tinygrad compile when RKNN present | Step 5 |
| `launch_chffrplus.sh` | USE_WEBCAM=1, NO_DM=1, ROAD_CAM auto-detect | Step 4a |
| `selfdrive/ui/qt/onroad/annotated_camera.cc` | NPU timing overlay top-right | Step 6 |

### Files That Need NO Changes

| File | Why |
|------|-----|
| `tools/webcam/camerad.py` | Already handles NO_DM + WIDE_CAM conditionally |
| `system/hardware/__init__.py` | RKNN detected inside modeld.py, not here |
| `system/manager/process_config.py` | USE_WEBCAM env var already handled |
| `selfdrive/modeld/models/commonmodel_pyx.pyx` | GPU preprocessing unchanged |
| `selfdrive/modeld/transforms/loadyuv.cl` | GPU preprocessing unchanged |
| `selfdrive/modeld/transforms/transform.cl` | GPU preprocessing unchanged |

---

## Troubleshooting

### "Failed to load model" at startup
- The `.rknn` file is missing. Check: `ls selfdrive/modeld/models/*.rknn`
- Re-run the conversion script (Step 1b / 1c).

### "Failed to init runtime" at startup
- NPU device not available. Check: `ls /dev/rknpu*`
- NPU driver may not be loaded. Reboot or check kernel modules.

### USE_RKNN is False even though NPU exists
- Check: `python3 -c "import os; print(os.path.exists('/dev/rknpu0'))"`
- If False but `ls /dev/rknpu*` shows a file, the device may be `/dev/rknpu` not `/dev/rknpu0`.
- Fix: change `'/dev/rknpu0'` to `'/dev/rknpu'` in Change 3a of modeld.py.

### RKNN infer fails with shape mismatch
- The RKNN model was compiled with different input shapes than what modeld sends.
- Re-check Step 1a: print `vision_input_shapes` and confirm they match what convert_vision.py uses.
- Re-convert the model with the correct `input_size_list`.

### Only getting ~30ms instead of ~22ms
- SCHED_FIFO is not set (not running as root). Run: `sudo bash launch_openpilot.sh`
- A76 core affinity not applied. Check log for `[RKNN] modeld pinned to A76 big cores`.
- Vision model is on AUTO core (shared with other NPU work). Confirm `npu_core=RKNNLite.NPU_CORE_0` in RKNNRunner init.

### Model outputs look wrong / car drives incorrectly
- RKNN INT8 quantization error. Re-convert with `do_quantization=False` (FP16).
- Policy inputs in wrong order. Print `policy_input_shapes.keys()` and confirm the order matches the ONNX model.

---

## Quick Reference — NPU Core Assignment

| NPU Core | Mask Value | Assigned To | Expected Time |
|----------|-----------|-------------|---------------|
| Core 0 | `RKNNLite.NPU_CORE_0` = 1 | `driving_vision.rknn` (exclusive) | ~10ms |
| Core 1 | `RKNNLite.NPU_CORE_1` = 2 | `driving_policy.rknn` | ~5ms |
| Core 2 | `RKNNLite.NPU_CORE_2` = 4 | (free — use for other models later) | — |
| AUTO | `RKNNLite.NPU_CORE_AUTO` = 0 | Do NOT use for vision | ~15–30ms (shared) |

---

## Key Design Decisions

1. **One camera only** — `NO_DM=1` removes driver camera, no `WIDE_CAM` removes wide camera. `buf_extra = buf_main` in the modeld main loop means the vision model's `big_input_imgs` slot receives the same road frame — this is the correct behavior for single-camera mode.

2. **GPU preprocessing unchanged** — The Mali OpenCL code (`loadyuv.cl`, `transform.cl`, `DrivingModelFrame.prepare()`) runs exactly as before. Only the inference call changes. This avoids touching a working pipeline.

3. **Graceful fallback** — `USE_RKNN = os.path.exists('/dev/rknpu0') and not TICI` means if the RKNN driver is not present, the code falls back to the original tinygrad path with zero errors. The `.rknn` files can be missing without breaking anything until USE_RKNN is True.

4. **Policy input ordering** — RKNN requires inputs as a list in the exact order they appear in the ONNX model graph. The `policy_input_shapes` dict (from metadata) preserves this order. The list comprehension `[self.numpy_inputs[key] for key in self.policy_input_shapes.keys()]` is order-correct.

5. **NPU Core 0 is exclusive** — `RKNNLite.NPU_CORE_0` pins the vision model to Core 0 alone. If another daemon (e.g., `dmonitoringmodeld`) also uses the NPU, make sure it uses Core 2 (`RKNNLite.NPU_CORE_2`), not Core 0 or Core 1, to avoid contention.

---

## Dashcam Mode and Showing NPU Inference Speed on Screen

### What is dashcam mode?

Dashcam mode means openpilot **records video and runs the AI vision model but does NOT control the car**. The steering, brakes, and throttle are untouched. It is exactly like a dashcam — watching, logging, but not acting.

On Orange Pi 5 without a real car connected via panda, the system automatically enters dashcam mode because:
- `CP.passive = True` (no car controller available)
- `selfdrived.py` adds the `dashcamMode` event
- The HUD shows "Dashcam Mode" text permanently
- All AI inference (vision + policy) still runs at full speed — nothing is skipped

**You do not need to do anything special to enable dashcam mode.** Without a panda and car, it is the default.

---

### Does the processing speed (ms) show on screen?

**No — not by default.**

`modeld.py` publishes `modelExecutionTime` in the `modelV2` message every frame (`fill_model_msg.py` line 82). But the UI (`selfdrive/ui/qt/onroad/`) reads `modelV2` only for drawing the path lines and lane lines — it never reads `modelExecutionTime` and never displays it on screen.

The HUD (`hud.cc`) only draws: vehicle speed, set speed, and alerts. No inference time.

---

### How to show NPU inference speed on the HUD — Step 6

> **For AI:** Before making this change, tell the user:
> *"Step 6: I will add an NPU timing overlay (top-right corner) to `selfdrive/ui/qt/onroad/annotated_camera.cc`. This change is already applied. Shall I verify it or move on?"*

**File:** `selfdrive/ui/qt/onroad/annotated_camera.cc`

**Find** (near the bottom of `paintGL()`):
```cpp
  double fps = fps_filter.update(1. / dt * 1000);
  if (fps < 15) {
    LOGW("slow frame rate: %.2f fps", fps);
  }
  prev_draw_t = cur_draw_t;
```

**Replace with:**
```cpp
  double fps = fps_filter.update(1. / dt * 1000);
  if (fps < 15) {
    LOGW("slow frame rate: %.2f fps", fps);
  }
  prev_draw_t = cur_draw_t;

  // NPU inference time overlay — top-right corner
  if (sm.updated("modelV2")) {
    float exec_ms = sm["modelV2"].getModelV2().getModelExecutionTime() * 1000.0f;
    float drop_pct = sm["modelV2"].getModelV2().getFrameDropPerc() * 100.0f;
    QString npu_text = QString("NPU: %1 ms  drop: %2%")
                         .arg(exec_ms, 0, 'f', 1)
                         .arg(drop_pct, 0, 'f', 1);
    painter.save();
    painter.setPen(QColor(255, 255, 255, 220));
    painter.setFont(QFont("Inter", 24, QFont::Bold));
    painter.drawText(rect().adjusted(0, 16, -16, 0), Qt::AlignTop | Qt::AlignRight, npu_text);
    painter.restore();
  }
```

> Note: `sm` and `painter` are already in scope inside `paintGL()`. `modelV2` is already subscribed in `ui.cc` and passed down — no extra subscription needed.

**What you will see on screen (top-right corner):**
```
NPU: 15.2 ms  drop: 0.0%
```
- `NPU: 15.2 ms` = vision (~10ms) + policy (~5ms) combined
- `drop: 0.0%` = no frames missed — AI keeping up perfectly

---

### Full timing breakdown visible without code changes

If you prefer not to modify the UI, you can read the timing live from the terminal at any time:

```bash
# Run this in a second terminal while the system is running
python3 - << 'EOF'
import cereal.messaging as messaging
import time

sm = messaging.SubMaster(['modelV2'])
while True:
    sm.update(100)
    if sm.updated['modelV2']:
        ms = sm['modelV2'].modelExecutionTime * 1000
        drop = sm['modelV2'].frameDropPerc
        print(f"NPU inference: {ms:.1f} ms  |  frame drop: {drop:.1f}%")
    time.sleep(0.05)
EOF
```

Expected output when RKNN is running:
```
NPU inference: 15.2 ms  |  frame drop: 0.0%
NPU inference: 14.8 ms  |  frame drop: 0.0%
NPU inference: 15.1 ms  |  frame drop: 0.0%
```

If you see values above 30ms, the RKNN path is not active — check `/dev/rknpu0` exists and `.rknn` model files are in `selfdrive/modeld/models/`.

---

## Research Notes — RKNN Runner Design (Learning Reference)

### An alternative RKNNRunner pattern (from another project)

A more advanced version of `rknn_runner.py` exists in other projects. It uses a HAL (Hardware Abstraction Layer) called `InferenceClient`. Here is what that pattern looks like conceptually and what we can learn from it.

> **Important:** The HAL version (`InferenceClient`, `BackendType`) does **not** exist in this repo (`system/inferenced/` is absent). Do not copy it directly — it will crash on import. The notes below are for learning only.

---

### What is a HAL (Hardware Abstraction Layer)?

Think of the NPU chip as a power socket in the wall. You could plug your laptop directly into it with a custom cable — but that only works in one country. A HAL is like a universal adapter: you always use the same plug shape, and the adapter figures out the country.

```
Without HAL (what we do now):
  modeld.py  →  RKNNLite  →  NPU chip

With HAL (the other project's approach):
  modeld.py  →  InferenceClient  →  HAL  →  (RKNN or TensorRT or CoreML)  →  chip
```

The HAL approach means the same modeld.py code could run on RKNN, a Qualcomm chip, or an Apple chip — you just swap the HAL backend. For our project (Orange Pi 5 only), this extra layer is not needed.

---

### What is good to borrow from that pattern

These ideas work with plain `RKNNLite` and improve our code with no downsides:

#### 1. Context manager (`with` statement support)

```python
# What it looks like to use:
with RKNNRunner("driving_vision.rknn", npu_core=RKNNLite.NPU_CORE_0) as runner:
    result = runner.infer(inputs)
# NPU is automatically released here, even if infer() raised an exception

# How to add it to rknn_runner.py:
def __enter__(self):
    return self

def __exit__(self, exc_type, exc_val, exc_tb):
    self.release()
```

**Why useful:** If modeld crashes mid-frame, the NPU stays locked without this. The next restart cannot re-open it until reboot.

#### 2. Safe `__del__` with a guard flag

```python
def __init__(self, ...):
    self._released = False
    ...

def release(self):
    if not self._released:       # guard: safe to call twice
        self.rknn.release()
        self._released = True

def __del__(self):
    self.release()               # Python calls this when object is garbage-collected
```

**Why useful:** Without the guard flag, calling `.release()` twice crashes with a segfault inside librknnrt.so. With it, double-release is harmless.

#### 3. String-based core selection instead of magic numbers

```python
# Magic numbers (hard to read):
RKNNRunner(model, npu_core=RKNNLite.NPU_CORE_0)   # what is NPU_CORE_0? = 0x01

# String-based (readable):
RKNNRunner(model, use_npu_cores="0")    # Core 0 only
RKNNRunner(model, use_npu_cores="1")    # Core 1 only
RKNNRunner(model, use_npu_cores="0,1")  # Cores 0 and 1
RKNNRunner(model, use_npu_cores="all")  # All 3 cores (auto-schedule)

# The conversion function:
def _parse_core_mask(use_npu_cores: str) -> int:
    if use_npu_cores == "all":
        return RKNNLite.NPU_CORE_AUTO
    mapping = {"0": RKNNLite.NPU_CORE_0, "1": RKNNLite.NPU_CORE_1, "2": RKNNLite.NPU_CORE_2}
    mask = 0
    for part in use_npu_cores.split(","):
        mask |= mapping[part.strip()]
    return mask
```

#### 4. Accept dict OR list as inputs

```python
def infer(self, inputs):
    if isinstance(inputs, dict):
        inputs = list(inputs.values())   # extract values in insertion order
    # now inputs is always a list → pass to rknnlite
    self.rknn.inputs_set(inputs)
```

**Why useful:** modeld builds its inputs as a dict (`{"input_imgs": array, "big_input_imgs": array}`). Without this, you need an extra `list(...)` call at the call site every time.

#### 5. Proper error messages instead of `assert`

```python
# assert crashes with no message if ret != 0:
assert ret == 0, "inputs_set failed"

# raise gives a proper Python exception with traceback:
if ret != 0:
    raise RuntimeError("[RKNNRunner] inputs_set failed — check input shapes match model")
if not Path(model_path).exists():
    raise FileNotFoundError(f"[RKNNRunner] Model not found: {model_path}")
```

---

### What NOT to borrow (and why)

| Feature | Why skip it |
|---------|-------------|
| `InferenceClient` / HAL | `system/inferenced/` does not exist in this repo — imports crash |
| `RKNNModelPool` | modeld is single-threaded, one model at a time — pool adds overhead |
| `run_async` / `get_async_result` | modeld main loop is synchronous; async adds complexity with no benefit |
| `get_perf_detail()` | HAL-specific; `RKNNLite` has no equivalent public API |

---

### If you want to apply all 4 improvements to our rknn_runner.py

The file to edit is `selfdrive/modeld/runners/rknn_runner.py`. Apply:
1. Add `_released = False` in `__init__`
2. Add guard to `release()`
3. Add `__del__`, `__enter__`, `__exit__`
4. Change `npu_core: int` param to `use_npu_cores: str` + add `_parse_core_mask()`
5. Change `infer()` to accept dict or list
6. Change `assert` → `raise RuntimeError` / `raise FileNotFoundError`
7. Update `modeld.py` Change 3c to use `use_npu_cores="0"` and `use_npu_cores="1"` instead of `npu_core=RKNNLite.NPU_CORE_0/1`, and remove the `from rknnlite.api import RKNNLite` import from modeld.py (no longer needed directly).

---

## Stability & Safety Gaps (Reference)

Things that need fixing for a production-stable system. Listed by priority.

---

### Critical — can cause dangerous behavior

**1. `assert` in `rknn_runner.py` can be silently disabled**
Python's `-O` flag disables all `assert` statements. If `self.rknn.run()` fails, the assert passes silently, `outputs_get()` returns `None`, and `vision_rknn_outputs[0].flatten()` crashes with a `TypeError` — modeld dies hard. Panda disengages (safe), but it is a crash not a graceful shutdown.
Fix: replace every `assert ret == 0` with `raise RuntimeError(...)`.

**2. No NaN/Inf check on NPU outputs**
After `vision_rknn_outputs[0].flatten().astype(np.float32)`, there is no `np.isfinite()` check. If the NPU returns garbage (thermal throttle, driver bug), the trajectory planner gets corrupted values → car tries to execute a garbage steering command. Panda safety catches extreme values but anything within the panda envelope goes through.
Fix: add `if not np.all(np.isfinite(self.vision_output)): raise RuntimeError("vision output contains NaN/Inf")` after each `.flatten()`.

**3. `outputs_get()` can return `None`**
RKNNLite can return `None` from `outputs_get()` even when `run()` returns 0. Then `vision_rknn_outputs[0]` raises `TypeError` and modeld crashes.
Fix: add `if vision_rknn_outputs is None: raise RuntimeError("RKNN outputs_get returned None")` before indexing.

---

### High — causes instability / hard crashes

**4. NPU inference has no timeout**
`self.rknn.run()` blocks forever if the NPU locks up. The rknpu.ko driver on RK3588S has documented hangs under thermal stress. modeld blocks → panda heartbeat times out → panda disengages (safe), but the system never recovers. Needs a reboot.
Fix: run inference in a thread with a `threading.Timer` watchdog, or use `signal.alarm`.

**5. Policy input order is not guaranteed**
`self.policy_input_shapes.keys()` is insertion-ordered in Python 3.7+ but the RKNN model was compiled from ONNX, which has its own input ordering. If the dict was built in a different order than the ONNX model expects, every policy inference silently feeds wrong inputs → garbage trajectory every frame.
Fix: at startup, print both the dict key order and the RKNN model's expected input names and confirm they match.

**6. `release()` is never called on shutdown**
`RKNNRunner.release()` exists but nothing calls it. On abnormal restart (manager restarts modeld), the previous NPU session may not be fully freed → `init_runtime()` on the new instance returns error → both runners fail → modeld crashes in a restart loop.
Fix: call `release()` via `atexit.register()` or a `try/finally` block in `main()`.

**7. Camera disconnect is not handled**
If the IMX415 CSI cable vibrates loose, `cv2.VideoCapture.read()` returns `(False, None)`. Camerad likely dies and modeld starts receiving stale frames — silently running on old data.
Fix: check whether `camera.py` reconnects on failure; if not, add a retry loop.

---

### Medium — reliability and operational

**8. Thermal throttling with no warning**
At 90°C+ (common under load with no heatsink), the kernel throttles the NPU. A 10ms inference becomes 40–80ms. Frame drop climbs. The only visibility is the UI overlay. There is no alert or automatic fan control.
Fix: heatsink + fan is required. Optionally add a thermal log warning when `modelExecutionTime > 0.025`.

**9. A76 core numbering may differ by kernel**
The code pins to `{4, 5, 6, 7}`. On some RK3588S kernels the big cores are 0–3 instead.
Verify: `cat /sys/devices/system/cpu/cpu{4..7}/cpufreq/cpuinfo_max_freq` — all should show `2400000`. If not, you are pinning to the little cores and getting A55 speeds.

**10. `/dev/rknpu0` may be named `/dev/rknpu`**
Some vendor kernels expose `/dev/rknpu` without the `0`. If so, `USE_RKNN = False` silently, tinygrad loads, and you wonder why it is slow.
Fix: change the check to `any(os.path.exists(p) for p in ['/dev/rknpu0', '/dev/rknpu'])`.

**11. No `__del__` guard in `RKNNRunner`**
If the constructor fails between `RKNNLite()` and `load_rknn()`, `self.rknn` is set but `release()` is never called in any destructor. The NPU device file may stay partially open.

---

### Fix priority order

| # | Fix |
|---|-----|
| 1 | Replace all `assert` with `raise RuntimeError` in `rknn_runner.py` |
| 2 | Add null check on `outputs_get()` before indexing |
| 3 | Add `np.isfinite()` guard on both model outputs before parsing |
| 4 | Verify policy input key order matches RKNN model input order at startup |
| 5 | Call `release()` at modeld shutdown (`atexit` or `try/finally`) |
| 6 | Check camera reconnect behavior in `camera.py` |
| 7 | Verify A76 core numbering: `cat /sys/.../cpu{4..7}/cpufreq/cpuinfo_max_freq` |
| 8 | Heatsink + fan — required for sustained NPU performance |
| 9 | Broaden `/dev/rknpu0` check to also match `/dev/rknpu` |

---

## Remaining Gaps After Stability Fixes

Things to address after the stability fixes above are applied.

---

### 1. `rknn-toolkit-lite2` is not in any dependency file

`pyproject.toml` lists every package the project needs, but `rknn-toolkit-lite2` is absent.
It is also **not on PyPI** — Rockchip distributes it as a wheel from their SDK repo.
On a fresh install, `import rknnlite` fails at modeld startup. The `USE_RKNN` check runs
before the import, so modeld crashes rather than falling back to tinygrad.

**Manual install required on the Orange Pi before first run:**

```bash
# Download from: https://github.com/airockchip/rknn-toolkit2/tree/master/rknn-toolkit-lite2/packages
pip install rknn_toolkit_lite2-2.x.x-cp311-cp311-linux_aarch64.whl
```

Replace `2.x.x` with the latest version for Python 3.11 aarch64.
Cannot be added to `pyproject.toml` automatically — it is not on PyPI.

---

### 2. Camera has no reconnect on disconnect

In `tools/webcam/camera.py`, `CameraMJPG.read_frames()`:

```python
while True:
    ret, frame = self.cap.read()
    if not ret:
        break   # generator exits, cap released, done
```

When `ret=False` (CSI cable vibration, RKISP device reset, thermal shutdown), the generator
ends and camerad dies. Manager restarts camerad after a few seconds, but during that window
modeld runs on stale frames from the vision IPC buffer — silently, with no alert.

On a USB webcam this is tolerable. On a CSI camera in a car with vibration, it will happen.

**Fix needed before production use:** add a retry loop in `read_frames()` that attempts to
reopen `cv2.VideoCapture(camera_id)` a few times before giving up.

---

### 3. `CameraMJPG` requests MJPG format but RKISP outputs NV12

`_configure_camera_format("MJPG")` calls `cap.set(cv2.CAP_PROP_FOURCC, ...)` for MJPG.
The RKISP V4L2 device (`rkisp_mainpath`) outputs NV12 natively and silently ignores the
FOURCC request. OpenCV then internally converts NV12 → BGR, and `_bgr_to_nv12` converts
it back. Functionally correct — but wastes ~3ms per frame (the double-conversion already
documented in the BGR→NV12 section).

**This is not a bug — it is already accounted for in the 27ms timing budget.**
Fixing it requires bypassing OpenCV and reading V4L2 buffers directly (out of scope now).

---

### Summary — what to do after stability fixes

| What | Action needed |
|------|---------------|
| `rknn-toolkit-lite2` missing from deps | Manual `pip install` on Orange Pi before first run |
| Camera no reconnect | Add retry loop in `read_frames()` before production use |
| MJPG format ignored by RKISP | Nothing to fix — ~3ms overhead already in 27ms budget |

---

## Auto-Launch on Boot (Orange Pi 5)

Three scripts in `scripts/` handle automatic startup when the Orange Pi powers on.

### Files created

| File | Purpose |
|------|---------|
| `scripts/sunnypilot-autostart.sh` | Waits for NPU + camera, activates venv, runs `launch_openpilot.sh` |
| `scripts/sunnypilot.service` | systemd unit — restarts on crash, does not restart on clean exit |
| `scripts/install-autostart.sh` | One-time install/uninstall helper |

### What the autostart script does

1. Waits up to 30s for `/dev/rknpu0` (or `/dev/rknpu`) — handles slow NPU driver init on boot
2. Waits up to 30s for `rkisp_mainpath` to appear in sysfs — handles slow MIPI CSI probe
3. Activates venv at `/home/d/.venv`
4. Runs `sudo bash launch_openpilot.sh`

All output is logged to `/var/log/sunnypilot-autostart.log`.

### Install (run once on the Orange Pi)

```bash
cd /home/d/sunnypilot-pc
bash scripts/install-autostart.sh
```

This copies the service file to `/etc/systemd/system/sunnypilot.service` and enables it.

### Useful commands after install

```bash
sudo systemctl start sunnypilot      # start now without rebooting
sudo systemctl stop sunnypilot       # stop it
sudo systemctl status sunnypilot     # check if running / last exit code
journalctl -u sunnypilot -f          # live log output
```

### Uninstall

```bash
bash scripts/install-autostart.sh --remove
```

<!-- END step-by-step-under-30ms-rk3588s-rknn-guide -->
