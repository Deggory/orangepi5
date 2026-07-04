#!/usr/bin/env python3
"""Smoke-test split RKNN driving models on RK3588 without ONNX metadata.

This is a bring-up probe for externally sourced FP16 RKNN artifacts. It does
not validate driving correctness; it only checks RKNNLite load/init/inference,
output finiteness, and rough timing for the known split vision/policy shapes
recorded in AI/rk3588.md and AI/roadmap.md.
"""

import argparse
import time
from pathlib import Path

import numpy as np
from rknnlite.api import RKNNLite


VISION_NCHW = [(1, 12, 128, 256), (1, 12, 128, 256)]
VISION_NHWC = [(1, 128, 256, 12), (1, 128, 256, 12)]
POLICY_SHAPES = [(1, 25, 8), (1, 2), (1, 2), (1, 25, 1), (1, 25, 512)]


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(description="Probe split FP16 RKNN driving models.")
  parser.add_argument("--vision-rknn", type=Path, default=Path("selfdrive/modeld/models/driving_vision_rk3588.rknn"))
  parser.add_argument("--policy-rknn", type=Path, default=Path("selfdrive/modeld/models/driving_policy_rk3588.rknn"))
  parser.add_argument("--loops", type=int, default=20)
  parser.add_argument("--core-mask", default="NPU_CORE_0_1_2")
  parser.add_argument("--vision-core-mask", default=None,
                      help="Optional core mask for vision only. Defaults to --core-mask.")
  parser.add_argument("--policy-core-mask", default=None,
                      help="Optional core mask for policy only. Defaults to --core-mask.")
  parser.add_argument("--vision-layout", choices=("nchw", "nhwc", "both"), default="both")
  parser.add_argument("--policy-pass-through", default="0,0,0,0,0",
                      help="Comma-separated RKNN inputs_pass_through flags for policy inputs.")
  return parser.parse_args()


def core_mask_from_name(name: str):
  return getattr(RKNNLite, name)


def random_fp16_inputs(shapes: list[tuple[int, ...]], seed: int) -> list[np.ndarray]:
  rng = np.random.default_rng(seed)
  return [rng.random(shape, dtype=np.float32).astype(np.float16) for shape in shapes]


def summarize_outputs(name: str, outputs) -> None:
  for i, out in enumerate(outputs or []):
    arr = np.asarray(out, dtype=np.float32)
    finite = np.isfinite(arr)
    finite_ratio = float(finite.mean()) if arr.size else 0.0
    finite_vals = arr[finite]
    if finite_vals.size:
      print(
        f"{name} output[{i}]: shape={arr.shape} dtype={np.asarray(out).dtype} "
        f"finite={finite_ratio:.6f} min={finite_vals.min():.6g} max={finite_vals.max():.6g}",
        flush=True,
      )
    else:
      print(f"{name} output[{i}]: shape={arr.shape} dtype={np.asarray(out).dtype} finite=0.000000", flush=True)


def run_model(name: str, path: Path, inputs: list[np.ndarray], loops: int, core_mask: str,
              data_format: str | None = None, inputs_pass_through: list[int] | None = None) -> bool:
  print(f"\n== {name} ==", flush=True)
  print(f"path={path}", flush=True)
  for i, arr in enumerate(inputs):
    print(f"input[{i}]: shape={arr.shape} dtype={arr.dtype}", flush=True)

  rknn = RKNNLite()
  ret = rknn.load_rknn(str(path.resolve()))
  if ret != 0:
    print(f"{name}: load_rknn failed ret={ret}", flush=True)
    return False

  ret = rknn.init_runtime(core_mask=core_mask_from_name(core_mask))
  if ret != 0:
    print(f"{name}: init_runtime failed ret={ret}", flush=True)
    rknn.release()
    return False

  print(rknn.get_sdk_version(), flush=True)
  times = []
  outputs = None
  try:
    for _ in range(loops):
      t0 = time.perf_counter()
      kwargs = {}
      if data_format is not None:
        kwargs["data_format"] = data_format
      if inputs_pass_through is not None:
        kwargs["inputs_pass_through"] = inputs_pass_through
      outputs = rknn.inference(inputs=inputs, **kwargs)
      times.append(time.perf_counter() - t0)
  except Exception as e:
    print(f"{name}: inference raised {type(e).__name__}: {e}", flush=True)
    rknn.release()
    return False

  summarize_outputs(name, outputs)
  if times:
    print(f"{name}: avg={sum(times) / len(times):.6f}s min={min(times):.6f}s max={max(times):.6f}s", flush=True)
  rknn.release()
  return True


def main() -> int:
  args = parse_args()
  ok = True
  vision_core_mask = args.vision_core_mask or args.core_mask
  policy_core_mask = args.policy_core_mask or args.core_mask

  if args.vision_layout in ("nchw", "both"):
    ok = run_model(
      "vision_nchw_fp16",
      args.vision_rknn,
      random_fp16_inputs(VISION_NCHW, 0),
      args.loops,
      vision_core_mask,
    ) and ok

  if args.vision_layout in ("nhwc", "both"):
    ok = run_model(
      "vision_nhwc_fp16",
      args.vision_rknn,
      random_fp16_inputs(VISION_NHWC, 1),
      args.loops,
      vision_core_mask,
      data_format="nhwc",
    ) and ok

  policy_pass_through = [int(x.strip()) for x in args.policy_pass_through.split(",") if x.strip()]
  ok = run_model(
    "policy_fp16",
    args.policy_rknn,
    random_fp16_inputs(POLICY_SHAPES, 2),
    args.loops,
    policy_core_mask,
    inputs_pass_through=policy_pass_through,
  ) and ok

  return 0 if ok else 1


if __name__ == "__main__":
  raise SystemExit(main())
