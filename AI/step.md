# IMX415 Camera Transport Steps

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
NEXT: run full sunnypilot with IMX415_CAMERA_BACKEND=v4l2_nv12 and check UI/model path.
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

## Next Step: Full Sunnypilot Native-Camera Run

Run this on the Orange Pi:

```bash
USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1 \
IMX415_CAMERA_BACKEND=v4l2_nv12 \
IMX415_CAMERA_TIMING=1 \
system/manager/manager.py
```

Expected startup line from the native backend:

```text
CameraV4L2NV12 configured 1280x720, stride=1280, sizeimage=1382400
CameraAuto selected CameraV4L2NV12 for /dev/video11
```

Expected timing pattern:

```text
interval around 33 ms if the backend reads every kernel frame
interval around 50 ms if app-level Ratekeeper throttles effective publishing to 20 Hz
bytesused 1382400
copy/validate/requeue should stay small
```

Check during the run:

```text
UI shows road image.
Colors look correct.
No repeated/stale frames.
roadCameraState publishes.
modeld consumes frames.
modelV2 publishes.
Frame drops are not climbing.
```

If the native backend fails, `IMX415_CAMERA_BACKEND=v4l2_nv12` should fail loudly. For temporary fallback only:

```bash
USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1 \
IMX415_CAMERA_BACKEND=mjpg \
system/manager/manager.py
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

Next steps:

```text
1. CameraV4L2NV12 exists.
2. /dev/video11 accepts V4L2 NV12 at 1280x720.
3. Kernel/V4L2 stream test shows about 30 FPS.
4. Frame byte size is verified: 1382400 bytes.
5. Next: run sunnypilot with IMX415_CAMERA_BACKEND=v4l2_nv12.
6. Check UI colors, roadCameraState, modeld frame age, modelV2, and frame drops.
7. Decide later whether app-level camera cadence should remain 20 Hz or move toward 30 Hz after model/RKNN timing is known.
```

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
   run full sunnypilot with CameraV4L2NV12 and verify UI/model correctness.

2. Camera timing:
   log capture wait, conversion/copy, VisionIPC send, and frame drops.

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
