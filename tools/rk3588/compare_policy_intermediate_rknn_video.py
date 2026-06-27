#!/usr/bin/env python3
import argparse
import pickle
import sys
import tempfile
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
from onnx import shape_inference
from rknnlite.api import RKNNLite

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.rk3588.compare_onnx_rknn_video import (  # noqa: E402
  FRAME_SKIP,
  cast_for_onnx,
  compare_stats,
  iter_video_inputs,
  print_summary,
)


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(
    description="Compare a policy ONNX intermediate output against an output-cropped RKNN model.")
  parser.add_argument("--video", type=Path, default=Path("day.mp4"))
  parser.add_argument("--vision-onnx", type=Path,
                      default=Path("selfdrive/modeld/models/driving_vision_rk3588.onnx"))
  parser.add_argument("--vision-metadata", type=Path,
                      default=Path("selfdrive/modeld/models/driving_vision_metadata.pkl"))
  parser.add_argument("--policy-onnx", type=Path,
                      default=Path("selfdrive/modeld/models/driving_policy_rk3588.onnx"))
  parser.add_argument("--policy-rknn", type=Path, required=True)
  parser.add_argument("--output-name", required=True)
  parser.add_argument("--max-samples", type=int, default=35)
  parser.add_argument("--sample-stride", type=int, default=30)
  parser.add_argument("--start-frame", type=int, default=0)
  parser.add_argument("--policy-warmup-samples", type=int, default=25)
  parser.add_argument("--policy-rknn-input-dtype", choices=("float32", "float16"), default="float32")
  parser.add_argument("--rknn-input-names", default="desire_pulse,traffic_convention,features_buffer",
                      help="Comma-separated policy inputs kept in the cropped RKNN model.")
  parser.add_argument("--policy-inputs-pass-through",
                      help="Comma-separated RKNN inputs_pass_through flags, for example 0,0,0.")
  parser.add_argument("--core-mask", default="NPU_CORE_0_1_2")
  return parser.parse_args()


def make_probe_session(source: Path, output_name: str) -> ort.InferenceSession:
  model = shape_inference.infer_shapes(onnx.load(source))
  infos = {
    vi.name: vi
    for vi in list(model.graph.input) + list(model.graph.value_info) + list(model.graph.output)
  }
  if output_name not in {out.name for out in model.graph.output}:
    if output_name not in infos:
      raise ValueError(f"value_info not found for {output_name}")
    model.graph.output.append(infos[output_name])

  with tempfile.NamedTemporaryFile(suffix=".onnx", delete=False) as f:
    onnx.save(model, f.name)
    probe_path = f.name
  return ort.InferenceSession(probe_path, providers=["CPUExecutionProvider"])


def cast_policy_input(session: ort.InferenceSession, name: str, value: np.ndarray) -> np.ndarray:
  input_types = {i.name: i.type for i in session.get_inputs()}
  input_type = input_types[name]
  if input_type == "tensor(float16)":
    return value.astype(np.float16)
  if input_type == "tensor(float)":
    return value.astype(np.float32)
  raise ValueError(f"unsupported policy input type for {name}: {input_type}")


def load_rknn(path: Path, core_mask_name: str) -> RKNNLite:
  rknn = RKNNLite()
  ret = rknn.load_rknn(str(path.resolve()))
  if ret != 0:
    raise RuntimeError(f"load_rknn failed for {path}: {ret}")
  ret = rknn.init_runtime(core_mask=getattr(RKNNLite, core_mask_name))
  if ret != 0:
    raise RuntimeError(f"init_runtime failed for {path}: {ret}")
  return rknn


def main() -> int:
  args = parse_args()
  with open(args.vision_metadata, "rb") as f:
    vision_metadata = pickle.load(f)
  hidden_state_slice = vision_metadata["output_slices"]["hidden_state"]

  vision_session = ort.InferenceSession(str(args.vision_onnx), providers=["CPUExecutionProvider"])
  vision_input_type = vision_session.get_inputs()[0].type
  policy_session = make_probe_session(args.policy_onnx, args.output_name)
  rknn = load_rknn(args.policy_rknn, args.core_mask)

  inputs_pass_through = ([int(x.strip()) for x in args.policy_inputs_pass_through.split(",")]
                         if args.policy_inputs_pass_through else None)
  feat_q = np.zeros((FRAME_SKIP * (25 - 1) + 1, 1, 512), dtype=np.float32)
  desire_q = np.zeros((FRAME_SKIP * 25, 1, 8), dtype=np.float32)
  traffic = np.array([[1.0, 0.0]], dtype=np.float32)

  stats = []
  processed = 0
  compared = 0
  for sample_idx, (frame_idx, img) in enumerate(
      iter_video_inputs(args.video, args.start_frame, args.sample_stride, args.max_samples)):
    onnx_img = cast_for_onnx(img, vision_input_type)
    vision_out = vision_session.run(None, {"img": onnx_img, "big_img": onnx_img})[0].astype(np.float32).reshape(-1)
    hidden_state = vision_out[hidden_state_slice].reshape(1, -1)

    feat_q = np.concatenate([feat_q[1:], hidden_state[np.newaxis, :, :]], axis=0)
    features = feat_q[::FRAME_SKIP].reshape(1, 25, 512)
    desire_q = np.concatenate([desire_q[1:], np.zeros((1, 1, 8), dtype=np.float32)], axis=0)
    desire = desire_q.reshape(-1, FRAME_SKIP, 1, 8).max(1).reshape(1, 25, 8)

    if sample_idx >= args.policy_warmup_samples:
      policy_inputs = {
        "desire_pulse": cast_policy_input(policy_session, "desire_pulse", desire),
        "traffic_convention": cast_policy_input(policy_session, "traffic_convention", traffic),
        "features_buffer": cast_policy_input(policy_session, "features_buffer", features),
      }
      ref = policy_session.run([args.output_name], policy_inputs)[0].astype(np.float32).reshape(-1)

      available_inputs = {
        "desire_pulse": desire,
        "traffic_convention": traffic,
        "features_buffer": features,
      }
      rknn_inputs = [available_inputs[name.strip()] for name in args.rknn_input_names.split(",")]
      if args.policy_rknn_input_dtype == "float16":
        rknn_inputs = [x.astype(np.float16) for x in rknn_inputs]
      else:
        rknn_inputs = [x.astype(np.float32) for x in rknn_inputs]
      got = np.asarray(rknn.inference(inputs=rknn_inputs, inputs_pass_through=inputs_pass_through)[0],
                       dtype=np.float32).reshape(-1)

      item = compare_stats(ref, got)
      stats.append(item)
      compared += 1
      if compared <= 3 or item["finite_ratio"] < 1.0 or item["rel_mae"] > 0.5:
        print(
          f"sample={sample_idx} frame={frame_idx} finite={item['finite_ratio']:.6f} "
          f"ref_abs_mean={item['ref_abs_mean']:.6f} got_abs_mean={item['got_abs_mean']:.6f} "
          f"rel_mae={item['rel_mae']:.6f} corr={item['corr']:.6f}",
          flush=True,
        )

    processed += 1

  print(f"processed_samples={processed} compared_samples={compared}")
  print_summary(f"{args.policy_rknn.name} {args.output_name} vs {args.policy_onnx.name}", stats)
  rknn.release()
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
