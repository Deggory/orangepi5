# RK3588 NPU RKNN Porting Plan

Owner: Codex team lead
Target: Orange Pi 5, RK3588, Armbian Ubuntu 24.04, Linux 6.1 vendor kernel
Date: 2026-04-25

## Goal

Move `modeld` inference from the current CPU tinygrad path to RK3588 NPU using Rockchip RKNN.

Current CPU baseline:

- `modelV2`, `drivingModelData`, and `cameraOdometry` publish correctly.
- CPU tinygrad model execution is about `1.0 s` per inference.
- Current webcam test was throttled to `0.2 FPS`, so publish interval was about `5.0 s`.

Target NPU result:

- Convert `driving_vision.onnx` and `driving_policy.onnx` to RKNN artifacts.
- Run both models through RKNN runtime on `/dev/dri/by-path/platform-fdab0000.npu-render`.
- Preserve existing openpilot output parsing and messaging.
- Measure end-to-end `modelExecutionTime` and publish rate against the CPU baseline.

## Hardware And Runtime Findings

The RK3588 NPU is present and initialized:

- NPU render node: `/dev/dri/by-path/platform-fdab0000.npu-render -> /dev/dri/renderD129`
- Kernel driver: `rknpu 0.9.8`
- Runtime library: `/usr/lib/librknnrt.so`
- Python runtime: `rknn-toolkit-lite2 2.3.2`
- Python converter API: `rknn-toolkit2 2.3.2`

The local ResNet18 RKNN demo ran successfully on RK3588 NPU, reporting:

- RKNN runtime version: `2.3.2`
- RKNN driver version: `0.9.8`
- target platform: `rk3588`

## First RKNN Results

The first conversion pass is working with RKNN Toolkit2 `2.3.2`.

Required graph rewrites:

- Change ONNX opset from `20` to `19`, because RKNN Toolkit2 `2.3.2` accepts `<=19`.
- Rewrite `Gelu(approximate="tanh")` into primitive `Mul/Add/Tanh` operations.
- For `driving_vision`, change `UINT8` graph inputs to `FLOAT16` and remove the two direct input `Cast` nodes. RKNN build failed on the original `UINT8` input path with `Not Support Dtype: 2`.

Current final generated artifacts:

- `selfdrive/modeld/models/driving_policy_rk3588.onnx`
- `selfdrive/modeld/models/driving_policy_rk3588.rknn`
- `selfdrive/modeld/models/driving_vision_rk3588.onnx`
- `selfdrive/modeld/models/driving_vision_rk3588.rknn`

Standalone NPU probe results with random inputs:

- `driving_vision_rk3588.rknn`: average `0.028 s`, output `(1, 1576)`
- `driving_policy_rk3588.rknn`: average `0.0043 s`, output `(1, 1000)`
- combined raw model time: about `0.032 s`, before live frame preprocessing cost

Live hybrid test results:

- backend: `OPENPILOT_MODELD_BACKEND=rknn`
- camera: USB webcam `/dev/video0`, `1280x720@5`, `MJPG`
- preprocessing: existing tinygrad `driving_warp_1280x720_tinygrad.pkl` path, compiled with `DEV=CPU:LLVM`
- inference: RKNN NPU for both `driving_vision_rk3588.rknn` and `driving_policy_rk3588.rknn`
- `modelV2` published successfully and UI path overlay rendered on HDMI
- 50-sample live benchmark:
  - average `modelExecutionTime`: `0.083 s`
  - median `modelExecutionTime`: `0.078 s`
  - min/max `modelExecutionTime`: `0.044 s` / `0.206 s`
  - average publish interval: `0.201 s`
  - effective publish rate: `5.0 FPS`
  - frame drop average: `0.0`

This is already much faster than the CPU tinygrad baseline of about `1.0 s`, but it is not the final ceiling. The raw RKNN models take about `32 ms`; the remaining time is mostly live preprocessing and tensor copy into RKNN.

## Model Structure

The current openpilot driving model is split into two ONNX graphs.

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

## Porting Strategy

### Phase 1: RKNN Conversion PoC

Convert the smaller `driving_policy.onnx` first.

Reason:

- It has only float temporal inputs.
- It avoids camera warp and image packing complexity.
- It proves the converter can handle openpilot's ONNX operators.

Commands:

```bash
python3 tools/rk3588/convert_model_to_rknn.py \
  --onnx selfdrive/modeld/models/driving_policy.onnx \
  --output selfdrive/modeld/models/driving_policy_rk3588.rknn \
  --target rk3588 \
  --no-quantize \
  --verbose
```

Then convert `driving_vision.onnx`:

```bash
python3 tools/rk3588/convert_model_to_rknn.py \
  --onnx selfdrive/modeld/models/driving_vision.onnx \
  --output selfdrive/modeld/models/driving_vision_rk3588.rknn \
  --target rk3588 \
  --no-quantize \
  --verbose
```

Acceptance:

- `.rknn` files are created.
- RKNN runtime can load them on the Orange Pi 5.
- Random-input inference returns arrays with expected output sizes.

### Phase 2: RKNN Runtime Wrapper

Add a Python backend wrapper first, using `rknnlite.api.RKNNLite`.

Initial wrapper behavior:

- Load `driving_vision_rk3588.rknn` and `driving_policy_rk3588.rknn`.
- Initialize runtime with `RKNNLite.NPU_CORE_0_1_2` by default.
- Accept numpy arrays matching openpilot model tensors.
- Return flat `np.float32` arrays:
  - vision output: `(1576,)`
  - policy output: `(1000,)`

This wrapper should be tested outside `modeld` before touching the live loop.

### Phase 3: Backend Boundary In `modeld`

Split `ModelState.run()` at the raw model output boundary.

Proposed interface:

```python
class DrivingBackend:
  vision_input_names: list[str]

  def run(self, bufs, transforms, inputs, prepare_only):
    ...
```

Keep in `ModelState`:

- metadata loading
- `Parser`
- `slice_outputs()`
- `SEND_RAW_PRED`
- message filling and publishing

Move into backends:

- tinygrad Tensor/VisionBuf cache
- image warp and image queue update
- feature/desire/history queues
- actual model execution

Current implementation status:

- `modeld` now has an env-gated RKNN path with `OPENPILOT_MODELD_BACKEND=rknn`.
- The tinygrad path remains the default.
- The first RKNN path is intentionally minimal: it reuses the existing tinygrad warp/image queues and swaps only the vision/policy inference calls to RKNN.
- The RKNN path now supports model path overrides with `MODELD_VISION_RKNN_PATH` and `MODELD_POLICY_RKNN_PATH`.
- The RKNN path now supports `MODELD_POLICY_BACKEND=auto|rknn|tinygrad`. `auto` runs policy on NPU first and falls back to tinygrad if the RKNN output is non-finite.
- A fuller backend class split is still recommended before this is treated as production-ready.

### Phase 4: Image Preprocessing For NPU

The existing tinygrad path fuses:

`NV12 VisionBuf -> warp/resize -> 12-channel model tensor -> vision -> hidden_state -> policy`

The first live NPU implementation currently reuses the tinygrad prepare-only JIT directly:

- `NV12 VisionBuf -> tinygrad warp/resize -> img/big_img tensors`
- `img/big_img -> numpy -> RKNN vision`
- `hidden_state -> numpy queue -> RKNN policy`

This was chosen because it preserves the existing frame packing and two-frame history behavior while proving that RKNN can own the neural inference stage.

Current input-format findings:

- Vision RKNN should be treated as NCHW input for this model. Passing NCHW tensors with no explicit `data_format` keeps `hidden_state` non-zero.
- Passing NHWC buffers with `data_format='nhwc'` can make the overall output look superficially correlated, but the `hidden_state` slice becomes all zeros on `day.mp4` samples.
- Passing the vision buffers as raw `uint8` matches the original ONNX input dtype, but RKNN compilation with uint8 inputs failed with `Not Support Dtype: 2`; the RKNN build path therefore uses a float-input ONNX.
- Policy input order is correct: `desire_pulse`, `traffic_convention`, `features_buffer`.
- Policy input shapes are correct: `(1, 25, 8)`, `(1, 2)`, `(1, 25, 512)`.
- Policy RKNN float16 remains numerically unstable. The input arrays are finite, but the policy head can return `inf` or very large finite values.

Current preprocessing findings:

- OpenCL tinygrad warp can run quickly in a standalone prepare-only benchmark, but live `modeld` is slower because the RKNN Python API still needs host numpy buffers.
- The expensive live boundary is likely `CL/CPU tensor -> numpy -> contiguous host buffer -> RKNN`.
- The RKNN path now supports `MODELD_WARP_OUTPUT_LAYOUT=nhwc`, which generates `(1, 128, 256, 12)` directly and removes the Python `NCHW -> NHWC` transpose. The RKNN vision input also stays `uint8`, avoiding the previous `astype(float32)` copy.
- The short-term stable path is CPU tinygrad preprocessing plus RKNN vision/policy-auto execution.

A later correctness-first independent preprocessing path should:

- Read `VisionBuf` into numpy.
- Apply the same warp matrices as tinygrad.
- Produce `img` and `big_img` tensors with shape `(1, 12, 128, 256)`.
- Keep the two-frame history behavior identical to `make_input_queues()`.

Optimization can come later:

- RGA-assisted NV12 warp
- direct DMABUF import if RKNN supports the needed buffer path
- native C++ preprocessing
- direct NHWC output from preprocessing to remove the Python transpose/copy step

### Phase 5: End-To-End Validation

Validation order:

1. Compare random-input output shapes.
2. Compare a captured frame through CPU tinygrad vs RKNN for basic sanity.
3. Run `modeld` with `OPENPILOT_MODELD_BACKEND=rknn`.
4. Confirm:
   - `modelV2 valid=True`
   - `drivingModelData valid=True`
   - `cameraOdometry valid=True`
   - UI path overlay appears when alerts do not cover the view
5. Measure:
   - `modelExecutionTime`
   - publish FPS
   - CPU usage
   - NPU devfreq/load if exposed by sysfs

Latest live validation on RK3588 + webcam + HDMI UI:

- `driving_policy_rk3588.rknn` rebuilt with `optimization_level=2` and installed as the default `driving_policy_rk3588.rknn`.
- The original policy RKNN was temporarily preserved as `driving_policy_opt3.rknn` during debugging; that intermediate artifact was removed after the feature-crop root cause was fixed.
- `MODELD_POLICY_BACKEND=rknn` with split NPU cores still produced non-finite policy frames, so core split alone is not enough.
- `MODELD_POLICY_BACKEND=tinygrad` was fully finite, confirming the policy input queue/order is valid.
- Default `MODELD_POLICY_BACKEND=auto` over a 20 second live run:
  - 77 policy outputs
  - 0 non-finite final outputs after fallback
  - 2 tinygrad fallbacks
  - median `modelExecutionTime` about `0.051 s`

Latest ONNX-vs-RKNN validation using `day.mp4`:

- Added `tools/rk3588/compare_onnx_rknn_video.py` for reproducible frame-based comparison.
- Fixed `tools/rk3588/convert_onnx_opset.py` so rewritten Gelu constants use float16; the previous float-input ONNX was not loadable by ONNXRuntime because Gelu rewrite constants were float32.
- Generated validation artifacts:
  - `driving_vision_opset19_uint8.onnx`: valid in ONNXRuntime, but RKNN compiler rejects uint8 input.
  - `driving_vision_opset19_floatin_fixed.onnx`: valid in ONNXRuntime.
  - `driving_vision_floatin_fixed.rknn`: builds successfully.
- On 20 `day.mp4` samples against `driving_vision_opset19_floatin_fixed.onnx`:
  - RKNN `float32_nhwc`: full output corr about `0.93`, but `hidden_state` is all zeros.
  - RKNN `float32_nchw`: `hidden_state` is non-zero, but hidden_state corr is about `0.0` and full output corr is only about `0.45`.
- Policy RKNN compared against policy ONNX using the same ONNX-derived feature queue:
  - 10 policy samples
  - 6 invalid outputs
  - mean policy MAE around `4078`
- Current conclusion: neither the current vision RKNN nor policy RKNN is accurate enough to trust for driving output. The next step must be conversion accuracy work, not UI/runtime tuning.

Post-reboot validation on 2026-04-25:

- Host NPU access is available through the Rockchip DRM-backed RKNPU driver:
  - dmesg shows `RKNPU fdab0000.npu` initialized with driver/runtime version `0.9.8`.
  - `/dev/rknpu` is not present on this kernel, but RKNNLite works when run outside the Codex sandbox and reports `librknnrt version: 2.3.2`, driver `0.9.8`.
  - Inside the Codex workspace sandbox, RKNNLite cannot see the host NPU device and reports `failed to open rknpu module`; NPU validation commands must be run with host device access.
- Added `tools/rk3588/compare_hidden_onnx_rknn_video.py` for focused hidden-state-only comparisons.
- `driving_vision_opset19_floatin_clip10.onnx` was generated by clipping the Gelu cubic input to avoid fp16 overflow during the rewritten tanh-Gelu path.
  - ONNX clip10 vs original ONNX on 20 `day.mp4` samples:
    - full output corr `0.999996`
    - hidden_state MAE `0.000165`
    - hidden_state corr `0.999986`
  - The ONNX-side clip is therefore accurate enough for conversion experiments.
- `driving_vision_hidden_only_clip10.rknn` still does not match ONNX:
  - NCHW/no-format, 20 samples: hidden_state MAE `0.049276`, corr `-0.004902`.
  - NHWC/data_format=nhwc, 20 samples: hidden_state is all zeros, rel_mae `1.0`, corr `NaN`.
  - This matches the pre-reboot result; the mismatch is reproducible.
- `optimization_level` 0, 1, 2, and 3 for hidden-only vision produced identical wrong hidden_state metrics.
- Explicit `load_onnx(inputs=["img", "big_img"], input_size_list=[[1,12,128,256], [1,12,128,256]])` did not change hidden-state accuracy.
- `tfloat32` is not supported by this RKNN build path: `Can not support request type: tfloat32`.
- `bfloat16` hidden-only vision build fails with an unsupported tensor dtype in an `Add` op.
- Policy RKNN variants remain unusable when compared against policy ONNX using ONNX-derived feature queues:
  - 35 video samples with 10 policy comparisons:
    - opt0 invalid `7/10`
    - opt1 invalid `8/10`
    - opt2 invalid `7/10`
    - opt3 invalid `6/10`
  - opt3 with float16 inputs improves slightly but is still invalid `5/10`.
  - opt3 with `inputs_pass_through=1,1,1` is worse: invalid `3/3` on the short check.

Updated conclusion:

- The current RKNN conversion is not numerically valid for either the vision hidden branch or the policy head.
- Runtime/UI/camera plumbing is no longer the blocker; conversion correctness is.
- Do not use RKNN outputs for driving decisions yet. Keep the CPU/tinygrad path as the correctness reference while isolating the first divergent RKNN layer.

Correction after FP32-reference validation on 2026-04-25:

- The earlier layer-bisection used ONNXRuntime CPU on a FLOAT16 ONNX graph as the reference. That reference is invalid for at least one RK3588-hosted case:
  - `conv2d_11` is `group=64`, input channels `64`, output channels `128`, kernel `7x7`, stride `2`.
  - ONNXRuntime CPU FLOAT16 produced the wrong grouped-conv result.
  - A direct numpy implementation matched RKNN/NPU instead: RKNN vs manual MAE `0.000361`, corr `~1.0`.
- Added `--fp16-to-fp32` to `tools/rk3588/convert_onnx_opset.py` and generated `driving_vision_opset19_floatin_clip10_fp32ref.onnx` for validation.
- With the FP32 reference, the backbone is mostly accurate when RKNN input is provided as NHWC:
  - first `conv2d`: corr `1.0`, rel_mae `0.000188`
  - `add_1`: corr `0.999873`, rel_mae `0.015864`
  - `conv2d_11`: corr `0.999927`, rel_mae `0.011017`
  - `add_3`: corr `0.999622`, rel_mae `0.024163`
  - `conv2d_57`: corr `0.998673`, rel_mae `0.056691`
- The real hidden-output failure was the final L2 normalization:
  - `linear_73` still matched well: corr `0.997771`, rel_mae `0.067950`
  - `linalg_vector_norm_1`/`clamp_min_1`/`expand_1` became non-finite on RKNN.
  - `div_2` then became all zeros.
  - The likely cause is FP16 overflow inside `ReduceL2`: the norm is about `440-463`, so the internal square-sum exceeds FP16 range.
- Added `--reduce-l2-prescale 32` to `tools/rk3588/convert_onnx_opset.py`, rewriting `ReduceL2(x)` as `ReduceL2(x / 32) * 32`.
- Generated and validated:
  - `driving_vision_rk3588.onnx`
  - `driving_vision_rk3588.rknn`
  - `driving_vision_hidden_only_clip10_l2scale32.rknn`
- Updated live `modeld` RKNN vision input handling:
  - default `MODELD_VISION_RKNN_INPUT_LAYOUT=nhwc`
  - NCHW tensors are transposed to NHWC and RKNNLite is called with `data_format="nhwc"`
  - default `MODELD_VISION_RKNN_PATH` now resolves to `selfdrive/modeld/models/driving_vision_rk3588.rknn`; the env var can still override it.
- Final full vision comparison on 20 `day.mp4` samples, using FP32 ONNX reference and RKNN NHWC input:
  - full output MAE `0.071963`, rel_mae `0.014845`, corr `0.999984`
  - hidden_state MAE `0.002299`, rel_mae `0.065220`, corr `0.997651`

Revised conclusion:

- Vision RKNN conversion is now numerically plausible with two required validation rules:
  - use NHWC input with `data_format="nhwc"` for RKNNLite
  - use ReduceL2 prescaling to avoid FP16 overflow
- FLOAT16 ONNXRuntime CPU is not a safe reference for grouped-conv bisection on this board; use FP32-promoted ONNX or manual math for reference checks.
- At this point in the investigation, policy RKNN was still unresolved. The later policy feature-crop rewrite below supersedes that status.

Live webcam + HDMI UI validation after reboot on 2026-04-25:

- Added `tools/rk3588/run_live_webcam_rknn.py`, a controlled bring-up runner that starts `webcamerad`, `ui`, `soundd`, `modeld`, `calibrationd`, and `plannerd` without the full manager.
- The runner injects demo `CarParams`, `ControlsReady`, `IsDriverViewEnabled`, `IsOnroad`, `controlsState`, `deviceState(started=True)`, `pandaStates(ignitionLine=True)`, and `carParams`.
- Command environment:
  - `DISPLAY=:0`
  - `NOBOARD=1 USE_WEBCAM=1 ROAD_CAM=0`
  - `WEBCAM_WIDTH=1280 WEBCAM_HEIGHT=720 WEBCAM_FPS=20 WEBCAM_FOURCC=MJPG`
  - `OPENPILOT_MODELD_BACKEND=rknn`
  - `MODELD_VISION_RKNN_PATH=selfdrive/modeld/models/driving_vision_rk3588.rknn` or omitted to use the same default
  - `MODELD_VISION_RKNN_INPUT_LAYOUT=nhwc`
  - `MODELD_POLICY_BACKEND=auto`
- Result:
  - `/dev/video0` opened as `1280x720@20`, `MJPG`.
  - `webcamerad`, `ui`, `soundd`, `modeld`, `calibrationd`, and `plannerd` stayed alive during the timeout-based smoke window.
  - `driving_vision_rk3588.rknn` loaded on RK3588 NPU and produced finite live outputs.
  - HDMI UI was launched on the connected display.
  - No runner-owned processes remained after timeout cleanup.
- Live timing:
  - first tinygrad policy warmup frame: about `3.28 s`
  - second evaluated frame: about `0.335 s`
  - steady state with tinygrad policy fallback: about `0.160-0.175 s`
  - when policy RKNN produced finite but implausibly large values and bypassed fallback: about `0.045-0.052 s`
- This live timing section describes the pre-policy-fix state. After the policy feature-crop rewrite, the steady-state RKNN+RKNN path is about `0.045-0.050 s` without tinygrad fallback.

Policy RKNN accuracy fix on 2026-04-25:

- Added policy intermediate comparison tooling:
  - `tools/rk3588/compare_policy_intermediate_rknn_video.py`
  - This feeds identical `desire_pulse`, `traffic_convention`, and `features_buffer` inputs into ONNX and a cropped RKNN model, then compares any requested policy intermediate output.
- Root cause:
  - The original policy graph computes the feature token crop as `Transpose(features_buffer) -> GatherND(indices=-9..-1) -> Transpose`.
  - RKNN mishandles this negative-index `GatherND` pattern. The first cropped output `index` already produced `inf`/bad values against ONNX.
  - Rewriting the same logic to `Slice(features_buffer, axis=1, starts=16, ends=25)` fixes the first divergence.
- Added `--rewrite-policy-feature-gather` to `tools/rk3588/convert_onnx_opset.py`.
- Generated during the fix:
  - `driving_policy_rk3588.onnx`
  - `driving_policy_rk3588.rknn`
- Installed `driving_policy_rk3588.rknn` as the new default `driving_policy_rk3588.rknn`, then removed the duplicate and other policy debug artifacts.
- Validation:
  - `index` probe after rewrite: MAE `0`, corr `1.0`.
  - Policy output comparison on `day.mp4`, 10 warm policy samples after reinstalling the default:
    - finite_ratio `1.0`
    - MAE `0.291091`
    - rel_mae `0.096981`
    - corr `0.998845`
    - invalid outputs `0/10` using the finite-output check
- Live webcam + HDMI UI smoke:
  - `driving_policy_rk3588.rknn` loaded as the slice-rewritten model.
  - No `auto policy fallback tinygrad` messages appeared during the run.
  - Live policy output stayed finite.
  - Steady-state `modeld` execution dropped from about `0.160-0.175 s` with tinygrad fallback to about `0.045-0.050 s` with vision RKNN + policy RKNN.

## Risks

- RKNN conversion can fail on unsupported ONNX ops.
- Non-quantized float16 RKNN may be slower than expected, but is the safest first correctness target.
- `driving_policy_rk3588.rknn` was fixed by replacing the negative-index `GatherND` feature crop with `Slice`, but keep `MODELD_POLICY_BACKEND=auto` while doing more road-video validation so non-finite RKNN outputs can still fall back to tinygrad.
- Quantization needs calibration data and may change model behavior.
- The current CPU tinygrad preprocessing still costs time; NPU speedup will be limited until preprocessing is optimized.
- RKNN tensor layout may require NHWC for some inputs, so shape/order must be checked from RKNN input attributes.
- The managed `manager.py` test requires demo `CarParams` to be re-injected after startup on this bring-up setup; otherwise `modeld` blocks at `params.get("CarParams", block=True)`.
- The current UI run was verified with a controlled live runner instead of full `manager.py`; this is enough for webcam, HDMI UI, and `modeld` validation, but not a final manager integration test.

## Current Work Items

- [x] Confirm NPU device and RKNN runtime availability.
- [x] Run a known RKNN demo on the NPU.
- [x] Inspect current openpilot ONNX input/output shapes.
- [x] Convert `driving_policy.onnx` to RKNN.
- [x] Convert `driving_vision.onnx` to RKNN.
- [x] Add a standalone RKNN inference probe.
- [x] Implement first RKNN path in `modeld` behind `OPENPILOT_MODELD_BACKEND=rknn`.
- [x] Benchmark RKNN path against CPU tinygrad.
- [x] Verify `modelV2` and UI overlay on HDMI.
- [x] Verify vision input layout and policy input order/shape.
- [x] Add policy auto fallback for invalid RKNN policy outputs.
- [x] Build policy RKNN variants with optimizer levels 0, 1, and 2. Intermediate artifacts were removed after the root cause was found.
- [x] Add ONNX-vs-RKNN video comparison tool using `day.mp4`.
- [x] Verify current vision RKNN hidden_state mismatch.
- [x] Verify current policy RKNN mismatch independently from vision.
- [x] Re-verify RKNN mismatch after reboot with host NPU access.
- [x] Test Gelu cubic clipping, explicit input sizes, float16/float16-input policy, and pass-through policy inputs.
- [x] Identify invalid FLOAT16 ONNXRuntime grouped-conv reference and add FP32 reference conversion.
- [x] Identify RKNN ReduceL2 overflow at hidden normalization and add ReduceL2 prescale rewrite.
- [x] Produce a plausible full vision RKNN: `driving_vision_rk3588.rknn`.
- [x] Update `modeld` RKNN vision path to feed NHWC input by default.
- [x] Integrate `driving_vision_rk3588.rknn` into the live RKNN vision path and re-run webcam/UI validation.
- [x] Identify policy RKNN divergence at negative-index `GatherND` feature crop.
- [x] Replace policy feature crop with `Slice` and regenerate `driving_policy_rk3588.rknn`.
- [x] Verify policy RKNN output matches ONNX on ONNX-derived feature queues.
- [x] Verify live webcam/UI path runs vision RKNN + policy RKNN without tinygrad fallback.
- [ ] Add fuller `modeld` backend abstraction.
- [ ] Replace tinygrad CPU preprocessing with an optimized RK3588 path.
- [ ] Build a calibrated quantized policy RKNN and test whether it removes the auto fallback.
- [ ] Decide whether hidden rel_mae `~0.065` is acceptable for live bring-up or whether final linear/normalization should be further improved.

## Subagent Assignments

Epicurus:

- Focus: managed `modeld` stability.
- Task: explain why standalone RKNN `modeld` publishes normally while the first manager-owned debug child reached red status, then propose the smallest reliable manager bring-up flow for demo `CarParams`, `ControlsReady`, webcam, and RKNN envs.
- Output expected: cause candidates, relevant files, and a patch plan.

Laplace:

- Focus: preprocessing optimization.
- Task: reduce the gap between raw RKNN time (`~32 ms`) and live hybrid time (`~83 ms`) by evaluating RGA, OpenCL/tinygrad recompilation, C++ preprocessing, and possible RKNN/DMABUF paths.
- Output expected: prioritized options and validation commands.
