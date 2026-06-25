# Logging And Replay

- VERIFIED: `loggerd`, `encoderd`, `logmessaged`, `deleter`, and `uploader` are process-managed in `system/manager/process_config.py:97`, `system/manager/process_config.py:98`, `system/manager/process_config.py:100`, `system/manager/process_config.py:123`, and `system/manager/process_config.py:136`.
- VERIFIED: replay can create a VisionIPC camera server named `camerad` and publish frames (`tools/replay/camera.cc:47`, `tools/replay/camera.cc:54`, `tools/replay/camera.cc:61`, `tools/replay/camera.cc:81`).
- VERIFIED: process replay has model replay and VisionIPC metadata support (`selfdrive/test/process_replay/model_replay.py:147`, `selfdrive/test/process_replay/vision_meta.py:18`).
- INFERRED: replay substitutes log and VisionIPC inputs for live daemons in tests/tooling rather than normal vehicle runtime.


## Confidence

All bullets labelled VERIFIED are direct source citations from commit `3ad69b20b2c38172ea24c8388354ee95eca8412a`. INFERRED bullets are cross-process relationships derived from matching services/params/VisionIPC names; runtime timing and hardware availability remain UNKNOWN unless separately validated on target hardware.
