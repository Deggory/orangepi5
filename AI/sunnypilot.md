# sunnypilot.md - Repo Architecture Reference

Repository working map for `/home/d/sunnypilot-pc` on branch `master-rk3588`.

Status: repo architecture reference for AI agents and the user.

> **2026-07-03 active-status note:** Use this file to understand repo folders,
> process flow, and ownership boundaries. Use `AI/PORTING_GUIDE.md`,
> `AI/current.md`, `AI/pipeline.md`, and `AI/Omniscient/pipeline.md` for the
> current Orange Pi 5 / RK3588 / IMX415 / RKNN implementation state.

Primary sources used:

- `AI/Omniscient/current/repository-overview.md`
- `AI/Omniscient/current/directory-map.md`
- `AI/Omniscient/current/runtime-entrypoints.md`
- `AI/Omniscient/architecture/process-map.md`
- `AI/Omniscient/files/*.md`
- Targeted `AI/repomix.md` snippets for `cereal/services.py`, `system/manager/process_config.py`, `tools/webcam/camerad.py`, `sunnypilot/modeld_v2/modeld.py`, and `openpilot/__init__.py`
- Current filesystem/symlink inspection

This file explains what the repo folders do and how they work together. For raw exhaustive file inventories, use the existing Omniscient files:

- `AI/Omniscient/files/cereal.md`
- `AI/Omniscient/files/common.md`
- `AI/Omniscient/files/selfdrive.md`
- `AI/Omniscient/files/sunnypilot.md`
- `AI/Omniscient/files/system.md`
- `AI/Omniscient/files/tools.md`
- `AI/Omniscient/files/third-party.md`
- `AI/Omniscient/files/repo-support.md`

## 1. Big Picture

This repo is a sunnypilot/openpilot tree adapted for PC-style and RK3588/Orange Pi 5 bring-up.

The runtime is split into separate processes. `system/manager/manager.py` starts, stops, and watches those processes. Processes communicate with Cereal messages over msgq/ZMQ-style pub/sub channels. Camera frames go through VisionIPC. Model outputs go to planning. Planning and controls produce `carControl`. Panda/CAN code sends commands to the vehicle interface.

Simplified working flow:

```text
system/manager
  -> starts camerad/webcamerad, modeld, locationd, calibrationd, plannerd, controlsd, pandad, ui, loggerd

camera frames
  -> VisionIPC
  -> modeld
  -> modelV2 + cameraOdometry
  -> plannerd + locationd
  -> controlsd
  -> carControl
  -> pandad/Panda/CAN
  -> vehicle

logs/state
  -> cereal services
  -> loggerd/uploader/UI/tools
```

For Orange Pi 5 work, the most important paths are:

- `system/manager/process_config.py`
- `tools/webcam/camerad.py`
- `sunnypilot/modeld_v2/`
- `selfdrive/locationd/`
- `selfdrive/controls/`
- `selfdrive/pandad/`
- `selfdrive/ui/`
- `common/transformations/`
- `cereal/services.py`

## 2. Runtime Control: `system/manager`

`system/manager` is the startup brain.

Important files:

| Path | What It Does |
|---|---|
| `system/manager/manager.py` | Main process manager entrypoint. Initializes params/shared memory/logging and keeps managed processes running. |
| `system/manager/process_config.py` | Defines the full process list and start conditions. This is where `USE_WEBCAM`, `NO_DM`, model runner selection, onroad/offroad conditions, and Sunnylink processes are wired. |
| `system/manager/process.py` | Process abstraction for Python, native, and daemon processes. |
| `system/manager/helpers.py` | Helper logic for manager state/process handling. |
| `system/manager/test/` | Tests for manager/process behavior. |

Key process-selection facts:

- `USE_WEBCAM=1` disables native `system/camerad` and enables `tools.webcam.camerad`.
- `NO_DM=1` disables driver monitoring processes.
- `models_manager`, `modeld_snpe`, and `modeld_tinygrad` are sunnypilot additions.
- `modeld`, `modeld_snpe`, and `modeld_tinygrad` are selected by active model runner params.
- `ui` is always run.
- `controlsd` runs onroad when the route is a car and joystick debug is not active.

### Process Table Quick Reference

Source: `system/manager/process_config.py`.

```python
# Key environment variables
WEBCAM = os.getenv("USE_WEBCAM") is not None  # line 12
NO_DM = os.getenv("NO_DM") is not None        # line 13
```

Camera processes:

| Process | Target | Condition |
|---|---|---|
| `camerad` | `system/camerad` | `driverview`, `enabled=not WEBCAM` |
| `webcamerad` | `tools.webcam.camerad` | `driverview`, `enabled=WEBCAM` |

Model processes:

| Process | Target | Condition |
|---|---|---|
| `modeld` | `selfdrive.modeld.modeld` | `and_(only_onroad, is_stock_model)` |
| `dmonitoringmodeld` | `selfdrive.modeld.dmonitoringmodeld` | `driverview`, `enabled=not NO_DM` |
| `modeld_snpe` | `sunnypilot/modeld` | `and_(only_onroad, is_snpe_model)`, `enabled=not PC` |
| `modeld_tinygrad` | `sunnypilot/modeld_v2` | `and_(only_onroad, is_tinygrad_model)`, `enabled=not PC` |

Location processes:

| Process | Target | Condition |
|---|---|---|
| `locationd` | `selfdrive.locationd.locationd` | `only_onroad` |
| `calibrationd` | `selfdrive.locationd.calibrationd` | `only_onroad` |
| `paramsd` | `selfdrive.locationd.paramsd` | `only_onroad` |
| `torqued` | `selfdrive.locationd.torqued` | `only_onroad` |

Controls and car processes:

| Process | Target | Condition |
|---|---|---|
| `selfdrived` | `selfdrive.selfdrived.selfdrived` | `only_onroad` |
| `controlsd` | `selfdrive.controls.controlsd` | `and_(not_joystick, iscar)` |
| `plannerd` | `selfdrive.controls.plannerd` | `not_long_maneuver` |
| `card` | `selfdrive.car.card` | `only_onroad` |
| `radard` | `selfdrive.controls.radard` | `only_onroad` |

System and hardware processes:

| Process | Target | Condition |
|---|---|---|
| `loggerd` | `system/loggerd` | `logging` |
| `encoderd` | `system/loggerd` | `only_onroad`, `enabled=not PC` |
| `sensord` | `system/sensord` | `only_onroad`, `enabled=not PC` |
| `pandad` | `selfdrive.pandad.pandad` | `always_run` |
| `hardwared` | `system.hardware.hardwared` | `always_run` |

### Model Runner Selection

Source: `sunnypilot/models/helpers.py`.

`get_active_model_runner()` returns a `custom.ModelManagerSP.Runner` enum. The process manager uses this enum to select exactly one driving model process:

| Runner | Process | Meaning |
|---|---|---|
| `Runner.stock` | `selfdrive.modeld.modeld` | Stock openpilot Python modeld path. |
| `Runner.tinygrad` | `sunnypilot/modeld_v2` | sunnypilot Tinygrad/ONNX model path. Important for RK3588 work. |
| `Runner.snpe` | `sunnypilot/modeld` | sunnypilot SNPE/native model path. Mostly Qualcomm/comma-style acceleration. |

Active model params:

| Param | What It Stores |
|---|---|
| `ModelManager_ActiveBundle` | Serialized `custom.ModelManagerSP.ModelBundle`. If present, its `runner.raw` selects the runner. |
| `ModelRunnerTypeCache` | Cached runner type integer. Used to avoid recalculating unless forced. |

Selection behavior:

```text
1. If ModelRunnerTypeCache exists and force_check is false, return cached runner.
2. Otherwise default to Runner.stock.
3. If ModelManager_ActiveBundle exists, use active_bundle.runner.raw.
4. Write the selected runner back to ModelRunnerTypeCache.
5. process_config.py starts the matching model process.
```

## 3. Messaging: `cereal`, `msgq`, and `msgq_repo`

`cereal` defines message schemas and service names. `msgq` provides the underlying messaging transport.

### `cereal`

| Path | What It Does |
|---|---|
| `cereal/log.capnp` | Main log/message schema. Defines message structures used across processes. |
| `cereal/car.capnp` | Car-specific schemas such as car state, car control, car params. |
| `cereal/custom.capnp` | sunnypilot/custom message definitions. |
| `cereal/legacy.capnp` | Legacy schema compatibility. |
| `cereal/services.py` | Service registry: service name, expected frequency, and logging decimation. Example: `roadCameraState` 20 Hz, `modelV2` 10 Hz, `carState` 100 Hz. |
| `cereal/messaging/__init__.py` | Python PubMaster/SubMaster helpers. Most daemons use this to publish/subscribe. |
| `cereal/messaging/*.cc/.h` | Native messaging bridge/socket support. |
| `cereal/messaging/tests/` | Tests for services and pub/sub behavior. |

### `msgq` and `msgq_repo`

| Path | What It Does |
|---|---|
| `msgq_repo/` | Vendored message-queue source repo. |
| `msgq` | Symlink to `msgq_repo/msgq`. |
| `msgq.visionipc` | VisionIPC classes used by camera/model code. |

In this repo, camera frame transport uses VisionIPC, while non-image state moves through Cereal messaging services.

## 4. Shared Utilities: `common`

`common` is the shared toolbox used by almost every subsystem.

Important areas:

| Path | What It Does |
|---|---|
| `common/params.*` | Persistent parameter store. Used for settings, onboarding state, model selection, car params, flags, and cached values. |
| `common/params_keys.h` | Known param key definitions for C++/Python integration. |
| `common/realtime.py` | Realtime process priority and loop timing helpers. |
| `common/ratekeeper.*` | Loop-rate control. Used by camera/model/control loops. |
| `common/swaglog.*` | Logging helpers. |
| `common/filter_simple.py` | Simple filters used in control/model state. |
| `common/conversions.py` | Unit conversions. |
| `common/gpio.*`, `common/i2c.*` | Low-level hardware helper access. |
| `common/prefix.*` | Path/prefix/cache handling. |
| `common/api/` | API helper code for comma/cloud-style services. |
| `common/mock/` | Mock message generators for tests/tools. |
| `common/tests/` | Unit tests for shared utilities. |

### `common/transformations`

This folder matters heavily for camera/model/calibration work.

| Path | What It Does |
|---|---|
| `common/transformations/camera.py` | Camera intrinsics and camera-device geometry. Important for IMX415/Orange Pi work. |
| `common/transformations/model.py` | Model warp/projection helpers. Used before model inference. |
| `common/transformations/orientation.*` | Rotation/orientation math. |
| `common/transformations/coordinates.*` | Coordinate frame conversions. |
| `common/transformations/tests/` | Tests for transformation math. |

## 5. Vehicle Data And CAN: `opendbc`, `opendbc_repo`, `panda`

### `opendbc_repo` and `opendbc`

`opendbc_repo` stores car definitions, DBC files, and vehicle interface helpers. `opendbc` is a symlink to `opendbc_repo/opendbc`.

What it contributes:

- Car fingerprints and platform definitions.
- DBC parsing/signals for CAN messages.
- Car interface helpers used by `selfdrive/car` and `selfdrive/controls`.
- Vehicle-specific safety/control metadata.

### `panda`

`panda` is the hardware/firmware/library repo for comma Panda devices.

Important areas:

| Path | What It Does |
|---|---|
| `panda/board/` | Panda firmware/safety code. |
| `panda/python/` | Python library used by host code. |
| `panda/drivers/` | Driver/support code. |
| `panda/tests/` | Panda firmware and safety tests. |

`selfdrive/pandad` uses Panda to send/receive CAN and enforce safety constraints.

## 6. Driving Stack: `selfdrive`

`selfdrive` is the main openpilot driving runtime.

### `selfdrive/car`

Vehicle interface orchestration.

| Path | What It Does |
|---|---|
| `selfdrive/car/card.py` | Car daemon. Publishes `carState`, `carParams`, `carOutput`, `liveTracks`; subscribes to `can`, `carControl`, `pandaStates`, etc. |
| `selfdrive/car/car_specific.py` | Car-specific helper logic. |
| `selfdrive/car/tests/` | Car interface and platform tests. |

### `selfdrive/controls`

Planning and control output.

| Path | What It Does |
|---|---|
| `selfdrive/controls/controlsd.py` | Main controls loop. Consumes car state, model/planner/localization inputs, produces `carControl` and `controlsState`. |
| `selfdrive/controls/plannerd.py` | Planning daemon. Consumes model/radar/car state and publishes longitudinal/driver-assistance plans. |
| `selfdrive/controls/radard.py` | Radar tracking/fusion process. |
| `selfdrive/controls/lib/` | Lateral control, longitudinal control, desire handling, MPC helpers, events, alerts, and tuning helpers. |
| `selfdrive/controls/lib/lateral_mpc_lib/` | Lateral MPC native/generated support. |
| `selfdrive/controls/lib/longitudinal_mpc_lib/` | Longitudinal MPC support. |
| `selfdrive/controls/tests/` | Control/planning tests. |

Safety note: changes here affect steering/braking behavior. Always verify carefully.

### Controls Architecture Details

#### `selfdrive/controls/controlsd.py`

Subscribes:

```text
liveParameters
liveTorqueParameters
modelV2
selfdriveState
liveCalibration
livePose
longitudinalPlan
carState
carOutput
driverMonitoringState
onroadEvents
driverAssistance
selfdriveStateSP
```

Publishes:

```text
carControl
controlsState
carControlSP
```

Poll service:

```text
selfdriveState
```

Controller roles:

- Lateral controllers: `LatControlPID`, `LatControlAngle`, `LatControlTorque`.
- Longitudinal controller: `LongControl`.
- MADS integration reads `selfdriveStateSP`.

MADS lateral activation behavior:

```python
ss_sp = self.sm["selfdriveStateSP"]
if ss_sp.mads.available:
  _lat_active = ss_sp.mads.active
else:
  _lat_active = self.sm["selfdriveState"].active
```

#### `selfdrive/controls/plannerd.py`

Subscribes:

```text
carControl
carState
controlsState
liveParameters
radarState
modelV2
selfdriveState
```

Publishes:

```text
longitudinalPlan
driverAssistance
longitudinalPlanSP
```

Poll service:

```text
modelV2
```

Uses:

- `LongitudinalPlanner`
- `LaneDepartureWarning`

#### `selfdrive/car/card.py`

Subscribes:

```text
pandaStates
carControl
onroadEvents
carControlSP
```

Publishes:

```text
sendcan
carState
carParams
carOutput
liveTracks
carParamsSP
```

Handles:

- CAN RX/TX.
- Car fingerprinting.
- OBD multiplexing.
- Car interface selection through opendbc helpers.
- sunnypilot alternative-experience helpers.

#### `selfdrive/selfdrived/selfdrived.py`

Role:

- Main selfdrive state/events daemon.
- Uses `StateMachine` from `selfdrive/selfdrived/state.py`.
- Integrates MADS through `sunnypilot/mads/mads.py`.
- Publishes both base and sunnypilot state/event messages.

Publishes:

```text
selfdriveState
onroadEvents
selfdriveStateSP
onroadEventsSP
```

Important constant:

```text
IGNORE_PROCESSES = {"loggerd", "encoderd", "statsd", "ui"}
```

### Longitudinal Control Changes

Known branch commits:

```text
28b99cc23 feat(lon): Opt lon control
ddf8fa492 fix(lon): Opt lon ctrl
3ad69b20b fix(lon): Change LEAD_DANGER_FACTOR
```

Current source fact:

```text
selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py
LEAD_DANGER_FACTOR = 0.85
```

Interpretation:

- These commits tune longitudinal behavior after the Orange Pi/RK3588 bring-up work.
- `LEAD_DANGER_FACTOR` influences how the longitudinal MPC treats lead-vehicle danger spacing.
- The value lives in the MPC file in this checkout, not `selfdrive/controls/lib/longitudinal_planner.py`.

### `selfdrive/locationd`

Localization, calibration, and learned parameters.

| Path | What It Does |
|---|---|
| `selfdrive/locationd/locationd.py` | Publishes `livePose`. Uses camera odometry, car state, sensors/GPS where available. |
| `selfdrive/locationd/calibrationd.py` | Camera calibration daemon. Publishes `liveCalibration`. |
| `selfdrive/locationd/paramsd.py` | Learns vehicle/live parameters. Publishes `liveParameters`. |
| `selfdrive/locationd/torqued.py` | Learns steering torque parameters. Publishes `liveTorqueParameters`. |
| `selfdrive/locationd/models/` | Kalman/filter models. |
| `selfdrive/locationd/test/` | Calibration/localization tests. |

Orange Pi note: this branch allows no-IMU operation, but that does not prove localization quality.

### Current Location/IMU Behavior Drift

Current source behavior in `selfdrive/locationd/locationd.py`:

```text
SubMaster services: carState, liveCalibration, cameraOdometry
Poll service:       cameraOdometry
```

Important current behavior:

- `accelerometer` and `gyroscope` sockets are created, but their drain path is commented out.
- The commented lines are the direct IMU ingestion path:
  - `acc_msgs, gyro_msgs = ...` around line 273
  - `for msg in acc_msgs + gyro_msgs:` around lines 277-279
- Physical IMU data is therefore not fed into the estimator in this current checkout.
- The estimator handles `cameraOdometry`, `carState`, and `liveCalibration` from the SubMaster path.
- `filter_initialized = sm.all_checks()` around line 302, so initialization depends on SubMaster liveness/validity checks, not direct IMU data.
- `sensors_valid = True` around line 307 before `estimator.get_msg(...)`.

Impact:

- This behavior helps Orange Pi 5/no-sensord bring-up because `locationd` can run without physical IMU input.
- If `sensord` is later re-enabled, its accelerometer/gyroscope outputs will still be ignored until the commented drain/handler path is restored.
- This is a functional bring-up compromise, not proof of full localization quality.

### `selfdrived` Sensor And Driver-Monitoring Relaxation

Current source behavior in `selfdrive/selfdrived/selfdrived.py`:

```python
NO_DM = os.getenv("NO_DM") is not None
self.sensor_packets = []
self.camera_packets = ["roadCameraState"]
if not NO_DM:
  self.camera_packets.append("driverCameraState")
```

Ignore behavior:

```text
accelerometer and gyroscope are ignored in liveness/frequency/valid checks.
driverMonitoringState is ignored when NO_DM=1.
driverCameraState is ignored in simulation.
roadCameraState and wideRoadCameraState are ignored in replay.
```

Impact:

- With `NO_DM=1`, selfdrived does not require driver camera/driver monitoring state.
- Sensor packets are empty in this checkout.
- This is useful for bench and Orange Pi bring-up, but driver monitoring should not be treated as validated when disabled.

### `selfdrive/modeld`

Stock model daemon path.

| Path | What It Does |
|---|---|
| `selfdrive/modeld/modeld.py` | Stock Python model daemon. Consumes VisionIPC frames and publishes `modelV2`, `drivingModelData`, and `cameraOdometry`. |
| `selfdrive/modeld/dmonitoringmodeld.py` | Driver monitoring model daemon. |
| `selfdrive/modeld/fill_model_msg.py` | Converts parsed model outputs into Cereal messages. |
| `selfdrive/modeld/parse_model_outputs.py` | Interprets raw neural-network outputs. |
| `selfdrive/modeld/models/` | Model files/common model bindings. |
| `selfdrive/modeld/transforms/` | OpenCL/C++ image load/transform kernels. |
| `selfdrive/modeld/tests/` | Model daemon tests. |

Known RK3588 note from prior memory: stock `selfdrive/modeld/modeld.py` contains an every-other-frame `prepare_only` behavior in this checkout.

### Modeld Pipeline Details

#### Stock modeld: `selfdrive/modeld/modeld.py`

Activated when:

```text
is_stock_model() -> Runner.stock
```

Important model artifacts present:

```text
selfdrive/modeld/models/driving_vision.onnx
selfdrive/modeld/models/driving_policy.onnx
selfdrive/modeld/models/dmonitoring_model.onnx
selfdrive/modeld/models/dmonitoring_model.current
```

This file also references Tinygrad pickle/metadata paths for the split driving vision/policy models:

```text
selfdrive/modeld/models/driving_vision_tinygrad.pkl
selfdrive/modeld/models/driving_policy_tinygrad.pkl
selfdrive/modeld/models/driving_vision_metadata.pkl
selfdrive/modeld/models/driving_policy_metadata.pkl
```

VisionIPC behavior:

```python
available_streams = VisionIpcClient.available_streams("camerad", block=False)
use_extra_client = WIDE_ROAD in available_streams and ROAD in available_streams
main_wide_camera = ROAD not in available_streams
```

Meaning:

- It connects to the VisionIPC server named `camerad`.
- It auto-detects whether road and wide-road streams exist.
- It uses a wide-road fallback when the normal road stream is unavailable.
- It can use an extra wide-road client when both road and wide streams are available.

Publishes:

```text
modelV2
drivingModelData
cameraOdometry
```

Subscribes:

```text
deviceState
carState
roadCameraState
liveCalibration
driverMonitoringState
carControl
```

#### sunnypilot Tinygrad/ONNX modeld: `sunnypilot/modeld_v2/modeld.py`

Activated when:

```text
is_tinygrad_model() -> Runner.tinygrad
```

Important model artifacts present:

```text
sunnypilot/modeld_v2/models/supercombo.onnx
sunnypilot/modeld_v2/models/dmonitoring_model.onnx
sunnypilot/modeld_v2/models/dmonitoring_model.current
```

Runner class path:

```text
sunnypilot/modeld_v2/model_runner.py
ModelRunner -> TinygradRunner or ONNXRunner
```

Current runner selection inside `ModelState`:

```text
TinygradRunner() if TICI else ONNXRunner()
```

This means:

- On TICI/comma-style hardware, `modeld_v2` tries the Tinygrad runner.
- On non-TICI/PC-style hardware, it uses the ONNX runner path.
- For RK3588 work, this runner boundary is the natural place to add a future RKNN/NPU runner instead of rewriting the rest of modeld.

`ModelRunner` interface:

```python
class ModelRunner(ABC):
  def prepare_inputs(imgs_cl, numpy_inputs, frames) -> dict
  def run_model()
  def slice_outputs(model_outputs) -> dict
```

Metadata behavior:

```python
self.model_metadata = pickle.load(open(metadata_path, "rb"))
self.input_shapes = self.model_metadata["input_shapes"]
self.output_slices = self.model_metadata["output_slices"]
```

Bundle behavior:

- Default metadata/model paths come from `sunnypilot/modeld_v2/__init__.py`.
- If an active model bundle exists, `ModelRunner` can override the drive model and metadata model paths from the bundle.
- Tinygrad custom bundle files must end with `_tinygrad.pkl`.

Tensor layout note:

```text
Tinygrad/current model metadata usually uses NCHW-like image tensors such as [1, 12, 128, 256].
An RKNN/NPU port may require NHWC layout such as [1, 128, 256, 12].
```

Why this matters:

- The current model runner reshapes OpenCL image buffers according to `self.input_shapes` loaded from metadata.
- An RKNN runner must explicitly handle layout conversion if the RKNN model expects NHWC.
- Do not assume RKNN can consume the Tinygrad/ONNX tensor layout unchanged.

Supercombo image input meaning from `sunnypilot/modeld_v2/models/README.md`:

```text
Two consecutive 256x512 RGB frames at 20 Hz
represented as YUV420 with 6 channels per frame:
  6 * 128 * 256
two frames:
  2 * 6 * 128 * 256 = 393216 values
```

The same shape logic applies to the wide image stream.

#### sunnypilot SNPE modeld: `sunnypilot/modeld`

Activated when:

```text
is_snpe_model() -> Runner.snpe
```

Process:

```text
NativeProcess("modeld_snpe", "sunnypilot/modeld", ["./modeld"], and_(only_onroad, is_snpe_model), enabled=not PC)
```

Important model artifact present:

```text
sunnypilot/modeld/models/supercombo.onnx
```

Interpretation:

- This is the sunnypilot native/SNPE-style model path.
- It is not an RKNN/NPU port by itself.
- For Orange Pi 5, use this as a reference for native runner structure, not as proof that RK3588 NPU acceleration exists.

#### Model Files Present

```text
selfdrive/modeld/models/
  driving_vision.onnx
  driving_policy.onnx
  dmonitoring_model.onnx
  dmonitoring_model.current

sunnypilot/modeld/models/
  supercombo.onnx

sunnypilot/modeld_v2/models/
  supercombo.onnx
  dmonitoring_model.onnx
  dmonitoring_model.current
```

### `selfdrive/pandad`

Panda/CAN bridge.

| Path | What It Does |
|---|---|
| `selfdrive/pandad/pandad.py` | Python wrapper process around Panda communication. |
| `selfdrive/pandad/` native files | Native bridge/build support for CAN/Panda. |
| `selfdrive/pandad/tests/` | Panda process tests. |

Safety note: this is one of the most sensitive folders because it touches actual vehicle CAN command flow.

### `selfdrive/ui`

Qt user interface.

| Path | What It Does |
|---|---|
| `selfdrive/ui/ui.cc` | Native UI process entry. |
| `selfdrive/ui/qt/offroad/` | Offroad screens, onboarding, settings surfaces. |
| `selfdrive/ui/qt/onroad/` | Onroad driving UI rendering. |
| `selfdrive/ui/qt/widgets/` | Shared Qt widgets, camera view, buttons, panels. |
| `selfdrive/ui/sunnypilot/` | sunnypilot-specific UI additions. |
| `selfdrive/ui/translations/` | UI translations. |
| `selfdrive/ui/tests/` | UI tests. |
| `selfdrive/assets/` | UI assets, sounds, fonts, onboarding/training images. |

Branch note: this branch adapted UI size toward 800x400 and hard-coded onboarding bypass was added locally for the stuck training screen.

### UI Adaptations

Known branch commit:

```text
bf3f07e7a feat(ui): Adapter ui size to 800x400
```

Current source facts:

```text
selfdrive/ui/qt/qt_window.h:
  DEVICE_SCREEN_SIZE = {800, 480}

selfdrive/ui/qt/offroad/onboarding.h:
  continueBtn = {681, 0, 118, 400}
```

UI processes from `system/manager/process_config.py`:

```text
NativeProcess("ui", "selfdrive/ui", ["./ui"], always_run,
              watchdog_max_dt=(5 if not PC else None))

PythonProcess("soundd", "selfdrive.ui.soundd", only_onroad, enabled=not PC)
```

Interpretation:

- The branch targets a much smaller display than comma/TICI layouts.
- The current Orange Pi HDMI panel reports native `800x480`, so the Qt window size is now aligned to that panel rather than the earlier 800x420 value.
- Some UI tests still reference 2160x1080 screenshots, so do not assume all test tooling was resized.
- The local onboarding bypass exists because the training/continue UI can be difficult or impossible to click correctly on this adapted small display.

### Other `selfdrive` folders

| Path | What It Does |
|---|---|
| `selfdrive/monitoring/` | Driver monitoring state logic. |
| `selfdrive/selfdrived/` | Selfdrive state/events process and tests. |
| `selfdrive/debug/` | Debugging tools for CAN, alerts, car firmware, UI view, torque timing, etc. |
| `selfdrive/test/` | Process replay and integration regression tests. |

## 7. sunnypilot Extensions: `sunnypilot`

`sunnypilot` contains fork-specific features layered on top of openpilot.

### `sunnypilot/mads`

MADS: Modular Assistive Driving System.

| Path | What It Does |
|---|---|
| `sunnypilot/mads/state.py` | MADS state machine. |
| `sunnypilot/mads/mads.py` | MADS behavior/config integration. |
| `sunnypilot/mads/helpers.py` | Param/helper functions for MADS settings. |
| `sunnypilot/mads/tests/` | MADS state tests. |

### `sunnypilot/modeld`

SNPE/ONNX/thneed model daemon variant.

| Path | What It Does |
|---|---|
| `sunnypilot/modeld/modeld.py` | sunnypilot model daemon variant. |
| `sunnypilot/modeld/runners/` | ONNX, SNPE, thneed model runner implementations and Cython/native bindings. |
| `sunnypilot/modeld/models/` | Common model bindings and model file placeholder. |
| `sunnypilot/modeld/thneed/` | thneed/OpenCL model support. |
| `sunnypilot/modeld/transforms/` | OpenCL load/transform kernels. |
| `sunnypilot/modeld/fill_model_msg.py` | Fill `modelV2`, `drivingModelData`, `cameraOdometry`. |
| `sunnypilot/modeld/parse_model_outputs.py` | Parse raw model outputs. |

### `sunnypilot/modeld_v2`

Tinygrad/ONNX model daemon variant. This is especially important for RK3588/Orange Pi 5 work.

| Path | What It Does |
|---|---|
| `sunnypilot/modeld_v2/modeld.py` | Tinygrad/ONNX model daemon. Uses VisionIPC frames, prepares OpenCL inputs, runs model runner, publishes model messages. |
| `sunnypilot/modeld_v2/model_runner.py` | Chooses and wraps `TinygradRunner` or `ONNXRunner`. |
| `sunnypilot/modeld_v2/runners/tinygrad_helpers.py` | Tinygrad helper path. |
| `sunnypilot/modeld_v2/runners/ort_helpers.py` | ONNX Runtime helper path. |
| `sunnypilot/modeld_v2/meta_20hz.py` | 20 Hz model metadata. |
| `sunnypilot/modeld_v2/meta_helper.py` | Loads model metadata constants. |
| `sunnypilot/modeld_v2/models/` | ONNX models and common model native bindings. |
| `sunnypilot/modeld_v2/transforms/` | OpenCL load/transform support. |
| `sunnypilot/modeld_v2/tests/` | Model daemon, timing, and DMON lag tests. |

From targeted repomix evidence: `sunnypilot/modeld_v2/modeld.py` imports `VisionIpcClient`, `VisionStreamType`, `DrivingModelFrame`, `CLContext`, `TinygradRunner`, and `ONNXRunner`. It prepares image buffers with OpenCL-backed `DrivingModelFrame`, optionally returns early on `prepare_only`, runs inference, parses output, and publishes model messages.

### `sunnypilot/models`

Model manager and bundle selection.

| Path | What It Does |
|---|---|
| `sunnypilot/models/manager.py` | Offroad model-manager process. Publishes `modelManagerSP`. |
| `sunnypilot/models/helpers.py` | Active model/bundle helper logic. Used by `system/manager/process_config.py` to choose stock/SNPE/Tinygrad runners. |
| `sunnypilot/models/tests/` | Model-manager tests/audits. |

Model-manager details:

```text
ModelManager_ActiveBundle -> serialized ModelBundle capnp bytes
ModelRunnerTypeCache      -> cached runner type string/int
```

Bundle model types:

```text
drive       -> .onnx, _tinygrad.pkl, or SNPE-style model artifact
metadata    -> .pkl with input_shapes and output_slices
navigation  -> optional navigation model
```

`Paths.model_root()` is the custom model directory root used by model-manager helpers.

### `sunnypilot/selfdrive`

sunnypilot additions to normal selfdrive behavior.

| Path | What It Does |
|---|---|
| `sunnypilot/selfdrive/car/` | sunnypilot car helpers/tests. |
| `sunnypilot/selfdrive/controls/lib/` | sunnypilot-specific control helpers such as dynamic experimental control and NN lateral control. |
| `sunnypilot/selfdrive/selfdrived/` | sunnypilot selfdrive extensions. |
| `sunnypilot/selfdrive/assets/` | sunnypilot UI/offroad assets. |

Important sunnypilot control extensions:

| Feature | Notes |
|---|---|
| MADS | Modular Assistive Driving System. Allows sunnypilot-specific engagement/lateral behavior. |
| NNLC | Neural Network Lateral Control support under `sunnypilot/selfdrive/controls/lib/nnlc/`. |
| Dynamic Experimental Control | DEC logic under `sunnypilot/selfdrive/controls/lib/dec/`. |
| Automatic lane-change params | Related behavior is controlled through sunnypilot params, including lane-change timer/delay style settings when present. |

MADS key params:

```text
Mads
MadsMainCruiseAllowed
MadsSteeringMode
MadsUnifiedEngagementMode
```

### `sunnypilot/sunnylink`

Connectivity, backup, and uploader features.

| Path | What It Does |
|---|---|
| `sunnypilot/sunnylink/athena/` | Sunnylink/Athena-style remote connectivity. |
| `sunnypilot/sunnylink/backups/` | Backup manager and backup status publisher. |
| `sunnypilot/sunnylink/uploader.py` | Sunnylink upload process. |
| `sunnypilot/sunnylink/registration_manager.py` | Registration flow for Sunnylink. |
| `sunnypilot/sunnylink/utils.py` | Utility checks used by process manager shims. |

## 8. System Daemons: `system`

`system` contains lower-level daemons and hardware/platform services.

| Path | What It Does |
|---|---|
| `system/athena/` | Cloud/remote service integration and registration. |
| `system/camerad/` | Native camera capture daemon for comma/TICI-style camera stack. Disabled when `USE_WEBCAM=1`. |
| `system/camerad/cameras/` | Native camera hardware interface, camera common code, qcom camera path. |
| `system/camerad/sensors/` | Camera sensor drivers/register definitions. |
| `system/camerad/snapshot/` | Snapshot helper code. |
| `system/hardware/` | Hardware abstraction layer and `hardwared`. |
| `system/hardware/pc/` | PC platform implementation. |
| `system/hardware/tici/` | TICI/comma platform implementation. |
| `system/loggerd/` | Log writer, video encoder, uploader/deleter support. |
| `system/logcatd/` | Android/system log capture daemon. |
| `system/logmessaged.py` | Publishes log messages into Cereal. |
| `system/proclogd/` | Process/system resource logging. |
| `system/qcomgpsd/` | Qualcomm GPS path. |
| `system/ubloxd/` | u-blox GPS path. |
| `system/sensord/` | IMU/sensor daemons. |
| `system/timed.py` | Time sync logic. |
| `system/statsd.py` | Stats reporting. |
| `system/tombstoned.py` | Crash/tombstone handling. |
| `system/updated/` | Update daemon and casync support. |
| `system/webrtc/` | WebRTC service support. |
| `system/ui/` | Lower-level UI support components. |
| `system/version.py` | Version constants such as terms/training versions. |

Orange Pi note: for this project the intended road camera is IMX415 on `/dev/video11`, using the imported root `imx415/` hardware/device-tree reference. With `USE_WEBCAM=1 ROAD_CAM=11`, `system/camerad` is not the likely active camera path; `tools/webcam/camerad.py` is the important camera entrypoint.

### Hardware Abstraction Current Source Note

Current source in `system/hardware/__init__.py`:

```python
TICI = os.path.isfile("/TICI")
AGNOS = os.path.isfile("/AGNOS")
PC = not TICI

if TICI:
  HARDWARE = Tici()
else:
  HARDWARE = Pc()
```

Current checkout facts:

- No `RK3588Hardware` class/path was found under `system/` or `common/`.
- `PC` is still defined as `not TICI`.
- On a normal Orange Pi 5 without `/TICI`, current source selects `Pc()` unless a later patch adds RK3588 hardware detection.
- Because process gates often use `enabled=not PC`, the current `PC=True` behavior disables some non-PC processes such as `sensord`, `encoderd`, `soundd`, and sunnypilot native model processes.

Important future RK3588 rule:

- If a later RK3588 hardware class is added, its `get_device_type()` must stay compatible with existing camera/model dictionaries.
- Prior notes warned that returning `"rk3588"` can break lookups such as `DEVICE_CAMERAS[(device_type, camera_type)]` if only `"pc"`, `"tici"`, and `"neo"` keys exist.

### Paths

From `system/hardware/hw.py`:

```text
Paths.shm_path()    -> shared memory path
Paths.model_root()  -> custom model directory root
```

Model-manager and model-runner code use `Paths.model_root()` for active/custom model bundle files.

## 9. Tools: `tools`

`tools` contains developer, replay, simulation, webcam, and analysis utilities.

| Path | What It Does |
|---|---|
| `tools/webcam/` | Webcam/V4L2 camera path. Critical for the required Orange Pi IMX415 `/dev/video11` bring-up. |
| `tools/webcam/camerad.py` | Creates VisionIPC buffers, opens `/dev/videoX`, publishes camera states at 20 Hz. Uses `ROAD_CAM`, `DRIVER_CAM`, `WIDE_CAM`, and `NO_DM`. |
| `tools/webcam/camera.py` | Camera capture helpers, including MJPG camera class. |
| `tools/replay/` | Replay routes/logs, replay VisionIPC camera frames, inspect past routes. |
| `tools/sim/` | Simulation bridge, simulated car, simulated sensors, simulated camerad. |
| `tools/cabana/` | CAN analysis UI. Useful for vehicle/CAN debugging. |
| `tools/joystick/` | Joystick control/testing processes. |
| `tools/longitudinal_maneuvers/` | Longitudinal maneuver testing process. |
| `tools/lib/` | Shared tool helpers for API, cache, file reading, frame reading, route handling. |
| `tools/camerastream/` | Camera stream tools. |
| `tools/car_porting/` | Helpers for car porting. |
| `tools/plotjuggler/` | PlotJuggler configs/tools. |
| `tools/profiling/` | Profiling scripts/configs. |
| `tools/rerun/` | Rerun visualization helpers. |
| `tools/scripts/` | Small setup/helper scripts. |
| `tools/tuning/` | Tuning measurement helpers. |

Targeted repomix evidence for `tools/webcam/camerad.py`:

- `ROAD_CAM` defaults to `0`.
- Camera device path is built as `/dev/video{cam_id}`.
- This project target should set `ROAD_CAM=11`, producing `/dev/video11` for the IMX415 road camera.
- Driver camera is added unless `NO_DM=1`.
- Wide camera is added when `WIDE_CAM` is set.
- It creates 20 VisionIPC buffers per stream and runs a 20 Hz loop.

## 10. Documentation, Build, Scripts, and Release

### `docs`

Human documentation for users and developers.

| Path | What It Does |
|---|---|
| `docs/README.md`, `docs/index.md` | Documentation entrypoints. |
| `docs/CARS.md` | Supported car docs. |
| `docs/SAFETY.md` | Safety documentation. |
| `docs/LIMITATIONS.md` | Known limitations. |
| `docs/car-porting/` | Car porting guides. |
| `docs/concepts/` | Concepts like logs and safety. |
| `docs/how-to/` | Practical how-to guides. |
| `docs/contributing/` | Contributor docs and roadmap. |

### Root build/config files

| Path | What It Does |
|---|---|
| `SConstruct` | Main SCons build entry. |
| `pyproject.toml` | Python tooling/dependencies metadata. |
| `uv.lock` | Locked Python dependency state. |
| `Dockerfile.openpilot`, `Dockerfile.openpilot_base` | Docker build environments. |
| `launch_openpilot.sh`, `launch_env.sh`, `launch_chffrplus.sh` | Launch scripts. |
| `conftest.py` | Pytest config/helpers. |
| `.gitmodules` | Submodule/dependency definitions. |
| `.github/workflows/` | GitHub Actions CI/release workflows. |

### `scripts`

Developer and maintenance scripts:

- PR checkout/apply helpers.
- Power-save management.
- Lint scripts.
- Update/start/stop helpers.
- Local launch helper scripts.

### `release`

Release and CI support:

- Build release/devel scripts.
- Dirty/submodule checks.
- GitHub runner install/uninstall.
- Publish/squash scripts.

### Build System Notes

Main build entry:

```text
SConstruct
```

Important SCons sub-builds:

```text
cereal/SConscript
common/SConscript
selfdrive/modeld/SConscript
sunnypilot/modeld/SConscript
sunnypilot/modeld_v2/SConscript
system/camerad/SConscript
system/loggerd/SConscript
selfdrive/ui/SConscript
```

Normal build command:

```bash
scons -j$(nproc)
```

`sunnypilot/modeld_v2/SConscript`:

- Builds `models/commonmodel_pyx.so`.
- Generates `models/supercombo_metadata.pkl` from `supercombo.onnx`.
- Compiles Tinygrad pickles from ONNX models.
- For `arch == "larch64"`, uses `QCOM=1`.
- For other non-Darwin builds, uses `CLANG=1 IMAGE=0`.

This means the current build system can produce Tinygrad artifacts, but it does not by itself create an RKNN/NPU model path.

## 11. Third-Party Dependencies

| Path | What It Does |
|---|---|
| `third_party/acados/` | Optimization/MPC solver dependencies used by control/MPC components. |
| `third_party/libyuv/` | Image format conversion support. |
| `third_party/linux/` | Vendored Linux headers. |
| `third_party/json11/` | JSON helper library. |
| `third_party/kaitai/` | Binary parsing support. |
| `third_party/catch2/` | C++ test framework. |
| `third_party/bootstrap/` | Small third-party support assets. |

Root dependency repos and symlinks:

| Path | What It Does |
|---|---|
| `opendbc_repo/` | Full opendbc dependency checkout. |
| `opendbc` | Symlink to `opendbc_repo/opendbc`. |
| `panda/` | Full Panda firmware/library checkout. |
| `rednose_repo/` | Kalman/filter generation dependency checkout. |
| `rednose` | Symlink to `rednose_repo/rednose`. |
| `tinygrad_repo/` | Full tinygrad dependency checkout. |
| `tinygrad` | Symlink to `tinygrad_repo/tinygrad`. |
| `teleoprtc_repo/` | Teleoperation/WebRTC dependency checkout. |
| `teleoprtc` | Symlink to `teleoprtc_repo/teleoprtc`. |
| `msgq_repo/` | Full msgq dependency checkout. |
| `msgq` | Symlink to `msgq_repo/msgq`. |

## 12. Namespace Package: `openpilot`

`openpilot/` is mostly a compatibility namespace.

Current filesystem evidence:

```text
openpilot/__init__.py
openpilot/common -> ../common
openpilot/selfdrive -> ../selfdrive/
openpilot/sunnypilot -> ../sunnypilot
openpilot/system -> ../system/
openpilot/third_party -> ../third_party
openpilot/tools -> ../tools
```

Meaning:

- Code imports paths like `openpilot.common.params`.
- The `openpilot/` folder makes those imports resolve to the real root folders.
- Do not treat `openpilot/common` as a separate copy. It points to `common`.

## 13. AI Knowledge Folder: `AI`

`AI/` is not part of vehicle runtime. It is the project knowledge/memory folder.

| Path | What It Does |
|---|---|
| `AI/memory.md` | Permanent learned facts. |
| `AI/questions.md` | Questions already asked and where answers were saved. |
| `AI/decisions.md` | Decisions, fixes, commits, and reasons. |
| `AI/commit.md` | Branch commit/reference notes. |
| `AI/agent-workflow.md` | AI-agent behavior rules. |
| `AI/sunnypilot.md` | This authoritative working map. |
| `AI/Omniscient/` | Generated repository map, file catalog, architecture docs, indexes, validation notes. |
| `AI/understand-anything/` | Understand Anything graph/dashboard data. |
| `AI/repomix.md` | Large bundled repo archive. Use targeted search only. |
| `AI/MX415_PIPELINE.md` | Camera pipeline notes for IMX415/RK3588. |

## 14. Orange Pi 5 / RK3588 Working Areas

For this branch, these are the practical areas to understand first.

### Camera path

```text
tools/webcam/camerad.py
  -> /dev/videoX
  -> CameraMJPG / OpenCV/PyAV path
  -> VisionIPC buffers
  -> roadCameraState / driverCameraState / wideRoadCameraState
```

Important files:

- `tools/webcam/camerad.py`
- `tools/webcam/camera.py`
- `common/transformations/camera.py`
- `common/transformations/model.py`
- `system/manager/process_config.py`
- `cereal/services.py`

### Model path

```text
VisionIPC frames
  -> sunnypilot/modeld_v2/modeld.py
  -> OpenCL image transform
  -> Tinygrad or ONNX runner
  -> parsed model outputs
  -> modelV2 / drivingModelData / cameraOdometry
```

Important files:

- `sunnypilot/modeld_v2/modeld.py`
- `sunnypilot/modeld_v2/model_runner.py`
- `sunnypilot/modeld_v2/runners/tinygrad_helpers.py`
- `sunnypilot/modeld_v2/fill_model_msg.py`
- `sunnypilot/modeld_v2/parse_model_outputs.py`
- `sunnypilot/models/helpers.py`

### Localization/calibration path

```text
cameraOdometry + carState + sensors/GPS when available
  -> locationd / calibrationd / paramsd / torqued
  -> livePose / liveCalibration / liveParameters / liveTorqueParameters
```

Important files:

- `selfdrive/locationd/locationd.py`
- `selfdrive/locationd/calibrationd.py`
- `selfdrive/locationd/paramsd.py`
- `selfdrive/locationd/torqued.py`

### Controls path

```text
modelV2 + radarState + carState + liveParameters + liveTorqueParameters
  -> plannerd/radard
  -> controlsd
  -> carControl
  -> pandad
```

Important files:

- `selfdrive/controls/plannerd.py`
- `selfdrive/controls/radard.py`
- `selfdrive/controls/controlsd.py`
- `selfdrive/controls/lib/`
- `sunnypilot/selfdrive/controls/lib/`
- `selfdrive/pandad/pandad.py`

### UI path

```text
ui process
  -> reads messages and params
  -> offroad/onroad Qt screens
  -> camera/model path rendering
  -> settings and alerts
```

Important files:

- `selfdrive/ui/ui.cc`
- `selfdrive/ui/qt/offroad/`
- `selfdrive/ui/qt/onroad/`
- `selfdrive/ui/sunnypilot/`

## 15. Message Architecture

Core message flow:

```text
Camera
  -> roadCameraState / driverCameraState / wideRoadCameraState
  -> VisionIPC frames

modeld
  -> modelV2 / drivingModelData / cameraOdometry

plannerd
  -> longitudinalPlan / driverAssistance / longitudinalPlanSP

controlsd
  -> carControl / controlsState / carControlSP

selfdrived
  -> selfdriveState / onroadEvents / selfdriveStateSP / onroadEventsSP

card
  -> carState / carParams / carOutput / carParamsSP / sendcan / liveTracks

locationd/calibrationd/paramsd/torqued
  -> livePose / liveCalibration / liveParameters / liveTorqueParameters
```

Key service frequencies from current `cereal/services.py`:

| Service | Frequency |
|---|---:|
| `carState` | 100 Hz |
| `carControl` | 100 Hz |
| `controlsState` | 100 Hz |
| `selfdriveState` | 50 Hz |
| `roadCameraState` | 20 Hz |
| `driverCameraState` | 20 Hz |
| `wideRoadCameraState` | 20 Hz |
| `driverStateV2` | 20 Hz |
| `driverMonitoringState` | 20 Hz |
| `modelV2` | 10 Hz |
| `drivingModelData` | 10 Hz |
| `cameraOdometry` | 10 Hz |
| `longitudinalPlan` | 10 Hz |
| `driverAssistance` | 10 Hz |
| `livePose` | 10 Hz |
| `liveParameters` | 10 Hz |
| `liveCalibration` | 2 Hz |
| `liveTorqueParameters` | 2 Hz |

Note: if older notes say `modelV2` is 20 Hz, that is not true in this current checkout. Current `cereal/services.py` registers `modelV2` at 10 Hz.

Important params:

| Param | Role |
|---|---|
| `CarParams` | Base car params. Cleared on manager/onroad transitions according to param key flags. |
| `CarParamsSP` | sunnypilot car params. |
| `ModelManager_ActiveBundle` | Active model bundle capnp bytes. |
| `ModelRunnerTypeCache` | Cached runner type string/int. |
| `Mads` | MADS master toggle. |
| `MadsMainCruiseAllowed` | MADS main-cruise permission. |
| `NeuralNetworkLateralControl` | NNLC toggle. |
| `AutoLaneChangeTimer` | Auto lane-change timer setting when available. |
| `QuietMode` | Quiet mode setting. |
| `LocationFilterInitialState` | Location filter seed state. |
| `LiveTorqueParameters` | Persistent learned torque params. |

Custom message file:

```text
cereal/custom.capnp
```

Important sunnypilot custom messages include:

- `ModularAssistiveDrivingSystem`
- `SelfdriveStateSP`
- `ModelManagerSP`
- `CarParamsSP`
- `OnroadEventSP`

## 16. Quick Reference Card

Camera pipeline:

```text
tools/webcam/camera.py              -> CameraMJPG / Camera classes
tools/webcam/camerad.py             -> Camerad + VisionIPC server
common/transformations/camera.py    -> intrinsics, DEVICE_CAMERAS
```

Modeld:

```text
selfdrive/modeld/modeld.py          -> stock modeld, Runner.stock
sunnypilot/modeld_v2/modeld.py      -> sunnypilot Tinygrad/ONNX modeld, Runner.tinygrad
sunnypilot/modeld_v2/model_runner.py -> ModelRunner ABC, TinygradRunner, ONNXRunner
sunnypilot/models/helpers.py        -> get_active_bundle(), get_active_model_runner()
```

Controls:

```text
selfdrive/selfdrived/selfdrived.py  -> state machine, events, MADS integration
selfdrive/controls/controlsd.py     -> lateral/longitudinal actuator control
selfdrive/controls/plannerd.py      -> trajectory/longitudinal planning
selfdrive/car/card.py               -> car/CAN interface orchestration
```

Location:

```text
selfdrive/locationd/locationd.py    -> livePose, Kalman/filter path, current no-direct-IMU behavior
selfdrive/locationd/calibrationd.py -> liveCalibration
selfdrive/locationd/paramsd.py      -> liveParameters
selfdrive/locationd/torqued.py      -> liveTorqueParameters
```

Process management:

```text
system/manager/process_config.py    -> process table, USE_WEBCAM/NO_DM/model runner gates
system/manager/manager.py           -> process startup, params init, process lifecycle
```

Messages:

```text
cereal/log.capnp                    -> base openpilot messages
cereal/custom.capnp                 -> sunnypilot custom messages
cereal/services.py                  -> service frequencies and logging decimation
```

Params:

```text
common/params_keys.h                -> param keys and flags
common/params.py                    -> Python param access
common/params.cc/.h                 -> native param access
```

## 17. How To Use This File

Use this file first when asking:

- What does this folder do?
- Where should I look for camera/model/control/UI issues?
- Which files own a feature?
- What should an AI agent inspect before changing code?

Then use the deeper Omniscient files for exhaustive inventories and exact file lists.

Do not use this file as proof that runtime behavior works on Orange Pi 5 hardware. It explains repository structure and expected wiring. Hardware validation still needs target-board testing.
## 2026-06-28 RKNN Modeld Status

The RK3588 modeld path now defaults to:

```text
OPENPILOT_MODELD_BACKEND=rknn
RKNN_PREPROCESS_BACKEND=cpp_remap
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
RKNN_VISION_LAYOUT=nhwc
RKNN_INPUT_DTYPE=float16
```

`cpp_remap` keeps the existing model parser and cereal publish path, but replaces
the expensive per-pixel C++ homography math with cached remap tables. Live Orange
Pi timing measured `29.255 ms` average for preprocess + vision + policy.

The downstream sunnypilot/OpenPilot message chain is unchanged:

```text
modeld -> modelV2/drivingModelData/cameraOdometry -> planner/control/UI consumers
```
