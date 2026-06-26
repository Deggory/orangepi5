# AGENTS.md

Guidance for AI coding agents working in this repository.

## Memory-First Rule

Before answering any `/understand-chat` style repository question, check the local memory and knowledge folders first:

1. `AI/memory.md` for permanent learned notes.
2. `AI/questions.md` for prior questions and where the answer was stored.
3. `AI/decisions.md` for past fixes, commits, and why they were made.
4. `AI/commit.md` for branch/commit reference notes.
5. `AI/Omniscient/THE_OMNISCIENT.md` for the Omniscient index.
6. Relevant `AI/Omniscient/architecture/`, `AI/Omniscient/current/`, `AI/Omniscient/files/`, or `AI/Omniscient/generated/` files before falling back to broad source search.

Only search the full source tree after checking these local notes, unless the user asks for fresh verification or the local notes are missing/outdated.

## `/AI` Context Command

When the user starts a request with `/AI` or `/Ai`, treat it as an explicit request to answer from the full `AI/` knowledge folder first.

For `/AI` questions:

1. Read/check `AI/memory.md`, `AI/questions.md`, `AI/decisions.md`, and `AI/commit.md`.
2. List and consider every top-level `AI/*.md` file. Check any whose filename or content may relate to the question, including future files added later.
3. Check `AI/Omniscient/THE_OMNISCIENT.md` and the relevant Omniscient files for architecture, generated indexes, subsystem maps, history, validation, and known unknowns.
4. Check `AI/understand-anything/knowledge-graph.json` when graph-style semantic context is useful.
5. Use large aggregate files such as `AI/repomix.md` only as targeted fallback evidence: first use memory, Omniscient indexes, Understand Anything, filenames, symbols, or `rg` to identify specific paths/sections, then read only those matches/snippets.
6. Use source code only to verify exact behavior, fill gaps, or handle safety-critical claims.

The final answer should be based primarily on the gathered `AI/` folder context and should say when source verification was needed.

## Required Memory Updates

After answering any repository-understanding question, update the AI memory files:

- Add durable facts to `AI/memory.md`.
- Add the user question and a short answer pointer to `AI/questions.md`.
- Add implementation choices, commits, or reasoning outcomes to `AI/decisions.md` when a decision was made.

Keep updates short, factual, and easy to scan. Do not paste huge command outputs.

## Agent Workflow Discipline

Use `AI/agent-workflow.md` as the project-local guide for AI-agent behavior. In short:

- Keep `AI/` as the committed project memory; external memory tools may be used outside the repo.
- Prefer the smallest correct change that reuses existing code and patterns.
- Do not vendor broad third-party agent frameworks into sunnypilot.
- Do not trade away safety, validation, calibration, driver monitoring, Panda/control checks, or logging to reduce code size.
- Record durable facts, questions, decisions, and validation gaps in the appropriate `AI/` files.
- For new Python, C, C++, Java, or similar source files, add a short purpose header/module docstring and comments for non-obvious hardware, buffer, safety, or pipeline logic.

## Current Camera Target

- The intended Orange Pi 5 road camera is Sony IMX415 on `/dev/video11`.
- The root `imx415/` folder is the imported hardware/device-tree reference for this target.
- Treat `/dev/video11` as the kernel-attached IMX415/RKISP V4L2 node, not as a generic USB webcam placeholder.
- Treat `USE_WEBCAM=1 ROAD_CAM=11` as the current camera bring-up baseline; use `NO_DM=1` when running only the road camera.
- Do not substitute a generic webcam, another video node, or dynamic discovery as the default unless the user explicitly changes the hardware plan.

## Source Priority

When sources disagree, use this order:

1. Current source code.
2. `AI/` memory files for prior conclusions.
3. `AI/Omniscient/` architecture and generated indexes.
4. `AI/understand-anything/knowledge-graph.json`.
5. External web sources.

For safety-critical behavior, verify against current source code before giving operational advice.
