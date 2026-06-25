# Camera Pipeline

- VERIFIED: native `camerad` is selected in `system/manager/process_config.py:102` unless `USE_WEBCAM` is set.
- VERIFIED: `system/camerad/main.cc:8` sets core affinity and calls `camerad_thread()` at `system/camerad/main.cc:13`.
- VERIFIED: camera state owns `SpectraCamera`, exposure state and a `PubMaster` (`system/camerad/cameras/camera_qcom2.cc:37`, `system/camerad/cameras/camera_qcom2.cc:56`).
- VERIFIED: camera initialization opens camera devices and publishes the configured camera state service (`system/camerad/cameras/camera_qcom2.cc:71`, `system/camerad/cameras/camera_qcom2.cc:83`).
- VERIFIED: camera debug environment flags include `DEBUG_FRAMES`, `LOG_RAW_FRAMES`, and `CTRL_EXP_FROM_PARAMS` (`system/camerad/cameras/camera_qcom2.cc:31`).
- UNKNOWN: actual sensor availability and frame timing require target hardware runtime validation.


## Confidence

All bullets labelled VERIFIED are direct source citations from commit `3ad69b20b2c38172ea24c8388354ee95eca8412a`. INFERRED bullets are cross-process relationships derived from matching services/params/VisionIPC names; runtime timing and hardware availability remain UNKNOWN unless separately validated on target hardware.
