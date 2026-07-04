# Orange Pi 5 Fresh Install Runbook

Purpose: install this sunnypilot RK3588/IMX415/RKNN port on a new Orange Pi 5
class board and prove the camera, NPU, and UI in the right order.

Use this after `AI/PORTING_GUIDE.md`. This is an install checklist, not a road
approval checklist.

## Hardware Assumptions

```text
Board:      Orange Pi 5 / RK3588 or RK3588S
OS:         Ubuntu 24.04 aarch64, Rockchip kernel
Camera:     Sony IMX415 through RKISP
Road node:  /dev/video11
Display:    HDMI 800x480 or similar
Storage:    good SSD/eMMC strongly preferred
```

Do not use weak or suspicious storage. During bring-up, a bad install can look
like a UI/model bug because the board starts returning `Input/output error` or
remounts the filesystem read-only under camera/NPU load.

## Required Project Files

The new board must have the full repo plus these required artifacts:

```text
selfdrive/modeld/models/driving_vision_rk3588.rknn
selfdrive/modeld/models/driving_policy_rk3588.rknn
selfdrive/modeld/models/driving_vision_metadata.pkl
selfdrive/modeld/models/driving_policy_metadata.pkl
tools/rk3588/setup_orangepi_env.sh
tools/rk3588/preflight_orangepi.sh
tools/rk3588/start_orangepi_sunnypilot.sh
tools/rk3588/run_live_rknn_spike_test.sh
tools/rk3588/run_live_webcam_rknn.py
system/hardware/rk3588/rk3588_performance.sh
system/hardware/rk3588/install_performance_service.sh
```

Useful generated/build outputs that preflight checks:

```text
msgq/ipc_pyx.so
msgq/visionipc/visionipc_pyx.so
opendbc/can/parser_pyx.so
selfdrive/modeld/models/commonmodel_pyx.so
selfdrive/ui/ui
```

If these are missing, rebuild them on the board before full runtime tests.

## 1. Base OS Packages

On the Orange Pi:

```bash
sudo apt-get update
sudo apt-get install -y git git-lfs curl sudo python3-venv
cd /home/d/sunnypilot-pc
tools/install_ubuntu_dependencies.sh
```

Useful extra bring-up tools:

```bash
sudo apt-get install -y v4l-utils media-ctl x11-apps x11-xserver-utils netpbm imagemagick
```

If some packages are unavailable, continue with the core install first. The
required runtime pieces are Python, SCons/build tools, Cap'n Proto, Qt5, EGL/GLES,
V4L2 tools, and camera/NPU kernel support.

## 2. Python Environment

From the repo root:

```bash
tools/install_python_dependencies.sh
source .venv/bin/activate
python -c "import cereal, numpy, capnp; print('python deps ok')"
```

Install RKNNLite2 for aarch64 into `.venv`. It is not stored in this repo:

```bash
source .venv/bin/activate
python -m pip install /path/to/rknn_toolkit_lite2-*-cp312-*-linux_aarch64.whl
python - <<'PY'
from rknnlite.api import RKNNLite
print("rknnlite ok", RKNNLite)
PY
```

Known validated family:

```text
RKNNLite2/runtime: 2.3.2
RKNN driver seen: 0.9.7
```

Use a wheel matching the board Python version. This repo uses Python `<3.13`;
Ubuntu 24.04 normally uses Python 3.12.

## 3. Build Native Pieces

Build the minimum native extensions and UI:

```bash
source .venv/bin/activate
scons -j4 \
  msgq/ipc_pyx.so \
  msgq/visionipc/visionipc_pyx.so \
  opendbc/can/parser_pyx.so \
  selfdrive/modeld/models/commonmodel_pyx.so \
  selfdrive/ui/ui
```

If `qmake` is missing, install Qt packages again:

```bash
sudo apt-get install -y qtbase5-dev qtchooser qt5-qmake qtbase5-dev-tools \
  libqt5charts5-dev libqt5svg5-dev libqt5x11extras5-dev libqt5opengl5-dev
```

## 4. Install RK3588 Performance Policy

Locking CPU/DMC/GPU/NPU clocks reduces random latency spikes:

```bash
sudo system/hardware/rk3588/install_performance_service.sh
system/hardware/rk3588/rk3588_performance.sh --report
```

Expected target values when available:

```text
A55: 1800000
A76: 2208000
DMC: 2112000000
GPU: 1000000000
NPU: 1000000000
```

## 5. Generate Orange Pi Environment

```bash
tools/rk3588/setup_orangepi_env.sh
cp .env.orangepi.local.example .env.orangepi.local
```

Default important values:

```text
USE_WEBCAM=1
ROAD_CAM=11
NO_DM=1
IMX415_CAMERA_BACKEND=v4l2_nv12
OPENPILOT_MODELD_BACKEND=rknn
MODELD_VISION_RKNN_PATH=driving_vision_rk3588.rknn
MODELD_POLICY_RKNN_PATH=driving_policy_rk3588.rknn
RKNN_PREPROCESS_BACKEND=cpp_remap
RKNN_CPP_PACK=1
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
RKNN_DISABLE_GC=1
RKNN_MODEL_TASKSET_CORES=4-7
RK3588_LOCK_PERFORMANCE=1
```

## 6. Camera And NPU Preflight

Run preflight before starting UI:

```bash
set -a
. ./.env.orangepi
[ -f ./.env.orangepi.local ] && . ./.env.orangepi.local
set +a

tools/rk3588/preflight_orangepi.sh --timeout 20 --mode strict
```

Must pass:

```text
/dev/video11 exists
one CameraV4L2NV12 frame captures at 1280x720 / 1382400 bytes
rknnlite import works
RKNN model files exist
RKNN metadata files exist
UI binary exists
```

Warnings about optional compiled pieces are okay only for narrow camera/model
tests. Full runtime needs the compiled pieces fixed.

## 7. Lean Live Timing Test

This proves live IMX415 -> RKNN `modeld` timing without UI/planner load:

```bash
tools/rk3588/run_live_rknn_spike_test.sh
```

Current good reference:

```text
modelExecutionTime p50 about 45 ms
p95 about 50 ms
p99 about 51 ms
over60/over70 0
```

## 8. Live UI Bench Test

For a stationary bench, real calibration will not complete. Real comma-style
calibration needs driving motion: speed over about 15 mph, straight motion, low
yaw rate, and enough valid cameraOdometry blocks.

For a bench UI proof, seed cached calibration and use fake Panda ignition:

```bash
export PYTHONPATH=$PWD
export OPENPILOT_PREFIX=rk3588-live-ui-test
source .venv/bin/activate

python - <<'PY'
from cereal import messaging, log
from openpilot.common.params import Params
msg = messaging.new_message("liveCalibration")
msg.valid = True
lc = msg.liveCalibration
lc.validBlocks = 5
lc.calStatus = log.LiveCalibrationData.Status.calibrated
lc.calPerc = 100
lc.rpyCalib = [0.0, 0.0, 0.0]
lc.rpyCalibSpread = [0.0, 0.0, 0.0]
lc.wideFromDeviceEuler = [0.0, 0.0, 0.0]
lc.height = [1.22]
Params().put("CalibrationParams", msg.to_bytes())
print("seeded bench CalibrationParams")
PY

export USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1
export IMX415_CAMERA_BACKEND=v4l2_nv12 IMX415_CAMERA_FPS=30
export OPENPILOT_MODELD_BACKEND=rknn
export RKNN_PREPROCESS_BACKEND=cpp_remap RKNN_CPP_PACK=1
export RKNN_VISION_CORE=NPU_CORE_0_1_2 RKNN_POLICY_CORE=NPU_CORE_0
export RKNN_DISABLE_GC=1 RKNN_MODEL_TASKSET_CORES=4-7
export RK3588_LIVE_INCLUDE_QT_UI=1
export RK3588_DASHCAM_NOTCAR=0
export DISPLAY=:0
export XAUTHORITY=/run/user/1000/gdm/Xauthority

.venv/bin/python tools/rk3588/run_live_webcam_rknn.py
```

Expected message state:

```text
roadCameraState alive
modelV2 alive
liveCalibration calibrated 100
deviceState.started True
pandaStates[0].ignitionLine True
carParams.notCar False
```

If HDMI shows Ubuntu login instead of UI, do not keep manually killing GDM during
normal install. Create a managed display service later. For bench testing, login
to the desktop first or run a dedicated X session intentionally.

## 9. Full Runtime Start

Only after preflight and lean timing pass:

```bash
tools/rk3588/start_orangepi_sunnypilot.sh
```

This loads `.env.orangepi`, runs preflight, creates local data folders, activates
`.venv` if present, and starts `launch_chffrplus.sh`.

## 10. Production Gaps

Do not call a new board production-ready until these pass:

```text
full manager/UI/Panda/CAN live p99
real road calibration, not cached bench calibration
Panda safety mode and sendcan validation
thermal soak with camera + NPU + UI
storage soak with no read-only remounts or I/O errors
boot-to-UI service with clean restart/fallback
logging/crash/watchdog health
```

## Quick Failure Map

```text
rknnlite import fails:
  install the correct RKNNLite2 aarch64 wheel inside .venv

/dev/video11 missing:
  check IMX415 device tree/kernel/media graph before software debugging

frame size not 1382400:
  driver did not accept 1280x720 one-plane tight NV12

Qt build fails qmake missing:
  install Qt5 dev packages

UI shows Ubuntu login:
  the app is not owning the active HDMI session

filesystem becomes read-only or binaries show Input/output error:
  fix storage before continuing
```
