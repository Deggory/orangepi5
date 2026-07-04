# IMX415 V4L2 Probe Result

> **2026-07-03 status:** This is a static probe snapshot from initial IMX415
> bring-up. The active camera path is now documented in `AI/PORTING_GUIDE.md`,
> `AI/current.md`, `AI/pipeline.md`, and `AI/Omniscient/pipeline.md`.
> `/dev/video11` native 1280x720 one-plane NV12 remains the required baseline.

- Time: `2026-06-26`
- Device: `/dev/video11`
- Source: user pasted Orange Pi terminal output

## Detected Formats

- `UYVY`
- `NV16`
- `NV61`
- `NV21`
- `NV12`
- `NM21`
- `NM12`

## Current Format

```text
Type: Video Capture Multiplanar
Width/Height: 3840/2160
Pixel Format: NV12
Number of planes: 1
Bytes per Line: 3840
Size Image: 12441600
Quantization: Full Range
```

`VIDIOC_G_PARM` failed with `Inappropriate ioctl for device`, so FPS must be validated through actual capture timestamps or media-subdev frame interval, not this ioctl.

## Media Graph Summary

The media graph confirms the required IMX415 kernel/media path:

```text
m00_b_imx415 7-001a
-> rockchip-csi2-dphy0
-> rockchip-mipi-csi2
-> rkcif-mipi-lvds2 video nodes
```

The sensor and D-PHY report:

```text
SGBRG10_1X10/3864x2192@10000/300000
crop.bounds:(12,16)/3840x2160
```

The reported `/dev/video11` node is `rkcif_tools_id2`, linked from `rockchip-mipi-csi2` pad 11.

## Recommendation

`CameraV4L2NV12 copy-first`

## Next Steps

- Use native V4L2 NV12 on `/dev/video11` before attempting DMA-BUF.
- Request `1280x720` and `NV12`; verify the driver accepts the requested size instead of silently returning `3840x2160`.
- Verify every frame is tight NV12: `width * height * 3 / 2`.
- Log actual capture timing because `VIDIOC_G_PARM` did not report FPS.
- Check UI colors, `roadCameraState`, model frame age, `modelV2`, and dropped/stale frames before optimizing with DMA-BUF/RGA/EGLImage.
## 2026-06-28 Probe Context

The `/dev/video11` IMX415 probe/copy-first camera path is now fast enough to feed
the RKNN default preprocess path:

```text
CameraV4L2NV12 -> VisionIPC -> RKNN_PREPROCESS_BACKEND=cpp_remap
```

Measured model-side timing on Orange Pi 5:

```text
cpp_remap preprocess avg:       3.325 ms
preprocess + vision + policy:  29.255 ms avg
```

DMA-BUF export remains a guarded future path; active model runtime is still
copy-first VisionIPC.
