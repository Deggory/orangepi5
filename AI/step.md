# IMX415 Camera Transport Steps

## Latest Checkpoint - 2026-07-03 RKNN Spike-Hardened Runtime

Current active path:

```text
/dev/video11
-> CameraV4L2NV12
-> VisionIPC copy-first
-> cpp_remap
-> C++ NHWC float16 pack
-> FP16 RKNN vision/policy
-> modelV2 / drivingModelData / cameraOdometry
-> Qt overlays / downstream consumers
```

Spike hardening now done:

```text
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
RKNN_CPP_PACK=1
RKNN_DISABLE_GC=1
RKNN_MODEL_TASKSET_CORES=4-7
RKNN_TIMING_LOG_EVERY=0
RKNN_STAGE_TIMING_LOG_EVERY=0
```

Validated live `/dev/video11` result after hardening:

```text
modelExecutionTimeMs p50: 45.164 ms
modelExecutionTimeMs p95: 50.418 ms
modelExecutionTimeMs p99: 50.778 ms
modelExecutionTimeMs max: 51.396 ms
over60: 0
over70: 0
```

Next validation is full manager/UI/Panda/CAN and real-road calibration/control.
The older staged DMA-BUF notes below are retained as historical transport work.

Do not jump straight from `CameraMJPG` to full DMA-BUF. The correct path is staged.

## Current Path

```text
/dev/video11
-> tools/webcam/imx415_camera.py CameraAuto
-> tries CameraV4L2NV12 native NV12 first
-> falls back to CameraMJPG/OpenCV/PyAV if native V4L2 fails
-> tools/webcam/camerad.py
-> VisionIPC bytes
-> modeld / UI
```

## Target Path

```text
IMX415
-> RKISP
-> V4L2 native NV12/NV12M
-> copy-first VisionIPC first
-> DMA-BUF later
-> VisionIPC + EGLImage
```

## Current Verified State

```text
DONE: /dev/video11 is the required IMX415/RKISP road-camera node.
DONE: /dev/video11 exposes native NV12.
DONE: /dev/video11 accepts 1280x720 NV12.
DONE: 1280x720 NV12 is tight: 1382400 bytes.
DONE: kernel/V4L2 mmap streaming is stable at about 30 FPS.
DONE: CameraV4L2NV12 exists in tools/webcam/imx415_camera.py.
DONE: CameraV4L2NV12 direct webcamerad run publishes roadCameraState frames.
DONE: Full sunnypilot manager launches on Orange Pi HDMI display.
DONE: UI window is visible on X display :0 and webcamerad runs beside it.
DONE: Fast producer run reaches 30 Hz from /dev/video11 to VisionIPC/roadCameraState with IMX415_CAMERA_FPS=30.
DONE: /dev/video11 V4L2 buffers export DMA-BUF fds with VIDIOC_EXPBUF.
DONE BUT GUARDED: VisionIPC external-fd-backed buffer foundation exists behind IMX415_VIPC_EXTERNAL_FDS=1.
NEXT: measure T1/T2/T3 latency and verify modelV2/UI overlays on the copy-first path before enabling UI EGLImage or RKNN direct-fd work.
```

## Verified `/dev/video11` Result

The Orange Pi probe result is saved in:

```text
AI/imx415_probe_latest.md
```

The result confirmed `/dev/video11` exposes native RKISP/RKCIF YUV formats:

```text
UYVY
NV16
NV61
NV21
NV12
NM21
NM12
```

Current reported active format:

```text
Type: Video Capture Multiplanar
Pixel Format: NV12
Width/Height: 3840/2160
Number of planes: 1
Bytes per Line: 3840
Size Image: 12441600
```

Media graph summary:

```text
m00_b_imx415 7-001a
-> rockchip-csi2-dphy0
-> rockchip-mipi-csi2
-> rkcif-mipi-lvds2 video nodes
-> /dev/video11 as rkcif_tools_id2
```

Important warning:

```text
v4l2-ctl --get-parm failed with "Inappropriate ioctl for device"
```

So FPS must be measured from streaming/dequeue timing.

## Verified `1280x720 NV12` Stream Result

The Orange Pi stream test confirmed that `/dev/video11` accepts native `1280x720 NV12`:

```bash
v4l2-ctl -d /dev/video11 \
  --set-fmt-video=width=1280,height=720,pixelformat=NV12 \
  --stream-mmap=4 \
  --stream-count=200 \
  --stream-to=/dev/null \
  --stream-poll \
  --verbose
```

Driver-accepted format:

```text
Type: Video Capture Multiplanar
Width/Height: 1280/720
Pixel Format: NV12
Number of planes: 1
Bytes per Line: 1280
Size Image: 1382400
```

The frame size is exactly tight NV12:

```text
1280 * 720 * 3 / 2 = 1382400 bytes
```

The driver streamed 200 frames with stable timestamps:

```text
delta: about 33.3 ms
fps: about 30.00
bytesused: 1382400
timestamps: monotonic, source EOF
```

Meaning:

```text
/dev/video11 native NV12 copy-first path is valid at 1280x720.
Kernel/V4L2 capture can run at 30 FPS.
No stride repack is needed for this tested mode because bytesperline == width.
```

The current sunnypilot webcam camerad still has a 20 Hz `Ratekeeper`, so the full app may publish/send at 20 FPS unless that cadence is intentionally changed later. The kernel camera path itself has now proven 30 FPS at 720p NV12.

## Full Sunnypilot HDMI Run

This was run on the Orange Pi HDMI desktop:

```bash
DISPLAY=:0 \
XAUTHORITY=/run/user/1000/gdm/Xauthority \
XDG_RUNTIME_DIR=/run/user/1000 \
USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1 \
IMX415_CAMERA_BACKEND=v4l2_nv12 \
IMX415_CAMERA_TIMING=1 \
PYTHONPATH="$PWD" \
system/manager/manager.py
```

Before launch, onboarding was bypassed by setting:

```text
HasAcceptedTerms = current TermsVersion
CompletedTrainingVersion = current TrainingVersion
OpenpilotEnabledToggle = true
IsDriverViewEnabled = true
```

Verified running processes:

```text
system/manager/manager.py
./ui
tools.webcam.camerad
system.logmessaged
selfdrive.pandad.pandad
system.hardware.hardwared
system.statsd
```

X11 confirmed a visible UI window before the 2026-06-28 HDMI calibration:

```text
"ui" 800x420 on DISPLAY=:0
```

The later HDMI calibration found the physical panel is `HDMI-1` native `800x480@60.11`. The repo UI size was then changed to `800x480`, and matching non-PC screens use frameless fullscreen.

## Direct Camera-To-VisionIPC Timing Result

Direct camera run:

```bash
timeout 15s env ROAD_CAM=11 NO_DM=1 \
IMX415_CAMERA_BACKEND=v4l2_nv12 \
IMX415_CAMERA_TIMING=1 \
PYTHONPATH="$PWD" \
python -m tools.webcam.camerad
```

Verified startup lines:

```text
CameraV4L2NV12 configured 1280x720, stride=1280, sizeimage=1382400
CameraAuto selected CameraV4L2NV12 for /dev/video11
Starting listener for: camerad
```

Observed direct `webcamerad` timing before the fast-producer change:

```text
first frame wait: about 80 ms
steady frame interval: about 50.0 ms
computed app FPS: about 20.0
bytesused: 1382400
copy/validate/requeue: about 0.15-0.18 ms after warmup
```

Fast producer run:

```bash
timeout 12s env ROAD_CAM=11 NO_DM=1 \
IMX415_CAMERA_BACKEND=v4l2_nv12 \
IMX415_CAMERA_TIMING=1 \
IMX415_CAMERA_FPS=30 \
PYTHONPATH="$PWD" \
python -m tools.webcam.camerad
```

Observed fast-producer timing:

```text
webcamerad configured fps=30, vipc_buffers=40
steady frame interval: about 33.33 ms
computed app FPS: about 30.00
bytesused: 1382400
copy/validate/requeue: about 0.33-0.35 ms after warmup
```

Meaning:

```text
/dev/video11 -> Python V4L2 mmap -> tight NV12 copy -> VisionIPC send works.
The kernel can stream 30 FPS and webcamerad can now publish at 30 FPS with IMX415_CAMERA_FPS=30.
The measured Python copy/validate/requeue cost is still small, roughly 0.33-0.35 ms at 30 FPS after warmup.
```

## Camera-To-UI Latency Status

Do not claim a real camera-to-UI latency number yet.

What is measured:

```text
Kernel V4L2 stream cadence: about 33.3 ms per frame at 30 FPS.
Sunnypilot webcamerad publish cadence before fast mode: about 50.0 ms per frame at 20 FPS.
Sunnypilot webcamerad publish cadence with IMX415_CAMERA_FPS=30: about 33.3 ms per frame at 30 FPS.
Camera userspace copy/validate/requeue: about 0.33-0.35 ms after warmup at 30 FPS.
UI process: running and visible on HDMI.
webcamerad process: running beside UI.
```

What is not measured yet:

```text
capture timestamp -> VisionIPC receive in UI
VisionIPC receive -> Qt paint
capture timestamp -> visible HDMI pixel
modeld frame consume time
modelV2 publish time
AI overlay paint time
```

Current honest answer:

```text
Camera-to-VisionIPC producer path is working at 30 Hz app cadence when IMX415_CAMERA_FPS=30 is set.
True camera-to-UI latency is still unmeasured.
The next step is instrumentation, not guessing.
```

## Next Latency Split To Measure

Measure these three latencies separately using the real V4L2 kernel timestamp from `v4l2_buffer.timestamp` as the camera origin.

```text
T1: camera kernel timestamp
    -> VisionIPC send returns in camerad

T2: camera kernel timestamp
    -> modeld receives the VisionIPC frame

T3: camera kernel timestamp
    -> UI receives the VisionIPC frame and completes Qt/OpenGL paint
```

How to read the results:

```text
If T1 is high:
  camerad producer path is slower than expected.
  This includes V4L2 dequeue/copy/requeue, Python overhead, and VisionIPC send cost.

If T2 - T1 is high:
  modeld reader side or process scheduling is late.
  The producer may be fine, but modeld is not waking up or consuming fast enough.

If T3 - T1 is high:
  UI receive/render path is late.
  This is where EGLImage/direct GPU import may help after correctness is proven.
```

Important current-code detail:

```text
tools/webcam/imx415_camera.py currently prints the V4L2 kernel timestamp only in timing logs.
tools/webcam/camerad.py currently publishes synthetic monotonic timestampSof/timestampEof.
For true T1/T2/T3 measurement, wire the V4L2 timestamp through the frame metadata or add matched frame-id timing logs in camerad, modeld, and UI.
```

## IMX415 ISP / Sensor Control Discovery

Discovery was run on the Orange Pi and saved in `AI/imx415_controls_latest.md`.

Result:

```text
/dev/video11 exposes only read-only volatile pixel_rate through simple V4L2 controls.
/dev/video11 does not expose writable white_balance_auto_preset, noise_reduction_mode, or sharpness controls.
Writable sensor controls are on /dev/v4l-subdev2.
```

Writable `/dev/v4l-subdev2` controls:

```text
exposure: min=4 max=2242 default=2242 current=2025
analogue_gain: min=0 max=240 default=0 current=75
vertical_blanking: min=58 max=30575 default=58 current=58
horizontal_flip: bool default=0 current=0
vertical_flip: bool default=0 current=0
```

Profile implication:

```text
Morning/day/evening/night profiles can be added safely for exposure/gain style tuning.
AWB, noise reduction, and sharpness are not simple /dev/video11 --set-ctrl controls on this kernel.
Those require deeper Rockchip ISP/IQ tuning work later, likely around rkisp input params/IQ tooling.
```

## DMA-BUF / EGLImage Status

Target from `AI/BRAIN.md`:

```text
RKISP
-> V4L2
-> DMA-BUF NV12/NV12M
-> VisionIPC / EGLImage
```

Current implementation status:

```text
DONE: V4L2 mmap copy-first path works.
DONE: V4L2 buffers can be exported as DMA-BUF fds with VIDIOC_EXPBUF.
NOT DONE: VisionIPC does not yet consume external V4L2 DMA-BUF fds.
NOT DONE: UI does not yet import the IMX415 V4L2 DMA-BUF as EGLImage.
NOT DONE: RKNN does not yet consume the V4L2 DMA-BUF directly.
```

Validation command on Orange Pi:

```bash
timeout 6s env ROAD_CAM=11 NO_DM=1 \
IMX415_CAMERA_BACKEND=v4l2_nv12 \
IMX415_CAMERA_FPS=30 \
IMX415_CAMERA_TIMING=1 \
IMX415_CAMERA_DMABUF_EXPORT=1 \
PYTHONPATH="$PWD" \
python -m tools.webcam.camerad
```

Observed:

```text
CameraV4L2NV12 exported DMA-BUF fds: [11, 13, 15, 17]
steady frame interval: about 33.33 ms
computed app FPS: about 30.00
bytesused: 1382400
copy/validate/requeue: about 0.15-0.17 ms after warmup in this run
```

Meaning:

```text
The kernel/RKISP side supports DMA-BUF export.
The active frame transport is still copy-first because Python VisionIPC sends bytes.
DMA-BUF/EGLImage can reduce future CPU/memory copies, but the current measured copy cost is already small.
The bigger value is enabling UI/model/RKNN to share the same hardware buffer later.
```

Important implementation constraints:

```text
/dev/video11 currently reports NV12 with Number of planes: 1.
So the current DMA-BUF shape is one fd per frame buffer:
  fd + offset 0 for Y
  same fd + offset 921600 for interleaved UV

Do not use plane=1 unless we first switch to NM12/NV12M and validate two-plane capture.
Do not close producer fds immediately after send; V4L2 owns the buffers and consumers need stable duplicated fds.
Do not requeue a V4L2 buffer while UI/modeld/RKNN might still read it, or the kernel can overwrite the frame.
```

Why the pasted per-frame `SCM_RIGHTS` sketch is not the best fit for this repo:

```text
VisionIPC already passes fds to clients during buffer setup.
Normal per-frame VisionIPC messages send only buffer index + timestamps.
The cleaner path is to make VisionIPC buffers wrap/import external V4L2 DMA-BUF fds,
then keep the existing per-frame packet/index flow.
```

Orange Pi check on 2026-06-27:

```text
v4l2-ctl -d /dev/video11 --get-fmt-video confirmed:
  Pixel Format: NV12
  Number of planes: 1
  Size Image: 1382400

Rerunning the export probe while the HDMI manager/UI was up failed with:
  OSError: [Errno 16] Device or resource busy

Do not kill the running manager/UI just for this probe unless explicitly requested.
```

Next guarded implementation stages:

```text
1. Add VisionBuf support for external fds with one-fd NV12 metadata.
2. Add VisionIPC server setup for external V4L2 fd-backed buffers, env-gated and disabled by default.
3. Add safe frame-id/timestamp handling for external buffers without relying on an appended frame-id word.
4. Add a buffer lifetime/requeue policy so V4L2 does not overwrite frames still in use.
5. Add a UI/EGLImage import proof for the one-fd NV12 buffer.
6. Only after UI proof, connect model/RKNN memory import.
7. Keep fallback: IMX415_CAMERA_BACKEND=v4l2_nv12 copy-first must keep working.
```

## Can We Reach The 30 ms Camera-To-Planner/UI Target?

Short answer:

```text
Current measured stack: not proven, and probably not yet.
Target architecture: possible, but only after timing instrumentation and RKNN/model/UI work.
```

Why the current stack is not enough yet:

```text
Kernel camera can supply frames every ~33.3 ms at 30 FPS.
webcamerad can now publish at 30 Hz with IMX415_CAMERA_FPS=30, so the producer interval is ~33.3 ms.
UI also runs at 20 Hz, so visible paint can add up to another frame interval if unsynchronized.
Current Python copy cost is still small at ~0.33-0.35 ms in 30 Hz mode, but that is only one small part.
modeld, modelV2 publish, planner consume, and UI paint latency are not measured yet.
```

Important distinction:

```text
Frame interval is not the same as processing latency.
At 20 Hz, the system can process a frame quickly after it receives one, but the newest available frame may already be up to ~50 ms old.
For a hard under-30 ms camera-to-planner/UI goal, the producer/UI/model cadence must move beyond the current 20 Hz bottleneck or be tightly synchronized.
```

Rough target budget for under 30 ms:

```text
camera dequeue + copy/send: 1-3 ms
VisionIPC receive + image transform: 2-5 ms
RKNN vision + policy inference: 10-17 ms
model parse + modelV2 publish: 1-3 ms
planner consume: 1-3 ms
UI receive + paint: 4-8 ms
total target: about 19-39 ms depending on model/UI cost
```

What must change or be proven:

```text
1. Measure capture timestamp -> modeld receive.
2. Measure modeld receive -> modelV2 publish.
3. Measure modelV2 publish -> planner consume.
4. Measure camera frame -> UI VisionIPC receive -> Qt paint.
5. Keep IMX415_CAMERA_FPS=30 for fast producer testing, unless a consumer drops frames.
6. Move vision/policy inference to RKNN and prove it runs inside the budget.
7. Only then optimize DMA-BUF/RGA/EGLImage if copies become measurable bottlenecks.
```

Current conclusion:

```text
The /dev/video11 -> VisionIPC -> roadCameraState producer path is no longer the big blocker.
The main blockers for 30 ms are cadence, model inference, and UI/planner timing.
Do not claim the 30 ms target until the timestamps above are logged on the Orange Pi.
```

## Re-run `/dev/video11` Verification

Run on the Orange Pi:

```bash
v4l2-ctl -d /dev/video11 --list-formats-ext
v4l2-ctl -d /dev/video11 --get-fmt-video
v4l2-ctl -d /dev/video11 --get-parm
media-ctl -p
```

Or run the helper script:

```bash
python3 tools/webcam/imx415_probe.py
```

By default, it checks `/dev/video11`, prints the raw command output, recommends the next camera path, and saves:

```text
AI/imx415_probe_latest.md
```

The already-seen result says `/dev/video11` exposes:

```text
NV12
UYVY
NV16
NV61
NV21
NM21
NM12
```

This result decides the first native V4L2 camera class:

```text
CameraMJPG
-> CameraAuto
-> CameraV4L2NV12 copy-first first
-> CameraMJPG fallback only if native V4L2 fails
-> DMA-BUF only after copy-first correctness
```

## Measure Real Capture FPS

`VIDIOC_G_PARM` may fail on the RKISP/RKCIF node, so measure FPS by streaming frames instead of relying on `--get-parm`.

Quick kernel/V4L2 check on the Orange Pi:

```bash
v4l2-ctl -d /dev/video11 \
  --set-fmt-video=width=1280,height=720,pixelformat=NV12 \
  --stream-mmap=4 \
  --stream-count=200 \
  --stream-to=/dev/null \
  --stream-poll \
  --verbose
```

If `--set-fmt-video` does not work on the multiplanar node, try the same stream command without setting format first:

```bash
v4l2-ctl -d /dev/video11 \
  --stream-mmap=4 \
  --stream-count=200 \
  --stream-to=/dev/null \
  --stream-poll \
  --verbose
```

Then check what format was actually accepted:

```bash
v4l2-ctl -d /dev/video11 --get-fmt-video
```

Sunnypilot camera-path timing:

```bash
USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1 \
IMX415_CAMERA_BACKEND=v4l2_nv12 \
IMX415_CAMERA_TIMING=1 \
system/manager/manager.py
```

The native backend logs:

```text
wait=<capture dequeue wait> ms
interval=<time between dequeued frames> ms
fps=<1000 / interval>
copy/validate/requeue=<userspace copy cost> ms
bytesused=<driver payload bytes>
kernel_ts=<V4L2 buffer timestamp>
```

For 20 FPS, `interval` should be close to `50 ms`. For 30 FPS, it should be close to `33 ms`. If it is near `100 ms`, the camera path is effectively 10 FPS.

## Native NV12 Path Status

This is the active first path.

Status:

```text
1. CameraV4L2NV12 exists.
2. /dev/video11 accepts V4L2 NV12 at 1280x720.
3. Kernel/V4L2 stream test shows about 30 FPS.
4. Frame byte size is verified: 1382400 bytes.
5. Direct webcamerad run publishes roadCameraState from CameraV4L2NV12.
6. Fast webcamerad run publishes at 30 FPS with IMX415_CAMERA_FPS=30.
7. Full manager launches UI on Orange Pi HDMI display.
8. webcamerad runs beside UI when IsDriverViewEnabled is true.
9. Next: measure UI/model latency and verify road image/colors/overlays.
```

The producer cadence is now configurable. Use `IMX415_CAMERA_FPS=30` for fast IMX415 producer testing. If a consumer starts dropping frames, fall back to `IMX415_CAMERA_FPS=20` while measuring the slow stage.

## Other Format Paths Are Fallbacks Only

`NV12M`, packed YUV, and MJPG are not the first path now because `1280x720 NV12` is validated.

### If NV12 later breaks and `/dev/video11` exposes `NV12M`

Good path, but more careful because it is multi-plane.

Next steps:

```text
1. Add CameraV4L2NV12M or make CameraV4L2NV12 handle multi-plane.
2. Request V4L2_PIX_FMT_NV12M.
3. Read plane 0 as Y and plane 1 as interleaved UV.
4. Verify plane strides, offsets, and total bytes.
5. Copy planes into one tight NV12 buffer for current VisionIPC.
6. Only later consider passing plane DMA-BUF fds directly.
```

### If NV12 later breaks and only `YUYV` or `UYVY` works

Usable, but not ideal.

Next steps:

```text
1. Add a V4L2 YUYV/UYVY path only if NV12/NV12M is unavailable.
2. Convert YUYV/UYVY to NV12 with the lightest available method.
3. Prefer libyuv/RGA later instead of OpenCV BGR conversion.
4. Validate colors carefully because packed YUV mistakes show up fast.
```

### If native YUV later breaks and only `MJPG` works

Keep current `CameraMJPG` for now.

Next steps:

```text
1. Confirm the IMX415/kernel path is really only exposing MJPG at the selected node.
2. Check media-ctl for another RKISP output node that exposes NV12/NV12M.
3. Check whether v4l2-ctl can set a native format.
4. If no native YUV node exists, keep CameraMJPG as the temporary baseline.
```

### Validation Before DMA-BUF

Do not start DMA-BUF until the copy-first path passes:

```text
/dev/video11 opens every run
format and FPS are stable
frame size/stride is understood
UI colors are correct
modeld consumes frames
modelV2 publishes
no repeated/stale frames
camera-to-model timing is logged
```

Only after that:

```text
V4L2 DMA-BUF fd
-> VisionIPC fd/lifetime handling
-> EGLImage for UI
-> RKNN memory APIs where useful
```

## Output Contract To Preserve

Keep this identical while improving transport:

```text
tight NV12 bytes
width
height
frame id
timestamp
VisionIPC stream VISION_STREAM_ROAD
roadCameraState
```

This lets modeld and UI stay unchanged while the producer becomes faster.

## Under-30ms Project Order

The project target is:

```text
IMX415 /dev/video11
-> RKISP/V4L2
-> VisionIPC
-> modeld RKNN
-> modelV2
-> Qt road image + AI overlays + HUD
-> under 20-30 ms measured latency where the hardware allows it
```

Do the work in this order:

```text
1. Camera correctness:
   DONE for producer startup: CameraV4L2NV12 runs and UI launches on HDMI.
   STILL NEEDED: visually verify image colors/framing and no stale frames.

2. Camera timing:
   PARTIAL: copy/validate/requeue is about 0.15-0.18 ms at 20 Hz publish cadence.
   STILL NEEDED: log VisionIPC send/receive age and UI paint latency.

3. Model timing:
   remove unnecessary every-other-frame inference only after RKNN can sustain 20 Hz.

4. RKNN runner:
   add split driving_vision.rknn and driving_policy.rknn behind the existing model runner boundary.

5. Output safety:
   validate finite outputs and keep ONNX/Tinygrad fallback.

6. UI timing:
   measure VisionIPC receive to Qt paint and avoid extra RGB copies.

7. Zero-copy optimization:
   only after correctness, add DMA-BUF/RGA/EGLImage/RKNN memory handling.
```

Initial latency budget:

```text
camera capture + format path: 3-8 ms target
VisionIPC handoff: 1-3 ms target
RKNN vision + policy: 10-17 ms target
model parsing + message publish: 1-3 ms target
UI receive + paint overlay: 4-8 ms target
```

Current checkout should not be claimed under 30 ms until measured on Orange Pi 5. The current OpenCV/PyAV MJPG path and 10 Hz model output are bring-up behavior, not the final performance path.

## External-Fd VisionIPC Stage

Done now:

```text
V4L2 DMA-BUF fd
-> external-fd-backed VisionBuf
-> VisionIPC startup handshake shares fd metadata
-> per-frame VisionIPC packet sends buffer index + timestamps
```

Validation:

```text
Orange Pi build: PASS
Target: scons -u msgq_repo/msgq/visionipc/visionipc_pyx.so

VisionIPC external fd test: PASS
Target: .venv/bin/python -m pytest -q msgq_repo/msgq/visionipc/tests/test_visionipc.py::TestVisionIpc::test_send_external_buffer_index

/dev/video11 external-fd producer smoke test: PASS
Target command used IMX415_VIPC_EXTERNAL_FDS=1 and IMX415_CAMERA_TIMING=1.
```

Measured/observed:

```text
/dev/video11 exported fds: [11, 13, 15, 17]
format: 1280x720 one-plane NV12
bytesused: 1382400
requeue delay 1: about 29-30 FPS
requeue delay 2: bad with 4 buffers, alternates around 30 FPS / 15 FPS
```

Important correction:

```text
The V4L2 DMA-BUF fd is exportable but not CPU-mmapable on this RKISP driver.
VisionBuf must allow fd-only external buffers.
Do not build the future UI/model path assuming buf.addr is valid for this camera fd.
```

What remains next:

```text
1. Add UI EGLImage import for fd-only external VisionBuf.
2. Add modeld/RKNN fd/direct-memory input.
3. Add consumer release/ACK or another safe ownership policy before treating V4L2 QBUF lifetime as solved.
4. Keep copy-first path as the stable fallback.
```

## 2026-06-28 Step Update - RKNN Under 30 ms Average

Completed:

```text
1. Implemented prepare_cpu_remap() in C++.
2. Cached source offsets and fixed-point bilinear weights per projection/frame layout.
3. Added RKNN_PREPROCESS_BACKEND=cpp_remap.
4. Made cpp_remap the RKNN default when RKNN_PREPROCESS_BACKEND is unset.
5. Kept OpenCL as explicit fallback.
6. Kept old cpp path as correctness/debug reference.
7. Moved CameraMJPG/PyAV import into the MJPG fallback wrapper.
```

Measured result:

```text
cpp_remap preprocess avg:       3.325 ms
preprocess + vision + policy:  29.255 ms avg
p95 combined:                  30.379 ms
```

Next step:

```text
Do not chase more preprocess speed first.
Use the current speed headroom for validation:
  - replay/road-scene overlay correctness
  - restored board .venv dependencies for plannerd/soundd if needed
  - end-to-end latency logs from camera timestamp to model publish and UI paint
```
