# IMX415 Camera Transport Steps

Do not jump straight from `CameraMJPG` to full DMA-BUF. The correct path is staged.

## Current Path

```text
/dev/video11
-> tools/webcam/camera.py CameraMJPG
-> OpenCV decodes to BGR
-> PyAV converts BGR to NV12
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

## Next Step: Verify `/dev/video11`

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

Record whether `/dev/video11` exposes:

```text
NV12
NV12M
YUYV
UYVY
MJPG
other formats
```

This result decides the first native V4L2 camera class:

```text
CameraMJPG
-> CameraV4L2NV12 copy-first
-> DMA-BUF only after copy-first correctness
```

## After You Get The Format Info

Use the `/dev/video11` result to choose the next path.

### If `/dev/video11` exposes `NV12`

Best first path.

Next steps:

```text
1. Add CameraV4L2NV12.
2. Open /dev/video11 with V4L2.
3. Request 1280x720, 20 FPS, V4L2_PIX_FMT_NV12.
4. Use mmap or read buffers.
5. Verify frame byte size is width * height * 3 / 2.
6. Send the native NV12 bytes through the existing VisionIPC send path.
7. Check UI colors, modeld frame age, modelV2, and frame drops.
```

### If `/dev/video11` exposes `NV12M`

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

### If `/dev/video11` exposes `YUYV` or `UYVY`

Usable, but not ideal.

Next steps:

```text
1. Add a V4L2 YUYV/UYVY path only if NV12/NV12M is unavailable.
2. Convert YUYV/UYVY to NV12 with the lightest available method.
3. Prefer libyuv/RGA later instead of OpenCV BGR conversion.
4. Validate colors carefully because packed YUV mistakes show up fast.
```

### If `/dev/video11` exposes only `MJPG`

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

## If The Orange Pi Is Not Available Yet

Assume `/dev/video11` will expose one of these formats:

```text
NV12
NV12M
YUYV/UYVY
MJPG
```

The next code milestone should be format-aware camera transport, not DMA-BUF yet.

Build a camera selection layer around `tools/webcam/camera.py` and `tools/webcam/camerad.py`:

```text
CameraAuto
  -> prefer CameraV4L2NV12 if native NV12 exists
  -> prefer CameraV4L2NV12M if native NV12M exists
  -> use packed-YUV converter if only YUYV/UYVY exists
  -> fall back to existing CameraMJPG if only MJPG works
```

Keep the output contract identical:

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
   build native V4L2 copy-first paths and keep CameraMJPG fallback.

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
