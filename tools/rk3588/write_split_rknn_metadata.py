#!/usr/bin/env python3
"""Write metadata pickles for the documented split RKNN driving models."""

import pickle
from pathlib import Path


MODELS_DIR = Path(__file__).resolve().parents[2] / "selfdrive/modeld/models"


def main() -> int:
  vision_metadata = {
    "input_shapes": {
      "input_imgs": (1, 12, 128, 256),
      "big_input_imgs": (1, 12, 128, 256),
    },
    "output_shapes": {
      "outputs": (1, 1576),
    },
    "output_slices": {
      "meta": slice(0, 55),
      "desire_pred": slice(55, 87),
      "pose": slice(87, 99),
      "wide_from_device_euler": slice(99, 105),
      "road_transform": slice(105, 117),
      "lane_lines": slice(117, 645),
      "lane_lines_prob": slice(645, 653),
      "road_edges": slice(653, 917),
      # The RKNN plan records a broader 917:1061 lead region. This checkout's
      # current Parser expects the first 102 values for lead MDN parsing.
      "lead": slice(917, 1019),
      "lead_prob": slice(1061, 1064),
      "hidden_state": slice(1064, 1576),
    },
  }

  policy_metadata = {
    "input_shapes": {
      "desire": (1, 25, 8),
      "traffic_convention": (1, 2),
      "features_buffer": (1, 25, 512),
    },
    "output_shapes": {
      "outputs": (1, 1000),
    },
    "output_slices": {
      "plan": slice(0, 990),
      "desire_state": slice(990, 998),
      "desired_curvature": slice(998, 1000),
    },
  }

  for name, metadata in (
    ("driving_vision_metadata.pkl", vision_metadata),
    ("driving_policy_metadata.pkl", policy_metadata),
  ):
    path = MODELS_DIR / name
    with open(path, "wb") as f:
      pickle.dump(metadata, f, protocol=pickle.HIGHEST_PROTOCOL)
    print(f"wrote {path}")

  return 0


if __name__ == "__main__":
  raise SystemExit(main())
