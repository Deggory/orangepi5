# Orange Pi 5 Sunnypilot RKNN Roadmap

Goal: make this sunnypilot checkout work on Orange Pi 5 / RK3588 with one IMX415 road camera and RKNN NPU inference for the driving vision and driving policy models.

> **2026-07-03 status:** This roadmap is now a historical/research reference,
> not the first-read plan. Start with `AI/PORTING_GUIDE.md`, then
> `AI/current.md`, `AI/pipeline.md`, and `AI/Omniscient/pipeline.md`. The active
> runtime uses `/dev/video11` IMX415 V4L2 NV12, copy-first VisionIPC, FP16
> `_rk3588.rknn` split vision/policy artifacts, C++ pack, all-core vision/core0
> policy, RKNN GC disabled, A76 taskset pinning, and performance-lock support.
> Live lean timing after hardening is p50 `45.164 ms`, p99 `50.778 ms`,
> max `51.396 ms`, over60/over70 `0`.

This roadmap intentionally keeps each outside GitHub repo's ideas separate. Do not merge external repo designs into one blended plan until each repo has been reviewed on its own.

## Target Scope

In scope:

- Orange Pi 5 / RK3588 or RK3588S.
- Single IMX415 camera as `roadCameraState`.
- One road camera path only.
- Driving vision model as `driving_vision.rknn`.
- Driving policy model as `driving_policy.rknn`.
- RKNNLite runtime on the RK3588 NPU.
- Existing sunnypilot parser, message filling, planner, controls and UI flow where possible.

Out of scope for the first working target:

- Wide road camera.
- Driver camera.
- Stereo camera.
- Side cameras.
- AX650N, Hailo or other external accelerators.
- YOLO, segmentation, pothole, license-plate, depth or hazard models.
- BrownPanda vehicle framework changes.
- Multi-camera fusion.

## Current Local Repo Baseline

Useful current files:

- `system/manager/process_config.py`
- `tools/webcam/camerad.py`
- `sunnypilot/modeld_v2/modeld.py`
- `sunnypilot/modeld_v2/model_runner.py`
- `sunnypilot/modeld_v2/parse_model_outputs.py`
- `sunnypilot/modeld_v2/fill_model_msg.py`
- `common/transformations/camera.py`
- `common/transformations/model.py`

Current local model situation:

- `sunnypilot/modeld_v2/model_runner.py` has `TinygradRunner` and `ONNXRunner`.
- It does not yet have an RKNN runner.
- `sunnypilot/modeld_v2/modeld.py` selects `TinygradRunner()` on TICI and `ONNXRunner()` otherwise.
- On a normal Orange Pi 5 without a new hardware class, this checkout still behaves like PC/non-TICI for model selection.
- Existing memory says the natural RK3588 hook is the model runner boundary, not a full rewrite of `modeld`.

## External Repo 1: Deggory/enhancedopenpilot

Source:

- Repository: https://github.com/Deggory/enhancedopenpilot.git
- Default branch reviewed: `dev/main`
- Local review method: targeted GitHub/tree inspection and shallow blobless clone into `/tmp/enhancedopenpilot`.

### What This Repo Is

Deggory's repo is an RK3588-focused openpilot fork with broader goals than ours.

It includes:

- RK3588 / RK3588S hardware support.
- BrownPanda vehicle framework.
- Multi-camera topology.
- RKNN model conversion tools.
- RKNNLite runtime wrappers.
- `driving_vision.rknn` and `driving_policy.rknn` model files.
- RK3588 camera, RGA, NPU, performance and hardware abstraction modules.

Its README describes a 6-camera topology and BrownPanda support. For our roadmap, those parts are reference only and should not be copied into the first target.

### Deggory Ideas To Keep Separate

#### Idea 1: Split Vision And Policy RKNN Models

Relevant paths:

- `selfdrive/modeld/models/driving_vision.rknn`
- `selfdrive/modeld/models/driving_policy.rknn`
- `selfdrive/modeld/vision/driving_vision_rknn.py`
- `selfdrive/modeld/vision/driving_policy_rknn.py`
- `selfdrive/modeld/runners/rknn_runner.py`

Pattern:

- Load `driving_vision.rknn` with `RKNNLite`.
- Load `driving_policy.rknn` with `RKNNLite`.
- Run vision first.
- Parse vision output to get `hidden_state`.
- Feed `hidden_state` into the policy model through `features_buffer`.
- Parse policy output.
- Merge vision and policy parsed outputs before calling the existing message fill path.

Why this matters for us:

- This matches our goal exactly: only vision and policy RKNN models.
- It avoids trying to convert or run the full combined ONNX path directly.
- It gives us a clean RKNN runner shape to adapt into `sunnypilot/modeld_v2/model_runner.py`.

Do not copy blindly:

- Deggory's wrapper sorts input dictionary keys before inference in the simple per-model wrappers. For our runner, input order must come from metadata or RKNN export order, not alphabetical sorting unless proven identical.
- Deggory's general `RKNNRunner` has a default input key list containing both vision and policy inputs. For our design, keep vision and policy input orders separate.

#### Idea 2: RKNN Conversion Pipeline

Relevant paths:

- `tools/rknn/README.md`
- `tools/rknn/QUICKSTART.md`
- `tools/rknn/scripts/convert_all.py`
- `tools/rknn/scripts/1_simplify_onnx.py`
- `tools/rknn/scripts/2_downgrade_opset.py`
- `tools/rknn/scripts/3_fix_vision_inputs.py`
- `tools/rknn/scripts/4_convert_to_rknn.py`
- `tools/rknn/dataset/vision_dataset.txt`
- `tools/rknn/dataset/policy_dataset.txt`

Pattern:

```text
ONNX
  -> simplify
  -> downgrade opset to 14 when needed
  -> fix vision inputs when UINT8 causes RKNN trouble
  -> RKNN build for target_platform='rk3588'
  -> export .rknn
```

Useful conversion settings from Deggory:

- `target_platform='rk3588'`
- `optimization_level=3`
- optional INT8 quantization with calibration dataset
- vision dataset uses image input arrays
- policy dataset uses desire, traffic convention, lateral control, previous curvature and features buffer arrays

Why this matters for us:

- We need a repeatable path to create `driving_vision.rknn` and `driving_policy.rknn` from the sunnypilot/OpenPilot ONNX files.
- We need calibration datasets that match the exact input names and shapes of our models.

Do not copy blindly:

- Conversion scripts may encode assumptions about input names such as `img` and `big_img`.
- Our current `sunnypilot/modeld_v2` metadata may use names such as `input_imgs`, `big_input_imgs`, `desire`, `traffic_convention`, `lateral_control_params`, `prev_desired_curv` or `features_buffer`.
- Every converted RKNN must be validated against ONNX/Tinygrad outputs before driving use.

#### Idea 3: RKNNLite Runtime Shape

Relevant path:

- `common/hardware/rk3588/npu.py`

Pattern:

```text
RKNNLite()
  -> load_rknn(model_path)
  -> init_runtime(core_mask=...)
  -> inference(inputs=[...])
  -> release()
```

NPU core mask idea:

- `0`, `1`, `2`
- `0,1`
- `0,1,2`
- `all`

Why this matters for us:

- Keep our first RKNN runtime small.
- Do not start with a complex NPU scheduler.
- One `RKNNLite` instance for vision and one for policy is enough for the first target.

Do not copy blindly:

- Do not add a large compute-pool abstraction at first.
- Do not add AX650N or multi-accelerator routing.
- Do not hide failures. If RKNN load/init/inference fails, fail clearly and fall back only if an explicit fallback mode is enabled.

#### Idea 4: RK3588 Hardware Class

Relevant paths:

- `common/hardware/rk3588/hardware.py`
- `common/hardware/rk3588/performance_policy.py`
- `common/hardware/rk3588/config.py`
- `common/hardware/rk3588/core.py`

Pattern:

- Add an `RK3588Hardware` platform class.
- Detect RK3588 variant.
- Expose `get_device_type()` as `rk3588`.
- Add CPU/governor/fan/thermal handling.
- Add camera defaults through environment-variable overrides.

Why this matters for us:

- Our current checkout has no `RK3588Hardware` class.
- Without hardware detection, Orange Pi 5 may still take PC/non-TICI paths.
- A minimal RK3588 hardware class may be needed for clean process enabling and model runner selection.

Do not copy blindly:

- Deggory defaults include OX03C10, wide camera and stereo camera assumptions.
- Our first target should set one IMX415 road camera only.
- Do not introduce BrownPanda or unrelated hardware controls as part of the RKNN model milestone.

#### Idea 5: IMX415 Camera References

Relevant paths:

- `common/hardware/rk3588/camera/sensors/imx415.py`
- `system/camerad/sensors/imx415.cc`

Pattern:

- IMX415 is treated as a supported RK3588 camera sensor.
- Native sensor file sets image sensor type, 1920x1080 dimensions, exposure limits and I2C address `0x1A`.
- Python sensor HAL file records supported `1920x1080` and `1280x720` modes.

Why this matters for us:

- This confirms IMX415 is a reasonable road-camera target.
- For our first working path, validate the kernel/V4L2 mode directly and publish only the road stream.

Do not copy blindly:

- Deggory includes multi-camera and stereo assumptions.
- The Python IMX415 file is partly conceptual/simulated; register writes are commented in places.
- Our camera path should be validated against the actual Orange Pi 5 kernel device, likely with `v4l2-ctl`, before deeper integration.

#### Idea 6: Modeld Integration Pattern

Relevant path:

- `selfdrive/modeld/modeld.py`

Pattern:

- `modeld` requires RK3588 hardware.
- It loads `driving_vision.rknn` and `driving_policy.rknn`.
- It keeps existing model output parsing and message publishing.
- It runs `config_realtime_process(BIG_CORES, 54)`.
- It uses single-camera mode by assigning the extra buffer to the main buffer when no wide road stream exists.

Why this matters for us:

- The split-RKNN flow can map into our existing `sunnypilot/modeld_v2` runner boundary.
- The single-camera fallback is relevant to our IMX415-only target.

Do not copy blindly:

- Deggory's modeld does CPU OpenCV NV12 to BGR/YUV resize inside the model path. That is acceptable for bring-up but not the final low-latency path.
- Our first milestone can tolerate copy-first correctness. Later milestones should move resize/color work to existing OpenCL/RGA/VisionIPC path.
- Deggory subscribes to `liveDelay`, which may not exist in this checkout. Do not add that dependency without verifying cereal services.

### Deggory Adoption Plan For This Repo

Phase 1: preserve our current architecture.

- Keep `sunnypilot/modeld_v2/modeld.py`.
- Add `RKNNRunner` or `SplitRKNNRunner` inside `sunnypilot/modeld_v2/model_runner.py`.
- Select RKNN runner only on explicit Orange Pi/RK3588 mode.
- Keep ONNX/Tinygrad fallback available for bench comparison.

Phase 2: add model artifacts and conversion tooling.

- Add expected paths:
  - `sunnypilot/modeld_v2/models/driving_vision.rknn`
  - `sunnypilot/modeld_v2/models/driving_policy.rknn`
- Add conversion docs/scripts under an internal RKNN tools folder.
- Generate calibration datasets from real model inputs.
- Validate RKNN outputs against current ONNX/Tinygrad outputs.

Phase 3: single IMX415 road camera.

- Force one road stream only.
- Validate `/dev/video*` IMX415 format and FPS before sunnypilot launch.
- Publish `roadCameraState`.
- Ignore wide, driver, stereo and side cameras.

Phase 4: performance and safety gates.

- Add root-owned boot frequency policy for CPU/NPU/DMC.
- Add `rk3588_health_check.sh`.
- Log camera, transform, vision RKNN, policy RKNN, parse and publish timing.
- Fail closed if camera FPS, RKNN load, thermal or frequency checks fail.

## External Repo 2: Deggory/openpilot-EXO-

Source:

- Repository: https://github.com/Deggory/openpilot-EXO-.git
- Default branch reviewed: `EOP10`
- Local review method: targeted GitHub/tree inspection and shallow blobless clone into `/tmp/openpilot-EXO-`.

### What This Repo Is

`openpilot-EXO-` is another EOP fork for Rockchip platforms. Its README describes RK3588/RK3576 support. Compared with `enhancedopenpilot`, this repo is more focused on platform plumbing:

- `system/hardware/rk3588/`
- `system/v4l2d/`
- `system/inferenced/`
- `selfdrive/modeld/runners/rknn_runner.py`
- `selfdrive/modeld/runners/rknn_platform.py`
- `tools/convert_models_to_rknn.py`
- `tools/systemd/openpilot-rk3588.service`
- `models/MODEL_MANIFEST.md`

It still contains many out-of-scope ideas for our first target: RK3576, side cameras, stereo, gridd, monod, Hailo, UVC side/rear cameras and multi-camera topology. Keep those separate.

### EXO Ideas To Keep Separate

#### Idea 1: Centralized Inference HAL

Relevant paths:

- `system/inferenced/rockchip_npu.py`
- `selfdrive/modeld/runners/rknn_runner.py`
- `selfdrive/modeld/modeld.py`
- `system/manager/process_config.py`

Pattern:

- `inferenced` owns hardware inference backends.
- `modeld` does not call `RKNNLite` directly.
- `modeld` uses an `InferenceClient`.
- The NPU backend loads RKNN models by name.
- The NPU backend supports real RKNNLite on target and mock mode on dev PC.

Why this matters for us:

- This is a cleaner long-term architecture than each daemon owning RKNNLite directly.
- It gives a testable PC fallback/mocking story.
- It could let future model daemons share health stats and inference telemetry.

Do not copy blindly:

- For the first working IMX415 target, direct RKNNLite may be simpler.
- A central `inferenced` daemon adds process lifecycle, API and failure-mode complexity.
- If adopted, make it a later architecture phase after the basic split-RKNN runner works.

#### Idea 2: Model Path Resolution And Manifest

Relevant paths:

- `selfdrive/modeld/modeld.py`
- `models/MODEL_MANIFEST.md`

Pattern:

- Prefer model files from deployment paths such as `/data/openpilot/models`.
- Keep model artifacts out of git.
- Record expected model files and checksums in a manifest.
- Distinguish RKNN output files from ONNX source files:
  - `rknn/driving_vision.rknn`
  - `rknn/driving_policy.rknn`
  - `onnx/driving_vision.onnx`
  - `onnx/driving_policy.onnx`

Why this matters for us:

- RKNN model binaries can be large and board/runtime specific.
- A manifest with checksums is safer than silently loading whatever file exists.
- This supports repeatable deployment to the Orange Pi 5.

Do not copy blindly:

- EXO's manifest includes Hailo and extra ONNX models. Our first manifest should include only vision and policy RKNN/ONNX files.
- Do not depend on an internal CDN unless we actually have one.

#### Idea 3: RKNN Conversion Script

Relevant path:

- `tools/convert_models_to_rknn.py`

Pattern:

- Convert exactly the two driving models:
  - `driving_vision.onnx` -> `driving_vision.rknn`
  - `driving_policy.onnx` -> `driving_policy.rknn`
- Target platform can be `rk3588` or `rk3576`.
- Output can go to `/data/models` or local test model paths.
- Uses FP16/no quantization in this script for better accuracy.

Why this matters for us:

- This is closer to our desired first scope than the broad conversion toolkit in repo 1.
- It is a simple place to start a repo-local converter for only vision and policy.

Do not copy blindly:

- EXO's vision input size list uses `[1, 3, 256, 512]`, which may not match our current metadata path.
- Our local model metadata has image tensors such as `input_imgs` / `big_input_imgs`; verify exact model inputs before conversion.
- Decide FP16 first for parity, then INT8 later only after calibration and output validation.

#### Idea 4: Platform-Aware NPU Core Allocation

Relevant path:

- `selfdrive/modeld/runners/rknn_platform.py`

Pattern:

- Detect Rockchip platform from `/proc/device-tree/compatible`.
- RK3588/RK3588S2 has three NPU cores.
- RK3576 has two NPU cores.
- Allocate model tasks to NPU core masks.
- Validate masks so nonexistent cores are not used on smaller platforms.

Why this matters for us:

- Orange Pi 5 / RK3588 can use NPU core masks intentionally.
- Our first target can keep it simple: run vision and policy with `all` or explicit masks, then measure.
- Later, we can pin vision/policy to specific NPU cores if contention appears.

Do not copy blindly:

- EXO's allocation map includes stereod, monod, YOLO, PP-LiteSeg, autospeed and other tasks. These are out of scope.
- For our first milestone, only define allocation for `driving_vision` and `driving_policy`.

#### Idea 5: V4L2 Daemon And Dynamic Camera Discovery

Relevant paths:

- `system/v4l2d/README.md`
- `system/v4l2d/camera_hal.py`
- `system/manager/process_config.py`

Pattern:

- Use a Python `v4l2d` process for camera capture.
- Use dynamic sensor-aware discovery instead of trusting `/dev/videoN` numbering.
- Publish frames over VisionIPC.
- Use camera HAL driver selection by sensor name.

Why this matters for us:

- Our IMX415 road-camera path is intentionally `/dev/video11` for this hardware plan.
- A small discovery or udev layer is valuable only if it confirms/stabilizes `/dev/video11` as the IMX415 road-camera target.
- We can adapt the principle even if we keep our current `tools/webcam/camerad.py` path for first bring-up.

Do not copy blindly:

- EXO's `v4l2d` docs target road, wide, stereo, tele and side cameras.
- The shown HAL handles `OX03C10`, `GC4653` and generic UVC, not IMX415 directly in the snippet reviewed.
- Our first daemon should publish one IMX415 road stream only.

#### Idea 6: RK3588 Deployment Environment

Relevant paths:

- `system/hardware/rk3588/config/99-rockchip-rk3588-env.sh`
- `system/hardware/rk3588/config/openpilot.service`
- `tools/systemd/openpilot-rk3588.service`
- `system/hardware/rk3588/config/npu_powerctrl.sh`

Pattern:

- Source a Rockchip environment file before starting openpilot.
- Set RKNN runtime library paths through `LD_LIBRARY_PATH`.
- Wait for a camera symlink such as `/dev/video-camera0` before starting.
- Run a root-owned systemd service with `OPENPILOT_PREFIX=rk3588`.
- Provide an NPU power-control script for suspend/resume/status.

Why this matters for us:

- This directly fills gaps from the Orange Pi guide audit: boot service, environment setup, camera readiness and NPU power control.
- The service pattern can become our first root-owned launch wrapper.

Do not copy blindly:

- EXO service waits for `/dev/video-camera0`; our IMX415 symlink/name may differ.
- Our required baseline remains `/dev/video11`; any symlink should be a convenience wrapper around the same IMX415 device.
- EXO resource limits assume its own memory target. Validate for our Orange Pi 5 RAM size.
- `npu_powerctrl.sh` uses platform-specific paths/binaries; treat it as a pattern, not guaranteed Orange Pi behavior.

### EXO Adoption Plan For This Repo

Phase 1: use the deployment ideas.

- Add a project-local RK3588 environment/runbook section.
- Add a model manifest for only:
  - `driving_vision.onnx`
  - `driving_policy.onnx`
  - `driving_vision.rknn`
  - `driving_policy.rknn`
- Add a root-owned systemd example that waits for the actual IMX415 camera symlink.

Phase 2: use the simple converter idea.

- Create or adapt a conversion script that only handles vision and policy.
- Start with FP16/no quantization for parity.
- Add INT8 calibration only after correctness and latency baselines exist.

Phase 3: decide direct runner versus HAL.

- Compare repo 1 direct `RKNNLite` runner with EXO centralized `inferenced` HAL.
- For first bench milestone, prefer the smallest path that runs.
- For production cleanup, consider `inferenced` if shared telemetry and mock testing are worth the extra daemon.

Phase 4: dynamic camera discovery.

- Keep `/dev/video11` as the required IMX415 road-camera node; optional discovery/udev work should verify and stabilize that target.
- Keep only one road camera stream.
- Do not import EXO's multi-camera `v4l2d` topology unless the single-camera path is already stable.

## External Repo 3: cwal1220/openpilot_rk3588

Source:

- Repository: https://github.com/cwal1220/openpilot_rk3588
- Branch reviewed: `codex/rk3588-orangepi5-port`
- User specifically requested this branch, not `master`.
- Local review method: targeted GitHub/tree inspection and shallow blobless clone into `/tmp/openpilot_rk3588`.

### What This Repo Is

This branch is a concrete Orange Pi 5 / RK3588 porting branch with real RKNN conversion artifacts, docs, smoke-test scripts and validation notes.

It is the most directly relevant repo so far for the first bench milestone because it already targets:

- Orange Pi 5 / RK3588.
- Armbian Ubuntu 24.04.
- Linux 6.1 vendor kernel.
- USB webcam / road-camera style bring-up.
- `driving_vision_rk3588.rknn`.
- `driving_policy_rk3588.rknn`.
- RKNNLite `2.3.2`.
- `librknnrt.so`.
- Live UI overlay validation.

### cwal1220 Ideas To Keep Separate

#### Idea 1: Conservative PC-Mode First, Then Native RK3588

Relevant paths:

- `docs/rk3588_orangepi5_porting_plan.md`
- `system/hardware/rk3588/hardware.py`

Pattern:

- Do not pretend Orange Pi 5 is TICI.
- Start in PC-compatible mode.
- Use `USE_WEBCAM=1` first.
- Keep native RK camera, MPP encoding, IMU/GNSS and deeper RK hardware support as later milestones.
- Add a minimal RK3588 hardware identity for thermal reporting without triggering TICI-specific behavior.

Why this matters for us:

- This matches our safest bring-up order.
- It avoids breaking model/camera dictionaries by adding a new device type too early.
- It gives a staged path: build -> PC-mode manager -> webcam roadcam -> RKNN modeld -> native camera later.

Do not copy blindly:

- Our first target uses IMX415 road camera, not necessarily USB webcam forever.
- PC-mode is a bring-up step, not the final architecture.

#### Idea 2: RKNN Conversion Findings From Real Orange Pi 5 Work

Relevant paths:

- `docs/rk3588_npu_rknn_plan.md`
- `tools/rk3588/convert_model_to_rknn.py`
- `selfdrive/modeld/models/driving_vision_rk3588.onnx`
- `selfdrive/modeld/models/driving_vision_rk3588.rknn`
- `selfdrive/modeld/models/driving_policy_rk3588.onnx`
- `selfdrive/modeld/models/driving_policy_rk3588.rknn`

Pattern and findings:

- RKNN Toolkit2 `2.3.2` was used.
- RKNNLite runtime `2.3.2` was used.
- Kernel driver reported `rknpu 0.9.8`.
- NPU render node was `/dev/dri/by-path/platform-fdab0000.npu-render`.
- `driving_vision.onnx` and `driving_policy.onnx` were converted into RK3588-specific ONNX and RKNN files.
- Required graph changes included:
  - ONNX opset lowered from `20` to `19`.
  - `Gelu(approximate="tanh")` rewritten into primitive ops.
  - vision graph input changed from `UINT8` to `FLOAT16` because RKNN build failed with `Not Support Dtype: 2`.

Measured standalone random-input NPU timings:

- `driving_vision_rk3588.rknn`: about `0.028 s`.
- `driving_policy_rk3588.rknn`: about `0.0043 s`.
- combined raw model time: about `0.032 s`.

Why this matters for us:

- This is direct evidence that the split vision/policy RKNN path can run on Orange Pi 5.
- It gives exact conversion pitfalls we should expect.
- It gives initial latency targets for raw model runtime.

Do not copy blindly:

- Model artifacts may be branch/version specific.
- We must verify our checkout's ONNX models, metadata, input names and output slices before reusing any artifact.
- The policy RKNN still showed instability in some live cases, so validation is mandatory.

#### Idea 3: Actual Model Shapes And Output Slices

Relevant path:

- `docs/rk3588_npu_rknn_plan.md`

Recorded model structure:

`driving_vision.onnx`:

- inputs:
  - `img`: `(1, 12, 128, 256)`
  - `big_img`: `(1, 12, 128, 256)`
- output:
  - `outputs`: `(1, 1576)`
- important slices:
  - `meta`: `0:55`
  - `desire_pred`: `55:87`
  - `pose`: `87:99`
  - `wide_from_device_euler`: `99:105`
  - `road_transform`: `105:117`
  - `lane_lines`: `117:645`
  - `road_edges`: `653:917`
  - `lead`: `917:1061`
  - `hidden_state`: `1064:1576`

`driving_policy.onnx`:

- inputs:
  - `desire_pulse`: `(1, 25, 8)`
  - `traffic_convention`: `(1, 2)`
  - `features_buffer`: `(1, 25, 512)`
- output:
  - `outputs`: `(1, 1000)`
- important slices:
  - `plan`: `0:990`
  - `desire_state`: `990:998`

Why this matters for us:

- These shapes are more concrete than the generic RKNN notes in repo 1 and repo 2.
- They should be compared against our local `sunnypilot/modeld_v2` metadata before implementation.

#### Idea 4: Env-Gated RKNN Backend In `modeld`

Relevant path:

- `selfdrive/modeld/modeld.py`

Pattern:

- Use `OPENPILOT_MODELD_BACKEND=rknn` to enable RKNN.
- Keep tinygrad as default.
- Load RKNN model paths from env overrides:
  - `MODELD_VISION_RKNN_PATH`
  - `MODELD_POLICY_RKNN_PATH`
- Support NPU core mask envs:
  - `RKNN_CORE_MASK`
  - `RKNN_VISION_CORE_MASK`
  - `RKNN_POLICY_CORE_MASK`
- Current measured default for first Orange Pi 5 implementation:
  - `RKNN_VISION_CORE_MASK=NPU_CORE_0`
  - `RKNN_POLICY_CORE_MASK=NPU_CORE_0`
- Support vision layout env:
  - `MODELD_VISION_RKNN_INPUT_LAYOUT`
  - `MODELD_WARP_OUTPUT_LAYOUT`
- Support policy mode:
  - `MODELD_POLICY_BACKEND=auto|rknn|tinygrad`

Why this matters for us:

- Env-gating is ideal for first bring-up because it keeps fallback paths alive.
- It lets us test RKNN without deleting ONNX/Tinygrad behavior.
- It supports quick A/B runs on the board.

Do not copy blindly:

- This implementation modifies stock `selfdrive/modeld`, while our current repo has a useful `sunnypilot/modeld_v2/model_runner.py` boundary.
- For our codebase, the same idea should become an RKNN runner/backend behind the existing runner interface where possible.

#### Idea 5: Policy RKNN Instability And Fallback

Relevant paths:

- `docs/rk3588_npu_rknn_plan.md`
- `selfdrive/modeld/modeld.py`

Finding:

- Vision RKNN was close to ONNX reference.
- Policy RKNN could produce non-finite or huge values in live tests.
- Tinygrad policy output stayed finite, confirming policy input queue/order was likely valid.
- Default `MODELD_POLICY_BACKEND=auto` runs policy on NPU first and falls back to tinygrad if RKNN output is non-finite.

Why this matters for us:

- Do not assume both RKNN models are equally stable.
- First safe milestone can be:
  - RKNN vision + tinygrad policy fallback, or
  - RKNN vision + RKNN policy only after finite/parity validation.

Do not copy blindly:

- A silent fallback can hide bad model correctness. If used, log every fallback and count them in validation.

#### Idea 6: Webcam NV12 Layout And Camera Intrinsics Fix

Relevant paths:

- `docs/rk3588_overlay_preprocess_analysis.md`
- `selfdrive/modeld/helpers.py`
- `common/transformations/camera.py`

Finding:

- Webcam 1280x720 NV12 buffer was tight:
  - `1280 * 720 * 3 / 2 = 1382400 bytes`
- `modeld` was using Qualcomm/VENUS padded NV12 layout:
  - `size=2220032`
- This caused UV offset/preprocessing corruption.
- `pc/unknown` camera config used simulator/TICI AR0231 intrinsics:
  - `1928x1208`, focal `2648`
- For webcam/video input, that caused bad warp, clipping and repeated lower image regions.

Fix pattern:

- Add `get_tight_nv12_info()`.
- Use tight NV12 when `USE_WEBCAM=1`.
- Add webcam-specific warp PKL naming.
- Override `DEVICE_CAMERAS[("pc", "unknown")]` from:
  - `WEBCAM_WIDTH`
  - `WEBCAM_HEIGHT`
  - `WEBCAM_FOCAL`
- Default webcam focal used: `910.0`.

Why this matters for us:

- This is a critical lesson for IMX415 too: camera buffer layout and intrinsics must match the actual sensor path.
- A correct RKNN model can look wrong if preprocessing is wrong.
- For IMX415, we must identify exact NV12 stride/layout and calibrate focal/FOV rather than relying on `pc/unknown`.

#### Idea 7: Validation Tools And Parity Metrics

Relevant paths:

- `tools/rk3588/probe_rknn_model.py`
- `tools/rk3588/compare_onnx_rknn_video.py`
- `tools/rk3588/compare_hidden_onnx_rknn_video.py`
- `tools/rk3588/compare_policy_intermediate_rknn_video.py`
- `tools/rk3588/dump_model_preprocess_video.py`

Pattern:

- Probe each RKNN model with metadata-derived random inputs.
- Compare ONNX and RKNN outputs on real video samples.
- Track:
  - MAE
  - relative MAE
  - correlation
  - cosine similarity
  - finite ratio
- Dump model preprocessing inputs to images and `.npz` files.

Useful recorded parity:

- Vision full output correlation around `0.9999`.
- Vision hidden_state correlation around `0.997`.
- Policy output correlation around `0.9999` in video sample comparison.

Why this matters for us:

- This is the validation toolchain we should emulate before live testing.
- Parity checks should be a gate before any road or control validation.

#### Idea 8: Fresh Setup Runbook And Smoke Runner

Relevant paths:

- `docs/rk3588_orangepi5_fresh_setup_runbook.md`
- `tools/rk3588/run_live_webcam_rknn.py`

Pattern:

- Clone exact branch.
- Pull RK3588 LFS artifacts separately.
- Install Python env with `uv`.
- Install `rknn_toolkit_lite2-2.3.2` aarch64 wheel.
- Apply `tools/rk3588/tinygrad_rk3588.patch`.
- Build with `env -u DEBUG scons -j2`.
- Generate or copy webcam NHWC warp PKL.
- Run a small process set:
  - `webcamerad`
  - `ui`
  - `soundd`
  - `modeld`
  - `calibrationd`
  - `plannerd`

Validated webcam test:

- `/dev/video0`
- `1280x720`
- `MJPG`
- `20 FPS` camera capability
- test env used `WEBCAM_FPS=5`
- UI camera preview and green path overlay appeared.

Why this matters for us:

- This is an executable bench-smoke style we should keep.
- For our target, replace webcam assumptions with IMX415 roadcam assumptions once the IMX415 path is stable.

### cwal1220 Adoption Plan For This Repo

Phase 1: copy the validation discipline first.

- Add parity scripts or equivalent:
  - RKNN random-input probe.
  - ONNX vs RKNN video comparison.
  - preprocessing dump.
- Define pass/fail tolerances for vision output, hidden_state and policy output.

Phase 2: use env-gated backend for first implementation.

- Add RKNN backend behind current `sunnypilot/modeld_v2` runner boundary.
- Gate with env/param instead of making RKNN default immediately.
- Keep ONNX/Tinygrad fallback.

Phase 3: fix preprocessing before blaming RKNN.

- Validate IMX415 buffer size, stride, format and timestamps.
- Add IMX415-specific camera config/intrinsics instead of relying on `pc/unknown`.
- Generate a model warp artifact that matches IMX415 resolution/layout.

Phase 4: use live smoke runner style.

- Create a minimal Orange Pi smoke runner that starts only camera, UI, modeld and required planning/calibration processes.
- Publish minimal demo params only for bench validation.
- Log process liveness and model timing.

Phase 5: policy safety decision.

- Start with RKNN vision and policy fallback if policy RKNN is unstable.
- Promote RKNN policy only after finite output and ONNX parity are proven on representative data.

## External Repo 4: kommuai/bukapilot

Source:

- Repository: https://github.com/kommuai/bukapilot
- Branch reviewed: `18-6-26`
- Branch head when checked: `b03bc1a4603e4033a76effecd8118d6fdb6ab78d`
- User note: this is a production model branch that runs on-road.
- Focus requested: model folder and RKNN modeld path.

### What This Repo Is For Us

This repo is not an Orange Pi 5-specific port, but it is very valuable as a production RKNN modeld reference.

It shows how a road-running fork packages split driving models, chooses RKNN by default on RK-capable hardware, keeps tinygrad fallback, builds a C++/Cython RKNN runner, partitions NPU cores, and documents real RKNN correctness failures.

Keep this repo separate from the first three sources. Treat it as the production-hardening reference, not the first-copy implementation plan.

### bukapilot Production Model Folder Facts

Relevant paths:

- `selfdrive/modeld/models/README.md`
- `selfdrive/modeld/models/driving_vision.onnx`
- `selfdrive/modeld/models/driving_vision.rknn`
- `selfdrive/modeld/models/driving_policy.onnx`
- `selfdrive/modeld/models/driving_policy.rknn`
- `selfdrive/modeld/models/dmonitoring_model.onnx`
- `selfdrive/modeld/models/dmonitoring_model.rknn`
- `selfdrive/modeld/models/big_driving_vision.onnx`
- `selfdrive/modeld/models/big_driving_policy.onnx`

Model-folder lesson:

- Production keeps ONNX and RKNN artifacts side by side.
- Driving is split into vision and temporal policy, matching our target direction.
- DMonitoring and big model artifacts exist, but they are out of scope for the first Orange Pi 5 milestone.

### bukapilot Ideas To Keep Separate

#### Idea 1: RKNN Driving Model Default With Tinygrad Fallback

Relevant paths:

- `selfdrive/modeld/modeld.py`
- `docs/development/modeld_rknn.md`

Pattern:

- `driving_vision.rknn` and `driving_policy.rknn` are used when both files exist.
- `USE_RKNN=0` forces tinygrad fallback.
- `RKNN_VISION_MODEL` and `RKNN_POLICY_MODEL` can override artifact names.
- Inputs are cast to float16 before RKNN inference.

Why this matters for us:

- Our Orange Pi 5 backend should be env-gated first, not silently mandatory.
- Keep an ONNX/tinygrad fallback until validation says RKNN is trustworthy.
- Artifact names should be configurable so we can test `*_rk3588.rknn` variants without renaming production files.

#### Idea 2: Production C++/Cython RKNN Runner

Relevant paths:

- `selfdrive/modeld/runners/driving_rknn.py`
- `selfdrive/modeld/runners/driving_rknnmodel.cc`
- `selfdrive/modeld/runners/driving_rknnmodel.h`
- `selfdrive/modeld/runners/driving_rknnmodel_pyx.pyx`
- `selfdrive/modeld/SConscript`
- `third_party/rknpu/include/rknn_api.h`

Pattern:

- Python `RKNNLite` runner exists as a fallback/debug path.
- Production path prefers `DrivingRKNNRunnerCpp` from `driving_rknnmodel_pyx`.
- The C++ path:
  - loads one RKNN context per model
  - queries tensor attributes
  - caches input indices by name
  - converts `uint8` vision input to float16 with lookup tables
  - handles NCHW/NHWC conversion in the hot path
  - converts policy inputs to float16
  - uses preallocated output buffers
  - records RKNN perf run duration

Why this matters for us:

- Python RKNNLite is good for first proof.
- A C++/Cython runner is probably the production path if Python copy/cast overhead is too high.
- Preallocated outputs and cached tensor metadata are good hardening patterns.

#### Idea 3: RKNN Build Integration

Relevant path:

- `selfdrive/modeld/SConscript`

Pattern:

- RKNN runtime is linked for the RK device class.
- Cython extensions are built for RKNN model runners.
- The build uses `third_party/rknpu/aarch64` runtime paths.
- KA2 defaults to RKNN artifacts unless tinygrad is explicitly forced.

Why this matters for us:

- Orange Pi 5 needs a clean build switch for RKNN, likely separate from KA2.
- Do not hide Orange Pi behind an unrelated device constant forever.
- First bring-up can be Python-only, but production should have a build-owned runner and runtime dependency story.

#### Idea 4: NPU Core Partitioning

Relevant paths:

- `docs/development/modeld_rknn.md`
- `selfdrive/modeld/runners/driving_rknnmodel.cc`

Pattern:

- Driving model uses NPU core `2` by default.
- DMonitoring uses NPU cores `0` and `1`.
- `RKNN_DRIVING_CORE_MASK` can override the driving core mask.
- Driver version `0.9.6` or newer is recommended in the docs.

Measured local correction for this project:

- On 2026-06-27, our Orange Pi 5/RK3588 with `driving_vision.rknn` and `driving_policy.rknn` showed that the split driving path is sequential, not parallel.
- The fastest random-input combination tested was `vision=NPU_CORE_0`, `policy=NPU_CORE_0`, about `22.7 ms + 1.6 ms = 24.3 ms`.
- `vision=NPU_CORE_0`, `policy=NPU_CORE_1` was slightly slower at about `24.7 ms`.
- Combined/all-core masks were slower than single-core masks.

Why this matters for us:

- For first target with only roadcam driving models, we can simplify.
- Still record core masks in logs so later dmonitoring or extra RKNN workloads do not fight modeld.
- Do not assume "all NPU cores" is always the most stable choice.
- Historical first probe used core0/core0 as the fastest random-input implementation default. Current safety-first replay-tested default is `vision=NPU_CORE_0_1_2`, `policy=NPU_CORE_0`, with env overrides kept for future live/spike tests.

#### Idea 5: Capture And Parity Workflow

Relevant docs:

- `docs/development/modeld_rknn.md`
- `selfdrive/modeld/CONTEXT.md`

Pattern:

- `MODELD_CAPTURE_FRAMES` and `MODELD_CAPTURE_PATH` capture frame data for compare work.
- Tinygrad fallback is used as the immediate comparison path.
- Sequential replay matters; skipping frames can mis-pair `img` and `big_img`.
- Validation tracks vision output, policy output, hidden state and sliced outputs.

Why this matters for us:

- The Orange Pi 5 roadmap needs capture/replay before any road claim.
- Hidden-state validation is mandatory, not optional.
- We should compare RKNN against ONNX/tinygrad on real IMX415 frames, not only random tensors.

#### Idea 6: Production Warning - RKNN Hidden-State Collapse

Relevant path:

- `selfdrive/modeld/CONTEXT.md`

Observed issue in bukapilot notes:

- RKNN vision can intermittently diverge even when most frames look excellent.
- The recorded example had median vision cosine near `0.999`, but worst frames around `0.14`.
- Policy fed tinygrad hidden state stayed near `1.0`, pointing the problem at RKNN vision rather than the policy path.
- ONNX fp32 matched tinygrad on the bad frames, so the issue was likely RKNN compiler/runtime/model export behavior.
- Core-mask changes and affine changes did not fully explain the failure.

Why this matters for us:

- "It runs fast" is not enough.
- The first Orange Pi 5 RKNN validation must include hidden-state norm/cosine checks and sliced output checks for lane lines, road edges and lead-related outputs.
- RKNN should not become default until bad-frame behavior is understood or bounded.

#### Idea 7: Temporary Production Guardrails

Relevant path:

- `selfdrive/modeld/modeld.py`

Pattern:

- A temporary RKNN "blip guard" suppresses one-frame straight-plan blips.
- Stage capture can be enabled around selected frame IDs.

Why this matters for us:

- This is a warning sign, not a feature to copy blindly.
- If we need guardrails, they should be logged as mitigation and backed by capture evidence.
- For first bring-up, prefer fixing parity and preprocessing before adding output smoothing hacks.

### bukapilot Items Out Of First Scope

- DMonitoring RKNN runtime.
- Big driving models.
- KA2-specific hardware constants.
- KA2-specific model offset behavior.
- Any production guardrail copied without reproducing the failure on Orange Pi 5.
- Making RKNN default before Orange Pi validation passes.

### bukapilot Adoption Plan For This Repo

Phase 1: use its model-folder discipline.

- Keep ONNX and RKNN artifacts organized together.
- Record exact model names, hashes, shapes and expected output sizes.
- Allow env overrides for vision and policy RKNN files.

Phase 2: copy the fallback and capture discipline.

- Add a clean `USE_RKNN=0` or equivalent fallback.
- Add capture/replay hooks for real IMX415 frames.
- Compare RKNN against ONNX/tinygrad before road use.

Phase 3: prove Python RKNN first, then consider C++.

- Start with Python RKNNLite because it is easier to debug.
- Move hot-path conversion and inference into C++/Cython only after shapes, preprocessing and parity are stable.

Phase 4: add production validation gates.

- Track vision hidden-state norm and cosine.
- Track sliced outputs for lane lines, road edges, lead probability and plan.
- Fail the validation run if rare bad frames appear, even when average cosine looks good.

Phase 5: decide NPU core policy.

- Start with the measured simple default: vision core0 and policy core0.
- Log active NPU core mask and driver/runtime version.
- Revisit core partition only if latency, dmonitoring, or IRQ/load evidence requires it.

## First Milestone Checklist

The first "works on Orange Pi 5" milestone is not full driving validation. It means:

- Orange Pi 5 boots the repo.
- IMX415 road camera publishes frames from `/dev/video11`.
- `modeld` runs `driving_vision.rknn` and `driving_policy.rknn` on RK3588 NPU.
- `modelV2`, `drivingModelData` and `cameraOdometry` publish without crashes.
- Output parity against ONNX/Tinygrad is within an agreed tolerance on saved frames.
- Latency is logged and stable enough for the next validation pass.
- No thermal throttling, NPU frequency drop, DMC frequency drop or camera frame drops during a short bench run.

## Open Questions

- Which exact Orange Pi 5 OS image and kernel will be used?
- Which OS/kernel/device-tree combination from root `imx415/` will be used to expose IMX415 on `/dev/video11`?
- Are the final model files split ONNX files or a combined supercombo that must be split?
- Should RKNN model artifacts be committed, downloaded, or generated locally?
- What RKNN Toolkit2 and RKNNLite versions match the board runtime?
- What output tolerance is acceptable for RKNN versus ONNX/Tinygrad?
- Should first bring-up use copy-first CPU image preprocessing, or must it use OpenCL/RGA from the start?

## 2026-06-28 Roadmap Update - cpp_remap Default

Milestone reached:

```text
Live IMX415 -> copy-first VisionIPC -> cpp_remap preprocess -> RKNN vision/policy -> modelV2/UI plumbing
now runs under the 30 ms average model budget.
```

Measured checkpoint:

```text
cpp_remap preprocess avg:       3.325 ms
vision + policy RKNN:          about 25.9 ms in the live proof run
preprocess + vision + policy:  29.255 ms avg
```

Roadmap impact:

```text
Preprocessing is no longer the first bottleneck.
Do not prioritize more preprocess micro-optimization yet.
Keep the current safety-first NPU default: `vision=NPU_CORE_0_1_2`, `policy=NPU_CORE_0`.
Keep OpenCL as fallback.
Next work is validation: replay/road overlay correctness, end-to-end latency, and board dependency cleanup.
```
