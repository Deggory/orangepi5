# Current RK3588 FP16 Pipeline

This is the current working Orange Pi 5 / RK3588 model path. The active model
artifacts are FP16 RKNN builds, not INT8.

## Latest Checkpoint - 2026-07-05 Access And Model Sanity

This file is still the active FP16 RKNN pipeline reference. The only newer
2026-07-05 change is a status clarification:

```text
Pi network:     orangepi.local answered ping at 192.168.1.103
SSH:            d@orangepi.local and d@192.168.1.44 reached sshd
Current block:  authentication failed from this host with
                Permission denied (publickey,password)

Interpretation:
  The failed SSH checks do not prove the Pi, IMX415, RKISP, or /dev/video11
  failed. They only prove this host currently lacks a working SSH auth path.

Active models:
  driving_vision_rk3588.rknn
  driving_policy_rk3588.rknn
  non-quantized FP16 RKNN baseline, not INT8
```

## Previous Checkpoint - 2026-07-04 Camera And modeld Optimization

This is the current hardware-validation backup point after the live hardware
validation and camera/modeld optimization pass.

```text
Active camera/model path:
  /dev/video11 IMX415
  -> CameraV4L2NV12
  -> VisionIPC copy-first
  -> cpp_remap preprocessing
  -> C++ NHWC float16 pack
  -> FP16 RKNN vision/policy on RK3588 NPU
  -> modelV2 / drivingModelData / cameraOdometry
  -> Qt overlay and downstream consumers

Active stability knobs:
  RKNN_VISION_CORE=NPU_CORE_0_1_2
  RKNN_POLICY_CORE=NPU_CORE_0
  RKNN_CPP_PACK=1
  IMX415_V4L2_BUFFERS=3
  RKNN_DISABLE_GC=1
  RKNN_MODEL_TASKSET_CORES=4-7
  RKNN_TIMING_LOG_EVERY=0
  RKNN_STAGE_TIMING_LOG_EVERY=0

Performance lock target:
  DMC=2112000000
  NPU=1000000000
  GPU=1000000000
  A76 big cores=2208000
```

What was fixed:

```text
Camera capture now uses select() before DQBUF instead of sleep(0.001) polling.
V4L2 buffer default is 3; 2 buffers caused RKISP ping-pong starvation and 15 FPS.
Redundant V4L2 NV12 validate_tight_nv12 in camerad was removed.
Vision/policy RKNN inputs use inputs_pass_through where persistent buffers make it safe.
RKNN output copies now use pre-allocated _vision_out_buf and _policy_out_buf.
OpenCL preprocessing no longer hardcodes input_imgs/big_input_imgs keys.
Python auto-GC can now be disabled for RKNN modeld.
modeld is pinned to A76 big cores 4-7 in RK3588 helpers.
Replay/live RKNN helpers can call the RK3588 performance lock script.
Generated Orange Pi env includes the spike-hardening defaults.
Xauthority selection no longer forces a bad /run/user/1000 path.
```

Measured on hardware after the fix:

```text
RKISP buffer minimum:
  2 buffers: alternating 33ms / 66ms frame waits, effective 15 FPS
  3 buffers: solid 30.00 FPS, zero drops

DQBUF/copy/validate/requeue:
  before select(): about 0.73 ms
  after select():  about 0.15 ms after warmup

Live /dev/video11, 1000 samples:
  modelExecutionTimeMs p50: 45.164 ms
  modelExecutionTimeMs p95: 50.418 ms
  modelExecutionTimeMs p99: 50.778 ms
  modelExecutionTimeMs max: 51.396 ms
  over60: 0
  over70: 0

Headless replay log samples:
  model_execution_ms p50: 45.658 ms
  model_execution_ms p95: 49.909 ms
  model_execution_ms p99: 59.705 ms
  model_execution_ms max: 60.996 ms

Stage timing, live /dev/video11 cpp_remap:
  vision_input_pack: 1.67 ms
  cpp_remap preprocess: about 3.5 ms
  vision NPU: about 36 ms, roughly 80% of total
  policy NPU: about 2.7 ms
  output copies: about 0.013 ms each
  total: about 45 ms
```

Important interpretation:

```text
The older split-core setting had a slightly prettier p50, but worse p99/max.
The active default keeps all-core vision plus core0 policy because stable tail
latency matters more than median speed.

Replay p99 is not the same as live p99. Live /dev/video11 is currently much
more controlled than replay/UI/injection benches.

RKISP V4L2 timestamps are always zero on this kernel. Use monotonic dequeue
fallback timing; do not rely on kernel_ts as a real SOF/EOF timestamp.
```

## Current Status

```text
ACTIVE MODEL PATH:  /dev/video11 IMX415
                    -> CameraV4L2NV12
                    -> VisionIPC copy-first
                    -> cpp_remap preprocessing
                    -> driving_vision_rk3588.rknn
                    -> driving_policy_rk3588.rknn
                    -> modelV2 / drivingModelData / cameraOdometry
                    -> Qt overlay and normal downstream consumers

ACTIVE MODELS:      selfdrive/modeld/models/driving_vision_rk3588.rknn
                    selfdrive/modeld/models/driving_policy_rk3588.rknn

MODEL DTYPE:        non-quantized RKNN FP16
INT8 STATUS:        not active and not road-valid
REMOTE CHECK:       2026-07-05 SSH is auth-blocked from this host; camera
                    detection cannot be re-verified until SSH auth works again
ROAD STATUS:        live timing is validated; do not road-test until full
                    manager/UI/Panda/CAN and real-road calibration validation pass
```

The FP16 replay path is the current good reference. INT8 and MMSE attempts were
fast but produced quantized/steppy path and lane geometry, so they must not be
used as the active road-candidate model path.

## Live Camera Path

```text
/dev/video11
    |
    |-- Sony IMX415 through RKISP/RKCIF
    |-- current target node: /dev/video11
    |-- validated format: 1280x720 NV12
    |-- tight NV12 frame size: 1382400 bytes
    |-- kernel stream rate: about 30 FPS
    v
tools/webcam/imx415_camera.py
CameraAuto -> CameraV4L2NV12
    |
    |-- V4L2 mmap capture
    |-- copy-first runtime
    |-- not full zero-copy yet
    v
tools/webcam/camerad.py
    |
    |-- selected by USE_WEBCAM=1 ROAD_CAM=11
    |-- use NO_DM=1 for road-camera-only bench runs
    |-- publishes VisionIPC VISION_STREAM_ROAD
    `-- publishes roadCameraState
    |
    +-------------------------------------------+
    |                                           |
    v                                           v
selfdrive/modeld/modeld.py              Qt CameraWidget
    |                                    displays road video
    v
cpp_remap preprocessing
    |
    |-- RKNN_PREPROCESS_BACKEND=cpp_remap
    |-- C++ calibrated bilinear homography
    |-- projection-keyed remap/source-index/weight tables
    |-- tables rebuild only when projection/frame layout changes
    |-- prepares both input_imgs and big_input_imgs
    v
512x256 packed temporal model tensors
    |
    v
RKNN FP16 split model path
    |
    |-- OPENPILOT_MODELD_BACKEND=rknn
    |-- RKNN_VISION_LAYOUT=nhwc
    |-- RKNN_INPUT_DTYPE=float16
    |-- RKNN_DUPLICATE_CURRENT_FRAME=0
    |-- RKNN_VISION_CORE=NPU_CORE_0_1_2 by default
    |-- RKNN_POLICY_CORE=NPU_CORE_0 by default
    |
    |-- driving_vision_rk3588.rknn
    |   - source ONNX contract: output (1, 632)
    |   - hidden_state slice: 117:-3
    |
    `-- driving_policy_rk3588.rknn
        - source ONNX contract: output (1, 5884)
        - policy inputs: desire, traffic_convention,
          lateral_control_params, prev_desired_curv, features_buffer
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
    +-------------------------------------------+
    |                                           |
    v                                           v
Qt ModelRenderer                         Driving/control consumers
    |                                     |
    |-- path/lane/road-edge overlay       |-- plannerd
    |-- lead markers                      |-- radard
    |-- timing HUD                        |-- calibrationd/locationd
    v                                     |-- selfdrived
AnnotatedCameraWidget                    `-- controlsd -> card -> sendcan -> pandad/Panda
```

## Replay Validation

Use replay as the repeatable bench path for checking path/lane geometry before
trusting any model artifact.

```text
tools/replay/replay --demo --start 60
    |
    |-- publishes replay VisionIPC road frames
    |-- publishes replay roadCameraState / liveCalibration / carState / radarState
    |-- blocks recorded modelV2, drivingModelData, cameraOdometry
    v
tools/rk3588/run_replay_rknn_qt_bench.sh
    |
    |-- starts replay_state_injector.py for bench onroad UI state
    |-- starts selfdrive/modeld/modeld.py --demo
    |-- starts selfdrive/ui/ui unless RK3588_REPLAY_SKIP_UI=1
    v
fresh FP16 RKNN modelV2
    |
    v
Qt road video + fresh RKNN path/lane/lead overlay
```

Current FP16 replay baseline from Orange Pi:

```text
OPENPILOT_PREFIX=rk3588-fp16-replay-check
OPENPILOT_MODELD_BACKEND=rknn
MODELD_VISION_RKNN_PATH=driving_vision_rk3588.rknn
MODELD_POLICY_RKNN_PATH=driving_policy_rk3588.rknn
RKNN_PREPROCESS_BACKEND=cpp_remap
RKNN_DUPLICATE_CURRENT_FRAME=0

headless replay after spike hardening:
  vision p50:          about 35.4 ms
  vision p99:          about 40.3 ms
  policy p50:          about 2.8 ms
  policy p99:          about 3.3 ms
  preprocess p50:      about 3.9 ms
  modelExecution p50:  about 45.7 ms
  modelExecution p99:  about 59.7 ms
  modelExecution max:  about 61.0 ms

geometry:
  path/lane values move continuously
  no INT8-style fixed stepping
  inner lane probabilities are strong
```

Recent FP16 Qt replay run:

```text
OPENPILOT_PREFIX=rk3588-fp16-ui-check
DISPLAY=:0
tools/rk3588/run_replay_rknn_qt_bench.sh --demo --start 60

Recorded model messages were blocked, local RKNN modeld published fresh modelV2,
and Qt drew the replay road video with fresh NPU path/lane overlay.
```

## What Was Removed

The following are no longer part of the active project path:

```text
tools/rknn/
*_int8.rknn
*_int8_fp32.rknn
*_mmse_11.rknn
*_fp32.onnx INT8-promotion artifacts
/tmp/rknn-mmse-cpu-venv
/tmp/rknn-mmse-out
```

Reason:

```text
INT8 normal, INT8 FP32-before-quantization, 300-sample normal calibration,
mixed FP16/INT8 pairs, and PC-built MMSE-11 all produced bad replay geometry.

The common failure was quantized/steppy modelV2 path/lane behavior.
Speed improved, but correctness failed.
```

## Useful RK3588 Tools Kept

```text
tools/rk3588/convert_onnx_opset.py
tools/rk3588/convert_model_to_rknn.py
tools/rk3588/write_split_rknn_metadata.py
tools/rk3588/probe_split_rknn_fp16.py
tools/rk3588/probe_rknn_model.py
tools/rk3588/compare_onnx_rknn_video.py
tools/rk3588/dump_model_preprocess_video.py
tools/rk3588/collect_modelv2_stats.py
tools/rk3588/inspect_replay_route.py
tools/rk3588/replay_state_injector.py
tools/rk3588/run_replay_rknn_qt_bench.sh
tools/rk3588/run_replay_overlay_bench.sh
tools/rk3588/run_live_webcam_rknn.py
tools/rk3588/setup_orangepi_env.sh
tools/rk3588/start_orangepi_sunnypilot.sh
tools/rk3588/preflight_orangepi.sh
tools/rk3588/probe_cpp_warp_preprocess.cpp
```

The old copied `tools/rk3588/runner/` folder was removed. It was not wired into
the working FP16 path and contained stale SNPE/thneed/ONNX assumptions. The only
idea worth carrying forward is a future minimal C++/Cython RKNN runner built for
this repo's current 2-input vision and 5-input policy contracts.

## Current Speed Picture

Current FP16 is correct enough to use as the reference, but it is not yet as
fast as the old compact/stale split artifacts.

```text
Old compact/stale artifact timing:
  preprocess + vision + policy: about 29-30 ms
  geometry: failed or stale, not usable as proof

Current FP16 full-output artifact timing:
  preprocess + vision + policy: about 44-45 ms p50
  full modelExecutionTime: about 53-55 ms
  geometry: much healthier in replay
```

Stage timing probe on 2026-07-01 with extra RKNN timing enabled:

```text
cpp_remap preprocess:      about 3.7 ms p50
vision NHWC float16 pack:  about 5.6 ms p50
vision RKNN:               about 31.6 ms p50
policy input pack:         about 0.09 ms p50
policy RKNN:               about 9.1 ms p50
policy parse:              about 0.5 ms p50
fill_model_msg:            about 0.9 ms p50
modelV2 publish:           about 0.04 ms p50
```

An attempted faster NumPy form, `transpose(...).astype(float16)`, reduced the
visible pack time to about `4.5 ms`, but returned a non-C-contiguous NHWC array
and made RKNN vision jump to about `42 ms`. Keep the C-contiguous NHWC float16
buffer path unless the C++ bridge replaces it.

Env-gated C++ pack probe on 2026-07-01:

```text
RKNN_CPP_PACK=1

pack parity: exact vs Python C-contiguous pack
microbench per vision input:
  Python copyto pack: about 2.815 ms p50
  C++ lookup pack:    about 0.785 ms p50

replay medians:
  vision input pack:  about 1.664 ms p50
  cpp_remap:          about 3.665 ms p50
  vision RKNN:        about 30.909 ms p50
  policy RKNN:        about 9.002 ms p50
  modelExecutionTime: about 46.881 ms p50
```

This is a real speed win while preserving FP16 replay geometry. Keep it behind
`RKNN_CPP_PACK=1` until it gets a longer UI/live run and the source is reviewed.

NPU core-mask probe on Orange Pi:

```text
vision=NPU_CORE_0,     policy=NPU_CORE_0: vision 31.68 ms, policy 9.49 ms
vision=NPU_CORE_0_1_2, policy=NPU_CORE_0: vision 31.04 ms, policy 9.02 ms
vision=NPU_CORE_0_1,   policy=NPU_CORE_2: vision 32.34 ms, policy 8.97 ms
```

Core masks alone do not solve speed. They may save about 0.5 ms, but the larger
wins need runtime and graph/preprocess work.

## Next Speed Plan

Priority order:

1. Preserve replay geometry and the current NHWC float16 input contract.
2. Promote the env-gated C++ NHWC float16 pack after longer replay/live validation.
3. Move RKNN C API calls into a minimal C++ bridge only after the pack path is stable.
4. Keep Python publish/fill paths at first, because they are now measured under
   about 1-1.5 ms per frame.
5. Optimize `cpp_remap` only after the bridge is proven, since it is already
   about 3.7 ms p50.
6. Consider a fuller C++ modeld runner for the current FP16 split
   model contracts.
es, we tried the next safe squeeze.
I did not jump straight into fill_model_msg Cython because that touches capnp message semantics for maybe ~0.5 ms gain. Riskier, smaller payoff.
Instead I tried the safer pack improvement first: make the C++ pack write into reusable buffers instead of allocating fresh arrays.
Result:
C++ pack allocating output:  ~0.757 ms per input
C++ pack into reused buffer: ~0.755 ms per input
So allocation was basically not the bottleneck.
Replay result with the reused-buffer C++ pack:
vision input pack p50: 1.460 ms
previous C++ pack:     1.664 ms
old Python pack:       5.614 ms
Full replay timing:
vision RKNN p50:       31.190 ms
policy RKNN p50:       9.051 ms
cpp_remap p50:         3.728 ms
modelExecution p50:    47.130 ms
So we gained a small extra ~0.2 ms on pack time, but full timing stays around 47 ms because the NPU and preprocess noise dominate now.
Meaning:
Python pack -> C++ pack: big win, ~4 ms saved
C++ pack -> reused C++ pack: tiny win, ~0.2 ms saved
NEON pack from here: maybe another small win, but not another 5 ms
Cython fill_model_msg: possible, but low priority/riskier
My honest recommendation: keep RKNN_CPP_PACK=1, do live /dev/video11 validation next. After that, the next meaningful speed work is not fill_model_msg; it is either RKNN C API bridge or model/artifact-level optimization.
Likely useful changes:

```text
RKNN runtime:
  - avoid Python object/list allocation per frame where possible
  - reuse contiguous input arrays/buffers
  - avoid unnecessary output copies
  - investigate C++ RKNN API wrapper only for vision/policy FP16 contracts

Vision input:
  - current path prepares NCHW, then Python transposes to NHWC
  - test whether rebuilding RKNN for NCHW input avoids transpose overhead
  - test whether RKNN can accept the prepared uint8 tensor without changing semantics

Preprocess:
  - cpp_remap p50 is already about 3.7 ms
  - replace temporal-history memmove with ring/pointer swap if profiling shows it matters
  - consider NEON or row threading only after parity is protected

Graph/conversion:
  - rebuilding FP16 on PC with the same Toolkit/options should not improve NPU speed
  - speed changes require different graph/export/options/layout, not merely a different host
  - any new artifact must pass replay path/lane parity before use
```

## Guardrails

Keep these rules:

```text
1. FP16 _rk3588.rknn files are the current baseline.
2. Replay geometry decides whether a model artifact is usable.
3. File size and finite random-output probes are not correctness proof.
4. Do not reintroduce INT8 as an active path until geometry parity is solved.
5. Do not change camera target away from IMX415 /dev/video11 unless explicitly requested.
6. Do not trust a speed optimization until Qt/replay path/lane overlay still looks sane.
```
