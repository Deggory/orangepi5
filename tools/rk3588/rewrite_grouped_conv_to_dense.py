#!/usr/bin/env python3
import argparse
from pathlib import Path

import numpy as np
import onnx
from onnx import numpy_helper


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(
    description="Rewrite selected grouped Conv nodes as equivalent dense Conv nodes.")
  parser.add_argument("--input", type=Path, required=True)
  parser.add_argument("--output", type=Path, required=True)
  parser.add_argument("--node-outputs", required=True,
                      help="Comma-separated Conv output tensor names to rewrite.")
  return parser.parse_args()


def rewrite_weight(weight: np.ndarray, group: int) -> np.ndarray:
  out_channels, channels_per_group, kh, kw = weight.shape
  if out_channels % group != 0:
    raise ValueError(f"out_channels={out_channels} is not divisible by group={group}")
  out_per_group = out_channels // group
  in_channels = channels_per_group * group
  dense = np.zeros((out_channels, in_channels, kh, kw), dtype=weight.dtype)
  for out_channel in range(out_channels):
    group_index = out_channel // out_per_group
    start = group_index * channels_per_group
    dense[out_channel, start:start + channels_per_group, :, :] = weight[out_channel]
  return dense


def main() -> int:
  args = parse_args()
  wanted = {name.strip() for name in args.node_outputs.split(",") if name.strip()}
  if not wanted:
    raise ValueError("no node outputs provided")

  model = onnx.load(args.input)
  initializers = {init.name: init for init in model.graph.initializer}
  rewritten = []

  for node in model.graph.node:
    if node.op_type != "Conv" or not set(node.output) & wanted:
      continue
    group_attr = next((attr for attr in node.attribute if attr.name == "group"), None)
    group = group_attr.i if group_attr is not None else 1
    if group == 1:
      continue
    if len(node.input) < 2 or node.input[1] not in initializers:
      raise ValueError(f"Conv weight initializer not found for {node.name or node.output[0]}")

    weight = numpy_helper.to_array(initializers[node.input[1]])
    initializers[node.input[1]].CopyFrom(numpy_helper.from_array(rewrite_weight(weight, group), node.input[1]))
    if group_attr is not None:
      node.attribute.remove(group_attr)
    rewritten.append(node.output[0])

  missing = wanted - set(rewritten)
  if missing:
    raise ValueError(f"requested grouped Conv outputs were not rewritten: {sorted(missing)}")

  onnx.checker.check_model(model)
  args.output.parent.mkdir(parents=True, exist_ok=True)
  onnx.save(model, args.output)
  print(f"rewritten={','.join(rewritten)}")
  print(args.output)
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
