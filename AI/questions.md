# AI Questions

Questions asked about this repository, with short pointers to where the answer was stored.

## 2026-06-24

- Asked to explain the dynamic onboarding bypass command that writes `HasAcceptedTerms` and `CompletedTrainingVersion`.
  - Answer: the command copies the current required `TermsVersion` and `TrainingVersion` into the matching completed params so onboarding emits `onboardingDone`.
  - Stored in: `AI/memory.md` under "Onboarding Bypass".

- Asked how to bypass the stuck intro Terms/Training screen.
  - Answer: set `HasAcceptedTerms` to `TermsVersion` and `CompletedTrainingVersion` to `TrainingVersion`.
  - Stored in: `AI/memory.md` under "Onboarding Bypass".

- Asked whether the intro Terms/Training bypass can be hard-coded.
  - Answer: yes; `selfdrive/ui/qt/offroad/onboarding.cc` was changed to write current terms/training versions and set both onboarding flags true.
  - Stored in: `AI/memory.md` under "Onboarding Bypass" and `AI/decisions.md` under "Hard-Code Intro Onboarding Bypass".

- Asked to make a clear commit for the hard-coded onboarding bypass.
  - Answer: commit `30714ab3 Bypass intro onboarding screens` was created with only `selfdrive/ui/qt/offroad/onboarding.cc`.
  - Stored in: `AI/decisions.md` under "Hard-Code Intro Onboarding Bypass".

- Asked whether the onboarding bypass affects camera calibration.
  - Answer: no; calibration is separate.
  - Stored in: `AI/memory.md` under "Camera Calibration".

- Asked what steering torque learning, `liveTorqueParameters`, live torque factor updates, live friction updates, `liveDelay`, and dynamic lateral lag mean in sunnypilot.
  - Answer: `liveTorqueParameters` are produced by `torqued.py` and consumed by `controlsd.py`; no `liveDelay` service exists in this checkout.
  - Stored in: `AI/memory.md` under "Live Torque Learning" and "Lateral Lag / Delay".

- Asked how to make `/understand-chat` remember previous explanations and avoid burning tokens repeatedly.
  - Answer: create repo-local memory files under `AI/` and check them before re-searching.
  - Stored in: this file and `AI/memory.md`.

- Asked that every `/understand-chat` question automatically check `AI/` and `AI/Omniscient/`, without needing to point to those folders every time.
  - Answer: add root `AGENTS.md`, update `CLAUDE.md`, and update AI memory workflow rules.
  - Stored in: `AGENTS.md`, `CLAUDE.md`, `AI/memory.md`, and `AI/decisions.md`.

- Asked whether all questions from today were saved.
  - Answer: most were already saved; missing entries were added for the explanation, hard-code request, commit request, and this verification request.
  - Stored in: this file.

- Asked what the `AI/Omniscient/` folder does for us.
  - Answer: it is the local repository knowledge system and master map for architecture, current state, generated indexes, subsystem files, history, validation, and known unknowns.
  - Stored in: `AI/memory.md` under "Omniscient Folder".

- Asked to place Understand Anything and Omniscient inside the `AI/` folder.
  - Answer: moved real folders to `AI/understand-anything/` and `AI/Omniscient/`, left root compatibility symlinks, and updated repo instructions/docs to prefer the new canonical paths.
  - Stored in: `AI/memory.md` under "AI Knowledge Folder Layout" and `AI/decisions.md`.

- Asked whether `/understand-chat` calls Omniscient and how Understand Anything and Omniscient are connected.
  - Answer: `/understand-chat` directly uses the Understand Anything graph, not Omniscient; the connection is our workflow rules and shared `AI/` folder layout.
  - Stored in: `AI/memory.md` under "Understand Anything And Omniscient Relationship".

- Asked that `/AI` or `/Ai` in chat should make the answer go through everything in the `AI/` folder, including Understand Anything, Omniscient, and saved markdown files.
  - Answer: added a `/AI` command convention to `AGENTS.md`, `CLAUDE.md`, and `AI/memory.md`.
  - Stored in: `AI/memory.md` under "`/AI` Command Behavior".

- Asked whether `/AI` answers will look at everything in `AI/`, including `AI/repomix.md`, `AI/MX415_PIPELINE.md`, and new files placed there later.
  - Answer: yes; the `/AI` rule now explicitly says to list/consider every top-level `AI/*.md` file, check relevant ones, and use targeted search for large files like `AI/repomix.md`.
  - Stored in: `AI/memory.md` under "`/AI` Command Behavior".

- Asked not to read `AI/repomix.md` every time and to use Understand Anything/Omniscient/source clues to pinpoint specific paths or snippets.
  - Answer: `AI/repomix.md` is now documented as targeted fallback evidence only, searched by exact path/symbol/section after smaller AI indexes point to it.
  - Stored in: `AI/memory.md` under "Repomix Usage".

- Asked via `/Ai` to add an attached Orange Pi `master-rk3588` branch review result to `AI/commit.md`.
  - Answer: appended the review as `SECTION 6 - EXTERNAL REVIEW RESULT ADDED 2026-06-24` in `AI/commit.md`.
  - Stored in: `AI/commit.md` and `AI/decisions.md`.

- Asked via `/Ai` to compare two Orange Pi/RK3588 camera pipeline diagrams and say which is better.
  - Answer: the first is better as a simple overview; the second is better for technical/debug documentation because it includes `/dev/videoX`, 20 FPS input, 10 Hz model output, plannerd/locationd split, controlsd, Panda, and UI.
  - Stored in: `AI/memory.md` under "RK3588 Camera Pipeline Diagram Preference".

- Asked via `/AI` what every-second-frame skip means and whether it affects performance.
  - Answer: it skips heavy model inference/publishing on alternate frames, lowering model output from about 20 Hz to 10 Hz; this reduces RK3588 load but can add latency and reduce control smoothness.
  - Stored in: `AI/memory.md` under "RK3588 Every-Other-Frame Model Inference".

- Asked via `/Ai` to implement the useful ideas from Memanto, Ponytail, and mattpocock-style skills for this project, and whether `CLAUDE.md` needs an update.
  - Answer: added `AI/agent-workflow.md`, updated `AGENTS.md`, updated `CLAUDE.md`, and recorded the workflow in memory.
  - Stored in: `AI/agent-workflow.md`, `AGENTS.md`, `CLAUDE.md`, `AI/memory.md`, and `AI/decisions.md`.

- Asked via `/Ai` to add the useful claude-task-master roadmap/planning idea to the AI folder and make necessary changes.
  - Answer: updated `AI/agent-workflow.md` with task-master-style roadmap planning guidance and recorded it in memory/decisions.
  - Stored in: `AI/agent-workflow.md`, `AI/memory.md`, and `AI/decisions.md`.

- Asked via `/Ai` to update `AI/commit.md` with a short core RK3588 commit chain from foundational commit `b51be4e29` to HEAD `3ad69b20b`.
  - Answer: added `SECTION 2.0 - Core RK3588 Commit Chain` before the full chronological timeline.
  - Stored in: `AI/commit.md` and `AI/decisions.md`.

- Asked via `/Ai` to create an authoritative `sunnypilot.md` in `AI/` explaining what each repo folder/subfolder does and how the system works, using repomix as help.
  - Answer: added `AI/sunnypilot.md` as a human-readable repo working map, using Omniscient indexes plus targeted `AI/repomix.md` snippets.
  - Stored in: `AI/sunnypilot.md`, `AI/memory.md`, and `AI/decisions.md`.

- Asked to add the `system/manager/process_config.py` process table and sunnypilot model-runner selection notes to `AI/sunnypilot.md`.
  - Answer: added process quick-reference tables and `ModelManager_ActiveBundle` / `ModelRunnerTypeCache` selection behavior.
  - Stored in: `AI/sunnypilot.md` and `AI/decisions.md`.

- Asked to add modeld pipeline notes covering stock modeld, sunnypilot `modeld_v2`, SNPE/native modeld, and model files present.
  - Answer: added `Modeld Pipeline Details` to `AI/sunnypilot.md`, with stream detection, publishers/subscribers, runner interface, metadata behavior, and model artifact lists.
  - Stored in: `AI/sunnypilot.md` and `AI/decisions.md`.

- Asked to add tensor layout, current location/IMU behavior drift, selfdrived sensor relaxation, UI adaptations, longitudinal control changes, controls architecture, message architecture, hardware/build notes, and a quick reference card.
  - Answer: expanded `AI/sunnypilot.md` with verified current-source notes, including corrections where pasted notes differed from this checkout.
  - Stored in: `AI/sunnypilot.md` and `AI/decisions.md`.

- Asked via `/ai` which sunnypilot/openpilot version this checkout is, such as 0.9.9, 0.9.8, or 0.9.7.
  - Answer: `common/version.h` says `0.9.9`; this is a custom `master-rk3588` branch, local HEAD `30714ab3`, based on 0.9.9 but not an official tagged release.
  - Stored in: `AI/memory.md` under "Version Identity".

- Asked via `/Ai` to add Orange Pi 5/RK3588 CPU pinning and real-time scheduling notes for `modeld`.
  - Answer: added a CPU latency section to `AI/Omniscient_Orange_Pi_5.md` and stored the durable summary in `AI/memory.md`.
  - Stored in: `AI/Omniscient_Orange_Pi_5.md` and `AI/memory.md` under "RK3588 Modeld CPU Pinning And Real-Time Scheduling".

## 2026-06-25

- Asked to add an Orange Pi 5/RK3588 process-to-core mapping table.
  - Answer: added the process affinity and priority table to `AI/Omniscient_Orange_Pi_5.md`.
  - Stored in: `AI/Omniscient_Orange_Pi_5.md` section `5.7 Process to core mapping` and `AI/memory.md` under "RK3588 Modeld CPU Pinning And Real-Time Scheduling".

- Asked to add sysfs, thermal, CPU governor, NPU frequency, thermal-zone and fan PWM notes.
  - Answer: added `32.1 Sysfs, thermal and frequency brain` to `AI/Omniscient_Orange_Pi_5.md`.
  - Stored in: `AI/Omniscient_Orange_Pi_5.md` and `AI/memory.md` under "RK3588 Sysfs Thermal And Frequency Targets".

- Asked to add hardware frequency locking, dynamic sysfs detection, kernel speed and real-time performance validation notes.
  - Answer: added sections `32.2 Hardware frequency locking and dynamic sysfs detection` and `32.3 Kernel speed and real-time performance validation` to `AI/Omniscient_Orange_Pi_5.md`.
  - Stored in: `AI/Omniscient_Orange_Pi_5.md` and `AI/memory.md` under "RK3588 Sysfs Thermal And Frequency Targets".

- Asked via `/Ai` to review `AI/Omniscient_Orange_Pi_5.md`, check whether anything important is missing, say whether it helps the project, and search the internet.
  - Answer: the file is useful as a project bring-up guide, but still needs implementation/runbook pieces and target-board validation results; external kernel docs support the CPUFreq, SCHED_FIFO and DMA-BUF cautions.
  - Stored in: `AI/memory.md` under "Orange Pi 5 Guide Review".

- Asked via `/Ai` to search the internet and GitHub for RK3588/Orange Pi 5 help around systemd frequency locking, health checks, validation, integration, and latency logging.
  - Answer: useful references found include `isac322/rkmon`, `kwankiu/archlinux-installer` `arch-rock-config`, `kwankiu/acu`, and `sbc-bench.sh`; use them as patterns for a dynamic health-check script, root-owned boot service, and pass/fail validation table.
  - Stored in: `AI/memory.md` under "RK3588 External Research Leads".

- Asked to audit `AI/Omniscient_Orange_Pi_5.md` and identify what is missing.
  - Answer: the main missing pieces are concrete boot/service scripts, health-check script plan, pass/fail hardware validation table, latency log schema, exact sunnypilot integration points, OS/kernel/RKNN compatibility matrix, fallback/rollback policy, and source links; also clarify `userspace` versus `performance` governor guidance.
  - Stored in: `AI/memory.md` under "Orange Pi 5 Guide Audit".

- Asked via `/Ai` to start a `roadmap.md` for making sunnypilot work on Orange Pi 5, focused on a single IMX415 road camera and only vision/policy RKNN models, beginning with `Deggory/enhancedopenpilot`.
  - Answer: created `AI/roadmap.md` with target scope, current local baseline, a separate Deggory repo section, adoption notes, pending slots for two more repos, first milestone checklist, and open questions.
  - Stored in: `AI/roadmap.md` and `AI/memory.md` under "Orange Pi 5 RKNN Roadmap".

- Asked via `/Ai` to add `Deggory/openpilot-EXO-` as another separate GitHub source for the Orange Pi 5 RKNN roadmap.
  - Answer: added `External Repo 2: Deggory/openpilot-EXO-` to `AI/roadmap.md`, keeping its centralized HAL/inferenced, model manifest, RKNN converter, NPU allocation, V4L2 discovery and systemd ideas separate from repo 1.
  - Stored in: `AI/roadmap.md` and `AI/memory.md` under "Orange Pi 5 RKNN Roadmap".

- Asked via `/Ai` to add `cwal1220/openpilot_rk3588` branch `codex/rk3588-orangepi5-port` as the third GitHub source, explicitly not main/master.
  - Answer: added `External Repo 3: cwal1220/openpilot_rk3588` to `AI/roadmap.md`, preserving its Orange Pi 5 RKNN validation data, conversion findings, env-gated modeld backend, preprocessing fixes, parity tools and smoke-runner approach separately from repo 1 and repo 2.
  - Stored in: `AI/roadmap.md` and `AI/memory.md` under "Orange Pi 5 RKNN Roadmap".

- Asked via `/Ai` to review `kommuai/bukapilot` branch `18-6-26` as the fourth repo, focusing on the production road-running model folder.
  - Answer: added `External Repo 4: kommuai/bukapilot` to `AI/roadmap.md`, preserving its production RKNN model-folder layout, RKNN default/fallback behavior, Python and C++/Cython runners, NPU core partitioning, capture/replay workflow, and hidden-state collapse warnings separately from the first three repos.
  - Stored in: `AI/roadmap.md` and `AI/memory.md` under "Orange Pi 5 RKNN Roadmap".

- Asked via `/Ai` for an opinion on the four external repo details.
  - Answer: the four repos are useful as separate layers: repo 3 is the strongest Orange Pi 5 bring-up source, repo 4 is the strongest production RKNN validation/hardening source, repo 1 is useful for direct split vision/policy RKNN patterns, and repo 2 is useful for later platform/service architecture. First implementation should be repo 3 style plus repo 4 validation discipline, while borrowing repo 1/2 ideas only where they fit the single-IMX415 first target.
  - Stored in: this file and `AI/memory.md` under "Orange Pi 5 RKNN Roadmap".

- Asked via `/Ai` to store random pasted RK3588 porting data in `ramdom.md`.
  - Answer: created `AI/ramdom.md` from the pasted attachment and added a header marking it as raw unaudited reference data; noted that the referenced root `BRAIN.md` file was not present.
  - Stored in: `AI/ramdom.md` and `AI/memory.md` under "Random RK3588 Porting Data".

- Asked via `/Ai` to add a pending `RK3588_PORT_PLAN.md` draft into `ramdom.md`.
  - Answer: appended the plan to `AI/ramdom.md` under `Additional Raw Plan: RK3588_PORT_PLAN.md` and recorded that it is still raw pending reference data.
  - Stored in: `AI/ramdom.md` and `AI/memory.md` under "Random RK3588 Porting Data".

- Asked to add a pasted `BRAIN.MD` v10.5 RK3588/OpenPilot master reference.
  - Answer: created `AI/BRAIN.md` from the pasted attachment and recorded it as an important RK3588 project reference that still needs current-source verification before implementation.
  - Stored in: `AI/BRAIN.md` and `AI/memory.md` under "RK3588 BRAIN Reference".

- Asked to add a pasted `RK3588 Port Analysis` attachment to `AI/commit.md`.
  - Answer: appended the full attachment to `AI/commit.md` under `Added RK3588 Port Analysis Attachment` and recorded the key takeaway in memory.
  - Stored in: `AI/commit.md` and `AI/memory.md` under "RK3588 Commit Analysis".

- Asked via `/Ai` to re-edit `AI/commit.md` in proper order.
  - Answer: reorganized `AI/commit.md` into one ordered branch-history reference with metadata, prime finding, branch identity, chronological timeline, commit-by-commit meanings, architecture result, strengths, limitations, preserve checklist, next direction, and source notes.
  - Stored in: `AI/commit.md` and `AI/memory.md` under "RK3588 Commit Analysis".

- Asked via `/Ai` to add only the data inside `https://github.com/Deggory/prouduct-test/tree/main/rk3588` to `AI/ramdom.md`.
  - Answer: sparse-cloned `Deggory/prouduct-test` branch `main`, copied only files under `rk3588/`, and appended them to `AI/ramdom.md` under `Raw GitHub Folder Copy: Deggory/prouduct-test/rk3588`.
  - Stored in: `AI/ramdom.md` and `AI/memory.md` under "Random RK3588 Porting Data".

- Asked to add a pasted `Step-by-Step: Make sunnypilot-pc Run Under 30ms on Orange Pi 5 (RK3588S RKNN NPU)` guide to `AI/ramdom.md`.
  - Answer: appended the full attachment to `AI/ramdom.md` under `Raw Attachment: Step-by-Step Under-30ms RK3588S RKNN Guide` and marked it as raw reference data requiring source/hardware verification.
  - Stored in: `AI/ramdom.md` and `AI/memory.md` under "Random RK3588 Porting Data".

- Asked via `/Ai` to review the whole `AI/` folder and append only Orange Pi 5 hardware-related information into `AI/Omniscient_Orange_Pi_5.md`.
  - Answer: added project hardware notes, now located in `Part 1: Project Runbook` of `AI/Omniscient_Orange_Pi_5.md`, limited to hardware target, IMX415/RKISP/V4L2/NV12/NV12M, NPU device/core/frequency, CPU core, thermal/power, DMA-BUF, health-report and failure-symptom notes.
  - Stored in: `AI/Omniscient_Orange_Pi_5.md` and `AI/memory.md` under "Orange Pi 5 Guide Audit".

- Asked via `/Ai` to reorganize the randomly pasted content in `AI/Omniscient_Orange_Pi_5.md`.
  - Answer: reorganized the file into a part-based structure with usage notes, table of contents, project runbook first, then board basics, compute blocks, camera/image pipeline, media/display/audio, memory/I/O, software, use cases, power/performance validation, and summary sections.
  - Stored in: `AI/Omniscient_Orange_Pi_5.md` and `AI/memory.md` under "Orange Pi 5 Guide Audit".

- Asked via `/Ai` to show the current camera path till UI.
  - Answer: manager selects native `camerad` by default or `tools/webcam/camerad.py` with `USE_WEBCAM=1`; webcam camerad opens `/dev/videoX`, publishes VisionIPC frames and camera state, modeld consumes VisionIPC and publishes model messages, and UI consumes VisionIPC directly for the camera image while overlaying `modelV2`/radar/HUD data.
  - Stored in: `AI/memory.md` under "RK3588 Camera Pipeline Diagram Preference".

- Asked via `/Ai` to note that `AI/ramdom.md` should be reference-only because the user is not sure it is correct.
  - Answer: updated memory so `AI/ramdom.md` is not treated as authoritative evidence for final answers or implementation decisions unless verified elsewhere.
  - Stored in: `AI/memory.md` under "Random RK3588 Porting Data".

- Asked via `/Ai` whether the IMX415 pipeline is correct.
  - Answer: it is correct as the current required camera baseline: `USE_WEBCAM=1`, `ROAD_CAM=11`, optional `NO_DM=1`, OpenCV `CameraMJPG` MJPG/BGR capture, PyAV BGR-to-NV12, VisionIPC, modeld, and UI. Native RKISP NV12/NV12M work may optimize this later but should preserve the same `/dev/video11` IMX415 target.
  - Stored in: `AI/memory.md` under "RK3588 Camera Pipeline Diagram Preference".

- Asked how much time the camera path takes to UI and path planner.
  - Answer: target hardware timing is not measured yet. Current code cadence implies camera/UI at 20 Hz, so raw camera-to-UI is at least about one 50 ms frame period plus capture/convert/display overhead. Camera-to-plannerd is dominated by 10 Hz `modelV2`, so estimate roughly 100-200+ ms on the current copy-heavy bring-up path until Orange Pi logs prove otherwise.
  - Stored in: `AI/memory.md` under "RK3588 Camera Pipeline Diagram Preference".

- Asked via `/Ai` to ask `AI/roadmap.md` how to do preprocessing in the best way without breaking sunnypilot.
  - Answer: keep preprocessing changes staged and gated: first validate current copy-first IMX415 frames, stride/layout/intrinsics and preprocessing dumps, compare ONNX/Tinygrad/RKNN parity on saved frames, preserve the `sunnypilot/modeld_v2` runner boundary, and only then optimize with OpenCL/RGA/native V4L2.
  - Stored in: `AI/memory.md` under "Orange Pi 5 RKNN Roadmap".

- Asked via `/Ai` what the current IMX415 path is from `AI/MX415_PIPELINE.md`.
  - Answer: current path is the required IMX415 baseline: `USE_WEBCAM=1`, `ROAD_CAM=11`, optional `NO_DM=1`, `/dev/video11` through OpenCV `CameraMJPG`, BGR decode, PyAV BGR-to-NV12, VisionIPC, stock `selfdrive.modeld.modeld`, `modelV2`/`drivingModelData`/`cameraOdometry`, and Qt UI overlay. Native RKISP NV12/NV12M may optimize this later without changing the required `/dev/video11` target.
  - Stored in: `AI/MX415_PIPELINE.md` and `AI/memory.md` under "RK3588 Camera Pipeline Diagram Preference".

- Asked whether the selected `AI/MX415_PIPELINE.md` diagram is correct.
  - Answer: yes, it is correct for the current required IMX415 `/dev/video11` OpenCV path, with caveats that `ROAD_CAM=11` is required, `NO_DM=1` may be needed, the model side should be described as stock `selfdrive.modeld` inference rather than final RKNN, and the UI camera frame is independent from the exact model inference frame.
  - Stored in: `AI/questions.md`; durable path summary already exists in `AI/memory.md`.

- Asked what the four repos in `AI/roadmap.md` did for the selected IMX415 pipeline diagram.
  - Answer: none of the four repos are current code in this checkout; they are roadmap references. Repo 1 gives split vision/policy RKNN runner and conversion ideas, repo 2 gives dynamic V4L2 camera discovery/deployment ideas, repo 3 gives the strongest Orange Pi 5 bring-up and preprocessing/parity validation lessons, and repo 4 gives production RKNN fallback/capture/C++ runner/hardening lessons.
  - Stored in: `AI/roadmap.md` and `AI/questions.md`.

- Asked how the four roadmap repos handled only the camera producer block: `/dev/video11 -> CameraMJPG/OpenCV/PyAV -> webcamerad -> VisionIPC/roadCameraState`.
  - Answer: repo 3 is closest to the current block because it starts with PC/webcam roadcam bring-up and validates UI overlay; repo 2 contributes future readiness/udev/discovery ideas only to confirm or stabilize the required `/dev/video11` IMX415 path; repo 1 has IMX415/RK3588 camera references but includes broader multi-camera assumptions; repo 4 is mostly model/RKNN production hardening and does not materially define this camera producer block.
  - Stored in: `AI/questions.md`.

- Asked to add `https://github.com/MM-X/RKPilot/tree/main/imx415` to this repo.
  - Answer: imported the upstream `imx415/` folder into root `imx415/`, added provenance/caution notes in `imx415/README_IMPORT.md`, and left runtime camera wiring unchanged.
  - Stored in: `imx415/`, `imx415/README_IMPORT.md`, `AI/memory.md`, and `AI/decisions.md`.

- Asked via `/Ai` to record that `/dev/video11` and the imported `imx415/` folder are the non-negotiable camera path.
  - Answer: updated AI memory/docs and `CLAUDE.md`/`AGENTS.md` so future agents treat IMX415 on `/dev/video11` plus root `imx415/` as the required Orange Pi 5 road-camera baseline.
  - Stored in: `AI/memory.md`, `AI/decisions.md`, `AI/MX415_PIPELINE.md`, `AI/roadmap.md`, `AI/Omniscient_Orange_Pi_5.md`, `AI/sunnypilot.md`, `AI/README.md`, `CLAUDE.md`, and `AGENTS.md`.

- Clarified that `/dev/video11` is kernel attached and RKISP can be used there.
  - Answer: recorded `/dev/video11` as the required kernel-attached IMX415/RKISP V4L2 node; current Python capture can consume frames from it, while future native V4L2/RKISP work should optimize buffer handling without changing the camera target.
  - Stored in: `AI/memory.md`, `AI/decisions.md`, `AI/MX415_PIPELINE.md`, and `AI/Omniscient_Orange_Pi_5.md`.

- Asked via `/Ai` what RISP/RKISP is and how it can help.
  - Answer: RKISP is the Rockchip Image Signal Processor under the IMX415 `/dev/video11` V4L2 node. It can process raw sensor data into usable frames, expose native formats such as NV12/NV12M, reduce CPU conversion/copy work, improve latency/bandwidth, and prepare the path for V4L2/RGA/DMA-BUF optimized capture.
  - Stored in: `AI/memory.md` under "/dev/video11 RKISP Meaning".

- Asked to see the commit about IMX415.
  - Answer: local commit `712bcb2b feat(camera): Change camera focal to imx415` changes only camera intrinsics/focal values from `1095.0` to `900.0` in `common/transformations/camera.py` and `selfdrive/ui/ui.h`; it does not add RKISP, device-tree, or `/dev/video11` runtime wiring.
  - Stored in: `AI/questions.md`; supporting branch-history notes are in `AI/commit.md` section `4.12`.

- Asked whether `IMX415 sensor -> MIPI CSI-2 -> kernel sensor driver -> RKISP/media pipeline -> V4L2 node -> /dev/video11` is the camera pipeline.
  - Answer: yes; that is the kernel/media side of the required IMX415 road-camera path. Sunnypilot userspace starts consuming at `/dev/video11` through V4L2/OpenCV in the current path.
  - Stored in: `AI/questions.md`; durable summary is in `AI/memory.md` under "/dev/video11 RKISP Meaning".

- Asked how the IMX415-to-`/dev/video11` kernel/RKISP path is handled right now and whether there is code for it.
  - Answer: the kernel/media side is handled by Orange Pi kernel drivers plus imported `imx415/` DTB/DTBO/DTS artifacts that enable IMX415, CSI/D-PHY, MIPI CSI, RKCIF, RKISP and IOMMU blocks. This repo does not include the IMX415/RKISP Linux driver source. Sunnypilot code starts at `/dev/video11` via `tools/webcam/camerad.py` and `tools/webcam/camera.py`.
  - Stored in: `AI/memory.md` under "/dev/video11 RKISP Meaning".

- Asked to compare `tools/webcam/camera.py` with how the four roadmap repos handle camera capture/preprocessing.
  - Answer: local `CameraMJPG` is a simple OpenCV/PyAV bridge from `/dev/video11` to NV12 VisionIPC; repo 1 adds broad RK3588 IMX415/native sensor references but includes multi-camera assumptions; repo 2 contributes a V4L2 daemon/discovery/readiness pattern that should only stabilize `/dev/video11`; repo 3 gives the strongest practical lesson on tight NV12 layout, intrinsics, preprocessing dumps and smoke runner; repo 4 is mostly model-runtime hardening and contributes capture/replay/parity discipline rather than camera producer code.
  - Stored in: `AI/questions.md`; detailed source is in `AI/roadmap.md`.

- Asked whether the `AI/BRAIN.md` target architecture with IMX415/RKISP, DMA-BUF NV12/NV12M, VisionIPC/EGLImage, C++ RKNN vision/policy runners, finite validation, `modelV2`, planners/controls and Panda/CAN is possible to make.
  - Answer: yes, it is feasible as a target architecture, but not implemented end-to-end today. Build it in stages: copy-first V4L2 NV12/NV12M VisionIPC correctness, RKNN runner with parity checks, finite output validation, then DMA-BUF/RGA/EGL/RKNN memory optimization.
  - Stored in: `AI/memory.md` under "Target RKISP/DMA-BUF/RKNN Architecture".

- Asked what to do to move from current `/dev/video11 -> CameraMJPG/OpenCV -> PyAV NV12 -> VisionIPC` toward `IMX415 -> RKISP -> V4L2 native NV12/NV12M -> DMA-BUF -> VisionIPC + EGLImage`.
  - Answer: first replace `CameraMJPG` with a native V4L2 copy-first `CameraV4L2NV12` path for `/dev/video11` that detects NV12 versus NV12M, validates stride/size/timestamps, and copies into current VisionIPC bytes/buffers. Only after model/UI correctness and timing are proven should DMA-BUF fd passing/EGLImage/RKNN memory APIs be added.
  - Stored in: `AI/questions.md`; durable target summary is in `AI/memory.md` under "Target RKISP/DMA-BUF/RKNN Architecture".

- Asked whether a Python file should automate the `/dev/video11` probing and next-step recommendation.
  - Answer: added executable `tools/webcam/imx415_probe.py`; it runs `v4l2-ctl`/`media-ctl`, parses pixel formats, recommends the next camera path, and saves `AI/imx415_probe_latest.md` by default.
  - Stored in: `tools/webcam/imx415_probe.py` and `AI/step.md`.

- Asked what to do next without an Orange Pi available, assuming `/dev/video11` may output NV12, NV12M, YUYV/UYVY, or MJPG, and restated the project goal as IMX415 to road image plus AI overlays/HUD under 20-30 ms.
  - Answer: build a format-aware camera transport layer now: native V4L2 copy-first NV12/NV12M first, packed-YUV converter if needed, existing CameraMJPG fallback, unchanged VisionIPC/roadCameraState/modeld/UI contracts, then add timing logs, RKNN split runner, finite-output validation, UI timing, and only later DMA-BUF/RGA/EGLImage.
  - Stored in: `AI/step.md` under "If The Orange Pi Is Not Available Yet" and "Under-30ms Project Order".

- Asked what `AI/BRAIN.md` is.
  - Answer: `AI/BRAIN.md` is the user's pasted RK3588/OpenPilot master architecture reference for the Orange Pi 5 + IMX415 project. It is a planning/reference document, not runtime code; use it to guide producer-side camera/model/hardware work, but verify exact implementation details against current source before editing.
  - Stored in: `AI/questions.md`; durable summary already exists in `AI/memory.md` under "RK3588 BRAIN Reference".

- Asked to explain the five-repo guidance: keep `CameraMJPG`, apply repo 3 lessons, borrow repo 2 only for readiness/discovery, use repo 1 carefully as IMX415/RK3588 reference, and use repo 4 for RKNN validation/capture discipline.
  - Answer: the guidance assigns each external repo a narrow role so the project does not copy incompatible multi-camera or production-model assumptions into the first single-IMX415 Orange Pi 5 target. Current local `CameraMJPG` remains the fallback; repo 3 guides buffer/preprocessing correctness; repo 2 only stabilizes `/dev/video11`; repo 1 informs RK3588/IMX415/RKNN patterns cautiously; repo 4 informs RKNN validation, replay, fallback and hardening, not camera capture.
  - Stored in: `AI/questions.md`; roadmap evidence is in `AI/roadmap.md`.

- Asked via `/Ai` to implement the five-repo guidance without adding it to `AI/step.md`.
  - Answer: added `tools/webcam/imx415_camera.py` as the IMX415-specific wrapper while keeping generic `tools/webcam/camera.py` essentially unchanged. The current `CameraMJPG` path remains the active backend through `CameraAuto`; road camera now defaults to `/dev/video11`; emitted frames are validated as tight NV12; optional `IMX415_DUMP_FRAMES_DIR` dumps `.nv12` and luma `.pgm` files; optional `IMX415_CAMERA_TIMING` logs validation/dump timing; `camerad` accepts full `/dev/video*` paths and warns if road camera is not `/dev/video11`.
  - Stored in: `tools/webcam/imx415_camera.py`, `tools/webcam/camerad.py`, `AI/questions.md`, `AI/memory.md`, and `AI/decisions.md`.

- Asked whether the guardrails could live in a new Python file instead of changing `camera.py`.
  - Answer: yes; moved the IMX415-specific `CameraAuto`, tight NV12 validation, frame dumping, and timing wrapper into `tools/webcam/imx415_camera.py`. `tools/webcam/camera.py` is back to the generic OpenCV/PyAV camera implementation except for final newline normalization.
  - Stored in: `tools/webcam/imx415_camera.py` and `tools/webcam/camerad.py`.

- Asked whether IMX415 high pixel output will affect Orange Pi speed or whether RKISP takes care of it.
  - Answer: high-resolution IMX415 output absolutely affects speed if userspace receives large frames or expensive formats. RKISP helps by processing sensor data and potentially scaling/converting to usable V4L2 NV12/NV12M output, but it does not remove memory bandwidth, copy, conversion, or model-preprocess costs. The target should be a validated 1280x720@20 native NV12/NV12M path for bring-up; avoid 4K userspace frames and MJPG/BGR conversion for the final under-30ms path.
  - Stored in: `AI/questions.md`; durable camera-performance guidance is in `AI/memory.md` under "/dev/video11 RKISP Meaning" and "Target RKISP/DMA-BUF/RKNN Architecture".

- Provided Orange Pi `v4l2-ctl`/`media-ctl` output for `/dev/video11` and asked Codex to act on it.
  - Answer: saved the probe result in `AI/imx415_probe_latest.md`; concluded `/dev/video11` exposes native `NV12` and related YUV formats, with current single-plane `NV12` at `3840x2160`; implemented a first copy-first `CameraV4L2NV12` backend that `CameraAuto` tries before falling back to `CameraMJPG`.
  - Stored in: `AI/imx415_probe_latest.md`, `tools/webcam/imx415_camera.py`, `AI/memory.md`, and `AI/decisions.md`.

- Asked how to measure real FPS after `v4l2-ctl --get-parm` failed on `/dev/video11`.
  - Answer: use `v4l2-ctl --stream-mmap --stream-count` to measure kernel streaming cadence, and run sunnypilot with `IMX415_CAMERA_BACKEND=v4l2_nv12 IMX415_CAMERA_TIMING=1` to log dequeue wait, inter-frame interval, computed FPS, copy/validate/requeue time, bytesused, and V4L2 kernel timestamp.
  - Stored in: `AI/step.md`, `tools/webcam/imx415_camera.py`, and `AI/memory.md`.

- Asked to add proper comments for `imx415_camera.py` and `imx415_probe.py`, explain each file's purpose, make that a future rule for new Python/C/C++/Java files, and update `AI/step.md` with the camera result.
  - Answer: added module purpose headers and comments around IMX415 camera backend/probe logic; added the new-file comment rule to `AI/agent-workflow.md`, `AGENTS.md`, and `CLAUDE.md`; updated `AI/step.md` with the verified `/dev/video11` formats, active NV12 geometry, media graph summary, and native NV12-first current path.
  - Stored in: `tools/webcam/imx415_camera.py`, `tools/webcam/imx415_probe.py`, `AI/step.md`, `AI/agent-workflow.md`, `AGENTS.md`, `CLAUDE.md`, and `AI/memory.md`.

- Provided Orange Pi `v4l2-ctl --set-fmt-video=1280x720,NV12 --stream-mmap --stream-count=200` output and asked to check it.
  - Answer: `/dev/video11` accepted `1280x720 NV12`, single-plane multiplanar, tight stride/size `1382400` bytes, and streamed 200 frames at about `30 FPS` with stable `33.3 ms` deltas. This validates the kernel/V4L2 side of the native `CameraV4L2NV12` copy-first path; full sunnypilot may still run camera publishing at 20 Hz due to `Ratekeeper(20)`.
  - Stored in: `AI/step.md` and `AI/memory.md`.

- Asked to update `AI/step.md` after the validated 720p NV12 stream result.
  - Answer: reorganized `AI/step.md` around the current verified state, added the full sunnypilot native-camera run command, moved `NV12M`/packed-YUV/MJPG into fallback-only sections, and made app-level UI/model validation the next step.
  - Stored in: `AI/step.md`.

- Asked what about the IMX415 pipeline after `AI/step.md` was updated.
  - Answer: updated `AI/MX415_PIPELINE.md` so the main architecture now shows the validated native NV12-first path through `CameraAuto`/`CameraV4L2NV12`; older `CameraMJPG`/OpenCV/PyAV sections are labeled legacy fallback context, and exact data-flow/copy/latency summaries now reflect native NV12 copy-first.
  - Stored in: `AI/MX415_PIPELINE.md` and `AI/memory.md`.
