# Current Pipeline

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
CameraAuto
    |
    |-- active first choice:
    |   CameraV4L2NV12
    |   - V4L2 mmap capture
    |   - requests 1280x720 NV12
    |   - validates tight NV12 frame size
    |   - app producer can run with IMX415_CAMERA_FPS=30
    |   - optional DMA-BUF export probe: IMX415_CAMERA_DMABUF_EXPORT=1
    |   - DMA-BUF export validated with VIDIOC_EXPBUF
    |   - safe full model/UI runtime remains copy-first
    |
    `-- fallback only:
        CameraMJPG
        - OpenCV decodes to BGR
        - PyAV converts BGR to NV12
    |
    v
tools/webcam/camerad.py
    |
    |-- fast producer mode:
    |   IMX415_CAMERA_FPS=30
    |   WEBCAM_VIPC_BUFFERS=40
    |
    |-- VisionIPC:
    |   VISION_STREAM_ROAD
    |
    `-- cereal:
        roadCameraState
    |
    +-------------------------------------------------------------+
    |                                                             |
    v                                                             v
selfdrive/modeld/modeld.py                               Qt CameraWidget
    |                                                     receives VISION_STREAM_ROAD
    |                                                             |
    |                                                             v
    |                                                     road image display
    |                                                     - normal copy-first NV12 upload
    |                                                     - guarded EGLImage fd path exists
    |                                                     - EGLImage proof passed with:
    |                                                       QT_XCB_GL_INTEGRATION=xcb_egl
    |                                                       QT_OPENGL=es
    |
    v
modeld preprocessing
    |
    |-- default fastest validated RKNN path:
    |   RKNN_PREPROCESS_BACKEND=cpp_remap
    |   - C++ calibrated bilinear homography
    |   - projection-keyed remap/source-index/weight tables
    |   - tables rebuild only when projection/frame layout changes
    |   - copy-first VisionIPC only
    |   - live IMX415 RKNN smoke on Orange Pi:
    |     C++ remap preprocess avg about 3.325 ms
    |     RKNN vision avg about 23.601 ms
    |     RKNN policy avg about 2.329 ms
    |     summed avg about 29.255 ms
    |     summed p95 about 30.379 ms
    |
    |-- previous fastest OpenCL RKNN path:
    |   RKNN_PREPROCESS_BACKEND=opencl
    |   - OpenCL calibrated warpPerspective
    |   - OpenCL YUV packing
    |   - two-frame temporal buffer
    |   - clean live RKNN smoke:
    |     model execution avg about 37.293 ms
    |     RKNN vision avg about 23.037 ms
    |     RKNN policy avg about 2.217 ms
    |
    |-- env-gated correctness/debug path:
    |   RKNN_PREPROCESS_BACKEND=cpp
    |   - C++ calibrated bilinear homography
    |   - CPU 6-plane packing
    |   - copy-first VisionIPC only
    |   - live smoke passed, but not faster yet:
    |     C++ preprocess avg about 13.893 ms
    |     vision avg about 22.676 ms
    |     policy avg about 2.209 ms
    |     summed avg about 38.779 ms
    |
    |-- legacy smoke path:
    |   RKNN_PREPROCESS_BACKEND=python_cpu
    |   - old RKNN_CPU_PREPROCESS=1 maps here
    |   - Python/OpenCV NV12 conversion path
    |   - proves wiring only, not final speed/calibration
    |
    `-- measured but not active for calibrated model warp:
        RGA
        - RGA NV12 resize 1280x720 -> 512x256 avg about 1.259 ms
        - CPU 6-plane pack avg about 0.120 ms
        - total resize+pack about 1.38 ms
        - installed RGA API supports crop/resize/rotate/flip
        - no arbitrary 3x3 perspective/homography support
        - cannot directly replace modeld liveCalibration warp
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
    |   selfdrive/modeld/models/driving_vision.rknn
    |   selfdrive/modeld/models/driving_policy.rknn
    |
    |-- default fast core policy:
    |   RKNN_VISION_CORE=NPU_CORE_0
    |   RKNN_POLICY_CORE=NPU_CORE_0
    |
    |-- default tensor settings:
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
    |-- modelV2
    |-- drivingModelData
    `-- cameraOdometry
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
    |                                                 |   - fuses model leads with radar
    v                                                 |   - publishes radarState
Road image + AI overlays + HUD                       |
                                                      |-- calibrationd / locationd
                                                      |   - poll cameraOdometry
                                                      |   - publish liveCalibration / livePose
                                                      |
                                                      |-- selfdrived
                                                      |   - watches modelV2, camera, Panda, controls
                                                      |   - publishes onroad state/events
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

## Active Safe Runtime

```text
/dev/video11
    -> CameraV4L2NV12 mmap
    -> tight NV12 bytes
    -> VisionIPC copy-first VISION_STREAM_ROAD
    -> modeld cpp_remap calibrated C++ preprocessing
    -> RKNN vision/policy on NPU core0/core0
    -> modelV2 / drivingModelData / cameraOdometry
    -> Qt CameraWidget + ModelRenderer overlays
    -> plannerd / radard / locationd / selfdrived / controlsd
    -> carControl
    -> card CI.apply()
    -> sendcan
    -> pandad / Panda / CAN
```

## Downstream Driving Chain Audit

Status on 2026-06-28:

```text
STATIC SOURCE AUDIT: intact
PHYSICAL ACTUATION TEST: not proven by bench/UI/RKNN smoke alone
```

Confirmed source handoffs:

```text
selfdrive/modeld/modeld.py
    -> publishes modelV2 / drivingModelData / cameraOdometry
       lines 589-610

selfdrive/controls/plannerd.py
    -> subscribes/polls modelV2
    -> publishes longitudinalPlan / driverAssistance / longitudinalPlanSP
       lines 21-36

selfdrive/controls/radard.py
    -> subscribes/polls modelV2
    -> reads modelV2 velocity/leadsV3
    -> publishes radarState
       lines 229-265

selfdrive/locationd/calibrationd.py
    -> subscribes/polls cameraOdometry
    -> updates liveCalibration
       lines 260-285

selfdrive/locationd/locationd.py
    -> subscribes/polls cameraOdometry
    -> publishes livePose
       lines 245-310

selfdrive/selfdrived/selfdrived.py
    -> subscribes modelV2, pandaStates, controlsState, carControl, radarState
    -> uses modelV2 for lane-change, FCW, and model-lag events
       lines 95-101, 251-264, 374-393

selfdrive/controls/controlsd.py
    -> subscribes modelV2 and longitudinalPlan
    -> uses modelV2.action.desiredCurvature for lateral target
    -> publishes carControl / controlsState / carControlSP
       lines 42-46, 90-132, 216-222

selfdrive/car/card.py
    -> receives carControl
    -> calls CI.apply(...)
    -> publishes sendcan
       lines 270-285

selfdrive/pandad/pandad.cc
    -> subscribes sendcan
    -> sends event.getSendcan() to panda->can_send(...)
    -> publishes received CAN as can
       lines 95-122, 127-145
```

Service registry frequencies from `cereal/services.py`:

```text
modelV2:          10 Hz
drivingModelData: 10 Hz
cameraOdometry:   10 Hz
roadCameraState:  20 Hz
carControl:      100 Hz
sendcan:         100 Hz
can:             100 Hz
pandaStates:      10 Hz
```

Conclusion:

```text
The RK3588 work changed the camera/model/UI producer side.
It did not remove or replace the normal planner/control/Panda/CAN path.
If RKNN modeld publishes valid modelV2/cameraOdometry, the existing
planning, controls, card, pandad, Panda, and CAN chain remains connected.
Physical vehicle actuation still requires a real Panda/CAN on-car validation.
```

## Guarded Camera-To-UI DMA-BUF Path

```text
/dev/video11
    -> V4L2 one-plane NV12 DMA-BUF fd
    -> VisionIPC external-fd buffer
    -> Qt CameraWidget EGLImage import
    -> road image display
```

Status:

```text
DONE: DMA-BUF export from /dev/video11
DONE: VisionIPC external-fd producer behind IMX415_VIPC_EXTERNAL_FDS=1
DONE: Qt EGLImage UI proof with xcb_egl
NOT ACTIVE: modeld/RKNN direct fd input
NOT ACTIVE: full zero-copy model/UI runtime
```

Clarification:

```text
DMA-BUF was used in development as a proof/guarded test path.
It is not used by the current active modeld/RKNN runtime.
Use copy-first mode for full road image + model overlays + HUD.
Use IMX415_VIPC_EXTERNAL_FDS=1 only for guarded camera-to-UI EGLImage tests.
```

## Replay Baseline

```text
tools/replay/replay demo route
    -> VisionIPC road frames
    -> logged modelV2 / radarState / liveCalibration
    -> selfdrive/ui/ui
    -> Qt ModelRenderer overlays
```

Use only the built-in demo route as the current replay overlay baseline:

```text
a2a0ccea32023010|2023-07-27--13-01-19
```

Recorded replay model timing:

```text
modelV2.modelExecutionTime avg about 24.5 ms on demo segments 1-3
```

## 2026-06-28 Pipeline Audit Result

```text
SOURCE PIPELINE AUDIT: pass with one documentation fix
BOARD RUNTIME AUDIT: model/UI path present, full control stack blocked by board deps
```

Findings:

```text
FIXED IN THIS DOC:
- Active Safe Runtime still said OpenCL preprocessing.
- Current RKNN default is cpp_remap calibrated C++ preprocessing.

CONFIRMED NOT BROKEN IN SOURCE:
- /dev/video11 -> CameraV4L2NV12 -> VisionIPC copy-first -> roadCameraState.
- modeld RKNN path defaults to cpp_remap when RKNN_PREPROCESS_BACKEND is unset.
- modeld publishes modelV2, drivingModelData, and cameraOdometry.
- fill_model_msg still fills lane lines, road edges, predicted path, leads, and desiredCurvature.
- Qt ModelRenderer still receives model/radar/calibration data for overlays.
- plannerd, radard, calibrationd/locationd, selfdrived, controlsd, card, pandad, Panda/CAN source handoffs are still wired.

CONFIRMED PRESENT LOCALLY:
- driving_vision.rknn
- driving_policy.rknn
- driving_vision_metadata.pkl
- driving_policy_metadata.pkl

CONFIRMED PRESENT ON ORANGE PI:
- driving_vision.rknn
- driving_policy.rknn
- driving_vision_metadata.pkl
- driving_policy_metadata.pkl
- selfdrive/ui/ui
- rknnlite.api
- selfdrive.modeld.models.commonmodel_pyx

ORANGE PI ISSUES STILL OPEN:
- sounddevice is missing, so soundd cannot run in the recreated .venv.
- opendbc.can.parser_pyx is missing, so plannerd cannot run in the recreated .venv.
- Orange Pi Git state is not clean/same as local: board HEAD is e40347d0 with copied latest files modified; local HEAD is b26b89c1 and clean.

VALIDATION RUN LOCALLY:
- python3 -m py_compile tools/webcam/imx415_camera.py tools/webcam/camerad.py selfdrive/modeld/modeld.py
- git diff --check
```
