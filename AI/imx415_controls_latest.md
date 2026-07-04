# IMX415 V4L2 Control Discovery - 2026-06-26

> **2026-07-03 status:** This is a static control-discovery snapshot. Keep it
> as evidence for what `/dev/video11` exposed during bring-up, but use
> `AI/PORTING_GUIDE.md`, `AI/current.md`, `AI/pipeline.md`, and
> `AI/Omniscient/pipeline.md` for the active runtime path.

Target:

```text
Orange Pi 5
IMX415 road camera
/dev/video11
```

Commands run on `d@orangepi.local`:

```bash
v4l2-ctl -d /dev/video11 --list-ctrls
v4l2-ctl -d /dev/video11 --list-ctrls-menus
v4l2-ctl -d /dev/video11 --all
v4l2-ctl --list-devices
media-ctl -d /dev/media1 -p
for n in /dev/v4l-subdev*; do v4l2-ctl -d "$n" --list-ctrls-menus; done
v4l2-ctl -d /dev/v4l-subdev2 --all
v4l2-ctl -d /dev/video19 --list-ctrls-menus
v4l2-ctl -d /dev/video14 --list-ctrls-menus
v4l2-ctl -d /dev/video12 --list-ctrls-menus
```

## `/dev/video11` Controls

`/dev/video11` is `rkisp_mainpath`.

It exposes only:

```text
Image Processing Controls

pixel_rate 0x009f0902 (int64)
  min=0 max=1000000000 step=1
  default=1000000000
  value=356800000
  flags=read-only, volatile
```

Conclusion:

```text
/dev/video11 does not expose writable AWB, noise reduction, sharpness,
exposure, or analogue gain controls through simple v4l2-ctl controls.
```

## `/dev/video11` Format State

```text
Driver name: rkisp_v6
Card type: rkisp_mainpath
Bus info: platform:rkisp0-vir1

Format Video Capture Multiplanar:
  Width/Height: 1280/720
  Pixel Format: NV12
  Number of planes: 1
  Quantization: Full Range
  Plane 0:
    Bytes per Line: 1280
    Size Image: 1382400
```

This matches the already validated current path:

```text
1280 * 720 * 3 / 2 = 1382400 bytes
```

## Device Nodes

Relevant nodes:

```text
rkisp_mainpath:
  /dev/video11
  /dev/media1

rkisp-input-params:
  /dev/video19

rkisp_iqtool:
  /dev/video14

rkisp_selfpath:
  /dev/video12
```

`/dev/video12`, `/dev/video14`, and `/dev/video19` also exposed only read-only volatile `pixel_rate` through simple `v4l2-ctl --list-ctrls-menus`.

## Sensor Subdevice Controls

Writable camera controls were found on:

```text
/dev/v4l-subdev2
```

Controls:

```text
User Controls

exposure 0x00980911 (int)
  min=4 max=2242 step=1 default=2242 value=2025

horizontal_flip 0x00980914 (bool)
  default=0 value=0

vertical_flip 0x00980915 (bool)
  default=0 value=0

Image Source Controls

vertical_blanking 0x009e0901 (int)
  min=58 max=30575 step=1 default=58 value=58

horizontal_blanking 0x009e0902 (int)
  min=4936 max=4936 step=1 default=4936 value=4936 flags=read-only

analogue_gain 0x009e0903 (int)
  min=0 max=240 step=1 default=0 value=75

Image Processing Controls

link_frequency 0x009f0901 (intmenu)
  min=0 max=4 default=0 value=1
  0: 297000000
  1: 446000000
  2: 743000000
  3: 891000000
  4: 1188000000

pixel_rate 0x009f0902 (int64)
  min=0 max=950400000 step=1 default=356800000 value=356800000 flags=read-only
```

## Profile Implication

The earlier example controls:

```text
white_balance_auto_preset
noise_reduction_mode
sharpness
```

are not exposed by the current `/dev/video11` or checked RKISP nodes through simple V4L2 controls.

Safe simple profiles can control only:

```text
exposure
analogue_gain
vertical_blanking
horizontal_flip
vertical_flip
```

Recommended profile helper behavior:

```text
1. Default to read-only discovery mode.
2. Target `/dev/v4l-subdev2` for sensor controls.
3. Apply only controls that are present and writable.
4. Print skipped controls.
5. Keep `/dev/video11` capture architecture unchanged.
6. Treat AWB, noise reduction, and sharpness as future Rockchip ISP/IQ tuning work,
   not simple `/dev/video11 --set-ctrl` work on this kernel.
```
## 2026-06-28 Model Path Context

The IMX415 `/dev/video11` camera path now feeds the default RKNN modeld
preprocess backend:

```text
RKNN_PREPROCESS_BACKEND=cpp_remap
```

This is a model/camera-preprocess change only. It does not alter control safety,
Panda CAN, or actuator commands. The downstream control path still depends on
normal `modelV2`, planner, controlsd, card, sendcan, and Panda validation.
