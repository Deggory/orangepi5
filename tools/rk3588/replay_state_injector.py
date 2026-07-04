#!/usr/bin/env python3
"""Publish bench-only UI state messages for replay overlay validation.

Some downloadable replay routes contain camera/model/radar data but no
`pandaStates` or `selfdriveState`, so the real Qt UI stays offroad and never
enters `AnnotatedCameraWidget`/`ModelRenderer`. This helper is intentionally
limited to replay bench runs: it publishes fake ignition/start state and clean
selfdrive status while C++ replay publishes the real route data.
"""

import argparse
import os
from pathlib import Path
import signal
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
  sys.path.insert(0, str(ROOT))

from cereal import custom, log
import cereal.messaging as messaging
from openpilot.system.hardware import HARDWARE


RUNNING = True


def set_if_field(msg, field: str, value) -> None:
  try:
    setattr(msg, field, value)
  except AttributeError:
    pass


def _stop(_signum, _frame) -> None:
  global RUNNING
  RUNNING = False


def main() -> None:
  parser = argparse.ArgumentParser(description="Inject bench-only started/ignition UI state for replay")
  parser.add_argument("--hz", type=float, default=20.0, help="publish frequency")
  parser.add_argument("--no-device-state", action="store_true", help="do not publish deviceState.started")
  parser.add_argument("--vehicle-state", action="store_true", help="publish simple carState/controlsState for bench UI/modeld")
  parser.add_argument("--enabled", action="store_true", help="publish enabled selfdriveState instead of clean disengaged")
  parser.add_argument("--calibrated", action="store_true", help="publish bench-only calibrated liveCalibration")
  args = parser.parse_args()

  signal.signal(signal.SIGINT, _stop)
  signal.signal(signal.SIGTERM, _stop)

  services = ["pandaStates", "selfdriveState", "selfdriveStateSP", "onroadEvents", "onroadEventsSP"]
  if not args.no_device_state:
    services.append("deviceState")
  if args.vehicle_state:
    services += ["carState", "controlsState"]
  if args.calibrated:
    services.append("liveCalibration")
  prefix = os.environ.get("OPENPILOT_PREFIX", "")
  if prefix:
    Path("/dev/shm", prefix).mkdir(parents=True, exist_ok=True)
  pm = messaging.PubMaster(services)

  device_state = messaging.new_message("deviceState")
  device_state.valid = True
  device_state.deviceState.started = True
  device_state.deviceState.deviceType = HARDWARE.get_device_type()

  panda_states = messaging.new_message("pandaStates", 1)
  panda_states.valid = True
  panda_states.pandaStates[0].ignitionLine = True
  panda_states.pandaStates[0].pandaType = log.PandaState.PandaType.uno

  car_state = messaging.new_message("carState")
  car_state.valid = True
  set_if_field(car_state.carState, "vEgo", 0.0)
  set_if_field(car_state.carState, "vEgoCluster", 0.0)
  set_if_field(car_state.carState, "standstill", True)
  set_if_field(car_state.carState.cruiseState, "available", True)

  selfdrive_state = messaging.new_message("selfdriveState")
  selfdrive_state.valid = True
  selfdrive_state.selfdriveState.enabled = args.enabled
  selfdrive_state.selfdriveState.active = args.enabled
  selfdrive_state.selfdriveState.engageable = True
  selfdrive_state.selfdriveState.state = (
    log.SelfdriveState.OpenpilotState.enabled if args.enabled else log.SelfdriveState.OpenpilotState.disabled
  )
  selfdrive_state.selfdriveState.alertText1 = ""
  selfdrive_state.selfdriveState.alertText2 = ""
  selfdrive_state.selfdriveState.alertType = ""

  selfdrive_state_sp = messaging.new_message("selfdriveStateSP")
  selfdrive_state_sp.valid = True
  selfdrive_state_sp.selfdriveStateSP.mads.available = False
  selfdrive_state_sp.selfdriveStateSP.mads.enabled = False
  selfdrive_state_sp.selfdriveStateSP.mads.active = False
  selfdrive_state_sp.selfdriveStateSP.mads.state = custom.ModularAssistiveDrivingSystem.ModularAssistiveDrivingSystemState.disabled

  controls_state = messaging.new_message("controlsState")
  controls_state.valid = True
  set_if_field(controls_state.controlsState, "enabled", args.enabled)
  set_if_field(controls_state.controlsState, "active", args.enabled)
  set_if_field(controls_state.controlsState, "vCruiseDEPRECATED", 30.0)
  set_if_field(controls_state.controlsState, "vCruiseCluster", 30.0)

  live_calibration = messaging.new_message("liveCalibration")
  live_calibration.valid = True
  live_calibration.liveCalibration.validBlocks = 5
  live_calibration.liveCalibration.calStatus = log.LiveCalibrationData.Status.calibrated
  live_calibration.liveCalibration.calPerc = 100
  live_calibration.liveCalibration.rpyCalib = [0.0, 0.0, 0.0]
  live_calibration.liveCalibration.rpyCalibSpread = [0.0, 0.0, 0.0]
  live_calibration.liveCalibration.wideFromDeviceEuler = [0.0, 0.0, 0.0]
  live_calibration.liveCalibration.height = [1.22]

  interval = 1.0 / max(args.hz, 1.0)
  while RUNNING:
    if not args.no_device_state:
      pm.send("deviceState", device_state)
      device_state.clear_write_flag()
    if args.vehicle_state:
      pm.send("carState", car_state)
      pm.send("controlsState", controls_state)
      car_state.clear_write_flag()
      controls_state.clear_write_flag()
    if args.calibrated:
      pm.send("liveCalibration", live_calibration)
      live_calibration.clear_write_flag()
    pm.send("pandaStates", panda_states)
    pm.send("selfdriveState", selfdrive_state)
    pm.send("selfdriveStateSP", selfdrive_state_sp)
    pm.send("onroadEvents", messaging.new_message("onroadEvents", 0))
    pm.send("onroadEventsSP", messaging.new_message("onroadEventsSP", 0))
    panda_states.clear_write_flag()
    selfdrive_state.clear_write_flag()
    selfdrive_state_sp.clear_write_flag()
    time.sleep(interval)


if __name__ == "__main__":
  main()
