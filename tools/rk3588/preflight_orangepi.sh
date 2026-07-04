#!/usr/bin/env bash
set -euo pipefail

# Orange Pi 5 / RK3588 startup preflight for the IMX415 + RKNN path.
# This catches common "hardware is not ready yet" failures before manager starts.

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." >/dev/null && pwd)"
TIMEOUT=20
MODE="strict"

usage() {
  cat <<'EOF'
Usage:
  preflight_orangepi.sh [--timeout SECONDS] [--mode strict|warn]

Checks:
  - /dev/video${ROAD_CAM} appears
  - one CameraV4L2NV12 frame can be captured
  - rknnlite imports when RKNN is selected
  - NPU device/sysfs hints exist when RKNN is selected
  - RKNN model and metadata files exist
  - key compiled extensions exist
  - RK3588 performance report is printed when available

Environment:
  ROAD_CAM=11
  OPENPILOT_MODELD_BACKEND=rknn
  USE_RKNN=1
  ORANGEPI_PREFLIGHT_MODE=strict|warn
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --timeout)
      TIMEOUT="$2"
      shift 2
      ;;
    --mode)
      MODE="$2"
      shift 2
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      echo "unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ "$MODE" != "strict" && "$MODE" != "warn" ]]; then
  echo "FAIL: unsupported preflight mode: $MODE" >&2
  exit 2
fi

FAILURES=0
WARNINGS=0

log() {
  printf '%s\n' "$*"
}

pass() {
  log "PASS: $*"
}

warn() {
  WARNINGS=$((WARNINGS + 1))
  log "WARN: $*"
}

fail() {
  FAILURES=$((FAILURES + 1))
  log "FAIL: $*"
}

critical() {
  if [[ "$MODE" == "warn" ]]; then
    warn "$*"
  else
    fail "$*"
  fi
}

wait_for_path() {
  local path="$1"
  local label="$2"
  local deadline=$((SECONDS + TIMEOUT))
  while [[ $SECONDS -le $deadline ]]; do
    if [[ -e "$path" ]]; then
      pass "$label ready: $path"
      return 0
    fi
    sleep 1
  done
  critical "$label not ready after ${TIMEOUT}s: $path"
  return 1
}

python_bin() {
  if [[ -x "$ROOT/.venv/bin/python" ]]; then
    printf '%s\n' "$ROOT/.venv/bin/python"
  else
    command -v python3
  fi
}

check_file() {
  local path="$1"
  local label="$2"
  if [[ -e "$path" ]]; then
    pass "$label exists: $path"
  else
    critical "$label missing: $path"
  fi
}

model_file_path() {
  local value="$1"
  local default_name="$2"
  if [[ -z "$value" ]]; then
    value="$default_name"
  fi
  if [[ "$value" = /* ]]; then
    printf '%s\n' "$value"
  else
    printf '%s/selfdrive/modeld/models/%s\n' "$ROOT" "$value"
  fi
}

check_optional_file() {
  local path="$1"
  local label="$2"
  if [[ -e "$path" ]]; then
    pass "$label exists: $path"
  else
    warn "$label missing: $path"
  fi
}

rk_backend="${OPENPILOT_MODELD_BACKEND:-${MODELD_BACKEND:-}}"
use_rknn=0
if [[ "$rk_backend" == "rknn" || "${USE_RKNN:-0}" == "1" ]]; then
  use_rknn=1
fi

road_cam="${ROAD_CAM:-11}"
if [[ "$road_cam" == /dev/video* ]]; then
  road_dev="$road_cam"
else
  road_dev="/dev/video${road_cam}"
fi

log "Orange Pi preflight: mode=$MODE timeout=${TIMEOUT}s road=$road_dev rknn=$use_rknn"

if [[ -x "$ROOT/system/hardware/rk3588/rk3588_performance.sh" ]]; then
  log "== RK3588 performance report =="
  "$ROOT/system/hardware/rk3588/rk3588_performance.sh" --report || warn "performance report failed"
else
  warn "RK3588 performance helper missing or not executable"
fi

if command -v systemctl >/dev/null 2>&1; then
  if systemctl is-active --quiet sunnypilot-rk3588-performance.service 2>/dev/null; then
    pass "sunnypilot-rk3588-performance.service active"
  else
    warn "sunnypilot-rk3588-performance.service is not active or not installed"
  fi
fi

wait_for_path "$road_dev" "road camera" || true

py="$(python_bin)"
if [[ -n "${PYTHONPATH:-}" ]]; then
  export PYTHONPATH="$ROOT:$PYTHONPATH"
else
  export PYTHONPATH="$ROOT"
fi

if [[ -e "$road_dev" ]]; then
  if "$py" - "$road_dev" <<'PY'
import os
import sys
from itertools import islice

from msgq.visionipc import VisionStreamType
from openpilot.tools.webcam.imx415_camera import CameraV4L2NV12, expected_nv12_size

cam = None
try:
  os.environ.setdefault("IMX415_CAMERA_BACKEND", "v4l2_nv12")
  cam = CameraV4L2NV12("roadCameraState", VisionStreamType.VISION_STREAM_ROAD, sys.argv[1])
  frame = next(islice(cam.read_frames(), 1))
  expected = expected_nv12_size(cam.W, cam.H)
  if len(frame) != expected:
    raise RuntimeError(f"bad frame size {len(frame)} expected {expected}")
  print(f"captured one IMX415 NV12 frame: {cam.W}x{cam.H} bytes={len(frame)}")
finally:
  if cam is not None:
    cam.close()
PY
  then
    pass "CameraV4L2NV12 one-frame capture"
  else
    critical "CameraV4L2NV12 one-frame capture failed"
  fi
fi

if [[ "$use_rknn" -eq 1 ]]; then
  if "$py" - <<'PY'
from rknnlite.api import RKNNLite
print(f"rknnlite import ok: {RKNNLite.__name__}")
PY
  then
    pass "rknnlite import"
  else
    critical "rknnlite import failed"
  fi

  if compgen -G "/dev/rknpu*" >/dev/null || compgen -G "/sys/class/devfreq/*npu*" >/dev/null || compgen -G "/dev/dri/renderD*" >/dev/null; then
    pass "NPU/device hints present"
  else
    critical "no NPU/device hint found under /dev/rknpu*, /sys/class/devfreq/*npu*, or /dev/dri/renderD*"
  fi

  vision_rknn_path="$(model_file_path "${MODELD_VISION_RKNN_PATH:-}" "driving_vision_rk3588.rknn")"
  policy_rknn_path="$(model_file_path "${MODELD_POLICY_RKNN_PATH:-}" "driving_policy_rk3588.rknn")"
  check_file "$vision_rknn_path" "vision RKNN"
  check_file "$policy_rknn_path" "policy RKNN"
  check_file "$ROOT/selfdrive/modeld/models/driving_vision_metadata.pkl" "vision RKNN metadata"
  check_file "$ROOT/selfdrive/modeld/models/driving_policy_metadata.pkl" "policy RKNN metadata"
fi

check_optional_file "$ROOT/msgq/ipc_pyx.so" "msgq ipc extension"
check_optional_file "$ROOT/msgq/visionipc/visionipc_pyx.so" "visionipc extension"
check_optional_file "$ROOT/opendbc/can/parser_pyx.so" "opendbc CAN parser extension"
check_optional_file "$ROOT/selfdrive/modeld/models/commonmodel_pyx.so" "modeld commonmodel extension"
check_optional_file "$ROOT/selfdrive/ui/ui" "Qt UI binary"

if [[ "$FAILURES" -gt 0 ]]; then
  log "Orange Pi preflight result: FAIL failures=$FAILURES warnings=$WARNINGS"
  exit 1
fi

log "Orange Pi preflight result: PASS warnings=$WARNINGS"
