#!/usr/bin/env python3
import argparse
import pickle
import time
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort
from rknnlite.api import RKNNLite


MODEL_W = 512
MODEL_H = 256
FRAME_SKIP = 4


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(description="Compare openpilot ONNX and RKNN outputs on frames from a video.")
  parser.add_argument("--video", type=Path, default=Path("day.mp4"), help="Input video.")
  parser.add_argument("--vision-onnx", type=Path, default=Path("selfdrive/modeld/models/driving_vision_rk3588.onnx"))
  parser.add_argument("--policy-onnx", type=Path, default=Path("selfdrive/modeld/models/driving_policy_rk3588.onnx"))
  parser.add_argument("--vision-rknn", type=Path, default=Path("selfdrive/modeld/models/driving_vision_rk3588.rknn"))
  parser.add_argument("--policy-rknn", type=Path, action="append", default=None,
                      help="Policy RKNN to compare. May be repeated.")
  parser.add_argument("--vision-metadata", type=Path, default=Path("selfdrive/modeld/models/driving_vision_metadata.pkl"))
  parser.add_argument("--max-samples", type=int, default=60, help="Number of model input samples to compare.")
  parser.add_argument("--sample-stride", type=int, default=30, help="Video frame stride between compared samples.")
  parser.add_argument("--start-frame", type=int, default=0, help="First video frame to decode.")
  parser.add_argument("--vision-rknn-input-dtype", choices=("float32", "uint8", "both"), default="float32")
  parser.add_argument("--vision-rknn-input-layout", choices=("nchw", "nhwc", "both"), default="nchw")
  parser.add_argument("--policy-rknn-input-dtype", choices=("float32", "float16"), default="float32")
  parser.add_argument("--policy-inputs-pass-through",
                      help="Comma-separated RKNN inputs_pass_through flags for policy inputs, for example 0,0,0.")
  parser.add_argument("--policy-warmup-samples", type=int, default=25,
                      help="Skip early policy comparisons while the feature buffer fills.")
  parser.add_argument("--policy-output-abs-limit", type=float, default=100.0,
                      help="Count policy RKNN outputs above this absolute value as invalid.")
  parser.add_argument("--core-mask", default="NPU_CORE_0_1_2", help="RKNNLite core mask attribute.")
  return parser.parse_args()


def load_rknn(path: Path, core_mask_name: str) -> RKNNLite:
  rknn = RKNNLite()
  ret = rknn.load_rknn(str(path.resolve()))
  if ret != 0:
    raise RuntimeError(f"load_rknn failed for {path}: {ret}")
  ret = rknn.init_runtime(core_mask=getattr(RKNNLite, core_mask_name))
  if ret != 0:
    raise RuntimeError(f"init_runtime failed for {path}: {ret}")
  return rknn


def frame_to_6ch(frame_bgr: np.ndarray) -> np.ndarray:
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


def iter_video_inputs(video_path: Path, start_frame: int, sample_stride: int, max_samples: int):
  cap = cv2.VideoCapture(str(video_path))
  if not cap.isOpened():
    raise RuntimeError(f"failed to open video: {video_path}")
  if start_frame:
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

  q = np.zeros((FRAME_SKIP + 1, 6, MODEL_H // 2, MODEL_W // 2), dtype=np.uint8)
  frame_idx = start_frame
  sample_count = 0
  while sample_count < max_samples:
    ok, frame = cap.read()
    if not ok:
      break
    q[:-1] = q[1:]
    q[-1] = frame_to_6ch(frame)
    if frame_idx >= start_frame + FRAME_SKIP and (frame_idx - start_frame) % sample_stride == 0:
      tensor = q[::FRAME_SKIP].reshape((1, 12, MODEL_H // 2, MODEL_W // 2)).copy()
      yield frame_idx, tensor
      sample_count += 1
    frame_idx += 1
  cap.release()


def compare_stats(ref: np.ndarray, got: np.ndarray) -> dict[str, float]:
  ref = np.asarray(ref, dtype=np.float32).reshape(-1)
  got = np.asarray(got, dtype=np.float32).reshape(-1)
  finite = np.isfinite(ref) & np.isfinite(got)
  out = {
    "count": float(ref.size),
    "finite_ratio": float(finite.mean()) if ref.size else 0.0,
    "ref_abs_mean": float(np.nanmean(np.abs(ref))),
    "got_abs_mean": float(np.nanmean(np.abs(got))),
  }
  if not finite.any():
    out.update({"mae": np.inf, "rmse": np.inf, "max_abs": np.inf, "p95_abs": np.inf,
                "rel_mae": np.inf, "cosine": np.nan, "corr": np.nan})
    return out

  r = ref[finite]
  g = got[finite]
  diff = g - r
  abs_diff = np.abs(diff)
  denom = np.linalg.norm(r) * np.linalg.norm(g)
  out.update({
    "mae": float(abs_diff.mean()),
    "rmse": float(np.sqrt(np.mean(diff * diff))),
    "max_abs": float(abs_diff.max()),
    "p95_abs": float(np.percentile(abs_diff, 95)),
    "rel_mae": float(abs_diff.mean() / (np.mean(np.abs(r)) + 1e-9)),
    "cosine": float(np.dot(r, g) / denom) if denom > 0 else np.nan,
    "corr": float(np.corrcoef(r, g)[0, 1]) if r.size > 1 and np.std(r) > 0 and np.std(g) > 0 else np.nan,
  })
  return out


def merge_stats(items: list[dict[str, float]]) -> dict[str, float]:
  keys = [k for k in items[0].keys() if k != "count"]
  merged = {"samples": float(len(items))}
  for k in keys:
    vals = np.array([x[k] for x in items], dtype=np.float64)
    if np.isnan(vals).all():
      merged[f"{k}_mean"] = np.nan
      merged[f"{k}_max"] = np.nan
    else:
      merged[f"{k}_mean"] = float(np.nanmean(vals))
      merged[f"{k}_max"] = float(np.nanmax(vals))
  return merged


def print_summary(name: str, stats: list[dict[str, float]]) -> None:
  if not stats:
    print(f"\n{name}: no samples")
    return
  s = merge_stats(stats)
  print(f"\n{name}")
  print(f"  samples={int(s['samples'])}")
  print(f"  finite_ratio mean={s['finite_ratio_mean']:.6f} min={min(x['finite_ratio'] for x in stats):.6f}")
  print(f"  mae mean={s['mae_mean']:.6f} max={s['mae_max']:.6f}")
  print(f"  rmse mean={s['rmse_mean']:.6f} max={s['rmse_max']:.6f}")
  print(f"  p95_abs mean={s['p95_abs_mean']:.6f} max={s['p95_abs_max']:.6f}")
  print(f"  max_abs mean={s['max_abs_mean']:.6f} max={s['max_abs_max']:.6f}")
  print(f"  rel_mae mean={s['rel_mae_mean']:.6f} max={s['rel_mae_max']:.6f}")
  print(f"  cosine mean={s['cosine_mean']:.6f} min={min(x['cosine'] for x in stats):.6f}")
  print(f"  corr mean={s['corr_mean']:.6f} min={min(x['corr'] for x in stats):.6f}")


def run_policy_onnx(session: ort.InferenceSession, desire: np.ndarray, traffic: np.ndarray,
                    features: np.ndarray) -> np.ndarray:
  return session.run(None, {
    "desire_pulse": desire.astype(np.float16),
    "traffic_convention": traffic.astype(np.float16),
    "features_buffer": features.astype(np.float16),
  })[0]


def cast_for_onnx(arr: np.ndarray, onnx_type: str) -> np.ndarray:
  if onnx_type == "tensor(uint8)":
    return arr.astype(np.uint8)
  if onnx_type == "tensor(float16)":
    return arr.astype(np.float16)
  if onnx_type == "tensor(float)":
    return arr.astype(np.float32)
  raise ValueError(f"unsupported ONNX input type: {onnx_type}")


def main() -> int:
  args = parse_args()
  policy_rknn_paths = args.policy_rknn or [Path("selfdrive/modeld/models/driving_policy_rk3588.rknn")]

  with open(args.vision_metadata, "rb") as f:
    vision_metadata = pickle.load(f)
  hidden_state_slice = vision_metadata["output_slices"]["hidden_state"]

  vision_onnx = ort.InferenceSession(str(args.vision_onnx), providers=["CPUExecutionProvider"])
  policy_onnx = ort.InferenceSession(str(args.policy_onnx), providers=["CPUExecutionProvider"])
  vision_onnx_input_type = vision_onnx.get_inputs()[0].type
  vision_rknn = load_rknn(args.vision_rknn, args.core_mask)
  policy_rknns = [(p, load_rknn(p, args.core_mask)) for p in policy_rknn_paths]

  vision_dtypes = ["float32", "uint8"] if args.vision_rknn_input_dtype == "both" else [args.vision_rknn_input_dtype]
  vision_layouts = ["nchw", "nhwc"] if args.vision_rknn_input_layout == "both" else [args.vision_rknn_input_layout]
  vision_modes = [f"{dtype}_{layout}" for dtype in vision_dtypes for layout in vision_layouts]
  vision_stats = {mode: [] for mode in vision_modes}
  hidden_stats = {mode: [] for mode in vision_modes}
  policy_stats = {str(path): [] for path, _ in policy_rknns}
  policy_invalid = {str(path): 0 for path, _ in policy_rknns}
  policy_inputs_pass_through = ([int(x.strip()) for x in args.policy_inputs_pass_through.split(",")]
                                if args.policy_inputs_pass_through else None)

  feat_q = np.zeros((FRAME_SKIP * (25 - 1) + 1, 1, 512), dtype=np.float32)
  desire_q = np.zeros((FRAME_SKIP * 25, 1, 8), dtype=np.float32)
  traffic = np.array([[1.0, 0.0]], dtype=np.float32)

  t0 = time.perf_counter()
  sample_idx = 0
  for frame_idx, img in iter_video_inputs(args.video, args.start_frame, args.sample_stride, args.max_samples):
    onnx_img = cast_for_onnx(img, vision_onnx_input_type)
    onnx_out = vision_onnx.run(None, {"img": onnx_img, "big_img": onnx_img})[0].astype(np.float32).reshape(-1)
    onnx_hidden = onnx_out[hidden_state_slice].reshape(1, -1)

    feat_q = np.concatenate([feat_q[1:], onnx_hidden[np.newaxis, :, :]], axis=0)
    features = feat_q[::FRAME_SKIP].reshape(1, 25, 512)
    desire_q = np.concatenate([desire_q[1:], np.zeros((1, 1, 8), dtype=np.float32)], axis=0)
    desire = desire_q.reshape(-1, FRAME_SKIP, 1, 8).max(1).reshape(1, 25, 8)

    for mode in vision_modes:
      dtype, layout = mode.split("_", 1)
      rknn_img = img.astype(np.float32 if dtype == "float32" else np.uint8)
      if layout == "nhwc":
        rknn_img = np.ascontiguousarray(np.transpose(rknn_img, (0, 2, 3, 1)))
        rknn_out = np.asarray(vision_rknn.inference(inputs=[rknn_img, rknn_img], data_format="nhwc")[0],
                              dtype=np.float32).reshape(-1)
      else:
        rknn_out = np.asarray(vision_rknn.inference(inputs=[rknn_img, rknn_img])[0],
                              dtype=np.float32).reshape(-1)
      vision_stats[mode].append(compare_stats(onnx_out, rknn_out))
      hidden_stats[mode].append(compare_stats(onnx_hidden, rknn_out[hidden_state_slice]))

    if sample_idx >= args.policy_warmup_samples:
      policy_ref = run_policy_onnx(policy_onnx, desire, traffic, features).astype(np.float32).reshape(-1)
      for path, rknn in policy_rknns:
        policy_inputs = [desire, traffic, features]
        if args.policy_rknn_input_dtype == "float16":
          policy_inputs = [x.astype(np.float16) for x in policy_inputs]
        else:
          policy_inputs = [x.astype(np.float32) for x in policy_inputs]
        policy_out = np.asarray(rknn.inference(inputs=policy_inputs,
                                               inputs_pass_through=policy_inputs_pass_through)[0],
                                dtype=np.float32).reshape(-1)
        stats = compare_stats(policy_ref, policy_out)
        policy_stats[str(path)].append(stats)
        if stats["finite_ratio"] < 1.0 or np.nanmax(np.abs(policy_out)) > args.policy_output_abs_limit:
          policy_invalid[str(path)] += 1

    if sample_idx % 10 == 0:
      print(f"sample {sample_idx + 1}/{args.max_samples} frame={frame_idx}", flush=True)
    sample_idx += 1

  elapsed = time.perf_counter() - t0
  print(f"\nprocessed_samples={sample_idx} elapsed={elapsed:.3f}s")
  for mode in vision_modes:
    print_summary(f"vision outputs RKNN({mode}) vs ONNX({vision_onnx_input_type} NCHW)", vision_stats[mode])
    print_summary(f"vision hidden_state RKNN({mode}) vs ONNX({vision_onnx_input_type} NCHW)", hidden_stats[mode])
  for path in policy_stats:
    print_summary(f"policy outputs {Path(path).name} vs ONNX policy", policy_stats[path])
    print(f"  invalid_outputs={policy_invalid[path]}/{len(policy_stats[path])}")

  vision_rknn.release()
  for _, rknn in policy_rknns:
    rknn.release()
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
