# Current Final RK3588 Pipeline

This is the active successful Orange Pi 5 / RK3588 path that reached the
under-30 ms average RKNN model target.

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
    |   selfdrive/modeld/models/driving_vision.rknn
    |   selfdrive/modeld/models/driving_policy.rknn
    |
    |-- NPU core policy:
    |   RKNN_VISION_CORE=NPU_CORE_0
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
                         -> cpp_remap -> RKNN vision/policy core0/core0
                         -> modelV2/drivingModelData/cameraOdometry

UNDER-30 MS TARGET:      passed on average at 29.255 ms

UI PROOF:               live camera + HUD + predicted-path overlay shown
                         on the Orange Pi bench screenshot

NOT CLAIMED HERE:       full zero-copy model runtime, RGA preprocess runtime,
                         replay validation, or physical Panda/CAN actuation
```
