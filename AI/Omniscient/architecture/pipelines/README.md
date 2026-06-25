# Detailed Pipeline Documents

Phase 3 expands the architecture summaries into source-cited pipeline traces. Each document uses confidence labels:

- VERIFIED: direct current-source, schema, build, test, or Git evidence.
- INFERRED: cross-process relationship derived from matching services, params, VisionIPC streams, or process configuration.
- UNKNOWN: requires runtime hardware, model, route, or vehicle validation.

## Pipeline Set

- `startup-lifecycle.md`: manager initialization, process preparation, launch/stop/watchdog flow.
- `camera-visionipc.md`: camera buffers, frame metadata, VisionIPC publication and consumers.
- `model-inference.md`: VisionIPC input, preprocessing, runner selection, output parsing, message fill.
- `ui-rendering.md`: UI subscriptions, camera widget, model/path/lead rendering.
- `localization-calibration.md`: camera odometry, calibration, live pose, live parameters.
- `planning-controls.md`: model/radar/planner/control loop and output publication.
- `panda-can.md`: Panda discovery/flashing, CAN receive/send, CarParams, safety handoff.
- `logging-replay.md`: loggerd/encoderd, route segments, replay message/frame publication.
- `build-release.md`: SCons environment, submodule build ordering, platform gates.

