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

Remaining boundary:

- UI EGLImage import is not implemented.
- modeld/RKNN direct fd input is not implemented.
- True safe V4L2 buffer lifetime needs consumer release/ACK or another proven ownership policy.
