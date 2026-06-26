# CLAUDE.md

Guidance for AI coding agents working in this repository.

## Repository Purpose

This checkout is an `openpilot`/`sunnypilot` derived tree aimed at PC and RK3588-class development. The current branch is `master-rk3588`, with README notes for running sunnypilot on RK3588 devices such as Orange Pi 5.

Treat this repository as safety-critical robotics software. Do not make broad rewrites, speculative cleanups, or behavior changes outside the user's stated goal.

## Start With The Local Map

Before changing code, inspect the local documentation system:

- `AGENTS.md` defines shared AI-agent memory and source-priority rules.
- `AI/memory.md` stores permanent learned notes from previous questions.
- `AI/questions.md` stores questions already asked and where answers were recorded.
- `AI/decisions.md` stores fixes, commits, and why they were made.
- `AI/commit.md` stores branch and commit reference notes.
- `AI/agent-workflow.md` stores project-local AI-agent workflow rules inspired by memory tools, small-change discipline, and skills-style debugging/review habits.
- `AI/Omniscient/THE_OMNISCIENT.md` is the master index.
- `AI/Omniscient/current/repository-overview.md` describes branch, state, remotes, and tracked-file counts.
- `AI/Omniscient/current/runtime-entrypoints.md` lists important runtime processes.
- `AI/Omniscient/architecture/process-map.md` maps manager processes.
- `AI/Omniscient/architecture/camera-pipeline.md` explains camera startup and VisionIPC.
- `AI/Omniscient/architecture/model-pipeline.md` explains model process selection and inference paths.
- `AI/Omniscient/architecture/controls-pipeline.md` and `panda-can-pipeline.md` are safety-sensitive.

The `AI/understand-anything/knowledge-graph.json` dashboard is useful for exploration, but the Omniscient files and current source code have higher priority when they disagree.

For `/understand-chat` style questions, always check `AI/` and `AI/Omniscient/` first. After answering, update `AI/memory.md`, `AI/questions.md`, and `AI/decisions.md` when durable facts, questions, or decisions were produced.

When the user starts a request with `/AI` or `/Ai`, answer from the full `AI/` knowledge folder first: memory, questions, decisions, commit notes, relevant top-level AI markdown files, `AI/Omniscient/`, and `AI/understand-anything/knowledge-graph.json`. Use source code afterward only for exact verification or missing/safety-critical details.

## Development Principles

- Follow `AI/agent-workflow.md`: use `AI/` as committed project memory, keep external memory/planning tools outside the driving source tree, and make the smallest correct change.
- Think before coding: identify the smallest source path that owns the behavior.
- Prefer simple, surgical changes over large abstractions.
- Preserve upstream openpilot/sunnypilot structure where possible.
- Keep PC, comma/TICI, RK3588, and webcam paths separated by existing feature gates or clearly named new ones.
- Do not silently weaken driver monitoring, controls, panda safety, or logging behavior.
- Mark hardware assumptions as unvalidated until tested on target hardware.
- When in doubt, add documentation and validation notes instead of pretending runtime behavior is known.
- When creating new Python, C, C++, Java, or similar source files, add a short purpose header/module docstring and comments for non-obvious hardware, buffer-layout, safety, or pipeline logic.

## Important Runtime Entry Points

- Manager lifecycle: `system/manager/manager.py`
- Process registry: `system/manager/process_config.py`
- Message service schema: `cereal/services.py`
- Native camera daemon: `system/camerad/main.cc`
- Camera common/VisionIPC code: `system/camerad/cameras/camera_common.cc`
- Webcam camera path: `tools/webcam/camerad.py`
- Stock model daemon: `selfdrive/modeld/modeld.py`
- Sunnypilot SNPE/ONNX model path: `sunnypilot/modeld/modeld.py`
- Sunnypilot Tinygrad model path: `sunnypilot/modeld_v2/modeld.py`
- Controls loop: `selfdrive/controls/controlsd.py`
- Planner: `selfdrive/controls/plannerd.py`
- Panda wrapper: `selfdrive/pandad/pandad.py`
- UI: `selfdrive/ui/ui.cc`
- Build root: `SConstruct`

## RK3588 / Orange Pi 5 Direction

For RK3588 work, treat the port as a hardware platform layer plus model/camera acceleration work, not as a general rewrite of openpilot.

Current non-negotiable camera target:

- The intended road camera is the Sony IMX415 on `/dev/video11`.
- The root `imx415/` folder imported from `MM-X/RKPilot` is the hardware/device-tree reference for this target.
- Treat `/dev/video11` as the kernel-attached IMX415/RKISP V4L2 node, not as a generic USB webcam placeholder.
- First bring-up should use `USE_WEBCAM=1 ROAD_CAM=11` and usually `NO_DM=1` for the single-road-camera setup unless the user explicitly changes the hardware plan.
- Do not replace this with generic USB webcam assumptions, another `/dev/video*` node, or dynamic discovery as the default. Discovery/udev can be added later only to confirm or stabilize the same IMX415 target.

Priorities:

1. Boot and build reliably on the target OS.
2. Confirm camera capture, frame timing, and calibration.
3. Confirm OpenCL/GPU preprocessing behavior.
4. Add NPU inference only behind an explicit runner/backend boundary.
5. Validate model output parity before connecting results to controls.
6. Validate thermals, CPU/GPU/NPU load, dropped frames, and watchdog behavior.

Useful existing switches:

- `USE_WEBCAM=1` selects `tools.webcam.camerad` instead of native `system/camerad`.
- `ROAD_CAM`, `WIDE_CAM`, and `DRIVER_CAM` select webcam devices.
- `NO_DM=1` disables driver monitoring components; use only for bench testing, not as a default safety posture.
- `NO_IMU=1` changes localization behavior for vehicles where CAN yaw rate is unavailable.

Do not hard-code unrelated Orange Pi 5 assumptions into generic paths. The one explicit project camera assumption is `/dev/video11` for the IMX415 road camera; keep it documented and gated through the RK3588/IMX415 bring-up path rather than silently applying it to every platform.

## NPU / RKNN Work

If adding RK3588 NPU support:

- Do not replace existing ONNX, SNPE, or Tinygrad runners globally.
- Add an explicit RKNN/NPU runner path with clear selection logic.
- Keep input tensor shapes, preprocessing, temporal buffers, and calibration transforms identical unless there is a measured reason to change them.
- Compare outputs against the existing runner on the same frames before using NPU results in driving logic.
- Record model conversion steps, quantization settings, input layout, output names, and expected runtime libraries.
- Treat NPU numerical parity, latency, memory use, and thermal behavior as UNKNOWN until measured on the board.

Good places to inspect first:

- `sunnypilot/modeld/modeld.py`
- `sunnypilot/modeld_v2/modeld.py`
- `sunnypilot/modeld_v2/model_runner.py`
- `selfdrive/modeld/modeld.py`
- `common/transformations/model.py`
- `sunnypilot/modeld*/transforms/`

## Camera And Calibration Work

Camera changes affect the entire stack. Before editing, inspect:

- `AI/Omniscient/architecture/camera-pipeline.md`
- `tools/webcam/README.md`
- `tools/webcam/camera.py`
- `tools/webcam/camerad.py`
- `common/transformations/camera.py`
- `selfdrive/ui/ui.h`
- `system/camerad/`

For Orange Pi 5 or other external camera setups:

- For this project, treat `/dev/video11` plus the imported `imx415/` hardware reference as the required IMX415 road-camera baseline.
- Keep camera intrinsics, resolution, FPS, orientation, and stream names explicit.
- Prefer 20 FPS multiples where the existing README recommends them.
- Validate road, wide, and driver camera ordering.
- Watch dropped frames, exposure behavior, and VisionIPC availability.
- Do not mark camera behavior verified until tested on the target hardware.

## New Hardware Forks

When later forking to a new board, create a hardware bring-up checklist before changing production logic:

- Board, SoC, OS image, kernel, GPU/NPU drivers, camera interface, CAN/Panda connection, IMU/GPS availability.
- Build dependencies and unsupported packages.
- Camera path: native camera, V4L2/webcam, MIPI, or vendor SDK.
- Inference path: CPU, GPU/OpenCL, Tinygrad, RKNN/NPU, or other accelerator.
- UI path: EGL/Qt/OpenCL support and display resolution.
- Safety path: Panda, CAN timing, ignition state, watchdogs, and process manager behavior.
- Validation path: replay, process tests, bench run, closed-course run, and logs.

Keep board-specific code isolated and documented so the main sunnypilot logic remains understandable.

## Build And Test Hints

Common local checks:

```bash
scons -j$(nproc)
pytest selfdrive/locationd/test/test_calibrationd.py
pytest cereal/messaging/tests
python -m compileall system selfdrive sunnypilot tools common cereal
```

Use narrower tests first when touching one subsystem. Broaden to replay/process tests when changing messaging, model outputs, planning, controls, or process startup.

If tests cannot run because hardware, drivers, or large dependencies are missing, say exactly what was not validated.

## Safety Boundaries

Be extra conservative in:

- `selfdrive/controls/`
- `selfdrive/car/`
- `selfdrive/pandad/`
- `panda/`
- `cereal/`
- `system/manager/`
- `selfdrive/locationd/`
- model output parsing and message publication

Do not bypass alerts, driver monitoring, panda safety, calibration checks, or manager watchdogs to make a demo work. Temporary bench-only bypasses must be named, gated, documented, and never default-on.

## Git And Generated Files

This repo may contain local untracked analysis artifacts:

- `AI/understand-anything/`
- `AI/Omniscient/`
- `AI/`

Do not delete or rewrite them unless the user asks. If updating documentation, keep Omniscient claims separated into VERIFIED, INFERRED, and UNKNOWN where appropriate.

Before large changes, check:

```bash
git status --short
```

Never revert user changes unless explicitly asked.
