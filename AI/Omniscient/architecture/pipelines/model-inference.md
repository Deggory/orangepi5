# Model Inference Pipeline

## Process Selection

1. VERIFIED: stock `modeld` is selected by `is_stock_model`, sunnypilot SNPE/ONNX `modeld_snpe` by `is_snpe_model`, and sunnypilot v2 `modeld_tinygrad` by `is_tinygrad_model` (`system/manager/process_config.py:109`, `system/manager/process_config.py:154`, `system/manager/process_config.py:155`).
2. VERIFIED: runner selection derives from `get_active_model_runner()`, which reads `ModelRunnerTypeCache` unless forced and otherwise reads `ModelManager_ActiveBundle` (`system/manager/process_config.py:76`, `system/manager/process_config.py:80`, `system/manager/process_config.py:84`, `sunnypilot/models/helpers.py:38`, `sunnypilot/models/helpers.py:61`, `sunnypilot/models/helpers.py:67`).

## VisionIPC Input

1. VERIFIED: modeld waits until `VisionIpcClient.available_streams("camerad")` returns streams, then chooses road or wide-road as main stream and optionally an extra wide client (`sunnypilot/modeld/modeld.py:136`, `sunnypilot/modeld/modeld.py:138`, `sunnypilot/modeld/modeld.py:145`, `sunnypilot/modeld/modeld.py:147`).
2. VERIFIED: v2 performs the same stream discovery and client creation (`sunnypilot/modeld_v2/modeld.py:149`, `sunnypilot/modeld_v2/modeld.py:151`, `sunnypilot/modeld_v2/modeld.py:158`, `sunnypilot/modeld_v2/modeld.py:160`).
3. VERIFIED: each loop receives main frames, aligns extra camera frames by timestamp, handles missing buffers, and detects large sync offsets (`sunnypilot/modeld/modeld.py:192`, `sunnypilot/modeld/modeld.py:204`, `sunnypilot/modeld/modeld.py:216`, `sunnypilot/modeld_v2/modeld.py:204`, `sunnypilot/modeld_v2/modeld.py:216`, `sunnypilot/modeld_v2/modeld.py:228`).

## Preprocessing And Inputs

1. VERIFIED: model state owns OpenCL-backed `ModelFrame`s, model metadata, prepared input arrays, parser, output buffer, and model runner (`sunnypilot/modeld/modeld.py:46`, `sunnypilot/modeld/modeld.py:54`, `sunnypilot/modeld/modeld.py:59`, `sunnypilot/modeld/modeld.py:64`, `sunnypilot/modeld/modeld.py:67`, `sunnypilot/modeld/modeld.py:69`).
2. VERIFIED: modeld updates desire pulses, input arrays, frame transforms, and image input buffers before executing the model (`sunnypilot/modeld/modeld.py:81`, `sunnypilot/modeld/modeld.py:83`, `sunnypilot/modeld/modeld.py:89`, `sunnypilot/modeld/modeld.py:93`, `sunnypilot/modeld/modeld.py:101`).
3. VERIFIED: v2 chooses `TinygradRunner` on TICI and `ONNXRunner` otherwise; `TinygradRunner` loads `_tinygrad.pkl`, while `ONNXRunner` creates an ONNX CPU runner (`sunnypilot/modeld_v2/modeld.py:47`, `sunnypilot/modeld_v2/model_runner.py:69`, `sunnypilot/modeld_v2/model_runner.py:75`, `sunnypilot/modeld_v2/model_runner.py:115`, `sunnypilot/modeld_v2/model_runner.py:120`).

## Output Parsing

1. VERIFIED: parser transforms raw outputs with MDN parsing, binary cross entropy, and categorical softmax for plan, lane lines, road edges, pose, road transform, wide-from-device Euler, leads, desire state and desire prediction (`sunnypilot/modeld/parse_model_outputs.py:20`, `sunnypilot/modeld/parse_model_outputs.py:43`, `sunnypilot/modeld/parse_model_outputs.py:87`, `sunnypilot/modeld/parse_model_outputs.py:103`, `sunnypilot/modeld/parse_model_outputs.py:105`).
2. VERIFIED: `fill_model_msg()` writes frame ids, frame drop percentage, model execution time, plan/velocity/acceleration/orientation/path, lane lines, road edges, leads, desire metadata, disengage predictions, confidence and optional raw predictions into `drivingModelData` and `modelV2` (`sunnypilot/modeld/fill_model_msg.py:52`, `sunnypilot/modeld/fill_model_msg.py:72`, `sunnypilot/modeld/fill_model_msg.py:90`, `sunnypilot/modeld/fill_model_msg.py:136`, `sunnypilot/modeld/fill_model_msg.py:150`, `sunnypilot/modeld/fill_model_msg.py:157`, `sunnypilot/modeld/fill_model_msg.py:165`, `sunnypilot/modeld/fill_model_msg.py:191`).
3. VERIFIED: `fill_pose_msg()` writes `cameraOdometry` translation, rotation, wide-from-device Euler, road transform and std fields, and marks validity based on calibration and dropped frames (`sunnypilot/modeld/fill_model_msg.py:218`, `sunnypilot/modeld/fill_model_msg.py:220`, `sunnypilot/modeld/fill_model_msg.py:226`).

## Publications And Downstream Consumers

1. VERIFIED: modeld publishes `modelV2`, `drivingModelData`, and `cameraOdometry` (`sunnypilot/modeld/modeld.py:160`, `sunnypilot/modeld/modeld.py:280`, `sunnypilot/modeld/modeld.py:298`, `sunnypilot/modeld/modeld.py:300`).
2. INFERRED: downstream consumers include UI (`modelV2`), calibration/location (`cameraOdometry`), plannerd/controlsd/radard (`modelV2`), and logging (`cereal/services.py:55`, `cereal/services.py:66`, `cereal/services.py:67`; see `AI/Omniscient/generated/relationship-index.json`).

## Unknowns

- UNKNOWN: Numerical correctness, runner performance, and model file compatibility require runtime/model validation.
- UNKNOWN: SNPE/Tinygrad/ONNX parity is not proven by static inspection.

