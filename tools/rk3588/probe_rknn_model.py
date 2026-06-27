#!/usr/bin/env python3
import argparse
import pickle
import time
from pathlib import Path

import numpy as np
from rknnlite.api import RKNNLite


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(description="Load and run an RKNN model with random inputs.")
  parser.add_argument("--rknn", type=Path, required=True, help="RKNN model path.")
  parser.add_argument("--metadata", type=Path, required=True, help="openpilot metadata pkl path.")
  parser.add_argument("--loops", type=int, default=10, help="Number of inference loops.")
  parser.add_argument("--core-mask", default="NPU_CORE_0_1_2", help="RKNNLite core mask attribute.")
  return parser.parse_args()


def core_mask_from_name(name: str):
  return getattr(RKNNLite, name)


def main() -> int:
  args = parse_args()
  meta = pickle.load(open(args.metadata, "rb"))
  input_shapes = meta["input_shapes"]

  rknn = RKNNLite()
  ret = rknn.load_rknn(str(args.rknn.resolve()))
  if ret != 0:
    print(f"load_rknn failed: {ret}")
    return ret

  ret = rknn.init_runtime(core_mask=core_mask_from_name(args.core_mask))
  if ret != 0:
    print(f"init_runtime failed: {ret}")
    return ret

  print(rknn.get_sdk_version())
  rng = np.random.default_rng(0)
  inputs = []
  for name, shape in input_shapes.items():
    arr = rng.random(shape, dtype=np.float32)
    inputs.append(arr)
    print(f"input {name}: shape={arr.shape} dtype={arr.dtype}")

  # RKNN often reports image models as NHWC. Keep this probe shape-neutral first;
  # layout fixes belong in the model-specific backend after querying attributes.
  times = []
  outputs = None
  for _ in range(args.loops):
    t0 = time.perf_counter()
    outputs = rknn.inference(inputs=inputs)
    times.append(time.perf_counter() - t0)

  if outputs is None:
    print("no outputs")
    return 1

  for i, out in enumerate(outputs):
    print(f"output[{i}]: shape={np.asarray(out).shape} dtype={np.asarray(out).dtype}")
  print("avg=%.6fs min=%.6fs max=%.6fs" % (sum(times) / len(times), min(times), max(times)))
  rknn.release()
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
