# Model Pipeline

- VERIFIED: process selection includes stock `modeld`, `modeld_snpe`, and `modeld_tinygrad` in `system/manager/process_config.py:109`, `system/manager/process_config.py:154`, and `system/manager/process_config.py:155`.
- VERIFIED: sunny SNPE/ONNX modeld constructs OpenCL preprocessing, model runner, parser, and output buffers in `sunnypilot/modeld/modeld.py:54` through `sunnypilot/modeld/modeld.py:69`.
- VERIFIED: sunny modeld waits for VisionIPC streams from `camerad`, connects road/wide clients, subscribes to state/calibration inputs, and publishes `modelV2`, `drivingModelData`, and `cameraOdometry` (`sunnypilot/modeld/modeld.py:136`, `sunnypilot/modeld/modeld.py:145`, `sunnypilot/modeld/modeld.py:160`).
- VERIFIED: model output is parsed and sent through `fill_model_msg()` and `fill_pose_msg()` (`sunnypilot/modeld/modeld.py:101`, `sunnypilot/modeld/modeld.py:283`, `sunnypilot/modeld/modeld.py:297`).
- VERIFIED: v2 chooses `TinygradRunner` on TICI and `ONNXRunner` otherwise (`sunnypilot/modeld_v2/modeld.py:47`, `sunnypilot/modeld_v2/modeld.py:49`).
- UNKNOWN: correctness/performance of ONNX/Tinygrad inference was not runtime-tested here.


## Confidence

All bullets labelled VERIFIED are direct source citations from commit `3ad69b20b2c38172ea24c8388354ee95eca8412a`. INFERRED bullets are cross-process relationships derived from matching services/params/VisionIPC names; runtime timing and hardware availability remain UNKNOWN unless separately validated on target hardware.
