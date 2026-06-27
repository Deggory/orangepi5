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
- DMA-BUF export probe on 2026-06-26: `tools/webcam/imx415_camera.py` gained `IMX415_CAMERA_DMABUF_EXPORT=1`, which calls `VIDIOC_EXPBUF` for each V4L2 capture buffer. Orange Pi `/dev/video11` exported fds `[11, 13, 15, 17]` and still streamed at about `30 FPS`. This validates kernel/RKISP DMA-BUF export only; VisionIPC/EGLImage/RKNN external-fd consumption is not implemented yet.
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
- Next set after the current IMX415 pipeline checkpoint: measure end-to-end latency before optimizing further. Priority order is T1 camera timestamp to VisionIPC send, T2 camera timestamp to modeld receive, T3 camera timestamp to UI receive/paint, then verify modelV2/overlay output. After measurements, either keep copy-first as stable fallback and implement UI EGLImage for fd-only DMA-BUF, or move modeld/RKNN direct fd input if model timing is the real bottleneck.
- Local audit on 2026-06-27: `git diff --check`, `git -C msgq_repo diff --check`, and `python3 -m py_compile tools/webcam/imx415_camera.py tools/webcam/camerad.py selfdrive/modeld/modeld.py` passed. Native build/tests could not be rerun in this local environment because top-level SCons lacks `qmake`, direct `msgq_repo` SCons lacks `clang++`, and no usable pytest/venv exists here. The audit found no local syntax/whitespace issue, but the external-fd path remains experimental and guarded; copy-first remains the stable active runtime.
- Audit risk: `cereal/services.py` still declares `roadCameraState` at 20 Hz, while `tools/webcam/camerad.py` now defaults the IMX415 producer to 30 Hz. This was intentional for fast bring-up, but the full manager/model/UI stack should be checked for dropped frames, service frequency warnings, and stable overlay behavior before making 30 Hz permanent.
