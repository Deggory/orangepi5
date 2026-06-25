# Camera And VisionIPC Pipeline

## Process Selection

1. VERIFIED: native `camerad` is registered as `NativeProcess("camerad", "system/camerad", ["./camerad"], driverview, enabled=not WEBCAM)` (`system/manager/process_config.py:102`).
2. VERIFIED: Python webcam fallback is registered as `webcamerad` when `USE_WEBCAM` is set (`system/manager/process_config.py:12`, `system/manager/process_config.py:103`).
3. INFERRED: default PC checkouts with `USE_WEBCAM` unset do not run native `camerad` if binaries/hardware are unavailable; actual enablement depends on process predicates and build artifacts.

## Native Camerad Entrypoint

1. VERIFIED: `system/camerad/main.cc` sets core affinity to CPU 6 and calls `camerad_thread()` (`system/camerad/main.cc:8`, `system/camerad/main.cc:10`, `system/camerad/main.cc:13`).
2. VERIFIED: `CameraBuf` carries frame id, request id, SOF/EOF timestamps, processing time, current YUV/camera buffers, stream type, and `VisionIpcServer` pointer (`system/camerad/cameras/camera_common.h:12`, `system/camerad/cameras/camera_common.h:22`, `system/camerad/cameras/camera_common.h:27`).
3. VERIFIED: `VIPC_BUFFER_COUNT` is 18 for camera VisionIPC buffers (`system/camerad/cameras/camera_common.h:10`).

## Buffer Creation And Publication

1. VERIFIED: `CameraBuf::init()` stores the VisionIPC server, stream type, frame buffer count, sensor dimensions, and creates YUV VisionIPC buffers with size/stride/UV offset (`system/camerad/cameras/camera_common.cc:10`, `system/camerad/cameras/camera_common.cc:29`, `system/camerad/cameras/camera_common.cc:36`).
2. VERIFIED: raw CL buffers are allocated for non-ISP-processed output (`system/camerad/cameras/camera_common.cc:17`, `system/camerad/cameras/camera_common.cc:19`, `system/camerad/cameras/camera_common.cc:23`).
3. VERIFIED: `CameraBuf::sendFrameToVipc()` gets a buffer, attaches `VisionIpcBufExtra` with frame id and timestamps, sets frame id, then sends it via `vipc_server->send()` (`system/camerad/cameras/camera_common.cc:48`, `system/camerad/cameras/camera_common.cc:55`, `system/camerad/cameras/camera_common.cc:57`, `system/camerad/cameras/camera_common.cc:63`).

## Camera State And Exposure

1. VERIFIED: `CameraState` owns `SpectraCamera`, exposure/gain state, auto-exposure rectangle, measured/target grey fractions, focal length and a `PubMaster` (`system/camerad/cameras/camera_qcom2.cc:37`, `system/camerad/cameras/camera_qcom2.cc:56`).
2. VERIFIED: `CameraState::init()` opens the camera, computes focal pixels, sets exposure rectangle, initializes exposure/gain state, and publishes camera state to `camera.cc.publish_name` (`system/camerad/cameras/camera_qcom2.cc:71`, `system/camerad/cameras/camera_qcom2.cc:76`, `system/camerad/cameras/camera_qcom2.cc:83`).
3. VERIFIED: debug flags `DEBUG_FRAMES`, `LOG_RAW_FRAMES`, and `CTRL_EXP_FROM_PARAMS` alter camera debug/AE behavior (`system/camerad/cameras/camera_qcom2.cc:31`, `system/camerad/cameras/camera_qcom2.cc:173`).

## Consumers

1. VERIFIED: sunnypilot model daemons connect to `VisionIpcClient("camerad", road/wide stream, ...)` (`sunnypilot/modeld/modeld.py:136`, `sunnypilot/modeld/modeld.py:145`, `sunnypilot/modeld_v2/modeld.py:149`, `sunnypilot/modeld_v2/modeld.py:158`).
2. VERIFIED: UI camera widgets connect to `VisionIpcClient` in a thread and receive `VisionBuf` frames (`selfdrive/ui/qt/widgets/cameraview.cc:314`, `selfdrive/ui/qt/widgets/cameraview.cc:324`, `selfdrive/ui/qt/widgets/cameraview.cc:344`).
3. VERIFIED: `encoderd` waits for available camerad streams and consumes VisionIPC buffers for encoding (`system/loggerd/encoderd.cc:52`, `system/loggerd/encoderd.cc:131`, `system/loggerd/encoderd.cc:133`, `system/loggerd/encoderd.cc:83`).

## Unknowns

- UNKNOWN: Sensor-specific register behavior, frame timing, and dropped-frame rates require target hardware.
- UNKNOWN: MX415-specific runtime behavior is not proven by these generic camerad sources unless the relevant sensor path is separately inspected and run.

