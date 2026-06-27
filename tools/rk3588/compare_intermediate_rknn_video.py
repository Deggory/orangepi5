#!/usr/bin/env python3
import argparse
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
  cast_for_onnx,
  compare_stats,
  iter_video_inputs,
  print_summary,
)


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(
    description="Feed an ONNX intermediate tensor into a single-input RKNN submodel and compare outputs.")
  parser.add_argument("--video", type=Path, default=Path("day.mp4"))
  parser.add_argument("--source-onnx", type=Path, required=True,
                      help="Original ONNX model used to produce the intermediate input and reference output.")
  parser.add_argument("--sub-rknn", type=Path, required=True)
  parser.add_argument("--input-name", required=True, help="Intermediate tensor used as RKNN input.")
  parser.add_argument("--output-name", required=True, help="Reference output tensor to compare.")
  parser.add_argument("--max-samples", type=int, default=10)
  parser.add_argument("--sample-stride", type=int, default=30)
  parser.add_argument("--start-frame", type=int, default=0)
  parser.add_argument("--layout", choices=("nchw", "nhwc", "both"), default="both")
  parser.add_argument("--inputs-pass-through",
                      help="Comma-separated RKNN inputs_pass_through flags, for example 1.")
  parser.add_argument("--core-mask", default="NPU_CORE_0_1_2")
  return parser.parse_args()


def make_probe_session(source: Path, outputs: list[str]) -> ort.InferenceSession:
  model = shape_inference.infer_shapes(onnx.load(source))
  infos = {
    vi.name: vi
    for vi in list(model.graph.input) + list(model.graph.value_info) + list(model.graph.output)
  }
  existing_outputs = {out.name for out in model.graph.output}
  for name in outputs:
    if name not in existing_outputs:
      if name not in infos:
        raise ValueError(f"value_info not found for {name}")
      model.graph.output.append(infos[name])

  with tempfile.NamedTemporaryFile(suffix=".onnx", delete=False) as f:
    onnx.save(model, f.name)
    probe_path = f.name
  return ort.InferenceSession(probe_path, providers=["CPUExecutionProvider"])


def run_rknn(rknn: RKNNLite, tensor: np.ndarray, layout: str,
             inputs_pass_through: list[int] | None) -> np.ndarray:
  tensor = tensor.astype(np.float32)
  kwargs = {}
  if inputs_pass_through is not None:
    kwargs["inputs_pass_through"] = inputs_pass_through
  if layout == "nhwc" and tensor.ndim == 4:
    tensor = np.ascontiguousarray(np.transpose(tensor, (0, 2, 3, 1)))
    kwargs["data_format"] = "nhwc"
  got = rknn.inference(inputs=[tensor], **kwargs)[0]
  return np.asarray(got, dtype=np.float32).reshape(-1)


def main() -> int:
  args = parse_args()
  probe = make_probe_session(args.source_onnx, [args.input_name, args.output_name])
  source_input_type = probe.get_inputs()[0].type

  rknn = RKNNLite()
  ret = rknn.load_rknn(str(args.sub_rknn.resolve()))
  if ret != 0:
    raise RuntimeError(f"load_rknn failed for {args.sub_rknn}: {ret}")
  ret = rknn.init_runtime(core_mask=getattr(RKNNLite, args.core_mask))
  if ret != 0:
    raise RuntimeError(f"init_runtime failed for {args.sub_rknn}: {ret}")

  layouts = ["nchw", "nhwc"] if args.layout == "both" else [args.layout]
  stats = {layout: [] for layout in layouts}
  inputs_pass_through = ([int(x.strip()) for x in args.inputs_pass_through.split(",")]
                         if args.inputs_pass_through else None)

  processed = 0
  for sample_idx, (frame_idx, img) in enumerate(
      iter_video_inputs(args.video, args.start_frame, args.sample_stride, args.max_samples)):
    onnx_img = cast_for_onnx(img, source_input_type)
    values = probe.run([args.input_name, args.output_name], {"img": onnx_img, "big_img": onnx_img})
    sub_input, ref = values[0], values[1].astype(np.float32).reshape(-1)

    for layout in layouts:
      stats[layout].append(compare_stats(ref, run_rknn(rknn, sub_input, layout, inputs_pass_through)))

    if sample_idx in (0, args.max_samples - 1):
      print(f"sample={sample_idx} frame={frame_idx} ref_abs_mean={np.mean(np.abs(ref)):.6f}", flush=True)
    processed += 1

  print(f"processed_samples={processed}")
  for layout in layouts:
    print_summary(f"{args.sub_rknn.name} {layout} {args.input_name}->{args.output_name}", stats[layout])

  rknn.release()
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
