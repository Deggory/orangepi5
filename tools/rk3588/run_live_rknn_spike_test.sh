#!/usr/bin/env bash
# Live IMX415 -> RKNN modeld spike test.
# Starts the lean live webcam/RKNN runner, samples modelV2.modelExecutionTime
# through msgq, then reports p50/p95/p99 and over-threshold counts.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

PYTHON_BIN="${PYTHON:-}"
if [[ -z "$PYTHON_BIN" ]]; then
  if [[ -x .venv/bin/python ]]; then
    PYTHON_BIN=".venv/bin/python"
  else
    PYTHON_BIN="python3"
  fi
fi

PREFIX="${OPENPILOT_PREFIX:-rk3588-live-spike}"
SAMPLES="${RK3588_SPIKE_SAMPLES:-2800}"
COLLECT_TIMEOUT="${RK3588_SPIKE_COLLECT_TIMEOUT:-360}"
WARMUP="${RK3588_SPIKE_WARMUP:-25}"
RUN_TIMEOUT="${RK3588_SPIKE_RUN_TIMEOUT:-420}"
LOG_FILE="${RK3588_SPIKE_LOG:-/tmp/rk3588_live_spike.log}"

export OPENPILOT_PREFIX="$PREFIX"
export PYTHONPATH="${PYTHONPATH:-$ROOT}"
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
export USE_WEBCAM="${USE_WEBCAM:-1}"
export ROAD_CAM="${ROAD_CAM:-11}"
export NO_DM="${NO_DM:-1}"
export IMX415_CAMERA_BACKEND="${IMX415_CAMERA_BACKEND:-v4l2_nv12}"
export IMX415_CAMERA_FPS="${IMX415_CAMERA_FPS:-30}"
export OPENPILOT_MODELD_BACKEND="${OPENPILOT_MODELD_BACKEND:-rknn}"
export MODELD_VISION_RKNN_PATH="${MODELD_VISION_RKNN_PATH:-driving_vision_rk3588.rknn}"
export MODELD_POLICY_RKNN_PATH="${MODELD_POLICY_RKNN_PATH:-driving_policy_rk3588.rknn}"
export RKNN_PREPROCESS_BACKEND="${RKNN_PREPROCESS_BACKEND:-cpp_remap}"
export RKNN_DUPLICATE_CURRENT_FRAME="${RKNN_DUPLICATE_CURRENT_FRAME:-0}"
export RKNN_CPP_PACK="${RKNN_CPP_PACK:-1}"
export RKNN_VISION_CORE="${RKNN_VISION_CORE:-NPU_CORE_0_1_2}"
export RKNN_POLICY_CORE="${RKNN_POLICY_CORE:-NPU_CORE_0}"
export RKNN_TIMING_LOG_EVERY="${RKNN_TIMING_LOG_EVERY:-0}"
export RKNN_STAGE_TIMING_LOG_EVERY="${RKNN_STAGE_TIMING_LOG_EVERY:-0}"
export RKNN_DISABLE_GC="${RKNN_DISABLE_GC:-1}"
export RKNN_MODEL_TASKSET_CORES="${RKNN_MODEL_TASKSET_CORES:-4-7}"
export QT_XCB_GL_INTEGRATION="${QT_XCB_GL_INTEGRATION:-xcb_egl}"
export QT_OPENGL="${QT_OPENGL:-es}"
export LOGPRINT="${LOGPRINT:-info}"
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
  if [[ -n "${RUNNER_PID:-}" ]]; then
    kill "$RUNNER_PID" >/dev/null 2>&1 || true
    wait "$RUNNER_PID" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT INT TERM

echo "OPENPILOT_PREFIX=$OPENPILOT_PREFIX"
echo "ROAD_CAM=$ROAD_CAM IMX415_CAMERA_BACKEND=$IMX415_CAMERA_BACKEND IMX415_CAMERA_FPS=$IMX415_CAMERA_FPS"
echo "RKNN_CPP_PACK=$RKNN_CPP_PACK RKNN_VISION_CORE=$RKNN_VISION_CORE RKNN_POLICY_CORE=$RKNN_POLICY_CORE"
echo "RKNN_TIMING_LOG_EVERY=$RKNN_TIMING_LOG_EVERY RKNN_STAGE_TIMING_LOG_EVERY=$RKNN_STAGE_TIMING_LOG_EVERY"
echo "RKNN_DISABLE_GC=$RKNN_DISABLE_GC RKNN_MODEL_TASKSET_CORES=$RKNN_MODEL_TASKSET_CORES RK3588_LOCK_PERFORMANCE=$RK3588_LOCK_PERFORMANCE"
echo "log=$LOG_FILE"

apply_performance_policy
timeout "$RUN_TIMEOUT" "$PYTHON_BIN" tools/rk3588/run_live_webcam_rknn.py >"$LOG_FILE" 2>&1 &
RUNNER_PID=$!

echo "warming up for ${WARMUP}s..."
sleep "$WARMUP"

echo "collecting modelV2 timing samples=$SAMPLES timeout=${COLLECT_TIMEOUT}s..."
"$PYTHON_BIN" tools/rk3588/collect_modelv2_stats.py \
  --prefix "$PREFIX" \
  --samples "$SAMPLES" \
  --timeout "$COLLECT_TIMEOUT"

echo "runner log tail:"
tail -80 "$LOG_FILE" || true
