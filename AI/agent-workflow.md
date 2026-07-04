# AI Agent Workflow

Project-local guidance for using AI agents on this Orange Pi 5 / RK3588 sunnypilot work.

## Purpose

The user expects to use AI agents for most coding work. This repo therefore needs a simple workflow that helps agents remember context, avoid overbuilding, and make reviewable changes.

## Memory Layer

- Keep `AI/` as the repository truth that can be committed and reviewed.
- For Orange Pi 5 / RK3588 porting, read `AI/PORTING_GUIDE.md` first, then
  `AI/ORANGE_PI_INSTALL.md`, `AI/current.md`, `AI/pipeline.md`,
  `AI/Omniscient/pipeline.md`, `AI/status.md`, latest `AI/decisions.md`,
  and latest `AI/memory.md`.
- Use `AI/memory.md` for durable facts.
- Use `AI/questions.md` for questions already asked.
- Use `AI/decisions.md` for fixes, commits, and why choices were made.
- Use `AI/commit.md` for branch review and commit notes.
- Treat `AI/BRAIN.md`, `AI/roadmap.md`, `AI/rk3588.md`,
  `AI/MX415_PIPELINE.md`, `AI/Omniscient_Orange_Pi_5.md`, `AI/sunnypilot.md`,
  and `AI/commit.md` as references after the active teaching set, not as
  competing first-read plans.
- Treat `AI/repomix.md`, `AI/ramdom.md`, generated Omniscient indexes, and
  backups as targeted fallback/archive material.
- External memory tools such as Memanto can be useful outside this repo, but do not vendor them into sunnypilot source.
- If an external memory tool is used, sync only intentional project facts back into `AI/`.

## Small-Change Rule

Use a ponytail-style discipline for code changes:

1. Check whether the change truly needs to exist.
2. Reuse existing repo code and patterns first.
3. Prefer standard library or existing dependencies before adding anything new.
4. Make the smallest correct change that solves the stated problem.
5. Do not cut safety, validation, logging, calibration, driver monitoring, or Panda/control checks.
6. Keep Orange Pi 5 / RK3588-specific behavior behind explicit gates or documented assumptions.

## Agent Skills To Emulate

Use skills-style workflows as habits, not as vendored dependencies:

- Debugging: reproduce or inspect the exact failing path before editing.
- Testing: run the narrowest useful validation first, then broaden when the touched subsystem is safety-critical.
- Review: look for behavior regressions, missing validation, and unsafe assumptions.
- Documentation: record durable repo knowledge in `AI/` after answers or decisions.
- Handoff: leave commit notes and known validation gaps clear enough for the next agent session.

## New File Comment Rule

When creating a new Python, C, C++, Java, or similar source file:

- Add a short file header or module docstring that says what the file is for.
- Explain the runtime role: where the file sits in the pipeline and who calls it.
- Document important environment variables, command-line arguments, or external hardware assumptions.
- Add comments before non-obvious blocks, hardware/ioctl/buffer-layout code, safety-sensitive logic, and project-specific decisions.
- Do not comment every obvious line. Prefer useful explanations of intent, data shape, and failure modes over comments like `set x to 1`.
- For bring-up code, include what output/logs mean and what a human should verify on the Orange Pi.

## Roadmap Planning

Use a task-master-style workflow when the project grows beyond one focused fix.

Good roadmap areas for Orange Pi 5 / RK3588:

- Camera bring-up and frame timing.
- Model runner selection, Tinygrad/OpenCL behavior, and future RKNN/NPU work.
- RK3588 performance, thermals, dropped frames, and latency.
- UI resolution/input behavior.
- Camera calibration and localization validation.
- Panda/CAN wiring, safety checks, and control validation.
- Bench tests, replay tests, and closed-course validation notes.

Planning rules:

- Keep task plans in `AI/` as markdown notes unless the user asks to install an external planner.
- Split large goals into small tasks with owner files, validation steps, and risk notes.
- Mark hardware assumptions as unvalidated until tested on the Orange Pi 5.
- Do not let a planning tool auto-edit safety-critical code without a focused review step.

## Recommended Use

- Good: use external tools globally for agent memory, planning, or coding behavior.
- Good: add concise project-specific notes to `AI/`.
- Bad: copy large third-party agent frameworks into this driving repo.
- Bad: let an AI agent make broad rewrites without a precise repo-local reason.
## 2026-06-28 RKNN Memory Note

When answering future RK3588/modeld questions, remember the current validated
default:

```text
OPENPILOT_MODELD_BACKEND=rknn
RKNN_PREPROCESS_BACKEND=cpp_remap
```

`cpp_remap` measured `29.255 ms` average for preprocess + vision + policy on
Orange Pi 5 and is now the default RKNN preprocess path. Do not recommend more
preprocess micro-optimization before replay/road overlay correctness and
end-to-end latency validation.
