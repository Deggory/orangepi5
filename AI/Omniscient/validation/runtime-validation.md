# Runtime Validation

Status: updated for Orange Pi 5 / RK3588 / IMX415 work through 2026-07-03.

## Validated On Orange Pi 5

Camera:

```text
/dev/video11 is the intended IMX415/RKISP road-camera node.
/dev/video11 exposes native NV12.
/dev/video11 accepts 1280x720 NV12.
1280x720 NV12 is tight: bytesperline=1280, sizeimage=1382400.
V4L2 mmap streaming is stable at about 30 FPS.
CameraV4L2NV12 publishes VisionIPC road frames and roadCameraState.
```

UI:

```text
Orange Pi HDMI panel reports native 800x480.
Qt UI builds and runs at 800x480.
Road image, HUD, and model overlay plumbing have been shown on HDMI.
Model overlays are gated until liveCalibration is calibrated.
```

DMA-BUF proof:

```text
/dev/video11 V4L2 buffers export DMA-BUF fds.
VisionIPC external-fd producer foundation exists behind IMX415_VIPC_EXTERNAL_FDS=1.
Qt EGLImage import can show live camera frames when Qt uses xcb_egl / OpenGL ES.
Full modeld/RKNN direct-fd consumption is not active.
```

RKNN model runtime:

```text
RKNNLite2 2.3.2 loads FP16 driving_vision_rk3588.rknn and driving_policy_rk3588.rknn.
RKNN driver reported as 0.9.7 during board validation.
FP16 replay publishes fresh modelV2 / drivingModelData / cameraOdometry.
cpp_remap preprocessing is active and measured around 3.3-3.7 ms.
RKNN_CPP_PACK=1 C++ NHWC float16 packing is byte-equivalent to Python packing.
```

Replay spike validation:

```text
Clean Qt replay, log spam off:
  p50 42.111 ms, p95 62.933 ms, p99 70.389 ms, max 79.717 ms.

Clean headless replay, log spam off:
  p50 46.017 ms, p95 49.889 ms, p99 70.523 ms, max 75.723 ms.

Headless replay retest:
  2800 samples, p50 46.172 ms, p95 50.493 ms, p99 70.901 ms, max 82.692 ms.
```

Spike hardening validation:

```text
After RKNN auto-GC disable, A76 taskset pinning, and RK3588 performance locks:

Headless replay:
  p50 45.658 ms, p95 49.909 ms, p99 59.705 ms, max 60.996 ms.

Live /dev/video11 lean run:
  1000 samples, p50 45.164 ms, p95 50.418 ms,
  p99 50.778 ms, max 51.396 ms, over60 0, over70 0.
```

Current safety-first RKNN core default:

```text
RKNN_CPP_PACK=1
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
RKNN_TIMING_LOG_EVERY=0
RKNN_STAGE_TIMING_LOG_EVERY=0
RKNN_DISABLE_GC=1
RKNN_MODEL_TASKSET_CORES=4-7
RK3588_LOCK_PERFORMANCE=1
```

## Rejected Runtime Paths

```text
INT8 normal, FP32-before-INT8, 300-sample INT8, and MMSE-11:
  rejected because replay geometry was bad/quantized/steppy.

Direct current-artifact NCHW/uint8 runtime switch:
  rejected because replay geometry failed.

fd-only external VisionIPC for model runtime:
  rejected as active runtime because modeld/RKNN direct-fd input is not implemented.
```

## Still Unknown / Required Before Road Use

```text
Full manager/UI/Panda/CAN p99 with live /dev/video11.
Real-road calibration behavior and overlay sanity.
Panda/CAN connection, safety mode, sendcan path, and physical actuation.
Full thermal/frequency stability under live camera + RKNN modeld + UI.
Driver monitoring / soundd / plannerd dependency completeness on the board.
Long-duration manager-run behavior, watchdog behavior, and logging health.
```

Conclusion:

```text
This repo has target-board camera, UI, RKNN, replay, and timing validation.
It does not yet have full vehicle-control or road-driving validation.
```
