# IMX415 Import Notes

Imported from:

- Repository: `https://github.com/MM-X/RKPilot`
- Path: `imx415/`
- Branch: `main`
- Commit: `a209fa694400cccb134be31040d1beafe14199df`

This folder is kept as a hardware bring-up reference for Orange Pi 5 / RK3588S IMX415 camera work. It contains prebuilt DTB/DTBO files, original DTS snippets/diff material, images, and a simple OpenCV preview demo.

Use caution before installing the prebuilt DTB/DTBO files on a device:

- They are tied to a specific Orange Pi 5 Rockchip kernel/device-tree layout.
- The upstream readme replaces `rk3588s-orangepi-5.dtb` and enables one IMX415 overlay.
- Current sunnypilot camera bring-up uses the required `USE_WEBCAM=1 ROAD_CAM=11` IMX415 path. `/dev/video11` is treated as the kernel-attached IMX415/RKISP V4L2 node. Native RKISP/V4L2 userspace work may be added later to optimize capture/buffer handling, but it should preserve the same `/dev/video11` IMX415 road-camera target unless the hardware plan is explicitly changed.

For the current repo camera path, see `AI/MX415_PIPELINE.md`.
