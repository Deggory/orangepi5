# Current IMX415 Pipeline

This is the current working path from the Orange Pi 5 IMX415 camera to the UI road image with AI overlays.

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
OpenCL warp and YUV packing                   OpenGL NV12 -> RGB display
    |
    v
512x256 model input
two-frame temporal buffer
    |
    v
selfdrive/modeld stock tinygrad model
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

DMA-BUF export is validated, but it is not the active UI/model path yet.

```text
DONE: /dev/video11 exports DMA-BUF fds with VIDIOC_EXPBUF
DONE: guarded VisionIPC external-fd foundation exists
NOT ACTIVE: UI EGLImage import
NOT ACTIVE: modeld/RKNN direct fd input
NOT ACTIVE: full zero-copy camera-to-UI/model path
```

Current safe backup path remains:

```text
/dev/video11 -> V4L2 NV12 mmap -> Python copy -> VisionIPC -> modeld/UI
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
Do not run UI/modeld on external-fd mode until EGLImage/direct-fd consumers and buffer release policy are implemented.
```

Audit risk to verify on Orange Pi:

```text
cereal/services.py still declares roadCameraState at 20 Hz.
tools/webcam/camerad.py now defaults the IMX415 producer to 30 Hz.
This is intentional for fast camera bring-up, but the full manager/model/UI stack should be checked for dropped frames,
service frequency warnings, and model/UI behavior before treating 30 Hz as the permanent default.
```
