# Unknowns

- UNKNOWN: Runtime behavior of vehicle-control code was not executed by this analysis.
- PARTIAL: Actual IMX415 camera availability and 1280x720 NV12 frame rate were validated on Orange Pi 5. Remaining unknowns are long-duration dropped-frame behavior, exposure behavior, and live model/UI p99 without replay load.
- UNKNOWN: Panda connection, firmware flashing success, safety mode, and CAN bus behavior require hardware.
- PARTIAL: FP16 RKNN model inference was validated through replay and fresh `modelV2` publication. Remaining unknowns are live-road geometry correctness, ONNX/RKNN parity depth beyond replay stats, and road-driving safety.
- PARTIAL: UI visual correctness was proven enough for HDMI road image/HUD/model overlay plumbing. Remaining unknowns are long-duration UI frame pacing, live-road calibrated overlay correctness, and production display polish.
- UNKNOWN: Full zero-copy DMA-BUF model runtime is not implemented or validated.
- UNKNOWN: INT8 RKNN road-valid geometry is unsolved; current INT8/MMSE artifacts are rejected.
