#!/usr/bin/env python3
import argparse
import pickle
from pathlib import Path

import av
import cv2
import numpy as np

from openpilot.common.file_chunker import read_file_chunked
from openpilot.common.transformations.camera import CameraConfig, DEVICE_CAMERAS, DeviceCameraConfig, _NoneCameraConfig
from openpilot.common.transformations.model import get_warp_matrix
from openpilot.selfdrive.modeld.constants import ModelConstants
from openpilot.selfdrive.modeld.helpers import CompileConfig, MODELS_DIR, set_tinygrad_backend_from_compiled_flags

set_tinygrad_backend_from_compiled_flags()

from openpilot.selfdrive.modeld.compile_modeld import make_input_queues  # noqa: E402
from tinygrad.tensor import Tensor  # noqa: E402


MODEL_W = 512
MODEL_H = 256


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(description="Dump the exact model input tensor produced by modeld preprocessing.")
  parser.add_argument("--video", type=Path, default=Path("day.mp4"))
  parser.add_argument("--frame", type=int, default=330, help="Video frame index to dump after queue warmup.")
  parser.add_argument("--cam-width", type=int, default=1280)
  parser.add_argument("--cam-height", type=int, default=720)
  parser.add_argument("--device-type", default="pc")
  parser.add_argument("--sensor", default="unknown")
  parser.add_argument("--calib-rpy", default="0,0,0", help="Comma separated roll,pitch,yaw calibration radians.")
  parser.add_argument("--output-dir", type=Path, default=Path("/tmp/rk3588_preprocess_dump"))
  parser.add_argument("--warp-pkl", type=Path, default=None)
  parser.add_argument("--custom-focal", type=float, default=None,
                      help="Use a synthetic cam-width/cam-height pinhole camera with this focal length.")
  return parser.parse_args()


def read_frame(cap: cv2.VideoCapture, index: int, width: int, height: int) -> np.ndarray:
  cap.set(cv2.CAP_PROP_POS_FRAMES, index)
  ok, frame = cap.read()
  if not ok:
    raise RuntimeError(f"failed to read frame {index}")
  if frame.shape[1] != width or frame.shape[0] != height:
    frame = cv2.resize(frame, (width, height), interpolation=cv2.INTER_AREA)
  return frame


def bgr_to_nv12_flat(frame_bgr: np.ndarray) -> np.ndarray:
  frame = av.VideoFrame.from_ndarray(frame_bgr, format="bgr24")
  nv12 = frame.reformat(format="nv12").to_ndarray()
  return np.ascontiguousarray(nv12).reshape(-1)


def frame_to_6ch_reference(frame_bgr: np.ndarray) -> np.ndarray:
  resized = cv2.resize(frame_bgr, (MODEL_W, MODEL_H), interpolation=cv2.INTER_AREA)
  yuv = cv2.cvtColor(resized, cv2.COLOR_BGR2YUV_I420)
  h, w = MODEL_H, MODEL_W
  return np.concatenate([
    yuv[0:h:2, 0::2],
    yuv[1:h:2, 0::2],
    yuv[0:h:2, 1::2],
    yuv[1:h:2, 1::2],
    yuv[h:h + h // 4].reshape((h // 2, w // 2)),
    yuv[h + h // 4:h + h // 2].reshape((h // 2, w // 2)),
  ], axis=0).reshape((6, h // 2, w // 2))


def sixch_to_bgr(channels: np.ndarray) -> np.ndarray:
  ch = np.asarray(channels, dtype=np.uint8).reshape(6, MODEL_H // 2, MODEL_W // 2)
  y = np.empty((MODEL_H, MODEL_W), dtype=np.uint8)
  y[0::2, 0::2] = ch[0]
  y[1::2, 0::2] = ch[1]
  y[0::2, 1::2] = ch[2]
  y[1::2, 1::2] = ch[3]
  u = ch[4].reshape(MODEL_H // 4, MODEL_W)
  v = ch[5].reshape(MODEL_H // 4, MODEL_W)
  i420 = np.vstack([y, u, v])
  return cv2.cvtColor(i420, cv2.COLOR_YUV2BGR_I420)


def load_camera_config(args: argparse.Namespace) -> DeviceCameraConfig:
  if args.custom_focal is not None:
    cam = CameraConfig(args.cam_width, args.cam_height, args.custom_focal)
    return DeviceCameraConfig(cam, _NoneCameraConfig(), cam)
  return DEVICE_CAMERAS[(args.device_type, args.sensor)]


def main() -> int:
  args = parse_args()
  args.output_dir.mkdir(parents=True, exist_ok=True)

  cap = cv2.VideoCapture(str(args.video))
  if not cap.isOpened():
    raise RuntimeError(f"failed to open {args.video}")
  video_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
  video_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
  video_fps = cap.get(cv2.CAP_PROP_FPS)
  video_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

  with open(MODELS_DIR / "driving_vision_metadata.pkl", "rb") as f:
    vision_metadata = pickle.load(f)
  with open(MODELS_DIR / "driving_policy_metadata.pkl", "rb") as f:
    policy_metadata = pickle.load(f)

  frame_skip = ModelConstants.MODEL_RUN_FREQ // ModelConstants.MODEL_CONTEXT_FREQ
  input_queues, npy = make_input_queues(
    vision_metadata["input_shapes"], policy_metadata["input_shapes"], frame_skip)
  warp_pkl = args.warp_pkl or Path(CompileConfig(args.cam_width, args.cam_height, prefix="driving_", prepare_only=True).pkl_path)
  warp_enqueue = pickle.loads(read_file_chunked(str(warp_pkl)))

  calib_rpy = np.array([float(x) for x in args.calib_rpy.split(",")], dtype=np.float32)
  camera_config = load_camera_config(args)
  main_tfm = get_warp_matrix(calib_rpy, camera_config.fcam.intrinsics, False).astype(np.float32)
  big_tfm = get_warp_matrix(calib_rpy, camera_config.ecam.intrinsics, True).astype(np.float32)
  npy["tfm"][:] = main_tfm
  npy["big_tfm"][:] = big_tfm

  start = max(0, args.frame - frame_skip)
  img_tensor = None
  big_img_tensor = None
  source_frame = None
  for frame_idx in range(start, args.frame + 1):
    source_frame = read_frame(cap, frame_idx, args.cam_width, args.cam_height)
    nv12_flat = bgr_to_nv12_flat(source_frame)
    frame_tensor = Tensor(nv12_flat, dtype="uint8").contiguous().realize()
    big_frame_tensor = Tensor(nv12_flat.copy(), dtype="uint8").contiguous().realize()
    img_tensor, big_img_tensor = warp_enqueue(
      **input_queues, frame=frame_tensor, big_frame=big_frame_tensor)
    img_tensor.realize()
    big_img_tensor.realize()

  cap.release()
  assert source_frame is not None and img_tensor is not None and big_img_tensor is not None

  img = img_tensor.numpy().astype(np.uint8)
  big_img = big_img_tensor.numpy().astype(np.uint8)
  current_6ch = img[0, 6:12]
  previous_6ch = img[0, 0:6]
  simple_6ch = frame_to_6ch_reference(source_frame)

  current_bgr = sixch_to_bgr(current_6ch)
  previous_bgr = sixch_to_bgr(previous_6ch)
  simple_bgr = sixch_to_bgr(simple_6ch)

  cv2.imwrite(str(args.output_dir / "source_resized_bgr.png"), source_frame)
  cv2.imwrite(str(args.output_dir / "model_input_previous_6ch.png"), previous_bgr)
  cv2.imwrite(str(args.output_dir / "model_input_current_6ch.png"), current_bgr)
  cv2.imwrite(str(args.output_dir / "simple_resize_reference_6ch.png"), simple_bgr)
  cv2.imwrite(str(args.output_dir / "compare_current_vs_simple.png"),
              np.hstack([current_bgr, simple_bgr]))

  np.savez_compressed(
    args.output_dir / "model_preprocess_dump.npz",
    img=img,
    big_img=big_img,
    current_6ch=current_6ch,
    previous_6ch=previous_6ch,
    simple_6ch=simple_6ch,
    source_bgr=source_frame,
    main_tfm=main_tfm,
    big_tfm=big_tfm,
    calib_rpy=calib_rpy,
  )

  diff = current_6ch.astype(np.int16) - simple_6ch.astype(np.int16)
  print(f"video={args.video} source={video_w}x{video_h}@{video_fps:.3f} frames={video_frames}")
  print(f"dump_frame={args.frame} resized_to={args.cam_width}x{args.cam_height} warp_pkl={warp_pkl}")
  print(f"camera_key=({args.device_type!r}, {args.sensor!r}) custom_focal={args.custom_focal}")
  print("main_tfm=")
  print(main_tfm)
  print(f"current_6ch min={current_6ch.min()} max={current_6ch.max()} mean={current_6ch.mean():.3f} std={current_6ch.std():.3f}")
  print(f"simple_6ch  min={simple_6ch.min()} max={simple_6ch.max()} mean={simple_6ch.mean():.3f} std={simple_6ch.std():.3f}")
  print(f"current-simple abs mean={np.abs(diff).mean():.3f} p95={np.percentile(np.abs(diff), 95):.3f} max={np.abs(diff).max()}")
  print(f"wrote {args.output_dir}")
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
