CURRENT CHECKPOINT 2026-07-03 - RKNN SPIKE-HARDENED LIVE PATH

Latest measured safe runtime:

- Active pipeline:
  `/dev/video11 -> CameraV4L2NV12 -> VisionIPC copy-first -> cpp_remap -> FP16 RKNN vision/policy -> modelV2/UI`.
- Active RKNN artifacts:
  `driving_vision_rk3588.rknn`, `driving_policy_rk3588.rknn`.
- Active safety-first NPU mask:
  `RKNN_VISION_CORE=NPU_CORE_0_1_2`, `RKNN_POLICY_CORE=NPU_CORE_0`.
- Active spike-hardening defaults:
  `RKNN_CPP_PACK=1`, `RKNN_DISABLE_GC=1`, `RKNN_MODEL_TASKSET_CORES=4-7`,
  `RKNN_TIMING_LOG_EVERY=0`, `RKNN_STAGE_TIMING_LOG_EVERY=0`.
- Performance lock target:
  CPU governors performance, big cores `2208000`, DMC `2112000000`,
  GPU `1000000000`, NPU `1000000000`.

Validation after spike hardening:

- Manual Orange Pi performance lock succeeded.
- Live `/dev/video11` 1000-sample RKNN test:
  `modelExecutionTimeMs p50=45.164`, `p95=50.418`, `p99=50.778`,
  `max=51.396`, `over60=0`, `over70=0`.
- Headless replay after spike hardening:
  `model_execution_ms p50=45.658`, `p95=49.909`, `p99=59.705`,
  `max=60.996`.
- `modeld` taskset proof:
  affinity changed from `0-7` to `4-7`.
- Qt replay with fresh NPU output was previously verified by blocking recorded
  `modelV2`/`drivingModelData`/`cameraOdometry` and running local RKNN `modeld`;
  screenshot showed road video plus fresh NPU path/lane overlay.

Current caveats:

- The live p99 proof is lean live mode (`webcamerad`, `modeld`,
  `calibrationd`), not final full manager + UI + Panda/CAN road approval.
- Replay is still useful for overlay/geometry checks, but replay p99 is harsher
  than live `/dev/video11`.
- Full UI from SSH needs a valid active X session/Xauthority. If the board is
  at the GDM login screen, Qt can abort with `Authorization required`.
- Zero-copy camera-to-model is still not implemented; safe runtime remains
  copy-first.

Older checkpoint retained below for DMA-BUF/UI context.

CURRENT CHECKPOINT 2026-06-27 - IMX415 DMA-BUF/UI STATUS

OLDER HANDOFF 2026-07-01, SUPERSEDED BY 2026-07-03 CHECKPOINT ABOVE:

- Full start-to-current port story: `AI/Omniscient/pipeline.md`.
- Active runtime: `/dev/video11 -> CameraV4L2NV12 -> VisionIPC copy-first -> cpp_remap -> FP16 RKNN vision/policy -> modelV2/UI`.
- Safety-first core default: `RKNN_VISION_CORE=NPU_CORE_0_1_2`, `RKNN_POLICY_CORE=NPU_CORE_0`.
- C++ pack default: `RKNN_CPP_PACK=1`.
- Timing log spam default for validation: `RKNN_TIMING_LOG_EVERY=0`, `RKNN_STAGE_TIMING_LOG_EVERY=0`.
- Superseded by 2026-07-03 live `/dev/video11` p99 proof above.

Finished / proven:

- `/dev/video11` native V4L2 NV12 works at 1280x720, one-plane, tight 1382400 bytes, about 30 FPS.
- The stable full runtime is still copy-first:
  `/dev/video11 -> CameraV4L2NV12 -> NV12 bytes -> VisionIPC -> UI/modeld`.
- DMA-BUF export works on the Orange Pi: observed fds `[11, 13, 15, 17]`.
- RKISP DMA-BUF fds are fd-only on this driver; CPU `mmap()` of those fds fails.
- VisionIPC external-fd foundation is implemented:
  external `VisionBuf`, `create_external_buffers_with_sizes(...)`, and `send_buffer_idx(...)`.
- Guarded external-fd camerad producer works with `IMX415_VIPC_EXTERNAL_FDS=1` and publishes buffer indexes at about 30 FPS.
- UI EGLImage consumer code is wired:
  aarch64/larch64 build uses `UI_EGL_DMABUF`, links EGL, and CameraWidget has copy-first and external-fd render paths.
- Orange Pi UI build passes with `-DUI_EGL_DMABUF`.
- On-screen `watch3` runtime proof passed when Qt is forced to EGL:
  `QT_XCB_GL_INTEGRATION=xcb_egl QT_OPENGL=es`.
- That run imported 4 external VisionIPC DMA-BUF buffers into EGLImage and displayed the live road-camera image.
- Full sunnypilot UI runtime proof also passed with the same Qt EGL launch environment.
- The full UI showed the live camera feed behind the onroad HUD while `camerad` was publishing fd-only external VisionIPC buffers.
- `modeld` now refuses fd-only external buffers cleanly instead of crashing.
- Orange Pi source files were backed up before replacement at `/tmp/sunnypilot_dmabuf_backup_20260627_155946`.

Still not finished:

- Full UI must be launched with the EGL Qt integration, or it falls back to an X11/GLX context where `eglGetCurrentDisplay()` is `EGL_NO_DISPLAY`.
- Full UI stdout/stderr grep is not enough because `selfdrive/ui/main.cc` installs `swagLogMessageHandler`; use screenshot/visual proof or swaglog capture for full UI logs.
- `modeld`/RKNN direct fd input is not implemented.
- Model overlays are not available in `IMX415_VIPC_EXTERNAL_FDS=1`.
- Consumer ACK/release policy for truly safe V4L2 DMA-BUF lifetime is not implemented.
- Full zero-copy UI + model runtime is not active.

Current safe rule:

- For real sunnypilot road image plus model overlays/HUD, use the copy-first runtime.
- For DMA-BUF UI testing only, use `IMX415_VIPC_EXTERNAL_FDS=1` plus
  `QT_XCB_GL_INTEGRATION=xcb_egl QT_OPENGL=es`.


DONE / FINISHED CURRENT PATH

/dev/video11
    |
    v
tools/webcam/imx415_camera.py
CameraAuto
    |
    |-- first choice:
    |   CameraV4L2NV12
    |   - V4L2 multiplanar mmap
    |   - requests 1280x720 NV12
    |   - validated tight NV12 size: 1382400 bytes
    |   - kernel stream test: about 30 FPS
    |   - optional DMA-BUF export probe: IMX415_CAMERA_DMABUF_EXPORT=1
    |   - DMA-BUF export validated with VIDIOC_EXPBUF
    |   - VisionIPC external-fd producer is guarded behind IMX415_VIPC_EXTERNAL_FDS=1
    |   - UI EGLImage consumer code builds and on-screen proof passed with Qt xcb_egl
    |   - modeld/RKNN direct fd input is not implemented
    |   - safe full runtime remains copy-first, not zero-copy
    |
    `-- fallback only:
        CameraMJPG
        - OpenCV decodes to BGR
        - PyAV converts BGR to NV12
    |
    v
tools/webcam/camerad.py
    |-- fast producer mode:
    |   IMX415_CAMERA_FPS=30
    |   WEBCAM_VIPC_BUFFERS=40
    |
    |-- VisionIPC: VISION_STREAM_ROAD
    `-- cereal: roadCameraState
    |
    +----------------------------------------------+
    |                                              |
    v                                              v
selfdrive/modeld/modeld.py                Qt CameraWidget
    |                                     receives the NV12 stream
    v                                              |
cpp_remap preprocessing                            v
512x256 model input                        OpenGL NV12 -> RGB display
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


CURRENT RESULT AFTER LATEST ORANGE PI RETRY

What is confirmed:

/dev/video11
    |
    |-- format: 1280x720 NV12
    |-- number of planes: 1
    |-- tight size: 1382400 bytes
    |-- kernel/camera cadence: about 30 FPS
    |
    v
CameraV4L2NV12
    |
    |-- DMA-BUF export retry: SUCCESS
    |-- exported fds observed: [11, 13, 15, 17]
    |-- steady frame interval: about 33.33 ms
    |-- copy/validate/requeue after warmup: about 0.33-0.35 ms
    |
    v
ACTIVE RUNTIME PATH

[Kernel V4L2 buffer]
    |
    |-- VIDIOC_EXPBUF proves DMA-BUF fd export works
    |   and guarded VisionIPC external-fd producer support exists
    |   but the full UI/model runtime still uses the copy-first path
    |
    `-- mmap payload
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

Current launch state:

DONE: direct webcamerad launch is running
DONE: direct selfdrive/ui/ui launch is running
DONE: IMX415 stream is active again after retry
DONE: /tmp/visionipc_camerad exists

Still not done:

NOT DONE: real full-stack zero-copy camera transport
DONE BUT GUARDED: VisionIPC external-fd-backed V4L2 buffer foundation
DIRECT WATCH3 PROOF PASSED WITH QT XCB_EGL: UI EGLImage import from the IMX415 DMA-BUF fd
NOT DONE: modeld/RKNN direct fd or direct memory input
NOT DONE: manager automatic child startup for webcamerad/UI

Correct zero-copy shape for current camera mode:

Because /dev/video11 is one-plane NV12, the future DMA-BUF path should be:

one fd per frame buffer
Y offset: 0
UV offset: 921600
stride: 1280
size: 1382400

Do not use a separate UV fd unless we first switch to and validate NM12/NV12M.

Bottom line:

The camera and DMA-BUF export door are proven.
The safe full system still uses the copy-first path.
The guarded VisionIPC external-fd producer and UI EGLImage code now exist and build on Orange Pi.
The direct CameraWidget/watch3 on-screen runtime test proves EGLImage import when Qt uses xcb_egl.
The full sunnypilot UI also displayed the live camera feed through the same external-fd/EGLImage path.
The next validation step is model/overlay integration without making fd-only mode the default full driving runtime.


NEW RESULT: GUARDED VISIONIPC EXTERNAL-FD SUPPORT

What was added:

DONE: VisionBuf can now wrap/import an external fd instead of always allocating its own /dev/shm buffer.
DONE: VisionIPC server can create external-fd-backed buffers during startup.
DONE: VisionIPC clients receive those fds during the normal startup handshake.
DONE: per-frame VisionIPC traffic stays as buffer index + timestamps.
DONE: Python VisionIpcServer has `create_external_buffers_with_sizes(...)`.
DONE: Python VisionIpcServer has `send_buffer_idx(...)`.
DONE: `tools/webcam/camerad.py` has guarded external mode:

```text
IMX415_VIPC_EXTERNAL_FDS=1
```

## Backup Point: RKNN FP16 NPU Proof And Core Policy

Date: 2026-06-27

Historical model folder state at this 2026-06-27 backup point:

```text
DELETED: selfdrive/modeld/models/driving_vision.onnx
DELETED: selfdrive/modeld/models/driving_policy.onnx
DELETED: selfdrive/modeld/models/dmonitoring_model.onnx
ADDED:   selfdrive/modeld/models/driving_vision.rknn
ADDED:   selfdrive/modeld/models/driving_policy.rknn
ADDED:   tools/rk3588/probe_split_rknn_fp16.py
```

Orange Pi RKNN proof:

```text
driving_vision.rknn loaded and ran on RK3588 NPU.
driving_policy.rknn loaded and ran on RK3588 NPU.
RKNNLite/API/runtime: 2.3.2
RKNN driver:          0.9.7
NPU/DMC locked:       1000000000 / 2112000000 Hz
Outputs:              finite on random FP16 inputs
```

Current safety-first replay-tested default:

```text
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0

reason: best replay p95/p99 behavior among tested masks after log spam removal
```

Why not `vision core0 / policy core1` as the first default:

```text
The policy model depends on the vision hidden_state, so the current driving
path is sequential. Split cores are useful for future isolation/concurrency,
but core0/core0 was faster in the measured random-input probe.
```

First RKNN modeld integration step at that checkpoint:

```text
DONE locally: selfdrive/modeld/modeld.py has an explicit/env-gated Python
RKNN backend using driving_vision.rknn and driving_policy.rknn.
```

Behavior:

- RKNN remains off by default.
- Enable with `OPENPILOT_MODELD_BACKEND=rknn` or `USE_RKNN=1`.
- Default core policy: `RKNN_VISION_CORE=NPU_CORE_0_1_2`, `RKNN_POLICY_CORE=NPU_CORE_0`.
- Default vision layout: `RKNN_VISION_LAYOUT=nhwc`.
- Default RKNN input cast: `RKNN_INPUT_DTYPE=float16`.
- The path runs finite-output checks before parser/publish.
- It logs RKNN vision/policy inference timing.
- Tinygrad fallback is used only if its artifacts are available; RKNN-only bring-up is allowed when the local Tinygrad files are absent.
- It still consumes copy-first VisionIPC buffers. `modeld` direct fd/DMA-BUF input remains not implemented.

Next validation:

```text
Run live IMX415 copy-first frames on the Orange Pi with RKNN enabled.
Validate finite checks, timing logs, parser output, modelV2, and UI overlays.
Do not move to C++/Cython or direct fd input until this passes.
```

Live validation update:

```text
PASS: live IMX415 copy-first RKNN smoke reached RKNN inference and modelV2 publish.
```

What ran on the Orange Pi:

- `tools.webcam.camerad` direct copy-first IMX415 producer.
- `selfdrive/modeld/modeld.py --demo` with:
  - `OPENPILOT_MODELD_BACKEND=rknn`
  - `RKNN_VISION_CORE=NPU_CORE_0_1_2`
  - `RKNN_POLICY_CORE=NPU_CORE_0`
  - `RKNN_VISION_LAYOUT=nhwc`
  - `RKNN_INPUT_DTYPE=float16`
  - `RKNN_TIMING_LOG_EVERY=1`
  - `RKNN_TINYGRAD_FALLBACK=0`
  - `RKNN_CPU_PREPROCESS=1`

Observed:

- RKNNLite2 loaded both `.rknn` models.
- VisionIPC connected to `1280 x 720` copy-first road stream.
- `RKNN modeld timing` logs appeared repeatedly.
- Representative timing: vision about `21.4-24.1 ms`, policy about `1.8-2.6 ms`.
- End-to-end model execution with Python CPU preprocess and publish path was about `39.5-48.8 ms`.
- `modelV2_publish` latency logs confirmed parser/publish path execution.

Important caveat:

- This is not final preprocessing. It used a smoke-only CPU NV12-to-6ch path because the existing RK OpenCL model-prep path failed on the board with `clEnqueueCopyBuffer` and `clEnqueueReadBuffer` assertions.
- Next real engineering step is to replace the smoke CPU preprocessing with a correct RK3588 path: RGA/OpenCV/C++/OpenCL-fixed preprocessing or direct RKNN input memory, then preserve the same RKNN parser/publish path.

OpenCL follow-up:

```text
PASS: normal OpenCL preprocessing path now runs in the live RKNN smoke.
```

What changed:

- Added explicit OpenCL error logging around the failing modeld preprocessing calls.
- Added `clFinish(q)` immediately after `run_transform()` in `DrivingModelFrame::prepare()`.
- Rebuilt `selfdrive/modeld/models/commonmodel_pyx.so` on the Orange Pi.

Live result with:

```text
RKNN_CPU_PREPROCESS=0
RKNN_DUPLICATE_CURRENT_FRAME=0
```

- `modeld` ran until timeout, not crash.
- `modelV2_publish` logs confirmed publish.
- Clean-run model execution stats:
  - avg `37.293 ms`
  - min `35.25 ms`
  - p50 `37.395 ms`
  - p95 `39.273 ms`
  - max `40.613 ms`
- RKNN vision avg `23.037 ms`.
- RKNN policy avg `2.217 ms`.

Current interpretation:

- RK3588 OpenCL basic copy/read is healthy.
- The added post-transform finish appears to stabilize the modeld OpenCL preprocessing chain enough for live RKNN smoke.
- Keep RGA/C++ as the next optimization path if `37 ms` model execution is still too high or if longer runs expose jitter.

Backup files:

```text
AI/backups/rknn-core0-checkpoint-20260627-215841.patch
AI/backups/rknn-core0-checkpoint-20260627-215841.manifest.txt
AI/backups/rknn-core0-checkpoint-untracked-text-20260627-215841.tar.gz
```

Current external-fd producer shape:

```text
/dev/video11
    |
    v
V4L2 one-plane NV12 DMA-BUF fd
    |
    v
VisionBuf external_fd=true
    |
    v
VisionIPC startup handshake sends fd to clients
    |
    v
per-frame send publishes buffer index + frame timestamps
```

Orange Pi validation:

```text
VisionIPC external fd unit test: PASS
  client received fd-backed buffer data and frame_id=4242

/dev/video11 external-fd camerad smoke test: PASS as producer
  exported fds: [11, 13, 15, 17]
  format: 1280x720 one-plane NV12
  bytesused: 1382400
  requeue delay 1: about 29-30 FPS
  requeue delay 2: caused 30/15 FPS alternation with only 4 V4L2 buffers
```

Important hardware finding:

```text
The RKISP DMA-BUF fd exports successfully,
but mmap() on that DMA-BUF fd fails on this driver.
```

Meaning:

```text
This camera DMA-BUF path must be treated as fd-only.
UI EGLImage import is wired, builds on Orange Pi, and passed direct watch3 runtime proof when Qt uses xcb_egl.
Future modeld/RKNN should import/read the fd with a direct memory path.
Do not assume the V4L2 DMA-BUF fd can be CPU-mapped.
```

Still not done:

```text
DIRECT WATCH3 PROOF PASSED WITH QT XCB_EGL: UI EGLImage import from this fd-only V4L2 DMA-BUF
NOT DONE: modeld/RKNN direct fd input
NOT DONE: consumer ACK/release protocol for truly safe V4L2 QBUF timing
NOT DONE: running the full UI/modeld stack with model overlays on external fd mode
```

Current safe runtime backup:

```text
Stable copy-first camerad was restarted on Orange Pi after the test.
The external-fd mode remains experimental and env-gated.
Default production/backup path is still copy-first NV12 -> VisionIPC memcpy.
```


BACKUP POINT: DMA-BUF BENEFIT AND SAFE RULE

What DMA-BUF gives later:

```text
Camera V4L2 buffer fd
    |
    |-- shared by fd/index instead of copied as NV12 bytes
    |
    +--> UI can import with EGLImage
    |
    `--> modeld/RKNN can use direct fd/direct memory input
```

Expected benefit when consumers are finished:

```text
less CPU copying
less memory bandwidth
lower camera-to-UI/model latency
more stable frame timing
better path for RKNN/NPU input
```

Current safety rule:

```text
Use IMX415_CAMERA_DMABUF_EXPORT=1 only as a probe.
Use IMX415_VIPC_EXTERNAL_FDS=1 only for guarded experiments.

Do not make DMA-BUF the default runtime yet because:
  - full driving runtime still needs modeld/RKNN direct fd input and buffer release validation
  - modeld/RKNN direct fd input is not done
  - V4L2 buffer release/ACK timing is not done
  - this RKISP DMA-BUF fd cannot be CPU mmap()ed

Known-good backup remains:
/dev/video11 -> V4L2 NV12 mmap -> copy NV12 bytes -> VisionIPC -> UI/modeld
```


NEW WORKING STEP: UI EGLIMAGE DMA-BUF CONSUMER WIRED

What changed in code:

```text
selfdrive/ui/SConscript
  - defines UI_EGL_DMABUF on aarch64/larch64
  - links EGL for aarch64/larch64 UI builds

selfdrive/ui/qt/widgets/cameraview.*
  - keeps the old CPU NV12 texture upload path
  - adds a runtime EGLImage path for external fd-backed VisionIPC buffers
  - imports one-plane NV12 DMA-BUF with:
      fd plane0 offset 0
      fd plane1 offset uv_offset
      DRM_FORMAT_NV12
  - draws external frames with GL_TEXTURE_EXTERNAL_OES
  - falls back to CPU upload for normal CPU-mapped VisionBufs

selfdrive/modeld/modeld.py
  - now refuses fd-only external VisionIPC buffers instead of crashing on null OpenCL/CPU mapping
```

New guarded UI test shape:

```text
USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1 \
IMX415_CAMERA_BACKEND=v4l2_nv12 \
IMX415_CAMERA_FPS=30 \
IMX415_VIPC_EXTERNAL_FDS=1 \
PYTHONPATH="$PWD" \
.venv/bin/python -m tools.webcam.camerad

DISPLAY=:0 \
PYTHONPATH="$PWD" \
./selfdrive/ui/ui
```

Expected result if EGL import works on Orange Pi:

```text
/dev/video11 V4L2 DMA-BUF fd
    |
    v
VisionIPC external fd-backed buffer
    |
    v
Qt CameraWidget EGLImage import
    |
    v
road image displayed without CPU NV12 upload in UI
```

Still not done:

```text
NOT DONE: modeld/RKNN direct fd input
NOT DONE: model overlays while IMX415_VIPC_EXTERNAL_FDS=1 is active
NOT DONE: consumer ACK/release protocol for truly safe V4L2 QBUF timing
DONE: Orange Pi UI build validation of UI_EGL_DMABUF
PARTIAL: Orange Pi external-fd producer runtime validation
DONE: visual/UI EGLImage import runtime proof with QT_XCB_GL_INTEGRATION=xcb_egl QT_OPENGL=es
DONE: full sunnypilot UI displayed live camera behind the onroad HUD in external-fd mode
```

Operational rule:

```text
Use external-fd mode only to test camera-to-UI zero-copy display.
Use copy-first mode for full UI + model overlays + driving pipeline.
```

Orange Pi validation update:

```text
PASS: copied guarded UI/modeld files to /home/d/sunnypilot-pc on Orange Pi
PASS: backed up replaced Pi files to /tmp/sunnypilot_dmabuf_backup_20260627_155946
PASS: scons -u selfdrive/ui/ui builds on Orange Pi with -DUI_EGL_DMABUF
PASS: fixed RK3588 build issues:
  - do not include GLES2/gl2ext.h from cameraview.h
  - use ::close(fd) inside CameraWidget
  - resolve eglCreateImageKHR / eglDestroyImageKHR / glEGLImageTargetTexture2DOES with eglGetProcAddress
  - tolerate EGL_NO_DISPLAY during cleanup/import
PASS: external-fd camerad producer test:
  - CameraV4L2NV12 exported fds [11, 13, 15, 17]
  - VisionIPC external DMA-BUF path selected
  - external buffer indexes cycled at about 30 FPS
PARTIAL: controlled camera-to-UI smoke test started camerad and UI, cleaned up processes, but UI log did not show the EGLImage import confirmation line during the short run.
```

Latest on-screen EGLImage proof:

```text
Date: 2026-06-27
Tool: selfdrive/ui/watch3
Launch requirement:
  DISPLAY=:0
  QT_XCB_GL_INTEGRATION=xcb_egl
  QT_OPENGL=es
  IMX415_VIPC_EXTERNAL_FDS=1

PASS: CameraWidget connected to VISION_STREAM_ROAD.
PASS: EGL display was current.
PASS: 4 VisionIPC external fd buffers were received:
  fd 16, 17, 18, 19
  size 1382400
  stride 1280
  uv_offset 921600
  cpu_mapped false
PASS: UI log showed:
  Imported 4 VisionIPC DMA-BUF buffers into EGLImage
PASS: on-screen X11 capture showed a live camera image in watch3.

Measured watch3 UI timing samples:
  ui_receive age: about 0.03-0.07 ms
  ui_paint age: usually about 0.17-0.34 ms, with one about 1.02 ms sample

Local pulled proof artifacts:
  /tmp/imx415_egl_watch3_xcbegl_20260627_163851/watch3.log
  /tmp/imx415_egl_watch3_xcbegl_20260627_163851/camerad.log
  /tmp/imx415_egl_watch3_xcbegl_20260627_163851/screen.png

Important caveat:
  The earlier full UI launch used an X11/GLX context, so eglGetCurrentDisplay()
  was EGL_NO_DISPLAY and EGLImage import could not happen.
  For this Orange Pi X11 desktop, the UI EGLImage path needs the Qt EGL launch env.
```

Full sunnypilot UI EGLImage proof:

```text
Date: 2026-06-27
Tool: selfdrive/ui/ui
Launch requirement:
  DISPLAY=:0
  QT_XCB_GL_INTEGRATION=xcb_egl
  QT_OPENGL=es
  IMX415_VIPC_EXTERNAL_FDS=1

Onroad force used for the test:
  publish deviceState.started = true
  publish pandaStates[0].ignitionLine = true
  publish pandaStates[0].ignitionCan = true
  write /data/params/d/OffroadStartupCompleted = 1

PASS: external-fd camerad producer ran at about 30 FPS.
PASS: full UI left offroad and drew the onroad HUD.
PASS: on-screen X11 capture showed the live IMX415 camera image behind the HUD.
PASS: because the VisionIPC buffers were fd-only external buffers with no CPU mapping,
      the displayed camera image proves the UI EGLImage path rendered.

Local pulled proof artifacts:
  /tmp/imx415_egl_fullui_20260627_164530/screen.png
  /tmp/imx415_egl_fullui_20260627_164530/camerad.log
  /tmp/imx415_egl_fullui_20260627_164530/summary.txt

Important logging caveat:
  The full UI installs swagLogMessageHandler, so qInfo()/qWarning() do not print
  to the redirected stdout/stderr log the same way watch3 does.
  The full UI proof is the on-screen image plus fd-only producer state.
```

## 2026-06-28 Repo Audit Before Orange Pi Sync

Status:

```text
STATIC/SYNTAX AUDIT: PASS
SOURCE CONTRACT AUDIT: PASS
LOCAL SCONS BUILD GRAPH: BLOCKED BY MISSING qmake ON THIS PC
SYNC DECISION: OK TO COPY TO ORANGE PI AFTER COMMIT
```

Checks run:

```text
git diff --check
python3 -m py_compile selfdrive/modeld/modeld.py tools/webcam/camerad.py tools/webcam/imx415_camera.py
python3 -m compileall -q tools/rk3588 system/hardware/rk3588
bash -n tools/rk3588/run_replay_overlay_bench.sh system/hardware/rk3588/install_performance_service.sh system/hardware/rk3588/rk3588_performance.sh
python3 -m py_compile system/manager/process_config.py selfdrive/controls/plannerd.py selfdrive/controls/controlsd.py selfdrive/car/card.py selfdrive/selfdrived/selfdrived.py selfdrive/locationd/locationd.py selfdrive/locationd/calibrationd.py
python3 -m compileall -q selfdrive/modeld tools/webcam tools/rk3588 system/hardware/rk3588
```

Result:

```text
No whitespace/diff errors.
Changed Python runtime and RK3588 tool files compile.
Changed shell scripts parse.
No source-level break found in the modeld -> modelV2 -> planning/control -> card -> sendcan -> pandad/Panda chain.
```

Caveat:

```text
scons -u -n selfdrive/modeld/models/commonmodel_pyx.so
scons -u -n selfdrive/ui/ui
```

could not run on this PC because `qmake` is missing during top-level `SConstruct`
evaluation. Earlier Orange Pi validation built `selfdrive/modeld/models/commonmodel_pyx.so`
and `selfdrive/ui/ui`; final build validation should be repeated on the Orange Pi after sync.

## 2026-06-28 RKNN cpp_remap Default Status

Status:

```text
RKNN DEFAULT PREPROCESS: cpp_remap
OPENCL: explicit fallback/comparison path
PYTHON CPU PREPROCESS: legacy smoke/debug path
```

Measured Orange Pi result:

```text
old cpp preprocess total:       38.779 ms
OpenCL fallback total:          37.293 ms
new cpp_remap total avg:        29.255 ms
new cpp_remap total p95:        30.379 ms
cpp_remap preprocess avg:        3.325 ms
```

Validation:

```text
PASS: local py_compile for modeld.py and imx415_camera.py
PASS: local git diff --check
PASS: Orange Pi py_compile for modeld.py and imx415_camera.py
PASS: Orange Pi live smoke without RKNN_PREPROCESS_BACKEND logged preprocess=cpp_remap
PASS: Orange Pi selfdrive/ui/ui rebuilt successfully
PASS: live UI stack showed webcamerad/ui/modeld/calibrationd alive
PASS: screenshot showed live camera + HUD + predicted-path overlay
```

Remaining caveats:

```text
soundd is missing sounddevice in the recreated board .venv.
plannerd is missing opendbc.can.parser_pyx in the recreated board .venv.
The visual proof is bench/indoor, so it is not real-road lane-line validation.
```

## 2026-07-05 Pi Connectivity And Model Dtype Snapshot

Current remote-access status from this PC:

```text
orangepi.local ping: reachable at 192.168.1.103, 0% packet loss
ssh d@orangepi.local: reaches SSH, authentication denied
ssh d@192.168.1.44: reaches SSH, authentication denied
last SSH error: Permission denied (publickey,password)
```

Interpretation:

```text
The Pi appears reachable on the network, but this host does not currently have
a working SSH auth path for user d. Do not treat the failed SSH checks as camera
or /dev/video11 detection failures.
```

Active model status:

```text
driving_vision_rk3588.rknn: active FP16/non-quantized RKNN baseline
driving_policy_rk3588.rknn: active FP16/non-quantized RKNN baseline
INT8: research only; previous attempts were faster but not road-valid
```
