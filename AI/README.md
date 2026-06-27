# AI Folder Ordered Project Brain

Status: ordered index for project memory  
Repository: `sunnypilot-pc`  
Main target: Orange Pi 5 / RK3588 / IMX415 / RKNN sunnypilot port  
Last organized: 2026-06-25

This folder is the project brain. It contains curated notes, raw pasted data, repo maps, external-repo research, hardware references, and generated indexes.

Use this file first when entering the `AI/` folder.

---

# 1. How To Read This Folder

Read in this order for normal project work:

1. `AI/README.md` - this ordered index.
2. `AI/memory.md` - durable facts and current conclusions.
3. `AI/questions.md` - what the user asked and where the answer was stored.
4. `AI/decisions.md` - decisions made, why, and what changed.
5. `AI/roadmap.md` - Orange Pi 5 RKNN port roadmap and external repo research.
6. `AI/Omniscient_Orange_Pi_5.md` - hardware-only Orange Pi 5/RK3588 reference.
7. `AI/BRAIN.md` - RK3588/OpenPilot master reference from user-provided BRAIN data.
8. `AI/commit.md` - ordered `master-rk3588` branch-history reference.
9. `AI/sunnypilot.md` - repo working map and runtime architecture.
10. `AI/MX415_PIPELINE.md` - IMX415/RK3588 camera pipeline notes.
11. `AI/agent-workflow.md` - local AI-agent workflow rules.
12. `AI/Omniscient/THE_OMNISCIENT.md` - generated repository knowledge index.
13. `AI/understand-anything/knowledge-graph.json` - graph-style codebase context.
14. `AI/ramdom.md` - raw, unordered pasted/reference data.
15. `AI/repomix.md` - huge full-repo archive, targeted fallback only.

Do not start with `AI/ramdom.md` or `AI/repomix.md` unless you are searching for a specific raw source.

---

# 2. Data Maturity Levels

The folder has three kinds of data.

## 2.1 Curated Data

These are the safest documents to read first:

- `AI/README.md`
- `AI/memory.md`
- `AI/questions.md`
- `AI/decisions.md`
- `AI/roadmap.md`
- `AI/commit.md`
- `AI/sunnypilot.md`
- `AI/Omniscient_Orange_Pi_5.md`
- `AI/BRAIN.md`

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

Current measured default:

- For the first env-gated RKNN modeld implementation, use `RKNN_VISION_CORE=NPU_CORE_0` and `RKNN_POLICY_CORE=NPU_CORE_0`.
- This beats `vision=NPU_CORE_0, policy=NPU_CORE_1` in the current sequential random-input probe because policy waits for vision hidden state.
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
