# RK3588 Orange Pi 5 Porting Plan

Owner: Codex team lead
Target: Orange Pi 5, RK3588, Armbian Ubuntu 24.04, Linux 6.1 vendor kernel
Base repository: commaai/openpilot at `ad875632a`

## Objective

Port this openpilot checkout to run on RK3588-based Orange Pi 5 in staged milestones, starting from a conservative PC-mode bring-up and moving toward native RK3588 camera, hardware monitoring, and acceleration support.

The first working target is not a production automotive device. The first target is a reproducible bench bring-up:

- Build succeeds on Orange Pi 5.
- Manager starts in PC-compatible mode.
- USB webcam publishes frames through VisionIPC.
- `modeld`, `ui`, `pandad`, logging, and core manager processes can run without Qualcomm/TICI assumptions.
- Vehicle CAN access uses an external USB panda first.

Native RK3588 camera, RK MPP encoding, IMU/GNSS integration, and RK NPU or GPU acceleration are follow-up milestones after the baseline is stable.

## Current Findings

The codebase currently has two practical hardware modes:

- `PC`: default when `/TICI` does not exist.
- `TICI/larch64`: selected when running on `aarch64` and `/TICI` exists.

Important files and constraints:

- `SConstruct` maps `aarch64 + /TICI` to `larch64`; otherwise Orange Pi 5 is plain `aarch64`.
- `system/camerad` is only built from top-level SCons for `larch64`, and its implementation is Qualcomm/TICI-specific.
- `system/hardware/__init__.py` selects `Tici()` only via `/TICI`; everything else becomes `Pc()`.
- `system/sensord/sensord.py` assumes comma hardware: LSM6DS3 on I2C bus 1, gpiochip 0 line 84, and fixed IRQ paths.
- `system/loggerd` chooses Qualcomm V4L encoder on `__TICI__`, otherwise ffmpeg/VA-style PC encoding.
- `selfdrive/modeld/SConscript` chooses tinygrad CUDA, QCOM, or CPU/LLVM. RK3588 currently falls back to CPU/LLVM despite tinygrad reporting `CL` availability on this board.
- `common/transformations/camera.py` has no Orange Pi 5 or RK camera intrinsics.
- Local checkout currently has empty submodule directories and missing vendored Python dependencies.

## Non-Goals For First Milestone

- Do not emulate `/TICI` on Orange Pi 5.
- Do not enable AGNOS update logic on Armbian.
- Do not start with native MIPI CSI camera capture.
- Do not start with RKNN model conversion.
- Do not change panda safety logic.
- Do not bypass safety assumptions for road use.

## Milestone 0: Repository And Build Baseline

Goal: make the repository buildable on the board.

Tasks:

1. Initialize submodules:
   - `git submodule update --init --recursive`
2. Install or bootstrap the project Python environment with Python 3.12.3.
3. Install project dependencies from `pyproject.toml`.
4. Ensure vendored dependency packages are importable:
   - `bzip2`, `capnproto`, `eigen`, `ffmpeg`, `libjpeg`, `libyuv`, `ncurses`, `zeromq`, `zstd`
5. Clear shell variables that collide with tinygrad:
   - `unset DEBUG`
6. Verify SCons dry-run reaches graph construction:
   - `env -u DEBUG scons --minimal -n`

Acceptance criteria:

- `git submodule status` shows initialized submodules.
- `python3 -c "import numpy; print(numpy.__version__)"` reports a supported version.
- `env -u DEBUG scons --minimal -n` passes dependency import and graph construction.

Risks:

- Dependency install can be slow on ARM64.
- Some comma vendored dependency wheels may need source build or network fetch.
- Armbian system packages may conflict with project-managed Python packages.

## Milestone 1: PC-Mode Runtime On Orange Pi 5

Goal: run openpilot as a PC-like device on RK3588 without Qualcomm/TICI paths.

Tasks:

1. Keep `/TICI` absent and avoid AGNOS launch behavior.
2. Start with webcam mode:
   - `USE_WEBCAM=1 ROAD_CAM=0 system/manager/manager.py`
3. Ensure `system/manager/process_config.py` does not start native `system/camerad` in this mode.
4. Keep `sensord`, `qcomgpsd`, `ubloxd`, `pigeond`, `updated`, and `tombstoned` disabled while in PC baseline mode unless explicitly adapted.
5. Validate manager process lifecycle, params root, log root, and UI startup.

Acceptance criteria:

- `manager.py` starts without trying to run Qualcomm `camerad`.
- `webcamerad` publishes `roadCameraState`.
- `ui` starts and displays the camera stream.
- `pandad` can communicate with a USB panda or can be blocked with `NOBOARD=1` for bench testing.

Risks:

- Current `/dev` visibility depends on runtime environment.
- UI may need DRM/Wayland/X11 configuration on Armbian.
- Webcam frame conversion currently uses OpenCV + PyAV and may be CPU-heavy.

## Milestone 2: RK3588 Hardware Abstraction

Goal: add a real RK3588/Orange Pi 5 hardware identity without pretending to be TICI.

Proposed code areas:

- `system/hardware/rk3588/`
- `system/hardware/__init__.py`
- `system/hardware/hw.h`
- `system/hardware/base.h`
- `cereal/log.capnp`, only if a new `DeviceType` is justified
- `common/transformations/camera.py`

Initial behavior:

- Device type can remain `pc` for model compatibility during early bring-up.
- Add an internal `RK3588` or `ORANGEPI5` boolean for process gating.
- Map thermal zones:
  - `soc-thermal`
  - `bigcore0-thermal`
  - `bigcore1-thermal`
  - `littlecore-thermal`
  - `center-thermal`
  - `gpu-thermal`
  - `npu-thermal`
- Provide safe no-op implementations for modem, internal panda, IR, battery, and AGNOS operations.
- Add CPU governor hooks only after verifying sysfs paths on Armbian.

Acceptance criteria:

- Hardware detection identifies Orange Pi 5 by `/sys/firmware/devicetree/base/model`.
- No TICI-specific sysfs writes run on RK3588.
- `hardwared` publishes thermal data without repeated exceptions.

Risks:

- Adding a new cereal `DeviceType` affects logs and compatibility.
- Some code indexes `DEVICE_CAMERAS` by `deviceState.deviceType`; using a new type too early can break `modeld`.

## Milestone 3: Camera Strategy

Goal: move from USB webcam baseline to lower-latency RK camera capture.

Phase A: USB webcam stabilization

- Make `tools/webcam/camera.py` configurable:
  - width
  - height
  - fps
  - rotation/flip
  - backend preference
- Add RK-friendly defaults for 1280x720 NV12.
- Verify VisionIPC buffer dimensions match model compile configs.

Phase B: Native RK capture investigation

- Inventory available devices:
  - `/sys/class/video4linux`
  - `/sys/class/media*`
  - `/dev/video*`
  - `/dev/media*`
  - libcamera availability
- Decide between:
  - V4L2 direct capture
  - libcamera wrapper
  - GStreamer pipeline
  - custom native `camerad_rk`
- Required output contract:
  - publish NV12 frames into VisionIPC
  - publish `roadCameraState`
  - set frame ID and timestamps consistently
  - provide sensor name compatible with `DEVICE_CAMERAS`

Acceptance criteria:

- Baseline USB path runs at stable 20 FPS.
- Native path design has a concrete API and buffer ownership plan before implementation.

Risks:

- RK vendor camera stack varies by kernel image and device tree overlay.
- Zero-copy may require DRM PRIME, DMA-BUF, RGA, or MPP-specific handling.

## Milestone 4: Model Acceleration

Goal: get acceptable `modeld` latency on RK3588.

Path 1: tinygrad OpenCL

- Current board reports tinygrad devices: `CL`, `CPU`.
- Modify `selfdrive/modeld/SConscript` to optionally prefer `CL` on RK3588.
- Add an environment override such as `OPENPILOT_TINYGRAD_DEV=CL`.
- Benchmark model compile and runtime.

Path 2: CPU/LLVM fallback

- Keep `CPU:LLVM THREADS=0` as the correctness baseline.
- Measure latency before optimizing.

Path 3: RKNN/NPU

- Treat RKNN as a separate project.
- Requires ONNX conversion, input preprocessing parity, output parser parity, and runtime integration.

Acceptance criteria:

- `modeld` can load compiled artifacts and publish `modelV2`.
- Runtime latency is measured under webcam input.
- CL path is accepted only if it improves latency and remains stable.

Risks:

- OpenCL driver quality varies across Panthor/Mali setups.
- RKNN conversion may alter numerics and needs replay validation.

## Milestone 5: RK MPP Video Encoding

Goal: replace software ffmpeg encoding with RK hardware encoding if logging load is too high.

Tasks:

1. Benchmark current ffmpeg encoder on 720p and intended camera resolution.
2. Inspect available MPP devices:
   - `/sys/class/mpp_class/mpp_service`
   - `/sys/class/misc/rga`
3. Design a new encoder implementation if required:
   - `system/loggerd/encoder/rk_mpp_encoder.*`
4. Keep ffmpeg encoder as fallback.

Acceptance criteria:

- Logging does not starve model or UI processes.
- Encoded `qcamera` and full camera files are valid.

Risks:

- MPP API integration can be time-consuming.
- Timestamp and keyframe semantics must match logger expectations.

## Milestone 6: Sensors And Time

Goal: provide usable IMU/GNSS signals on RK3588 hardware.

Tasks:

1. Decide sensor source:
   - external IMU over I2C/SPI/USB
   - Linux IIO
   - existing LSM6DS3 if physically attached
2. Replace hardcoded comma sensor assumptions in `system/sensord/sensord.py`.
3. Add RK sensor configuration path.
4. Decide GNSS source:
   - USB GNSS
   - UART GNSS
   - none for first bench MVP

Acceptance criteria:

- `accelerometer`, `gyroscope`, and `temperatureSensor` publish or are explicitly disabled.
- No repeated sensor exceptions in manager logs.

Risks:

- Calibration and timestamp quality directly affect localization.
- GPIO interrupt mapping is board and overlay specific.

## Milestone 7: Vehicle Integration

Goal: use external USB panda first, then consider internal integration only if a custom carrier board exists.

Tasks:

1. Verify USB panda enumeration and permissions.
2. Keep `has_internal_panda()` false on RK hardware.
3. Validate `pandad` behavior with ignition and CAN traffic on bench.
4. Run car-specific safety tests before any road-connected experiment.

Acceptance criteria:

- `pandaStates` is published.
- `card` can identify or manually use a target car configuration.
- Safety hooks are unchanged.

Risks:

- Vehicle testing is safety-critical and must remain controlled.

## Team Assignments

### Agent A: Build And Dependency Lead

Mission: make the repository buildable on Orange Pi 5 without changing runtime behavior.

Deliverables:

- Exact dependency/bootstrap commands.
- List of missing packages and submodule status.
- First failing build target after dependency setup.
- Minimal patches only if required for ARM64 build graph correctness.

Constraints:

- Do not introduce `/TICI` emulation.
- Do not remove dependency whitelist unless justified.
- Do not touch camera, model, or hardware runtime behavior unless build is blocked.

### Agent B: Hardware Runtime Lead

Mission: design and implement the first RK3588 hardware abstraction layer.

Deliverables:

- Proposed `system/hardware/rk3588` structure.
- Thermal mapping for Orange Pi 5.
- Process gating proposal for `PC`, `TICI`, and RK3588.
- Minimal no-op-safe implementation plan for modem, display, power, internal panda, and AGNOS functions.

Constraints:

- No AGNOS updater on Armbian.
- No Qualcomm sysfs writes on RK3588.
- Preserve PC behavior for desktop Linux.

### Agent C: Camera And Video Lead

Mission: own webcam baseline and native RK camera path.

Deliverables:

- Webcam mode stabilization patch proposal.
- Runtime flags for width, height, FPS, flip, and device path.
- Native RK camera feasibility report: V4L2, libcamera, GStreamer, or custom native path.
- VisionIPC output contract checklist.

Constraints:

- First milestone uses USB webcam.
- Native camera implementation must publish NV12 VisionIPC frames and camera state messages.
- Do not depend on Qualcomm `system/camerad` internals.

### Agent D: Model And Acceleration Lead

Mission: establish model execution baseline and investigate RK acceleration.

Deliverables:

- CPU/LLVM baseline command and expected artifacts.
- tinygrad `CL` enablement proposal for RK3588.
- Benchmark plan for `modeld` execution time.
- RKNN/NPU feasibility notes with risks.

Constraints:

- Correctness baseline must work before acceleration changes.
- RKNN is not part of first implementation unless explicitly approved.
- Any backend override must be opt-in or hardware-gated.

## Immediate Team Lead Decisions

1. Use PC mode as the first bring-up target.
2. Use USB webcam as the first camera source.
3. Use external USB panda as the first CAN interface.
4. Add RK3588 hardware identity after build/runtime baseline is understood.
5. Keep native RK camera, RK MPP encoder, and NPU acceleration as separate milestones.

## Applied Initial Patches

The first integration pass keeps RK3588 in the PC-compatible runtime path while adding RK awareness where it prevents wrong hardware paths.

Changed files:

- `system/hardware/rk3588/hardware.py`
  - Added `Rk3588(Pc)` with Orange Pi 5 thermal zone mapping.
- `system/hardware/__init__.py`
  - Added devicetree detection for `RK3588` and `ORANGEPI5`.
  - Selects `Rk3588()` on Orange Pi 5 while keeping `PC=True`.
- `system/manager/process_config.py`
  - Prevents native Qualcomm `system/camerad` from being enabled on RK3588.
- `tools/webcam/camera.py`
  - Added `WEBCAM_WIDTH`, `WEBCAM_HEIGHT`, `WEBCAM_FPS`, and `WEBCAM_FLIP`.
  - Added camera open/dimension/read failure checks.
- `tools/webcam/camerad.py`
  - Uses `WEBCAM_FPS` consistently for `Ratekeeper` and timestamps.
- `tools/webcam/README.md`
  - Documented webcam format knobs and RK3588 bench bring-up note.
- `selfdrive/modeld/SConscript`
  - Added opt-in `OPENPILOT_TINYGRAD_DEV` backend override.
  - Keeps CPU/LLVM as default on RK3588.
- `selfdrive/modeld/helpers.py`
  - Restores all saved tinygrad runtime env flags from `tg_compiled_flags.json`.
- `SConstruct`
  - Makes `--minimal` skip non-essential PC tools so optional `tools` dependencies such as `imgui` are not required for the first RK3588 build graph.

Bootstrap work completed on this board:

- Initialized all git submodules.
- Installed `uv` into `/home/orangepi/.local/bin`.
- Installed uv-managed Python `3.12.13`.
- Created `.venv` with `uv sync --frozen --extra dev`.
- Pulled Git LFS assets using `.venv/bin/git-lfs` with `.venv/bin` on `PATH`.
- Installed system build/runtime development packages with apt:
  - `git-lfs`, `curl`, `build-essential`, `clang`, `pkg-config`
  - `python3.12-venv`, `python3.12-dev`
  - `libffi-dev`, `portaudio19-dev`
  - `libdrm-dev`, `libgbm-dev`, `libegl1-mesa-dev`, `libgles2-mesa-dev`, `libgl1-mesa-dev`, `libva-dev`
- Reinstalled the local Git LFS hooks using system `git-lfs`.
- Verified vendored packages import from `.venv`.
- Verified `env -u DEBUG PATH="$PWD/.venv/bin:$PATH" .venv/bin/scons --minimal -n` reaches the end of the build graph.
- Verified `env -u DEBUG PATH="$PWD/.venv/bin:$PATH" .venv/bin/scons --minimal -j4` completes successfully on Orange Pi 5.
- Generated CPU/LLVM tinygrad model artifacts during the real build:
  - `selfdrive/modeld/models/dmonitoring_model_tinygrad.pkl`
  - `selfdrive/modeld/models/driving_1344x760_tinygrad.pkl`
  - `selfdrive/modeld/models/driving_1928x1208_tinygrad.pkl`
  - `selfdrive/modeld/models/driving_warp_1344x760_tinygrad.pkl`
  - `selfdrive/modeld/models/driving_warp_1928x1208_tinygrad.pkl`

Remaining build notes:

- `tinygrad.Device.get_available_devices()` prints a non-fatal `sudo` password warning while probing devices.
- CPU/LLVM model compile prints expected half-to-float fallback warnings on this board.
- The first full build is slow because model JIT artifacts are generated locally.

The current baseline command remains:

```bash
unset DEBUG
NOBOARD=1 USE_WEBCAM=1 ROAD_CAM=0 system/manager/manager.py
```

OpenCL experiment, after dependencies and model artifacts are buildable:

```bash
unset DEBUG
OPENPILOT_TINYGRAD_DEV=CL scons --minimal
```

## First Commands To Run After Approval

```bash
unset DEBUG
git submodule update --init --recursive
python3 --version
python3 -m pip --version
```

Then install the project environment using the chosen package manager for this board. If `uv` is installed:

```bash
unset DEBUG
uv sync --extra testing --extra dev
```

If using pip:

```bash
unset DEBUG
python3 -m pip install -e '.[testing,dev]'
```

Initial dry-run:

```bash
unset DEBUG
scons --minimal -n
```

Initial bench run, after build succeeds:

```bash
unset DEBUG
NOBOARD=1 USE_WEBCAM=1 ROAD_CAM=0 system/manager/manager.py
```

## 2026-04-24 Bench Execution Notes

Display/UI:

- HDMI display is available through the logged-in GNOME Wayland session's Xwayland display.
- The Codex shell does not automatically inherit that desktop session, so UI launch needs explicit display variables:

```bash
DISPLAY=:0
XAUTHORITY=/run/user/1000/.mutter-Xwaylandauth.2CGAO3
XDG_RUNTIME_DIR=/run/user/1000
DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus
```

- Patched the Python UI style path to pass unsigned color values to `pyray.gui_set_style()` on aarch64. Without this, UI reached Raylib and then crashed with `OverflowError: can't convert negative number to unsigned`.
- Verified `ui` stays green under manager with HDMI/Xwayland after the patch.

Webcam:

- Detected USB UVC webcam on `/dev/video0` and `/dev/video1`.
- `MJPG` is required for stable 1280x720 operation; raw `YUYV` only exposes low frame rates at that resolution.
- Verified direct `webcamerad` runs at `1280x720@20` with:

```bash
USE_WEBCAM=1 ROAD_CAM=0 WEBCAM_WIDTH=1280 WEBCAM_HEIGHT=720 WEBCAM_FPS=20 WEBCAM_FOURCC=MJPG WEBCAM_FLIP=none
```

- Verified manager starts `webcamerad`, `ui`, and `soundd` together when `IsDriverViewEnabled` is true.

OpenCL:

- `clinfo` reports Rusticl/Panfrost `Mali-G610 (Panfrost)` with `cl_khr_fp16`, plus a pocl CPU platform.
- Forcing Rusticl is required to avoid tinygrad selecting the pocl CPU platform:

```bash
OCL_ICD_VENDORS=/etc/OpenCL/vendors/rusticl.icd OPENPILOT_TINYGRAD_DEV=CL
```

- Patched tinygrad OpenCL device enumeration for Rusticl's stricter `clGetDeviceIDs` argument handling.
- Stored the local tinygrad submodule changes in `tools/rk3588/tinygrad_rk3588.patch`; the parent openpilot commit cannot carry dirty submodule file contents directly.
- Verified a simple tinygrad `CL` tensor runs on `Mali-G610 (Panfrost)`.
- Fixed the driving frame-prep CL path:
  - UV deinterleave is made contiguous before gather to avoid Panfrost's failing 64-bit divide/magic-multiply lowering path.
  - Queue shift now samples from the freshly built queue tensor and explicitly realizes the queue assign, avoiding tinygrad JIT replay losing state updates.
  - `DISABLE_JIT_ALIAS_COPY=1` is required for the OpenCL queue replay path.
- Verified `driving_warp_1344x760_tinygrad.pkl` compiles and passes pickle round-trip on CL.
- Verified `driving_vision.onnx` runs on CL by itself.
- Verified CL compile succeeds for warp models and the driver monitoring model.
- Current blocker: `driving_policy.onnx` still fails in Mesa/Rusticl/Panfrost with `InvalidBitWidth: Invalid bit width in input: 128`, even with `NOLOCALS=1`, `TC=0`, `MV=0`, and policy weights/inputs forced toward float32.
- CPU/LLVM model artifacts were rebuilt and remain the current runtime baseline.

Current UI + webcam smoke command:

```bash
env -u DEBUG PATH="$PWD/.venv/bin:$PATH" \
  DISPLAY=:0 \
  XAUTHORITY=/run/user/1000/.mutter-Xwaylandauth.2CGAO3 \
  XDG_RUNTIME_DIR=/run/user/1000 \
  DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus \
  NOBOARD=1 USE_WEBCAM=1 ROAD_CAM=0 \
  WEBCAM_WIDTH=1280 WEBCAM_HEIGHT=720 WEBCAM_FPS=20 WEBCAM_FOURCC=MJPG WEBCAM_FLIP=none \
  BLOCK=manage_athenad,uploader,dmonitoringmodeld,dmonitoringd \
  .venv/bin/python system/manager/manager.py
```

## Open Questions

- Which exact camera will be used first: USB UVC, MIPI CSI module, or both?
- Is the goal bench-only, vehicle-connected experimental, or eventual embedded appliance?
- Will the board run with desktop session, DRM/KMS directly, or headless plus remote UI?
- Is there an external IMU/GNSS module attached to Orange Pi 5?
- Is RKNN/NPU required, or is GPU/CPU acceptable if latency is sufficient?
