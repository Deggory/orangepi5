#!/usr/bin/env python3
import argparse
import ast
from pathlib import Path

from rknn.api import RKNN


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(description="Convert an ONNX model to RKNN for RK3588.")
  parser.add_argument("--onnx", type=Path, required=True, help="Input ONNX model path.")
  parser.add_argument("--output", type=Path, required=True, help="Output RKNN model path.")
  parser.add_argument("--target", default="rk3588", help="RKNN target platform.")
  parser.add_argument("--quantize", dest="quantize", action="store_true", help="Enable quantization.")
  parser.add_argument("--no-quantize", dest="quantize", action="store_false", help="Disable quantization.")
  parser.set_defaults(quantize=False)
  parser.add_argument("--dataset", type=Path, help="Calibration dataset text file for quantization.")
  parser.add_argument("--float-dtype", default="float16", choices=["float16", "bfloat16", "tfloat32"], help="Float dtype for non-quantized build.")
  parser.add_argument("--optimization-level", type=int, default=3, choices=[0, 1, 2, 3], help="RKNN optimizer level.")
  parser.add_argument("--inputs", help="Comma-separated ONNX input tensor names to load explicitly.")
  parser.add_argument("--input-size-list", help="Python literal list for RKNN load_onnx input_size_list.")
  parser.add_argument("--outputs", help="Comma-separated ONNX output tensor names to export from the RKNN model.")
  parser.add_argument("--verbose", action="store_true", help="Enable RKNN verbose logging.")
  return parser.parse_args()


def main() -> int:
  args = parse_args()
  onnx_path = args.onnx.resolve()
  output_path = args.output.resolve()

  if not onnx_path.is_file():
    raise FileNotFoundError(f"ONNX model not found: {onnx_path}")
  if args.quantize and (args.dataset is None or not args.dataset.is_file()):
    raise FileNotFoundError("--dataset is required when --quantize is used")

  output_path.parent.mkdir(parents=True, exist_ok=True)

  rknn = RKNN(verbose=args.verbose)
  try:
    print(f"--> Config RKNN target={args.target} float_dtype={args.float_dtype} optimization_level={args.optimization_level}")
    ret = rknn.config(target_platform=args.target, float_dtype=args.float_dtype, optimization_level=args.optimization_level)
    if ret != 0:
      print(f"Config failed: {ret}")
      return ret
    print("done")

    print(f"--> Load ONNX: {onnx_path}")
    inputs = [x.strip() for x in args.inputs.split(",")] if args.inputs else None
    input_size_list = ast.literal_eval(args.input_size_list) if args.input_size_list else None
    outputs = [x.strip() for x in args.outputs.split(",")] if args.outputs else None
    ret = rknn.load_onnx(model=str(onnx_path), inputs=inputs, input_size_list=input_size_list, outputs=outputs)
    if ret != 0:
      print(f"Load ONNX failed: {ret}")
      return ret
    print("done")

    print(f"--> Build RKNN quantize={args.quantize}")
    dataset = str(args.dataset.resolve()) if args.dataset else None
    ret = rknn.build(do_quantization=args.quantize, dataset=dataset)
    if ret != 0:
      print(f"Build failed: {ret}")
      return ret
    print("done")

    print(f"--> Export RKNN: {output_path}")
    ret = rknn.export_rknn(str(output_path))
    if ret != 0:
      print(f"Export failed: {ret}")
      return ret
    print("done")
    return 0
  finally:
    rknn.release()


if __name__ == "__main__":
  raise SystemExit(main())
