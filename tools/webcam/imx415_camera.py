import os
import time
from pathlib import Path

from openpilot.tools.webcam.camera import CameraMJPG


def expected_nv12_size(width, height):
  return width * height * 3 // 2


def validate_tight_nv12(nv12, width, height, source="camera"):
  expected_size = expected_nv12_size(width, height)
  actual_size = len(nv12)
  if actual_size != expected_size:
    raise ValueError(f"{source} produced non-tight NV12: got {actual_size} bytes, expected {expected_size} for {width}x{height}")


class CameraFrameDumper:
  def __init__(self, camera_name):
    dump_dir = os.getenv("IMX415_DUMP_FRAMES_DIR")
    self.dump_dir = Path(dump_dir) if dump_dir else None
    self.dump_limit = int(os.getenv("IMX415_DUMP_FRAME_COUNT", "3"))
    self.camera_name = camera_name

  def dump(self, frame_id, nv12, width, height):
    if self.dump_dir is None or frame_id >= self.dump_limit:
      return

    self.dump_dir.mkdir(parents=True, exist_ok=True)
    prefix = self.dump_dir / f"{self.camera_name}_{frame_id:06d}_{width}x{height}"
    prefix.with_suffix(".nv12").write_bytes(nv12)

    # Luma-only PGM makes stride/layout mistakes visible without a YUV viewer.
    y_plane = nv12[:width * height]
    prefix.with_suffix(".pgm").write_bytes(f"P5\n{width} {height}\n255\n".encode("ascii") + y_plane)


class CameraMJPGValidated:
  def __init__(self, cam_type_state, stream_type, camera_id):
    self.camera = CameraMJPG(cam_type_state, stream_type, camera_id)
    self.frame_dumper = CameraFrameDumper(cam_type_state)

  def read_frames(self):
    for nv12 in self.camera.read_frames():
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


class CameraAuto:
  def __init__(self, cam_type_state, stream_type, camera_id):
    backend = os.getenv("IMX415_CAMERA_BACKEND", "mjpg").lower()
    if backend not in ("auto", "mjpg"):
      raise ValueError(f"Unsupported IMX415_CAMERA_BACKEND={backend}. Supported now: auto, mjpg")

    # Native V4L2 NV12/NV12M backends will plug in here after target probing.
    print(f"CameraAuto selected CameraMJPG for {camera_id} (backend={backend})")
    self.camera = CameraMJPGValidated(cam_type_state, stream_type, camera_id)

  def __getattr__(self, name):
    return getattr(self.camera, name)

  def __setattr__(self, name, value):
    if name == "camera":
      object.__setattr__(self, name, value)
    else:
      setattr(self.camera, name, value)
