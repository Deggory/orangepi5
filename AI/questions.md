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

- Asked to read every file in `tools/rk3588/runner/` and save the knowledge in `rk3588.md`.
  - Answer: added `Runner Folder Notes` to `AI/rk3588.md`, covering the ModelRunner selector, `RunModel` interface, ONNX fallback, Python and native RKNN runners, SNPE/Thneed legacy runners, generated Cython sources, ARM aarch64 `.so` artifacts, and adoption risks.
  - Stored in: `AI/rk3588.md` and `AI/memory.md` under "tools/rk3588 Markdown Docs".

- Asked whether `tools/webcam/camerad.py` is used and whether it is needed.
  - Answer: yes, it is used when `USE_WEBCAM=1`; manager starts it as `webcamerad` instead of native `system/camerad`. It is currently needed for the Orange Pi 5 IMX415 path because it opens `CameraAuto` on `/dev/video11`, publishes VisionIPC frames and `roadCameraState`, and feeds modeld/UI.
  - Stored in: `AI/memory.md` under "RK3588 Camera Pipeline Diagram Preference".

- Asked via `/AI` to read `selfdrive/modeld/modeld.py` and say whether it was changed.
  - Answer: yes. The current git diff adds guards after main and extra VisionIPC frame receive: if a `VisionBuf` has `external_fd`, modeld logs that fd-only external buffers are not supported yet, sleeps briefly, and continues. This protects modeld from crashing in guarded DMA-BUF/external-fd camera mode; normal copy-first VisionIPC buffers still run the existing model path.
  - Stored in: `AI/questions.md`; durable context already exists in `AI/memory.md` and `AI/decisions.md` under the DMA-BUF/modeld fd-only guard notes.

- Asked via `/AI` what `AI/rk3588.md` says to do now that the goal is running RKNN models on the NPU.
  - Answer: keep the current IMX415 `/dev/video11` copy-first path as the correctness baseline; capture real IMX415 frames/model inputs; verify preprocessing/layout/intrinsics; convert vision/policy ONNX to opset 19 with needed RKNN rewrites; build `.rknn`; probe RKNNLite load/timing; compare ONNX/Tinygrad/RKNN outputs; then add RKNN behind an explicit env/runner gate with finite-output checks and fallback. Do not make RKNN default or use RKNN outputs for driving until parity validation passes.
  - Stored in: `AI/rk3588.md` and this file.

- Asked how to start if vision and policy RKNN models already exist but their FP16 status is unknown.
  - Answer: do not reconvert first. Place the two `.rknn` files under `selfdrive/modeld/models/`, generate missing metadata from the ONNX files if needed, then probe each RKNN on the Orange Pi NPU with `tools/rk3588/probe_rknn_model.py`. Use probe output and RKNNLite logs to learn load/init success, input/output shape behavior, dtype expectations, SDK/runtime version, and timing. Only after load/timing works should ONNX-vs-RKNN parity tools be used, then integration behind an explicit RKNN gate.
  - Stored in: `AI/questions.md`.

- Asked to recheck the folder after placing RKNN models.
  - Answer: found `selfdrive/modeld/models/driving_vision.rknn` at about 37 MB and `selfdrive/modeld/models/driving_policy.rknn` at about 8.6 MB, both untracked. No `driving_vision_metadata.pkl` or `driving_policy_metadata.pkl` files exist yet. Local metadata generation failed because this environment has no `onnx` Python module and no `.venv`; probing should run on the Orange Pi/venv with ONNX and RKNNLite installed.
  - Stored in: `AI/questions.md`.

- Asked to remove the driving ONNX files because the RKNN models came from a different repo.
  - Answer: removed `selfdrive/modeld/models/driving_vision.onnx` and `selfdrive/modeld/models/driving_policy.onnx`, leaving `driving_vision.rknn` and `driving_policy.rknn` in place. Future RKNN probing should not assume these RKNN files were converted from the deleted local ONNX files.
  - Stored in: `AI/questions.md`.

- Asked to remove `dmonitoring_model.onnx` too and asked what to do now that the RKNN files are FP16.
  - Answer: removed `selfdrive/modeld/models/dmonitoring_model.onnx`; the model folder now has `driving_vision.rknn` and `driving_policy.rknn` as the only ONNX/RKNN driving-model artifacts. Added `tools/rk3588/probe_split_rknn_fp16.py`, a no-metadata random-input RKNNLite smoke probe for FP16 split vision/policy models using recorded shapes. The next step is to run it on the Orange Pi NPU before integrating RKNN into modeld.
  - Stored in: `tools/rk3588/probe_split_rknn_fp16.py` and this file.

- Asked to connect to the Orange Pi over SSH and check the RKNN setup.
  - Answer: connected to `d@orangepi.local`, installed RKNNLite2 `2.3.2` into the project environment from the existing local wheel, copied `driving_vision.rknn`, `driving_policy.rknn`, and `probe_split_rknn_fp16.py` to the board, removed the old ONNX files there, and ran the FP16 split RKNN probe. Both models loaded and ran on RK3588 NPU with finite outputs. 20-loop timing: vision NCHW avg about `25.2 ms`, vision NHWC avg about `25.3 ms`, policy avg about `3.4 ms`. RKNN runtime/API was `2.3.2`; driver was `0.9.7`; the static-shape dynamic-range warning was benign.
  - Stored in: `AI/questions.md`.

- Asked via `/AI` to review `AI/BRAIN.md`, NPU core attachment choices, and bukapilot's C++ RKNN runner path to make RKNN fastest.
  - Answer: `AI/BRAIN.md` recommends strict production core assignment (`vision -> NPU core 0`, `policy -> core 1`, reserve core 2), C++/Cython RKNN runner for production, locked CPU/NPU/DMC frequencies, and finite-output fallback. Bukapilot supports this direction: Python RKNNLite is good for proof, but production uses C++/Cython with cached tensor metadata, preallocated buffers, float16 conversion, perf timing, and core-mask logging. Orange Pi core-mask sweep showed single-core masks faster than combined masks for these models: core0 was fastest in the quick random-input run; all-core was slower. Recommended next implementation is env-gated Python RKNN modeld first for integration, then C++/Cython runner once preprocessing/input order are stable.
  - Stored in: `AI/memory.md` under "tools/rk3588 Markdown Docs".

- Asked to set `RKNN_VISION_CORE=NPU_CORE_0` and `RKNN_POLICY_CORE=NPU_CORE_0` as the project default, update AI markdown, explain the next step, save commit/status notes, and create a backup point.
  - Answer: updated `AI/BRAIN.md`, `AI/rk3588.md`, `AI/roadmap.md`, `AI/Omniscient_Orange_Pi_5.md`, `AI/current.md`, `AI/status.md`, `AI/README.md`, `AI/decisions.md`, `AI/commit.md`, and memory notes to record core0/core0 as the fastest first sequential RKNN default. Created backup files under `AI/backups/` with a patch, manifest, and untracked text tarball. Next step is explicit/env-gated Python RKNN modeld using core0/core0, finite checks, timing logs, and fallback.
  - Stored in: `AI/status.md`, `AI/commit.md`, `AI/decisions.md`, `AI/rk3588.md`, and `AI/backups/`.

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

- Asked what it means that `tools/webcam/camera.py` has a 20 FPS MJPG path, RGB/BGR/NV12 conversion, and Chinese comments while the new IMX415 V4L2 path exists.
  - Answer: `tools/webcam/camera.py` is now legacy fallback code behind `CameraAuto`; the intended Orange Pi 5 IMX415 path is `CameraV4L2NV12` in `tools/webcam/imx415_camera.py`, while `CameraMJPG` remains only for recovery/debug/USB-webcam fallback.
  - Stored in: `AI/memory.md` under "RK3588 Camera Pipeline Diagram Preference".

- Asked what benefit DMA-BUF would give if it is not currently used by VisionIPC/UI/modeld.
  - Answer: DMA-BUF would let the camera hand frame buffers to VisionIPC/UI/modeld by fd instead of copying NV12 bytes, reducing memory bandwidth, CPU copy overhead, latency, and jitter; in this repo it is still experimental because UI EGLImage import, modeld/RKNN direct fd input, and safe consumer release/ACK timing are not finished.
  - Stored in: `AI/memory.md` under "RK3588 Camera Pipeline Diagram Preference".

- Asked to make the IMX415 DMA-BUF path work instead of leaving it as unused/probe-only.
  - Answer: started the next implementation stage by wiring a guarded UI EGLImage consumer for external fd-backed VisionIPC buffers and adding a modeld guard for fd-only buffers. This should allow camera-to-UI DMA-BUF testing after Orange Pi build/run validation, while copy-first remains required for model overlays.
  - Stored in: `AI/status.md`, `AI/current.md`, `AI/memory.md`, and `AI/decisions.md`.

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

- Asked what the next step is now that the camera side up to `/dev/video11` is understood.
  - Answer: run the full sunnypilot app with `IMX415_CAMERA_BACKEND=v4l2_nv12` and timing enabled, then verify UI image, colors, `roadCameraState`, modeld frame consumption, `modelV2`, frame drops, and effective app-level cadence before changing FPS, DMA-BUF, RGA, or RKNN.
  - Stored in: `AI/step.md` and `AI/MX415_PIPELINE.md`.

- Reported full-manager launch failure: `ModuleNotFoundError: No module named 'msgq.ipc_pyx'`.
  - Answer: this means the native msgq Cython extension is missing, not that `/dev/video11` or the IMX415 command is wrong. Build `msgq/ipc_pyx.so` and `msgq/visionipc/visionipc_pyx.so` with SCons after installing repo dependencies; top-level SCons also needs Qt `qmake`.
  - Stored in: `AI/questions.md` and `AI/memory.md`.

- Asked where the work stopped before continuing from `AI/MX415_PIPELINE.md`.
  - Answer: camera kernel validation had succeeded for `/dev/video11` `1280x720 NV12` at about 30 FPS, `CameraV4L2NV12` was implemented as the preferred `CameraAuto` backend, and the next work item was full sunnypilot app validation; the immediate blocker reported afterward was missing native `msgq.ipc_pyx` build artifacts.
  - Stored in: `AI/questions.md`, `AI/step.md`, and `AI/MX415_PIPELINE.md`.

- Reported full-manager launch failure: `ModuleNotFoundError: No module named 'cereal'`.
  - Answer: direct execution of `system/manager/manager.py` does not add the repository root to Python imports. The repo launcher exports `PYTHONPATH="$PWD"` before entering `system/manager`, so rerun with `PYTHONPATH="$PWD"` or through the launch wrapper; this is a launch environment issue, not a camera failure.
  - Stored in: `AI/questions.md` and `AI/memory.md`.

- After adding `PYTHONPATH="$PWD"`, reported the expected next failure: `ModuleNotFoundError: No module named 'msgq.ipc_pyx'`.
  - Answer: `PYTHONPATH` is now correct; the missing piece is the compiled native messaging extension. `msgq_repo/SConscript` builds `msgq/ipc_pyx.so` and `msgq/visionipc/visionipc_pyx.so`; build those with SCons before rerunning the full IMX415 manager command.
  - Stored in: `AI/questions.md` and `AI/memory.md`.

- Asked to continue where the Orange Pi build/camera bring-up left off.
  - Answer: completed `scons -u -j4 --minimal` on `d@orangepi.local`, added a copied-checkout `build.json` metadata shim, installed missing `opencv-python-headless`, fixed the Python V4L2 ioctl ABI for aarch64, and verified direct `tools.webcam.camerad` streaming from IMX415 `/dev/video11` through `CameraV4L2NV12` at 1280x720 tight NV12 with `roadCameraState` frames.
  - Stored in: `tools/webcam/imx415_camera.py`, `AI/memory.md`, and `AI/decisions.md`.

- Asked what is finished, what changed, and what the outcome is after launching sunnypilot UI on Orange Pi.
  - Answer: native IMX415 `/dev/video11` capture is working through `CameraV4L2NV12`; sunnypilot manager and UI launch on the Orange Pi HDMI display; onboarding params were set to bypass terms/training; `webcamerad` runs with the UI. Remaining work is fullscreen/window sizing and deeper UI/model/onroad validation.
  - Stored in: `AI/questions.md`.

- Asked to update `AI/step.md` with the next step and how fast camera-to-UI took.
  - Answer: updated `AI/step.md` to show the full HDMI manager run is done and direct `CameraV4L2NV12` producer timing is about 20 Hz app cadence with `0.15-0.18 ms` copy/validate/requeue after warmup. True camera-to-UI paint latency has not been measured yet; next step is instrumenting VisionIPC receive, Qt paint, modeld consume, `modelV2`, and overlay timing.
  - Stored in: `AI/step.md` and `AI/memory.md`.

- Asked whether the project can reach the discussed 30 ms target from camera to pathplanner/UI given 30 FPS kernel capture, 20 FPS webcamerad publish, and ~0.15-0.18 ms Python copy cost.
  - Answer: not with the current measured stack as-is, because 20 Hz producer/UI cadence alone creates ~50 ms frame intervals. The target remains possible only after measuring full timestamps, deciding whether to move producer/UI cadence toward 30 Hz or synchronize better, and moving model inference to an RKNN path that fits the budget.
  - Stored in: `AI/step.md` and `AI/questions.md`.

- Asked to forget RKNN/model speed temporarily and make `/dev/video11 -> VisionIPC: VISION_STREAM_ROAD -> roadCameraState` fast first.
  - Answer: changed `tools/webcam/camerad.py` so producer FPS is configurable, defaults to 30 FPS for the IMX415 fast path, uses 40 VisionIPC buffers, and publishes real monotonic `timestampSof`/`timestampEof` instead of hard-coded 20 Hz timestamps. Orange Pi direct validation with `IMX415_CAMERA_FPS=30` showed stable `33.33 ms` intervals and `30.00 FPS`.
  - Stored in: `tools/webcam/camerad.py`, `AI/step.md`, and `AI/memory.md`.

- Asked whether `RKISP -> V4L2 NV12 mmap -> copy -> VisionIPC` is done, successful, whether it broke the system, and whether to make it a backup point.
  - Answer: yes, the copy-first `/dev/video11 -> VisionIPC -> roadCameraState` milestone is successful and manager/UI still launched in the tested Orange Pi session. Saved a timestamped patch backup at `AI/backups/imx415-copy-first-visionipc-20260626-213456.patch` and recorded the checkpoint in `AI/commit.md`.
  - Stored in: `AI/commit.md`, `AI/questions.md`, and `AI/backups/imx415-copy-first-visionipc-20260626-213456.patch`.

- Asked to implement `V4L2 mmap copy-first -> V4L2 DMA-BUF export -> VisionIPC/EGLImage fd path` and whether DMA-BUF/EGLImage will make the Orange Pi 5 system faster.
  - Answer: implemented the first safe DMA-BUF step: `IMX415_CAMERA_DMABUF_EXPORT=1` now exports V4L2 capture buffers with `VIDIOC_EXPBUF`; Orange Pi `/dev/video11` returned DMA-BUF fds `[11, 13, 15, 17]` and still streamed at about 30 FPS. This validates kernel/RKISP DMA-BUF export, but VisionIPC/EGLImage/RKNN fd consumption is still future work.
  - Stored in: `tools/webcam/imx415_camera.py`, `AI/step.md`, `AI/memory.md`, and `AI/decisions.md`.

- Asked to create a status file showing only the current completed IMX415 path with done text in green.
  - Answer: created `AI/status.md` with the current `/dev/video11 -> CameraV4L2NV12 -> webcamerad -> VisionIPC/roadCameraState -> modeld/UI -> overlays/HUD` path and green `DONE` marker.
  - Stored in: `AI/status.md`.

- Reported that `AI/status.md` text was still not showing green.
  - Answer: changed `AI/status.md` from inline HTML styling to a `diff` fenced block with every completed line marked as added, which Markdown previews commonly render in green.
  - Stored in: `AI/status.md`.

- Asked to revert `AI/status.md` because the green/diff styling was confusing.
  - Answer: restored `AI/status.md` to the clean plain current-path diagram without diff markers or HTML styling.
  - Stored in: `AI/status.md`.

- Asked whether two-buffer `NV12M` works with the IMX415 camera and Orange Pi 5.
  - Answer: the Orange Pi probe listed `NM12`/NV12M-style support, so the hardware path likely can expose it, but the validated sunnypilot path today is one-payload `NV12` on `/dev/video11`, not two-buffer NV12M. Current `CameraV4L2NV12` requests `NV12`, expects `num_planes=1`, and would need a new guarded `CameraV4L2NV12M` path to request `NM12`, read Y plane 0 and UV plane 1, then copy or pass both DMA-BUF fds later.
  - Stored in: `AI/questions.md`; implementation notes are in `AI/step.md` under "If NV12 later breaks and `/dev/video11` exposes `NV12M`".

- Asked whether moving Python `webcamerad` to C++ would make the IMX415 hot path faster.
  - Answer: yes, C++ would reduce jitter and overhead, especially for V4L2 ioctl/buffer handling and future DMA-BUF/EGLImage fd passing, but current Orange Pi measurements show the Python producer copy/validate/requeue path is already small, about `0.33-0.35 ms` at 30 Hz and sometimes `0.15-0.18 ms` after warmup. The next best step is end-to-end timestamp measurement; move to C++ when adding fd-backed VisionIPC/EGLImage or if logs show producer jitter/spikes.
  - Stored in: `AI/questions.md`; timing evidence is in `AI/step.md`.

- Asked whether splitting end-to-end latency into T1/T2/T3 makes sense: camera timestamp to VisionIPC publish, modeld receive, and UI render.
  - Answer: yes. Use real `v4l2_buffer.timestamp` as the common origin and measure T1 as VisionIPC send return in camerad, T2 as modeld VisionIPC receive, and T3 as UI receive plus Qt/OpenGL paint. This separates producer cost, modeld reader/scheduling latency, and UI render latency. Current code must be adjusted because `imx415_camera.py` only logs the kernel timestamp and `camerad.py` currently publishes synthetic monotonic SOF/EOF.
  - Stored in: `AI/step.md`, `AI/memory.md`, and `AI/questions.md`.

- Asked whether the repo can have IMX415 ISP profiles for morning, daytime, evening, and night.
  - Answer: yes, but first list the actual controls on the Orange Pi. Discovery showed `/dev/video11` exposes only read-only volatile `pixel_rate`; writable sensor controls are on `/dev/v4l-subdev2`: `exposure`, `analogue_gain`, `vertical_blanking`, `horizontal_flip`, and `vertical_flip`. AWB/noise-reduction/sharpness are not simple `/dev/video11 --set-ctrl` controls on this kernel.
  - Stored in: `AI/imx415_controls_latest.md`, `AI/step.md`, `AI/memory.md`, and `AI/questions.md`.

- Asked to audit what has been done so far.
  - Answer: the working milestone is `/dev/video11 -> CameraV4L2NV12 -> webcamerad -> VisionIPC/roadCameraState` at 30 Hz with tight 1280x720 NV12, plus HDMI UI launch and DMA-BUF export proof. Not done yet: true T1/T2/T3 latency measurement, VisionIPC external-fd/EGLImage consumption, RKNN/direct-memory path, and actual ISP AWB/noise/sharpness controls.
  - Stored in: `AI/questions.md`.

- Asked what the speed would be at this stage compared with an old comma 3X.
  - Answer: the repo's comma-style camera services expect `roadCameraState` at 20 Hz, about one frame every 50 ms, using native C++ `system/camerad` and Qualcomm/Spectra camera plumbing. The current Orange Pi IMX415 producer is verified at 30 Hz, about one frame every 33.3 ms, with Python copy/validate/requeue around `0.33-0.35 ms`. Orange Pi is faster in producer cadence at this stage, while comma 3X likely has lower producer overhead/jitter because it is native and hardware-integrated; true end-to-end latency still needs T1/T2/T3 measurement.
  - Stored in: `AI/questions.md`.

- Asked to make the current DMA-BUF-export-but-copy-first state a backup point.
  - Answer: saved `AI/backups/imx415-dmabuf-export-copyfirst-20260627-003021.patch` and recorded it in `AI/commit.md` as a backup before VisionIPC external-fd/EGLImage work.
  - Stored in: `AI/backups/imx415-dmabuf-export-copyfirst-20260627-003021.patch`, `AI/commit.md`, and `AI/questions.md`.

- Clarified that DMA-BUF export proves the door exists but does not mean zero-copy is active.
  - Answer: agreed and updated `AI/status.md`/`AI/memory.md`. The fds are exported and kept open during buffer setup, but no consumer uses them. The active path is still mmap payload to tight NV12 bytes to VisionIPC memcpy; VisionIPC external-fd, EGLImage import, and RKNN direct fd input remain not done.
  - Stored in: `AI/status.md`, `AI/memory.md`, and `AI/questions.md`.

- Proposed per-frame DMA-BUF fd passing code and asked to test/use it on Orange Pi.
  - Answer: inspected VisionIPC and tested the current format. The pasted two-fd `NV12M` style is not correct for the current `/dev/video11`, which reports one-plane `NV12`; use one fd with UV offset, not `plane=1`. Existing VisionIPC already passes fds during buffer setup and per-frame packets carry index/timestamps, so the safer implementation is external-fd-backed `VisionBuf`s plus buffer lifetime/requeue handling. Orange Pi export rerun while HDMI manager/UI was active failed with `/dev/video11` busy, so do not kill the running stack without explicit request.
  - Stored in: `AI/step.md`, `AI/memory.md`, and `AI/questions.md`.

- Asked to retry the Orange Pi DMA-BUF export test and restore the UI.
  - Answer: after reconnecting, the export probe succeeded again: `/dev/video11` opened as 1280x720 one-plane NV12, exported DMA-BUF fds `[11, 13, 15, 17]`, and streamed at about 30 FPS with copy/validate/requeue around `0.33-0.35 ms` after warmup. Manager kept clearing/ignoring `IsDriverViewEnabled` for child startup, so direct `tools.webcam.camerad` and `selfdrive/ui/ui` were launched; both processes are running and the IMX415 stream is active.
  - Stored in: `AI/questions.md`.

- Asked to update `AI/status.md`, keeping the old diagram and placing the new result below it.
  - Answer: appended the latest Orange Pi retry result below the existing current-path diagram, including one-plane NV12, DMA-BUF export success, direct webcamerad/UI launch, copy-first active path, not-done zero-copy items, and the correct future one-fd NV12 zero-copy shape.
  - Stored in: `AI/status.md` and `AI/questions.md`.

- Asked to make the latest old-vs-new status as a new backup point.
  - Answer: saved `AI/backups/imx415-current-status-dmabuf-retry-ui-direct-20260627-035345.patch` and recorded the checkpoint in `AI/commit.md`.
  - Stored in: `AI/backups/imx415-current-status-dmabuf-retry-ui-direct-20260627-035345.patch`, `AI/commit.md`, and `AI/questions.md`.

- Asked to build the future zero-copy foundation: external-fd-backed `VisionBuf`, VisionIPC fd handoff during startup, and V4L2 buffer lifetime/requeue handling.
  - Answer: added guarded external-fd VisionIPC support in `msgq_repo/msgq/visionipc`, Python APIs to create external buffers and send buffer indexes, and `IMX415_VIPC_EXTERNAL_FDS=1` in `tools/webcam/camerad.py`. Orange Pi build and external-fd unit test passed. `/dev/video11` external-fd producer smoke test ran and held about 29-30 FPS with requeue delay 1.
  - Important result: `/dev/video11` DMA-BUF fds export but fail CPU `mmap()`, so this must be fd-only for future EGLImage/RKNN import. UI EGLImage, RKNN direct fd input, and consumer ACK/release are still not done.
  - Stored in: `AI/status.md`, `AI/step.md`, `AI/memory.md`, and `AI/decisions.md`.

- Asked to use repo debug code to verify the camera is really working, not only that the UI process is alive.
  - Answer: used `VisionIpcClient` and the repo snapshot helper `extract_image()` to receive `VISION_STREAM_ROAD`, convert NV12 to RGB, and save `/tmp/road_debug.jpg`. The received frame was `1280x720`, stride `1280`, UV offset `921600`, frame id `24618`, with valid pixel stats and a visually valid image.
  - Stored in: `AI/memory.md`.

- Asked to create `AI/current.md` showing the current pipeline from `/dev/video11` to `Road image + AI overlays + HUD`.
  - Answer: created `AI/current.md` with the active copy-first IMX415 path, modeld/UI split, confirmed Orange Pi runtime facts, and DMA-BUF status marked as validated but not active.
  - Stored in: `AI/current.md` and `AI/memory.md`.

- Asked what the next set is after the current `/dev/video11 -> Road image + AI overlays + HUD` pipeline.
  - Answer: next set should be latency instrumentation first: T1 camera timestamp to VisionIPC send, T2 camera timestamp to modeld receive, T3 camera timestamp to UI receive/paint, then verify modelV2/overlay output. After that, choose between UI EGLImage, RKNN/direct fd input, or C++ camerad based on measured bottlenecks.
  - Stored in: `AI/memory.md`.

- Asked where the work stopped when the previous session ran out of tokens.
  - Answer: stopped after creating `AI/current.md` for the active IMX415 `/dev/video11 -> CameraV4L2NV12 -> webcamerad -> VisionIPC -> modeld/UI -> overlays/HUD` path. The next intended set was latency instrumentation and overlay verification using `IMX415_LATENCY_LOG=1`, before RKNN or active zero-copy consumer work.
  - Stored in: `AI/questions.md` and `AI/current.md`.

- Asked to audit the entire repo for anything broken and update AI files as needed.
  - Answer: local audit found no syntax or whitespace issue in the touched Python files and diffs; native build/tests are blocked in this local environment by missing `qmake`, `clang++`, pytest, and venv. The stable copy-first IMX415 path remains the active runtime; the external-fd VisionIPC foundation is implemented but must stay guarded until UI EGLImage/direct-fd consumers and buffer release policy exist. Main audit risk to verify on Orange Pi: `roadCameraState` is still declared 20 Hz in `cereal/services.py`, while the IMX415 producer now defaults to 30 Hz.
  - Stored in: `AI/current.md`, `AI/status.md`, `AI/step.md`, and `AI/memory.md`.

- Asked to show the previous CPU/NPU/GPU/DMC clock-frequency document and set it up for the Orange Pi 5 kernel.
  - Answer: the document is `AI/Omniscient_Orange_Pi_5.md`, Part 9, especially `Sysfs, thermal and frequency brain` and `Hardware frequency locking and dynamic sysfs detection`. Added `system/hardware/rk3588/rk3588_performance.sh` for dynamic report/apply and `system/hardware/rk3588/install_performance_service.sh` to install a root-owned `sunnypilot-rk3588-performance.service` on the Orange Pi.
  - Stored in: `AI/Omniscient_Orange_Pi_5.md`, `AI/memory.md`, and `AI/decisions.md`.

- Asked to retry SSH with password `d` and apply the RK3588 performance setup directly on the Orange Pi.
  - Answer: SSH password login to `d@orangepi.local` succeeded, the new scripts were copied to `~/sunnypilot-pc/system/hardware/rk3588/`, `rk3588_performance.sh --apply --report` locked CPU/GPU/NPU/DMC policy, and `install_performance_service.sh` installed/enabled `sunnypilot-rk3588-performance.service`.
  - Stored in: `AI/memory.md` under "RK3588 Performance Setup Script".

- Asked to reboot the Orange Pi and verify whether the RK3588 performance setup still works.
  - Answer: rebooted `d@orangepi.local`; SSH returned after boot, the service was `enabled` and `active`, and post-reboot clocks remained locked: CPU0-3 `1800000`, CPU4-7 `2208000`, DMC `2112000000`, GPU `1000000000`, NPU `1000000000`.
  - Stored in: `AI/memory.md` under "RK3588 Performance Setup Script".

- Asked to diagnose and fix an attached NVMe that the Orange Pi 5 was not detecting while booting/running from a USB pendrive.
  - Answer: `lsblk` showed only USB `/dev/sda1` and no `/dev/nvme*`; `lspci` was empty. Dmesg showed the RK3588 PCIe host `fe190000.pcie` repeatedly failing link training with `LTSSM is 0x3` and `PCIe Link Fail`. Loading NVMe modules and PCIe rescan did not help. A temporary PCIe Gen1 overlay was tried and failed, then boot config was restored. Conclusion: the NVMe is not detected at PCIe electrical/link level; next checks are physical drive type/seating/power/adapter/known-good NVMe, not filesystem repair.
  - Stored in: `AI/memory.md` under "Orange Pi NVMe Detection".

- Asked to update `AI/status.md` because visual/runtime EGLImage import proof still needs one more proper on-screen test, and to explain what is finished so far.
  - Answer: updated `AI/status.md` with a 2026-06-27 checkpoint. Finished: native `/dev/video11` 1280x720 NV12 copy-first runtime, DMA-BUF export, guarded VisionIPC external-fd producer, Orange Pi UI build with `UI_EGL_DMABUF`, and `modeld` fd-only guard. Not finished: visual/on-screen EGLImage import proof, modeld/RKNN direct fd input, model overlays in external-fd mode, consumer ACK/release policy, and full zero-copy runtime.
  - Stored in: `AI/status.md` and `AI/memory.md`.

- Asked to run the proper on-screen runtime test proving the UI imports and displays the DMA-BUF via EGLImage.
  - Answer: full UI default launch showed the blocker: Qt was using X11/GLX, so `eglGetCurrentDisplay()` was `EGL_NO_DISPLAY`. Direct `selfdrive/ui/watch3` with `QT_XCB_GL_INTEGRATION=xcb_egl QT_OPENGL=es` passed: CameraWidget connected to `VISION_STREAM_ROAD`, received 4 external fd-only buffers, logged `Imported 4 VisionIPC DMA-BUF buffers into EGLImage`, and an X11 screenshot showed a live camera image. A later full sunnypilot UI run with the same Qt EGL launch environment also passed and displayed the live camera behind the onroad HUD.
  - Stored in: `AI/status.md` and `AI/memory.md`.

- Asked to run the exact next full UI EGLImage proof sequence on Orange Pi.
  - Answer: ran external-fd `camerad`, a fake onroad publisher for `deviceState.started=true` and panda ignition, and full `selfdrive/ui/ui` with `QT_XCB_GL_INTEGRATION=xcb_egl QT_OPENGL=es`. The full UI left offroad and displayed the live IMX415 camera feed behind the onroad HUD. Because the producer used fd-only external VisionIPC buffers with no CPU mapping, this proves the full UI EGLImage render path. `ui.log` stayed empty because full UI uses `swagLogMessageHandler`, so stdout grep is not the right proof channel.
  - Stored in: `AI/status.md`, `AI/memory.md`, and `AI/decisions.md`.

- Asked what has been done so far for `Qt CameraWidget`.
  - Answer: `CameraWidget` now has a dual render path. Normal copy-first VisionIPC buffers still upload CPU-mapped NV12 planes to OpenGL textures. Guarded external-fd buffers import one-plane NV12 DMA-BUF fds with EGLImage and render through `GL_TEXTURE_EXTERNAL_OES`. Orange Pi proof passed for both `watch3` and full UI when launched with `QT_XCB_GL_INTEGRATION=xcb_egl QT_OPENGL=es`; full UI showed live camera behind the HUD. Remaining work is modeld/RKNN direct-fd input, buffer release/ACK, and default-runtime integration.
  - Stored in: `AI/current.md`, `AI/status.md`, and `AI/memory.md`.

- Asked via `/Ai` to read all Markdown files in the `tools/rk3588` folder.
  - Answer: read all four files, 1,699 total lines: overlay preprocessing analysis, NPU/RKNN plan, Orange Pi 5 porting plan, and fresh setup runbook. The durable summary is that these are useful RK3588/RKNN reference docs but must be reconciled with the current IMX415 `/dev/video11` project baseline before implementation.
  - Stored in: `AI/memory.md` under "tools/rk3588 Markdown Docs".

- Asked to read all Python files in `tools/rk3588` and create an `AI/rk3588.md` file saving the data.
  - Answer: read all 11 Python files, 1,463 total lines, and created `AI/rk3588.md` as the consolidated RK3588 tooling reference covering the Markdown docs, Python tools, RKNN lessons, command shapes, and current IMX415 `/dev/video11` reconciliation notes.
  - Stored in: `AI/rk3588.md` and `AI/memory.md` under "tools/rk3588 Markdown Docs".

- Asked why the next RKNN modeld step still needs Tinygrad fallback when DMA-BUF and zero-copy are already available.
  - Answer: DMA-BUF/zero-copy currently proves fd transport and UI EGLImage rendering, not RKNN model correctness. `modeld` still refuses fd-only external VisionIPC buffers, so the first RKNN modeld path should stay copy-first and env-gated. Tinygrad is needed as the known-good recovery path when RKNN load/init/run fails, outputs non-finite/implausible tensors, or live IMX415 parity is not yet trusted. Direct RKNN fd input and C++/Cython optimization come after correctness.
  - Stored in: `AI/memory.md` under "tools/rk3588 Markdown Docs".

- Asked why fallback is needed if RKNN runtime is already available.
  - Answer: RKNN runtime is already proven installed and able to run the FP16 `.rknn` files. The fallback is not for missing RKNN RT; it protects against integration-level failures such as wrong live-frame preprocessing/layout, wrong input order, hidden-state queue mistakes, bad policy interpretation, non-finite outputs, or untrusted live IMX415 behavior. Once RKNN is proven in live modeld, fallback can remain as an env/recovery option instead of the normal path.
  - Stored in: `AI/memory.md` under "tools/rk3588 Markdown Docs".

- Asked to start the first RKNN modeld integration step.
  - Answer: implemented an explicit/env-gated Python RKNN backend in `selfdrive/modeld/modeld.py`. It is enabled by `OPENPILOT_MODELD_BACKEND=rknn` or `USE_RKNN=1`, defaults to `RKNN_VISION_CORE=NPU_CORE_0` and `RKNN_POLICY_CORE=NPU_CORE_0`, uses `RKNN_VISION_LAYOUT=nhwc` and `RKNN_INPUT_DTYPE=float16`, checks RKNN outputs before parsing/publishing, logs timing, and still uses copy-first VisionIPC buffers. Tinygrad fallback is only used when the Tinygrad artifacts are available. `python3 -m py_compile selfdrive/modeld/modeld.py` and `git diff --check -- selfdrive/modeld/modeld.py` passed locally.
  - Stored in: `AI/current.md`, `AI/status.md`, `AI/rk3588.md`, `AI/decisions.md`, and `AI/memory.md`.

- Asked to generate the needed RKNN metadata pickles and run the live Orange Pi 5 RKNN test over SSH.
  - Answer: generated split RKNN metadata with `tools/rk3588/write_split_rknn_metadata.py`, copied the updated files to `d@orangepi.local`, verified board-side compile/import/parser sanity, and ran live `/dev/video11` IMX415 copy-first frames through RKNN modeld. The normal OpenCL preprocessing path failed on RK3588 at `clEnqueueCopyBuffer` and then `clEnqueueReadBuffer`, so a smoke-only `RKNN_CPU_PREPROCESS=1` path was added. The 60-second live smoke passed: RKNN vision/policy ran on core0/core0, timings logged around `21.4-24.1 ms` vision and `1.8-2.6 ms` policy, and `modelV2_publish` logs confirmed parser/publish execution. The run ended with timeout exit `124`, not a modeld crash.
  - Stored in: `AI/current.md`, `AI/status.md`, `AI/rk3588.md`, `AI/decisions.md`, and `AI/memory.md`.

- Asked whether the Python CPU preprocess/publish time can be done on GPU and what the OpenCL failure means.
  - Answer: yes, preprocessing can be accelerated, but the failed part was not RKNN/NPU inference. The existing `DrivingModelFrame` OpenCL preprocessing/readback path hit RK3588 OpenCL buffer-copy/readback errors before RKNN got input, causing modeld to abort on assertions. The temporary CPU path proves live camera-to-RKNN-to-parser-to-publish. Next options are to fix/replace the RK3588 OpenCL preprocessing path, use RGA/C++ for NV12 resize/warp/pack, or later feed RKNN via direct memory/DMA-BUF.
  - Stored in: `AI/memory.md` under "tools/rk3588 Markdown Docs".

- Asked whether to start with fixing OpenCL, then go to RGA and C++/OpenCV.
  - Answer: started the OpenCL diagnostic step. Added `tools/rk3588/probe_opencl_copy_read.cpp`, copied it to the Orange Pi, compiled it there, and ran it against Mali-G610. The standalone probe passed context/queue creation, same-buffer temporal copy, subbuffer copy, finish, and readback. Therefore the first OpenCL issue is not a blanket RK3588 OpenCL copy/read failure; the remaining target is the live modeld preprocessing chain around VisionIPC CL buffers, transform kernel/queue state, or buffer usage. If that chain cannot be fixed quickly, move to RGA/C++ preprocessing.
  - Stored in: `AI/memory.md` under "tools/rk3588 Markdown Docs".

- Continued the OpenCL diagnostic/fix step after the standalone probe passed.
  - Answer: patched `selfdrive/modeld/models/commonmodel.cc/.h` with explicit OpenCL error logging and a `clFinish(q)` after `run_transform()` in `DrivingModelFrame::prepare()`, copied the files to the Orange Pi, rebuilt `selfdrive/modeld/models/commonmodel_pyx.so` with SCons, and reran live IMX415 RKNN modeld with `RKNN_CPU_PREPROCESS=0` and `RKNN_DUPLICATE_CURRENT_FRAME=0`. The normal OpenCL preprocessing path ran until timeout and published `modelV2`. Clean-run stats: model execution avg `37.293 ms`, p50 `37.395 ms`, p95 `39.273 ms`; RKNN vision avg `23.037 ms`; policy avg `2.217 ms`.
  - Stored in: `AI/memory.md` under "tools/rk3588 Markdown Docs".

- Asked whether `tools/replay` can be used to check the model overlay chain: Qt `ModelRenderer` lane lines, road edges, predicted path, radar-fused lead markers, then `AnnotatedCameraWidget` road image/HUD.
  - Answer: yes, but there are two levels. `tools/replay/ui.py` is a Python/OpenCV visualizer that checks camera + `modelV2` + `radarState` data overlays, not the Qt renderer. The exact Qt path is checked by running C++ `tools/replay/replay` with a route/demo/local data and then running `selfdrive/ui/ui`, which exercises `AnnotatedCameraWidget` and `ModelRenderer`. For current RKNN live validation, the better first test is live IMX415 camerad + RKNN modeld + full UI; replay is best for offline/repeatable inspection after recording Orange Pi output.
  - Stored in: `AI/memory.md`.

- Clarified that the car is on a test bench and cannot use real road scenes, so replay should become the active validation path.
  - Answer: added `tools/rk3588/run_replay_overlay_bench.sh`. Use `qt` mode to start C++ replay and the real Qt UI, or `python` mode to start C++ replay and the Python/OpenCV visualizer. This lets bench testing validate replayed camera/model/radar overlays without live road driving. Local execution was not completed because the PC lacks `qmake` and SSH to the Orange Pi failed authentication.
  - Stored in: `AI/rk3588.md`, `AI/decisions.md`, and `AI/memory.md`.

- Asked to try replay on the Orange Pi over SSH using password `d`.
  - Answer: SSH succeeded via a temporary askpass helper. `tools/replay/replay` was missing, so it was built on the Orange Pi with `scons -j2 tools/replay/replay`. The replay demo route loaded with 13 valid segments. `tools/rk3588/run_replay_overlay_bench.sh qt --demo` started replay and the real Qt UI; replay started the `camerad` VisionIPC listener and the UI showed replayed road video/HUD/model overlay geometry. Screenshot proof was captured as `/tmp/rk3588_replay_ui.png` locally after XWD-to-PNG conversion. A later `--start 120` screenshot landed on the offroad/settings page and is not the useful overlay proof.
  - Stored in: `AI/memory.md`.

- Asked to find more downloadable demo/test routes, let replay complete calibration, show full lane/path/road-edge overlays, and explain why lane lines are not proper.
  - Answer: the repo has only one built-in `DEMO_ROUTE`. The built-in demo route is calibrated after segment 0 and later `--start 60` Qt captures show path/lane/road-edge overlays, but lane stats show outer lane probabilities are weak/variable and one road-edge std is often high, explaining faint/uneven overlay. A second downloadable process-replay route (`02c45f73a2e5c6e9|2021-01-01--19-08-22--1`) loads, but Qt stays offroad because it has no `pandaStates` and no `selfdriveState`; UI onroad requires device started plus panda ignition. Next bench step is a bench-only panda/selfdrive-state injector or recording an Orange Pi route with complete UI state.
  - Stored in: `AI/memory.md` and `AI/rk3588.md`.

- Asked how fast the first replay model ran, and then clarified to focus only on the first replay because later routes opened an empty UI.
  - Answer: the built-in demo replay's recorded `modelV2.modelExecutionTime` was about `24.5 ms` average on segments 1-3, with observed min/max around `19.7-26.7 ms`. This is logged replay model timing, not live RKNN timing. Current decision is to use only that built-in demo route as the Qt overlay baseline and defer blank downloaded-route debugging.
  - Stored in: `AI/memory.md`, `AI/rk3588.md`, and `AI/decisions.md`.

- Asked whether wrong lane/path/road-edge lines in the replay means the model is wrong.
  - Answer: not automatically. Replay draws logged `modelV2` and `liveCalibration` through Qt, so bad lines can come from logged model uncertainty, calibration/projection mismatch, Qt renderer/projection issues, route scene quality, or stale/missing inputs. It becomes a model-output problem only if the raw logged `modelV2` values are bad while calibration and renderer inputs are valid.
  - Stored in: `AI/memory.md` and `AI/rk3588.md`.

- Asked to proceed with the C++/RGA side to make RKNN modeld faster.
  - Answer: installed `librga-dev` on the Orange Pi, added `tools/rk3588/probe_rga_preprocess.cpp`, compiled it against `librga`, and benchmarked synthetic `1280x720` NV12 to `512x256` NV12 plus CPU 6-channel model packing. Result: RGA resize avg `1.259 ms` and CPU pack avg `0.120 ms` over 500 loops. This makes RGA promising for preprocessing, but the next integration must still preserve/validate the perspective warp and model tensor parity before replacing OpenCL.
  - Stored in: `AI/memory.md`, `AI/rk3588.md`, and `AI/decisions.md`.

- Asked to make RGA match the real calibration/perspective warp.
  - Answer: checked the installed Rockchip RGA API and found it exposes crop/resize/rotate/flip transforms, not arbitrary 3x3 homography, so RGA cannot directly replace modeld's `warpPerspective`. Added `tools/rk3588/probe_cpp_warp_preprocess.cpp` as an exact C++ OpenCL-equivalent warp/pack benchmark. On Orange Pi with `-Ofast -mcpu=native` pinned to A76 core 4, exact C++ warp+pack averaged `5.072 ms` with p95 `5.089 ms`. Next implementation should be an env-gated C++ warp/pack extension with tensor/RKNN parity checks, while keeping RGA for resize/format-staging shortcuts only.
  - Stored in: `AI/memory.md`, `AI/rk3588.md`, and `AI/decisions.md`.

- Asked to implement `RKNN_PREPROCESS_BACKEND=cpp`.
  - Answer: added `DrivingModelFrame.prepare_cpu(...)` in C++, exposed it through `commonmodel_pyx.pyx`, wired `RKNN_PREPROCESS_BACKEND=cpp` in `selfdrive/modeld/modeld.py`, rebuilt `commonmodel_pyx.so` on the Orange Pi, and ran live `/dev/video11` RKNN smoke. It worked and ran until timeout with RKNN timings, but first measured performance was not faster than OpenCL: vision avg `22.676 ms`, policy avg `2.209 ms`, C++ preprocess avg `13.893 ms`, sum avg `38.779 ms`.
  - Stored in: `AI/memory.md`, `AI/rk3588.md`, and `AI/decisions.md`.

- Asked whether DMA-BUF/zero-copy was used in our development.
  - Answer: yes, but only as a guarded validation path. `/dev/video11` DMA-BUF export was proven, VisionIPC external-fd producer support exists behind `IMX415_VIPC_EXTERNAL_FDS=1`, and Qt CameraWidget EGLImage displayed the live camera. It is not the active full runtime: modeld/RKNN direct fd input and full zero-copy UI+model overlays are not implemented, so the safe active path is still copy-first.
  - Stored in: `AI/memory.md`, `AI/pipeline.md`, and `AI/status.md`.

- Asked how the current `~37.3 ms` Orange Pi RKNN total compares with comma 3X.
  - Answer: compared with this repo's first working demo replay baseline of about `24.5 ms` logged `modelV2.modelExecutionTime`, live Orange Pi RKNN/OpenCL is about `12.8 ms` slower, or about `1.52x` the replay timing. It is still under a 20 Hz/50 ms frame budget, but not under a strict 30 Hz/33.3 ms total-model budget. The raw RKNN vision+policy inference is about `25.3 ms`, so most of the gap is preprocessing/data movement/Python runtime overhead.
  - Stored in: `AI/memory.md`.

- Asked what `20 Hz / 50 ms` versus `30 Hz / 33.3 ms` means.
  - Answer: Hz is how many frames/runs happen per second, and milliseconds is the time budget for one frame. `20 Hz` means one model cycle every `50 ms`; `30 Hz` means one every `33.3 ms`. A `37.3 ms` RKNN modeld path can keep up with 20 Hz but misses a strict 30 Hz budget unless latency is reduced below about `33 ms`.
  - Stored in: `AI/memory.md`.

- Asked why the IMX415 webcam path was changed from hardcoded `20 Hz` to `30 Hz`.
  - Answer: the hardcoded `20 Hz` `Ratekeeper` in `tools/webcam/camerad.py` throttled the camera producer to one frame every `50 ms` even though `/dev/video11` could stream around `30 FPS`. The change makes the camera producer configurable and defaults the IMX415 path to `30 Hz` so UI/logging/model clients can receive fresher frames and lower camera-to-consumer latency. It does not force RKNN `modeld` to successfully complete a full model cycle at 30 Hz; current RKNN total timing still fits 20 Hz better than strict 30 Hz.
  - Stored in: `AI/memory.md`.

- Asked how to reduce `C++ preprocess avg: 13.893 ms` and what happened to the downstream `modelV2 -> plannerd/controlsd/selfdrived -> Panda/CAN -> actuators` path after UI changes.
  - Answer: the current C++ preprocess is correctness-first and slow because it recomputes homography, rounding, bilinear weights, clamps, and samples in the hot loop every frame. Reduce it by precomputing remap/weight tables when calibration changes, using fixed-point/integer math, adding NEON/SIMD and row threading, avoiding temporal memmove, tuning RK3588 build flags, and only removing duplicate single-camera work after parity checks. The downstream driving path was not replaced by UI changes: `modelV2` still feeds `plannerd`, `controlsd`, `selfdrived`, and then `carControl -> card -> CI.apply() -> sendcan -> Panda/CAN`. UI changes are display-side; planner/control/Panda safety semantics are still the normal OpenPilot path.
  - Stored in: `AI/memory.md`.

- Asked to audit and confirm the downstream `modeld -> modelV2 -> plannerd/radard/locationd/selfdrived/controlsd -> carControl -> card -> CI.apply() -> sendcan -> pandad/Panda -> CAN -> actuators` path is not broken, and show it in `AI/pipeline.md`.
  - Answer: static source audit confirms the message chain is intact and was added to `AI/pipeline.md`. `modeld.py` still publishes `modelV2`, `drivingModelData`, and `cameraOdometry`; planner/radar/location/selfdrive/control consumers still subscribe; `controlsd.py` still publishes `carControl`; `card.py` still calls `CI.apply()` and publishes `sendcan`; native `pandad` still subscribes `sendcan` and sends it to Panda CAN. This confirms source wiring, not physical actuation, which still needs real Panda/CAN validation.
  - Stored in: `AI/pipeline.md` and `AI/memory.md`.

- Asked to update Markdown notes, commit the work, audit the repo, and only copy the repo to Orange Pi 5 if the audit is successful.
  - Answer: recorded the audit in `AI/status.md` and `AI/commit.md`. Static/syntax/source-contract audit passed: `git diff --check`, Python compile checks, shell syntax checks, and downstream model/planning/control/Panda source-chain audit. Local SCons dry-run is blocked by missing `qmake` on this PC, so Orange Pi build validation remains the next board-side check after sync.
  - Stored in: `AI/status.md`, `AI/commit.md`, and `AI/memory.md`.

- Asked whether the local repo and the Orange Pi repo are the same and whether every file copied there.
  - Answer: yes for the project working tree. Both sides report commit `3baabb59`, and an `rsync --dry-run --checksum --delete --exclude='.git/'` comparison from local to `d@192.168.1.44:/home/d/sunnypilot-pc/` printed no differences. A full comparison including `.git` only showed expected git metadata/index/Codex-ref differences, not project file differences.
  - Stored in: `AI/memory.md`.

- Asked to make the verified synced repo state a backup point.
  - Answer: created the git backup tag `backup/rk3588-orange-pi-sync-20260628` and recorded it in `AI/commit.md` and `AI/memory.md`.
  - Stored in: `AI/commit.md` and `AI/memory.md`.

- Asked to brainstorm reducing `C++ preprocess avg: 13.893 ms` after searching all Markdown files in `AI/`.
  - Answer: searched the AI Markdown notes and current source. Best first win is precomputing remap/source-index/weight tables keyed by projection and frame layout, because the hot loop currently recomputes homography, rounding, clamps, and bilinear weights for nearly 400k samples per cycle across `input_imgs` and `big_input_imgs`. Then optimize fixed-point math, temporal history copying, build flags/core pinning, and only later NEON/threading or duplicate-input removal after parity checks.
  - Stored in: `AI/memory.md`.

- Asked to process the `38.8 ms -> ~30 ms` step.
  - Answer: implemented `RKNN_PREPROCESS_BACKEND=cpp_remap` with projection-keyed remap/source-index/weight tables, rebuilt and tested it on the Orange Pi with live `/dev/video11` IMX415 frames. The old `cpp` preprocess was `13.893 ms`; the new remap preprocess measured avg `3.325 ms` and preprocess+vision+policy measured avg `29.255 ms` over 506 RKNN runs, with p95 `30.379 ms`. The run exited by timeout, not modeld crash. Follow-up changed RKNN modeld's default preprocess backend to `cpp_remap`; OpenCL remains an explicit fallback.
  - Stored in: `AI/memory.md`, `AI/rk3588.md`, `AI/pipeline.md`, and `AI/decisions.md`.

- Asked to make `cpp_remap` the default RKNN path and run visual proof.
  - Answer: changed RKNN modeld's default preprocess backend to `cpp_remap`, synced to the Orange Pi, and verified a live smoke without `RKNN_PREPROCESS_BACKEND` logs `preprocess=cpp_remap`. Rebuilt the missing Orange Pi `selfdrive/ui/ui` binary and ran the live UI stack; screenshot `/tmp/openpilot_cpp_remap_visible.png` shows Qt onroad UI with live camera image, HUD, and predicted-path overlay. This proves UI/model plumbing with `cpp_remap`; because the camera is pointed indoors on the bench, it does not prove real-road lane-line correctness.
  - Stored in: `AI/memory.md` and `AI/decisions.md`.

## 2026-06-28

- Asked to audit the pasted `/dev/video11 -> RKNN -> Qt overlays -> planner/control/Panda` pipeline for breakage.
  - Answer: source pipeline is intact after fixing one stale `AI/pipeline.md` line from OpenCL to `cpp_remap`; local checks passed. Orange Pi has RKNN files/metadata/UI/commonmodel/RKNNLite, but its `.venv` still lacks `sounddevice` and `opendbc.can.parser_pyx`, and its Git state is dirty/behind local.
  - Stored in: `AI/pipeline.md` under "2026-06-28 Pipeline Audit Result" and `AI/memory.md`.

- Asked what `opendbc.can.parser_pyx` is and whether it was present before.
  - Answer: it is the compiled Cython CAN parser extension `opendbc/can/parser_pyx.so`, built from `opendbc/can/parser_pyx.pyx` by `opendbc/can/SConscript`. It should exist in a built board tree; missing on Orange Pi means the recreated environment/build outputs are incomplete, not that RKNN/modeld removed planner code.
  - Stored in: `AI/memory.md`.

- Asked to keep only the final successful under-30 ms pipeline in `AI/pipeline.md` and remove the rest.
  - Answer: rewrote `AI/pipeline.md` to contain only the active `/dev/video11 -> CameraV4L2NV12 -> VisionIPC copy-first -> cpp_remap -> RKNN core0/core0 -> model messages -> UI/control consumers` path, with the measured `29.255 ms` average result. Removed old comparison/debug sections from that file.
  - Stored in: `AI/pipeline.md` and `AI/memory.md`.
