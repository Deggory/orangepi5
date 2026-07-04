#!/usr/bin/env bash
# Bench launcher for replay camera frames -> local RKNN modeld -> fresh modelV2 -> Qt UI.
# This blocks recorded model messages from the route so the overlay must come from
# the modeld instance started by this script.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

REPLAY_ARGS=("$@")
if [[ ${#REPLAY_ARGS[@]} -eq 0 ]]; then
  REPLAY_ARGS=(--demo --start 60)
fi

if [[ ! -x tools/replay/replay ]]; then
  echo "missing tools/replay/replay"
  echo "build it with: scons -j4 tools/replay/replay"
  exit 1
fi

if [[ ! -x selfdrive/ui/ui ]]; then
  echo "missing selfdrive/ui/ui"
  echo "build it with: scons -j4 selfdrive/ui/ui"
  exit 1
fi

PYTHON_BIN="${PYTHON:-}"
if [[ -z "$PYTHON_BIN" ]]; then
  if [[ -x .venv/bin/python ]]; then
    PYTHON_BIN=".venv/bin/python"
  else
    PYTHON_BIN="python3"
  fi
fi

PREFIX="${OPENPILOT_PREFIX:-rk3588-replay-rknn-bench}"
export OPENPILOT_PREFIX="$PREFIX"
export PYTHONPATH="${PYTHONPATH:-$ROOT}"
export OPENPILOT_MODELD_BACKEND="${OPENPILOT_MODELD_BACKEND:-rknn}"
export MODELD_VISION_RKNN_PATH="${MODELD_VISION_RKNN_PATH:-driving_vision_rk3588.rknn}"
export MODELD_POLICY_RKNN_PATH="${MODELD_POLICY_RKNN_PATH:-driving_policy_rk3588.rknn}"
export RKNN_PREPROCESS_BACKEND="${RKNN_PREPROCESS_BACKEND:-cpp_remap}"
export RKNN_DUPLICATE_CURRENT_FRAME="${RKNN_DUPLICATE_CURRENT_FRAME:-0}"
export RKNN_TIMING_LOG_EVERY="${RKNN_TIMING_LOG_EVERY:-1}"
export RKNN_CPP_PACK="${RKNN_CPP_PACK:-1}"
export RKNN_VISION_CORE="${RKNN_VISION_CORE:-NPU_CORE_0_1_2}"
export RKNN_POLICY_CORE="${RKNN_POLICY_CORE:-NPU_CORE_0}"
export RKNN_DISABLE_GC="${RKNN_DISABLE_GC:-1}"
export TERM="${TERM:-xterm}"
export LOGPRINT="info"
export DISPLAY="${DISPLAY:-:0}"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/1000}"
if [[ -z "${XAUTHORITY:-}" ]]; then
  for auth_file in "$HOME/.Xauthority" "$XDG_RUNTIME_DIR/gdm/Xauthority"; do
    if [[ -r "$auth_file" ]]; then
      export XAUTHORITY="$auth_file"
      break
    fi
  done
fi
export QT_XCB_GL_INTEGRATION="${QT_XCB_GL_INTEGRATION:-xcb_egl}"
export QT_OPENGL="${QT_OPENGL:-es}"
RKNN_MODEL_TASKSET_CORES="${RKNN_MODEL_TASKSET_CORES:-4-7}"
RK3588_LOCK_PERFORMANCE="${RK3588_LOCK_PERFORMANCE:-1}"

apply_performance_policy() {
  if [[ "$RK3588_LOCK_PERFORMANCE" == "0" ]]; then
    return
  fi
  if [[ ! -x system/hardware/rk3588/rk3588_performance.sh ]]; then
    echo "missing system/hardware/rk3588/rk3588_performance.sh; skipping performance lock"
    return
  fi
  if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    system/hardware/rk3588/rk3588_performance.sh --apply --report || true
  elif command -v sudo >/dev/null 2>&1 && sudo -n true >/dev/null 2>&1; then
    sudo -n system/hardware/rk3588/rk3588_performance.sh --apply --report || true
  else
    echo "performance lock skipped: need root or passwordless sudo; run system/hardware/rk3588/rk3588_performance.sh --apply --report"
  fi
}

cleanup() {
  if [[ -n "${UI_PID:-}" ]]; then
    kill "$UI_PID" >/dev/null 2>&1 || true
    wait "$UI_PID" >/dev/null 2>&1 || true
  fi
  if [[ -n "${MODELD_PID:-}" ]]; then
    kill "$MODELD_PID" >/dev/null 2>&1 || true
    wait "$MODELD_PID" >/dev/null 2>&1 || true
  fi
  if [[ -n "${INJECTOR_PID:-}" ]]; then
    kill "$INJECTOR_PID" >/dev/null 2>&1 || true
    wait "$INJECTOR_PID" >/dev/null 2>&1 || true
  fi
  if [[ -n "${REPLAY_PID:-}" ]]; then
    kill "$REPLAY_PID" >/dev/null 2>&1 || true
    wait "$REPLAY_PID" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT INT TERM

MODEL_BLOCK="${RK3588_REPLAY_MODEL_BLOCK:-modelV2,drivingModelData,cameraOdometry}"
STATE_BLOCK="${RK3588_REPLAY_STATE_BLOCK:-pandaStates,selfdriveState,selfdriveStateSP,onroadEvents,onroadEventsSP}"
BLOCK_SERVICES="$MODEL_BLOCK"

INJECTOR_ARGS=("--no-device-state")
if [[ "${RK3588_REPLAY_INJECT_STATE:-1}" == "1" ]]; then
  BLOCK_SERVICES="$BLOCK_SERVICES,$STATE_BLOCK"
  if [[ "${RK3588_REPLAY_INJECT_DEVICE_STATE:-0}" == "1" ]]; then
    BLOCK_SERVICES="$BLOCK_SERVICES,deviceState,carState,controlsState"
    INJECTOR_ARGS=("--vehicle-state")
  fi
  if [[ "${RK3588_REPLAY_INJECT_CALIBRATION:-0}" == "1" ]]; then
    BLOCK_SERVICES="$BLOCK_SERVICES,liveCalibration"
    INJECTOR_ARGS+=("--calibrated")
  fi
fi

echo "OPENPILOT_PREFIX=$OPENPILOT_PREFIX"
echo "OPENPILOT_MODELD_BACKEND=$OPENPILOT_MODELD_BACKEND"
echo "MODELD_VISION_RKNN_PATH=$MODELD_VISION_RKNN_PATH"
echo "MODELD_POLICY_RKNN_PATH=$MODELD_POLICY_RKNN_PATH"
echo "RKNN_PREPROCESS_BACKEND=$RKNN_PREPROCESS_BACKEND"
echo "RKNN_DUPLICATE_CURRENT_FRAME=$RKNN_DUPLICATE_CURRENT_FRAME"
echo "RKNN_CPP_PACK=$RKNN_CPP_PACK RKNN_VISION_CORE=$RKNN_VISION_CORE RKNN_POLICY_CORE=$RKNN_POLICY_CORE"
echo "RKNN_DISABLE_GC=$RKNN_DISABLE_GC RKNN_MODEL_TASKSET_CORES=${RKNN_MODEL_TASKSET_CORES:-none} RK3588_LOCK_PERFORMANCE=$RK3588_LOCK_PERFORMANCE"
echo "blocking replay services: $BLOCK_SERVICES"
apply_performance_policy
echo "starting replay: tools/replay/replay --prefix $PREFIX --block $BLOCK_SERVICES ${REPLAY_ARGS[*]}"
tools/replay/replay --prefix "$PREFIX" --block "$BLOCK_SERVICES" "${REPLAY_ARGS[@]}" &
REPLAY_PID=$!

if [[ "${RK3588_REPLAY_INJECT_STATE:-1}" == "1" ]]; then
  echo "starting replay state injector: ${INJECTOR_ARGS[*]} ${RK3588_REPLAY_INJECTOR_ARGS:-}"
  "$PYTHON_BIN" tools/rk3588/replay_state_injector.py "${INJECTOR_ARGS[@]}" ${RK3588_REPLAY_INJECTOR_ARGS:-} &
  INJECTOR_PID=$!
fi

sleep "${REPLAY_MODELD_START_DELAY:-3}"

MODELD_CMD=("$PYTHON_BIN" selfdrive/modeld/modeld.py --demo)
if [[ -n "$RKNN_MODEL_TASKSET_CORES" ]] && command -v taskset >/dev/null 2>&1; then
  MODELD_CMD=(taskset -c "$RKNN_MODEL_TASKSET_CORES" "${MODELD_CMD[@]}")
fi
echo "starting RKNN modeld: ${MODELD_CMD[*]}"
"${MODELD_CMD[@]}" &
MODELD_PID=$!

sleep "${REPLAY_UI_START_DELAY:-8}"

if [[ "${RK3588_REPLAY_SKIP_UI:-0}" == "1" ]]; then
  echo "RK3588_REPLAY_SKIP_UI=1; waiting on RKNN modeld without starting Qt UI"
  wait "$MODELD_PID"
  exit $?
fi

echo "starting Qt UI: selfdrive/ui/ui"
selfdrive/ui/ui &
UI_PID=$!

wait "$UI_PID"
