#!/usr/bin/env python3
"""Collect compact modelV2 geometry stats from a replay or live msgq prefix."""

import argparse
import json
import time
from statistics import mean

import cereal.messaging as messaging


def percentile(vals: list[float], pct: float) -> float:
  if not vals:
    return 0.0
  ordered = sorted(vals)
  rank = (len(ordered) - 1) * pct / 100.0
  low = int(rank)
  high = min(low + 1, len(ordered) - 1)
  frac = rank - low
  return ordered[low] * (1.0 - frac) + ordered[high] * frac


def sample_model(model) -> dict:
  pos_x = list(model.position.x)
  pos_y = list(model.position.y)
  pos_z = list(model.position.z)
  lane_probs = list(model.laneLineProbs)
  lane_y = [list(line.y) for line in model.laneLines]
  road_y = [list(edge.y) for edge in model.roadEdges]

  def at(values, idx):
    return float(values[idx]) if idx < len(values) else None

  return {
    "frameId": int(model.frameId),
    "exec_ms": float(model.modelExecutionTime),
    "path_y_0": at(pos_y, 0),
    "path_y_5": at(pos_y, 5),
    "path_y_10": at(pos_y, 10),
    "path_y_20": at(pos_y, 20),
    "path_y_last": float(pos_y[-1]) if pos_y else None,
    "path_z_0": at(pos_z, 0),
    "path_z_10": at(pos_z, 10),
    "path_z_last": float(pos_z[-1]) if pos_z else None,
    "path_x_last": float(pos_x[-1]) if pos_x else None,
    "path_abs_y_max": max((abs(float(y)) for y in pos_y), default=0.0),
    "lane_probs": [float(x) for x in lane_probs],
    "lane0_y_10": at(lane_y[0], 10) if len(lane_y) > 0 else None,
    "lane1_y_10": at(lane_y[1], 10) if len(lane_y) > 1 else None,
    "lane2_y_10": at(lane_y[2], 10) if len(lane_y) > 2 else None,
    "lane3_y_10": at(lane_y[3], 10) if len(lane_y) > 3 else None,
    "road0_y_10": at(road_y[0], 10) if len(road_y) > 0 else None,
    "road1_y_10": at(road_y[1], 10) if len(road_y) > 1 else None,
  }


def summarize(samples: list[dict]) -> dict:
  keys = [
    "exec_ms", "path_y_0", "path_y_5", "path_y_10", "path_y_20", "path_y_last",
    "path_z_0", "path_z_10", "path_z_last", "path_abs_y_max",
    "lane0_y_10", "lane1_y_10", "lane2_y_10", "lane3_y_10", "road0_y_10", "road1_y_10",
  ]
  out = {
    "samples": len(samples),
    "first": samples[0] if samples else None,
    "last": samples[-1] if samples else None,
  }
  stats = {}
  for key in keys:
    vals = [s[key] for s in samples if s.get(key) is not None]
    if vals:
      stats[key] = {
        "mean": mean(vals),
        "min": min(vals),
        "max": max(vals),
      }
  out["stats"] = stats
  if samples and samples[0].get("lane_probs"):
    lane_count = len(samples[0]["lane_probs"])
    out["lane_prob_mean"] = [
      mean(s["lane_probs"][i] for s in samples if len(s["lane_probs"]) > i)
      for i in range(lane_count)
    ]
  exec_vals = [s["exec_ms"] * 1000.0 for s in samples if s.get("exec_ms") is not None]
  if exec_vals:
    out["model_execution_ms"] = {
      "p50": percentile(exec_vals, 50),
      "p95": percentile(exec_vals, 95),
      "p99": percentile(exec_vals, 99),
      "max": max(exec_vals),
      "over_50": sum(v > 50.0 for v in exec_vals),
      "over_60": sum(v > 60.0 for v in exec_vals),
      "over_70": sum(v > 70.0 for v in exec_vals),
    }
  return out


def main() -> int:
  parser = argparse.ArgumentParser()
  parser.add_argument("--prefix", help="OPENPILOT_PREFIX/msgq prefix to subscribe to.")
  parser.add_argument("--samples", type=int, default=80)
  parser.add_argument("--timeout", type=float, default=30.0)
  parser.add_argument("--json", action="store_true")
  args = parser.parse_args()

  if args.prefix:
    messaging.set_fake_prefix(args.prefix)

  sm = messaging.SubMaster(["modelV2"])
  samples = []
  deadline = time.monotonic() + args.timeout
  while len(samples) < args.samples and time.monotonic() < deadline:
    sm.update(1000)
    if sm.updated["modelV2"]:
      samples.append(sample_model(sm["modelV2"]))

  result = summarize(samples)
  if args.json:
    print(json.dumps(result, indent=2, sort_keys=True))
  else:
    print(f"samples={result['samples']}")
    if result["first"]:
      print("first=" + json.dumps(result["first"], sort_keys=True))
      print("last=" + json.dumps(result["last"], sort_keys=True))
    for key, stat in result["stats"].items():
      print(f"{key}: mean={stat['mean']:.6f} min={stat['min']:.6f} max={stat['max']:.6f}")
    if "model_execution_ms" in result:
      timing = result["model_execution_ms"]
      print(
        "modelExecutionTimeMs: "
        f"p50={timing['p50']:.3f} p95={timing['p95']:.3f} p99={timing['p99']:.3f} max={timing['max']:.3f} "
        f"over50={timing['over_50']} over60={timing['over_60']} over70={timing['over_70']}"
      )
    if "lane_prob_mean" in result:
      print("lane_prob_mean=" + ",".join(f"{x:.6f}" for x in result["lane_prob_mean"]))
  return 0 if samples else 1


if __name__ == "__main__":
  raise SystemExit(main())
