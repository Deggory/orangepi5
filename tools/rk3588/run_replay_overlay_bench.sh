#!/usr/bin/env bash
# Bench launcher for checking replayed road frames plus model/radar overlays.
# Use `qt` to exercise the real AnnotatedCameraWidget/ModelRenderer path, or
# `python` for the quicker tools/replay/ui.py OpenCV visualization.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
MODE="${1:-qt}"
if [[ $# -gt 0 ]]; then
  shift
fi

if [[ "$MODE" != "qt" && "$MODE" != "python" ]]; then
  echo "usage: $0 [qt|python] [replay args...]"
  echo "example: $0 qt --demo"
  echo "example: $0 qt 'a2a0ccea32023010|2023-07-27--13-01-19' --data_dir /data/routes"
  exit 2
fi

REPLAY_ARGS=("$@")
if [[ ${#REPLAY_ARGS[@]} -eq 0 ]]; then
  REPLAY_ARGS=(--demo)
fi

cd "$ROOT"

if [[ ! -x tools/replay/replay ]]; then
  echo "missing tools/replay/replay"
  echo "build it with: scons -j4 tools/replay/replay"
  exit 1
fi

if [[ "$MODE" == "qt" && ! -x selfdrive/ui/ui ]]; then
  echo "missing selfdrive/ui/ui"
  echo "build it with: scons -j4 selfdrive/ui/ui"
  exit 1
fi

PREFIX="${OPENPILOT_PREFIX:-rk3588-replay-bench}"
export OPENPILOT_PREFIX="$PREFIX"
PYTHON_BIN="${PYTHON:-}"
if [[ -z "$PYTHON_BIN" ]]; then
  if [[ -x .venv/bin/python ]]; then
    PYTHON_BIN=".venv/bin/python"
  else
    PYTHON_BIN="python3"
  fi
fi

# Orange Pi 5 Qt/EGL settings used during the earlier UI bring-up. They are
# harmless on systems that ignore them and useful on RK3588 X11 sessions.
export QT_XCB_GL_INTEGRATION="${QT_XCB_GL_INTEGRATION:-xcb_egl}"
export QT_OPENGL="${QT_OPENGL:-es}"

cleanup() {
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

echo "OPENPILOT_PREFIX=$OPENPILOT_PREFIX"
REPLAY_PREFIX_ARGS=()
if [[ "${RK3588_REPLAY_INJECT_STATE:-0}" == "1" ]]; then
  INJECT_BLOCK="${RK3588_REPLAY_INJECT_BLOCK:-deviceState,pandaStates,selfdriveState,selfdriveStateSP,onroadEvents,onroadEventsSP}"
  REPLAY_PREFIX_ARGS=(--block "$INJECT_BLOCK")
fi

echo "starting replay: tools/replay/replay --prefix $PREFIX ${REPLAY_PREFIX_ARGS[*]} ${REPLAY_ARGS[*]}"
tools/replay/replay --prefix "$PREFIX" "${REPLAY_PREFIX_ARGS[@]}" "${REPLAY_ARGS[@]}" &
REPLAY_PID=$!

if [[ "${RK3588_REPLAY_INJECT_STATE:-0}" == "1" ]]; then
  echo "starting replay state injector"
  "$PYTHON_BIN" tools/rk3588/replay_state_injector.py ${RK3588_REPLAY_INJECTOR_ARGS:-} &
  INJECTOR_PID=$!
fi

sleep "${REPLAY_START_DELAY:-5}"

if [[ "$MODE" == "qt" ]]; then
  echo "starting Qt UI: selfdrive/ui/ui"
  selfdrive/ui/ui
else
  echo "starting Python replay UI: tools/replay/ui.py"
  "$PYTHON_BIN" tools/replay/ui.py
fi
