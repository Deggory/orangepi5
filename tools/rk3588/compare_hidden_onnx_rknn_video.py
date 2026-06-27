#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
from rknnlite.api import RKNNLite

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.rk3588.compare_onnx_rknn_video import cast_for_onnx, compare_stats, iter_video_inputs, print_summary


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(description="Compare a hidden-state-only ONNX and RKNN model on video frames.")
  parser.add_argument("--video", type=Path, default=Path("day.mp4"))
  parser.add_argument("--onnx", type=Path, required=True)
  parser.add_argument("--rknn", type=Path, required=True)
  parser.add_argument("--max-samples", type=int, default=20)
  parser.add_argument("--sample-stride", type=int, default=30)
  parser.add_argument("--start-frame", type=int, default=0)
  parser.add_argument("--layout", choices=("nchw", "nhwc", "both"), default="nchw")
  parser.add_argument("--core-mask", default="NPU_CORE_0_1_2")
  return parser.parse_args()


def main() -> int:
  args = parse_args()
  session = ort.InferenceSession(str(args.onnx), providers=["CPUExecutionProvider"])
  onnx_input_type = session.get_inputs()[0].type

  rknn = RKNNLite()
  ret = rknn.load_rknn(str(args.rknn.resolve()))
  if ret != 0:
    raise RuntimeError(f"load_rknn failed for {args.rknn}: {ret}")
  ret = rknn.init_runtime(core_mask=getattr(RKNNLite, args.core_mask))
  if ret != 0:
    raise RuntimeError(f"init_runtime failed for {args.rknn}: {ret}")

  layouts = ["nchw", "nhwc"] if args.layout == "both" else [args.layout]
  stats = {layout: [] for layout in layouts}
  processed = 0
  for sample_idx, (frame_idx, img) in enumerate(
      iter_video_inputs(args.video, args.start_frame, args.sample_stride, args.max_samples)):
    onnx_img = cast_for_onnx(img, onnx_input_type)
    ref = session.run(None, {"img": onnx_img, "big_img": onnx_img})[0]
    ref = ref.astype(np.float32).reshape(-1)
    img32 = img.astype(np.float32)

    for layout in layouts:
      if layout == "nhwc":
        rknn_img = np.ascontiguousarray(np.transpose(img32, (0, 2, 3, 1)))
        got = rknn.inference(inputs=[rknn_img, rknn_img], data_format="nhwc")[0]
      else:
        got = rknn.inference(inputs=[img32, img32])[0]
      got = np.asarray(got, dtype=np.float32).reshape(-1)
      stats[layout].append(compare_stats(ref, got))

    if sample_idx in (0, args.max_samples - 1):
      print(f"sample={sample_idx} frame={frame_idx} ref_abs_mean={np.mean(np.abs(ref)):.6f}", flush=True)
    processed += 1

  print(f"processed_samples={processed}")
  for layout in layouts:
    print_summary(f"{args.rknn.name} {layout} vs {args.onnx.name}", stats[layout])

  rknn.release()
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
