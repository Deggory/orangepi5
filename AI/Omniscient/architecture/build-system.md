# Build System

- VERIFIED: SCons is the build system entrypoint (`SConstruct:1`).
- VERIFIED: architecture selection supports `larch64`, `aarch64`, `x86_64`, and `Darwin` (`SConstruct:79`, `SConstruct:90`).
- VERIFIED: `--stock-ui` disables the default `SUNNYPILOT` compiler define; without it the build adds `-DSUNNYPILOT` (`SConstruct:73`, `SConstruct:177`).
- VERIFIED: build environment uses clang/clang++, Cython, compilation database and rednose SCons tools (`SConstruct:185`, `SConstruct:215`, `SConstruct:233`).
- VERIFIED: SConscript files parsed: {len(scons)}. See `AI/Omniscient/generated/symbol-index.json`.


## Confidence

All bullets labelled VERIFIED are direct source citations from commit `3ad69b20b2c38172ea24c8388354ee95eca8412a`. INFERRED bullets are cross-process relationships derived from matching services/params/VisionIPC names; runtime timing and hardware availability remain UNKNOWN unless separately validated on target hardware.
