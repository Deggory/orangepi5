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
    |   - IMPORTANT: DMA-BUF fds are not used by VisionIPC/UI/modeld yet
    |   - active runtime is still copy-first, not zero-copy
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
OpenCL warp and YUV packing                        v
512x256 model input                        OpenGL NV12 -> RGB display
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
    |   but the fd is not consumed by VisionIPC/UI/modeld yet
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

NOT DONE: real zero-copy camera transport
DONE BUT GUARDED: VisionIPC external-fd-backed V4L2 buffer foundation
NOT DONE: UI EGLImage import from the IMX415 DMA-BUF fd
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
The active system still uses the old copy-first path.
The next real implementation step is external-fd-backed VisionBuf/VisionIPC support with copy-first fallback preserved.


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
Future UI should import the fd with EGLImage.
Future modeld/RKNN should import/read the fd with a direct memory path.
Do not assume the V4L2 DMA-BUF fd can be CPU-mapped.
```

Still not done:

```text
NOT DONE: UI EGLImage import from this fd-only V4L2 DMA-BUF
NOT DONE: modeld/RKNN direct fd input
NOT DONE: consumer ACK/release protocol for truly safe V4L2 QBUF timing
NOT DONE: running the full UI/modeld stack on external fd mode
```

Current safe runtime backup:

```text
Stable copy-first camerad was restarted on Orange Pi after the test.
The external-fd mode remains experimental and env-gated.
Default production/backup path is still copy-first NV12 -> VisionIPC memcpy.
```
