#!/usr/bin/env python3
"""Summarize replay route messages that affect Qt model overlay validation.

This is a bench/debug helper for RK3588 replay UI checks. It reports whether a
route segment contains fresh `modelV2`, `radarState`, `liveCalibration`, camera,
and selfdrive-state messages, plus enough calibration samples to explain UI
alerts such as "Calibration in Progress".
"""

import argparse
from collections import Counter
from statistics import mean

from openpilot.tools.lib.logreader import LogReader


CHECK_SERVICES = (
  "modelV2",
  "radarState",
  "liveCalibration",
  "selfdriveState",
  "deviceState",
  "pandaStates",
  "carParams",
  "carState",
  "roadCameraState",
)


def _avg(values: list[float]) -> float:
  return mean(values) if values else float("nan")


def _minmax(values: list[float]) -> tuple[float, float]:
  return (min(values), max(values)) if values else (float("nan"), float("nan"))


def summarize(route: str, segment: int, mode: str, model_stats: bool) -> None:
  name = f"{route}/{segment}/{mode}"
  counts: Counter[str] = Counter()
  cal_samples = []
  selfdrive_samples = []
  lane_probs = [[] for _ in range(4)]
  road_edge_stds = [[] for _ in range(2)]
  path_y0 = []
  path_y10 = []
  path_y20 = []
  model_execution_ms = []
  lane_change_states: Counter[str] = Counter()
  device_types: Counter[str] = Counter()
  road_sensors: Counter[str] = Counter()
  road_frame_ids = []
  road_encode_frame_ids = []

  for msg in LogReader(name):
    which = msg.which()
    counts[which] += 1

    if which == "liveCalibration":
      live_calib = msg.liveCalibration
      cal_samples.append((
        live_calib.calStatus,
        live_calib.calPerc,
        live_calib.validBlocks,
        list(live_calib.rpyCalib),
        list(live_calib.height),
      ))
    elif which == "selfdriveState":
      sds = msg.selfdriveState
      selfdrive_samples.append((
        sds.enabled,
        sds.alertText1,
        sds.alertText2,
        sds.alertType,
      ))
    elif which == "modelV2" and model_stats:
      model = msg.modelV2
      for i, prob in enumerate(model.laneLineProbs):
        if i < len(lane_probs):
          lane_probs[i].append(float(prob))
      for i, std in enumerate(model.roadEdgeStds):
        if i < len(road_edge_stds):
          road_edge_stds[i].append(float(std))
      pos_y = list(model.position.y)
      model_execution_ms.append(float(model.modelExecutionTime) * 1000.0)
      if len(pos_y) > 0:
        path_y0.append(float(pos_y[0]))
      if len(pos_y) > 10:
        path_y10.append(float(pos_y[10]))
      if len(pos_y) > 20:
        path_y20.append(float(pos_y[20]))
      lane_change_states[str(model.meta.laneChangeState)] += 1
    elif which == "deviceState":
      device_types[str(msg.deviceState.deviceType)] += 1
    elif which == "roadCameraState":
      road = msg.roadCameraState
      road_sensors[str(road.sensor)] += 1
      road_frame_ids.append(int(road.frameId))
    elif which == "roadEncodeIdx":
      road_encode_frame_ids.append(int(msg.roadEncodeIdx.frameId))

  print(f"segment={segment} mode={mode}")
  print("counts " + " ".join(f"{service}={counts[service]}" for service in CHECK_SERVICES))
  if device_types:
    print("deviceTypes " + " ".join(f"{device}:{count}" for device, count in sorted(device_types.items())))
  if road_sensors:
    print("roadCameraSensors " + " ".join(f"{sensor}:{count}" for sensor, count in sorted(road_sensors.items())))
  if road_frame_ids:
    print(f"roadCameraFrameIds first={road_frame_ids[0]} last={road_frame_ids[-1]} min={min(road_frame_ids)} max={max(road_frame_ids)}")
  if road_encode_frame_ids:
    print(f"roadEncodeFrameIds first={road_encode_frame_ids[0]} last={road_encode_frame_ids[-1]} min={min(road_encode_frame_ids)} max={max(road_encode_frame_ids)}")
  if model_stats and counts["modelV2"]:
    lane_summary = []
    for i, values in enumerate(lane_probs):
      low, high = _minmax(values)
      lane_summary.append(f"L{i}=avg:{_avg(values):.3f} min:{low:.3f} max:{high:.3f}")
    edge_summary = []
    for i, values in enumerate(road_edge_stds):
      low, high = _minmax(values)
      edge_summary.append(f"E{i}=std_avg:{_avg(values):.3f} min:{low:.3f} max:{high:.3f}")
    print("laneLineProbs " + " ".join(lane_summary))
    print("roadEdgeStds " + " ".join(edge_summary))
    print(f"pathY avg y0={_avg(path_y0):.3f} y10={_avg(path_y10):.3f} y20={_avg(path_y20):.3f}")
    low, high = _minmax(model_execution_ms)
    print(f"modelExecutionTimeMs avg:{_avg(model_execution_ms):.3f} min:{low:.3f} max:{high:.3f}")
    print("laneChangeState " + " ".join(f"{state}:{count}" for state, count in sorted(lane_change_states.items())))
  if cal_samples:
    print(f"liveCalibration first={cal_samples[0]}")
    print(f"liveCalibration last={cal_samples[-1]}")
  else:
    print("liveCalibration none")
  if selfdrive_samples:
    first_alert = next((sample for sample in selfdrive_samples if sample[1] or sample[2] or sample[3]), None)
    print(f"selfdriveState first={selfdrive_samples[0]}")
    print(f"selfdriveState first_alert={first_alert}")
    print(f"selfdriveState last={selfdrive_samples[-1]}")
  else:
    print("selfdriveState none")


def main() -> None:
  parser = argparse.ArgumentParser(description="Inspect replay route overlay inputs")
  parser.add_argument("route")
  parser.add_argument("--segments", default="0:13", help="segment range, e.g. 0:13 or 2")
  parser.add_argument("--mode", default="q", choices=("q", "r"), help="qlog or rlog mode")
  parser.add_argument("--model-stats", action="store_true", help="summarize modelV2 lane/path confidence")
  args = parser.parse_args()

  if ":" in args.segments:
    start_s, end_s = args.segments.split(":", 1)
    segments = range(int(start_s), int(end_s))
  else:
    segments = [int(args.segments)]

  for segment in segments:
    try:
      summarize(args.route, segment, args.mode, args.model_stats)
    except Exception as exc:
      print(f"segment={segment} mode={args.mode} error={exc}")


if __name__ == "__main__":
  main()
