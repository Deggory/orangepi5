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

## 2026-07-04 - RKNN inputs_pass_through For Vision And Policy

Decision:

- Add `inputs_pass_through=[1, 1]` to vision RKNN inference.
- Change policy `inputs_pass_through` from `[0]*n` (copy mode) to `[1]*n` (zero-copy pass-through).

Files changed:

- `openpilot/selfdrive/modeld/modeld.py`

Reason:

- Vision inputs (`input_imgs`, `big_input_imgs`) in the `nhwc+fp16` path are backed by persistent pre-allocated `vision_nhwc_buffers` that outlive the `inference()` call. RKNN internal copy is unnecessary.
- Policy inputs are backed by persistent pre-allocated `policy_float16_inputs`. Same reasoning.
- Skips internal RKNN memcpy of ~800KB of FP16 data per inference call.
- Only safe for the nhwc+fp16 path; the else-branch creates temporaries so it stays in copy mode.

Expected savings: 1-3ms per inference frame.

## 2026-07-04 - Camera Pipeline Improvements

Decision:

- Replace busy-poll `sleep(0.001)` DQBUF wait with `select()` in both `read_frames()` and `read_external_frames()`.
- Change default V4L2 kernel buffer count from `4` to `3` (initially tried `2`, reverted after hardware testing).
- Remove redundant `validate_tight_nv12` call in `camerad.camera_runner()` for the `CameraV4L2NV12` path.

Files changed:

- `tools/webcam/imx415_camera.py`
- `tools/webcam/camerad.py`

Reason - select():

- The original code opens the V4L2 fd as `O_NONBLOCK` then retries DQBUF with `sleep(0.001)` on `EAGAIN`. This adds up to 1ms of artificial latency per frame.
- `select.select([self.fd], [], [], 1.0)` wakes within microseconds of the kernel signalling a completed frame buffer.
- Hardware proof: copy/validate/requeue dropped from ~0.73ms (busy-poll) to ~0.15ms (select) after warmup.

Reason - buffer count 4→3:

- Initial change to `2` was based on reasoning that the fast consumer (0.4ms) leaves 2 buffers sufficient.
- Hardware test showed alternating 33ms/66ms frame intervals with 2 buffers = effective 15 FPS.
- Root cause: RKISP ping-pong requires at least 2 buffers in the kernel queue at all times. With 2 total, the window where userspace holds one buffer starves the pipeline.
- `3` keeps 2 in the kernel queue while userspace processes one = zero frame drops, 30.00 FPS confirmed on hardware.
- Max stale-frame age: 3 × 33ms = 99ms (vs 132ms with old default of 4).

Reason - remove redundant validate:

- `CameraV4L2NV12.read_frames()` already validates every frame before yielding.
- The second call in `camerad.camera_runner()` was wasted work for the V4L2 path.
- The check is preserved for `CameraMJPG` fallback (detected via `hasattr(cam, '_tight_nv12')`).

Hardware verification on `d@192.168.1.44`:

```text
Buffer count: 3
All 15 frames: interval=33.33ms fps=30.00 (solid)
copy/validate/requeue: 0.15ms after warmup
```

## 2026-07-04 - Stage Timing And OpenCL Bug Fix

Decision:

- Measure stage timing on hardware to understand the 45ms breakdown.
- Fix the OpenCL preprocessing `KeyError: 'input_imgs'` bug.

Stage timing result (cpp_remap, hardware live /dev/video11, run=10):

```text
vision_input_pack_ms:     1.670  (dominant CPU stage)
vision_output_copy_ms:    0.013
vision_parse_ms:          0.398
feature_buffer_update_ms: 0.059
policy_input_pack_ms:     0.071
policy_output_copy_ms:    0.012
policy_parse_ms:          0.156
prev_curv_update_ms:      0.011
cpp_remap:                ~3.5ms separately measured
vision NPU:               ~36ms  (80% of total)
policy NPU:               ~2.7ms
Total:                    ~45ms (matches p50 = 45.164ms)
```

OpenCL bug fixed in `selfdrive/modeld/modeld.py` and `openpilot/selfdrive/modeld/modeld.py`:

```text
Bug: OpenCL path hardcoded 'input_imgs'/'big_input_imgs' as dict keys.
     Fails with models using 'img'/'big_img' naming (e.g. POPv2).
Fix: Use self.vision_input_key / self.vision_big_input_key.
     Added _frame_keys mapping for buffer_from_cl() which still uses
     self.frames['input_imgs'] internally.
```

OpenCL not yet benchmarked (bug existed before this fix). Benchmark next.

## 2026-07-04 - Update pipeline.md As Comprehensive New-Repo Porting Guide

Decision:

- Update `AI/Omniscient/pipeline.md` to be a complete porting guide for a new repo.

Implementation:

- Added "Latest Checkpoint - 2026-07-04" section.
- Added Stages 14-19 covering: hardware SSH (d@192.168.1.44), RKISP buffer minimum,
  inputs_pass_through optimization, pre-allocated output buffers, camera pipeline
  improvements (select(), buffer_count=3, redundant validate removed), first-ever
  measured stage timing breakdown, and OpenCL KeyError bug fix.
- Updated "Current Fast/Slow Map" with real measured numbers including stage timing.
- Updated "Validation Ledger" with 2026-07-04 verified items and corrected still-required list.
- Updated Super AI Prompt with new defaults (IMX415_V4L2_BUFFERS=3, RKNN_DISABLE_GC=1,
  RKNN_MODEL_TASKSET_CORES=4-7) and board access info.
- Added full branch commit chain (83b9b126 down to f9ee8eae and upstream).
- Synced updated file to Orange Pi board.

Reason:

- User needs a single authoritative file to port to a new repo.
- All current hardware facts, timing data, and known bugs must be in one place.

## 2026-07-04 - Refresh Short Checkpoint Docs From Latest Handoff

Decision:

- Update `AI/pipeline.md` and `AI/commit.md` so their top-level checkpoints match
  the detailed 2026-07-04 Stage 14-19 handoff in `AI/Omniscient/pipeline.md`.
- Fix a formatting artifact in `AI/memory.md` where the stage-timing/OpenCL
  sections contained literal `\n` text.

Reason:

- The user provided a final "Latest Checkpoint - 2026-07-04" summary and wants
  today's camera fixes, modeld optimizations, hardware tests, stage timings,
  validation ledger, Super AI Prompt, and commit chain discoverable from the
  normal AI memory files.
- `AI/commit.md` and `AI/pipeline.md` still looked like the July 3 checkpoint at
  the top, even though `AI/Omniscient/pipeline.md` had the current content.

## 2026-07-04 - Do Not Promote Explicit O3 RKNN Rebuild

Decision:

- Keep the current active RKNN artifacts:
  - `selfdrive/modeld/models/driving_vision_rk3588.rknn`
  - `selfdrive/modeld/models/driving_policy_rk3588.rknn`
- Do not replace them with the explicit O3 rebuild artifacts from
  `/tmp/rknn_o3_test/`.

Reason:

- The repo converter `tools/rk3588/convert_model_to_rknn.py` already defaults to
  `optimization_level=3`.
- Rebuilt explicit O3 FP16 artifacts on the Orange Pi using RKNN Toolkit2
  `2.3.2` and the same `driving_vision_rk3588.onnx` /
  `driving_policy_rk3588.onnx` sources.
- Same-input RKNNLite comparison was exactly identical for current vs rebuilt:
  vision `max_abs=0.0`, policy `max_abs=0.0`.
- Live timing variance overlapped:
  - current: p50/p99 `38.143/42.575ms`
  - rebuilt O3: p50/p99 `35.631/42.300ms`
  - current rerun: p50/p99 `34.579/39.411ms`

Conclusion:

- The current files are already effectively O3-equivalent. The measured speed
  difference was run-to-run variance, not a real new compiler optimization win.

## 2026-07-04 - Hardware SSH Test

Decision:

- Established SSH access to Orange Pi and ran live hardware tests for all camera and RKNN changes.

Orange Pi SSH:

```text
Host: 192.168.1.44
User: d
Password: d (stored in AI/ memory only, not in source code)
```

Hardware facts confirmed:

```text
Board: orangepi / RK3588 aarch64 / kernel 6.1.0-1025-rockchip
A76 at 2208000 Hz (locked) OK
NPU at 1000000000 Hz (locked) OK
DMC at 2112000000 Hz (locked) OK
/dev/video11 present, NV12 format confirmed
rknnlite: OK
driving_vision_rk3588.rknn: 76MB present
driving_policy_rk3588.rknn: 16MB present
commonmodel_pyx.so: present
ui binary: present
```

RKNN live pipeline (webcamerad + modeld + calibrationd):

```text
vision_ms:  32–41ms (avg ~37ms)
policy_ms:  2.4–3.3ms (avg ~2.7ms)
preprocess_ms: ~3.5ms avg
all processes alive during run
```

Files synced to board:

```text
tools/webcam/imx415_camera.py  (select + buffer_count=3)
tools/webcam/camerad.py        (redundant validate removed)
```

Note: this repo has both `selfdrive/modeld/modeld.py` and
`openpilot/selfdrive/modeld/modeld.py` modeld paths. Keep both in sync for
RKNN/OpenCL fixes and verify the board copy before timing or hardware tests.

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

## 2026-06-30 - RKNN INT8 Retry Direction

Decision:

- Do not road-test or make default the current INT8 RKNN artifacts.
- Do not repeat the same full-model `normal` INT8 rebuild as the next experiment.
- Next INT8 work should isolate failure with vision-only, policy-only, and intermediate/layer parity checks before another full conversion attempt.

Reason:

- The EnhancedOpenPilot FP16-to-FP32 then INT8 idea was already adapted into `tools/rknn/`.
- FP32-before-INT8, mixed FP16/INT8, and 300-sample replay calibration all produced fast but geometrically bad `modelV2` outputs.
- File size and finite random-output probes are insufficient; replay geometry and ONNX/RKNN parity must decide whether INT8 is useful.

## 2026-06-30 - Add RKNN Calibration Dump Path

Decision:

- Add an env-gated calibration sample dumper to `selfdrive/modeld/modeld.py`.

Reason:

- The first INT8 replay tests failed geometry, and the old calibration set had only 11 samples.
- RKNN INT8 calibration needs representative tensors from the real replay/live model pipeline, especially policy `features_buffer` after vision hidden-state history is filled.
- Normal driving behavior must remain unchanged unless the dump env vars are explicitly set.

Implementation:

- `RKNN_CALIB_DUMP_DIR` enables dumping.
- `RKNN_CALIB_DUMP_LIMIT` limits saved samples.
- `RKNN_CALIB_DUMP_EVERY` allows thinning the capture rate.
- Each saved sample writes the 2 vision inputs, 5 policy inputs, and matching dataset text files.
- `tools/rknn/reconvert_driving_int8.sh` now accepts `QUANTIZED_ALGORITHM`, so MMSE rebuilds can use the collected datasets.

Guardrail:

- Collect with the safe FP16 `_rk3588.rknn` artifacts, then rebuild INT8 as test artifacts only. Do not replace FP16 defaults until replay parity passes.

## 2026-06-30 - 300-Sample INT8 Calibration Still Fails Replay

Decision:

- Keep FP16 `_rk3588.rknn` as the only road-candidate default.
- Do not promote the 300-sample INT8 artifacts.

Reason:

- The Orange Pi collected 300 replay-derived calibration samples and rebuilt INT8 artifacts successfully with normal quantization.
- The resulting INT8 replay was fast, but geometry remained wrong and quantized/coarse.
- 300-sample MMSE was attempted first but was too slow for practical board iteration.

Observed result:

- INT8 timing during replay: vision roughly `20-23 ms`, policy roughly `5.0-5.5 ms`, preprocess roughly `3.7-4.5 ms`.
- Replay stats still failed: lane/path values showed about `1.615 m` quantization steps; `path_y_10` mean about `-2.37 m`; `path_y_20` mean about `-2.69 m`; far path mean about `-5.12 m`.

Next direction:

- INT8 needs selective/hybrid quantization or ONNX graph splitting to keep sensitive hidden features and policy output heads in FP16/float, not just more normal calibration samples.
- Added model files present in `selfdrive/modeld/models/`, `sunnypilot/modeld/models/`, and `sunnypilot/modeld_v2/models/`.

Reason:

- The model pipeline is central to RK3588/Orange Pi 5 work.
- Future RKNN/NPU work should happen behind a runner boundary, especially around `sunnypilot/modeld_v2/model_runner.py`, rather than by rewriting the whole model daemon.

## 2026-06-28 - Prioritize HDMI UI Jitter Before More Model Work

Decision:

- Treat visible HDMI/UI stability as the next priority after the live Orange Pi run.

Reason:

- Headless RKNN/NPU timing is already good enough for the current bring-up checkpoint.
- The HDMI/UI run made the system unstable with heavy jitter and dropped model frames.
- cpp_remap preprocessing is already about `3.3 ms`, so more preprocessing work is unlikely to be the biggest immediate win.

Next actions:

- Run `modeld` on RK3588 A76 big cores and UI on an A55 little core.
- Use `IMX415_CAMERA_FPS=20` for HDMI proof runs; keep 30 FPS for headless timing tests.
- Disable desktop/compositor scaling and match Qt UI resolution/aspect to the HDMI panel to reduce blur.
- Defer C++/Cython RKNN runner work until scheduling/display contention is better understood.

## 2026-06-28 - Align Orange Pi HDMI UI To Native 800x480

Decision:

- Calibrate the Orange Pi HDMI desktop to native `HDMI-1 800x480@60.11` with 1x scaling and align the Qt UI size to `800x480`.

Reason:

- Live board inspection showed the physical HDMI panel is `800x480`, while the repo's active Qt size was `800x420`.
- The mismatch left the UI running as a smaller decorated X11/Mutter desktop window, which can contribute to blur, wasted pixels, and awkward touch/window geometry.

Implementation:

- On the board, forced `HDMI-1` to native `800x480`, identity transform, text scale `1.0`, and disabled GNOME fractional scaling.
- In `selfdrive/ui/qt/qt_window.h`, changed `DEVICE_SCREEN_SIZE` to `{800, 480}`.
- In `selfdrive/ui/qt/qt_window.cc`, native matching `800x480` screens now use frameless fullscreen instead of a decorated desktop window. This is keyed on screen size because Orange Pi reports as `Hardware::PC()` in this checkout.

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
- Historical first defaults were `RKNN_VISION_CORE=NPU_CORE_0` and `RKNN_POLICY_CORE=NPU_CORE_0`; this was superseded on 2026-07-01 by the safety-first default `RKNN_VISION_CORE=NPU_CORE_0_1_2`, `RKNN_POLICY_CORE=NPU_CORE_0`.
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

## 2026-06-28 - Gate UI Model Overlays On Completed Calibration

Decision:

- Do not draw lane lines, road edges, predicted path, or replay debug model points unless `liveCalibration.calStatus == calibrated`.

Reason:

- Before calibration completes, the UI can fall back to identity/fake calibration and make valid model geometry appear in the sky or off the road.
- The camera/HUD being visible is useful during bring-up, but path/lane placement is not a trustworthy correctness signal until calibration reaches calibrated/100%.

Implementation:

- `selfdrive/ui/qt/onroad/model.cc`: `ModelRenderer::draw()` now returns before drawing model overlays unless live calibration is calibrated.
- `tools/replay/ui.py`: debug model overlays are drawn only when live calibration is calibrated.
- `tools/rk3588/inspect_replay_route.py`: replay inspection now reports device type, road-camera sensor, and frame id ranges to help diagnose replay overlay inputs.

Orange Pi validation:

- Synced the changes to `/home/d/sunnypilot-pc` on the Orange Pi.
- Python compile checks passed for replay helpers.
- Rebuilt `selfdrive/ui/ui` successfully on the Orange Pi with SCons.

## 2026-06-28 - Show Split RKNN Timing In Qt HUD

Decision:

- Publish split RKNN preprocess, vision, and policy execution times on `modelV2` and draw them in the Qt HUD.
- Show `R = PP + V + P` as the apples-to-apples RKNN path number, separate from broad `T = modelExecutionTime`.
- Do not reuse `uiDebug` for modeld timing, because UI already owns that publisher/debug channel.

Implementation:

- Added `ModelDataV2.rknnVisionExecutionTime`, `rknnPolicyExecutionTime`, and `rknnPreprocessExecutionTime`.
- RKNN `modeld` stores latest preprocess, `run_vision()`, and `run_policy()` durations and attaches them to each `modelV2` message.
- `HudRenderer` reads those fields and draws a small top-right black timing box with `PP`, `V`, `P`, `R`, and `T`.

Validation:

- Local `python3 -m py_compile selfdrive/modeld/modeld.py` and `git diff --check` passed.
- Orange Pi `scons -j4 selfdrive/ui/ui` passed after copying the updated schema/modeld/HUD files.
- Live HDMI test with a lean runner showed `webcamerad`, `ui`, `modeld`, and `calibrationd` alive; X11 listed an 800x480 `ui` window; a live `modelV2` sample reported split timing values.

## 2026-06-29 - Start Fresh Fork Port Folder

Decision:

- Create `AI/port/` as the focused porting handoff folder.
- Copy the current final `AI/pipeline.md` to `AI/port/pipeline.md`.
- Add `AI/port/port.md` with the first-step rule for new forks.

Reason:

- A fresh fork should first reproduce the branch's boot/camera/process baseline before RK3588 performance or RKNN work.
- The repo history shows `b51be4e2 feat(selfdrive): Make op run` is the foundational port commit, while `f39cc16f feat(more): Adapter to rk3588` is the later workload/rate adaptation.

First-step rule:

- Start with `USE_WEBCAM=1 ROAD_CAM=11 NO_DM=1`, a single `/dev/video11` road camera, missing-sensor relaxation for bench startup, and process selection that avoids missing comma-only services blocking Orange Pi bring-up.

Follow-up:

- Rewrote `AI/port/port.md` as a prompt for VS Code AI. The prompt tells the coding agent exactly which files to inspect first, which boot/camera/process baseline changes to make first, which RK3588/RKNN changes to avoid initially, and which narrow validation commands to run.
- Added `AI/port/memory.md` and `AI/port/decisions.md` so the port folder is self-contained and records the first-step rule locally.
- Added `AI/port/questions.md` so port-specific questions and answer pointers live in the port folder too.
- Revised `AI/port/port.md` so new users do not need to understand old history labels. The port folder now uses `Port Phase 1` and `Port Phase 2` behavior prompts.
- Revised again so `AI/port/memory.md`, `AI/port/decisions.md`, and `AI/port/questions.md` are pointer files back to the main AI knowledge files. The source of truth remains `AI/memory.md`, `AI/decisions.md`, and `AI/questions.md`.
- Added the fresh-fork model backend rule to `AI/port/port.md`: Phase 1 uses the fork's existing generic/non-TICI backend or fails clearly; it must not guess Orange Pi CPU/GPU/NPU or silently select RKNN. RKNN/NPU loading is Phase 3 and must be explicit/env-gated with runtime/artifact/metadata/layout/output/timing validation.
- Clarified the fresh-fork assumption in `AI/port/port.md`: treat sunnypilot/openpilot/comma forks as comma 3/3X-first and RKNN-unaware. Phase 1 removes comma-only startup assumptions and keeps/fails modeld clearly; RKNN is a new Phase 3 backend, not a default expectation.
- Clarified Phase 2 and Phase 3 in `AI/port/port.md`: Phase 2 is stabilization/measurement after startup, not RKNN and not default rate cutting. Phase 3 is creation of a new RKNN/NPU backend from scratch, with explicit gating and validation.
- Expanded `AI/port/pipeline.md` into the active new-fork port execution order. It now documents the local edit/check -> sync/copy -> SSH to Orange Pi -> run smallest live test -> inspect logs -> focused fix loop before final RK3588/RKNN target work.

## 2026-06-29 - Borrow Orange Pi Startup Ergonomics From PC Branch

Decision:

- Add the useful non-driving ergonomics from nanasemai's PC branch without changing the core camera/model/control path.

Implementation:

- Added `tools/rk3588/setup_orangepi_env.sh` to generate `.env.orangepi` with `USE_WEBCAM=1`, `ROAD_CAM=11`, `NO_DM=1`, IMX415 V4L2 NV12, RKNN `cpp_remap`, and repo-local data/cache paths.
- Added `tools/rk3588/start_orangepi_sunnypilot.sh` to load `.env.orangepi` plus optional `.env.orangepi.local`, create the configured data directories, activate `.venv` if available, and exec `launch_chffrplus.sh`.
- Added `SWAGLOG_ROOT`, `PERSIST_ROOT`, `STATS_ROOT`, `CONFIG_ROOT`, `MODEL_ROOT`, and `CRASH_LOG_ROOT` support to `system/hardware/hw.py`.
- Checked `common/params_pyx.pyx`; this checkout already has no eager `cloudlog` import, so no lazy-logging patch was needed there.

Reason:

- These changes make Orange Pi bring-up repeatable and keep params/logs/models/crashes under known directories during testing.
- They avoid adopting unrelated x86 webcam, 1080p, mapd, logging-format, or UI changes from the external PC branch.

## 2026-06-29 - Add Orange Pi Startup Preflight Gate

Decision:

- Add a small Orange Pi preflight/warmup gate before full sunnypilot launch.

Implementation:

- Added `tools/rk3588/preflight_orangepi.sh`.
- The preflight waits for `/dev/video${ROAD_CAM}`, attempts one native `CameraV4L2NV12` NV12 frame, checks `rknnlite` import and NPU hints when RKNN is selected, verifies RKNN model and metadata files, prints the RK3588 performance report, checks the performance service status when `systemctl` is available, and warns for missing compiled extensions/UI binary.
- Updated `tools/rk3588/start_orangepi_sunnypilot.sh` to run preflight before `launch_chffrplus.sh`.
- Updated `tools/rk3588/setup_orangepi_env.sh` to default `ORANGEPI_PREFLIGHT=1`, `ORANGEPI_PREFLIGHT_TIMEOUT=20`, and `ORANGEPI_PREFLIGHT_MODE=strict`.

Reason:

- Orange Pi 5 hardware/resource readiness is less controlled than comma 3X/TICI startup. A preflight makes camera, RKNN, NPU and build-artifact failures visible before manager starts and avoids confusing "startup" failures with model/camera bugs.

Escape hatch:

- Set `ORANGEPI_PREFLIGHT=0` to skip the gate.
- Set `ORANGEPI_PREFLIGHT_MODE=warn` to print warnings but continue.

## 2026-06-29 - Match Python Replay Path Height To Qt UI

Decision:

- Fix the debug replay path overlay by using the replay route's real calibration and camera geometry instead of tuning a visual offset.
- Apply the same replay-camera geometry idea to Qt onroad replay so the real UI can be validated with the demo route.

Implementation:

- `tools/replay/ui.py` now reads live calibration height when calibration is updated and passes it into `Calibration`.
- `tools/replay/lib/ui_helpers.py` stores `Calibration.height` and uses it when drawing `modelV2.position`.
- `tools/replay/ui.py` detects comma/tici replay frames (`1928x1208`, `ar0231`/`ox03c10`) and uses original replay intrinsics `1928x1208 focal=2648`; 1280x720 Orange Pi/IMX415 frames still use the repo's IMX415 camera config.
- `selfdrive/ui/qt/onroad/annotated_camera.cc` detects `1928x1208` road streams and uses the same original tici replay intrinsics for Qt replay projection; live `1280x720` IMX415 streams still use `FCAM_INTRINSIC_MATRIX`.

Reason:

- The replay route is calibrated and uses height about `1.153-1.155 m`; the Python debug UI hardcoded `1.22 m`, while Qt already uses the live calibration height.
- The demo replay route is comma `ox03c10` `1928x1208`, but this repo globally changed `tici/ox03c10` to Orange Pi IMX415 `1280x720 focal=900`. Replay needed original tici intrinsics to project onto the replay video, while live Orange Pi still needs the IMX415 config.

## 2026-06-29 - Add Full Replay RKNN Qt Bench

Decision:

- Add a bench path that replays recorded camera frames but blocks recorded model outputs, forcing this repo's RKNN `modeld` to publish fresh `modelV2` for Qt.

Implementation:

- Added `tools/rk3588/run_replay_rknn_qt_bench.sh`.
- `selfdrive/modeld/modeld.py` now uses original tici replay intrinsics for `1928x1208` `ar0231`/`ox03c10` replay road streams only.
- `modeld --demo` now creates minimal local `CarParams` instead of importing `opendbc` demo helpers, avoiding a board-side `LOGPRINT=INFO` logging crash during bench runs.
- Optional RKNN timing fields are written only when the generated Cap'n Proto schema supports them, so older board builds can still publish `modelV2`.

Validation:

- Orange Pi run `rk3588-replay-rknn-bench8` reached replay VisionIPC `1928x1208`, RKNN `cpp_remap`, fresh `modelV2`, and Qt UI. A direct subscriber saw `modelV2 valid=True alive=True updated=True frameId=3469 exec_ms=38.142 laneLines=4 pos=33`; screenshot `/tmp/run8_screen.png` showed the Qt road view with RKNN path/lead overlay and timing HUD.

## 2026-06-29 - Treat Current RKNN Geometry As Not Road-Test Ready

Decision:

- Do not treat the visible fresh RKNN Qt overlay as correctness proof.
- Treat the current wrong path, lane lines, and ego/plan geometry as an RKNN model artifact/conversion/parity failure until proven otherwise.

Reason:

- Recorded `modelV2` replay and debug/Qt projection can place overlays on the road when using the right replay intrinsics/calibration.
- The full replay-to-RKNN-to-Qt bench uses fresh `modelV2` from `driving_vision.rknn` and `driving_policy.rknn`; that fresh output is visibly wrong even though timing and message flow are alive.
- Current `selfdrive/modeld/models/` has only `driving_vision.rknn` and `driving_policy.rknn`; the RK3588 notes mention validated-looking `_rk3588.rknn` artifacts that are not present in this checkout.

Next validation:

- Locate or rebuild the correct RK3588 vision/policy artifacts, then compare ONNX/Tinygrad/recorded `modelV2` against fresh RKNN output on the same replay frames before any road test that trusts RKNN lateral/path behavior.

Replay-only result:

- On Orange Pi replay-only validation, recorded demo route segment 1 had sane model stats: lane probabilities about `[0.653, 0.897, 0.787, 0.178]` and pathY averages `y0=0.032`, `y10=-0.023`, `y20=-0.205`.
- Fresh RKNN replay on the same demo stream failed geometry sanity: lane probability means about `[0.033, 0.101, 0.087, 0.009]`, path values stuck at zero near `y0/y5/y10`, `path_y20` mean `-0.934`, far path mean `-3.73`, and max absolute path y `13.76 m`.
- Decision stands: current RKNN artifacts are not road-test ready even though replay/modeld/UI plumbing and timing are alive.

## 2026-06-29 - Require Corrected RK3588 RKNN Artifacts

Decision:

- Make the corrected RK3588 artifact names the default: `driving_vision_rk3588.rknn` and `driving_policy_rk3588.rknn`.
- Make `RKNN_DUPLICATE_CURRENT_FRAME=0` the default so validation uses normal temporal history.
- Make Orange Pi preflight resolve and check the same RKNN paths that `modeld` will use.

Reason:

- Replay-only validation failed while running the stale early artifacts `driving_vision.rknn` and `driving_policy.rknn`.
- Project RKNN notes identify two conversion fixes that belong in the corrected artifacts: vision ReduceL2 prescale and policy negative-index GatherND feature-crop rewrite.
- Failing fast when corrected artifacts are absent is safer than publishing geometrically bad lane/path/ego outputs.

Implementation:

- Updated `selfdrive/modeld/modeld.py`.
- Updated Orange Pi env/start/replay/preflight helpers.
- Updated `tools/rk3588/probe_split_rknn_fp16.py` defaults.
- Updated `AI/pipeline.md` to document the corrected artifact path and replay-only failure gate.

## 2026-06-29 - Rebuild RKNN Artifacts From User-Provided ONNX

Decision:

- Use the user-provided `driving_vision.onnx` and `driving_policy.onnx` as the active source models, but regenerate metadata from their embedded `output_slices` instead of reusing the old split RKNN metadata.
- Update RKNN runtime to match the actual policy contract: 5 policy inputs and full policy output parsing.

Reason:

- The new ONNX files do not match the previous `(1576 vision, 1000 policy)` split artifacts.
- Vision output is `(1,632)` and policy output is `(1,5884)`.
- Reusing the old slices would parse valid RKNN tensors as the wrong fields and recreate bad geometry.

Implementation:

- On Orange Pi, installed local RKNN Toolkit2 wheel into `.venv`.
- Rewrote vision ONNX with `--float-inputs`; Gelu/ReduceL2 rewrite patterns were not present in this ONNX, but input Cast bypass was required.
- Built `driving_vision_rk3588.rknn` and `driving_policy_rk3588.rknn`.
- Regenerated `driving_vision_metadata.pkl` and `driving_policy_metadata.pkl` using `selfdrive/modeld/get_model_metadata.py`.
- Updated `selfdrive/modeld/modeld.py` to pass `lateral_control_params` and `prev_desired_curv` into policy RKNN and parse full policy outputs when lane/road/lead slices exist.

Validation:

- RKNNLite random-input smoke loaded both models and produced finite outputs.
- Replay-only validation with corrected artifacts produced sane lane probabilities and near/mid path values:
  - fresh RKNN lane probs avg about `[0.760, 0.983, 0.847, 0.168]`
  - recorded lane probs avg about `[0.653, 0.897, 0.787, 0.178]`
  - fresh RKNN path y averages `y0=-0.024`, `y10=-0.072`, `y20=-0.241`
  - recorded path y averages `y0=0.032`, `y10=-0.023`, `y20=-0.205`
- Runtime is slower than the old compact artifacts: model execution about `55 ms`, with vision about `31-33 ms` and policy about `9-10 ms`.

## 2026-06-29 - Qt RKNN Replay UI Close Was Normal Bench Shutdown

Decision:

- Treat `/tmp/rknn_ui_show1` as a completed replay UI proof window, not a UI crash, unless a later run produces a crash-specific log/core.

Evidence:

- No replay/UI/modeld/state-injector process remained when checked over SSH.
- The log reached RKNN timing run `600` and ended with `shutdown: in progress...` and `shutdown: done`.
- The copied screenshot `/tmp/rknn_ui_show1.png` showed the Qt onroad replay road video, HUD, and model overlay.

## 2026-06-29 - Add Focused INT8 RKNN Test Toolkit

Decision:

- Add a new `tools/rknn/` focused only on sunnypilot driving vision/policy INT8 conversion.
- Do not copy the full `/home/d/enhancedopenpilot/tools/rknn` tree because it contains unrelated YOLO/stereo examples and large model blobs.
- Do not replace the FP16 default RKNN artifacts yet; generate `_int8.rknn` test artifacts instead.

Reason:

- The donor policy dataset listed only 3 inputs, but this repo's current policy ONNX/RKNN contract has 5 inputs.
- INT8 speed is useful only if replay geometry parity remains sane.

Implementation:

- Added `tools/rknn/scripts/convert_driving_int8.py`.
- Added `tools/rknn/reconvert_driving_int8.sh`.
- Added `tools/rknn/verify_driving_quantization.py`.
- Added calibration dataset text files and copied 77 `.npy` tensors for the current 2-input vision and 5-input policy contracts.
- Built `driving_vision_rk3588_int8.rknn` and `driving_policy_rk3588_int8.rknn` on Orange Pi and copied them back locally.

Validation:

- Local syntax checks passed: Python compile, shell `bash -n`, and `git diff --check`.
- Orange Pi RKNN Toolkit import passed.
- RKNNLite random-input probe with INT8 artifacts produced finite outputs:
  - vision avg about `23.5 ms`
  - policy avg about `6.1 ms`
- Replay bench loaded the INT8 artifacts and logged faster timings, commonly vision `20-22 ms`, policy `5.0-5.5 ms`, preprocess `3.7-4.5 ms`.
- Replay geometry is not yet accepted: initial INT8 stats showed coarse/repeated path values around `0.493 m` steps and require same-frame FP16/recorded comparison before road use.

## 2026-06-30 - FP32 Before INT8 Still Fails Replay Geometry

Decision:

- Do not use `driving_vision_rk3588_int8_fp32.rknn` or `driving_policy_rk3588_int8_fp32.rknn` as defaults.
- Keep the corrected FP16 `_rk3588.rknn` artifacts as the safer current path.

Reason:

- FP32 promotion before INT8 did not remove the coarse output quantization seen in replay.
- The replay path/lane values still moved in roughly `0.493 m` steps and did not match the sane FP16/recorded geometry.

Validation:

- Orange Pi RKNNLite random-input probe loaded the FP32-before-INT8 artifacts and produced finite outputs.
- Timing remained improved: vision about `25.4 ms`, policy about `6.16 ms` in the random probe.
- Replay-only stats under `rk3588-rknn-int8-fp32-test1` collected 30 samples but showed bad geometry:
  - lane probs mean about `[0.078, 0.728, 0.721, 0.122]`
  - `path_y_10` mean about `-0.526`
  - `path_y_20` mean about `0.329`
  - far path mean about `6.56 m`

Next:

- Generate a larger replay-derived calibration set.
- Try `--quantized-algorithm mmse`.
- Test mixed pairs: FP16 vision + INT8 policy, then INT8 vision + FP16 policy, to isolate which model corrupts geometry most.

## 2026-06-30 - Mixed FP16/INT8 Tests Show Both INT8 Models Are Unsafe

Decision:

- Do not use either INT8 vision or INT8 policy for road behavior.
- Keep both active defaults on the corrected FP16 `_rk3588.rknn` artifacts.

Evidence:

- FP16 vision + INT8 policy replay still produced the obvious coarse quantized policy outputs:
  - lane probs about `[0.078, 0.728, 0.710, 0.122]`
  - `path_y_10` stuck around `-0.493`
  - repeated `0.493 m`-style path/lane steps
  - timing: vision `~30-32 ms`, policy `~5.0-5.5 ms`
- INT8 vision + FP16 policy replay also failed:
  - lane probs about `[0.091, 0.574, 0.669, 0.118]`
  - `path_y_20` mean about `-2.02`
  - far path mean about `-9.43`
  - timing: vision `~21-23 ms`, policy `~8.8-9.3 ms`

Conclusion:

- INT8 policy quantization directly corrupts policy outputs.
- INT8 vision quantization corrupts hidden features enough that the FP16 policy produces bad geometry.
- The next INT8 attempt must improve calibration and/or selectively avoid quantizing sensitive heads/features, not simply swap one INT8 half into the current pipeline.

## 2026-06-30 - Use CPU-Only RKNN Toolkit2 Venv for AMD PC MMSE

Decision:

- Use `/tmp/rknn-mmse-cpu-venv` for x86 RKNN Toolkit2 conversion on the AMD Linux PC.
- Avoid CUDA/NVIDIA Torch wheels for this host.
- Do not replace the FP16 default RKNN artifacts with the new MMSE INT8 outputs until Orange Pi RKNNLite smoke and replay parity pass.

Reason:

- The PC is `x86_64`, and RKNN Toolkit2 `2.3.2` has a compatible Linux CPython 3.12 wheel.
- CPU-only Torch satisfies Toolkit2 conversion needs here; CUDA is unnecessary and wasteful on an AMD machine.
- RKNN Toolkit2 `2.3.2` is not compatible with `onnx 1.22.0` because it expects `onnx.mapping`, so pin `onnx==1.16.1`.

Validation:

- Import check passed for `from rknn.api import RKNN` with `torch 2.4.0+cpu`.
- MMSE conversion completed for both checked-in 11-sample datasets:
  - `/tmp/rknn-mmse-out/driving_vision_rk3588_mmse_11.rknn` about `31.0 MB`
  - `/tmp/rknn-mmse-out/driving_policy_rk3588_mmse_11.rknn` about `42.0 MB`
- Size check passed at about `73.1 MB` total versus `143.5 MB` for the FP16 RKNN pair.

Next:

- Copy the MMSE artifacts to Orange Pi.
- Run RKNNLite smoke first, then replay-only geometry/parity.
- Keep the artifacts as test-only unless replay geometry matches the FP16 baseline.

## 2026-06-30 - MMSE-11 INT8 Is Fast But Still Not Road-Valid

Decision:

- Do not promote `driving_vision_rk3588_mmse_11.rknn` or `driving_policy_rk3588_mmse_11.rknn`.
- Keep the corrected FP16 `_rk3588.rknn` pair as the only road-candidate RKNN default.

Reason:

- Orange Pi replay timing is good, but geometry still shows INT8 quantization artifacts.
- The 11-sample calibration set is too small or not representative enough for these geometry-sensitive outputs.

Validation:

- RKNNLite smoke loaded both MMSE artifacts and produced finite outputs.
- Replay timing over 706 samples:
  - vision p50 about `21.05 ms`, p95 about `22.55 ms`
  - policy p50 about `5.20 ms`, p95 about `5.45 ms`
  - cpp_remap preprocess p50 about `3.72 ms`, p95 about `3.79 ms`
  - median sum about `29.97 ms`
- Replay `modelV2` path/lane stats still had fixed/quantized values, including repeated `0.405669 m`-level steps and lane probabilities around `[0.116, 0.688, 0.535, 0.116]`.

Next:

- If continuing INT8, run PC/MMSE with the 300-sample replay calibration dump or investigate selective/hybrid quantization for sensitive vision hidden features and policy output heads.

## 2026-06-30 - Make Pipeline Doc Reflect Current FP16 Baseline

Decision:

- Rewrite `AI/pipeline.md` around the current FP16 RKNN path.
- Remove stale claims that the active pipeline is the old under-30 ms compact artifact path.
- Keep INT8/MMSE only as removed failed experiments, not as active pipeline choices.

Reason:

- The corrected FP16 `_rk3588.rknn` artifacts are the current good replay reference.
- INT8/MMSE speed was good but replay geometry failed.
- Future speed work should optimize the FP16 runtime, graph/layout, and preprocessing while preserving replay path/lane correctness.

## 2026-06-30 - Preserve NHWC FP16 For Current RKNN Speed Work

Decision:

- Do not switch the current `driving_vision_rk3588.rknn` runtime to direct NCHW or uint8 input.
- If building a C++ RKNN runner now, feed the current artifact with the known-good NHWC float16 vision inputs first.
- Treat NCHW and uint8 as future artifact rebuild experiments, not drop-in runtime switches.

Reason:

- Direct NCHW float16 and direct NCHW uint8 replay both produced bad model geometry.
- The small timing gain from direct uint8 is not useful if lane/path probabilities collapse.
- The first C++ runner goal is to remove Python overhead while preserving exact FP16 replay behavior.

## 2026-06-30 - RKNN FP16 Speed Optimization Order

Decision:

- Optimize the current FP16 RKNN path in stages, preserving replay geometry after each stage.

Order:

1. Add fine-grained timing around vision cast/transpose, RKNNLite calls, vision parse, feature buffer update, policy input casts, policy RKNN, policy parse, message fill, and publish.
2. Remove low-risk Python allocations by preallocating/reusing NHWC float16 vision buffers and policy float16 input buffers.
3. Build a minimal C++/Cython RKNN execution bridge that keeps the proven NHWC float16 contract and runs both vision and policy through the RKNN C API.
4. Move output slicing/hidden-state copy into the bridge only after the pure execution bridge matches replay output.
5. Consider a fuller C++ modeld loop only after the bridge proves a meaningful speed win.
6. Treat rebuilt NCHW or uint8 artifacts as separate experiments gated by replay parity.

Reason:

- The current bottleneck is mostly Python glue/copy/layout work around valid FP16 NPU execution.
- `cpp_remap` is already about `3.7 ms` p50, so preprocessing is not the first big target.
- Core masks only gave about `0.5 ms` improvement.
- INT8/MMSE and direct current-artifact NCHW/uint8 failed geometry.

## 2026-07-01 - Keep C-Contiguous NHWC FP16 Until C++ Bridge

Decision:

- Keep the Python RKNN vision input path producing C-contiguous NHWC float16 arrays.
- Use the new `RKNN_STAGE_TIMING_LOG_EVERY` logs for future FP16 speed tests.
- Make the next real implementation target a minimal C++ RKNN bridge that performs NHWC float16 packing and RKNN C API calls without changing the model contract.

Reason:

- Orange Pi replay stage timing shows vision packing costs about `5.6 ms`, while publish/fill work is small.
- A non-C-contiguous NumPy shortcut reduced the visible pack timing but caused RKNN vision to slow from about `31.6 ms` to about `42 ms`.
- The speed path should remove Python/object/layout overhead while preserving the known-good FP16 replay geometry.

## 2026-07-01 - Add Env-Gated C++ Vision Pack

Decision:

- Add `RKNN_CPP_PACK=1` as an experimental path for converting current `NCHW uint8` vision tensors to C-contiguous `NHWC float16` in C++ through `commonmodel_pyx`.
- Keep the Python C-contiguous pack as the default path for now.

Reason:

- The C++ pack is byte-exact against the current Python pack, so it does not change RKNN model inputs.
- Orange Pi replay showed the target improvement: `vision_input_pack` p50 dropped from about `5.6 ms` to about `1.664 ms`, and full `modelExecutionTime` p50 dropped to about `46.881 ms`.
- Keeping it env-gated lets us run longer UI/live validation before promoting it.

Validation:

- `python3 -m py_compile selfdrive/modeld/modeld.py` passed locally and on the Orange Pi.
- `scons -u -j2 selfdrive/modeld/models/commonmodel_pyx.so` rebuilt successfully on the Orange Pi.
- C++ pack parity was exact against NumPy pack on `(1, 12, 128, 256)` input.
- Headless RKNN replay published fresh `modelV2` with moving path/lane values and no INT8-style fixed stepping.

## 2026-07-01 - Safety-First RKNN Core Mask For Spike Tests

Decision:

- For the next safety-first spike tests, use:
  - `RKNN_CPP_PACK=1`
  - `RKNN_VISION_CORE=NPU_CORE_0_1_2`
  - `RKNN_POLICY_CORE=NPU_CORE_0`

Reason:

- The faster-median split `vision=NPU_CORE_0_1, policy=NPU_CORE_2` showed worse Qt UI tail latency and earlier multi-hundred-ms max spikes.
- `vision=NPU_CORE_0, policy=NPU_CORE_0` was slower and had worse p95/p99 in the 5-minute UI comparison.
- Removing per-frame RKNN/stage logging eliminated the huge 300-700 ms spikes, but replay still showed a real ~70 ms p99 both with Qt UI and headless.
- Therefore the all-core vision/core0 policy setting is the safest replay-tested core mask so far, but live IMX415 `/dev/video11` p99 remains the needed proof before judging real driving latency.

## 2026-07-01 - RKNN C++ Pack Stale Extension Fallback

Decision:

- Make the `RKNN_CPP_PACK=1` helper import optional in `selfdrive/modeld/modeld.py`.
- If `commonmodel_pyx.so` is stale or lacks `pack_nchw_u8_to_nhwc_fp16_into`, log once and fall back to the Python C-contiguous NHWC float16 pack.
- Add the missing `<array>` include to `selfdrive/modeld/models/commonmodel.cc`.

Reason:

- The newest C++ pack optimization requires rebuilding `selfdrive/modeld/models/commonmodel_pyx.so` on the Orange Pi.
- If only Python/HUD files were copied, `modeld` could crash at import before reaching runtime fallback logic.
- The fallback preserves the known-good FP16 path, only losing the C++ pack speedup until the board extension is rebuilt.

Validation:

- `python3 -m py_compile selfdrive/modeld/modeld.py` passed locally.
- `git diff --check` passed locally.
- Local SCons dry-run is still blocked by missing `qmake`; board build/log validation remains required.

## 2026-07-01 - Live RKNN Spike Test Helper

Decision:

- Add `tools/rk3588/run_live_rknn_spike_test.sh` for the next latency validation.
- Extend `tools/rk3588/collect_modelv2_stats.py` to report `modelExecutionTime` p50/p95/p99/max and counts over 50/60/70 ms.

Reason:

- Clean replay testing still had about 70 ms p99 even without Qt UI, so replay load may be causing or amplifying spikes.
- The next meaningful proof is live IMX415 `/dev/video11` timing with replay removed and per-frame RKNN/stage logs disabled.
- The helper standardizes the intended safe defaults: `RKNN_CPP_PACK=1`, all-core vision, core0 policy, `IMX415_CAMERA_FPS=30`, and timing log spam off.

Validation:

- `bash -n tools/rk3588/run_live_rknn_spike_test.sh` passed locally.
- `python3 -m py_compile tools/rk3588/collect_modelv2_stats.py` passed locally.
- `git diff --check` passed locally.
- Direct board run was blocked by SSH authentication failure from this session.

## 2026-07-01 - Promote Safety-First RKNN Core Default

Decision:

- Make `RKNN_VISION_CORE=NPU_CORE_0_1_2` and `RKNN_POLICY_CORE=NPU_CORE_0` the active default.
- Apply it in `selfdrive/modeld/modeld.py`.
- Apply it in `tools/rk3588/setup_orangepi_env.sh`.
- Generate the Orange Pi env with `RKNN_CPP_PACK=1`, `RKNN_TIMING_LOG_EVERY=0`, and `RKNN_STAGE_TIMING_LOG_EVERY=0`.

Reason:

- The split-core mask `vision=NPU_CORE_0_1, policy=NPU_CORE_2` can have better median timing but showed worse p99/max spikes in longer Qt replay.
- The old `core0/core0` default was slower and had worse replay p95/p99 than all-core vision/core0 policy.
- `vision=NPU_CORE_0_1_2, policy=NPU_CORE_0` is the safest replay-tested mask so far after removing log spam.

Validation:

- Still requires live IMX415 `/dev/video11` p99 validation before calling it driving-safe.

## 2026-07-01 - POPv2 RKNN Trial Contract Support

Decision:

- Allow RKNN `modeld` to run both the current 5-input policy contract and the older POPv2 split contract.
- Use POPv2 metadata with vision inputs `img,big_img`, policy input `desire_pulse`, vision output `(1,1576)`, and policy output `(1,1000)`.
- Keep the same safest replay-tested runtime knobs for the trial: `RKNN_CPP_PACK=1`, `RKNN_VISION_CORE=NPU_CORE_0_1_2`, `RKNN_POLICY_CORE=NPU_CORE_0`, and per-frame timing logs off.

Reason:

- POPv2 from `Deggory/openpilot-models-onnx` is not the same model contract as the current rebuilt FP16 artifacts. Without dynamic input-name/order handling, modeld would try to feed the POPv2 policy as the newer 5-input policy and fail.
- The old split output slices also need parser-safe metadata, especially the narrower `lead` slice and `desired_curvature` policy slice.

Validation:

- Local and Orange Pi `py_compile` passed for `selfdrive/modeld/modeld.py` and `tools/rk3588/write_split_rknn_metadata.py`.
- RKNNLite smoke passed for both POPv2 RKNN files with finite outputs.
- Headless replay on Orange Pi published 1000 fresh `modelV2` samples with p50 `44.140 ms`, p95 `49.563 ms`, p99 `66.328 ms`, max `71.850 ms`.
- POPv2 is still a trial artifact; visual/replay parity is needed before treating its geometry as road-valid.

## 2026-07-02 - Rewrite Orange Pi RKNN Pipeline Handoff

Decision:

- Rewrite `AI/Omniscient/pipeline.md` as the primary stage-by-stage handoff for the Orange Pi 5 / RK3588 / IMX415 / RKNN pipeline.
- Include a copy-paste prompt for future agents and an ordered speed plan for making RKNN faster.

Reason:

- The user wants a new person to understand what was done at each stage without reconstructing the work from scattered notes.
- RKNN speed work is risky if it skips validation; the file now makes the required order explicit: baseline, live p99, stage separation, extension rebuild, scheduling/frequency, NPU masks, preprocessing parity, INT8 guardrails, C++ RKNN bridge, then zero-copy.

Validation:

- Checked the rewritten file contains the camera/GPU/RKISP clarification, stage sections, current fast/slow map, prompt format, and step-by-step RKNN speed plan.

Follow-up:

- Expanded the top of `AI/Omniscient/pipeline.md` into a start-to-current "Whole Project Story" covering the first `master-rk3588` commit chain, what that branch solved, what it did not solve, repo memory setup, camera/RKISP, native V4L2 NV12, UI 800x480 work, DMA-BUF/EGLImage proof, replay/RKNN benches, RKNN runner, conversion/artifact history, rejected INT8 paths, POPv2 trial, speed improvements, current timing, and remaining validation.
- Upgraded the prompt section to "Super AI Prompt For The Next Agent" with explicit context-loading rules, safe defaults, project history, camera/GPU/NPU boundaries, replay caveats, conversion checks, speed rules, and safety guardrails.

## 2026-07-03 - Lean Live RKNN Spike Test Runner

Decision:

- Patch `tools/rk3588/run_live_webcam_rknn.py` so it creates `/dev/shm/$OPENPILOT_PREFIX` before starting managed processes.
- Default the live timing runner to lean processes only: `webcamerad`, `modeld`, and `calibrationd`.
- Keep UI/soundd/plannerd optional behind `RK3588_LIVE_INCLUDE_UI=1`.

Reason:

- The live p99 test failed before publishing `modelV2` because the msgq prefix directory did not exist.
- `soundd` and `plannerd` are not needed for live model timing and were crashing on known missing board dependencies (`sounddevice`, `opendbc.can.parser_pyx.so`).
- Measuring model p99 should isolate live camera/model timing before adding UI/planner contention back in.

Validation:

- Local `py_compile` passed for the patched runner and stats collector.
- Orange Pi preflight passed with only the known CAN parser warning.
- A short 300-sample live run published `modelV2`.
- Full 2800-sample live run produced `modelExecutionTimeMs` p50 `42.950`, p95 `48.893`, p99 `49.611`, max `51.461`, over50 `13`, over60 `0`, over70 `0`.

## 2026-07-03 - RKNN Spike Hardening Defaults

Decision:

- Disable Python auto-GC by default for RKNN `modeld` runs, with `RKNN_DISABLE_GC` and optional `RKNN_GC_COLLECT_EVERY` overrides.
- Pin RKNN `modeld` to big cores `4-7` in RK3588 replay/live helpers via `RKNN_MODEL_TASKSET_CORES`.
- Add `RK3588_LOCK_PERFORMANCE` hooks to the RKNN helpers so CPU/DMC/GPU/NPU governors are locked when root/passwordless sudo is available.
- Keep the safety-first NPU mask: vision `NPU_CORE_0_1_2`, policy `NPU_CORE_0`.

Reason:

- Replay testing showed that median speed alone is misleading; p95/p99/max spikes matter more for driving.
- DDR/DMC scaling, scheduler migration, and Python GC are plausible avoidable sources of latency jitter.
- These changes are env-gated and preserve the known-good RKNN path while improving timing stability.

Validation:

- Local and Orange Pi `py_compile` / `bash -n` passed.
- Manual Orange Pi performance lock set DMC to `2112000000`, GPU/NPU to `1000000000`, and big cores to `2208000`.
- Headless replay log samples after the fix: model execution p50 `45.658`, p95 `49.909`, p99 `59.705`, max `60.996` ms.
- Live `/dev/video11` 1000-sample validation after the fix: p50 `45.164`, p95 `50.418`, p99 `50.778`, max `51.396` ms, over60/over70 `0`.

## 2026-07-03 - AI Folder Teaching Set Simplification

Decision:

- Add `AI/PORTING_GUIDE.md` as the minimal guide for teaching an AI how to port
  a sunnypilot/openpilot-derived repo to Orange Pi 5 / RK3588 with IMX415.
- Update `AI/README.md` so agents read a small active set first:
  `README.md`, `PORTING_GUIDE.md`, `current.md`, `pipeline.md`,
  `Omniscient/pipeline.md`, `status.md`, `memory.md`, `decisions.md`,
  and `questions.md`.
- Do not remove files yet. Mark raw/large/history files as references or
  future archive candidates.

Reason:

- The `AI/` folder has enough knowledge, but too many Markdown files compete as
  first-read sources.
- Future agents need a short, stable teaching path before they search large
  archives like `ramdom.md`, `repomix.md`, or generated Omniscient indexes.

Suggested later cleanup:

- Move `vscode_shutdown_checkpoint.md`, raw `ramdom.md`, duplicated old status
  sections, and one-off probe/control notes into an archive folder only after
  their durable facts are summarized.
- Keep `BRAIN.md`, `roadmap.md`, `rk3588.md`, `MX415_PIPELINE.md`,
  `Omniscient_Orange_Pi_5.md`, `sunnypilot.md`, and `commit.md` as references.

## 2026-07-03 - AI Markdown Alignment And Commit-State Refresh

Decision:

- Refresh `AI/commit.md` so the top "Latest Working State" reflects the
  2026-07-03 RKNN spike-hardening checkpoint, live `/dev/video11` p99 result,
  current env defaults, and backup patch.
- Add active-status banners to older reference docs instead of deleting or
  rewriting them wholesale.
- Make the simplified first-read path explicit in `AI/agent-workflow.md`.
- Mark static probe/control snapshots and the VS Code shutdown checkpoint as
  historical/reference material.

Reason:

- The user wants the `AI/` folder to teach future agents how to port another
  sunnypilot/openpilot-derived repo to Orange Pi 5/RK3588/IMX415 without being
  confused by older "single source of truth" wording or stale runner defaults.
- Keeping the old documents with clear status banners preserves useful history
  while making `AI/PORTING_GUIDE.md` the small entry point.

Validation:

- No files were removed.
- Large raw/archive docs such as `AI/repomix.md` and `AI/ramdom.md` were treated
  as targeted fallback material, not rewritten.

## 2026-07-03 - Fresh Orange Pi Install Runbook

Decision:

- Add `AI/ORANGE_PI_INSTALL.md` as the first dedicated install checklist for a
  new Orange Pi 5 / RK3588 / IMX415 board.
- Link it from `AI/README.md`, `AI/PORTING_GUIDE.md`, and
  `AI/agent-workflow.md` immediately after the porting guide.
- Keep RKNNLite2 as an explicit external aarch64 wheel dependency because this
  repo does not store the wheel.

Reason:

- Future agents need a practical board-install path, not only the porting story.
- A fresh board must prove OS packages, Python env, native build outputs,
  RKNNLite, model artifacts, camera `/dev/video11`, NPU timing, UI display, and
  performance locks in a known order.

Validation:

- The runbook uses current repo scripts and the latest validated timing target:
  live `/dev/video11` RKNN p99 about `51 ms` after spike hardening.

## 2026-07-04 - Orange Pi HDMI Autologin And No-Blank Policy

Decision:

- Keep `gdm3` as the display manager, but configure it for passwordless local
  autologin as user `d` on Xorg.
- Disable screen blanking at multiple layers: GNOME idle/lock/sleep settings,
  Xorg server/monitor DPMS timers, X11 `xset` session startup, and a systemd
  console keep-awake service.

Reason:

- The board is being used like an HDMI appliance/bench device, so startup should
  land on the display without a password prompt and the screen should remain on.
- Keeping GDM avoids replacing the desktop/login stack while still removing the
  greeter-password step.

Validation:

- Restarted `gdm3`; verified active local X11 session for `d` on seat0/tty2.
- Verified `hdmi-keepawake.service` is enabled/active.
- Verified `xset q` reports screensaver timeout `0`, no preferred blanking,
  DPMS standby/suspend/off `0`, and DPMS disabled.

## 2026-07-04 - Model Folder Cleanup And Final NPU Speed Check

Decision:

- Keep only the working Jul 4 RKNN artifacts in `selfdrive/modeld/models/`:
  - `driving_vision_rk3588.rknn` (61 MB)
  - `driving_policy_rk3588.rknn` (83 MB)
  - `driving_vision_metadata.pkl` (399 B)
  - `driving_policy_metadata.pkl` (553 B)
- Remove all old `.rknn`, `.onnx`, backup folders, and stale metadata from both
  local PC and Orange Pi board.

Reason:

- The local PC still had POPv2-style Jul 1 models (`img`/`big_img` inputs,
  3 policy inputs, output shapes 1576/1000) that mismatch the current modeld
  contract (`input_imgs`/`big_input_imgs`, 5 policy inputs, output 632/5884).
- Keeping stale artifacts risks accidental loading, `KeyError`, or wrong
  geometry. The Jul 4 files are the verified correct set.

Validation:

- Final local state confirmed: only the 4 Jul 4 files remain.
- Board already had the identical correct files.
- Ran 200-sample live `/dev/video11` RKNN speed test on Orange Pi:
  - vision RKNN: ~18-25 ms (mostly ~24-25 ms)
  - policy RKNN: ~8.7-9.1 ms
  - cpp_remap preprocess: ~3.47-3.49 ms
  - vision input pack: ~1.65 ms
  - output copies: ~0.011-0.015 ms
  - total model_execution: ~33-40 ms
- Test completed cleanly with no contract errors.

## 2026-07-04 - Restore Old Full RKNN Replay Model

Decision:

- Keep the older full-contract RKNN artifacts active on the Orange Pi for now:
  `driving_vision_rk3588.rknn` about `61 MB` and
  `driving_policy_rk3588.rknn` about `83 MB` from
  `selfdrive/modeld/models/backup_popv2_20260701/`.
- Preserve the newer fast POPv2-style active set in the board backup folder
  `selfdrive/modeld/models/backup_fast_popv2_20260704_200130/`.

Reason:

- The newer fast 16 MB policy model produced weak/near-zero replay lane/path
  output and made the UI look like "today" instead of the previous working
  backup.
- The older full policy model is slower, but restores meaningful lane/path
  geometry for replay/UI validation.

Validation:

- Controlled Orange Pi NPU replay collected 120 `modelV2` samples:
  `modelExecutionTimeMs p50=39.998 p95=41.958 p99=48.965 max=54.848`.
- Lane probability mean recovered to `[0.284, 0.561, 0.579, 0.100]`.
- Timing logs showed vision around `17.6-26.6 ms` and policy around
  `8.7-9.1 ms`.

## 2026-07-05 - AI Markdown Status Refresh

Decision:

- Update only the relevant living AI docs for the latest Pi access and model
  dtype facts instead of mechanically rewriting every `AI/*.md` file.

Reason:

- The `AI/` tree is already heavily edited and contains raw/archive files.
- The new durable facts belong in the active handoff/status files:
  `AI/README.md`, `AI/current.md`, `AI/status.md`, `AI/memory.md`, and
  `AI/questions.md`.

Current facts recorded:

- `orangepi.local` is network-reachable, but SSH auth as `d` currently fails
  from this host on both `orangepi.local` and `192.168.1.44`.
- The SSH auth failure does not prove a Pi, camera, IMX415, or `/dev/video11`
  failure.
- Active RKNN artifacts remain non-quantized FP16, not INT8.
- INT8/MMSE remains research-only until geometry parity is solved.

## 2026-07-05 - Pipeline Docs Missing-Status Patch

Decision:

- Add the 2026-07-05 SSH/auth and active model dtype snapshot to
  `AI/pipeline.md` and `AI/Omniscient/pipeline.md`.
- Change the short pipeline wording from "INT8 removed" to "INT8 not active
  and not road-valid."

Reason:

- The pipeline docs are the main handoff for future porting work.
- A failed SSH login should not be misread as a failed Pi, camera, IMX415,
  RKISP, or `/dev/video11` detection result.
- Old INT8 files/tools may still exist in backups or history; the important
  fact is that INT8 is not the active road-candidate path.

## 2026-07-05 - Make AI Folder A New-Repo Porting Playbook

Decision:

- Treat `AI/PORTING_GUIDE.md` as the authoritative protocol when asked to port a
  different sunnypilot/openpilot-derived repo to Orange Pi 5 / RK3588 / IMX415 /
  RKNN.
- Add a "New Repo Port Protocol" that tells future agents to inspect the target
  repo source first, then port only the necessary camera, VisionIPC, FP16 RKNN,
  preprocessing, performance, and validation pieces.

Reason:

- The user wants the AI folder to be enough context for making a new repo work
  on Orange Pi 5 RKNN without relying on chat history.
- A portable protocol is safer than telling agents to blindly copy this repo's
  current files into another codebase.
- The required validation gates remain replay geometry, lean live `/dev/video11`
  timing, and later full manager/UI/Panda/CAN plus real-road calibration.
