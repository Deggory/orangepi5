"""IMX415 camera helpers for the Orange Pi 5 road-camera path.

Purpose:
- Keep the project camera target fixed on Sony IMX415 at /dev/video11.
- Prefer native V4L2 NV12 frames from RKISP/RKCIF when the kernel exposes them.
- Preserve the current sunnypilot userspace contract: tight NV12 bytes sent through
  VisionIPC, with roadCameraState publishing unchanged.
- Keep CameraMJPG available as a fallback while native capture is still being
  validated on hardware.

Useful environment variables:
- IMX415_CAMERA_BACKEND=auto|v4l2_nv12|mjpg
  auto tries native V4L2 NV12 first, then falls back to MJPG.
- IMX415_CAMERA_WIDTH / IMX415_CAMERA_HEIGHT
  requested V4L2 capture size, defaulting to 1280x720.
- IMX415_CAMERA_TIMING=1
  prints dequeue wait, inter-frame FPS, copy cost, payload size and kernel timestamp.
- IMX415_DUMP_FRAMES_DIR=/path
  dumps a few raw NV12 frames and luma PGM previews for layout inspection.
- IMX415_CAMERA_DMABUF_EXPORT=1
  exports each V4L2 capture buffer with VIDIOC_EXPBUF and logs the DMA-BUF fds.
  This validates the next zero-copy milestone without changing the working
  copy-first VisionIPC send path yet.
- IMX415_VIPC_EXTERNAL_FDS=1
  exports V4L2 DMA-BUF fds for a guarded VisionIPC external-fd path. This is
  experimental because V4L2 requeue is delayed by frame count, not by UI/modeld
  consumer acknowledgements yet.
"""

import os
import ctypes
import fcntl
import mmap
import select as _select
import time
from collections import namedtuple
from pathlib import Path

ExternalV4L2Frame = namedtuple("ExternalV4L2Frame", ["buffer_index", "bytesused", "kernel_timestamp_ns"])


def expected_nv12_size(width, height):
  """Return the byte count for tight NV12: full Y plane plus half-size UV plane."""
  return width * height * 3 // 2


def validate_tight_nv12(nv12, width, height, source="camera"):
  """Fail fast if a backend emits padded or truncated NV12 bytes."""
  expected_size = expected_nv12_size(width, height)
  actual_size = len(nv12)
  if actual_size != expected_size:
    raise ValueError(f"{source} produced non-tight NV12: got {actual_size} bytes, expected {expected_size} for {width}x{height}")


class CameraFrameDumper:
  """Optional debug dumper for checking frame layout outside sunnypilot."""

  def __init__(self, camera_name):
    # Empty env var means no dumps, so normal driving runs do not write frames.
    dump_dir = os.getenv("IMX415_DUMP_FRAMES_DIR")
    self.dump_dir = Path(dump_dir) if dump_dir else None
    self.dump_limit = int(os.getenv("IMX415_DUMP_FRAME_COUNT", "3"))
    self.camera_name = camera_name

  def dump(self, frame_id, nv12, width, height):
    # Stop after a few frames to avoid filling storage on the Orange Pi.
    if self.dump_dir is None or frame_id >= self.dump_limit:
      return

    self.dump_dir.mkdir(parents=True, exist_ok=True)
    prefix = self.dump_dir / f"{self.camera_name}_{frame_id:06d}_{width}x{height}"
    prefix.with_suffix(".nv12").write_bytes(nv12)

    # Luma-only PGM makes stride/layout mistakes visible without a YUV viewer.
    y_plane = nv12[:width * height]
    prefix.with_suffix(".pgm").write_bytes(f"P5\n{width} {height}\n255\n".encode("ascii") + y_plane)


class CameraMJPGValidated:
  """Wrap the old OpenCV/PyAV MJPG path with the same checks as native capture."""

  def __init__(self, cam_type_state, stream_type, camera_id):
    from openpilot.tools.webcam.camera import CameraMJPG

    self.camera = CameraMJPG(cam_type_state, stream_type, camera_id)
    self.frame_dumper = CameraFrameDumper(cam_type_state)

  def read_frames(self):
    for nv12 in self.camera.read_frames():
      # CameraMJPG already converts BGR to NV12; this verifies the output contract.
      start_t = time.monotonic()
      validate_tight_nv12(nv12, self.W, self.H, "CameraMJPG")
      self.frame_dumper.dump(self.cur_frame_id, nv12, self.W, self.H)
      if os.getenv("IMX415_CAMERA_TIMING") is not None:
        elapsed_ms = (time.monotonic() - start_t) * 1000.0
        print(f"{self.cam_type_state} frame {self.cur_frame_id}: CameraMJPG post-read validation {elapsed_ms:.2f} ms")
      yield nv12

  def __getattr__(self, name):
    return getattr(self.camera, name)

  def __setattr__(self, name, value):
    if name in ("camera", "frame_dumper"):
      object.__setattr__(self, name, value)
    else:
      setattr(self.camera, name, value)


def _fourcc(code):
  """Convert a four-character pixel-format string such as NV12 to V4L2 integer."""
  return sum(ord(code[i]) << (8 * i) for i in range(4))


def _ioc(direction, ioctl_type, nr, size):
  """Build a Linux ioctl number; mirrors the kernel _IOC macro."""
  return (direction << 30) | (ord(ioctl_type) << 8) | nr | (size << 16)


def _ior(ioctl_type, nr, struct_type):
  return _ioc(2, ioctl_type, nr, ctypes.sizeof(struct_type))


def _iow(ioctl_type, nr, struct_type):
  return _ioc(1, ioctl_type, nr, ctypes.sizeof(struct_type))


def _iowr(ioctl_type, nr, struct_type):
  return _ioc(3, ioctl_type, nr, ctypes.sizeof(struct_type))


# The ctypes structs below mirror the Linux V4L2 ABI for just the calls this
# backend uses. Keeping them local avoids a new dependency while we validate the
# copy-first path. Field names match the kernel structs so v4l2 docs/manpages
# can be compared directly when debugging ioctl behavior.
class V4L2Capability(ctypes.Structure):
  _fields_ = [
    ("driver", ctypes.c_char * 16),
    ("card", ctypes.c_char * 32),
    ("bus_info", ctypes.c_char * 32),
    ("version", ctypes.c_uint32),
    ("capabilities", ctypes.c_uint32),
    ("device_caps", ctypes.c_uint32),
    ("reserved", ctypes.c_uint32 * 3),
  ]


class V4L2PlanePixFormat(ctypes.Structure):
  """Per-plane format returned by VIDIOC_S_FMT for multiplanar capture."""

  _fields_ = [
    ("sizeimage", ctypes.c_uint32),
    ("bytesperline", ctypes.c_uint32),
    ("reserved", ctypes.c_uint16 * 6),
  ]


class V4L2PixFormatMPlane(ctypes.Structure):
  _fields_ = [
    ("width", ctypes.c_uint32),
    ("height", ctypes.c_uint32),
    ("pixelformat", ctypes.c_uint32),
    ("field", ctypes.c_uint32),
    ("colorspace", ctypes.c_uint32),
    ("plane_fmt", V4L2PlanePixFormat * 8),
    ("num_planes", ctypes.c_uint8),
    ("flags", ctypes.c_uint8),
    ("ycbcr_enc", ctypes.c_uint8),
    ("quantization", ctypes.c_uint8),
    ("xfer_func", ctypes.c_uint8),
    ("reserved", ctypes.c_uint8 * 7),
  ]


class V4L2FormatUnion(ctypes.Union):
  _fields_ = [
    ("pix_mp", V4L2PixFormatMPlane),
    ("raw_data", ctypes.c_uint8 * 200),
  ]


class V4L2Format(ctypes.Structure):
  _fields_ = [
    ("type", ctypes.c_uint32),
    # On aarch64, the kernel aligns the v4l2_format union to 8 bytes. Keep
    # sizeof(struct v4l2_format) at 208 so ioctl request numbers match.
    ("_padding", ctypes.c_uint32),
    ("fmt", V4L2FormatUnion),
  ]


class V4L2RequestBuffers(ctypes.Structure):
  _fields_ = [
    ("count", ctypes.c_uint32),
    ("type", ctypes.c_uint32),
    ("memory", ctypes.c_uint32),
    ("capabilities", ctypes.c_uint32),
    ("flags", ctypes.c_uint8),
    ("reserved", ctypes.c_uint8 * 3),
  ]


class V4L2ExportBuffer(ctypes.Structure):
  """Descriptor for VIDIOC_EXPBUF, exporting a queued V4L2 buffer as DMA-BUF."""

  _fields_ = [
    ("type", ctypes.c_uint32),
    ("index", ctypes.c_uint32),
    ("plane", ctypes.c_uint32),
    ("flags", ctypes.c_uint32),
    ("fd", ctypes.c_int32),
    ("reserved", ctypes.c_uint32 * 11),
  ]


class Timeval(ctypes.Structure):
  _fields_ = [
    ("tv_sec", ctypes.c_long),
    ("tv_usec", ctypes.c_long),
  ]


class V4L2Timecode(ctypes.Structure):
  _fields_ = [
    ("type", ctypes.c_uint32),
    ("flags", ctypes.c_uint32),
    ("frames", ctypes.c_uint8),
    ("seconds", ctypes.c_uint8),
    ("minutes", ctypes.c_uint8),
    ("hours", ctypes.c_uint8),
    ("userbits", ctypes.c_uint8 * 4),
  ]


class V4L2PlaneMemory(ctypes.Union):
  _fields_ = [
    ("mem_offset", ctypes.c_uint32),
    ("userptr", ctypes.c_ulong),
    ("fd", ctypes.c_int32),
  ]


class V4L2Plane(ctypes.Structure):
  _fields_ = [
    ("bytesused", ctypes.c_uint32),
    ("length", ctypes.c_uint32),
    ("m", V4L2PlaneMemory),
    ("data_offset", ctypes.c_uint32),
    ("reserved", ctypes.c_uint32 * 11),
  ]


class V4L2BufferMemory(ctypes.Union):
  _fields_ = [
    ("offset", ctypes.c_uint32),
    ("userptr", ctypes.c_ulong),
    ("planes", ctypes.POINTER(V4L2Plane)),
    ("fd", ctypes.c_int32),
  ]


class V4L2RequestUnion(ctypes.Union):
  _fields_ = [
    ("request_fd", ctypes.c_int32),
    ("reserved", ctypes.c_uint32),
  ]


class V4L2Buffer(ctypes.Structure):
  """Buffer descriptor used for query, queue and dequeue operations."""

  _fields_ = [
    ("index", ctypes.c_uint32),
    ("type", ctypes.c_uint32),
    ("bytesused", ctypes.c_uint32),
    ("flags", ctypes.c_uint32),
    ("field", ctypes.c_uint32),
    ("timestamp", Timeval),
    ("timecode", V4L2Timecode),
    ("sequence", ctypes.c_uint32),
    ("memory", ctypes.c_uint32),
    ("m", V4L2BufferMemory),
    ("length", ctypes.c_uint32),
    ("reserved2", ctypes.c_uint32),
    ("request", V4L2RequestUnion),
  ]


V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE = 9
V4L2_MEMORY_MMAP = 1
V4L2_FIELD_NONE = 1
V4L2_PIX_FMT_NV12 = _fourcc("NV12")

VIDIOC_QUERYCAP = _ior("V", 0, V4L2Capability)
VIDIOC_S_FMT = _iowr("V", 5, V4L2Format)
VIDIOC_REQBUFS = _iowr("V", 8, V4L2RequestBuffers)
VIDIOC_QUERYBUF = _iowr("V", 9, V4L2Buffer)
VIDIOC_EXPBUF = _iowr("V", 16, V4L2ExportBuffer)
VIDIOC_QBUF = _iowr("V", 15, V4L2Buffer)
VIDIOC_DQBUF = _iowr("V", 17, V4L2Buffer)
VIDIOC_STREAMON = _iow("V", 18, ctypes.c_int)
VIDIOC_STREAMOFF = _iow("V", 19, ctypes.c_int)


class CameraV4L2NV12:
  """Native copy-first V4L2 NV12 backend for /dev/video11.

  This is intentionally not DMA-BUF yet. It mmap-captures from V4L2, repacks
  padded rows into tight NV12 bytes if needed, and lets the existing VisionIPC
  path stay unchanged while camera correctness and timing are proven.
  """

  def __init__(self, cam_type_state, stream_type, camera_id):
    # These two fields match the existing CameraMJPG attributes used by camerad.
    self.cam_type_state = cam_type_state
    self.stream_type = stream_type
    self.cur_frame_id = 0

    # Ask the driver for model-friendly 720p first; the driver may return a
    # different accepted size, which _configure_format records back into W/H.
    self.W = int(os.getenv("IMX415_CAMERA_WIDTH", "1280"))
    self.H = int(os.getenv("IMX415_CAMERA_HEIGHT", "720"))

    # Nonblocking lets _xioctl wait cleanly for DQBUF without freezing Python in
    # an opaque kernel call.
    self.fd = os.open(str(camera_id), os.O_RDWR | os.O_NONBLOCK)
    self.buffers = []
    self.dmabuf_fds = []
    self.streaming = False
    self.last_dequeue_t = None
    self.last_capture_ns = 0
    self.frame_dumper = CameraFrameDumper(cam_type_state)
    self.external_vipc = os.getenv("IMX415_VIPC_EXTERNAL_FDS") is not None
    self.export_dmabuf = os.getenv("IMX415_CAMERA_DMABUF_EXPORT") is not None or self.external_vipc
    # RKISP ping-pong: needs at least 2 buffers queued at all times to fill
    # frames without dropping. With 2 total, the window where we hold one for
    # copy+requeue (~0.4 ms) starves the pipeline → every other frame drops,
    # giving alternating 33 ms / 66 ms intervals (verified on hardware).
    # 3 keeps 2 in queue while we hold one = 0 frame loss, 99 ms max stale age.
    # (old default was 4 = 132 ms max age; 3 is the safe minimum)
    self.buffer_count = int(os.getenv("IMX415_V4L2_BUFFERS", "3"))
    if self.external_vipc:
      requeue_delay = int(os.getenv("IMX415_EXTERNAL_REQUEUE_DELAY_FRAMES", "1"))
      self.buffer_count = max(self.buffer_count, requeue_delay + 2)

    try:
      self._configure_format()
      self._request_buffers()
      self._stream_on()
    except Exception:
      self.close()
      raise

  def _xioctl(self, request, arg):
    """Run an ioctl and wait through EAGAIN-style nonblocking retries."""
    while True:
      try:
        return fcntl.ioctl(self.fd, request, arg)
      except BlockingIOError:
        time.sleep(0.001)

  def _new_buffer(self, index=0):
    """Create a one-plane multiplanar V4L2 buffer wrapper.

    The probe showed /dev/video11 returns NV12 as one multiplanar payload, not
    separate Y and UV planes, so this first backend is intentionally one-plane.
    """
    planes = (V4L2Plane * 1)()
    buf = V4L2Buffer()
    buf.index = index
    buf.type = V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE
    buf.memory = V4L2_MEMORY_MMAP
    buf.length = 1
    buf.m.planes = planes
    return buf, planes

  def _configure_format(self):
    """Request NV12 capture and store the driver-accepted geometry/stride."""
    cap = V4L2Capability()
    self._xioctl(VIDIOC_QUERYCAP, cap)

    fmt = V4L2Format()
    fmt.type = V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE
    fmt.fmt.pix_mp.width = self.W
    fmt.fmt.pix_mp.height = self.H
    fmt.fmt.pix_mp.pixelformat = V4L2_PIX_FMT_NV12
    fmt.fmt.pix_mp.field = V4L2_FIELD_NONE
    fmt.fmt.pix_mp.num_planes = 1
    self._xioctl(VIDIOC_S_FMT, fmt)

    # V4L2 may adjust width, height or stride. Always use accepted values.
    self.W = int(fmt.fmt.pix_mp.width)
    self.H = int(fmt.fmt.pix_mp.height)
    self.bytesperline = int(fmt.fmt.pix_mp.plane_fmt[0].bytesperline)
    self.sizeimage = int(fmt.fmt.pix_mp.plane_fmt[0].sizeimage)
    self.num_planes = int(fmt.fmt.pix_mp.num_planes)
    if fmt.fmt.pix_mp.pixelformat != V4L2_PIX_FMT_NV12:
      raise RuntimeError(f"V4L2 device did not accept NV12, got fourcc 0x{fmt.fmt.pix_mp.pixelformat:08x}")
    if self.num_planes != 1:
      raise RuntimeError(f"NV12 backend expected one mplane payload, got {self.num_planes} planes")
    print(f"CameraV4L2NV12 configured {self.W}x{self.H}, stride={self.bytesperline}, sizeimage={self.sizeimage}")

  def _request_buffers(self):
    """Allocate mmap capture buffers and queue them before streaming starts."""
    req = V4L2RequestBuffers()
    req.count = self.buffer_count
    req.type = V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE
    req.memory = V4L2_MEMORY_MMAP
    self._xioctl(VIDIOC_REQBUFS, req)
    if req.count < 2:
      raise RuntimeError(f"V4L2 mmap capture returned too few buffers: {req.count}")

    for index in range(req.count):
      buf, planes = self._new_buffer(index)
      self._xioctl(VIDIOC_QUERYBUF, buf)
      length = int(planes[0].length)
      offset = int(planes[0].m.mem_offset)
      if self.export_dmabuf:
        self.dmabuf_fds.append(self._export_buffer(index))
      # The mmap object exposes the kernel-filled frame payload to Python.
      mm = mmap.mmap(self.fd, length, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE, offset=offset)
      self.buffers.append((mm, length))
      self._xioctl(VIDIOC_QBUF, buf)

    if self.dmabuf_fds:
      print(f"CameraV4L2NV12 exported DMA-BUF fds: {self.dmabuf_fds}")

  def external_buffer_specs(self):
    """Return the single-plane NV12 DMA-BUF layout for VisionIPC external import."""
    if not self.dmabuf_fds:
      return None
    return {
      "fds": list(self.dmabuf_fds),
      "width": self.W,
      "height": self.H,
      "size": self.sizeimage,
      "stride": self.bytesperline,
      "uv_offset": self.bytesperline * self.H,
    }

  def _export_buffer(self, index):
    """Export one V4L2 capture buffer as DMA-BUF for future zero-copy paths."""
    exp = V4L2ExportBuffer()
    exp.type = V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE
    exp.index = index
    exp.plane = 0
    exp.flags = os.O_CLOEXEC
    self._xioctl(VIDIOC_EXPBUF, exp)
    return int(exp.fd)

  def _stream_on(self):
    """Tell the driver to begin filling queued capture buffers."""
    buf_type = ctypes.c_int(V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE)
    self._xioctl(VIDIOC_STREAMON, buf_type)
    self.streaming = True

  def _tight_nv12(self, payload):
    """Return a tight NV12 byte string even if the driver padded each row."""
    expected = expected_nv12_size(self.W, self.H)
    if self.bytesperline == self.W:
      return bytes(payload[:expected])

    # Copy only visible pixels from each padded Y row.
    y_size = self.W * self.H
    uv_height = self.H // 2
    out = bytearray(expected)
    pos = 0
    for row in range(self.H):
      start = row * self.bytesperline
      out[pos:pos + self.W] = payload[start:start + self.W]
      pos += self.W

    # NV12 stores UV as interleaved pairs with half as many rows as luma.
    uv_base = self.bytesperline * self.H
    for row in range(uv_height):
      start = uv_base + row * self.bytesperline
      out[y_size + row * self.W:y_size + (row + 1) * self.W] = payload[start:start + self.W]
    return bytes(out)

  def read_frames(self):
    """Yield tight NV12 frames forever, matching the CameraMJPG generator API."""
    while True:
      buf, planes = self._new_buffer()
      wait_start_t = time.monotonic()
      # Wait for the kernel to signal a completed frame buffer (fd becomes
      # readable). This wakes within microseconds of frame arrival instead of
      # burning up to 1 ms of sleep(0.001) busy-poll latency per frame.
      _select.select([self.fd], [], [], 1.0)
      # DQBUF returns the next completed kernel capture buffer.
      self._xioctl(VIDIOC_DQBUF, buf)
      dequeue_t = time.monotonic()
      dequeue_ns = time.monotonic_ns()

      copy_start_t = dequeue_t
      mm, _length = self.buffers[buf.index]
      bytesused = int(planes[0].bytesused) or self.sizeimage
      kernel_timestamp_ns = (int(buf.timestamp.tv_sec) * 1_000_000_000) + (int(buf.timestamp.tv_usec) * 1000)
      self.last_capture_ns = kernel_timestamp_ns if kernel_timestamp_ns > 0 else dequeue_ns
      nv12 = self._tight_nv12(memoryview(mm)[:bytesused])
      validate_tight_nv12(nv12, self.W, self.H, "CameraV4L2NV12")
      self.frame_dumper.dump(self.cur_frame_id, nv12, self.W, self.H)
      # Requeue quickly so the driver can reuse the buffer for future frames.
      self._xioctl(VIDIOC_QBUF, buf)
      done_t = time.monotonic()

      if os.getenv("IMX415_CAMERA_TIMING") is not None:
        # Inter-frame interval from DQBUF is the practical FPS measurement when
        # VIDIOC_G_PARM is unavailable on the RKISP/RKCIF node.
        wait_ms = (dequeue_t - wait_start_t) * 1000.0
        copy_ms = (done_t - copy_start_t) * 1000.0
        interval_ms = None if self.last_dequeue_t is None else (dequeue_t - self.last_dequeue_t) * 1000.0
        fps = None if interval_ms is None or interval_ms <= 0.0 else 1000.0 / interval_ms
        kernel_ts = int(buf.timestamp.tv_sec) + int(buf.timestamp.tv_usec) / 1e6
        interval_msg = "first frame" if interval_ms is None else f"interval={interval_ms:.2f} ms fps={fps:.2f}"
        print(
          f"{self.cam_type_state} frame {self.cur_frame_id}: "
          f"wait={wait_ms:.2f} ms {interval_msg} copy/validate/requeue={copy_ms:.2f} ms "
          f"bytesused={bytesused} kernel_ts={kernel_ts:.6f}"
        )
      self.last_dequeue_t = dequeue_t
      yield nv12

  def read_external_frames(self):
    """Yield V4L2 buffer indexes for the guarded external-fd VisionIPC path.

    This keeps each captured buffer dequeued for a small number of frames before
    QBUF. That prevents immediate overwrite, but it is still not a true reader
    ACK system. Keep this behind IMX415_VIPC_EXTERNAL_FDS until UI/modeld
    lifetime signalling exists.
    """
    requeue_delay = int(os.getenv("IMX415_EXTERNAL_REQUEUE_DELAY_FRAMES", "1"))
    pending_requeue = []
    while True:
      buf, planes = self._new_buffer()
      wait_start_t = time.monotonic()
      # Same as read_frames(): wait with select() so we wake immediately when
      # the kernel completes a buffer instead of burning 1 ms sleep steps.
      _select.select([self.fd], [], [], 1.0)
      self._xioctl(VIDIOC_DQBUF, buf)
      dequeue_t = time.monotonic()
      dequeue_ns = time.monotonic_ns()

      bytesused = int(planes[0].bytesused) or self.sizeimage
      kernel_timestamp_ns = (int(buf.timestamp.tv_sec) * 1_000_000_000) + (int(buf.timestamp.tv_usec) * 1000)
      self.last_capture_ns = kernel_timestamp_ns if kernel_timestamp_ns > 0 else dequeue_ns
      pending_requeue.append((buf, planes))

      if os.getenv("IMX415_CAMERA_TIMING") is not None:
        wait_ms = (dequeue_t - wait_start_t) * 1000.0
        interval_ms = None if self.last_dequeue_t is None else (dequeue_t - self.last_dequeue_t) * 1000.0
        fps = None if interval_ms is None or interval_ms <= 0.0 else 1000.0 / interval_ms
        interval_msg = "first frame" if interval_ms is None else f"interval={interval_ms:.2f} ms fps={fps:.2f}"
        print(
          f"{self.cam_type_state} frame {self.cur_frame_id}: "
          f"wait={wait_ms:.2f} ms {interval_msg} external_idx={buf.index} "
          f"bytesused={bytesused} delayed_requeue={requeue_delay}"
        )
      self.last_dequeue_t = dequeue_t

      yield ExternalV4L2Frame(int(buf.index), bytesused, kernel_timestamp_ns)

      while len(pending_requeue) > requeue_delay:
        requeue_buf, _requeue_planes = pending_requeue.pop(0)
        self._xioctl(VIDIOC_QBUF, requeue_buf)

  def close(self):
    """Stop streaming and release mmap buffers/file descriptor."""
    if getattr(self, "streaming", False):
      try:
        buf_type = ctypes.c_int(V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE)
        self._xioctl(VIDIOC_STREAMOFF, buf_type)
      except OSError:
        pass
      self.streaming = False
    for mm, _length in getattr(self, "buffers", []):
      mm.close()
    self.buffers = []
    for fd in getattr(self, "dmabuf_fds", []):
      try:
        os.close(fd)
      except OSError:
        pass
    self.dmabuf_fds = []
    if getattr(self, "fd", None) is not None:
      os.close(self.fd)
      self.fd = None

  def __del__(self):
    self.close()


class CameraAuto:
  """Select the best available camera backend for the IMX415 road camera."""

  def __init__(self, cam_type_state, stream_type, camera_id):
    backend = os.getenv("IMX415_CAMERA_BACKEND", "auto").lower()
    if backend not in ("auto", "v4l2_nv12", "mjpg"):
      raise ValueError(f"Unsupported IMX415_CAMERA_BACKEND={backend}. Supported now: auto, v4l2_nv12, mjpg")

    if backend in ("auto", "v4l2_nv12"):
      try:
        # Native V4L2 is the target path now that /dev/video11 exposes NV12.
        self.camera = CameraV4L2NV12(cam_type_state, stream_type, camera_id)
        print(f"CameraAuto selected CameraV4L2NV12 for {camera_id} (backend={backend})")
        return
      except Exception as e:
        if backend == "v4l2_nv12":
          raise
        print(f"CameraAuto could not use CameraV4L2NV12 for {camera_id}: {e}; falling back to CameraMJPG")

    # Fallback keeps the older OpenCV/PyAV path available during bring-up.
    print(f"CameraAuto selected CameraMJPG for {camera_id} (backend={backend})")
    self.camera = CameraMJPGValidated(cam_type_state, stream_type, camera_id)

  def __getattr__(self, name):
    return getattr(self.camera, name)

  def __setattr__(self, name, value):
    if name == "camera":
      object.__setattr__(self, name, value)
    else:
      setattr(self.camera, name, value)
