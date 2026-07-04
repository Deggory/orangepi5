#!/usr/bin/env python3
import os
import signal
import subprocess
import time
from pathlib import Path

from cereal import car, log, messaging
from openpilot.common.params import Params
from openpilot.system.hardware import HARDWARE
from openpilot.system.manager.process_config import managed_processes


LEAN_PROCS = [
  "webcamerad",
  "modeld",
  "calibrationd",
]

FULL_UI_PROCS = [
  *LEAN_PROCS,
  "ui",
  "soundd",
  "plannerd",
]


def pin_process_to_cores(name: str, pid: int) -> None:
  cores = os.environ.get("RKNN_MODEL_TASKSET_CORES", "")
  if not cores or name != "modeld":
    return
  try:
    ret = subprocess.run(
      ["taskset", "-pc", cores, str(pid)],
      stdout=subprocess.PIPE,
      stderr=subprocess.STDOUT,
      text=True,
      check=False,
    )
    print(f"taskset {name} pid={pid} cores={cores} rc={ret.returncode}: {ret.stdout.strip()}", flush=True)
  except FileNotFoundError:
    print(f"taskset missing; could not pin {name} pid={pid}", flush=True)


def put_demo_params() -> car.CarParams:
  cp = car.CarParams.new_message()
  cp.notCar = os.environ.get("RK3588_DASHCAM_NOTCAR", "0") == "1"
  cp.wheelbase = 2.7
  cp.steerRatio = 14.8
  cp.openpilotLongitudinalControl = True
  cp_bytes = cp.to_bytes()

  params = Params()
  for key in ("CarParams", "CarParamsCache", "CarParamsPersistent"):
    params.put(key, cp_bytes)
  params.put_bool("ControlsReady", True)
  params.put_bool("IsDriverViewEnabled", True)
  params.put_bool("IsOnroad", True)
  params.put_bool("IsOffroad", False)
  return cp


def main() -> int:
  prefix = os.environ.get("OPENPILOT_PREFIX", "")
  if prefix:
    Path("/dev/shm", prefix).mkdir(parents=True, exist_ok=True)

  cp = put_demo_params()
  running = True
  if os.environ.get("RK3588_LIVE_PROCS"):
    procs = [p.strip() for p in os.environ["RK3588_LIVE_PROCS"].split(",") if p.strip()]
  elif os.environ.get("RK3588_LIVE_INCLUDE_UI") == "1":
    procs = FULL_UI_PROCS
  elif os.environ.get("RK3588_LIVE_INCLUDE_QT_UI") == "1":
    procs = [*LEAN_PROCS, "ui"]
  else:
    procs = LEAN_PROCS

  def request_stop(_signum, _frame):
    nonlocal running
    running = False

  signal.signal(signal.SIGINT, request_stop)
  signal.signal(signal.SIGTERM, request_stop)

  started = []
  try:
    for proc in procs:
      if proc not in managed_processes:
        print(f"skip missing process: {proc}", flush=True)
        continue
      managed_processes[proc].start()
      started.append(proc)
      pid = managed_processes[proc].proc.pid if managed_processes[proc].proc is not None else None
      if pid is not None:
        pin_process_to_cores(proc, pid)
      print(f"started {proc}", flush=True)

    pm = messaging.PubMaster(["controlsState", "deviceState", "pandaStates", "carParams", "selfdriveState", "onroadEvents"])

    controls_state = messaging.new_message("controlsState")
    selfdrive_state = messaging.new_message("selfdriveState")
    selfdrive_state.selfdriveState.enabled = False
    selfdrive_state.selfdriveState.active = False
    selfdrive_state.selfdriveState.state = log.SelfdriveState.OpenpilotState.disabled

    device_state = messaging.new_message("deviceState")
    device_state.deviceState.started = True
    device_state.deviceState.deviceType = HARDWARE.get_device_type()

    panda_states = messaging.new_message("pandaStates", 1)
    panda_states.pandaStates[0].ignitionLine = True
    panda_states.pandaStates[0].pandaType = log.PandaState.PandaType.uno

    car_params = messaging.new_message("carParams")
    car_params.carParams = cp

    last_status = 0.0
    while running:
      now = time.monotonic()
      if now - last_status > 5.0:
        states = []
        for proc in started:
          p = managed_processes[proc]
          states.append(f"{proc}={'alive' if p.proc and p.proc.is_alive() else 'dead'}")
        print(" ".join(states), flush=True)
        last_status = now

      pm.send("controlsState", controls_state)
      pm.send("deviceState", device_state)
      pm.send("pandaStates", panda_states)
      pm.send("carParams", car_params)
      pm.send("selfdriveState", selfdrive_state)
      pm.send("onroadEvents", messaging.new_message("onroadEvents", 0))
      controls_state.clear_write_flag()
      device_state.clear_write_flag()
      panda_states.clear_write_flag()
      car_params.clear_write_flag()
      selfdrive_state.clear_write_flag()
      time.sleep(0.01)
  finally:
    for proc in reversed(started):
      managed_processes[proc].stop()
      print(f"stopped {proc}", flush=True)

  return 0


if __name__ == "__main__":
  raise SystemExit(main())
