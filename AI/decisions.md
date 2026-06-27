# AI Decisions

Durable decisions, fixes, and why they were made.

## 2026-06-24 - Hard-Code Intro Onboarding Bypass

Decision:

- Hard-code the intro Terms + Training bypass in `selfdrive/ui/qt/offroad/onboarding.cc`.

Reason:

- On `master-rk3588`, the training/onboarding screen can get stuck due to UI resolution/input issues.
- The app already uses versioned params to decide whether onboarding is complete.
- Writing the current `TermsVersion` and `TrainingVersion` into the accepted/completed params preserves the expected startup state.

Implementation:

- `HasAcceptedTerms` is set to the current `TermsVersion`.
- `CompletedTrainingVersion` is set to the current `TrainingVersion`.
- `accepted_terms` and `training_done` are set to `true`.

Commit:

- `30714ab3 Bypass intro onboarding screens`

Scope:

- Only affects onboarding flow.
- Does not affect camera calibration.
- Does not bypass safety checks.
- Does not modify lateral/longitudinal control.

## 2026-06-24 - Add Repo-Local AI Memory Files

Decision:

- Add separate files for persistent AI notes, questions, and decisions:
  - `AI/memory.md`
  - `AI/questions.md`
  - `AI/decisions.md`

Reason:

- Repeated `/understand-chat` questions should reuse learned repo facts instead of repeatedly searching the full codebase.
- Keeping these notes in-repo makes them visible in GitHub and easy to inspect/edit.
- `AI/commit.md` already exists as a commit/reference document, so memory should stay separate.

## 2026-06-24 - Make AI And Omniscient The Default Context

Decision:

- Add root `AGENTS.md` and update `CLAUDE.md` so future coding-agent sessions know to check `AI/` and `AI/Omniscient/` before broad source search for `/understand-chat` style questions.

Reason:

- The user does not want to repeatedly remind the agent to inspect these folders.
- Reusing `AI/memory.md`, `AI/questions.md`, `AI/decisions.md`, `AI/commit.md`, and `AI/Omniscient/` should reduce repeated token use.
- Questions, facts, and decisions should be recorded as part of the answer workflow.

Implementation:

- Root `AGENTS.md` defines the memory-first rule, required memory updates, and source priority.
- `CLAUDE.md` now points agents to `AGENTS.md`, `AI/`, and `AI/Omniscient/`.
- `AI/memory.md` now documents the default source order and update requirements.

## 2026-06-24 - Move Knowledge Artifacts Under AI

Decision:

- Make `AI/` the canonical home for repo knowledge artifacts.

Implementation:

- Moved `.understand-anything/` to `AI/understand-anything/`.
- Moved `Omniscient/` to `AI/Omniscient/`.
- Added root compatibility symlink `.understand-anything -> AI/understand-anything`.
- Added root compatibility symlink `Omniscient -> AI/Omniscient`.
- Updated AI/agent docs to point to the new canonical paths.
- Updated `.gitignore` ignore rules for the moved temporary and large generated files.

Reason:

- The user wants all AI knowledge/context artifacts grouped under `AI/`.
- Compatibility symlinks preserve existing `/understand-chat` behavior and older path references.

## 2026-06-24 - Add `/AI` Knowledge-Folder Command Convention

Decision:

- Treat user requests beginning with `/AI` or `/Ai` as explicit requests to answer from the full `AI/` folder context first.

Implementation:

- Updated `AGENTS.md` with a `/AI` Context Command section.
- Updated `CLAUDE.md` to document the same behavior.
- Updated `AI/memory.md` with `/AI` command behavior and source order.
- Recorded the user question in `AI/questions.md`.

Expected behavior:

- Check memory, questions, decisions, commit notes, relevant top-level `AI/*.md` files, `AI/Omniscient/`, and `AI/understand-anything/knowledge-graph.json`.
- Use source code afterward only when exact verification, missing context, or safety-critical behavior requires it.

## 2026-06-24 - Append External RK3588 Review To Commit Notes

Decision:

- Add the attached Orange Pi `master-rk3588` review result to `AI/commit.md` as a separate section rather than replacing existing commit reference notes.

Implementation:

- Added `SECTION 6 - EXTERNAL REVIEW RESULT ADDED 2026-06-24`.
- Preserved the review's key commit table, architecture pipeline, IMX415 `/dev/video11` startup notes, strengths, limitations, and overall judgment.
- Converted symbols and formatting to repository-friendly markdown while keeping the substance intact.

Reason:

- `AI/commit.md` is the branch commit reference file, so the review belongs there as an additional review snapshot.

## 2026-06-24 - Add AI Agent Workflow Guidance

Decision:

- Add repo-local AI-agent workflow guidance inspired by Memanto, Ponytail, and practical engineering skills.

Implementation:

- Added `AI/agent-workflow.md`.
- Updated `AGENTS.md` to reference the workflow discipline.
- Updated `CLAUDE.md` because Claude-style agents should see this rule at startup.
- Updated `AI/memory.md` and `AI/questions.md`.

Reason:

- The user expects to use AI agents for most coding work and has limited manual coding knowledge.
- The repo needs agent behavior that preserves context, avoids overbuilding, and keeps Orange Pi 5/RK3588 changes small and reviewable.
- External tools can help globally, but broad third-party agent frameworks should not be copied into the driving source tree.

## 2026-06-24 - Add Task-Master-Style Roadmap Planning Guidance

Decision:

- Add task-master-style planning guidance to the local AI workflow without installing or vendoring `claude-task-master`.

Implementation:

- Updated `AI/agent-workflow.md` with a "Roadmap Planning" section.
- Updated `AI/memory.md` and `AI/questions.md`.

Reason:

- The project can grow into multiple connected tracks: camera, modeld, RK3588 performance, UI, calibration, Panda/CAN, and testing.
- The user wants AI agents to help break large goals into smaller tasks.
- Keeping planning as markdown in `AI/` avoids adding another framework to safety-critical driving source code.

## 2026-06-24 - Add Core RK3588 Commit Chain To Commit Notes

Decision:

- Add the user's short RK3588 commit chain to `AI/commit.md` as a quick-reference section.

Implementation:

- Added `SECTION 2.0 - Core RK3588 Commit Chain`.
- Preserved the existing full chronological timeline as `SECTION 2.1`.

Reason:

- The existing timeline is detailed, but the short chain makes the main Orange Pi 5/RK3588 progression easier to understand.
- `b51be4e29 feat(selfdrive): Make op run` is marked as the foundational commit.
- `3ad69b20b fix(lon): Change LEAD_DANGER_FACTOR` is marked as the branch snapshot HEAD.

## 2026-06-24 - Add Authoritative Repository Working Map

Decision:

- Create `AI/sunnypilot.md` as the authoritative human-readable working map for this repo.

Implementation:

- Added `AI/sunnypilot.md`.
- Used Omniscient repository indexes for folder/subfolder inventories and runtime process mapping.
- Used targeted `AI/repomix.md` snippets for key files: `cereal/services.py`, `system/manager/process_config.py`, `tools/webcam/camerad.py`, `sunnypilot/modeld_v2/modeld.py`, and `openpilot/__init__.py`.
- Updated `AI/memory.md` and `AI/questions.md`.

Reason:

- The user wants a plain-English description of what each major folder/subfolder does, beyond the Understand Anything graph.
- The repo already has exhaustive raw file inventories in Omniscient, so `AI/sunnypilot.md` should be the readable guide and point to Omniscient for full file listings.

## 2026-06-24 - Add Process Table And Model Runner Selection To Working Map

Decision:

- Expand `AI/sunnypilot.md` with a quick-reference process table and model-runner selection notes.

Implementation:

- Added environment variable notes for `USE_WEBCAM` and `NO_DM`.
- Added camera, model, sunnypilot model, location, controls/car, and system/hardware process tables.
- Added `get_active_model_runner()` behavior from `sunnypilot/models/helpers.py`.
- Added `ModelManager_ActiveBundle` and `ModelRunnerTypeCache` param explanations.

Reason:

- The user wants `AI/sunnypilot.md` to be a practical working guide, not only a folder map.
- Process selection is the main switchboard for Orange Pi 5/RK3588 camera and model bring-up.

## 2026-06-24 - Add Modeld Pipeline Details To Working Map

Decision:

- Expand `AI/sunnypilot.md` with stock, Tinygrad/ONNX, and SNPE/native modeld pipeline details.

Implementation:

- Added stock `selfdrive/modeld/modeld.py` activation, VisionIPC stream detection, publishers, subscribers, and model artifact notes.
- Added `sunnypilot/modeld_v2/modeld.py` activation, runner selection, `ModelRunner` interface, metadata loading, and custom bundle behavior.
- Added `sunnypilot/modeld` SNPE/native process notes.
- Added model files present in `selfdrive/modeld/models/`, `sunnypilot/modeld/models/`, and `sunnypilot/modeld_v2/models/`.

Reason:

- The model pipeline is central to RK3588/Orange Pi 5 work.
- Future RKNN/NPU work should happen behind a runner boundary, especially around `sunnypilot/modeld_v2/model_runner.py`, rather than by rewriting the whole model daemon.

## 2026-06-24 - Add Controls, Location, UI, Hardware, Build, And Quick Reference Notes

Decision:

- Expand `AI/sunnypilot.md` with more operational architecture notes for Orange Pi 5/RK3588 work.

Implementation:

- Added controls architecture details for `controlsd.py`, `plannerd.py`, `card.py`, and `selfdrived.py`.
- Added current location/IMU behavior drift: direct accelerometer/gyroscope drain is commented out, `sensors_valid` is hardcoded true, and initialization uses `sm.all_checks()`.
- Added `selfdrived` `NO_DM`/camera/sensor relaxation notes.
- Added model tensor layout warning for Tinygrad NCHW-like input versus possible RKNN NHWC needs.
- Added UI adaptation notes for small display behavior and UI/soundd processes.
- Added longitudinal control commit and `LEAD_DANGER_FACTOR` current source location/value.
- Added current hardware abstraction note: no `RK3588Hardware` class exists in this checkout, and `PC = not TICI`.
- Added build system notes and quick reference card.
- Added current message flow and service frequency table.

Reason:

- The user wants `AI/sunnypilot.md` to become the practical authoritative guide for AI agents working on this project.
- Several pasted notes described desired/future RK3588 behavior, so the saved doc separates current-source facts from future RK3588 port requirements.

## 2026-06-24 - Add RK3588 CPU Pinning And Real-Time Scheduling Note

Decision:

- Add the user's Orange Pi 5/RK3588 `modeld` latency guidance to the AI knowledge folder.

Implementation:

- Added `AI/Omniscient_Orange_Pi_5.md` section `5.6 CPU pinning and real-time scheduling for consistent latency`.
- Recorded the durable summary in `AI/memory.md`.
- Logged the question in `AI/questions.md`.

Reason:

- `modeld` latency on RK3588 depends on both CPU core choice and scheduler interruption behavior.
- Pinning `modeld` to Cortex-A76 cores `4-7` avoids slower Cortex-A55 cores `0-3`.
- `SCHED_FIFO` priority 54 is the documented intended policy for reducing scheduler-caused frame latency spikes.

## 2026-06-25 - Add RK3588 Process To Core Mapping

Decision:

- Add a concrete Orange Pi 5/RK3588 process affinity and priority table to the hardware guide.

Implementation:

- Added `AI/Omniscient_Orange_Pi_5.md` section `5.7 Process to core mapping`.
- Updated `AI/memory.md` with the process/core/priority summary.
- Logged the user request in `AI/questions.md`.

Reason:

- The previous note explained why A76 pinning and real-time scheduling matter.
- This table records the intended mapping for `camerad`, `modeld`, `locationd`, `controlsd`, `card`, and `ui`.

## 2026-06-25 - Add RK3588 Sysfs Thermal And Frequency Notes

Decision:

- Add a concrete sysfs reference for Orange Pi 5/RK3588 CPU governor, NPU frequency, thermal-zone identification and fan PWM control.

Implementation:

- Added `AI/Omniscient_Orange_Pi_5.md` section `32.1 Sysfs, thermal and frequency brain`.
- Updated `AI/memory.md` with the durable sysfs paths, target frequencies and thermal policy.
- Logged the user request in `AI/questions.md`.

Reason:

- Stable RK3588 latency depends on frequency control and cooling, not only process affinity.
- Thermal-zone and `hwmon` numbering can vary, so the guide records inspection commands instead of relying only on fixed paths.

## 2026-06-25 - Add RK3588 Frequency Locking And Kernel Validation Notes

Decision:

- Expand the Orange Pi 5/RK3588 hardware guide with production-oriented frequency locking and kernel performance validation guidance.

Implementation:

- Added `AI/Omniscient_Orange_Pi_5.md` section `32.2 Hardware frequency locking and dynamic sysfs detection`.
- Added `AI/Omniscient_Orange_Pi_5.md` section `32.3 Kernel speed and real-time performance validation`.
- Updated `AI/memory.md` with boot locking, dynamic sysfs search, NPU/DMC targets, camera FPS validation, IRQ/DMA checks, realtime permissions and thermal rules.
- Logged the user request in `AI/questions.md`.

Reason:

- Frequency locking must be persistent and root-owned, not a one-off shell action.
- RK3588 sysfs paths can vary, so runtime code and docs should search dynamically.
- Stable latency requires measuring and verifying CPU/NPU/DMC/camera/IRQ/DMA/thermal behavior under load before deeper model or kernel tuning.

## 2026-06-25 - Use External RK3588 Tools As References

Decision:

- Use `rkmon`, `sbc-bench.sh`, `arch-rock-config`, and `acu` as reference patterns, not vendored project dependencies.
- Prefer a root-owned systemd service plus a standalone `rk3588_health_check.sh` first; sunnypilot manager should initially validate/read hardware status rather than directly own privileged sysfs writes.

Reason:

- RK3588 sysfs paths vary by kernel and board image.
- Privileged frequency/fan writes are safer as a small boot-time hardware policy layer before deeper driving-stack integration.

## 2026-06-25 - Create Orange Pi 5 RKNN Roadmap

Decision:

- Added `AI/roadmap.md` as the working roadmap for Orange Pi 5/RK3588 sunnypilot bring-up.
- First target is deliberately narrow: one IMX415 road camera and only `driving_vision.rknn` plus `driving_policy.rknn` on RKNNLite.
- External repo ideas must remain separated by repo; `Deggory/enhancedopenpilot` is recorded as repo 1 with its own ideas and adoption notes.

Reason:

- The user's real goal is a working Orange Pi 5 sunnypilot port, not a broad Orange Pi hardware encyclopedia.
- Keeping repo ideas separate avoids mixing multi-camera/BrownPanda/AX650N features into the first IMX415 + RKNN driving-model milestone.

## 2026-06-25 - Add EXO Repo As Separate RKNN Roadmap Source

Decision:

- Added `Deggory/openpilot-EXO-` branch `EOP10` as `External Repo 2` in `AI/roadmap.md`.
- Kept EXO's ideas separate from `Deggory/enhancedopenpilot`.
- Recorded EXO as the source for centralized `inferenced` HAL, model manifest/checksum discipline, simple vision/policy RKNN conversion, platform-aware NPU core masks, V4L2 dynamic discovery and RK3588 systemd/environment setup.

Reason:

- EXO proposes a different architecture from repo 1: modeld uses a centralized inference daemon instead of owning RKNNLite directly.
- This should remain an option for a later architecture phase, while the first IMX415 + vision/policy RKNN milestone stays narrow.

## 2026-06-25 - Add cwal1220 RK3588 Branch As Third Roadmap Source

Decision:

- Added `cwal1220/openpilot_rk3588` branch `codex/rk3588-orangepi5-port` as `External Repo 3` in `AI/roadmap.md`.
- Used the requested branch, not `master`.
- Recorded this repo separately as the source for concrete Orange Pi 5 RKNN conversion results, env-gated RKNN modeld backend, webcam tight-NV12/intrinsics fixes, ONNX/RKNN parity tools and live RKNN smoke-runner validation.

Reason:

- This branch contains the most direct Orange Pi 5 validation data among the three reviewed repos.
- Its strongest value is practical validation and preprocessing correctness, not a broad architecture import.

## 2026-06-25 - Add bukapilot Production Model Source As Fourth Roadmap Source

Decision:

- Added `kommuai/bukapilot` branch `18-6-26` as `External Repo 4` in `AI/roadmap.md`.
- Kept it separate from the first three repos as the production RKNN hardening reference.
- Recorded its model-folder packaging, RKNN default with `USE_RKNN=0` fallback, Python and C++/Cython RKNN runners, NPU core partitioning, capture/replay diagnostics and hidden-state collapse warnings.

Reason:

- The user identified this branch as a production model that runs on-road.
- Its most important lesson for Orange Pi 5 is validation discipline: fast RKNN inference is not sufficient unless hidden-state, sliced outputs and rare bad frames are checked against ONNX/tinygrad.

## 2026-06-25 - Store Raw RK3588 Porting Brain Dump

Decision:

- Created `AI/ramdom.md` from the user's pasted attachment.
- Added a header marking it as raw unaudited reference data.
- Noted that the pasted text references a root `BRAIN.md`, but no root `BRAIN.md` existed in this checkout when checked.

Reason:

- The pasted data may be useful later, but it should not override curated memory, roadmap notes, or current source verification until audited.

## 2026-06-25 - Append Pending RK3588 Port Plan To Raw Notes

Decision:

- Appended the user's `RK3588_PORT_PLAN.md` draft to `AI/ramdom.md`.
- Kept it under a separate `Additional Raw Plan` heading.
- Left it categorized as pending, unaudited reference data rather than a source-verified implementation plan.

Reason:

- The plan is useful for future RK3588 work, but its paths and claims still need verification against the current sunnypilot-pc source and curated roadmap before implementation.

## 2026-06-25 - Add RK3588 BRAIN v10.5 Reference

Decision:

- Created `AI/BRAIN.md` from the user's pasted `BRAIN.MD` v10.5 attachment.
- Recorded it as an important RK3588/OpenPilot reference for Orange Pi 5, IMX415, producer-side patching, RKNN runner architecture, sysfs frequency locking, V4L2 camera bring-up and validation.
- Kept the current-source verification rule in memory.

Reason:

- The BRAIN document is useful as a consolidated project reference, but implementation still must follow the actual current repo layout and safety-critical source behavior.

## 2026-06-25 - Append RK3588 Port Analysis To Commit Notes

Decision:

- Appended the user's pasted `RK3588 Port Analysis` attachment to `AI/commit.md`.
- Kept it as an added reference section rather than replacing existing commit notes.
- Recorded the durable takeaway in `AI/memory.md`.

Reason:

- The attachment is useful branch-history context for `master-rk3588`, especially the distinction between a generic Linux/Orange Pi bring-up branch and a fully optimized RK3588 NPU production port.

## 2026-06-25 - Reorganize Commit Notes Into Ordered Reference

Decision:

- Rewrote `AI/commit.md` as a single ordered reference instead of keeping two overlapping appended analyses.
- Preserved the important branch-history conclusions while removing duplicate document structure.
- Organized the file around prime finding, branch identity, timeline, commit-by-commit meaning, architecture, strengths, limitations, preserve checklist and next direction.

Reason:

- The previous file mixed curated notes and a full pasted attachment, making it harder to use as memory.
- The ordered version is easier to scan and safer for future `/Ai` branch-history questions.

## 2026-06-25 - Append Deggory/prouduct-test rk3588 Folder To Raw Notes

Decision:

- Appended only the `rk3588/` folder contents from `Deggory/prouduct-test` branch `main` to `AI/ramdom.md`.
- Kept the data under a clearly labeled raw GitHub folder-copy section.
- Did not copy repository content outside `rk3588/`.

Reason:

- The user said outside-folder data was already added and requested only the `rk3588` folder data.
- Keeping it in `AI/ramdom.md` preserves it as raw reference material without making it the curated implementation plan.

## 2026-06-25 - Append Under-30ms RK3588S RKNN Guide To Raw Notes

Decision:

- Appended the user's pasted under-30ms Orange Pi 5/RK3588S RKNN guide to `AI/ramdom.md`.
- Kept it in a labeled raw attachment section.
- Recorded that timing and implementation-status claims require verification before use.

Reason:

- The guide may be useful for future bring-up and validation, but its speed claims and "already in repo" claims must be checked against current source and hardware.

## 2026-06-25 - Append Hardware-Only AI Folder Notes To Orange Pi Guide

Decision:

- Added project hardware notes to `AI/Omniscient_Orange_Pi_5.md`; after the later restructure, these now live in `Part 1: Project Runbook`.
- Included only hardware-related Orange Pi 5/RK3588 facts from the wider `AI/` folder.
- Excluded model runner design, conversion steps, planner/control behavior, UI implementation and repository-specific patch order.

Reason:

- The user wanted the Orange Pi guide to absorb the relevant project knowledge while staying a hardware-only reference.
- Keeping software implementation details out preserves the document's role as the board/hardware capability and validation guide.

## 2026-06-25 - Reorganize Orange Pi Guide Into Part-Based Structure

Decision:

- Reorganized `AI/Omniscient_Orange_Pi_5.md` from a long numbered collection into a part-based guide.
- Added a `How To Use This File` section and table of contents.
- Moved project-specific Orange Pi 5/sunnypilot hardware notes to the front as `Part 1: Project Runbook`.
- Grouped the remaining content into board basics, compute blocks, camera/image pipeline, media/display/audio, memory/I/O, software, general uses, power/performance validation, and capability summary.

Reason:

- The file had grown from many pasted notes and was hard to scan.
- Future RK3588 work needs the project runbook and validation notes at the front, with generic hardware encyclopedia material still preserved behind it.

## 2026-06-25 - Treat ramdom.md As Reference-Only

Decision:

- `AI/ramdom.md` is reference-only, not authoritative project evidence.
- Future answers and implementation decisions should not rely on `AI/ramdom.md` unless the specific claim is verified against current source, curated AI notes, or hardware/runtime results.
- If `AI/ramdom.md` is mentioned, label it as an unverified lead/reference.

Reason:

- The user is not sure all pasted/random content in `AI/ramdom.md` is correct.
- Keeping it reference-only prevents raw pasted material from overriding verified repo behavior or curated project memory.

## 2026-06-25 - Import MM-X/RKPilot IMX415 Hardware Folder

Decision:

- Imported `MM-X/RKPilot` path `imx415/` from branch `main`, commit `a209fa694400cccb134be31040d1beafe14199df`, into root `imx415/`.
- Added `imx415/README_IMPORT.md` with source provenance and hardware-install cautions.
- Did not modify `tools/webcam` runtime or process-manager wiring as part of this import.

Reason:

- The user requested adding the external IMX415 folder to this repo.
- The upstream folder is primarily Orange Pi 5 device-tree and preview/demo hardware material, not a drop-in replacement for the current sunnypilot camera pipeline.
- Keeping it self-contained preserves useful hardware artifacts while avoiding an unverified runtime change to the camera path.

## 2026-06-25 - Make /dev/video11 IMX415 The Required Camera Baseline

Decision:

- Treat Sony IMX415 on `/dev/video11` as the required Orange Pi 5 road-camera path for this project.
- Treat the imported root `imx415/` folder as the required hardware/device-tree reference for that target.
- Document `USE_WEBCAM=1 ROAD_CAM=11` as the current bring-up baseline, with `NO_DM=1` for single-road-camera runs.
- Allow future discovery/udev work only to confirm or stabilize this same IMX415 target, not to replace it by default.

Reason:

- The user explicitly clarified that `/dev/video11` and the `imx415/` folder are how the camera will be used, with no compromise.
- Earlier docs still described `/dev/video11` as a provisional or not-to-hardcode assumption; that no longer matches the project intent.

## 2026-06-25 - Treat /dev/video11 As Kernel-Attached IMX415/RKISP Node

Decision:

- Treat `/dev/video11` as the kernel-attached IMX415/RKISP V4L2 road-camera node.
- Document that RKISP can be used at this point because it is below `/dev/video11` in the Linux media pipeline.
- Keep the current `tools/webcam` OpenCV/V4L2 path as a valid consumer of that kernel/RKISP node.
- Future native V4L2/RKISP work should optimize capture and buffer handling from `/dev/video11`, not replace the camera target.

Reason:

- The user clarified that `/dev/video11` is kernel attached and RKISP can be used here.
- This removes ambiguity that `/dev/video11` is merely a generic webcam placeholder.

## 2026-06-25 - Set Under-30ms Project Order

Decision:

- Treat the end goal as Orange Pi 5 IMX415 `/dev/video11` to road image plus AI overlays/HUD in roughly 20-30 ms, but build it in measured stages.

Reason:

- The board is not currently available, so hardware-specific claims cannot be verified.
- The current OpenCV/PyAV MJPG path and 10 Hz model output are bring-up behavior, not the final performance path.
- The safest no-board code work is to make camera transport format-aware while keeping VisionIPC, `roadCameraState`, modeld, and UI contracts unchanged.

Implementation direction:

- Add native V4L2 copy-first camera paths for NV12/NV12M, packed-YUV conversion for YUYV/UYVY if needed, and keep `CameraMJPG` fallback.
- Add timing logs for capture, conversion/copy, VisionIPC send, modeld, and UI paint.
- Add split RKNN runner and finite-output validation before DMA-BUF/RGA/EGLImage optimization.

## 2026-06-25 - Implement First Camera Guardrails Without Replacing MJPG

Decision:

- Keep `CameraMJPG` as the active camera backend while adding IMX415-specific `CameraAuto`, tight NV12 validation, optional frame dumps, optional timing logs, and `/dev/video11` road-camera defaulting outside the generic `camera.py`.

Reason:

- The user asked to implement the four-repo guidance but not add it to `AI/step.md`.
- The Orange Pi is not available, so native V4L2/NV12/NV12M cannot be validated yet.
- Repo 3 lessons can still be applied now by validating tight NV12 layout and dumping frames for later preprocessing/parity checks.
- Repo 2 lessons can be applied now by making road camera device handling explicit and warning if the active road camera is not the required `/dev/video11`.

Implementation:

- `tools/webcam/imx415_camera.py` now has `CameraAuto`, `validate_tight_nv12`, and `CameraFrameDumper`.
- `tools/webcam/camerad.py` now defaults `ROAD_CAM` to `11`, accepts full `/dev/video*` paths, warns on non-`/dev/video11` road camera selection, and validates NV12 before VisionIPC send.

## 2026-06-26 - Add Native IMX415 NV12 V4L2 Copy Path

Decision:

- Use the Orange Pi `/dev/video11` probe result to make native `NV12` the first camera backend in `CameraAuto`.
- Keep `CameraMJPG` as automatic fallback unless `IMX415_CAMERA_BACKEND=v4l2_nv12` is explicitly requested.
- Save the probe result in `AI/imx415_probe_latest.md`.

Reason:

- The target device now confirms RKISP/RKCIF native formats on `/dev/video11`, including `NV12`.
- The current reported format is single-plane multiplanar `NV12`, which can be copied into the existing tight NV12 VisionIPC byte contract before any DMA-BUF work.
- `VIDIOC_G_PARM` failed, so actual frame cadence still needs runtime timing validation.

Implementation:

- Added `CameraV4L2NV12` in `tools/webcam/imx415_camera.py`.
- The backend uses V4L2 multiplanar mmap buffers, requests `NV12` at `IMX415_CAMERA_WIDTH`/`IMX415_CAMERA_HEIGHT` defaulting to `1280x720`, repacks stride when needed, validates tight NV12 size, and supports the existing frame dump/timing hooks.
- `CameraAuto` now defaults to `auto`, tries `CameraV4L2NV12`, and falls back to `CameraMJPGValidated` on failure.

## 2026-06-26 - Measure IMX415 FPS By Stream Timing

Decision:

- When `/dev/video11` does not support `VIDIOC_G_PARM`, measure camera FPS from actual streamed frame timing.

Reason:

- The RKISP/RKCIF node returned `Inappropriate ioctl for device` for `v4l2-ctl --get-parm`.
- Real capture cadence is what matters for model/UI latency.

Implementation:

- `AI/step.md` now documents `v4l2-ctl --stream-mmap --stream-count` checks.
- `CameraV4L2NV12` timing logs now include V4L2 dequeue wait, inter-frame interval, computed FPS, copy/validate/requeue time, payload bytes, and kernel buffer timestamp when `IMX415_CAMERA_TIMING=1`.

## 2026-06-26 - Require Purpose Comments In New Source Files

Decision:

- New Python, C, C++, Java, or similar source files should include a concise purpose header/module docstring and comments for non-obvious logic.

Reason:

- The user wants new files to be understandable for AI-assisted work and for future handoff.
- IMX415/RK3588 files often contain hardware, ioctl, buffer-layout, and timing assumptions that are easy to misuse without context.

Implementation:

- Added purpose headers and explanatory comments to `tools/webcam/imx415_camera.py` and `tools/webcam/imx415_probe.py`.
- Added the future-file rule to `AI/agent-workflow.md`, `AGENTS.md`, and `CLAUDE.md`.
- Updated `AI/step.md` with the verified `/dev/video11` result and native NV12-first current path.

## 2026-06-26 - Treat 720p Native NV12 Capture As Kernel-Validated

Decision:

- Treat `/dev/video11` `1280x720 NV12` mmap streaming as validated at the kernel/V4L2 level.
- Continue to validate the full sunnypilot path separately before claiming app/model/UI latency.

Reason:

- The Orange Pi stream test accepted `VIDIOC_S_FMT` for `1280x720 NV12`.
- The driver reported one multiplanar payload, bytesperline `1280`, sizeimage/bytesused `1382400`, matching tight NV12.
- The stream test produced about `30 FPS` for 200 frames with stable `33.3 ms` deltas.

Implementation:

- Updated `AI/step.md` with the verified stream result and next app-level validation step.
- Recorded that the full webcam camerad path may still publish at 20 Hz because `tools/webcam/camerad.py` currently uses `Ratekeeper(20)`.

## 2026-06-26 - Refresh IMX415 Pipeline Around Native NV12

Decision:

- Make `AI/MX415_PIPELINE.md` describe `CameraAuto -> CameraV4L2NV12` as the current first camera path.
- Keep `CameraMJPG`/OpenCV/PyAV as legacy fallback context.

Reason:

- The previous pipeline document still framed `CameraMJPG` as the active route.
- The Orange Pi now validates native `1280x720 NV12` capture at about 30 FPS.

Implementation:

- Updated the executive summary, camera-image route, camera acquisition files, webcam process notes, IMX415 boundary notes, camera class sections, copy/latency map, validation notes, and exact data-flow summary.
- Preserved the model/UI architecture discussion while clarifying that full-app timing is still unvalidated.

## 2026-06-26 - Fix Python V4L2 ABI For Orange Pi RKISP

Decision:

- Keep the IMX415 native backend in Python for this milestone, but make its V4L2 ioctl definitions match the Orange Pi aarch64 kernel ABI.
- Add 4 bytes of padding after `v4l2_format.type` so `ctypes.sizeof(V4L2Format)` is 208 bytes and ioctl request numbers match the kernel.
- Build `VIDIOC_STREAMON` and `VIDIOC_STREAMOFF` with `_IOW` instead of `_IOWR`.

Reason:

- `v4l2-ctl` could set and stream `/dev/video11` at `1280x720 NV12`, proving the sensor/RKISP pipeline was healthy.
- Python initially sent `VIDIOC_S_FMT` as `0xc0cc5605` instead of the kernel's `0xc0d05605`, then sent `STREAMON` as read/write instead of write-only; both produced `EINVAL`.
- After the ABI fixes, direct `python -m tools.webcam.camerad` selected `CameraV4L2NV12` and published continuous `roadCameraState` frames from `/dev/video11`.

Implementation:

- Updated `tools/webcam/imx415_camera.py` locally and mirrored the same fix into the copied checkout on `d@orangepi.local`.
- Verified direct camera runtime with `ROAD_CAM=11 NO_DM=1 IMX415_CAMERA_BACKEND=v4l2_nv12 IMX415_CAMERA_TIMING=1`.

## 2026-06-26 - Make IMX415 Webcam Producer 30 Hz Configurable

Decision:

- Optimize the first segment `/dev/video11 -> VisionIPC VISION_STREAM_ROAD -> roadCameraState` before RKNN/model work.
- Replace hard-coded `Ratekeeper(20)` in `tools/webcam/camerad.py` with configurable `IMX415_CAMERA_FPS`/`WEBCAM_FPS`, defaulting to `30`.
- Increase VisionIPC buffers from hard-coded `20` to configurable `WEBCAM_VIPC_BUFFERS`, defaulting to `40`.
- Replace synthetic `frame_id * 0.05s` camera timestamps with monotonic `timestampSof`/`timestampEof` matching the configured producer cadence.

Reason:

- `/dev/video11` already proved stable 30 FPS at the kernel/V4L2 level, but `tools/webcam/camerad.py` was throttling the producer to 20 Hz and stamping frames as if they were always 50 ms apart.
- The user explicitly prioritized making the camera-to-VisionIPC/`roadCameraState` path fast before RKNN.

Implementation:

- Updated `tools/webcam/camerad.py` locally and mirrored the change into the Orange Pi copied checkout.
- Verified `timeout 12s env ROAD_CAM=11 NO_DM=1 IMX415_CAMERA_BACKEND=v4l2_nv12 IMX415_CAMERA_TIMING=1 IMX415_CAMERA_FPS=30 PYTHONPATH="$PWD" python -m tools.webcam.camerad`.
- The direct Orange Pi run showed steady `33.33 ms` intervals, `30.00 FPS`, `bytesused=1382400`, and copy/validate/requeue about `0.33-0.35 ms` after warmup.

## 2026-06-26 - Validate V4L2 DMA-BUF Export Before VisionIPC/EGLImage Import

Decision:

- Add an env-gated `VIDIOC_EXPBUF` probe to `CameraV4L2NV12` with `IMX415_CAMERA_DMABUF_EXPORT=1`.
- Keep the working copy-first VisionIPC send path unchanged while validating DMA-BUF capability.

Reason:

- The user wants the target `V4L2 DMA-BUF -> VisionIPC/EGLImage` hardware path.
- Current Python VisionIPC only accepts bytes and copies into VisionIPC-owned shared memory; jumping directly to fd-backed VisionIPC would be a larger C++/Cython/UI change.
- Validating V4L2 export first proves whether `/dev/video11` can supply DMA-BUF fds before changing consumers.

Implementation:

- Added `V4L2ExportBuffer`, `VIDIOC_EXPBUF`, fd export/cleanup, and logging in `tools/webcam/imx415_camera.py`.
- Orange Pi validation with `IMX415_CAMERA_DMABUF_EXPORT=1` exported fds `[11, 13, 15, 17]`.
- A timing run with export enabled still streamed at about `30 FPS` with copy/validate/requeue about `0.15-0.17 ms` after warmup.

Scope boundary:

- This does not yet make VisionIPC, UI, EGLImage, modeld, or RKNN consume DMA-BUF fds.
- The next implementation stage is a guarded external-fd VisionIPC/EGLImage path with copy-first fallback preserved.

## 2026-06-27 - Add Guarded VisionIPC External-Fd Foundation

Decision:

- Add external-fd-backed `VisionBuf` support and Python VisionIPC APIs, but keep the path guarded behind `IMX415_VIPC_EXTERNAL_FDS=1`.
- Treat `/dev/video11` DMA-BUFs as fd-only because they export successfully but fail CPU `mmap()` on the Orange Pi RKISP driver.
- Keep copy-first NV12-to-VisionIPC as the stable runtime backup.

Reason:

- The existing VisionIPC design already passes fds during startup and sends per-frame buffer indexes, which matches the desired V4L2 buffer-ring model better than per-frame fd passing.
- The current camera is one-plane NV12, so the correct metadata is one fd with stride/UV offset, not separate Y and UV fds.
- The driver only returned 4 V4L2 buffers in testing, and delayed requeue without reader ACK can starve capture. Requeue delay 1 held about 29-30 FPS; delay 2 produced 30/15 FPS alternation.

Implementation:

- Added external fd import/wrap support in `msgq_repo/msgq/visionipc/visionbuf*`.
- Added `VisionIpcServer::create_external_buffers_with_sizes(...)`.
- Added Python `VisionIpcServer.create_external_buffers_with_sizes(...)` and `send_buffer_idx(...)`.
- Added guarded external mode in `tools/webcam/camerad.py`.
- Added `CameraV4L2NV12.read_external_frames()` with delayed QBUF.

Validation:

- Orange Pi build passed: `scons -u msgq_repo/msgq/visionipc/visionipc_pyx.so`.
- External fd VisionIPC unit test passed.
- `/dev/video11` external-fd producer smoke test passed as a producer with exported fds `[11, 13, 15, 17]`.

Remaining boundary at this stage:

- UI EGLImage import was not implemented yet at this checkpoint; later 2026-06-27 updates below supersede this.
- modeld/RKNN direct fd input is not implemented.
- True safe V4L2 buffer lifetime needs consumer release/ACK or another proven ownership policy.

## 2026-06-27 - Add RK3588 Performance Setup Helper

Decision:

- Add a repo-local Orange Pi 5/RK3588 performance helper under `system/hardware/rk3588/`.
- Provide both a direct report/apply script and a systemd install helper.

Reason:

- Previous notes said CPU/NPU/DMC frequency locking should be a root-owned boot mechanism with dynamic sysfs detection.
- RK3588 kernels expose different devfreq, thermal and hwmon names, so hardcoding paths like one `hwmon2` or one NPU node is unsafe.
- The user asked to set this up for the Orange Pi 5 kernel, not just keep it as notes.

Implementation:

- Added `system/hardware/rk3588/rk3588_performance.sh`.
- Added `system/hardware/rk3588/install_performance_service.sh`.
- The script discovers CPU cpufreq nodes, NPU/DMC/GPU devfreq nodes, thermal zones and PWM/fan controls.
- It applies default performance policy with frequency targets clamped to available frequencies.
- The install helper writes and enables `sunnypilot-rk3588-performance.service` on the board.

Validation:

- `bash -n` passed for both scripts.
- `bash system/hardware/rk3588/rk3588_performance.sh --report` ran successfully in the local non-Orange-Pi environment.

Boundary:

- The service is installed on the Orange Pi as of the update below.
- Hardware locks still need thermal/load verification during camera/model runs.

Update:

- The service was installed on the Orange Pi on 2026-06-27 over SSH.
- `sunnypilot-rk3588-performance.service` is enabled and active/exited successfully.
- Final verified locks: A55 cores `1800000`, A76 cores `2208000`, DMC `2112000000`, GPU `1000000000`, NPU `1000000000`.
- Thermal after install was around `47-48 C` across reported zones.
- Reboot validation passed on 2026-06-27: after reboot, the service remained `enabled` and `active`, and the same CPU/DMC/GPU/NPU locks were present.

## 2026-06-27 - NVMe PCIe Diagnosis On Orange Pi

Decision:

- Do not format, mount, partition, or migrate sunnypilot to the attached NVMe yet.
- Treat the current NVMe issue as a PCIe link/hardware detection failure, not a filesystem problem.

Reason:

- `lsblk` showed only the USB boot drive `/dev/sda1`.
- `lspci` was empty and no `/dev/nvme*` node existed.
- Dmesg showed `rk-pcie fe190000.pcie` trying to link and repeatedly failing with `LTSSM is 0x3`, then `PCIe Link Fail`.
- PCIe rescan and NVMe module loading did not reveal a device.
- A temporary Gen1 `pcie2x1l2` overlay did not help and was removed from the boot config.

Next action:

- Physically verify the SSD is an NVMe PCIe drive, not a SATA M.2 drive.
- Reseat/check the M.2 adapter, standoff, orientation, and power.
- Try a known-good NVMe or test this SSD in another machine.
- Resume software work only after `lspci` shows a PCIe endpoint or `/dev/nvme*` appears.

## 2026-06-27 - Start UI EGLImage Consumer For IMX415 DMA-BUF

Decision:

- Move the DMA-BUF work one step past producer-only by wiring a guarded UI EGLImage consumer for external fd-backed VisionIPC buffers.
- Keep copy-first VisionIPC as the stable full-pipeline path.
- Guard modeld from fd-only external buffers until direct fd/RKNN input exists.

Reason:

- `/dev/video11` exports one-plane NV12 DMA-BUF fds, and VisionIPC can now pass those fds to clients.
- The RKISP DMA-BUF fd cannot be CPU `mmap()`ed on this driver, so consumers must use fd-native paths such as EGLImage or future RKNN/direct-memory import.
- UI can plausibly import one-plane NV12 as one fd with plane0 offset `0` and plane1 offset `uv_offset`; modeld currently needs an OpenCL buffer created from CPU/CL mapping and cannot consume the fd-only buffer safely.

Implementation:

- `selfdrive/ui/SConscript` defines `UI_EGL_DMABUF` and links `EGL` on aarch64/larch64.
- `selfdrive/ui/qt/widgets/cameraview.*` now has two runtime drawing paths:
  - normal CPU-mapped NV12 upload for copy-first VisionIPC buffers
  - EGLImage + `GL_TEXTURE_EXTERNAL_OES` drawing for external fd-backed buffers
- `selfdrive/modeld/modeld.py` now refuses fd-only external VisionIPC buffers with a clear log instead of crashing on null CPU/OpenCL mapping.

Validation:

- Local `git diff --check` passed.
- Local Python compile passed for `selfdrive/modeld/modeld.py`, `tools/webcam/imx415_camera.py`, and `tools/webcam/camerad.py`.
- Orange Pi `scons -u selfdrive/ui/ui` passed with `-DUI_EGL_DMABUF` after RK3588 build fixes.
- Orange Pi external-fd camerad producer test passed: exported fds `[11, 13, 15, 17]` and streamed external buffer indexes at about 30 FPS.

Remaining boundary at this stage:

- Visual/UI runtime EGLImage import proof was still needed at this checkpoint; the direct `watch3` and full UI EGLImage proofs below supersede this.
- This does not make model overlays work in `IMX415_VIPC_EXTERNAL_FDS=1` mode.
- Full zero-copy camera-to-model needs future modeld/RKNN direct fd input and a safe V4L2 buffer release/ACK policy.

Update:

- Direct `selfdrive/ui/watch3` runtime proof passed on the Orange Pi when launched with `QT_XCB_GL_INTEGRATION=xcb_egl QT_OPENGL=es`.
- The default full UI launch used an X11/GLX Qt context, so `eglGetCurrentDisplay()` returned `EGL_NO_DISPLAY` and EGLImage import could not happen.
- Decision: on this Orange Pi X11 desktop, DMA-BUF/EGLImage UI tests must force Qt's XCB EGL integration. The full sunnypilot UI validation with that same launch environment passed in the second update below.

Second update:

- Full `selfdrive/ui/ui` runtime proof passed with the same Qt EGL launch environment.
- A fake onroad publisher was needed because UI onroad transition requires both `deviceState.started=true` and panda ignition, not only `OffroadStartupCompleted`.
- The full UI displayed a live IMX415 camera image behind the onroad HUD while the producer was using fd-only external VisionIPC buffers. That marks visual/UI EGLImage import proof as done.
- Remaining decision boundary: do not make external-fd mode the default full driving path until modeld/RKNN direct fd input and a safe V4L2 buffer release policy are implemented.

## 2026-06-27 - Set Fastest First RKNN NPU Core Policy

Decision:

- Use `RKNN_VISION_CORE=NPU_CORE_0` and `RKNN_POLICY_CORE=NPU_CORE_0` as the default for the first env-gated RKNN modeld implementation.

Reason:

- The split driving model path is sequential: policy consumes the vision hidden state.
- Orange Pi 5 random-input FP16 RKNN tests showed single-core masks were faster than combined/all-core masks.
- The measured fastest split setup was vision on core 0 and policy on core 0:
  - vision NHWC about `22.70 ms`
  - policy about `1.60 ms`
  - sequential total about `24.30 ms`
- `vision=NPU_CORE_0`, `policy=NPU_CORE_1` was slightly slower at about `24.72 ms`.

Scope:

- This is a first implementation speed default, not a permanent universal NPU policy.
- Keep env overrides and logs for future dmonitoring/concurrency experiments.
- Do not make RKNN the default driving path until live IMX415 frames, finite-output checks, parser outputs, and UI overlays are validated.

Backup:

- A new backup patch/checkpoint was created under `AI/backups/` after this decision.
- Backup files:
  - `AI/backups/rknn-core0-checkpoint-20260627-215841.patch`
  - `AI/backups/rknn-core0-checkpoint-20260627-215841.manifest.txt`
  - `AI/backups/rknn-core0-checkpoint-untracked-text-20260627-215841.tar.gz`

## 2026-06-27 - Add Env-Gated Python RKNN Modeld Path

Decision:

- Add the first Python RKNN modeld backend directly behind an explicit env gate.

Implementation:

- `selfdrive/modeld/modeld.py` now enables RKNN only with `OPENPILOT_MODELD_BACKEND=rknn` or `USE_RKNN=1`.
- It loads `driving_vision.rknn` and `driving_policy.rknn`.
- Defaults are `RKNN_VISION_CORE=NPU_CORE_0` and `RKNN_POLICY_CORE=NPU_CORE_0`.
- Default vision input layout is `RKNN_VISION_LAYOUT=nhwc`.
- Default RKNN input cast is `RKNN_INPUT_DTYPE=float16`.
- The RKNN path reuses the existing parser, hidden-state queue, policy queue, `modelV2` fill path, and copy-first VisionIPC buffers.
- The RKNN path checks empty/non-finite/too-large outputs before parser/publish and logs vision/policy timing.

Boundary:

- RKNN remains off by default.
- Tinygrad fallback is attempted only when the local Tinygrad artifacts are available.
- Direct RKNN fd/DMA-BUF input is still not implemented.
- The next decision point is live IMX415 validation, not C++/Cython optimization yet.

## 2026-06-27 - Use CPU Preprocess For First Live RKNN Smoke

Decision:

- Add a smoke-only `RKNN_CPU_PREPROCESS=1` path for the first live IMX415 RKNN test.

Reason:

- The Orange Pi proved the RKNN runtime/model load path works, but the existing OpenCL model preprocessing path failed before RKNN inference.
- First failure: `DrivingModelFrame.prepare()` hit a `clEnqueueCopyBuffer` assertion while maintaining temporal history.
- Second failure after bypassing temporal history: `ModelFrame.buffer_from_cl()` hit a `clEnqueueReadBuffer` assertion.

Result:

- The CPU preprocess smoke path reads copy-first `VisionBuf.data`, converts live NV12 to the split vision tensor shape, runs RKNN vision and policy on core0/core0, parses outputs, and publishes `modelV2`.
- Live Orange Pi smoke passed for 60 seconds until the `timeout` wrapper exited with code `124`.
- Representative RKNN timings were vision about `21.4-24.1 ms` and policy about `1.8-2.6 ms`; total model execution including Python CPU preprocess/publish was about `39.5-48.8 ms`.

Boundary:

- This does not validate final calibrated preprocessing.
- This does not use DMA-BUF/direct RKNN input.
- Next decision is to replace Python CPU preprocessing with a correct faster RK3588 preprocessing path before moving to the production C++/Cython RKNN runner.

## 2026-06-27 - Stabilize RK3588 OpenCL Modeld Preprocessing

Decision:

- Continue the OpenCL path before moving to RGA/C++ because standalone RK3588 OpenCL copy/read passed.

Implementation:

- Added `tools/rk3588/probe_opencl_copy_read.cpp`.
- Added explicit OpenCL error logging helpers in `selfdrive/modeld/models/commonmodel.h`.
- Wrapped the failing `clEnqueueCopyBuffer`, `clEnqueueReadBuffer`, and relevant `clFinish` calls with named diagnostics.
- Added `clFinish(q)` after `run_transform()` in `DrivingModelFrame::prepare()`.

Orange Pi result:

- Standalone Mali-G610 OpenCL copy/read probe passed.
- Rebuilt `selfdrive/modeld/models/commonmodel_pyx.so` on the Orange Pi with SCons.
- Live IMX415 RKNN modeld ran with `RKNN_CPU_PREPROCESS=0` and `RKNN_DUPLICATE_CURRENT_FRAME=0`.
- Clean-run model execution averaged `37.293 ms` with p95 `39.273 ms`.

Boundary:

- Keep this OpenCL patch as the current first-step fix.
- RGA/C++ remains next if the OpenCL path is too slow or unstable in longer full-app runs.

## 2026-06-27 - Use Replay For Bench Overlay Validation

Decision:

- Because the car is on a test bench and cannot point at real road scenes, use `tools/replay` as the road/model/radar source for overlay validation.

Implementation:

- Added `tools/rk3588/run_replay_overlay_bench.sh`.
- `qt` mode starts C++ `tools/replay/replay` and then the real `selfdrive/ui/ui`, exercising `AnnotatedCameraWidget` and `ModelRenderer`.
- `python` mode starts C++ replay and then `tools/replay/ui.py` for quicker OpenCV overlay/data sanity checks.
- The launcher uses a fixed `OPENPILOT_PREFIX` default (`rk3588-replay-bench`) and RK3588-friendly Qt env defaults (`QT_XCB_GL_INTEGRATION=xcb_egl`, `QT_OPENGL=es`).

Boundary:

- This validates replayed UI overlays, not live RKNN correctness unless the replay data was recorded from the Orange Pi RKNN run.
- Local build could not proceed because `qmake` is missing on the PC; board-side binary status could not be checked because SSH authentication failed in this session.

Follow-up result:

- SSH later succeeded with the provided password.
- `tools/replay/replay` was built successfully on the Orange Pi.
- `tools/rk3588/run_replay_overlay_bench.sh qt --demo` ran the demo route and launched the real Qt UI.
- Replay started the `camerad` VisionIPC listener, and screenshot proof at `/tmp/rk3588_replay_ui.png` shows replay road video, HUD, calibration alert, and faint model overlay geometry.
- Keep this as the current bench validation path while the car cannot point at real road scenes.

Follow-up diagnosis:

- The built-in demo route is the only source-defined `DEMO_ROUTE`, and it is calibrated after segment 0.
- Later `--start 60` captures show Qt path/lane/road-edge overlays, but model stats show variable outer-lane confidence and high uncertainty for one road edge, so faint/uneven lane/edge drawing is expected for some frames.
- A second downloadable process-replay route, `02c45f73a2e5c6e9|2021-01-01--19-08-22--1`, loads on the Orange Pi but remains offroad in Qt because it has no `pandaStates` or `selfdriveState`.

Next decision:

- Add a replay-bench-only state injector before judging Qt overlays on routes missing panda/selfdrive state.
- The injector should publish panda ignition plus clean started/enabled selfdrive state while replay publishes real camera/model/radar messages.
- Keep it isolated to bench validation; do not use it in normal driving or live modeld tests.

Update:

- Defer the state-injector path for now because only the first built-in demo replay played reliably; later downloaded-route attempts brought up an empty/blank UI.
- Current focus is the built-in demo route only as the Qt overlay baseline.
- First replay recorded model timing is about `24.5 ms` average from `modelV2.modelExecutionTime` on demo segments 1-3, not live RKNN inference timing.

## 2026-06-28 - Start C++/RGA Preprocessing Path

Decision:

- Start the C++/RGA optimization with an isolated benchmark/probe before wiring it into `modeld`.

Reason:

- Current live RKNN modeld already proves NPU inference and OpenCL preprocessing, but full model execution is still about `37.293 ms`.
- Rockchip RGA may reduce preprocessing/copy overhead, but only if it can handle the needed NV12 resize/format staging quickly and without breaking model tensor parity.
- The current model input path includes perspective warp and 6-plane packing, so blindly replacing OpenCL with RGA would risk wrong lanes.

Implementation:

- Installed `librga-dev` on the Orange Pi because `/dev/rga` and `librga2` existed but headers were missing.
- Added `tools/rk3588/probe_rga_preprocess.cpp`.
- The probe benchmarks synthetic tight `1280x720` NV12 -> `512x256` NV12 with RGA, then CPU packs the result into the openpilot `(6,128,256)` model-plane layout.

Orange Pi result:

- Command:

```bash
g++ -std=c++17 -O2 -Wall -Wextra tools/rk3588/probe_rga_preprocess.cpp -o /tmp/probe_rga_preprocess -lrga
/tmp/probe_rga_preprocess 500
```

- RGA resize avg `1.259 ms`, p95 `1.290 ms`, max `1.416 ms`.
- CPU pack avg `0.120 ms`, p95 `0.121 ms`, max `0.153 ms`.

Boundary:

- This proves RGA is fast for resize/format staging.
- It does not yet prove perspective-warp equivalence to `selfdrive/modeld/transforms/transform.cl`.
- Next step is a parity harness: feed one saved IMX415 NV12 frame through OpenCL and RGA/C++ candidate preprocessing, compare packed tensors and then RKNN outputs before enabling an env-gated `RKNN_PREPROCESS_BACKEND=rga` path.

Update:

- The installed Rockchip RGA API does not expose arbitrary 3x3 affine/perspective/homography transforms; it exposes crop/resize/rotate/flip.
- Therefore RGA cannot directly match the `liveCalibration` perspective warp used by modeld.
- Added `tools/rk3588/probe_cpp_warp_preprocess.cpp` to benchmark an exact C++ implementation of the OpenCL warp math plus direct model packing.
- Orange Pi A76-pinned result with `-Ofast -mcpu=native`: exact C++ warp+pack avg `5.072 ms`, p95 `5.089 ms`, max `5.113 ms` over 500 loops.
- Revised next step: implement `RKNN_PREPROCESS_BACKEND=cpp` first for correctness-preserving acceleration/parity. Keep RGA as an optional helper for resize/format staging and for any future path where the projection is proven to reduce to crop/scale.

Follow-up implementation:

- Implemented `RKNN_PREPROCESS_BACKEND=cpp`.
- Added `DrivingModelFrame.prepare_cpu(...)` to `selfdrive/modeld/models/commonmodel.cc/.h`.
- Exposed it through `selfdrive/modeld/models/commonmodel.pxd` and `commonmodel_pyx.pyx`.
- Wired `selfdrive/modeld/modeld.py` to choose `opencl`, `cpp`, or legacy `python_cpu` preprocessing.
- Added an aarch64 `-O3` build flag for the modeld C++ library in `selfdrive/modeld/SConscript`.

Orange Pi validation:

- Rebuilt with `PATH=$PWD/.venv/bin:$PATH scons -u -j2 selfdrive/modeld/models/commonmodel_pyx.so`.
- Live IMX415 RKNN smoke command used `OPENPILOT_MODELD_BACKEND=rknn RKNN_PREPROCESS_BACKEND=cpp RKNN_TIMING_LOG_EVERY=1 RKNN_TINYGRAD_FALLBACK=0`.
- The run reached RKNN vision/policy repeatedly and exited with timeout code `124`, not a modeld crash.
- Average timings from 354 RKNN runs:
  - vision `22.676 ms`
  - policy `2.209 ms`
  - C++ preprocess for both input tensors `13.893 ms`
  - summed preprocess + RKNN inference `38.779 ms`

Decision:

- Keep the C++ preprocess backend as an env-gated correctness-preserving path.
- Do not promote it over OpenCL yet; first version is slightly slower than the previous OpenCL-preprocess live smoke.
- Next optimization is parity dump/compare plus C++ inner-loop tuning or leaving OpenCL as the faster current path.

Follow-up decision:

- Do not change `plannerd`, `controlsd`, `selfdrived`, `card`, Panda safety, or cereal schemas to hide RKNN/preprocessing issues.
- Optimize only the producer/model side first: preprocessing, runner overhead, copies, and scheduling.
- Any C++ preprocess speedup must keep tensor parity with the existing calibrated OpenCL path before it can replace the current fastest `RKNN_PREPROCESS_BACKEND=opencl` runtime.

## 2026-06-28 - C++ Remap Preprocess Optimization

Decision:

- Add `RKNN_PREPROCESS_BACKEND=cpp_remap` as the default fast C++ preprocess path for RKNN modeld.
- Keep `RKNN_PREPROCESS_BACKEND=cpp` as the simpler correctness/debug implementation.
- Keep `RKNN_PREPROCESS_BACKEND=opencl` as a valid explicit fallback.

Reason:

- The first C++ backend worked but measured `13.893 ms` preprocess and `38.779 ms` preprocess+vision+policy, missing the strict 30 Hz budget.
- The hot loop was recomputing homography, rounding, clamps, and bilinear weights every frame.
- Projection and frame layout change slowly, so source offsets and weights can be cached safely and rebuilt only when the projection/layout changes.

Implementation:

- Added `DrivingModelFrame.prepare_cpu_remap(...)` and Cython/Python bindings.
- Added remap tables for Y/U/V source offsets plus fixed-point bilinear weights.
- Added `RKNN_PREPROCESS_BACKEND=cpp_remap` in `selfdrive/modeld/modeld.py` and made it the default when `OPENPILOT_MODELD_BACKEND=rknn`.
- Moved the `CameraMJPG`/PyAV import in `tools/webcam/imx415_camera.py` into the fallback wrapper so V4L2 NV12 camerad does not require PyAV.

Orange Pi validation:

- Rebuilt `commonmodel_pyx.so` and required Cython extensions after the board `.venv` was recreated.
- Reinstalled local RKNNLite2 `2.3.2` wheel into the board `.venv`.
- Live `/dev/video11` IMX415 RKNN smoke with core0/core0, NHWC, FP16, and `RKNN_PREPROCESS_BACKEND=cpp_remap` ran until timeout code `124` and produced 506 timing samples.
- Results: preprocess avg `3.325 ms`, p95 `3.347 ms`; vision avg `23.601 ms`; policy avg `2.329 ms`; preprocess+vision+policy avg `29.255 ms`, p95 `30.379 ms`, max `30.623 ms`.

Follow-up default and UI proof:

- Changed the RKNN preprocess default from `opencl` to `cpp_remap` when `RKNN_PREPROCESS_BACKEND` is unset.
- A short Orange Pi smoke without `RKNN_PREPROCESS_BACKEND` logged `preprocess=cpp_remap`, proving the default selection.
- Rebuilt the missing `selfdrive/ui/ui` binary on the Orange Pi.
- Full live UI runner proof showed `webcamerad=alive`, `ui=alive`, `modeld=alive`, and `calibrationd=alive`; modeld logged repeated RKNN `cpp_remap` timing.
- Captured `/tmp/openpilot_cpp_remap_visible.xwd` on the board and converted it locally to `/tmp/openpilot_cpp_remap_visible.png`; screenshot shows live camera + HUD + predicted-path overlay.
- Boundary: the bench camera scene is indoors, so this is a system plumbing proof, not a real-road lane-line correctness proof.
