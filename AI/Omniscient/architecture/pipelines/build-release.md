# Build And Release Pipeline

## Build Entry

1. VERIFIED: SCons is the build entrypoint and treats warnings as exceptions (`SConstruct:1`, `SConstruct:10`).
2. VERIFIED: options include ASAN, UBSAN, coverage, clazy, compilation database, external SConscript, PC thneed, mutation, minimal/extras, and stock UI (`SConstruct:22`, `SConstruct:26`, `SConstruct:34`, `SConstruct:38`, `SConstruct:42`, `SConstruct:52`, `SConstruct:58`, `SConstruct:63`, `SConstruct:67`, `SConstruct:73`).
3. VERIFIED: architecture is derived from `uname -m`, Darwin, and `/TICI`; allowed values are `larch64`, `aarch64`, `x86_64`, and `Darwin` (`SConstruct:79`, `SConstruct:84`, `SConstruct:88`, `SConstruct:90`).

## Compiler And Platform Environment

1. VERIFIED: larch64 adds OpenCL include paths, Qualcomm/vendor/system libs, SNPE/libyuv paths, and `-DQCOM2` flags (`SConstruct:104`, `SConstruct:115`, `SConstruct:120`).
2. VERIFIED: x86_64 adds SNPE library path/rpath (`SConstruct:155`, `SConstruct:157`, `SConstruct:159`).
3. VERIFIED: default compiler environment uses clang/clang++, C++17, Cython, compilation database and rednose SCons tools (`SConstruct:185`, `SConstruct:215`, `SConstruct:222`, `SConstruct:230`, `SConstruct:233`).
4. VERIFIED: unless `--stock-ui` is used, build adds `-DSUNNYPILOT` (`SConstruct:177`, `SConstruct:178`).

## Cython And Qt

1. VERIFIED: Cython clone adds Python and NumPy includes, relaxes some warnings, removes `-Werror`, and exports `envCython` (`SConstruct:261`, `SConstruct:263`, `SConstruct:264`, `SConstruct:266`, `SConstruct:274`, `SConstruct:275`).
2. VERIFIED: Qt clone configures Qt Widgets/Gui/Core/Network/Concurrent/DBus/Xml modules, platform-specific headers/libs, Qt SCons tool, Qt flags, and UI library path (`SConstruct:277`, `SConstruct:279`, `SConstruct:291`, `SConstruct:305`, `SConstruct:313`, `SConstruct:319`, `SConstruct:320`, `SConstruct:329`).

## Build Ordering

1. VERIFIED: common is built first, then msgq/opendbc/cereal messaging stack, then panda, rednose, system services, camerad only on `larch64`, third_party, selfdrive, sunnypilot, and optional tools/cabana extras (`SConstruct:345`, `SConstruct:354`, `SConstruct:358`, `SConstruct:361`, `SConstruct:368`, `SConstruct:371`, `SConstruct:374`, `SConstruct:386`, `SConstruct:389`, `SConstruct:392`, `SConstruct:394`, `SConstruct:396`).
2. VERIFIED: external SConscript can be appended through the `--external-sconscript` option (`SConstruct:401`, `SConstruct:403`).

## Release/Runtime Unknowns

- UNKNOWN: This phase did not run SCons, packaging, CI, or release scripts.
- UNKNOWN: Build success on RK3588/PC/TICI depends on installed toolchains, submodule state, LFS/model artifacts, and platform libraries.

