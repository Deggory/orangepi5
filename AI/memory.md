# AI Memory

Permanent learned notes for this repository. Check this file before re-searching the codebase for repeated questions.

## Workflow

- Before answering `/understand-chat` style codebase questions, check this file first.
- Also check `AI/questions.md`, `AI/decisions.md`, `AI/commit.md`, and the relevant `AI/Omniscient/` index/docs before doing broad source search.
- If the user starts a request with `/AI` or `/Ai`, treat it as an explicit request to answer from the full `AI/` folder first.
- If the answer is already here, summarize from memory and only search code when verification is needed.
- After discovering durable repo facts, append a short note with file references.
- After answering a repo-understanding question, record the question in `AI/questions.md`.
- After making or explaining a durable choice/fix, record the decision in `AI/decisions.md`.
- Keep notes concise and factual; avoid dumping full command output.

## Source Priority

Use this order for `/understand-chat` style answers:

1. Current source code when safety-critical or implementation-specific.
2. `AI/` memory files for previous conclusions.
3. `AI/Omniscient/` architecture/current/generated files for repository maps.
4. `AI/understand-anything/knowledge-graph.json` for graph-assisted exploration.
5. External web sources when local context is insufficient or the user asks.

## `/AI` Command Behavior

- `/AI` means: gather context from the whole `AI/` knowledge folder before answering.
- Always check `AI/memory.md`, `AI/questions.md`, `AI/decisions.md`, and `AI/commit.md`.
- List and consider every top-level `AI/*.md` file, including files added later.
- Check relevant top-level `AI/*.md` files, such as `AI/MX415_PIPELINE.md` or any future notes, when the filename or content may match the question.
- Treat `AI/repomix.md` as a large archive, not a normal note. Do not read it every time.
- Use `AI/repomix.md` only when memory, Omniscient, Understand Anything, or source search points to a specific file/path/symbol/section.
- For `AI/repomix.md`, use `rg`/targeted snippets to pinpoint the relevant path or section, then read only that small part.
- Check `AI/Omniscient/THE_OMNISCIENT.md` and relevant `AI/Omniscient/` architecture/current/generated/files/history/validation docs.
- Check `AI/understand-anything/knowledge-graph.json` when semantic graph context is useful.
- Use current source code after AI docs when exact behavior needs verification, when docs are stale/missing, or when the topic is safety-critical.
- Answers to `/AI` questions should say they are based on `AI/` context and mention source verification only if used.

## Repomix Usage

- `AI/repomix.md` is useful as a frozen full-repo archive/snapshot.
- It is too large to read for every `/AI` question.
- Preferred flow:
  1. Use `AI/memory.md`, `AI/Omniscient/`, and `AI/understand-anything/knowledge-graph.json` to identify likely files, symbols, or subsystems.
  2. Search `AI/repomix.md` for those exact file paths, class names, function names, params, messages, or terms.
  3. Read only the matching section/snippet from `AI/repomix.md`.
  4. Verify against current source code if the answer depends on exact current behavior.
- Good uses for `AI/repomix.md`: recovering context when source files moved, comparing bundled snapshot text, finding a rare symbol across the archive, or answering when Omniscient/Understand Anything only provide a rough pointer.
- Bad use: reading the whole file or using it before smaller indexes/memory docs.

## AI Agent Workflow

- `AI/agent-workflow.md` records the project-local AI-agent operating style for this repo.
- Memanto-style memory can help across sessions, but should be used outside the sunnypilot repo. Keep `AI/` as the committed project truth.
- Ponytail-style coding discipline is useful here: make the smallest correct change, reuse existing repo patterns, and avoid broad rewrites.
- Skills-style habits from engineering workflow repos are useful as habits: debug exact paths, run narrow tests first, review for regressions, document durable decisions, and leave clear handoff notes.
- Task-master-style planning is useful later when Orange Pi 5 work becomes a roadmap across camera, modeld, RK3588 performance, UI, calibration, Panda/CAN, and testing.
- Keep project plans in `AI/` markdown unless the user explicitly asks to install an external planner.
- Do not vendor large third-party AI-agent frameworks into the driving repo unless there is a specific, reviewed project need.
- For Orange Pi 5/RK3588 work, this discipline matters because camera, model, controls, calibration, Panda/CAN, and UI paths are tightly connected.

## Omniscient Folder

- `AI/Omniscient/` is the repo-local knowledge system for `sunnypilot-pc`.
- Start at `AI/Omniscient/THE_OMNISCIENT.md`; it is the master index.
- `AI/Omniscient/current/` describes current repository state, file catalog, directory map, runtime entrypoints, and active code classification.
- `AI/Omniscient/architecture/` explains major systems such as startup, messaging, camera, model, UI, calibration, controls, Panda/CAN, logging, and build.
- `AI/Omniscient/generated/` contains machine-readable indexes for processes, messages, params, relationships, symbols, environment variables, and subsystem files.
- `AI/Omniscient/files/` groups files by subsystem.
- `AI/Omniscient/history/` records available commit/history summaries.
- `AI/Omniscient/validation/` records coverage, consistency, stale docs, contradictions, unknowns, and runtime-validation gaps.
- Use Omniscient to understand where to look before doing broad source searches; verify safety-critical or exact behavior against current source code.

## AI Knowledge Folder Layout

- Canonical AI knowledge artifacts live under `AI/`.
- `AI/sunnypilot.md` is the authoritative human-readable repo working map: what each major folder/subfolder does, how the runtime fits together, and where to inspect first.
- `AI/Omniscient/` holds the Omniscient repo map.
- `AI/understand-anything/` holds the Understand Anything graph and dashboard data.
- Root `.understand-anything` is a compatibility symlink to `AI/understand-anything` so `/understand-chat` can still find `.understand-anything/knowledge-graph.json`.
- Root `Omniscient` is a compatibility symlink to `AI/Omniscient` for older references.

## Version Identity

- This checkout reports `COMMA_VERSION "0.9.9"` in `common/version.h`.
- `RELEASES.md` starts with `Version 0.9.9 (2025-04-XX)`.
- The current local branch is `master-rk3588`.
- Local HEAD is `30714ab3 Bypass intro onboarding screens`, one local commit ahead of `origin/master-rk3588`.
- Remote `origin/master-rk3588` is at `3ad69b20 fix(lon): Change LEAD_DANGER_FACTOR`.
- No Git tag contains the current HEAD or `3ad69b20`, so treat it as a custom RK3588 branch based on version `0.9.9`, not an official tagged 0.9.9 release.

## Understand Anything And Omniscient Relationship

- `/understand-chat` uses the Understand Anything skill, whose default direct data source is `.understand-anything/knowledge-graph.json`.
- In this repo, `.understand-anything` is a symlink to `AI/understand-anything`, so `/understand-chat` can still find the graph after the move.
- Understand Anything does not automatically call/read Omniscient internally.
- Omniscient is a separate repo knowledge system under `AI/Omniscient/`.
- The connection between them is our agent workflow: `AGENTS.md` and `AI/memory.md` require checking `AI/` and `AI/Omniscient/` before broad source search for `/understand-chat` style questions.
- Practical use: use Omniscient for high-level repo maps and verified indexes; use Understand Anything for graph-style semantic search; verify exact behavior against source code.

## Onboarding Bypass

- The intro Terms + Training screens are controlled by params in `selfdrive/ui/qt/offroad/onboarding.cc`.
- The UI considers terms accepted when `HasAcceptedTerms == TermsVersion`.
- The UI considers training complete when `CompletedTrainingVersion == TrainingVersion`.
- `TermsVersion` and `TrainingVersion` are populated by manager/version code.
- In this branch, `system/version.py` defines `terms_version = b"2"` and `training_version = b"0.2.0"`.
- A hard-coded bypass was added so onboarding writes the current terms/training versions into params and sets `accepted_terms = true` and `training_done = true`.
- This bypass only skips onboarding. It does not bypass camera calibration, car safety checks, or lateral/longitudinal control logic.

## Camera Calibration

- The onboarding bypass does not touch camera calibration.
- Camera calibration is handled by separate calibration/camera pose pipelines and params.
- After bypassing onboarding, calibration may still show needed/in-progress if the camera has not calibrated yet.

## Live Torque Learning

- `selfdrive/locationd/torqued.py` produces `liveTorqueParameters`.
- `selfdrive/controls/controlsd.py` consumes `liveTorqueParameters` and passes filtered values into `LatControlTorque.update_live_torque_params`.
- `liveTorqueParameters` includes `latAccelFactor`, `latAccelOffset`, and `frictionCoefficient`, each with raw/filtered variants.
- `latAccelFactor` is the learned scale between steering torque and lateral acceleration.
- In the default linear conversion, torque is roughly `lateral_acceleration / latAccelFactor + friction`.
- Lower `latAccelFactor` means more torque for the same desired lateral acceleration; higher means less torque.
- `frictionCoefficient` compensates steering friction/deadzone around center.
- Too much friction compensation can feel twitchy; too little can feel dead or delayed around center.
- This checkout has `liveTorqueParameters`; no `liveDelay` message/service was found in `cereal/services.py`, `cereal/log.capnp`, `controlsd.py`, or `locationd`.

## Lateral Lag / Delay

- This branch uses fixed steering delay values such as `CP.steerActuatorDelay + 0.2`, not a discovered `liveDelay` service.
- `sunnypilot/selfdrive/controls/lib/drive_helpers.py` contains lag-adjusted curvature logic.
- `sunnypilot/selfdrive/controls/lib/nnlc/nnlc.py` uses `CP.steerActuatorDelay + 0.2` as a neural-network lateral-control time offset.
- `sunnypilot/selfdrive/controls/lib/latcontrol_torque_ext_base.py` uses `CP.steerActuatorDelay + 0.3` for desired lateral jerk timing.

## RK3588 Camera Pipeline Diagram Preference

- For quick summaries, the simpler pipeline from `AI/commit.md` Section 6.3 is good:
  `camera -> OpenCV/PyAV -> BGR/NV12 -> VisionIPC -> OpenCL transform -> Tinygrad vision/policy -> modelV2/cameraOdometry -> planner/controls/UI`.
- For technical documentation, the more detailed pipeline is better because it shows `/dev/videoX`, MJPG 1280x720 at 20 FPS, CPU BGR decode, PyAV BGR to NV12, Tinygrad `DEV=GPU`, every-second-frame inference, `modelV2` at about 10 Hz, the `plannerd`/`locationd` split, `controlsd`, `carControl/Panda`, and UI.
- Best practice: keep both. Use the simple diagram as an overview and the detailed diagram as the canonical engineering pipeline for Orange Pi/RK3588 debugging.
- Current camera-to-UI path in this checkout: manager starts native `camerad` unless `USE_WEBCAM=1`; Orange Pi bring-up uses `tools/webcam/camerad.py`, which opens `/dev/video{ROAD_CAM}` defaulting to `/dev/video0`, publishes VisionIPC stream `VISION_STREAM_ROAD`, and sends `roadCameraState` at 20 Hz. `modeld` consumes VisionIPC from `"camerad"` plus `roadCameraState`, publishes `modelV2`, `drivingModelData`, and `cameraOdometry` at 10 Hz. The UI's `CameraWidget` also connects directly to VisionIPC stream `"camerad"` and `AnnotatedCameraWidget` paints the camera frame, then overlays model/radar/HUD data from `modelV2`, `radarState`, `carState`, etc.
- The current IMX415 camera baseline is required for this project: `USE_WEBCAM=1`, `ROAD_CAM=11` for `/dev/video11`, `NO_DM=1` if no driver camera, `CameraMJPG` requests MJPG 1280x720 at 20 FPS through OpenCV, converts decoded BGR to NV12 with PyAV, sends VisionIPC and `roadCameraState`, then modeld/UI consume it. Future native RKISP V4L2 NV12/NV12M or DMA-BUF work should preserve the same IMX415 `/dev/video11` road-camera target unless the user explicitly changes hardware.
- Camera-to-UI timing is not measured on target hardware yet. By current code cadence, road camera and UI run at about 20 Hz, so raw camera-to-screen should be thought of as at least one 50 ms frame period plus capture/convert/VisionIPC/OpenGL overhead. Camera-to-plannerd is slower because `modelV2` is 10 Hz in `cereal/services.py`; `plannerd` polls `modelV2` and publishes immediately, while `controlsd` runs at 100 Hz. Current practical estimate is roughly 100-200+ ms camera-to-planner on the copy-heavy bring-up path until target logs prove otherwise; the raw RK3588/RKNN sub-30 ms claims are unverified targets, not current measured behavior.

## RK3588 Every-Other-Frame Model Inference

- In the RK3588 review notes, "skips every second frame" means the camera may still publish frames at about 20 Hz, but heavy model inference/published model outputs are reduced to about 10 Hz.
- In `selfdrive/modeld/modeld.py`, the exact source line is `prepare_only = prepare_only or run_count % 2 == 0`.
- When `prepare_only` is true, the model frame input is prepared/transformed, but `model.run()` returns `None` before executing vision/policy inference and before publishing fresh `modelV2`/`cameraOdometry`.
- This improves RK3588 CPU/GPU load and can prevent overload/dropped frames.
- It can hurt driving performance because perception/planning gets new model outputs every ~100 ms instead of every ~50 ms.
- Expected effects: more latency, less temporal resolution, potentially less smooth lateral/longitudinal response, and worse handling of quickly changing scenes.
- It is acceptable as a bring-up/performance compromise, but 20 Hz model output is preferable for production-quality control if the hardware can sustain it.
- Current process selection matters: `selfdrive.modeld.modeld` has the every-other-frame skip; the sunnypilot modeld files checked did not show the same exact `run_count % 2` skip. The active model path depends on model runner selection in `system/manager/process_config.py`.

## RK3588 Modeld CPU Pinning And Real-Time Scheduling

- `AI/Omniscient_Orange_Pi_5.md` records an RK3588 latency note for `modeld`.
- RK3588 CPU layout: Cortex-A55 efficiency cores are cores `0-3`; Cortex-A76 performance cores are cores `4-7`.
- For latency-sensitive `modeld` work, pinning to A76 cores avoids accidental scheduling on slower A55 cores.
- A76 is approximately 2.4 GHz and A55 is approximately 1.8 GHz, so landing on A55 can make CPU-bound work roughly 25% slower.
- `SCHED_FIFO` priority 54 is documented as the intended real-time scheduling policy for reducing scheduler interruptions during a frame.
- The goal is stable frame execution around 22 ms instead of occasional scheduler-driven spikes such as 40 ms.
- The saved process mapping is: `camerad` on core `6` priority `53`; `modeld` on big cores `4-7` priority `54`; `locationd` on big cores `4-7` priority `55`; `controlsd` on big cores `4-7` priority `50`; `card` on big cores `4-7` priority `49`; `ui` on A55 core `3` with no real-time priority.

## RK3588 Sysfs Thermal And Frequency Targets

- `AI/Omniscient_Orange_Pi_5.md` Part 9, `Power, Cooling And Performance Validation`, records the sysfs/thermal/frequency operating notes.
- CPU governor path: `/sys/devices/system/cpu/cpu*/cpufreq/scaling_governor`; target governor is `userspace`.
- Common CPU targets: A76 big cores around `2.2-2.4 GHz` if cooling allows; A55 little cores around `1.8 GHz`.
- Possible NPU devfreq path: `/sys/class/devfreq/fdab0000.npu/cur_freq`; target NPU frequency is `1,000,000,000 Hz`.
- Thermal zone numbering must be identified by reading each zone's `type`; do not assume zone0/zone1/zone2 always mean SoC/GPU/NPU.
- Possible fan PWM path is `/sys/class/hwmon/hwmon2/pwm1`, but `hwmon*` numbering can change, so search `/sys/class/hwmon` for `pwm*`.
- Thermal policy: below `65 C` low fan, `65-75 C` medium fan, `75-85 C` high fan, above `85 C` reduce load or warn.
- Hardware frequency locking should happen through a root-owned boot mechanism: `systemd` service, `udev` rule, boot script, or root-launched manager setup.
- Do not hardcode one NPU, DMC/DDR, thermal or hwmon path; dynamically search `/sys/class/devfreq/*npu*`, `*dmc*`, `*ddr*`, `/sys/class/thermal/thermal_zone*/temp`, and `/sys/class/hwmon/hwmon*/pwm*`.
- Recommended locked values are NPU `1000000000 Hz` and DMC `2112000000 Hz`; runtime must verify these stay locked under camera/model load.
- Kernel speed validation must cover Linux scheduling, CPU frequency, NPU frequency, DMC/DDR frequency, camera FPS, IRQ behavior, DMA memory, and thermal throttling.
- Bring-up order is measure first, then lock, then verify under load.
- Validate camera kernel FPS directly with `v4l2-ctl` before launching openpilot; prefer a validated `1280x720@20` path for road-model bring-up unless the repo expects another input path.
- Check IRQ activity with `/proc/interrupts`; avoid starting with `isolcpus`, `nohz_full`, or `PREEMPT_RT` until userspace pipeline correctness and baseline latency logs exist.
- Check DMA/CMA/IOMMU health through `dmesg`, `/proc/meminfo`, `/dev/dma_heap`, and `/dev/ion`; if zero-copy is unstable, fall back to copy-first VisionIPC and validate correctness before optimizing again.
- Realtime scheduling may need `CAP_SYS_NICE`, realtime priority, CPU affinity permission, and memlock/systemd limits such as `LimitRTPRIO=95` and `LimitMEMLOCK=infinity`.

## Orange Pi 5 Guide Review

- On 2026-06-25, `AI/Omniscient_Orange_Pi_5.md` was reviewed against local project notes and internet sources.
- Conclusion: the file is useful for the project as a hardware/performance bring-up guide, especially for RK3588 CPU core layout, process affinity, realtime scheduling, CPU/NPU/DMC frequency validation, thermal policy, camera FPS validation, IRQ checks, DMA/CMA checks, and boot-time frequency locking.
- It should not be treated as proof that sunnypilot currently implements those runtime locks or that target-board validation has passed.
- Biggest missing project-specific items: exact implementation plan for a root boot/service script, exact code integration point in manager/process startup, exact latency logging format, exact Orange Pi OS/kernel compatibility matrix, RKNN/NPU model conversion plan, hardware validation checklist results, and rollback/safety behavior if frequency/thermal checks fail.
- External check: Linux CPUFreq docs support the governor/sysfs direction, man-pages support the SCHED_FIFO/capability caution, and kernel DMA-BUF docs support the DMA-BUF correctness warning. Official Orange Pi pages returned 502 during this check, so exact board-specific claims should still be rechecked against the official Orange Pi manual when reachable.

## RK3588 External Research Leads

- On 2026-06-25, GitHub/code search found useful RK3588 references for future Orange Pi 5 validation work:
  - `isac322/rkmon`: RK3588 monitor that reads CPU cpufreq, NPU devfreq/debugfs, DMC, thermal zones, CMA, fan PWM/RPM, IRQ/context-switch counters.
  - `kwankiu/archlinux-installer` `arch-rock-config`: includes a systemd oneshot pattern for applying performance governors at boot.
  - `kwankiu/acu`: shows a persistent SoC profile/config approach for RK3588 boards.
  - `sbc-bench.sh`: useful patterns for governor discovery, frequency validation, sensor/load reporting, and benchmark-safe governor restoration.
- These should be used as reference patterns only; sysfs paths must remain dynamically detected for Orange Pi 5/RK3588 variants.

## Orange Pi 5 Guide Audit

- `AI/Omniscient_Orange_Pi_5.md` is strong as a hardware encyclopedia and now includes CPU pinning, realtime scheduling, process affinity, sysfs, thermal, NPU/DMC, camera FPS, IRQ and DMA validation notes.
- Remaining gaps are mostly execution/runbook gaps: concrete root-owned systemd service example, `rk3588_health_check.sh` design, pass/fail validation table, latency CSV/log schema, exact sunnypilot manager/modeld/camerad integration points, OS/kernel/RKNN runtime compatibility matrix, RKNN conversion checklist, rollback behavior on failed thermal/frequency checks, and source/reference links.
- The file has one internal policy tension to clarify: section `32.1` mentions `userspace` CPU governor while section `32.3` recommends `performance`; production guidance should explain when to use each.
- On 2026-06-25, `AI/Omniscient_Orange_Pi_5.md` was reorganized into a part-based structure. Part 1, `Project Runbook`, now carries the hardware-only facts from the wider `AI/` folder: single IMX415 roadcam target, RK3588/RK3588S caveats, provisional IMX415 geometry, V4L2/media graph validation, NV12 vs NV12M detection, copy-first camera transport before DMA-BUF, NPU device checks, NPU core resource policy, CPU core verification, root-owned boot hardware policy, health-report contents, hardware failure symptoms, and sustained-test requirements.

## Orange Pi 5 RKNN Roadmap

- `AI/roadmap.md` is the working roadmap for making this sunnypilot checkout run on Orange Pi 5/RK3588.
- Scope is intentionally narrow for the first target: single IMX415 road camera, `driving_vision.rknn`, `driving_policy.rknn`, RKNNLite on RK3588 NPU, and existing sunnypilot parser/message/planner/control flow.
- Out of scope for first target: wide/driver/stereo/side cameras, BrownPanda, AX650N/Hailo/external accelerators, YOLO/segmentation/depth/hazard/license-plate models, and multi-camera fusion.
- External repo ideas must stay separated by repo in the roadmap before any combined implementation choice is made.
- First reviewed repo is `Deggory/enhancedopenpilot` on branch `dev/main`; useful ideas are split vision/policy RKNN models, RKNN conversion tooling, RKNNLite runtime wrappers, RK3588 hardware class patterns, IMX415 references, and a single-camera fallback pattern in modeld.
- Do not copy Deggory blindly: their repo includes multi-camera, BrownPanda, AX650N/extra models, and some CPU OpenCV preprocessing that are not first-target requirements.
- Second reviewed repo is `Deggory/openpilot-EXO-` on branch `EOP10`; useful ideas are centralized `inferenced` HAL, model manifest/checksum discipline, a simple vision/policy RKNN converter, platform-aware NPU core masks, V4L2 dynamic camera discovery, and RK3588 systemd/environment setup.
- Do not copy EXO blindly: its repo includes RK3576, side/rear/stereo/tele cameras, gridd/monod/Hailo/extra models and ExoPilot-specific device paths. For first target, keep only the ideas that help single IMX415 roadcam plus vision/policy RKNN.
- Third reviewed repo is `cwal1220/openpilot_rk3588` on branch `codex/rk3588-orangepi5-port`, explicitly not `master`.
- Repo 3 is the most directly validated Orange Pi 5/RK3588 source so far: it records Armbian Ubuntu 24.04, Linux 6.1 vendor kernel, RKNN Toolkit2/Lite2 `2.3.2`, `rknpu 0.9.8`, converted `driving_vision_rk3588.rknn` and `driving_policy_rk3588.rknn`, live webcam RKNN UI overlay validation, and RKNN/ONNX parity tooling.
- Repo 3 key lessons: start PC-mode/webcam first, use env-gated RKNN backend, validate RKNN against ONNX before live use, fix camera buffer layout/intrinsics before blaming RKNN, and treat policy RKNN instability seriously with logged fallback.
- Fourth reviewed repo is `kommuai/bukapilot` on branch `18-6-26`; the user identified it as a production road-running model source.
- Repo 4 is the production RKNN hardening reference: its model folder keeps ONNX and RKNN artifacts side by side for split `driving_vision` and `driving_policy`; KA2 modeld defaults to RKNN when artifacts exist, supports `USE_RKNN=0` fallback, has Python and C++/Cython RKNN runners, preallocated outputs, NPU core partitioning, capture/replay diagnostics, and documented RKNN hidden-state collapse/divergence warnings.
- Do not copy bukapilot blindly: it is KA2-oriented and includes dmonitoring/big-model/guardrail behavior outside the first Orange Pi 5 single-IMX415 target. Use its fallback, capture, parity, C++ runner and hidden-state validation ideas as separate production lessons.
- Combined four-repo judgment: use repo 3 (`cwal1220/openpilot_rk3588` branch `codex/rk3588-orangepi5-port`) as the practical Orange Pi 5 bring-up base, repo 4 (`kommuai/bukapilot` branch `18-6-26`) as the production RKNN validation/hardening reference, repo 1 (`Deggory/enhancedopenpilot`) for direct split vision/policy RKNN patterns, and repo 2 (`Deggory/openpilot-EXO-`) for later platform/service architecture ideas. First implementation should be repo 3 style plus repo 4 validation discipline.
- Best preprocessing path from `AI/roadmap.md` plus `AI/agent-workflow.md`: preserve the current `sunnypilot/modeld_v2` runner boundary, keep RK3588/RKNN behavior explicitly gated, validate IMX415 buffer size/stride/format/timestamps before blaming RKNN, add IMX415-specific camera intrinsics instead of relying on `pc/unknown`, dump preprocessing inputs to images/NPZ, compare ONNX/Tinygrad/RKNN outputs on saved real frames, and only then move hot-path conversion toward OpenCL/RGA/native V4L2. Copy-first correctness is acceptable for the first milestone; RGA/DMA-BUF/C++ optimization comes after parity and latency logs.

## Random RK3588 Porting Data

- `AI/ramdom.md` stores a raw pasted RK3588/Orange Pi 5/IMX415 porting brain dump from the user.
- The pasted text references a root `BRAIN.md`, but no root `BRAIN.md` existed in this checkout when `AI/ramdom.md` was created.
- Treat `AI/ramdom.md` as unaudited reference-only data until its claims are checked against current source and the curated roadmap/memory files.
- Do not use `AI/ramdom.md` as authoritative evidence in final answers or implementation decisions. If it is useful, cite it only as a lead/reference and verify the claim against current source, curated AI notes, or hardware results before relying on it.
- `AI/ramdom.md` also contains an appended raw `RK3588_PORT_PLAN.md` draft marked pending approval. It proposes hardware detection, RK3588 HAL, V4L2 IMX415 copy-path capture, IMX415 intrinsics, C++/Cython RKNN runner integration, metadata slicing, finite-output validation, fallback, and V4L2 validation commands.
- On 2026-06-25, `AI/ramdom.md` was appended with the raw contents of only the `rk3588/` folder from `Deggory/prouduct-test` branch `main`. The copy begins under `Raw GitHub Folder Copy: Deggory/prouduct-test/rk3588` and includes folder files such as `BRAIN.md`, `BRAIN_MD_V10_5.md`, `README.md`, `commit.md`, `ai/*`, `diagrams/*`, `examples/*`, `references/*`, `templates/*`, and the repo's leading-space ` checklists/*` paths.
- On 2026-06-25, `AI/ramdom.md` was appended with a raw `Step-by-Step: Make sunnypilot-pc Run Under 30ms on Orange Pi 5 (RK3588S RKNN NPU)` guide. It claims a one-road-camera RK3588S/RKNN path targeting roughly 20-22 ms modeld and 27 ms end-to-end, with step-by-step install/build/RKNN/camera/autostart instructions. Treat the implementation-status and timing claims as raw data until verified against current source and actual hardware.

## RK3588 BRAIN Reference

- `AI/BRAIN.md` stores the user's pasted `BRAIN.MD` v10.5 RK3588/OpenPilot master reference.
- It targets Orange Pi 5/RK3588 with a single IMX415 road camera and emphasizes producer-side changes only, metadata-driven model execution, fail-fast/fallback behavior, strict vision/policy NPU core assignment, C++ RKNN production runner, root-owned frequency locking, V4L2 plane auto-detection, VisionIPC-safe camera bring-up, RKNN validation, and kernel speed/realtime checks.
- Treat `AI/BRAIN.md` as an important project reference, but still verify file paths and implementation claims against current source before editing.

## RK3588 Commit Analysis

- `AI/commit.md` now includes the user's pasted `RK3588 Port Analysis` attachment for `sunnypilot-pc` branch `master-rk3588`.
- The analysis frames the branch primarily as a generic Linux/Orange Pi portability branch: remove Comma hardware assumptions, add webcam/V4L2 support, allow no IMU and no driver camera, adapt camera geometry and UI, and run on Orange Pi 5.
- The analysis warns that this branch is not yet a fully optimized RK3588 NPU port: model inference remains CPU/ONNX/Tinygrad-oriented, camera path is MJPEG/OpenCV/PyAV/copy-heavy, 10 Hz model output adds latency, IMX415 focal values need real calibration, and some safety checks were weakened for bring-up.
- On 2026-06-25, `AI/commit.md` was reorganized into a single ordered reference: prime finding, branch identity, chronological timeline, commit-by-commit meaning, resulting architecture, good parts, limitations, preserve checklist, next direction, and source notes. The earlier duplicated pasted analysis was folded into this ordered structure.

## IMX415 Hardware Reference Import

- On 2026-06-25, `imx415/` was imported from `MM-X/RKPilot` path `imx415/` on branch `main`, commit `a209fa694400cccb134be31040d1beafe14199df`.
- The imported folder contains Orange Pi 5 IMX415 hardware bring-up assets: prebuilt `dts/*.dtb(o)`, original DTS snippets/diff under `dts-original/`, preview screenshots, upstream `readme.md`, and a small OpenCV `demo.py`.
- `imx415/README_IMPORT.md` records provenance and cautions. Treat the prebuilt DTB/DTBO files as hardware-specific reference/install artifacts, not as automatically integrated sunnypilot runtime code.
- Current sunnypilot camera runtime uses `USE_WEBCAM=1 ROAD_CAM=11` through `tools/webcam/camerad.py` and `tools/webcam/imx415_camera.py` `CameraAuto`. `CameraAuto` now tries native `CameraV4L2NV12` first and falls back to validated `CameraMJPG`; this preserves the same `/dev/video11` IMX415 road-camera target unless the user explicitly changes hardware.

## IMX415 Camera Path Requirement

- User clarified on 2026-06-25 that `/dev/video11` and the root `imx415/` folder are the required camera path for this project; this is not a compromise or optional fallback.
- Future agents should treat Sony IMX415 on `/dev/video11` as the intended Orange Pi 5 road-camera baseline.
- Use `USE_WEBCAM=1 ROAD_CAM=11` for current bring-up, and `NO_DM=1` when running only the single road camera.
- Dynamic discovery or udev work is allowed only as a helper to confirm/stabilize the same IMX415 target, not to replace it with a generic webcam or different node by default.

## /dev/video11 RKISP Meaning

- User clarified on 2026-06-25 that `/dev/video11` is kernel-attached for the IMX415 camera, so RKISP can be used at this point in the pipeline.
- Treat `/dev/video11` as the required IMX415/RKISP V4L2 road-camera node, not as a generic USB webcam placeholder.
- The current `tools/webcam` Python path can consume frames exposed by this kernel/RKISP node through OpenCV/V4L2.
- Future native V4L2/RKISP work should optimize capture/buffer handling from `/dev/video11` while preserving the same required camera target.
- RKISP means Rockchip Image Signal Processor. It processes sensor frames below the V4L2 node: IMX415 raw/MIPI input, demosaic/ISP tuning/exposure pipeline, scaling/crop/format output depending on driver mode, and V4L2 NV12/NV12M-style capture paths.
- How RKISP helps this project: it can provide cleaner hardware-processed frames from `/dev/video11`, reduce CPU-heavy BGR/MJPG conversion work if we consume native V4L2 formats, improve latency and bandwidth, and open a path to copy-first then DMA-BUF/RGA/GPU optimized camera transport.
- Current repo split: the kernel/media side (`IMX415 -> MIPI CSI-2 -> kernel sensor driver -> RKISP/RKCIF/media graph -> V4L2 node -> /dev/video11`) is handled by Orange Pi kernel drivers plus the imported `imx415/` DTB/DTBO/DTS artifacts. This repo does not contain the IMX415 Linux sensor driver or RKISP driver source.
- Current sunnypilot userspace starts at `/dev/video11`: `tools/webcam/camerad.py` builds `/dev/video{ROAD_CAM}`, so `ROAD_CAM=11` opens `/dev/video11`; `tools/webcam/camera.py` `CameraMJPG` uses OpenCV `VideoCapture`, requests MJPG 1280x720 at 20 FPS, then converts frames to NV12 for VisionIPC.

## Target RKISP/DMA-BUF/RKNN Architecture

- The user's `AI/BRAIN.md` architecture diagram is feasible as a target: `IMX415 -> MIPI CSI-2 -> RKISP -> V4L2 -> DMA-BUF NV12/NV12M -> VisionIPC/EGLImage -> modeld/UI -> split vision/policy RKNN -> metadata slicing -> finite validation -> modelV2 -> planners/controls`.
- It is not implemented end-to-end in this checkout today. Current camera userspace is OpenCV/PyAV copy-heavy; current modeld has Tinygrad/ONNX paths but no RKNN runner; current source has no C++ RKNN runner or RKNN build integration; DMA-BUF from external V4L2 into VisionIPC/RKNN needs explicit lifetime/plane handling.
- Recommended build order: first validate `/dev/video11` V4L2 format/FPS and a copy-first NV12/NV12M VisionIPC path; then add RKNN behind the existing model runner boundary with ONNX/Tinygrad parity checks; then add finite output validation; only after that optimize with DMA-BUF/RGA/EGL/RKNN memory APIs.
- Treat the quoted `~8-12 ms` vision and `~2-5 ms` policy numbers as targets until measured on the Orange Pi 5 with real IMX415 frames, locked NPU/DMC/CPU frequencies, and thermal validation.
- `tools/webcam/imx415_probe.py` automates the first `/dev/video11` check. Run it on the Orange Pi with `python3 tools/webcam/imx415_probe.py`; it saves `AI/imx415_probe_latest.md` and recommends NV12, NV12M, packed-YUV, or MJPG next steps.
- User restated the project goal on 2026-06-25: make the full sunny/sunnypilot path run on Orange Pi 5 from IMX415 `/dev/video11` to road image plus AI overlays/HUD in roughly 20-30 ms. Without target hardware, the next code milestone is a format-aware copy-first camera transport layer with NV12, NV12M, packed-YUV, and MJPG fallback while preserving VisionIPC, `roadCameraState`, modeld, and UI contracts. Do not claim under-30ms until measured on Orange Pi 5.
- First implementation of the five-repo camera guidance keeps generic `tools/webcam/camera.py` essentially unchanged and adds IMX415-specific wrapping in `tools/webcam/imx415_camera.py`. `CameraMJPG` remains the active backend through `CameraAuto`; road capture defaults to `/dev/video11`; tight NV12 byte size is validated before VisionIPC; optional raw/luma frame dumps use `IMX415_DUMP_FRAMES_DIR`; optional wrapper timing uses `IMX415_CAMERA_TIMING`. This implements repo 3-style buffer/layout observability and repo 2-style same-node readiness without copying external camera code.
- Orange Pi probe output from 2026-06-26 confirms `/dev/video11` exposes native RKISP/RKCIF YUV formats: `UYVY`, `NV16`, `NV61`, `NV21`, `NV12`, `NM21`, and `NM12`. Current reported format is single-plane multiplanar `NV12` at `3840x2160`, bytesperline `3840`, sizeimage `12441600`. `VIDIOC_G_PARM` fails, so FPS must be measured from actual capture timestamps. The media graph shows `m00_b_imx415 7-001a -> rockchip-csi2-dphy0 -> rockchip-mipi-csi2 -> rkcif` nodes, with `/dev/video11` as `rkcif_tools_id2`. This makes the next camera milestone `CameraV4L2NV12` copy-first, requesting `1280x720` and validating size/stride/timing.
- `tools/webcam/imx415_camera.py` now includes a first native `CameraV4L2NV12` backend using V4L2 multiplanar mmap capture. `CameraAuto` defaults to `auto`, tries native NV12 first, and falls back to validated `CameraMJPG` unless `IMX415_CAMERA_BACKEND=v4l2_nv12` is explicitly requested.
- `tools/webcam/camera.py` is legacy fallback code for the IMX415 path, not the desired primary ADAS camera path. Its `CameraMJPG` backend still requests MJPG through OpenCV, hardcodes 20 FPS, and converts decoded BGR to NV12 with PyAV; this is acceptable only as a recovery/debug/USB-webcam fallback behind `CameraAuto`, while the real Orange Pi 5 IMX415 target is `CameraV4L2NV12` at validated 1280x720 NV12.
- To measure IMX415 FPS when `VIDIOC_G_PARM` fails, stream frames with `v4l2-ctl --stream-mmap --stream-count` and/or run sunnypilot with `IMX415_CAMERA_TIMING=1`. The native `CameraV4L2NV12` timing log now reports V4L2 dequeue wait, inter-frame interval, computed FPS, copy/validate/requeue time, bytesused, and kernel buffer timestamp.
- User requested comments/documentation for `imx415_camera.py` and `imx415_probe.py`, plus the same habit for future new Python/C/C++/Java files. The repo rule is now: new source files should include a concise purpose header/module docstring, runtime role, important env vars/args/hardware assumptions, and comments for non-obvious hardware, buffer-layout, safety, or pipeline logic.
- Orange Pi stream test on 2026-06-26 confirms `/dev/video11` accepts `1280x720` `NV12` via `VIDIOC_S_FMT`, single-plane multiplanar, bytesperline `1280`, sizeimage/bytesused `1382400`, exactly tight NV12. `v4l2-ctl --stream-mmap=4 --stream-count=200 --stream-poll --verbose` showed stable deltas around `33.3 ms` and `fps: 30.00`, with monotonic EOF timestamps. This proves the native copy-first `CameraV4L2NV12` target mode is valid at the kernel/V4L2 level. The full sunnypilot webcam path may still publish at 20 Hz because `tools/webcam/camerad.py` uses `Ratekeeper(20)`.
- `AI/MX415_PIPELINE.md` was updated after the 720p NV12 stream validation. Its executive summary now shows `/dev/video11 -> CameraAuto -> CameraV4L2NV12 -> tools/webcam/camerad.py -> VisionIPC -> modeld/UI`, keeps `CameraMJPG` as fallback-only, records the validated `1280x720 NV12` `1382400` byte 30 FPS kernel mode, and notes that full-app publishing may still be 20 Hz until `Ratekeeper(20)` is intentionally changed.
- If launching `system/manager/manager.py` fails with `ModuleNotFoundError: No module named 'msgq.ipc_pyx'`, the camera command is not the problem; the native Cython messaging extension has not been built. `msgq_repo/SConscript` builds `msgq/ipc_pyx.so` and `msgq/visionipc/visionipc_pyx.so`. Run the repo setup/build first, for example `tools/op.sh setup` if dependencies/venv/submodules/LFS are not ready, then `source .venv/bin/activate` and `scons -u -j$(nproc) msgq/ipc_pyx.so msgq/visionipc/visionipc_pyx.so` or a full `scons -u -j$(nproc)`. Top-level SCons requires Qt `qmake` from `qttools5-dev-tools`.
- Current handoff point for IMX415 bring-up: do not redesign the camera path yet. First build the missing native messaging extensions if needed, then run the full manager with `USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1 IMX415_CAMERA_BACKEND=v4l2_nv12 IMX415_CAMERA_TIMING=1`, and verify UI image/colors, `roadCameraState`, VisionIPC, modeld frame consumption, `modelV2`, frame drops, and app-level cadence.
- If launching `system/manager/manager.py` directly fails with `ModuleNotFoundError: No module named 'cereal'`, rerun with the repository root on `PYTHONPATH`. `launch_chffrplus.sh` does `export PYTHONPATH="$PWD"` before `cd system/manager && ./manager.py`; direct root execution should use `PYTHONPATH="$PWD" system/manager/manager.py` or the launch wrapper.
- Orange Pi build/bring-up on 2026-06-26: the copied `/home/d/sunnypilot-pc` tree on `d@orangepi.local` lacked `.git`, so manager needed a minimal `build.json` metadata shim. `tools/install_python_dependencies.sh`, `scons -u -j4 --minimal`, and direct `uv pip install opencv-python-headless==4.11.0.86` prepared the venv/build enough for camera testing.
- Direct IMX415 road camera validation on 2026-06-26 succeeded with `timeout 15s env ROAD_CAM=11 NO_DM=1 IMX415_CAMERA_BACKEND=v4l2_nv12 IMX415_CAMERA_TIMING=1 PYTHONPATH="$PWD" python -m tools.webcam.camerad`. Output showed `CameraV4L2NV12 configured 1280x720, stride=1280, sizeimage=1382400`, `CameraAuto selected CameraV4L2NV12 for /dev/video11`, and continuous `roadCameraState` frames at the app's 20 Hz `Ratekeeper` cadence with copy/validate/requeue around `0.15-0.18 ms`.
- The native Python V4L2 backend required two Linux ABI fixes on aarch64: `struct v4l2_format` must be 208 bytes with 4 bytes of padding after `type`, and `VIDIOC_STREAMON/STREAMOFF` must use `_IOW`, not `_IOWR`. Without these, Python sent wrong ioctl request numbers and RKISP rejected `G_FMT/S_FMT` or `STREAMON` with `EINVAL`.
- After HDMI launch on 2026-06-26, `AI/step.md` records that full manager starts on `DISPLAY=:0`, `./ui` is visible as a desktop window, and `tools.webcam.camerad` runs beside it. Measured timing is camera producer-side only: kernel stream about 30 FPS, app publish about 20 FPS, copy/validate/requeue about `0.15-0.18 ms`. True camera-to-UI paint latency is not measured yet and is the next instrumentation step.
- For the 30 ms camera-to-planner/UI target, current measured data does not prove the target and the present 20 Hz `webcamerad`/UI cadence is a likely bottleneck. The camera copy path is cheap; remaining target blockers are timestamped end-to-end measurement, modeld/RKNN inference time, modelV2/planner timing, UI paint timing, and a decision on 20 Hz vs 30 Hz producer/UI cadence.
- Fast IMX415 producer update on 2026-06-26: `tools/webcam/camerad.py` now supports `IMX415_CAMERA_FPS`/`WEBCAM_FPS` and `WEBCAM_VIPC_BUFFERS`, defaults to 30 FPS and 40 VisionIPC buffers for this IMX415 path, uses monotonic `timestampSof`/`timestampEof`, and no longer hard-codes `Ratekeeper(20)` or fake `frame_id * 0.05s` timestamps. Orange Pi direct test with `IMX415_CAMERA_FPS=30` showed steady `33.33 ms` intervals, `fps=30.00`, `bytesused=1382400`, and copy/validate/requeue about `0.33-0.35 ms`.
- DMA-BUF export probe on 2026-06-26: `tools/webcam/imx415_camera.py` gained `IMX415_CAMERA_DMABUF_EXPORT=1`, which calls `VIDIOC_EXPBUF` for each V4L2 capture buffer. Orange Pi `/dev/video11` exported fds `[11, 13, 15, 17]` and still streamed at about `30 FPS`. This validated kernel/RKISP DMA-BUF export only; later work added guarded VisionIPC external-fd support and a UI EGLImage consumer, but modeld/RKNN direct-fd input is still not implemented.
- Next IMX415 latency measurement split: T1 is V4L2 kernel timestamp to VisionIPC send return in camerad; T2 is V4L2 kernel timestamp to modeld VisionIPC receive; T3 is V4L2 kernel timestamp to UI VisionIPC receive plus Qt/OpenGL paint. If T1 is high, optimize camerad/Python/VisionIPC send; if T2-T1 is high, inspect modeld reader scheduling; if T3-T1 is high, inspect UI render and consider EGLImage/direct import. Current code only logs the V4L2 timestamp in `imx415_camera.py`; `camerad.py` publishes synthetic monotonic SOF/EOF until real kernel timestamps are wired through.
- IMX415 control discovery on 2026-06-26: `/dev/video11` (`rkisp_mainpath`) exposes only read-only volatile `pixel_rate` through simple V4L2 controls, so AWB/noise-reduction/sharpness profile controls are not available there. Writable controls are on `/dev/v4l-subdev2`: `exposure`, `analogue_gain`, `vertical_blanking`, `horizontal_flip`, and `vertical_flip`. Saved details in `AI/imx415_controls_latest.md`.
- DMA-BUF terminology correction: the current IMX415 runtime is not zero-copy. `IMX415_CAMERA_DMABUF_EXPORT=1` exports V4L2 buffer fds once during buffer setup and keeps them open, but no VisionIPC/UI/modeld/RKNN consumer receives those fds yet. The active path still materializes tight NV12 bytes from the mmap payload and sends bytes into VisionIPC, so DMA-BUF is only a proven prerequisite/doorway, not the active transport.
- External-fd implementation constraint: `/dev/video11` currently reports one-plane `NV12`, not two-plane `NV12M`; a correct EGL/VisionIPC external path should use one fd with Y offset 0 and UV offset 921600 for 1280x720. The existing VisionIPC architecture already passes fds to clients during buffer setup, then sends per-frame buffer indexes/timestamps, so the safer design is external-fd-backed `VisionBuf`s plus a V4L2 buffer lifetime/requeue policy, not per-frame fd passing with `plane=1`.
- External-fd VisionIPC stage on 2026-06-27: `msgq_repo/msgq/visionipc` now has guarded external-fd-backed `VisionBuf` support, `VisionIpcServer::create_external_buffers_with_sizes`, Python `create_external_buffers_with_sizes(...)`, and Python `send_buffer_idx(...)`. `tools/webcam/camerad.py` can use this with `IMX415_VIPC_EXTERNAL_FDS=1`.
- Orange Pi validation for the external-fd stage: `scons -u msgq_repo/msgq/visionipc/visionipc_pyx.so` built successfully on the board; `.venv/bin/python -m pytest -q msgq_repo/msgq/visionipc/tests/test_visionipc.py::TestVisionIpc::test_send_external_buffer_index` passed; a short `/dev/video11` external-fd producer smoke test exported `[11, 13, 15, 17]` and published buffer indexes.
- Important RKISP DMA-BUF finding: the `/dev/video11` DMA-BUF fds export successfully but fail CPU `mmap()` on this driver, so VisionBuf must support fd-only external buffers. Future UI should import with EGLImage and future modeld/RKNN should use fd/direct memory; do not assume `VisionBuf.addr` is valid for this camera fd.
- V4L2 lifetime/requeue status: the current external-fd producer uses delayed QBUF only, not consumer ACKs. With the driver returning only 4 capture buffers, `IMX415_EXTERNAL_REQUEUE_DELAY_FRAMES=1` held about 29-30 FPS, while delay 2 caused a 30/15 FPS alternation. True safe lifetime management still needs consumer release/ACK or another proven ownership policy.
- Camera debug verification on 2026-06-27: using repo `system/camerad/snapshot/snapshot.py` helpers plus `VisionIpcClient`, the live Orange Pi `camerad` stream connected successfully to `VISION_STREAM_ROAD`, received frame `24618` at `1280x720`, stride `1280`, UV offset `921600`, converted NV12 to RGB, and saved `/tmp/road_debug.jpg`. The image was visually valid, confirming the camera stream is working through VisionIPC, not merely that the UI process is alive.
- `AI/current.md` is the concise current IMX415 pipeline document: `/dev/video11 -> CameraV4L2NV12 -> tools/webcam/camerad.py -> VisionIPC road stream/roadCameraState -> modeld/UI -> Road image + AI overlays + HUD`. It intentionally marks DMA-BUF export/external-fd support as validated but not the active UI/model runtime path.
- `AI/status.md` now has a backup point for DMA-BUF: the benefit is future fd/index sharing to UI EGLImage and modeld/RKNN direct input, but current safe runtime remains copy-first V4L2 NV12 mmap -> NV12 bytes -> VisionIPC -> UI/modeld. `IMX415_CAMERA_DMABUF_EXPORT=1` is probe-only and `IMX415_VIPC_EXTERNAL_FDS=1` is guarded experiment-only until UI/model consumers and V4L2 release/ACK policy are complete.
- First UI DMA-BUF consumer step: `selfdrive/ui/SConscript` now defines `UI_EGL_DMABUF` and links `EGL` for aarch64/larch64; `selfdrive/ui/qt/widgets/cameraview.*` can import external fd-backed one-plane NV12 VisionIPC buffers with EGLImage and draw them with `GL_TEXTURE_EXTERNAL_OES`, while preserving the normal CPU NV12 texture upload path. This is guarded and still needs Orange Pi build/run validation.
- Orange Pi UI DMA-BUF validation update: after copying the guarded UI/modeld files to `/home/d/sunnypilot-pc` on the board, `scons -u selfdrive/ui/ui` passed with `-DUI_EGL_DMABUF`. Fixes required on RK3588 were avoiding `GLES2/gl2ext.h` in the header, using `::close(fd)`, resolving EGL/GL extension functions with `eglGetProcAddress`, and tolerating `EGL_NO_DISPLAY` during cleanup/import. External-fd camerad producer still exports `[11, 13, 15, 17]` and streams external indexes at about 30 FPS. Visual/UI EGLImage import proof is still not confirmed because the short UI smoke test did not emit the import confirmation log.
- Modeld direct-fd is still not implemented. `selfdrive/modeld/modeld.py` now explicitly refuses fd-only external VisionIPC buffers instead of crashing on null CPU/OpenCL mappings; use copy-first camerad for full model overlays until RKNN/direct-fd input exists.
- Next set after the current IMX415 pipeline checkpoint: measure end-to-end latency before optimizing further. Priority order is T1 camera timestamp to VisionIPC send, T2 camera timestamp to modeld receive, T3 camera timestamp to UI receive/paint, then verify modelV2/overlay output. After measurements, either keep copy-first as stable fallback and implement UI EGLImage for fd-only DMA-BUF, or move modeld/RKNN direct fd input if model timing is the real bottleneck.
- On 2026-06-27, `AI/status.md` was updated with the current IMX415 DMA-BUF/UI checkpoint: native NV12 copy-first is the safe full runtime, DMA-BUF export and guarded VisionIPC external-fd producer are proven, Orange Pi UI builds with `UI_EGL_DMABUF`, and the remaining proof is a proper visual/on-screen EGLImage import test.
- On 2026-06-27, the direct on-screen `selfdrive/ui/watch3` EGLImage proof passed on the Orange Pi when launched with `QT_XCB_GL_INTEGRATION=xcb_egl QT_OPENGL=es`. `CameraWidget` saw an EGL display, received 4 fd-only external VisionIPC buffers, logged `Imported 4 VisionIPC DMA-BUF buffers into EGLImage`, and an X11 capture showed a live camera image. The previous full UI run failed the import because the default Qt context was X11/GLX, where `eglGetCurrentDisplay()` returned `EGL_NO_DISPLAY`.
- On 2026-06-27, the full `selfdrive/ui/ui` EGLImage proof passed on the Orange Pi with `QT_XCB_GL_INTEGRATION=xcb_egl QT_OPENGL=es`, fake onroad `deviceState.started=true` plus panda ignition, and `IMX415_VIPC_EXTERNAL_FDS=1`. The full UI showed the live IMX415 camera image behind the onroad HUD. Since external VisionIPC buffers were fd-only with no CPU mapping, that displayed image proves the full UI EGLImage render path. Full UI stdout stayed empty because `main.cc` installs `swagLogMessageHandler`; use visual proof or swaglog capture for UI logs.
- `Qt CameraWidget` current state: it preserves the copy-first CPU NV12 texture upload path and adds a guarded external-fd EGLImage path for one-plane NV12 DMA-BUF buffers. Orange Pi proof requires `QT_XCB_GL_INTEGRATION=xcb_egl QT_OPENGL=es`; without that, Qt uses X11/GLX and `eglGetCurrentDisplay()` is `EGL_NO_DISPLAY`.
- Local audit on 2026-06-27: `git diff --check`, `git -C msgq_repo diff --check`, and `python3 -m py_compile tools/webcam/imx415_camera.py tools/webcam/camerad.py selfdrive/modeld/modeld.py` passed. Native build/tests could not be rerun in this local environment because top-level SCons lacks `qmake`, direct `msgq_repo` SCons lacks `clang++`, and no usable pytest/venv exists here. The audit found no local syntax/whitespace issue, but the external-fd path remains experimental and guarded; copy-first remains the stable active runtime.
- Audit risk: `cereal/services.py` still declares `roadCameraState` at 20 Hz, while `tools/webcam/camerad.py` now defaults the IMX415 producer to 30 Hz. This was intentional for fast bring-up, but the full manager/model/UI stack should be checked for dropped frames, service frequency warnings, and stable overlay behavior before making 30 Hz permanent.
- `tools/webcam/camerad.py` is still needed for the current Orange Pi 5 IMX415 bring-up because `system/manager/process_config.py` starts `PythonProcess("webcamerad", "tools.webcam.camerad", ...)` when `USE_WEBCAM=1`; the native `system/camerad` runs only when `USE_WEBCAM` is unset. For the current target, this Python camerad opens `CameraAuto` on `/dev/video11`, publishes VisionIPC stream `camerad`/`VISION_STREAM_ROAD`, sends `roadCameraState`, supports copy-first NV12 and guarded external-fd mode, and is what modeld/UI connect to. Do not delete it until a native RKISP/V4L2 camerad replacement provides the same VisionIPC/camera-state behavior for IMX415.

## RK3588 Performance Setup Script

- On 2026-06-27, `system/hardware/rk3588/rk3588_performance.sh` was added as the practical Orange Pi 5/RK3588 CPU/devfreq/thermal report and apply helper.
- It dynamically discovers CPU cpufreq, NPU/DMC/GPU devfreq, thermal zones and fan/PWM paths instead of hardcoding one kernel layout.
- Default targets: CPU governor `performance`, A55 little cores `1800000 Hz`, A76 big cores `2208000 Hz`, NPU `1000000000 Hz`, DMC `2112000000 Hz`, GPU `1000000000 Hz` when a GPU devfreq node exists; targets are clamped to `available_frequencies` when exposed.
- `system/hardware/rk3588/install_performance_service.sh` installs a root-owned `sunnypilot-rk3588-performance.service` systemd oneshot on the Orange Pi. Run from the board with `sudo system/hardware/rk3588/install_performance_service.sh`, then inspect `journalctl -u sunnypilot-rk3588-performance.service -b --no-pager`.
- This setup only locks/reports hardware policy. It does not prove latency, RKNN model speed, thermal stability, or camera/model correctness; those still need the T1/T2/T3 and overlay validation runs.
- Installed on the Orange Pi on 2026-06-27 via SSH as `d@orangepi.local`. Final report: CPU0-3 governor `performance` locked at `1800000`, CPU4-7 governor `performance` locked at `2208000`, DMC governor `performance` locked at `2112000000`, GPU `fb000000.gpu` governor `performance` locked at `1000000000`, NPU `fdab0000.npu` governor `performance` locked at `1000000000`. `sunnypilot-rk3588-performance.service` is enabled and active/exited successfully.
- Reboot validation on 2026-06-27 passed. After `sudo reboot`, the Orange Pi came back over SSH with uptime about 3 minutes, `sunnypilot-rk3588-performance.service` was `enabled` and `active`, and post-boot report still showed CPU0-3 `1800000`, CPU4-7 `2208000`, DMC `2112000000`, GPU `1000000000`, and NPU `1000000000`. Post-check thermals were about `49-51 C`; the service journal showed a short boot-time spike around `57-66 C` before settling.

## Orange Pi NVMe Detection

- On 2026-06-27, Orange Pi NVMe diagnosis showed no `/dev/nvme*`, no `lspci` devices, and only the USB boot pendrive `/dev/sda1` mounted as `/`.
- Kernel/DTB does enable `pcie@fe190000` / `pcie2x1l2`, which is the likely M.2/NVMe PCIe host. Boot config uses `/lib/firmware/6.1.0-1025-rockchip/device-tree/rockchip/rk3588s-orangepi-5.dtb` plus the IMX415 C1 overlay.
- The important failure is below the block/filesystem layer: dmesg repeatedly reports `rk-pcie fe190000.pcie: PCIe Linking... LTSSM is 0x3`, then `PCIe Link Fail`, then `failed to initialize host`. A PCIe rescan and loading `nvme`/`nvme_core` did not reveal a device.
- A temporary PCIe Gen1 fallback overlay for `pcie2x1l2` was compiled and enabled, then the board was rebooted. It did not fix detection: `lspci` remained empty and the same LTSSM `0x3` link failure occurred. The boot config was restored to the previous IMX415-only overlay afterward.
- After cleanup reboot, `/boot/extlinux/extlinux.conf` again contains only the IMX415 C1 overlay in `fdtoverlays`, and `sunnypilot-rk3588-performance.service` remained active.
- Current conclusion: the NVMe is not detected electrically at PCIe link training. Next checks are physical/compatibility: confirm the drive is NVMe PCIe M-key, not SATA M.2; reseat the drive/adapter; check standoff/contact/orientation; check power; try another known-good NVMe; and if possible test the SSD in another machine. Do not run formatting/mounting commands until the device appears in `lspci` or as `/dev/nvme*`.

## tools/rk3588 Markdown Docs

- On 2026-06-27, the full `tools/rk3588/*.md` doc set was read: `rk3588_overlay_preprocess_analysis.md`, `rk3588_npu_rknn_plan.md`, `rk3588_orangepi5_porting_plan.md`, and `rk3588_orangepi5_fresh_setup_runbook.md`.
- These docs describe an earlier/parallel RK3588 branch state focused on Orange Pi 5 bench setup, webcam/RKNN smoke runs, RKNN conversion fixes, preprocessing/layout issues, and setup/runbook commands.
- Important technical takeaways: webcam tight NV12 versus padded Qualcomm/VENUS layout caused overlay/preprocess breakage; webcam intrinsics needed 1280x720/focal overrides; vision RKNN became plausible after NHWC input and ReduceL2 prescale; policy RKNN needed negative-index `GatherND` feature-crop rewritten to `Slice`; validated smoke runs used USB `/dev/video0`, not the current required IMX415 `/dev/video11` baseline.
- Use these docs as useful RK3588/RKNN reference material, but reconcile them with the current project target: native IMX415 `/dev/video11`, `CameraV4L2NV12`, copy-first safe runtime, guarded DMA-BUF/UI EGLImage work, and source verification before implementation.
- `AI/rk3588.md` is now the consolidated RK3588 tooling reference. It includes the four `tools/rk3588/*.md` files plus all 11 Python tools: ONNX rewrites, RKNN conversion/probing, ONNX-vs-RKNN video comparisons, hidden/intermediate/policy probes, preprocessing dumps, single-node extraction, grouped-conv rewrite, and the old live webcam RKNN runner.
- `AI/rk3588.md` also includes `Runner Folder Notes` for every file under `tools/rk3588/runner/`. That folder contains a ModelRunner selector plus ONNX, RKNN, SNPE, and Thneed runner implementations using the `RunModel` named-buffer interface. Treat it as RKNN integration reference material, not proof that the current IMX415 path uses RKNN; the native RKNN runner currently assumes fixed 9-input/1-output arrays and needs path/build reconciliation, tensor layout validation, cleanup/fallback checks, and IMX415-frame parity validation before active adoption.
- Orange Pi RKNN FP16 probe on 2026-06-27: `driving_vision.rknn` and `driving_policy.rknn` from the external repo load and run on RK3588 NPU with RKNNLite2 `2.3.2`, runtime `2.3.2`, driver `0.9.7`, finite outputs, and NPU/DMC locked at `1000000000`/`2112000000`. 20-loop all-core baseline was vision about `25.2-25.3 ms`, policy about `3.4 ms`. A quick core-mask sweep showed single-core masks were faster than combined masks: core0 was best in that run, with vision NHWC about `21.9 ms`, vision NCHW about `22.7 ms`, and policy about `1.75 ms`; core1/core2 were close; `NPU_CORE_0_1` and `NPU_CORE_0_1_2` were slower. Treat this as a random-input speed signal only, not correctness validation.
- Follow-up split-core benchmark on 2026-06-27 tested separate vision/policy core masks with NHWC vision. Because policy depends on vision hidden state, the path is sequential; `vision=NPU_CORE_0, policy=NPU_CORE_0` was fastest at about `22.7 ms + 1.6 ms = 24.3 ms`. `vision=NPU_CORE_0, policy=NPU_CORE_1` was about `24.7 ms`, and other tested splits were similar/slower. For the first env-gated RKNN modeld implementation, use core0 for both vision and policy if chasing lowest sequential latency, while keeping env overrides/logging so later dmonitoring or concurrency tests can split cores if needed.
- Backup point for this RKNN/core0 checkpoint: `AI/backups/rknn-core0-checkpoint-20260627-215841.patch`, `AI/backups/rknn-core0-checkpoint-20260627-215841.manifest.txt`, and `AI/backups/rknn-core0-checkpoint-untracked-text-20260627-215841.tar.gz`.
- Tinygrad fallback remains required for the first RKNN modeld integration even though DMA-BUF/zero-copy exists. DMA-BUF currently proves camera-to-UI fd transport, not model correctness; `modeld` still refuses fd-only external VisionIPC buffers. The first RKNN path should be explicit/env-gated, copy-first, core0/core0, with finite-output checks and timing logs. Tinygrad is the known-good fallback if RKNN load/init/run fails, outputs NaN/Inf or implausible tensors, or live IMX415 frame validation/parity is not yet trusted. Direct RKNN fd/DMA-BUF input and C++/Cython should come after live-frame correctness.
- Clarification: RKNN runtime availability is already proven on the Orange Pi (`rknnlite` loads/runs the FP16 vision and policy `.rknn` files). The fallback is not because RKNN RT is missing; it is because modeld integration can still fail at higher levels: frame preprocessing/layout, input order, hidden-state queue discipline, policy output interpretation, finite/sanity checks, or live-frame correctness. After the RKNN path is proven on live IMX415 frames, fallback can be kept as an env switch/recovery path rather than part of normal fast execution.
- On 2026-06-27, the first env-gated Python RKNN modeld path was implemented in `selfdrive/modeld/modeld.py`. It is off by default and enabled by `OPENPILOT_MODELD_BACKEND=rknn` or `USE_RKNN=1`; it loads `driving_vision.rknn`/`driving_policy.rknn`, defaults to core0/core0, uses NHWC vision input and FP16 casts by default, checks finite/empty/too-large outputs, logs RKNN vision/policy timing, reuses the existing parser/hidden-state/policy/publish path, and still uses copy-first VisionIPC buffers. Tinygrad fallback is only available if the local Tinygrad artifacts exist. Direct RKNN fd/DMA-BUF input is still future work.
- On 2026-06-27, split RKNN metadata was generated with `tools/rk3588/write_split_rknn_metadata.py` and copied to the Orange Pi. The generated `driving_vision_metadata.pkl` and `driving_policy_metadata.pkl` files are ignored by `.gitignore`, so regenerate/copy them when needed. Vision output metadata uses `(1,1576)` with `hidden_state` at `1064:1576`; policy output metadata uses compact `(1,1000)` with `plan 0:990`, `desire_state 990:998`, and `desired_curvature 998:1000`.
- Live Orange Pi RKNN modeld smoke passed on 2026-06-27 using `/dev/video11` copy-first IMX415 frames, core0/core0, RKNNLite2, and `RKNN_CPU_PREPROCESS=1`. It produced repeated `RKNN modeld timing` and `modelV2_publish` logs. Representative timings: vision RKNN about `21.4-24.1 ms`, policy RKNN about `1.8-2.6 ms`, and total model execution with Python CPU preprocess/publish about `39.5-48.8 ms`. The process exited only because the 60-second `timeout` wrapper returned `124`.
- Two RK OpenCL preprocessing blockers were found before the CPU smoke path: `DrivingModelFrame.prepare()` failed at `clEnqueueCopyBuffer`, and `ModelFrame.buffer_from_cl()` failed at `clEnqueueReadBuffer`. The current CPU preprocess smoke path proves live camera-to-RKNN-to-parser-to-publish wiring only; final work must replace it with calibrated/faster preprocessing and later C++/Cython or direct RKNN memory input.
- Clarification on the RKNN smoke caveat: RKNN/NPU inference did not fail. The failure was in the existing `DrivingModelFrame` OpenCL preprocessing/readback path before RKNN received input. On RK3588, OpenCL returned an error for CL buffer copy/readback and the C++ code asserts on non-`CL_SUCCESS`, aborting modeld. The temporary `RKNN_CPU_PREPROCESS=1` path avoids that failing OpenCL path to prove RKNN parser/publish. The desired faster replacement can be GPU/OpenCL if the RK3588 CL buffer path is fixed, but RGA or C++ CPU/OpenCV preprocessing may be more practical before direct RKNN/DMA-BUF input.
- On 2026-06-27, `tools/rk3588/probe_opencl_copy_read.cpp` was added and run on the Orange Pi. The standalone Mali-G610 OpenCL probe passed: context/queue creation, device buffers, same-buffer temporal-shift `clEnqueueCopyBuffer`, subbuffer copy, `clFinish`, and `clEnqueueReadBuffer` all returned `CL_SUCCESS`. This means RK3588 OpenCL basic copy/read is healthy; the modeld failure is more likely in the live VisionIPC CL buffer, transform kernel/queue state, or modeld buffer-chain usage, not a blanket OpenCL driver inability.
- Follow-up on 2026-06-27: `selfdrive/modeld/models/commonmodel.cc/.h` were patched with explicit OpenCL error logging and a stabilizing `clFinish(q)` after `run_transform()` in `DrivingModelFrame::prepare()`. After rebuilding `selfdrive/modeld/models/commonmodel_pyx.so` on the Orange Pi with SCons, the normal OpenCL preprocessing path ran successfully with `RKNN_CPU_PREPROCESS=0` and `RKNN_DUPLICATE_CURRENT_FRAME=0`. Clean 15-second live IMX415 RKNN run stats: model execution `n=41 avg=37.293 ms min=35.25 p50=37.395 p95=39.273 max=40.613`; RKNN vision `avg=23.037 ms`; RKNN policy `avg=2.217 ms`. This means step 1 OpenCL diagnostic/fix succeeded enough to remove the Python CPU preprocess workaround for this smoke path.
- On 2026-06-27, `tools/replay` was checked for overlay validation. The Python replay visualizer (`tools/replay/ui.py` plus `tools/replay/lib/ui_helpers.py`) can sanity-check camera frames plus `modelV2` lanes/path/road edges and `radarState` leads, but it does not use the Qt `ModelRenderer`. The exact Qt overlay chain is tested by running C++ `tools/replay/replay` to publish replay VisionIPC/log messages, then running `selfdrive/ui/ui`; the UI path is `AnnotatedCameraWidget` -> `ModelRenderer::draw()` using `modelV2` and `radarState`. For current RKNN live validation, running live IMX415 camerad + RKNN modeld + full UI is the direct check; replay becomes most useful after recording/logging a route from the Orange Pi for repeatable inspection.
- Because the car is on a test bench and cannot point at real road scenes, `tools/rk3588/run_replay_overlay_bench.sh` was added as the replay overlay launcher. `qt` mode runs C++ replay plus the real Qt UI to exercise `AnnotatedCameraWidget`/`ModelRenderer`; `python` mode runs C++ replay plus `tools/replay/ui.py` for quick OpenCV overlay sanity. Local PC build was blocked by missing `qmake`, and SSH to `d@orangepi.local` failed due authentication in this session.
- Orange Pi replay bench follow-up on 2026-06-28: SSH succeeded with the provided password, `tools/replay/replay` was built on the Orange Pi with `scons -j2`, and `tools/rk3588/run_replay_overlay_bench.sh qt --demo` ran against the demo route. Replay loaded `a2a0ccea32023010|2023-07-27--13-01-19` with 13 valid segments, started the `camerad` VisionIPC listener, and launched `selfdrive/ui/ui` without a Qt crash. An X screenshot was captured and converted to PNG at `/tmp/rk3588_replay_ui.png`; it shows replay road video, HUD, calibration alert, and faint model overlay geometry behind it. A later `--start 120` capture landed on the offroad/settings view, so the first capture is the useful overlay proof. The `auth.json` parse warning appeared but did not prevent demo route loading.
- Replay bench diagnosis on 2026-06-28: this checkout has only one built-in `DEMO_ROUTE`, `a2a0ccea32023010|2023-07-27--13-01-19`. The demo route is fully calibrated after segment 0; rlogs for segments 1-3 have about 1200 `modelV2` and camera messages each, `radarState`, and `liveCalibration` calibrated 100%, but no `selfdriveState`. Qt `ModelRenderer::draw()` requires fresh `liveCalibration` and `modelV2` after the UI enters started, so later captures with `--start 60` showed path/lane/road-edge overlays. Lane stats explain the faint/uneven overlay: inner lane probs are strong, outer lane probs vary, and one road-edge std is often high.
- A second public/downloadable process-replay route was tested on Orange Pi: `02c45f73a2e5c6e9|2021-01-01--19-08-22--1` (Hyundai Sonata). C++ replay could download/load it, but Qt stayed offroad because segment 1 has `pandaStates=0` and `selfdriveState=0` even though it has `deviceState`, `carState`, `carParams`, `roadCameraState`, `modelV2`, `radarState`, and `liveCalibration`. In `selfdrive/ui/ui.cc`, `scene.started = deviceState.started && scene.ignition`, and ignition depends on panda state; without panda ignition the real Qt onroad overlay path will not show. Use this route for data/log inspection, or add a bench-only panda/selfdrive-state publisher to force Qt onroad for overlay screenshots.
- `tools/rk3588/inspect_replay_route.py` now summarizes replay overlay inputs and optional `--model-stats`: counts for `modelV2`, `radarState`, `liveCalibration`, `selfdriveState`, `deviceState`, `pandaStates`, `carParams`, `carState`, `roadCameraState`, plus lane probabilities, road-edge stds, path-y samples, and lane-change-state counts. Use it before trusting a replay route for Qt overlay validation.
- First-model replay focus on 2026-06-28: use only the built-in demo route as the active Qt overlay baseline because it is the route that actually played and showed the real UI overlays reliably. Recorded `modelV2.modelExecutionTime` on demo segments 1-3 was about `24.5 ms` average, with observed per-segment min/max around `19.7-26.7 ms`. This timing is from logged replay `modelV2`, not the live RKNN runtime. Other downloaded routes that produced an empty/blank UI are deferred; do not judge RKNN lane correctness from those blank replay attempts.
- Replay overlay diagnostic rule: if the first working replay shows wrong/faint lane/path/road-edge overlays, do not automatically call it a model mistake. Replay draws already-recorded `modelV2` plus `liveCalibration` through Qt. Bad replay lines can come from weak/uncertain logged model outputs, calibration/projection mismatch, UI renderer/projection bugs, route scene quality, or stale/missing messages. It points to a model/output problem only if the raw logged `modelV2` values themselves are bad while calibration and renderer inputs are valid. Use `inspect_replay_route.py --model-stats` to separate logged-model uncertainty from Qt drawing issues.
- C++/RGA preprocessing checkpoint on 2026-06-28: Orange Pi had `/dev/rga` and `librga2` installed but no headers, so `librga-dev` was installed from the configured Rockchip multimedia PPA. Added `tools/rk3588/probe_rga_preprocess.cpp` to benchmark synthetic tight `1280x720` NV12 -> `512x256` NV12 RGA resize plus CPU pack into the openpilot 6-plane `(6,128,256)` tensor layout. On Orange Pi, `g++ -std=c++17 -O2 -Wall -Wextra tools/rk3588/probe_rga_preprocess.cpp -o /tmp/probe_rga_preprocess -lrga && /tmp/probe_rga_preprocess 500` passed with RGA resize avg `1.259 ms`/p95 `1.290 ms` and CPU pack avg `0.120 ms`/p95 `0.121 ms`. This proves RGA is fast enough for resize/format staging, but it does not yet replace the existing OpenCL perspective warp or validate model-output parity.
- RGA warp limitation and C++ fallback benchmark on 2026-06-28: the installed Rockchip RGA headers expose crop/resize/rotate/flip but no arbitrary 3x3 affine/perspective/homography API, so RGA cannot directly replace modeld's calibrated `warpPerspective` transform. Added `tools/rk3588/probe_cpp_warp_preprocess.cpp`, which mirrors the OpenCL bilinear homography math and packs directly to `(6,128,256)`. On Orange Pi, `g++ -std=c++17 -Ofast -mcpu=native ...` plus `taskset -c 4` measured exact C++ warp+pack avg `5.072 ms`, p95 `5.089 ms`, max `5.113 ms` over 500 loops. Decision: use RGA only for resize/format-staging cases or future crop/scale shortcuts; for correctness-preserving modeld acceleration, next implement an env-gated C++ warp/pack extension and compare its tensors/RKNN outputs against the current OpenCL path before enabling it.
- `RKNN_PREPROCESS_BACKEND=cpp` was implemented on 2026-06-28. `DrivingModelFrame.prepare_cpu(...)` in `selfdrive/modeld/models/commonmodel.cc/.h` performs the same bilinear homography and 6-plane packing as the OpenCL path, exposed through `commonmodel_pyx.pyx`, and selected in `selfdrive/modeld/modeld.py`. The old smoke knob `RKNN_CPU_PREPROCESS=1` maps to `RKNN_PREPROCESS_BACKEND=python_cpu`; default remains `opencl`. Orange Pi build required `PATH=$PWD/.venv/bin:$PATH scons -u -j2 selfdrive/modeld/models/commonmodel_pyx.so`. Live `/dev/video11` RKNN smoke with `RKNN_PREPROCESS_BACKEND=cpp` ran until timeout and published RKNN timings; after an aarch64 `-O3` build tweak, averages were vision `22.676 ms`, policy `2.209 ms`, C++ preprocess for both vision tensors `13.893 ms`, sum `38.779 ms`. This proves the env-gated C++ path works, but it is not faster than the previous OpenCL-preprocess smoke yet; next work is parity plus optimization or keeping OpenCL as the faster current path.
- DMA-BUF/zero-copy clarification on 2026-06-28: DMA-BUF was used in development as a validated/proven guarded path, not as the active full driving/model runtime. Completed: `/dev/video11` `VIDIOC_EXPBUF` exported fds, VisionIPC external-fd producer exists behind `IMX415_VIPC_EXTERNAL_FDS=1`, and Qt CameraWidget EGLImage import displayed the live IMX415 camera with `QT_XCB_GL_INTEGRATION=xcb_egl QT_OPENGL=es`. Not active: full zero-copy UI+model runtime, model overlays in external-fd mode, modeld/RKNN direct fd input, and safe consumer ACK/release lifetime. Active full runtime remains copy-first `CameraV4L2NV12 -> VisionIPC -> modeld/UI`.
- RKNN/comma-style timing comparison on 2026-06-28: the fastest validated live Orange Pi RKNN path with OpenCL preprocessing measured model execution avg `37.293 ms`, p50 `37.395 ms`, p95 `39.273 ms`, max `40.613 ms`; RKNN vision alone averaged `23.037 ms` and policy `2.217 ms`. The first working built-in replay route's logged `modelV2.modelExecutionTime` averaged about `24.5 ms` with observed min/max around `19.7-26.7 ms`. This means the Orange Pi full live path is about `12.8 ms` slower, or about `1.52x` the replay baseline, but the raw RKNN vision+policy time is already close to that replay number. The remaining gap is mostly preprocessing, copy/data movement, Python wrapper/publish overhead, and live-camera wiring. It is under a 20 Hz/50 ms frame budget, but above a strict 30 Hz/33.3 ms total-model budget.
- Timing budget clarification: `20 Hz` means 20 model/camera cycles per second, so each cycle has `1000/20 = 50 ms`; `30 Hz` means 30 cycles per second, so each cycle has `1000/30 = 33.3 ms`. The current `~37.3 ms` Orange Pi RKNN/OpenCL modeld path has headroom for 20 Hz but is too slow for a strict 30 Hz cycle unless reduced below about `33 ms`.
- IMX415 cadence clarification: `tools/webcam/camerad.py` was changed from a hardcoded `Ratekeeper(20)` to configurable `IMX415_CAMERA_FPS`/`WEBCAM_FPS`, defaulting the IMX415 producer to `30 Hz` because `/dev/video11` validated around `30 FPS`. This reduces producer-side throttling and gives UI/model/logging clients fresher frames; it does not mean the RKNN model loop is already guaranteed to process every frame at 30 Hz. Set `IMX415_CAMERA_FPS=20` if the goal is a conservative 20 Hz producer while optimizing model latency.
- C++ preprocess optimization note on 2026-06-28: `RKNN_PREPROCESS_BACKEND=cpp` currently preserves the calibrated OpenCL warp semantics but is not optimized; live IMX415 RKNN smoke measured C++ preprocess for both tensors at about `13.893 ms`. The hot path in `selfdrive/modeld/models/commonmodel.cc` recomputes homography math, `rint/lrint`, bilinear weights, clamps, and six plane samples per output pixel each frame. Best reductions are: precompute remap/index/weight tables when calibration changes, replace per-pixel floating round/weight math with fixed-point/integer math, add NEON/SIMD and row threading on A76 cores, avoid temporal-history memmove with a ring/pointer swap, build with RK3588-specific flags such as `-mcpu=native`, and avoid duplicate work for single-camera road/wide inputs only after tensor parity proves it is safe. Until then, OpenCL preprocessing remains the fastest validated path.
- Downstream safety/actuation clarification on 2026-06-28: UI changes affect display/overlay only. The real driving chain remains `modeld -> modelV2/drivingModelData/cameraOdometry -> plannerd/radard/locationd/selfdrived/controlsd -> carControl -> card -> CI.apply() -> sendcan -> pandad/Panda/CAN`. Current source verifies `plannerd` polls `modelV2`, `controlsd` uses `modelV2.action.desiredCurvature` and planner outputs to produce `carControl`, `selfdrived` watches `modelV2` for lane change/FCW/model lag events, and `card` converts `carControl` through the car interface into CAN sends. We changed the camera/model/UI producer side, not the planner/controlsd/Panda safety semantics.
- Downstream chain audit on 2026-06-28: `AI/pipeline.md` now includes the confirmed driving/control path after `modeld`. Static source audit found the chain intact: `modeld.py` publishes `modelV2`, `drivingModelData`, and `cameraOdometry`; `plannerd.py` polls `modelV2`; `radard.py` reads `modelV2` velocity/leads; `calibrationd.py` and `locationd.py` poll `cameraOdometry`; `selfdrived.py` watches `modelV2` plus Panda/control state; `controlsd.py` reads `modelV2.action.desiredCurvature` and `longitudinalPlan` and publishes `carControl`; `card.py` calls `CI.apply()` and publishes `sendcan`; native `pandad` subscribes `sendcan` and calls `panda->can_send(...)`. This proves source wiring, not physical vehicle actuation; Panda/CAN hardware validation is still required.
- Repo audit before Orange Pi sync on 2026-06-28: static/syntax/source-contract checks passed before committing/copying. Passing checks included `git diff --check`, Python compile checks for changed modeld/webcam/RK3588 tools and downstream control files, shell syntax for RK3588 scripts, and source-chain audit for `modeld -> modelV2 -> plannerd/radard/locationd/selfdrived/controlsd -> carControl -> card -> sendcan -> pandad/Panda`. Local SCons dry-run was blocked by missing `qmake` on this PC, not by a source error; repeat build validation on Orange Pi after sync.
