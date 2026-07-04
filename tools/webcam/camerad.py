#!/usr/bin/env python3
import threading
import os
import time
from collections import namedtuple

from msgq.visionipc import VisionIpcServer, VisionStreamType
from cereal import messaging

from openpilot.tools.webcam.imx415_camera import CameraAuto, validate_tight_nv12
from openpilot.common.realtime import Ratekeeper

WIDE_CAM = os.getenv("WIDE_CAM")
NO_DM = os.getenv("NO_DM") is not None
CAMERA_FPS = float(os.getenv("IMX415_CAMERA_FPS", os.getenv("WEBCAM_FPS", "30")))
VIPC_BUFFER_COUNT = int(os.getenv("WEBCAM_VIPC_BUFFERS", "40"))
USE_EXTERNAL_FDS = os.getenv("IMX415_VIPC_EXTERNAL_FDS") is not None
LATENCY_LOG = os.getenv("IMX415_LATENCY_LOG") is not None
LATENCY_LOG_EVERY = int(os.getenv("IMX415_LATENCY_LOG_EVERY", "30"))
CameraType = namedtuple("CameraType", ["msg_name", "stream_type", "cam_id"])
CAMERAS = [
  CameraType("roadCameraState", VisionStreamType.VISION_STREAM_ROAD, os.getenv("ROAD_CAM", "11")),
  # CameraType("driverCameraState", VisionStreamType.VISION_STREAM_DRIVER, os.getenv("DRIVER_CAM", "2")),
]
if not NO_DM:
  CAMERAS.append(CameraType("driverCameraState", VisionStreamType.VISION_STREAM_DRIVER, os.getenv("DRIVER_CAM", "2")))
if WIDE_CAM:
  CAMERAS.append(CameraType("wideRoadCameraState", VisionStreamType.VISION_STREAM_WIDE_ROAD, WIDE_CAM))


def camera_device(cam_id):
  if str(cam_id).startswith("/dev/"):
    return str(cam_id)
  return f"/dev/video{cam_id}"


class Camerad:
  def __init__(self):
    self.pm = messaging.PubMaster([c.msg_name for c in CAMERAS])
    self.vipc_server = VisionIpcServer("camerad")
    self.frame_period_ns = int(1e9 / CAMERA_FPS)
    print(f"webcamerad configured fps={CAMERA_FPS:g}, vipc_buffers={VIPC_BUFFER_COUNT}")

    self.cameras = []
    self.external_streams = {}
    for c in CAMERAS:
      cam_device = camera_device(c.cam_id)
      print(f"opening {c.msg_name} at {cam_device}")
      if c.msg_name == "roadCameraState" and cam_device != "/dev/video11":
        print(f"warning: road camera is {cam_device}; project IMX415 target is /dev/video11")
      cam = CameraAuto(c.msg_name, c.stream_type, cam_device)
      self.cameras.append(cam)

      external_spec = cam.external_buffer_specs() if USE_EXTERNAL_FDS and hasattr(cam, "external_buffer_specs") else None
      if external_spec is not None:
        self.external_streams[c.stream_type] = external_spec
        self.vipc_server.create_external_buffers_with_sizes(
          c.stream_type,
          external_spec["fds"],
          external_spec["width"],
          external_spec["height"],
          external_spec["size"],
          external_spec["stride"],
          external_spec["uv_offset"],
        )
        print(f"{c.msg_name}: using guarded VisionIPC external DMA-BUF path with {len(external_spec['fds'])} buffers")
      else:
        self.vipc_server.create_buffers(c.stream_type, VIPC_BUFFER_COUNT, cam.W, cam.H)

    self.vipc_server.start_listener()

  def _camera_timestamps(self, capture_ns):
    eof = capture_ns if capture_ns else time.monotonic_ns()
    sof = max(0, eof - self.frame_period_ns)
    return sof, eof

  def _log_latency(self, stage, frame_id, capture_ns, send_ns, mode):
    if not LATENCY_LOG or frame_id % LATENCY_LOG_EVERY != 0:
      return
    age_ms = (send_ns - capture_ns) / 1e6 if capture_ns else -1.0
    print(
      f"IMX415_LATENCY {stage} frame={frame_id} mode={mode} "
      f"camera_ts_ns={capture_ns} send_done_ns={send_ns} age_ms={age_ms:.3f}",
      flush=True,
    )

  def _send_yuv(self, yuv, frame_id, pub_type, yuv_type, capture_ns=0):
    sof, eof = self._camera_timestamps(capture_ns)
    self.vipc_server.send(yuv_type, yuv, frame_id, sof, eof)
    send_done_ns = time.monotonic_ns()
    dat = messaging.new_message(pub_type, valid=True)
    msg = {
      "frameId": frame_id,
      "timestampSof": sof,
      "timestampEof": eof,
      "transform": [1.0, 0.0, 0.0,
                    0.0, 1.0, 0.0,
                    0.0, 0.0, 1.0]
    }
    setattr(dat, pub_type, msg)
    self.pm.send(pub_type, dat)
    self._log_latency("camerad_send", frame_id, eof, send_done_ns, "copy")

  def _send_external_idx(self, buffer_index, frame_id, pub_type, yuv_type, capture_ns=0):
    sof, eof = self._camera_timestamps(capture_ns)
    self.vipc_server.send_buffer_idx(yuv_type, buffer_index, frame_id, sof, eof)
    send_done_ns = time.monotonic_ns()
    dat = messaging.new_message(pub_type, valid=True)
    msg = {
      "frameId": frame_id,
      "timestampSof": sof,
      "timestampEof": eof,
      "transform": [1.0, 0.0, 0.0,
                    0.0, 1.0, 0.0,
                    0.0, 0.0, 1.0]
    }
    setattr(dat, pub_type, msg)
    self.pm.send(pub_type, dat)
    self._log_latency("camerad_send", frame_id, eof, send_done_ns, "external_fd")

  def camera_runner(self, cam):
    rk = Ratekeeper(CAMERA_FPS, None)
    if cam.stream_type in self.external_streams and hasattr(cam, "read_external_frames"):
      for frame in cam.read_external_frames():
        self._send_external_idx(frame.buffer_index, cam.cur_frame_id, cam.cam_type_state, cam.stream_type, frame.kernel_timestamp_ns)
        cam.cur_frame_id += 1
        rk.keep_time()
      return

    for yuv in cam.read_frames():
      # CameraV4L2NV12.read_frames() already validates every frame before
      # yielding. Calling validate_tight_nv12 again here is redundant for that
      # path. Keep it only as a safety net for CameraMJPG fallback, which does
      # not have an internal per-frame check.
      if not hasattr(cam, '_tight_nv12'):
        validate_tight_nv12(yuv, cam.W, cam.H, cam.cam_type_state)
      self._send_yuv(yuv, cam.cur_frame_id, cam.cam_type_state, cam.stream_type, getattr(cam, "last_capture_ns", 0))
      cam.cur_frame_id += 1
      rk.keep_time()

  def run(self):
    threads = []
    for cam in self.cameras:
      cam_thread = threading.Thread(target=self.camera_runner, args=(cam,))
      cam_thread.start()
      threads.append(cam_thread)

    for t in threads:
      t.join()


def main():
  camerad = Camerad()
  camerad.run()


if __name__ == "__main__":
  main()
