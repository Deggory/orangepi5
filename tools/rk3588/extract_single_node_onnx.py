#!/usr/bin/env python3
import argparse
import copy
from pathlib import Path

import onnx
from onnx import helper, shape_inference


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(description="Extract a single ONNX node as a standalone model.")
  parser.add_argument("--source", type=Path, required=True)
  parser.add_argument("--output", type=Path, required=True)
  parser.add_argument("--node-output", required=True, help="Output tensor name of the node to extract.")
  parser.add_argument("--input-name", required=True, help="Dynamic input tensor name for the extracted node.")
  return parser.parse_args()


def main() -> int:
  args = parse_args()
  model = shape_inference.infer_shapes(onnx.load(args.source))
  value_infos = {
    vi.name: vi
    for vi in list(model.graph.input) + list(model.graph.value_info) + list(model.graph.output)
  }
  initializers = {init.name: init for init in model.graph.initializer}

  node = None
  for candidate in model.graph.node:
    if args.node_output in candidate.output:
      node = candidate
      break
  if node is None:
    raise ValueError(f"node output not found: {args.node_output}")
  if args.input_name not in node.input:
    raise ValueError(f"{args.input_name} is not an input of node {node.name or node.op_type}")
  if args.input_name not in value_infos:
    raise ValueError(f"value_info not found for input: {args.input_name}")
  if args.node_output not in value_infos:
    raise ValueError(f"value_info not found for output: {args.node_output}")

  graph_initializers = []
  for name in node.input:
    if name == args.input_name or not name:
      continue
    if name not in initializers:
      raise ValueError(f"unsupported non-initializer node input: {name}")
    graph_initializers.append(copy.deepcopy(initializers[name]))

  graph = helper.make_graph(
    [copy.deepcopy(node)],
    f"{args.node_output}_single_node",
    [copy.deepcopy(value_infos[args.input_name])],
    [copy.deepcopy(value_infos[args.node_output])],
    graph_initializers,
  )
  out_model = helper.make_model(graph, opset_imports=model.opset_import)
  out_model.ir_version = model.ir_version
  onnx.checker.check_model(out_model)
  args.output.parent.mkdir(parents=True, exist_ok=True)
  onnx.save(out_model, args.output)
  print(args.output)
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
