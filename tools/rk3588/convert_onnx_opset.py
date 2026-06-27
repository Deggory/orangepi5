#!/usr/bin/env python3
import argparse
from pathlib import Path

import onnx
from onnx import TensorProto, helper, numpy_helper, version_converter
import numpy as np


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(description="Convert an ONNX model to a target opset.")
  parser.add_argument("--input", type=Path, required=True, help="Input ONNX model.")
  parser.add_argument("--output", type=Path, required=True, help="Output ONNX model.")
  parser.add_argument("--opset", type=int, default=19, help="Target ONNX opset.")
  parser.add_argument("--rewrite-gelu", action="store_true", help="Rewrite Gelu(approximate=tanh) into opset-19 primitive ops.")
  parser.add_argument("--gelu-cubic-clip", type=float, default=None,
                      help="Clip the cubic input in rewritten Gelu to +/- this value to avoid fp16 overflow.")
  parser.add_argument("--float-inputs", action="store_true", help="Change graph inputs to FLOAT16 and bypass direct input Cast nodes.")
  parser.add_argument("--fp16-to-fp32", action="store_true",
                      help="Promote FLOAT16 initializers, value infos, and Cast(to=FLOAT16) nodes to FLOAT.")
  parser.add_argument("--reduce-l2-prescale", type=float, default=None,
                      help="Rewrite ReduceL2(x) as ReduceL2(x / scale) * scale to avoid fp16 overflow.")
  parser.add_argument("--rewrite-policy-feature-gather", action="store_true",
                      help="Rewrite policy Transpose/GatherND(-9..-1)/Transpose feature crop as Slice(features_buffer[:, 16:25, :]).")
  parser.add_argument("--check", action="store_true", help="Run onnx.checker after conversion.")
  return parser.parse_args()


def _const(graph, name: str, value: float, dtype=np.float16) -> str:
  tensor = numpy_helper.from_array(np.array(value, dtype=dtype), name=name)
  graph.initializer.append(tensor)
  return name


def _const_i64(graph, name: str, values: list[int]) -> str:
  tensor = numpy_helper.from_array(np.array(values, dtype=np.int64), name=name)
  graph.initializer.append(tensor)
  return name


def rewrite_gelu_tanh(model: onnx.ModelProto, cubic_clip: float | None = None) -> int:
  graph = model.graph
  one = _const(graph, "gelu_const_one", 1.0)
  half = _const(graph, "gelu_const_half", 0.5)
  coeff = _const(graph, "gelu_const_sqrt_2_over_pi", 0.7978845608028654)
  cubic_coeff = _const(graph, "gelu_const_cubic_coeff", 0.044715)
  clip_min = _const(graph, "gelu_const_clip_min", -cubic_clip) if cubic_clip is not None else None
  clip_max = _const(graph, "gelu_const_clip_max", cubic_clip) if cubic_clip is not None else None

  rewritten = []
  count = 0
  for node in graph.node:
    if node.op_type != "Gelu":
      rewritten.append(node)
      continue

    approximate = "none"
    for attr in node.attribute:
      if attr.name == "approximate":
        approximate = helper.get_attribute_value(attr).decode()
    if approximate != "tanh":
      raise ValueError(f"Only Gelu approximate=tanh can be rewritten, got {approximate!r} at {node.name}")

    x = node.input[0]
    y = node.output[0]
    base = node.name or f"gelu_{count}"
    x2 = f"{base}_x2"
    x3 = f"{base}_x3"
    x_cubic = f"{base}_x_cubic"
    cubic = f"{base}_cubic"
    inner = f"{base}_inner"
    scaled = f"{base}_scaled"
    tanh = f"{base}_tanh"
    plus = f"{base}_plus"
    half_x = f"{base}_half_x"

    gelu_nodes = []
    cubic_source = x
    if cubic_clip is not None:
      gelu_nodes.append(helper.make_node("Clip", [x, clip_min, clip_max], [x_cubic], name=f"{base}_clip_cubic_input"))
      cubic_source = x_cubic

    gelu_nodes.extend([
      helper.make_node("Mul", [cubic_source, cubic_source], [x2], name=f"{base}_mul_x2"),
      helper.make_node("Mul", [x2, cubic_source], [x3], name=f"{base}_mul_x3"),
      helper.make_node("Mul", [x3, cubic_coeff], [cubic], name=f"{base}_mul_cubic_coeff"),
      helper.make_node("Add", [x, cubic], [inner], name=f"{base}_add_inner"),
      helper.make_node("Mul", [inner, coeff], [scaled], name=f"{base}_mul_sqrt_2_over_pi"),
      helper.make_node("Tanh", [scaled], [tanh], name=f"{base}_tanh"),
      helper.make_node("Add", [tanh, one], [plus], name=f"{base}_add_one"),
      helper.make_node("Mul", [x, half], [half_x], name=f"{base}_mul_half"),
      helper.make_node("Mul", [half_x, plus], [y], name=f"{base}_out"),
    ])
    rewritten.extend(gelu_nodes)
    count += 1

  del graph.node[:]
  graph.node.extend(rewritten)
  return count


def make_inputs_float16_and_bypass_casts(model: onnx.ModelProto) -> int:
  graph = model.graph
  input_names = {i.name for i in graph.input}
  replacement = {}
  rewritten = []

  for value_info in graph.input:
    tensor_type = value_info.type.tensor_type
    if tensor_type.elem_type == TensorProto.UINT8:
      tensor_type.elem_type = TensorProto.FLOAT16

  for node in graph.node:
    if node.op_type == "Cast" and node.input and node.input[0] in input_names:
      to_dtype = None
      for attr in node.attribute:
        if attr.name == "to":
          to_dtype = helper.get_attribute_value(attr)
      if to_dtype == TensorProto.FLOAT16:
        replacement[node.output[0]] = node.input[0]
        continue
    rewritten.append(node)

  for node in rewritten:
    for i, name in enumerate(node.input):
      if name in replacement:
        node.input[i] = replacement[name]

  del graph.node[:]
  graph.node.extend(rewritten)
  return len(replacement)


def promote_fp16_to_fp32(model: onnx.ModelProto) -> int:
  count = 0
  for initializer in model.graph.initializer:
    if initializer.data_type == TensorProto.FLOAT16:
      arr = numpy_helper.to_array(initializer).astype(np.float32)
      initializer.CopyFrom(numpy_helper.from_array(arr, initializer.name))
      count += 1

  for value_info in list(model.graph.input) + list(model.graph.output) + list(model.graph.value_info):
    tensor_type = value_info.type.tensor_type
    if tensor_type.elem_type == TensorProto.FLOAT16:
      tensor_type.elem_type = TensorProto.FLOAT
      count += 1

  for node in model.graph.node:
    if node.op_type != "Cast":
      continue
    for attr in node.attribute:
      if attr.name == "to" and helper.get_attribute_value(attr) == TensorProto.FLOAT16:
        attr.i = TensorProto.FLOAT
        count += 1
  return count


def rewrite_reduce_l2_prescale(model: onnx.ModelProto, scale: float) -> int:
  graph = model.graph
  scale_name = _const(graph, f"reduce_l2_prescale_inv_{scale:g}", 1.0 / scale)
  restore_name = _const(graph, f"reduce_l2_prescale_{scale:g}", scale)
  rewritten = []
  count = 0
  for node in graph.node:
    if node.op_type != "ReduceL2":
      rewritten.append(node)
      continue

    original_input = node.input[0]
    original_output = node.output[0]
    scaled_input = f"{original_input}_reduce_l2_scaled_{count}"
    scaled_output = f"{original_output}_scaled_{count}"

    rewritten.append(helper.make_node(
      "Mul", [original_input, scale_name], [scaled_input], name=f"{node.name}_prescale"))
    new_node = helper.make_node(
      "ReduceL2", [scaled_input, *node.input[1:]], [scaled_output], name=node.name)
    new_node.attribute.extend(node.attribute)
    rewritten.append(new_node)
    rewritten.append(helper.make_node(
      "Mul", [scaled_output, restore_name], [original_output], name=f"{node.name}_restore"))
    count += 1

  del graph.node[:]
  graph.node.extend(rewritten)
  return count


def rewrite_policy_feature_gather(model: onnx.ModelProto) -> int:
  graph = model.graph
  nodes = list(graph.node)
  rewritten = []
  count = 0
  i = 0

  while i < len(nodes):
    if i + 2 >= len(nodes):
      rewritten.append(nodes[i])
      i += 1
      continue

    n0, n1, n2 = nodes[i], nodes[i + 1], nodes[i + 2]
    is_feature_crop = (
      n0.op_type == "Transpose" and n0.input == ["features_buffer"] and list(n0.output) == ["val_0"] and
      n1.op_type == "GatherND" and list(n1.input) == ["val_0", "val_6"] and list(n1.output) == ["val_7"] and
      n2.op_type == "Transpose" and list(n2.input) == ["val_7"] and list(n2.output) == ["index"]
    )
    if not is_feature_crop:
      rewritten.append(n0)
      i += 1
      continue

    starts = _const_i64(graph, "policy_feature_slice_starts", [16])
    ends = _const_i64(graph, "policy_feature_slice_ends", [25])
    axes = _const_i64(graph, "policy_feature_slice_axes", [1])
    steps = _const_i64(graph, "policy_feature_slice_steps", [1])
    rewritten.append(helper.make_node(
      "Slice", ["features_buffer", starts, ends, axes, steps], ["index"],
      name="policy_feature_slice_last_9"))
    count += 1
    i += 3

  del graph.node[:]
  graph.node.extend(rewritten)
  return count


def main() -> int:
  args = parse_args()
  model = onnx.load(str(args.input))
  source = [op.version for op in model.opset_import if op.domain in ("", "ai.onnx")]
  print(f"source opset={source}")

  if args.rewrite_gelu:
    count = rewrite_gelu_tanh(model, args.gelu_cubic_clip)
    print(f"rewrote Gelu nodes={count}")
  if args.float_inputs:
    count = make_inputs_float16_and_bypass_casts(model)
    print(f"bypassed input Cast nodes={count}")
  if args.fp16_to_fp32:
    count = promote_fp16_to_fp32(model)
    print(f"promoted fp16 entries={count}")
  if args.reduce_l2_prescale is not None:
    count = rewrite_reduce_l2_prescale(model, args.reduce_l2_prescale)
    print(f"rewrote ReduceL2 nodes={count} prescale={args.reduce_l2_prescale}")
  if args.rewrite_policy_feature_gather:
    count = rewrite_policy_feature_gather(model)
    print(f"rewrote policy feature gathers={count}")

  try:
    converted = version_converter.convert_version(model, args.opset)
  except RuntimeError:
    if not args.rewrite_gelu:
      raise
    converted = model
    for op in converted.opset_import:
      if op.domain in ("", "ai.onnx"):
        op.version = args.opset

  if args.check:
    onnx.checker.check_model(converted)

  args.output.parent.mkdir(parents=True, exist_ok=True)
  onnx.save(converted, str(args.output))
  target = [op.version for op in converted.opset_import if op.domain in ("", "ai.onnx")]
  print(f"saved {args.output} target opset={target}")
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
