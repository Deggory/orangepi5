# AI Folder Ordered Project Brain

Status: ordered index for project memory
Repository: `sunnypilot-pc`
Main target: Orange Pi 5 / RK3588 / IMX415 / RKNN sunnypilot port
Last organized: 2026-07-05

This folder is the project brain. It contains curated notes, raw pasted data, repo maps, external-repo research, hardware references, and generated indexes.

Use this file first when entering the `AI/` folder.

If the user asks `/AI` or otherwise asks the AI folder to make a new
sunnypilot/openpilot-derived repo work on Orange Pi 5 RKNN, start with
`AI/PORTING_GUIDE.md`. That file is the authoritative new-repo port protocol:
read the target repo source, port only the needed IMX415 `/dev/video11`,
copy-first VisionIPC, FP16 RKNN modeld, cpp_remap, performance-lock, and
validation pieces, then prove replay geometry and lean live timing before full
runtime or road use.

---

# 0. Current Port Handoff

Read these first for the current Orange Pi 5 port:

1. `AI/PORTING_GUIDE.md` - minimal guide for making any sunnypilot repo run on Orange Pi 5 + IMX415.
2. `AI/ORANGE_PI_INSTALL.md` - fresh Orange Pi install steps and required dependency/artifact list.
3. `AI/current.md` - current active camera/model/UI pipeline.
4. `AI/pipeline.md` - current FP16 RKNN runtime and speed/spike notes.
5. `AI/Omniscient/pipeline.md` - full start-to-current story of the port.
6. `AI/status.md` - latest measured checkpoint.

Current safety-first RKNN defaults:

```text
RKNN_CPP_PACK=1
RKNN_VISION_CORE=NPU_CORE_0_1_2
RKNN_POLICY_CORE=NPU_CORE_0
RKNN_DISABLE_GC=1
RKNN_MODEL_TASKSET_CORES=4-7
RKNN_TIMING_LOG_EVERY=0
RKNN_STAGE_TIMING_LOG_EVERY=0
```

Latest validated timing checkpoint:

```text
live /dev/video11 RKNN after spike hardening:
p50 45.164 ms, p95 50.418 ms, p99 50.778 ms, max 51.396 ms, over60/over70 0
```

2026-07-05 quick status:

```text
Pi network: orangepi.local reachable by ping at 192.168.1.103
SSH: d@orangepi.local and d@192.168.1.44 answer but auth currently fails
Camera recheck: blocked by SSH auth, not proven failed
Active model dtype: FP16/non-quantized RKNN, not INT8
INT8: research only until geometry parity is solved
```

Next required validation:

```text
full manager/UI/Panda/CAN and real-road calibration/control validation
```

---

# 1. How To Read This Folder

Read in this order for normal project work:

1. `AI/README.md` - this ordered index.
2. `AI/PORTING_GUIDE.md` - smallest complete guide for a new Orange Pi 5 + IMX415 port.
3. `AI/ORANGE_PI_INSTALL.md` - install and dependency checklist for a new board.
4. `AI/current.md` - current active state.
5. `AI/pipeline.md` - current active FP16 RKNN path and validation.
6. `AI/Omniscient/pipeline.md` - full story and handoff.
7. `AI/status.md` - latest checkpoint.
8. `AI/memory.md` - durable facts and current conclusions.
9. `AI/decisions.md` - decisions made, why, and what changed.
10. `AI/questions.md` - what the user asked and where answers were stored.

Then use references as needed:

11. `AI/Omniscient_Orange_Pi_5.md` - hardware-only Orange Pi 5/RK3588 reference.
12. `AI/MX415_PIPELINE.md` - detailed IMX415/RK3588 camera pipeline trace.
13. `AI/sunnypilot.md` - repo working map and runtime architecture.
14. `AI/commit.md` - branch-history and checkpoint reference.
15. `AI/roadmap.md` - external repo research and older milestone scope.
16. `AI/BRAIN.md` - broad user-provided master reference.
17. `AI/rk3588.md` - RK3588 tools and conversion reference.
18. `AI/Omniscient/THE_OMNISCIENT.md` and `AI/Omniscient/architecture/` - generated architecture index.
19. `AI/ramdom.md`, `AI/repomix.md`, and `AI/Omniscient/current/repomix.md` - targeted fallback only.

Do not start with `AI/ramdom.md` or `AI/repomix.md` unless you are searching for a specific raw source.

The goal is to keep the active teaching set small:

```text
README.md
PORTING_GUIDE.md
ORANGE_PI_INSTALL.md
current.md
pipeline.md
Omniscient/pipeline.md
status.md
memory.md
decisions.md
questions.md
```

Everything else is supporting evidence, history, or archive material.

## 1.1 Simplification Suggestions

Do not remove these yet. Suggested future cleanup after the current port is
stable:

```text
Possible archive later:
  AI/vscode_shutdown_checkpoint.md
  AI/ramdom.md
  old one-off probe/control files after their facts are summarized
  duplicated old status sections

Keep as references:
  AI/BRAIN.md
  AI/roadmap.md
  AI/rk3588.md
  AI/MX415_PIPELINE.md
  AI/Omniscient_Orange_Pi_5.md
  AI/sunnypilot.md
  AI/commit.md

Keep as targeted search archives:
  AI/repomix.md
  AI/Omniscient/current/repomix.md
  AI/backups/
```

Reason:

```text
Future agents should learn from the small active set first, then search large
history only when a specific detail is missing.
```

---

# 2. Data Maturity Levels

The folder has three kinds of data.

## 2.1 Curated Data

These are the safest documents to read first:

- `AI/README.md`
- `AI/PORTING_GUIDE.md`
- `AI/current.md`
- `AI/pipeline.md`
- `AI/Omniscient/pipeline.md`
- `AI/status.md`
- `AI/memory.md`
- `AI/questions.md`
- `AI/decisions.md`
- `AI/commit.md`
- `AI/sunnypilot.md`

Curated means the data has been organized and labeled. It still may need source verification before code changes.

## 2.2 Raw Data

These files contain pasted or copied material that may include useful facts, duplicates, contradictions, outdated paths, or claims not yet verified:

- `AI/ramdom.md`
- sections copied from external GitHub folders
- pasted step-by-step guides
- pasted BRAIN variants
- pasted performance claims

Treat raw data as evidence to inspect, not as automatic truth.

## 2.3 Generated / Archive Data

These are useful for search and recovery, but usually too large or too mechanical to read directly:

- `AI/repomix.md`
- `AI/understand-anything/*.json`
- `AI/Omniscient/generated/`

Use targeted search with exact paths, symbols, service names, params, or section names.

---

# 3. Main Project Goal

The main project goal is:

```text
Make this sunnypilot-pc checkout run on Orange Pi 5 / RK3588
with one Sony IMX415 road camera
and split RKNN driving models on the RK3588 NPU.
```

First target scope:

- Orange Pi 5 / RK3588 or RK3588S.
- Single IMX415 road camera.
- Required road-camera node: `/dev/video11`.
- Imported hardware/device-tree reference: root `imx415/`.
- One road camera stream only.
- `driving_vision.rknn`.
- `driving_policy.rknn`.
- RKNNLite or C++ RKNN runtime on the RK3588 NPU.
- Existing sunnypilot parser/message/planner/control flow where possible.

Current RKNN status as of 2026-06-28:

```text
RKNN modeld is env-gated by OPENPILOT_MODELD_BACKEND=rknn.
The default RKNN preprocess backend is now cpp_remap.
cpp_remap measured 29.255 ms average for preprocess + vision + policy on Orange Pi 5.
OpenCL remains an explicit fallback via RKNN_PREPROCESS_BACKEND=opencl.
```

Out of first scope:

- wide road camera
- driver camera
- stereo camera
- side cameras
- multi-camera fusion
- BrownPanda framework work
- YOLO/segmentation/depth/hazard/license plate models
- planner/control hacks to hide bad model or camera output

---

# 4. Topic-To-File Map

## 4.1 Overall Orange Pi 5 Roadmap

Read:

- `AI/roadmap.md`
- `AI/memory.md` section `Orange Pi 5 RKNN Roadmap`
- `AI/BRAIN.md`

Purpose:

- external repo research
- implementation direction
- milestone scope
- what to borrow and what not to copy

## 4.2 Orange Pi 5 Hardware

Read:

- `AI/Omniscient_Orange_Pi_5.md`
- especially sections `32`, `33`, and `48`
- `AI/memory.md` sections `RK3588 Sysfs Thermal And Frequency Targets` and `Orange Pi 5 Guide Audit`

Purpose:

- CPU topology
- NPU/DMC frequency
- sysfs paths
- thermal/fan policy
- IMX415/RKISP/V4L2 hardware facts
- DMA/CMA/IOMMU checks
- hardware health report

## 4.3 IMX415 Camera Path

Read:

- `AI/MX415_PIPELINE.md`
- root `imx415/README_IMPORT.md`
- root `imx415/readme.md`
- `AI/Omniscient_Orange_Pi_5.md` section `48`
- `AI/roadmap.md` camera and repo 3 sections
- `AI/commit.md` sections `5`, `7.2`, and `9`

Purpose:

- IMX415 target assumptions
- required `/dev/video11` road-camera path
- imported `imx415/` device-tree and bring-up reference
- V4L2 format/FPS validation
- NV12 versus NV12M
- copy-first path
- DMA-BUF later path
- camera geometry risks

## 4.4 RKNN / NPU Model Work

Read:

- `AI/roadmap.md`
- `AI/BRAIN.md`
- `AI/ramdom.md` only for raw examples and pasted snippets
- `AI/Omniscient_Orange_Pi_5.md` sections about NPU and frequency

Purpose:

- split vision/policy model idea
- RKNN validation
- NPU core resource policy
- ONNX/RKNN parity gates
- C++ runner as later production hardening

Current safety-first default:

- Current safety-first replay-tested RKNN core default is `RKNN_VISION_CORE=NPU_CORE_0_1_2` and `RKNN_POLICY_CORE=NPU_CORE_0`.
- This replaced the older core0/core0 default after longer replay spike tests favored all-core vision/core0 policy for tail behavior.
- Keep core-mask env overrides for future dmonitoring/concurrent RKNN tests.

## 4.5 Current Repo Architecture

Read:

- `AI/sunnypilot.md`
- `AI/Omniscient/THE_OMNISCIENT.md`
- `AI/understand-anything/knowledge-graph.json` when graph context is useful
- targeted current source code after notes

Purpose:

- process map
- manager startup
- camera/modeld paths
- messaging
- UI
- controls
- build structure

## 4.6 Branch History

Read:

- `AI/commit.md`
- `AI/memory.md` section `RK3588 Commit Analysis`

Purpose:

- what `master-rk3588` already changed
- why it is a Linux/Orange Pi bring-up branch
- what limitations remain

## 4.7 Raw References

Read only when needed:

- `AI/ramdom.md`

Contents include:

- raw BRAIN/SECONDBRAIN data
- pending `RK3588_PORT_PLAN.md`
- copied `Deggory/prouduct-test/rk3588` folder contents
- under-30ms RK3588S RKNN guide
- raw checklists/templates/examples/references

Use these to recover details, but verify before implementation.

## 4.8 Full Repo Archive

Read only by targeted search:

- `AI/repomix.md`

Use it for:

- finding old path/symbol snippets
- recovering code context from a snapshot
- comparing generated archive text with current source

Do not read the whole file.

---

# 5. External Repo Research Order

The external repo ideas must stay separate until a deliberate implementation choice is made.

Read in this order:

1. `cwal1220/openpilot_rk3588`, branch `codex/rk3588-orangepi5-port`
   Best practical Orange Pi 5 bring-up reference.

2. `kommuai/bukapilot`, branch `18-6-26`
   Best production RKNN validation and hardening reference.

3. `Deggory/enhancedopenpilot`, branch `dev/main`
   Useful split vision/policy RKNN and IMX415/RK3588 ideas.

4. `Deggory/openpilot-EXO-`, branch `EOP10`
   Useful later architecture ideas such as inference service, manifests, NPU allocation, and V4L2 discovery.

5. `Deggory/prouduct-test`, branch `main`, folder `rk3588/` only
   Raw reference folder copied into `AI/ramdom.md`.

Recommended combined judgment:

```text
Use repo 3 style for first Orange Pi 5 bring-up.
Use repo 4 validation discipline before trusting RKNN.
Borrow repo 1 and repo 2 ideas selectively.
Do not mix multi-camera or extra-model assumptions into first target.
```

---

# 6. Implementation Safety Rules

Before code changes:

1. Read the relevant curated notes.
2. Identify the exact current source files.
3. Verify source behavior, especially for safety-critical paths.
4. Keep producer-side changes separate from planner/control behavior.
5. Prefer env-gated or param-gated RK3588 changes first.
6. Keep ONNX/Tinygrad fallback until RKNN is validated.
7. Validate camera frames before blaming model code.
8. Validate NPU/DMC/thermal/frequency before blaming model code.
9. Record durable facts in `AI/memory.md`.
10. Record decisions in `AI/decisions.md`.
11. Record user questions in `AI/questions.md`.

Do not change these only to make RKNN output fit:

- `modelV2` schema
- planner math
- `controlsd`
- Panda safety behavior
- calibration semantics
- `loadyuv.cl`
- `transform.cl`
- `DrivingModelFrame.prepare()` semantics

---

# 7. Hardware Validation Order

For Orange Pi 5 hardware work, validate in this order:

1. Power supply is stable.
2. Cooling/fan is installed.
3. CPU governor and frequency are visible.
4. NPU devfreq path and `/dev/rknpu*` exist.
5. DMC/DDR devfreq path exists.
6. Thermal zones are identified by `type`.
7. Fan PWM path is discovered dynamically.
8. IMX415 appears in `media-ctl -p`.
9. Road camera node is selected and stable.
10. V4L2 format/FPS is verified.
11. NV12/NV12M layout and stride are verified.
12. Camera frame timestamps increase correctly.
13. DMA/CMA/IOMMU logs are clean.
14. IRQ counts for ISP/RGA/NPU/MIPI/CSI move smoothly under load.
15. Only then run model pipeline validation.

---

# 8. Current File Roles

| File | Role | Read Priority |
|---|---|---|
| `AI/README.md` | ordered index for this folder | first |
| `AI/memory.md` | durable facts | first |
| `AI/questions.md` | question log and answer pointers | first |
| `AI/decisions.md` | decisions and reasons | first |
| `AI/roadmap.md` | Orange Pi 5 RKNN roadmap | high |
| `AI/Omniscient_Orange_Pi_5.md` | Orange Pi 5 hardware reference | high |
| `AI/BRAIN.md` | RK3588/OpenPilot master reference from user data | high |
| `AI/commit.md` | ordered branch commit reference | high |
| `AI/sunnypilot.md` | current repo working map | high |
| `AI/MX415_PIPELINE.md` | IMX415/RK3588 camera pipeline notes | high |
| `AI/agent-workflow.md` | agent behavior guide | medium |
| `AI/ramdom.md` | raw pasted/copied reference data | targeted only |
| `AI/repomix.md` | giant repo archive | targeted only |
| `AI/Omniscient/` | generated repo knowledge system | high for code understanding |
| `AI/understand-anything/` | graph/context data | targeted |

---

# 9. What To Improve Next

Useful next organization passes:

1. Split `AI/ramdom.md` into smaller raw files by source:
   - `AI/raw/brain_variants.md`
   - `AI/raw/prouduct_test_rk3588.md`
   - `AI/raw/under_30ms_guide.md`
   - `AI/raw/port_plan.md`

2. Add a validation checklist:
   - `AI/validation_plan.md`

3. Add a hardware health script design:
   - `AI/rk3588_health_check.md`

4. Add an implementation milestone checklist:
   - `AI/milestones.md`

Do this only if the user wants the folder physically split. For now, this README gives an ordered reading path without moving existing data.
