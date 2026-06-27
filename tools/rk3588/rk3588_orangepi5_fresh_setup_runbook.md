# RK3588 Orange Pi 5 Fresh Setup Runbook

This runbook describes how to remove an existing runtime checkout on the Orange Pi 5, clone the RK3588 branch from GitHub, install the runtime environment, build, and run the live webcam RKNN smoke test.

The commands below were validated on:

- Board: Orange Pi 5 / RK3588
- OS: Armbian Ubuntu 24.04, Linux 6.1 vendor kernel
- User: `orangepi`
- Repository: `https://github.com/cwal1220/openpilot_rk3588.git`
- Branch: `codex/rk3588-orangepi5-port`
- Validated commit: `f782858de`

## 1. Stop Old Runtime

Run this from your local machine.

```bash
ssh orangepi@192.168.219.109
```

On the board:

```bash
cd /home/orangepi

# Stop any manually-started RK3588 smoke process if it is still running.
pkill -TERM -f 'tools/rk3588/run_live_webcam_rknn.py' || true
sleep 1

# Check that no runner-owned processes remain.
ps -eo pid=,ppid=,comm=,args= | awk '
  /tools\.webcam\.camerad|selfdrive\.ui\.ui|selfdrive\.modeld\.modeld|selfdrive\.ui\.soundd|selfdrive\.locationd\.calibrationd|selfdrive\.controls\.plannerd/ &&
  $0 !~ /awk/ {print}
'
```

## 2. Replace The Checkout

If you want a rollback point, move the old checkout first. Delete it after the new clone is validated.

```bash
cd /home/orangepi

if [ -d openpilot ]; then
  mv openpilot "openpilot.backup_$(date +%Y%m%d_%H%M%S)"
fi

GIT_LFS_SKIP_SMUDGE=1 git clone \
  -b codex/rk3588-orangepi5-port \
  https://github.com/cwal1220/openpilot_rk3588.git \
  openpilot

cd /home/orangepi/openpilot
git rev-parse --short HEAD
git status --short --branch
```

Expected branch:

```text
## codex/rk3588-orangepi5-port...origin/codex/rk3588-orangepi5-port
```

## 3. Download LFS Assets

The repository keeps the upstream openpilot assets on the `.lfsconfig` endpoint, while RK3588 model artifacts are uploaded to the GitHub repo LFS endpoint. Pull them in two steps.

```bash
cd /home/orangepi/openpilot

# Pull normal openpilot LFS assets from the upstream LFS endpoint.
GIT_LFS_SKIP_SMUDGE=1 git lfs pull \
  --exclude='selfdrive/modeld/models/*rk3588*'

# Pull RK3588 ONNX/RKNN model artifacts from this GitHub repository.
git config lfs.url https://github.com/cwal1220/openpilot_rk3588.git/info/lfs
git config lfs.pushurl https://github.com/cwal1220/openpilot_rk3588.git/info/lfs
git lfs pull \
  --include='selfdrive/modeld/models/*rk3588*' \
  --exclude=''

ls -lh selfdrive/modeld/models/*rk3588*
```

Expected RK3588 files:

```text
selfdrive/modeld/models/driving_policy_rk3588.onnx
selfdrive/modeld/models/driving_policy_rk3588.rknn
selfdrive/modeld/models/driving_vision_rk3588.onnx
selfdrive/modeld/models/driving_vision_rk3588.rknn
```

## 4. Initialize Submodules

```bash
cd /home/orangepi/openpilot
git submodule update --init --recursive
git submodule status --recursive
```

## 5. Create Python Environment

The board already has `uv` at `/home/orangepi/.local/bin/uv` in the validated setup.

```bash
cd /home/orangepi/openpilot
export PATH=/home/orangepi/.local/bin:$PATH

uv sync --frozen --no-dev --extra tools --extra dev
.venv/bin/python --version
```

The `dev` extra is required because `tools/webcam/camera.py` imports `cv2`.

Verify:

```bash
.venv/bin/python - <<'PY'
import cv2
print("cv2 ok", cv2.__version__)
PY
```

## 6. Install RKNN Lite Runtime

`modeld` imports `rknnlite.api.RKNNLite` when `OPENPILOT_MODELD_BACKEND=rknn`.

Validated wheel path:

```text
/home/orangepi/npu-demo/rknn_toolkit_lite2-2.3.2-cp312-cp312-manylinux_2_17_aarch64.manylinux2014_aarch64.whl
```

Install:

```bash
cd /home/orangepi/openpilot
export PATH=/home/orangepi/.local/bin:$PATH

uv pip install --python .venv/bin/python \
  /home/orangepi/npu-demo/rknn_toolkit_lite2-2.3.2-cp312-cp312-manylinux_2_17_aarch64.manylinux2014_aarch64.whl

.venv/bin/python - <<'PY'
from rknnlite.api import RKNNLite
print("rknnlite ok", RKNNLite)
PY
```

If the wheel is missing, install the Rockchip RKNN Toolkit Lite2 `2.3.2` wheel for `cp312` / `aarch64`, and confirm that `/usr/lib/librknnrt.so` exists.

## 7. Apply Tinygrad RK3588 Patch

The parent openpilot commit stores tinygrad submodule edits as a patch file.

```bash
cd /home/orangepi/openpilot/tinygrad_repo
git apply ../tools/rk3588/tinygrad_rk3588.patch
git status --short --branch
```

Expected dirty submodule files:

```text
 M tinygrad/engine/jit.py
 M tinygrad/runtime/ops_cl.py
```

This is expected. The patch enables the RK3588 OpenCL queue replay path used by the compiled tinygrad preprocessing graph.

## 8. Build

```bash
cd /home/orangepi/openpilot
export PATH=/home/orangepi/.local/bin:$PATH
. .venv/bin/activate

env -u DEBUG scons -j2
```

Notes:

- A non-interactive `sudo` warning can appear during graph setup. It is harmless if the build continues.
- Full build success ends with:

```text
scons: done building targets.
```

## 9. Prepare Webcam Warp PKL

The live webcam RKNN path uses an RKNN-oriented NHWC prepare PKL:

```text
selfdrive/modeld/models/driving_warp_1280x720_webcam_nhwc_tinygrad.pkl
```

This file is currently ignored by Git. If you are recreating the known validated board state and have an older backup checkout, copying it is fastest:

```bash
cp /home/orangepi/openpilot.backup_*/selfdrive/modeld/models/driving_warp_1280x720_webcam_nhwc_tinygrad.pkl \
  /home/orangepi/openpilot/selfdrive/modeld/models/
```

If no backup exists, regenerate it after the SCons build has produced model metadata:

```bash
cd /home/orangepi/openpilot

env -u DEBUG \
  PYTHONPATH="$PWD/tinygrad_repo:$PYTHONPATH" \
  DEV=CPU:LLVM THREADS=0 \
  MODELD_WARP_OUTPUT_LAYOUT=nhwc \
  .venv/bin/python selfdrive/modeld/compile_modeld.py \
    --model-size 512x256 \
    --nv12 1280,720,1280,720,360,1382400 \
    --vision-onnx selfdrive/modeld/models/driving_vision.onnx \
    --policy-onnx selfdrive/modeld/models/driving_policy.onnx \
    --output selfdrive/modeld/models/driving_warp_1280x720_webcam_nhwc_tinygrad.pkl \
    --frame-skip 4 \
    --prepare-only \
    --prepare-output-layout nhwc
```

Verify:

```bash
ls -lh selfdrive/modeld/models/driving_warp_1280x720_webcam_nhwc_tinygrad.pkl
git status --short --ignored selfdrive/modeld/models/driving_warp_1280x720_webcam_nhwc_tinygrad.pkl
```

Expected Git status is ignored:

```text
!! selfdrive/modeld/models/driving_warp_1280x720_webcam_nhwc_tinygrad.pkl
```

## 10. Confirm Display And Camera

```bash
ls -l /tmp/.X11-unix
ls /run/user/1000/.mutter-Xwaylandauth.*
v4l2-ctl --list-devices
ls -l /dev/video*
```

Validated values:

- `DISPLAY=:0`
- `XAUTHORITY=/run/user/1000/.mutter-Xwaylandauth.YL0AO3`
- Road camera: `/dev/video0`
- Camera format: `1280x720`, `MJPG`, `20 FPS`

Use the active Xauthority file on your board:

```bash
export XAUTHORITY="$(ls /run/user/1000/.mutter-Xwaylandauth.* | tail -n 1)"
```

## 11. Run Live RKNN Webcam Smoke

This runner starts `webcamerad`, `ui`, `soundd`, `modeld`, `calibrationd`, and `plannerd`, injects demo params/messages, and cleans up on exit.

Before launching from SSH, close the GNOME overview if it is open. Otherwise the UI may be running but only appear as a thumbnail in the desktop overview.

```bash
XAUTHORITY="$(ls /run/user/1000/.mutter-Xwaylandauth.* | tail -n 1)"
DISPLAY=:0 XAUTHORITY="$XAUTHORITY" xdotool key Escape || true
```

The validated visible setup uses the large openpilot UI scaled to fit the 1920x1080 HDMI desktop:

- `BIG=1`
- `SCALE=0.875`
- Resulting Xwayland UI client size: about `1890x946`

```bash
cd /home/orangepi/openpilot
export XAUTHORITY="$(ls /run/user/1000/.mutter-Xwaylandauth.* | tail -n 1)"

timeout 70s env -u DEBUG \
  PATH="$PWD/.venv/bin:/home/orangepi/.local/bin:$PATH" \
  DISPLAY=:0 \
  XAUTHORITY="$XAUTHORITY" \
  XDG_RUNTIME_DIR=/run/user/1000 \
  DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus \
  BIG=1 SCALE=0.875 \
  NOBOARD=1 USE_WEBCAM=1 ROAD_CAM=0 \
  WEBCAM_WIDTH=1280 WEBCAM_HEIGHT=720 WEBCAM_FPS=20 WEBCAM_FOURCC=MJPG WEBCAM_FLIP=none \
  OPENPILOT_MODELD_BACKEND=rknn \
  MODELD_VISION_RKNN_INPUT_LAYOUT=nhwc \
  MODELD_WARP_OUTPUT_LAYOUT=nhwc \
  MODELD_POLICY_BACKEND=auto \
  DISABLE_JIT_ALIAS_COPY=1 \
  .venv/bin/python tools/rk3588/run_live_webcam_rknn.py
```

`timeout` returns `124` when the 70-second smoke window expires. That is expected if the logs show all processes stayed alive until cleanup.

For a long-running manual visual check, start the same command with `setsid -f` and log to `/tmp/openpilot_big_ui.log`:

```bash
cd /home/orangepi/openpilot
export XAUTHORITY="$(ls /run/user/1000/.mutter-Xwaylandauth.* | tail -n 1)"
DISPLAY=:0 XAUTHORITY="$XAUTHORITY" xdotool key Escape || true

setsid -f env -u DEBUG \
  PATH="$PWD/.venv/bin:/home/orangepi/.local/bin:$PATH" \
  DISPLAY=:0 \
  XAUTHORITY="$XAUTHORITY" \
  XDG_RUNTIME_DIR=/run/user/1000 \
  DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus \
  BIG=1 SCALE=0.875 \
  NOBOARD=1 USE_WEBCAM=1 ROAD_CAM=0 \
  WEBCAM_WIDTH=1280 WEBCAM_HEIGHT=720 WEBCAM_FPS=20 WEBCAM_FOURCC=MJPG WEBCAM_FLIP=none \
  OPENPILOT_MODELD_BACKEND=rknn \
  MODELD_VISION_RKNN_INPUT_LAYOUT=nhwc \
  MODELD_WARP_OUTPUT_LAYOUT=nhwc \
  MODELD_POLICY_BACKEND=auto \
  DISABLE_JIT_ALIAS_COPY=1 \
  .venv/bin/python tools/rk3588/run_live_webcam_rknn.py \
  </dev/null >/tmp/openpilot_big_ui.log 2>&1
```

Bring the UI window to the front and capture the HDMI desktop:

```bash
UI_WIN="$(DISPLAY=:0 XAUTHORITY="$XAUTHORITY" xdotool search --name UI | tail -n 1)"
echo "UI_WIN=$UI_WIN"
DISPLAY=:0 XAUTHORITY="$XAUTHORITY" xdotool windowactivate --sync "$UI_WIN" windowraise "$UI_WIN"
DISPLAY=:0 XAUTHORITY="$XAUTHORITY" xdotool getwindowgeometry "$UI_WIN"
DISPLAY=:0 XAUTHORITY="$XAUTHORITY" \
  XDG_RUNTIME_DIR=/run/user/1000 \
  DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus \
  gnome-screenshot -f /tmp/openpilot_big_visible.png
```

The validated geometry was:

```text
Window ...
  Position: 29,118 (screen: 0)
  Geometry: 1890x946
```

Stop the long-running check cleanly:

```bash
pkill -INT -f 'tools/rk3588/run_live_webcam_rknn.py'
```

## 12. Success Criteria

The smoke run is successful when logs contain:

```text
started webcamerad
started ui
started soundd
started modeld
started calibrationd
started plannerd
webcamerad=alive ui=alive soundd=alive modeld=alive calibrationd=alive plannerd=alive
loaded RKNN model driving_vision_rk3588.rknn
loaded RKNN model driving_policy_rk3588.rknn
models loaded in ...s, modeld starting
stopped plannerd
stopped calibrationd
stopped modeld
stopped soundd
stopped ui
stopped webcamerad
```

Process logs are not enough to verify the visible UI. Also confirm that:

- `xdotool search --name UI` finds a window.
- `xdotool getwindowgeometry "$UI_WIN"` reports the large UI geometry, around `1890x946`.
- `/tmp/openpilot_big_visible.png` shows the large openpilot UI with the camera image and perception overlay.

Known benign warnings in the current setup:

- `ALSA ... underrun occurred`
- `soundd stream over/underflow: output underflow`
- `W Query dynamic range failed. Ret code: RKNN_ERR_MODEL_INVALID` for static-shape RKNN models
- `No LTE connection found`
- Occasional `skipping model eval. Dropped ... frames`

## 13. Common Failures

### `ModuleNotFoundError: No module named 'cv2'`

Install the `dev` extra:

```bash
uv sync --frozen --no-dev --extra tools --extra dev
```

### `FileNotFoundError: driving_warp_1280x720_webcam_nhwc_tinygrad.pkl`

Create or copy the ignored webcam warp pkl as described in section 9.

### `ModuleNotFoundError: No module named 'rknnlite'`

Install RKNN Lite2:

```bash
uv pip install --python .venv/bin/python \
  /home/orangepi/npu-demo/rknn_toolkit_lite2-2.3.2-cp312-cp312-manylinux_2_17_aarch64.manylinux2014_aarch64.whl
```

### `Host key verification failed` during LFS upload

This is only relevant when pushing LFS. The repository `.lfsconfig` has an upstream GitLab `pushurl`. For GitHub pushes, override locally:

```bash
git config lfs.url https://github.com/cwal1220/openpilot_rk3588.git/info/lfs
git config lfs.pushurl https://github.com/cwal1220/openpilot_rk3588.git/info/lfs
```

### Runner command kills its own SSH session

Avoid broad `pgrep -f` cleanup patterns that include the current shell command. Prefer the runner cleanup, or inspect with:

```bash
ps -eo pid=,ppid=,comm=,args= | awk '
  /tools\.webcam\.camerad|selfdrive\.ui\.ui|selfdrive\.modeld\.modeld|selfdrive\.ui\.soundd|selfdrive\.locationd\.calibrationd|selfdrive\.controls\.plannerd/ &&
  $0 !~ /awk/ {print}
'
```
