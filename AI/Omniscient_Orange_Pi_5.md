# Omniscient Orange Pi 5 Hardware and Capability Guide

> **Purpose:** A structured Orange Pi 5 / RK3588S reference for sunnypilot bring-up, hardware capability checks, and performance validation.
>
> **Scope:** Orange Pi 5 based on the Rockchip RK3588S system-on-chip, with project notes focused on a single IMX415 road-camera sunnypilot target.
>
> **Status:** Organized project reference. Hardware claims and sysfs paths must still be verified on the actual target board before implementation or driving use.
>
> **2026-07-03 active-status note:** This is the hardware/capability reference,
> not the current execution plan. Read `AI/PORTING_GUIDE.md`,
> `AI/current.md`, `AI/pipeline.md`, and `AI/Omniscient/pipeline.md` first for
> the active Orange Pi 5 / IMX415 / RKNN path and validation state.

## How To Use This File

- Start with **Project Runbook** when working on sunnypilot or Orange Pi 5 bring-up.
- Use **Board Basics** and **Compute Blocks** to understand the hardware.
- Use **Camera And Image Pipeline** for IMX415, V4L2, NV12, DMA-BUF, RGA, EGL, and zero-copy decisions.
- Use **Power, Cooling And Performance Validation** before trusting latency, NPU, DMC, CPU frequency, fan, or thermal behavior.
- Treat broad capability sections as reference material, not proof that this repo has already implemented or validated those features.

## Table Of Contents

1. Project Runbook
2. Board Basics
3. Compute Blocks
4. Camera And Image Pipeline
5. Media, Display And Audio
6. Memory, Storage And I/O
7. Software And Development
8. Robotics, Industrial And General Uses
9. Power, Cooling And Performance Validation
10. Capability Summary

---

# Part 1: Project Runbook

## Project hardware notes from AI memory

These notes collect only the Orange Pi 5 / RK3588 hardware-relevant facts that were added elsewhere in the `AI/` folder.

They are not a modeld or planner implementation plan. They describe hardware targets, hardware validation, and hardware limits for this project.

### Project hardware target

Current project target:

```text
Board:        Orange Pi 5 / Orange Pi 5 Plus class board
SoC family:   Rockchip RK3588 / RK3588S
Camera:       Sony IMX415 as the only road camera
Camera link:  MIPI CSI-2 into RKISP
Camera node:  required V4L2 node /dev/video11 for this project
Runtime mode: one road camera only for first target
```

Do not assume additional cameras for the first hardware target:

```text
no wide road camera
no driver camera
no stereo camera
no side cameras
no multi-camera fusion
```

### RK3588 and RK3588S note

The AI notes repeatedly treat Orange Pi 5 / RK3588S and RK3588 as the same practical NPU target for this project.

Important interpretation:

- Orange Pi 5 commonly uses RK3588S.
- RK3588S is still the relevant Rockchip NPU platform for the current work.
- Do not assume every RK3588 board image exposes identical sysfs paths, device names, camera nodes or thermal zone numbering.

### IMX415 hardware assumptions

The current hardware assumption is:

```text
sensor:      Sony IMX415
role:        road camera
node:        /dev/video11
reference:   root imx415/ folder imported from MM-X/RKPilot
resolution:  1280x720 for first validated road-model path
fps target:  20 FPS for first validated OpenPilot-style path
format:      prefer native NV12 or NV12M from RKISP/V4L2
```

Provisional geometry appearing in the project notes:

```text
width:  1280
height: 720
fx:     about 900
fy:     about 900
cx:     640
cy:     360
```

This is not a final calibration.

IMX415 is the sensor, not the full optical system. Real intrinsics depend on:

- lens
- crop
- ISP scaling
- mounting angle
- selected V4L2 mode
- final image path into VisionIPC

Do not treat `focal=900.0` as production truth until the actual camera/lens/mount path is calibrated.

### Camera node and media graph validation

For this project, `/dev/video11` is the required kernel-attached IMX415/RKISP V4L2 road-camera node. The imported root `imx415/` folder is the hardware/device-tree reference for making the Orange Pi 5 expose that camera path. Do not replace this with a generic webcam or another `/dev/video*` node unless the user explicitly changes the hardware plan.

Interpretation:

- RKISP is usable here because it sits below `/dev/video11` in the kernel/media graph.
- The current Python capture path can consume frames from that node through OpenCV/V4L2.
- Future native V4L2/RKISP work should optimize buffer handling from `/dev/video11`; it should not change the required camera target.

Before relying on `/dev/video11` at runtime, inspect:

```bash
media-ctl -p
v4l2-ctl --list-devices
v4l2-ctl -d /dev/video11 --list-formats-ext
v4l2-ctl -d /dev/video11 --get-fmt-video
v4l2-ctl -d /dev/video11 --get-parm
```

Identify whether `/dev/video11` is:

```text
rkisp_mainpath
rkisp_selfpath
another ISP path
USB/UVC fallback
```

The road-camera node should be stable. The current baseline is:

```bash
USE_WEBCAM=1 ROAD_CAM=11
```

A stable udev symlink may be added later as a helper, but it should point back to the same IMX415 road camera target rather than changing the default hardware assumption.
- media graph discovery

### V4L2 NV12 versus NV12M

The hardware path must detect whether the kernel exposes single-plane or multi-plane capture.

If the camera reports single-plane NV12:

```text
V4L2_BUF_TYPE_VIDEO_CAPTURE
V4L2_PIX_FMT_NV12
```

If the camera reports multi-plane NV12M:

```text
V4L2_BUF_TYPE_VIDEO_CAPTURE_MPLANE
V4L2_PIX_FMT_NV12M
```

Hardware validation must record:

- active width and height
- pixel format
- bytes per line / stride
- plane count
- plane sizes
- frame interval
- whether frame timestamps increase correctly
- whether the frame buffer is tight or padded

Do not assume Qualcomm/VENUS padded NV12 layout for Orange Pi 5 camera frames.

### First camera transport target

The practical bring-up order from the project notes is:

```text
1. V4L2 camera works.
2. Copy-first NV12/NV12M path works.
3. VisionIPC receives correct road frames.
4. Hardware and model timing are measured.
5. DMA-BUF zero-copy is attempted later.
```

DMA-BUF is the production direction, but not the first correctness gate.

If DMA-BUF zero-copy is unstable, the correct hardware decision is:

```text
fall back to copy-first VisionIPC
validate correctness
then optimize again
```

### Desired production camera pipeline

The desired hardware pipeline is:

```text
IMX415 sensor
-> MIPI CSI-2
-> RKISP
-> V4L2 NV12/NV12M
-> copy-first VisionIPC path initially
-> later DMA-BUF export/import
-> GPU/RGA/VisionIPC consumers
```

The current generic Linux path from older branch notes is less ideal:

```text
camera / MJPEG
-> OpenCV BGR
-> PyAV or software conversion
-> NV12 buffer copy
-> VisionIPC
```

That path is useful for bring-up, but it wastes CPU and memory bandwidth compared with a native RKISP NV12/NV12M path.

### Hardware timing claims to verify

Raw project notes include these claimed target timings for Orange Pi 5 / RK3588S with IMX415:

```text
IMX415 MIPI CSI capture through RKISP/V4L2/OpenCV: about 6 ms
Mali OpenCL preprocessing:                         about 5 ms
NPU vision core:                                    about 10 ms
NPU policy core:                                    about 5 ms
message publish:                                    about 1 ms
claimed total:                                      about 27 ms
```

Treat these as targets or prior claims, not as proven facts for this checkout.

For this hardware guide, the important hardware conclusion is:

- sustained sub-30 ms operation depends on camera node correctness, RKISP/V4L2 mode, NPU availability, NPU frequency, DMC/DDR frequency, CPU scheduling, thermal headroom and power stability.

### NPU hardware availability checks

The NPU device name can vary by kernel image.

Check both:

```bash
ls -l /dev/rknpu*
ls -l /dev/dri/by-path/*npu* 2>/dev/null || true
```

Known names from notes include:

```text
/dev/rknpu0
/dev/rknpu
/dev/dri/by-path/platform-fdab0000.npu-render
```

If no NPU device exists, the hardware/software image is missing the usable Rockchip NPU driver path.

### NPU core policy as a hardware-resource rule

The RK3588/RK3588S NPU exposes multiple cores.

For this project, the hardware-resource intent is:

```text
fastest current sequential driving path:
  vision workload: NPU core 0
  policy workload: NPU core 0

future isolation/concurrency test:
  vision workload: one dedicated NPU core
  policy workload: a different dedicated NPU core
  spare core:      reserve for future/debug/other workload
```

Do not assume automatic/all-core scheduling is always more stable.

Measured note:

- On 2026-06-27, random-input FP16 RKNN probing on the Orange Pi showed single-core masks beat combined/all-core masks.
- Because policy consumes vision hidden state, the first modeld path is sequential; `vision=NPU_CORE_0` and `policy=NPU_CORE_0` was the fastest measured combination.
- Keep core-mask env overrides and logs so later driver monitoring or concurrent RKNN work can move policy to another core if evidence supports it.

The hardware validation log should record:

- selected NPU core mask
- NPU driver/runtime version
- NPU frequency
- NPU load
- any inference hang/reset/throttle symptoms

### CPU core placement caveat

The main guide records the common RK3588 Linux CPU map:

```text
cores 0-3: Cortex-A55 little cores
cores 4-7: Cortex-A76 big cores
```

Some raw notes warn that board images should still be verified instead of blindly assuming this layout.

Check on target:

```bash
for c in /sys/devices/system/cpu/cpu[0-7]; do
  echo "$c"
  cat "$c/cpufreq/cpuinfo_max_freq" 2>/dev/null
done
```

The hardware goal remains:

- latency-sensitive camera/model work should run on fast cores
- UI/background/logging should not crowd the same core as camera IRQs and model work
- realtime scheduling should only be used with correct permissions and no runaway loops

### Root-owned boot hardware policy

Hardware frequency locking should be done by a root-owned boot mechanism, not by interactive `sudo` from normal model code.

Acceptable mechanisms:

```text
systemd service
udev rule
boot script
root-launched hardware manager
```

The boot hardware policy should discover paths dynamically and then lock or verify:

```text
CPU governor / CPU frequency
NPU frequency
DMC/DDR frequency
fan PWM path
thermal zone names
NPU device availability
camera node availability
```

### Minimum hardware health report

A useful Orange Pi 5 health report should print:

```text
SoC/device-tree compatible string
CPU governor for every core
CPU current/max frequency for every core
NPU devfreq path and current frequency
DMC/DDR devfreq path and current frequency
thermal zone names and temperatures
hwmon names and fan PWM paths
/dev/rknpu* devices
media graph summary
selected road camera node
selected road camera format and FPS
IRQ counts for isp/cif/rga/rknpu/npu/mipi/csi/dphy
CMA/dma_heap/ion availability
recent dmesg warnings for cma/dma/iommu/rga/rkisp/rkcif/rknpu
```

This belongs in validation before calling the port stable.

### Hardware failure symptoms and likely causes

| Symptom | Likely hardware/system cause |
|---|---|
| NPU path silently not active | `/dev/rknpu0` absent but `/dev/rknpu` exists, or no NPU driver loaded |
| 10 ms inference becomes 40-80 ms | thermal throttling, NPU frequency drop, DMC drop, power instability |
| camera read fails or stale frames appear | CSI cable, RKISP reset, wrong node, thermal/power fault |
| bad or purple/green frames | wrong NV12/NV12M layout, wrong stride, wrong plane interpretation |
| random latency spikes | scheduler interference, IRQ contention, CPU governor/frequency drift |
| DMA-BUF import/export errors | dma-heap/CMA/IOMMU/RGA/RKISP buffer mismatch |
| NPU hangs | driver/runtime issue, thermal stress, invalid runtime path, power instability |

### Hardware requirements for sustained testing

Do not attempt sustained NPU/camera testing without:

- heatsink
- fan or forced airflow
- stable power supply
- verified DMC/DDR frequency
- verified NPU frequency
- verified camera FPS
- validated thermal zones
- logging for model/camera timing

If temperatures reach unsafe ranges, fix cooling and power before tuning model code.

### What belongs somewhere else

The AI folder contains many model-runner, RKNN conversion, metadata, planner, and process-startup notes.

Those are intentionally not copied here unless they describe hardware facts.

Keep these topics in roadmap or implementation docs instead:

- exact model runner class design
- ONNX to RKNN conversion procedure
- model output metadata slicing
- planner/control behavior
- code patch order
- UI overlay implementation
- repository-specific process configuration

This file remains the hardware reference.

---

# Part 2: Board Basics

## What the Orange Pi 5 is

The Orange Pi 5 is a compact single-board computer built around the **Rockchip RK3588S**.

It combines several types of processors in one chip:

```text
CPU
GPU
NPU
ISP
RGA
VPU
Display engine
Memory controller
I/O controllers
```

This means the board is not only a small Linux computer.

It is also capable of:

- desktop computing
- artificial-intelligence inference
- camera processing
- video encoding and decoding
- graphics rendering
- digital signage
- robotics
- edge computing
- home servers
- media playback
- industrial control
- computer vision
- multi-display applications
- hardware-accelerated image processing

---

## Important CPU clarification

The Orange Pi 5 has:

```text
8 CPU cores
64-bit ARM architecture
```

It does **not** have 64 CPU cores.

The CPU arrangement is:

```text
4 × Cortex-A76 performance cores
4 × Cortex-A55 efficiency cores
```

Total:

```text
8 CPU cores
```

The words **64-bit processor** describe the CPU architecture, not the number of cores.

---

## Main hardware summary

| Hardware block | Specification | Main purpose |
|---|---|---|
| SoC | Rockchip RK3588S | Main processor containing all major accelerators |
| CPU | 4× Cortex-A76 + 4× Cortex-A55 | General Linux applications and control |
| CPU architecture | 64-bit ARM | Modern 64-bit operating systems and applications |
| Big-core speed | Up to approximately 2.4 GHz | Heavy processing |
| Little-core speed | Up to approximately 1.8 GHz | Background and low-power tasks |
| GPU | Arm Mali-G610 MP4 | 3D graphics, 2D graphics, OpenGL, Vulkan, OpenCL |
| NPU | Up to 6 TOPS | Neural-network inference |
| NPU arithmetic | INT4, INT8, INT16 and mixed precision support | Efficient AI calculations |
| ISP | Rockchip image signal processor | Raw-camera processing |
| RGA | Rockchip graphics accelerator | Fast 2D image operations |
| VPU | Hardware video processor | Video encode and decode |
| Display engine | Rockchip display controller | Combines layers and outputs video |
| RAM | LPDDR4/LPDDR4X | Shared high-speed system memory |
| RAM capacities | Commonly 4 GB, 8 GB, or 16 GB | Application and model memory |
| PMIC | RK806-1 | Power and voltage management |
| Maximum display class | Up to 8K-class processing | High-resolution video and display workloads |

---

## Rockchip RK3588S

The RK3588S is a system-on-chip.

A system-on-chip places many computer components inside one package.

Conceptually:

```text
┌───────────────────────────────────────────┐
│ Rockchip RK3588S                          │
├───────────────────────────────────────────┤
│ CPU     General-purpose processing        │
│ GPU     Graphics and parallel computing   │
│ NPU     Artificial-intelligence inference │
│ ISP     Raw-camera image processing       │
│ RGA     2D image acceleration             │
│ VPU     Video encoding and decoding       │
│ VOP     Display composition and output    │
│ DDR     Memory controller                 │
│ I/O     USB, PCIe, networking, storage    │
└───────────────────────────────────────────┘
```

These hardware blocks can often work at the same time.

For example, the board can:

- decode video using the VPU
- display it using the GPU and display engine
- run an AI model using the NPU
- process application logic using the CPU

all without placing every task on the CPU.

---

# Part 3: Compute Blocks

## CPU

### CPU architecture

The Orange Pi 5 CPU uses a heterogeneous design.

It contains:

```text
4 × Cortex-A76
4 × Cortex-A55
```

The operating system decides which tasks should run on which cores.

### Cortex-A76 cores

The Cortex-A76 cores are the high-performance cores.

They are suited for:

- compiling software
- running desktop applications
- web browsing
- server applications
- software development
- emulation
- databases
- heavy scripting
- robotics logic
- computer-vision support code
- decompression
- application-level processing
- demanding multi-threaded programs

Typical maximum frequency:

```text
Approximately 2.4 GHz
```

Actual frequency depends on:

- cooling
- power supply
- kernel settings
- workload
- thermal limits
- board configuration

### Cortex-A55 cores

The Cortex-A55 cores are efficiency-oriented cores.

They are suited for:

- background services
- network daemons
- file servers
- logging
- monitoring
- lightweight automation
- sensor collection
- low-priority Linux tasks
- power-efficient workloads

Typical maximum frequency:

```text
Approximately 1.8 GHz
```

### What the CPU can do well

The CPU is strong enough for:

- Linux desktop use
- coding and development
- web servers
- lightweight databases
- home automation
- containerized services
- file sharing
- robotics control
- moderate software compilation
- edge-computing applications
- multi-threaded processing
- Python, C, C++, Rust, Java and similar languages

### What the CPU should not be forced to do

The CPU can perform image processing, video decoding and AI inference in software, but dedicated hardware is usually faster and more efficient.

Avoid using the CPU for tasks already handled by:

```text
GPU → graphics
NPU → AI inference
ISP → raw-camera processing
RGA → resize/crop/colour conversion
VPU → video encoding/decoding
```

### CPU pinning and real-time scheduling for consistent latency

Consistent frame latency requires two things:

```text
Fast cores
No interruptions during the critical frame work
```

For latency-sensitive workloads such as model inference, the operating system should not be allowed to randomly move the process between slow and fast cores.

#### A76 big-core pinning

The RK3588 has eight CPU cores:

```text
cores 0-3: 4 x Cortex-A55, up to approximately 1.8 GHz
cores 4-7: 4 x Cortex-A76, up to approximately 2.4 GHz
```

Without CPU affinity, Linux can schedule a process such as `modeld` on any available core.

Pinning `modeld` to the Cortex-A76 cores forces the latency-critical work onto the fast cores:

```text
A76 core: approximately 2.4 GHz
A55 core: approximately 1.8 GHz
```

If `modeld` lands on an A55 core, the CPU part of the frame can be roughly 25% slower than on an A76 core.

#### SCHED_FIFO real-time priority

Normal Linux scheduling can pause a process in the middle of a frame to run another task.

That can create latency spikes:

```text
normal frame: 22 ms
interrupted frame: 40 ms
```

With `SCHED_FIFO` priority 54, once `modeld` starts running a frame, the scheduler treats it as real-time work and avoids interrupting it for normal tasks.

Expected result:

```text
The frame starts.
The frame keeps the CPU until the critical work is complete.
Random scheduler-caused latency spikes are reduced or eliminated.
```

Together, big-core pinning and `SCHED_FIFO` provide:

```text
fast core + no normal scheduler interruption = consistent frame latency
```

For the Orange Pi 5 / RK3588 `modeld` path, the target behavior is consistent approximately 22 ms frame execution instead of occasional scheduler-driven spikes.

### Process to core mapping

For an Orange Pi 5 / RK3588 sunnypilot setup, the intended process affinity and scheduling plan is:

| Process | Cores | Priority | Reason |
|---|---:|---:|---|
| `camerad` | core 6, A76 | 53 | Camera capture critical path |
| `modeld` | big cores, 4-7 | 54 | NPU inference plus CPU pre/post-processing |
| `locationd` | big cores, 4-7 | 55 | Localization critical path |
| `controlsd` | big cores, 4-7 | 50 | Control critical path |
| `card` | big cores, 4-7 | 49 | CAN interface |
| `ui` | core 3, A55 | none | UI rendering is mostly GPU-bound, not CPU-bound |

Interpretation:

```text
Highest priority: locationd
Next: modeld
Then: camerad
Then: controlsd
Then: card
UI stays on an A55 core so it does not compete with the critical A76 path.
```

---

## GPU: Arm Mali-G610 MP4

The RK3588S includes an **Arm Mali-G610 MP4** GPU.

`MP4` refers to the four-core GPU configuration.

It is separate from the eight CPU cores.

### GPU functions

The GPU can handle:

- desktop rendering
- 2D user interfaces
- 3D graphics
- games
- OpenGL ES applications
- Vulkan applications
- OpenCL compute
- video overlays
- image compositing
- graphical dashboards
- digital signage
- camera previews
- scientific parallel workloads
- custom GPU shaders

### Graphics APIs

The hardware supports modern graphics and compute APIs, including:

```text
OpenGL ES
Vulkan
OpenCL
```

Actual usable API versions depend on:

- installed driver
- Linux distribution
- kernel
- Mesa or vendor driver
- application support

### What the GPU is good for

The GPU is useful for:

```text
3D rendering
UI animation
display composition
shader-based image effects
parallel mathematical work
GPU-accelerated image processing
```

### GPU limitations

The GPU is powerful for an embedded board, but it is not equivalent to a large desktop gaming GPU.

Performance depends heavily on:

- driver quality
- memory bandwidth
- cooling
- software optimization
- Vulkan/OpenGL support
- screen resolution
- application complexity

---

## NPU: Neural Processing Unit

The RK3588S includes a dedicated NPU rated at up to **6 TOPS**.

NPU means:

> Neural Processing Unit

It is designed to run trained neural networks efficiently.

### Meaning of TOPS

TOPS means:

```text
Trillion operations per second
```

The 6 TOPS figure is a theoretical peak.

It does not mean every AI model will achieve that speed.

Real performance depends on:

- neural-network architecture
- input size
- model precision
- supported operations
- quantization
- memory bandwidth
- runtime version
- NPU core assignment
- thermal conditions
- preprocessing overhead
- unsupported layers
- data copies

### Supported arithmetic

The NPU supports efficient low-precision operations such as:

```text
INT4
INT8
INT16
mixed precision
```

Low-precision models usually require less memory and can run faster than full floating-point models.

### What the NPU can do

The NPU can be used for:

- object detection
- face detection
- image classification
- pose estimation
- segmentation
- license-plate recognition
- OCR
- defect detection
- gesture recognition
- people counting
- smart-camera analytics
- sound classification
- lightweight language models
- anomaly detection
- robotics perception
- industrial inspection
- edge AI

### Typical model workflow

The NPU normally runs Rockchip RKNN models.

Typical flow:

```text
PyTorch / TensorFlow
        ↓
      ONNX
        ↓
RKNN-Toolkit2 conversion
        ↓
      RKNN
        ↓
RKNN Runtime
        ↓
RK3588S NPU
```

### Important limitation

Not every ONNX or TensorFlow model converts perfectly.

Possible issues:

- unsupported operators
- unsupported tensor layouts
- accuracy loss after quantization
- unexpected output differences
- memory limits
- model conversion failures
- operations falling back to the CPU

Always test the converted model against the original model.

---

# Part 4: Camera And Image Pipeline

## ISP: Image Signal Processor

ISP means:

> Image Signal Processor

The ISP processes raw data from camera sensors.

A camera sensor often produces RAW Bayer data rather than a finished colour image.

Example Bayer pattern:

```text
R G R G
G B G B
R G R G
G B G B
```

The ISP converts this raw pattern into a usable image.

### ISP functions

The ISP can perform:

- black-level correction
- defective-pixel correction
- lens-shading correction
- demosaicing
- auto-exposure support
- auto-white-balance support
- autofocus statistics
- noise reduction
- sharpening
- gamma correction
- colour correction
- HDR processing
- dehazing
- lens-distortion correction
- fisheye correction
- RGB conversion
- YUV conversion
- NV12 output

### What the ISP allows the board to do

The ISP makes the board suitable for:

- security cameras
- machine-vision cameras
- video conferencing
- smart cameras
- robotics vision
- industrial inspection
- image capture
- camera streaming
- multi-camera systems
- HDR imaging
- low-light processing

### ISP limitation

A camera sensor requires more than a physical connection.

The operating system also needs:

- a compatible sensor driver
- correct device-tree configuration
- correct clock setup
- correct power rails
- correct MIPI lane configuration
- correct ISP tuning data

A camera being electrically connected does not automatically mean it will work.

---

## Camera input hardware

The RK3588S supports MIPI camera input through camera receiver hardware.

The general camera path is:

```text
Camera sensor
    ↓
MIPI D-PHY
    ↓
MIPI CSI-2
    ↓
Camera receiver
    ↓
ISP
    ↓
Processed image
```

### MIPI D-PHY

MIPI D-PHY is the high-speed physical connection used by many camera sensors.

It carries image data over differential signal lanes.

### MIPI CSI-2

MIPI CSI-2 is the protocol used to transfer camera image packets.

It carries:

- frame data
- line data
- timing
- virtual channels
- metadata
- pixel formats

### Camera capability

Depending on driver and board support, the Orange Pi 5 can be used with:

- raw MIPI camera modules
- USB webcams
- video capture devices
- camera bridges
- multiple camera inputs

The exact number and type of simultaneously usable cameras depend on:

- board connector routing
- sensor resolution
- frame rate
- MIPI bandwidth
- ISP limits
- device-tree configuration
- kernel support

---

## RGA: Rockchip Graphics Accelerator

RGA means:

> Rockchip Graphics Accelerator

It is dedicated hardware for 2D image operations.

### RGA functions

RGA can accelerate:

- image resize
- crop
- rotate
- mirror
- colour conversion
- image copy
- alpha blending
- image composition
- format conversion
- scaling
- some layout conversion

### Example use

```text
4K image
   ↓
RGA resize
   ↓
720p image
```

This is usually more efficient than resizing the image entirely on the CPU.

### What RGA is useful for

RGA is useful for:

- camera applications
- video previews
- digital signage
- image conversion
- thumbnails
- AI preprocessing
- screen rotation
- image composition
- industrial vision
- multimedia applications

### RGA limitation

RGA is optimized for standard 2D operations.

It does not replace:

- a general-purpose GPU
- custom OpenCL kernels
- a neural network
- complex computer-vision algorithms
- arbitrary perspective transforms in every format
- advanced 3D rendering

---

## DMA-BUF

DMA-BUF is a Linux mechanism for sharing memory buffers between hardware blocks and drivers.

Simple definition:

```text
DMA-BUF = shared memory buffer
```

It can allow hardware blocks such as:

- ISP
- RGA
- GPU
- VPU
- display controller

to access the same image or video buffer without a normal CPU copy.

### Why DMA-BUF matters

Without shared buffers:

```text
hardware output
  ↓
CPU copy
  ↓
another hardware input
```

With DMA-BUF:

```text
hardware output
  ↓
shared buffer
  ↓
another hardware block
```

This can reduce:

- CPU load
- memory bandwidth
- latency
- power consumption

---

## EGL

EGL is a software interface that connects graphics APIs to the native platform.

It is commonly used with:

- OpenGL ES
- native display systems
- windows
- rendering contexts
- shared image resources

EGL is not a physical hardware block.

---

## EGLImage

EGLImage is a graphics object used to represent an existing image resource.

Simple relationship:

```text
DMA-BUF:
  shared image memory

EGLImage:
  graphics representation of that memory

OpenGL texture:
  GPU object used for drawing
```

### What EGLImage can do

EGLImage can help:

- import a camera buffer into OpenGL
- import a video frame into the GPU
- share an image between graphics components
- avoid CPU texture uploads
- reduce copies
- improve display latency

### What EGLImage does not do

EGLImage does not itself:

- resize images
- convert colour formats
- run AI models
- encode video
- crop images
- render graphics
- perform object detection

It provides access to an image resource.

Other hardware or software performs the actual processing.

### Zero-copy warning

EGLImage can enable zero-copy operation, but does not always guarantee it.

A driver may make an internal copy if:

- the format is unsupported
- the stride is unsupported
- the memory layout is incompatible
- the modifier is unsupported
- colour conversion is required
- synchronization is missing

---

## Synchronization and fences

When several hardware blocks share a buffer, they must coordinate access.

Example:

```text
producer writes buffer
       ↓
producer signals completion
       ↓
consumer reads buffer
       ↓
consumer signals completion
       ↓
buffer can be reused
```

Synchronization objects are often called fences.

Without correct synchronization, problems can include:

- flickering
- torn frames
- corrupted images
- stale data
- crashes
- partial updates

---

## NV12

NV12 is a common YUV image format.

It uses two planes:

```text
Plane 0:
  Y or brightness

Plane 1:
  interleaved U and V colour data
```

NV12 is widely supported by:

- camera pipelines
- video encoders
- display hardware
- RGA
- GPU import paths
- multimedia frameworks

It is often more efficient than converting every frame to BGR or RGB.

---

# Part 5: Media, Display And Audio

## VPU: Video Processing Unit

The VPU is the dedicated video codec hardware.

It handles video compression and decompression.

### VPU functions

The VPU can support hardware-accelerated:

- H.264 decoding
- H.264 encoding
- H.265 decoding
- H.265 encoding
- VP9 decoding
- AV1 decoding
- JPEG processing
- high-resolution video playback
- high-resolution video recording

Exact codec support depends on:

- driver
- operating system
- application
- video profile
- bit depth
- resolution
- frame rate
- Rockchip multimedia libraries

### What the VPU allows the board to do

The VPU makes the Orange Pi 5 useful for:

- media centres
- 4K and 8K video playback
- video transcoding
- surveillance recording
- network video recorders
- streaming devices
- digital signage
- video walls
- camera recording
- video conferencing
- replay systems

### VPU limitation

The hardware may support a codec while a particular Linux application does not use the hardware accelerator automatically.

Software support must be configured correctly.

Without hardware acceleration, the CPU may become heavily loaded.

---

## Display engine

The RK3588S includes dedicated display hardware.

The display engine combines multiple layers into one final image.

Possible layers include:

```text
desktop
video
camera preview
user interface
text
graphics
overlays
cursor
```

### Display capability

The board supports high-resolution display processing, including 8K-class output capability at the SoC level.

Actual output depends on:

- Orange Pi 5 connector
- display mode
- cable
- monitor
- kernel
- driver
- refresh rate
- colour depth

### What the display engine enables

- desktop use
- digital signage
- dashboards
- kiosk systems
- multi-window applications
- video walls
- information panels
- media players
- industrial HMIs
- high-resolution user interfaces

---

## Audio capability

Depending on the board and operating system, audio can be provided through:

- HDMI
- USB audio devices
- Bluetooth audio
- audio codecs
- digital audio interfaces
- external DACs

Possible uses:

- media playback
- voice assistant
- alarms
- intercom
- audio classification
- speech recognition
- music player
- conferencing

---

## Media-centre capability

The board is strong for multimedia applications.

It can be used as:

- media centre
- streaming box
- digital signage controller
- video wall controller
- home theatre PC
- network video recorder
- video transcoder
- camera recorder
- high-resolution media player

Hardware video acceleration is essential for the best results.

---

# Part 6: Memory, Storage And I/O

## RAM

The Orange Pi 5 commonly uses LPDDR4 or LPDDR4X memory.

Common capacities include:

```text
4 GB
8 GB
16 GB
```

### What RAM is used for

RAM is shared by:

- Linux
- applications
- CPU
- GPU
- NPU
- video processing
- camera buffers
- file cache
- containers
- databases

### Choosing RAM capacity

#### 4 GB

Suitable for:

- lightweight servers
- simple robotics
- basic desktop use
- small AI models
- simple media applications
- home automation

#### 8 GB

Suitable for:

- general desktop use
- software development
- multiple services
- moderate AI models
- containers
- video applications
- heavier multitasking

#### 16 GB

Suitable for:

- larger AI models
- many containers
- databases
- development environments
- large builds
- heavy multitasking
- memory-intensive edge applications

### RAM limitation

More RAM does not make the CPU or NPU faster.

It allows more data and more applications to remain in memory.

---

## Storage capability

The Orange Pi 5 can use different storage types depending on board configuration and attached hardware.

Typical options can include:

- microSD card
- eMMC module
- NVMe SSD through PCIe/M.2 support
- USB storage
- network storage

### Storage use cases

#### microSD

Good for:

- testing
- lightweight systems
- boot media
- temporary installations

Limitations:

- slower
- less durable under heavy writing
- variable quality

#### eMMC

Good for:

- embedded systems
- reliable boot storage
- compact installations
- moderate read/write workloads

#### NVMe SSD

Good for:

- development
- databases
- containers
- large applications
- high-speed boot
- video recording
- large AI models
- server workloads

#### USB storage

Good for:

- backups
- media libraries
- external drives
- portable storage

---

## Networking

Depending on the exact Orange Pi 5 version and added modules, networking can include:

- wired Ethernet
- Wi-Fi through a compatible module or adapter
- Bluetooth through a compatible module or adapter
- USB networking
- network storage
- remote access

### Networking use cases

- home server
- web server
- VPN
- media streaming
- remote desktop
- IoT gateway
- robotics control
- network video recorder
- file server
- cloud-connected edge device

---

## USB and external devices

The board can connect to many USB devices.

Examples:

- keyboard
- mouse
- webcam
- storage
- USB audio
- Wi-Fi adapter
- Bluetooth adapter
- serial adapter
- microcontroller
- printer
- game controller
- SDR receiver
- USB accelerator
- touchscreen
- capture card

USB performance depends on:

- USB version
- port type
- device
- cable
- power requirements
- driver support
- shared bus bandwidth

---

## PCIe and expansion

The RK3588S platform includes PCIe capability used for high-speed expansion.

Depending on board layout and connector support, PCIe can be used for:

- NVMe SSD
- network adapter
- Wi-Fi module
- accelerator
- storage controller
- custom FPGA or interface board

PCIe compatibility depends on:

- physical connector
- power
- lane count
- device-tree support
- Linux driver
- board revision

---

## GPIO and hardware control

The Orange Pi 5 exposes general-purpose input/output pins.

GPIO can be used for:

- LEDs
- buttons
- relays
- sensors
- motor drivers
- interrupts
- digital inputs
- digital outputs
- automation
- robotics
- industrial signals

The header may also expose serial interfaces such as:

- UART
- I2C
- SPI
- PWM

Exact pin availability and voltage levels must be checked against the specific board pinout.

### Important electrical warning

GPIO pins normally operate at low logic voltages.

Do not directly connect:

- 5 V signals
- 12 V signals
- motors
- relays
- solenoids
- automotive signals
- high-current loads

Use:

- level shifters
- transistor drivers
- optocouplers
- relay drivers
- motor drivers
- protection circuits
- proper grounding

---

# Part 7: Software And Development

## Operating systems

The Orange Pi 5 can run ARM64 operating systems such as:

- Ubuntu-based distributions
- Debian-based distributions
- Orange Pi OS
- Android
- specialized media distributions
- server-focused Linux systems
- robotics-focused systems

Support quality varies between distributions.

Some hardware features may require:

- vendor kernel
- Rockchip multimedia libraries
- Mali GPU driver
- RKNN runtime
- device-tree overlays
- board-specific packages

---

## Software development

The board can be used as a normal ARM Linux development computer.

Common languages and tools include:

```text
C
C++
Python
Rust
Java
Go
JavaScript
Node.js
Bash
Docker
CMake
Meson
Git
GCC
Clang
```

### Development uses

- embedded Linux development
- robotics
- AI deployment
- computer vision
- web services
- networking
- multimedia
- device drivers
- automation
- edge computing
- IoT
- industrial control

### Cross-compilation

Large projects can be compiled:

- directly on the Orange Pi 5
- on a more powerful PC using ARM64 cross-compilation
- inside Docker
- through remote development tools

---

## Container and server capability

The Orange Pi 5 can run containers and server software.

Possible applications:

- Docker
- Podman
- web server
- database
- MQTT broker
- Home Assistant
- Git server
- media server
- file server
- DNS server
- ad-blocking server
- monitoring server
- CI runner
- lightweight Kubernetes node

Performance depends on:

- RAM
- storage speed
- cooling
- workload
- network speed
- container count

---

## AI project capability

The board is suitable for edge AI because it combines:

```text
CPU
GPU
NPU
ISP
RGA
VPU
```

Possible AI projects include:

- smart surveillance
- object detection
- facial recognition
- gesture control
- people counting
- pose estimation
- industrial inspection
- quality control
- OCR
- number-plate recognition
- robotic vision
- voice classification
- environmental monitoring
- anomaly detection
- retail analytics

### Practical AI limitations

The NPU is best suited for optimized inference models.

It is not ideal for:

- training large neural networks
- running every desktop CUDA application
- models requiring unsupported operators
- very large language models without heavy compression
- full-speed desktop GPU workloads
- software written only for NVIDIA CUDA

---

# Part 8: Robotics, Industrial And General Uses

## Robotics capability

The Orange Pi 5 can act as the main computer in a robot.

It can handle:

- camera processing
- sensor fusion
- AI inference
- mapping
- navigation
- path planning
- network communication
- user interface
- logging
- motor-control commands

For precise real-time motor control, it is often better to use a separate microcontroller.

Example division:

```text
Orange Pi 5:
  AI
  planning
  vision
  networking
  UI
  high-level logic

Microcontroller:
  motor PWM
  encoder timing
  emergency stop
  hard real-time control
```

---

## Industrial and automation capability

The Orange Pi 5 can be used for:

- machine monitoring
- quality inspection
- dashboard systems
- production counters
- sensor gateways
- protocol conversion
- data logging
- HMI panels
- predictive maintenance
- remote monitoring
- industrial cameras
- edge analytics

For industrial use, additional hardware may be required:

- isolated power supply
- industrial enclosure
- surge protection
- ESD protection
- watchdog
- temperature management
- isolated I/O
- reliable storage
- secure mounting

---

## Home-server capability

Possible home-server roles:

- file server
- media server
- backup server
- home automation server
- VPN server
- DNS filtering server
- network monitoring server
- private cloud
- photo server
- download server
- print server
- development server

An NVMe SSD and reliable cooling improve server performance.

---

## Desktop capability

The Orange Pi 5 can function as an ARM Linux desktop.

Suitable tasks:

- web browsing
- office work
- coding
- terminal use
- media playback
- remote access
- light graphics
- learning Linux
- electronics development

Limitations can include:

- application availability on ARM64
- GPU driver quality
- browser acceleration
- proprietary software support
- game compatibility
- high-end desktop performance

---

## Gaming and emulation

The Mali-G610 GPU and CPU can support:

- Android games
- Linux games compiled for ARM64
- game streaming
- retro console emulation
- lightweight 3D games

Performance depends on:

- emulator optimization
- driver
- cooling
- game resolution
- API support
- operating system

It is not a direct replacement for a modern gaming PC.

---

## Typical project categories

### AI and computer vision

- object detection
- facial recognition
- OCR
- pose estimation
- smart camera
- industrial inspection
- people counting
- gesture recognition

### Multimedia

- media player
- video recorder
- streaming box
- digital signage
- video wall
- video transcoder

### Robotics

- autonomous robot
- drone computer
- mobile robot
- warehouse robot
- vision-guided arm
- navigation system

### Servers

- web server
- home server
- file server
- media server
- VPN
- private cloud
- database server

### Industrial

- HMI
- machine monitoring
- edge analytics
- sensor gateway
- production dashboard
- quality inspection

### Development

- ARM64 software development
- Linux learning
- embedded development
- driver testing
- container development
- AI deployment testing

### Entertainment

- retro gaming
- Android gaming
- media centre
- game streaming
- emulation

---

## What the board is not ideal for

The Orange Pi 5 is powerful, but it is not ideal for every workload.

It is not a direct replacement for:

- a high-end desktop GPU
- an NVIDIA CUDA workstation
- a large AI training server
- a hard real-time microcontroller
- an industrial PLC without added protection
- a professional video-editing workstation
- a high-end gaming PC

### Large AI training

The board is designed mainly for inference.

Training large neural networks requires:

- much more memory
- much more compute
- specialized desktop/server GPUs
- high memory bandwidth

### Hard real-time control

Linux is not always deterministic enough for microsecond-level motor control.

Use a microcontroller for:

- precise PWM
- encoder timing
- safety interlocks
- emergency control
- very fast control loops

### CUDA-only software

The Mali GPU does not support NVIDIA CUDA.

CUDA applications must be:

- rewritten
- ported to OpenCL/Vulkan
- run on the CPU
- replaced with RKNN
- moved to another platform

---

# Part 9: Power, Cooling And Performance Validation

## Power supply

The Orange Pi 5 requires a stable power supply.

Unstable or insufficient power can cause:

- random reboots
- USB disconnections
- storage errors
- NPU instability
- GPU crashes
- kernel errors
- reduced performance
- boot failure

Power demand increases with:

- CPU load
- GPU load
- NPU load
- USB devices
- NVMe SSD
- cameras
- displays
- expansion boards

Use a suitable high-quality power adapter and cable.

---

## Cooling

The RK3588S can generate significant heat under heavy load.

Recommended cooling:

- large heatsink
- active fan
- ventilated enclosure
- thermal pad or thermal paste
- airflow around memory and power components

Without sufficient cooling, the system may throttle.

Thermal throttling means:

```text
temperature rises
      ↓
clock speed is reduced
      ↓
performance drops
```

Heavy AI, compiling, video encoding and gaming usually require active cooling.

---

## Power and performance management

The RK806-1 PMIC and Linux power-management system control:

- CPU voltage
- CPU frequency
- GPU frequency
- NPU power
- memory power
- idle states
- thermal limits

Performance depends on the selected governor.

Common concepts include:

```text
performance governor
ondemand governor
schedutil governor
powersave governor
```

Higher performance usually means:

- more heat
- more power use
- greater cooling requirements

### Sysfs, thermal and frequency brain

For Orange Pi 5 / RK3588 performance work, use sysfs to inspect and control CPU frequency policy, accelerator frequencies, thermal zones and fan PWM.

These paths can vary by kernel, device tree and board image.

#### CPU governor

Target sysfs path:

```text
/sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
```

Set the governor:

```bash
echo userspace | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
```

Common frequency targets:

```text
A76 big cores: approximately 2.2-2.4 GHz if cooling allows
A55 little cores: approximately 1.8 GHz
```

#### NPU frequency

Possible current-frequency path:

```text
/sys/class/devfreq/fdab0000.npu/cur_freq
```

Target NPU frequency:

```text
1,000,000,000 Hz
```

Inspect available devfreq nodes and NPU frequencies:

```bash
ls /sys/class/devfreq/
cat /sys/class/devfreq/*npu*/available_frequencies
cat /sys/class/devfreq/*npu*/cur_freq
```

#### Thermal zones

Possible thermal zones:

```text
/sys/class/thermal/thermal_zone0/temp  # SoC
/sys/class/thermal/thermal_zone1/temp  # GPU
/sys/class/thermal/thermal_zone2/temp  # NPU
```

Do not assume thermal-zone numbering blindly. Identify names before using zone values:

```bash
for z in /sys/class/thermal/thermal_zone*; do
  echo "$z: $(cat $z/type 2>/dev/null) $(cat $z/temp 2>/dev/null)"
done
```

#### Fan PWM

Possible PWM path:

```text
/sys/class/hwmon/hwmon2/pwm1
```

The `hwmon2` number can change. Search for PWM controls:

```bash
find /sys/class/hwmon -name "pwm*"
```

Suggested thermal policy:

| Temperature | Fan / load policy |
|---:|---|
| below 65 C | Low fan |
| 65-75 C | Medium fan |
| 75-85 C | High fan |
| above 85 C | Critical: reduce load or warn |

### Hardware frequency locking and dynamic sysfs detection

NPU and DDR/DMC frequencies should be locked through a root-owned boot mechanism, not by a one-off interactive shell command.

Acceptable boot mechanisms include:

- `systemd` service
- `udev` rule
- boot script
- root-launched manager setup

Do not hardcode one sysfs path. Search dynamically because RK3588 kernel/device-tree layouts can differ across board images.

NPU paths may look like:

```text
/sys/class/devfreq/fdab0000.npu/
```

DMC/DDR paths may look like:

```text
/sys/class/devfreq/dmc/
```

Search patterns:

```text
/sys/class/devfreq/*npu*
/sys/class/devfreq/*dmc*
/sys/class/devfreq/*ddr*
```

Recommended locked values:

```text
NPU: 1000000000 Hz
DMC: 2112000000 Hz
```

Project setup files:

```text
system/hardware/rk3588/rk3588_performance.sh
system/hardware/rk3588/install_performance_service.sh
```

Use `rk3588_performance.sh --report` to print discovered CPU cpufreq, devfreq, thermal and fan state. Use `rk3588_performance.sh --apply --report` as root to apply the dynamic policy once.

To install the policy at boot on the Orange Pi 5:

```bash
cd ~/sunnypilot-pc
sudo system/hardware/rk3588/install_performance_service.sh
journalctl -u sunnypilot-rk3588-performance.service -b --no-pager
```

The script intentionally discovers paths instead of hardcoding one kernel layout. It applies:

```text
CPU governor: performance by default
A55 target:   1800000 Hz, clamped to available frequencies
A76 target:   2208000 Hz, clamped to available frequencies
NPU target:   1000000000 Hz, clamped to available frequencies
DMC target:   2112000000 Hz, clamped to available frequencies
GPU target:   1000000000 Hz, clamped to available frequencies when a GPU devfreq node exists
```

Environment overrides are available:

```bash
RK3588_CPU_GOVERNOR=performance
RK3588_CPU_LITTLE_TARGET=1800000
RK3588_CPU_BIG_TARGET=2208000
RK3588_NPU_TARGET=1000000000
RK3588_DMC_TARGET=2112000000
RK3588_GPU_TARGET=1000000000
RK3588_DEVFREQ_GOVERNOR=performance
```

Thermal and fan detection paths:

```text
/sys/class/thermal/thermal_zone*/temp
/sys/class/hwmon/hwmon*/name
/sys/class/hwmon/hwmon*/pwm*
```

Do not hardcode:

```text
/sys/class/hwmon/hwmon2/pwm1
```

NPU load path:

```text
/sys/kernel/debug/rknpu/load
```

Thermal policy:

| Temperature | Action |
|---:|---|
| below 65 C | Normal |
| 65-75 C | Increase fan |
| 75-85 C | Full fan / warning |
| 85 C and above | Critical / expect throttling |

### Kernel speed and real-time performance validation

Kernel speed is not only model latency. The RK3588 port must verify:

- Linux scheduling
- CPU frequency
- NPU frequency
- DMC/DDR frequency
- camera FPS
- IRQ behavior
- DMA memory
- thermal throttling

Do not tune blindly.

Use this order:

```text
measure
lock
verify under load
```

#### CPU governor lock

For production, set all CPU cores to performance mode from a root boot script or `systemd` service:

```bash
for cpu in /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor; do
  echo performance | sudo tee "$cpu"
done
```

Verify:

```bash
cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_cur_freq
```

RK3588 CPU map:

```text
CPU 0-3 -> Cortex-A55 little cores
CPU 4-7 -> Cortex-A76 big cores
```

Recommended runtime placement:

```text
camerad / v4l2d -> CPU 6
modeld          -> CPU 4-7
ui              -> CPU 0-3 or normal scheduler
```

Do not put camera IRQs, `modeld` and UI rendering all on the same core.

#### NPU and DMC frequency verification

Locking is not enough. Runtime must verify frequencies stay locked during camera and model load.

Check:

```bash
cat /sys/class/devfreq/*npu*/cur_freq
cat /sys/class/devfreq/*dmc*/cur_freq
cat /sys/kernel/debug/rknpu/load
```

Expected target values:

```text
NPU cur_freq approximately 1000000000
DMC cur_freq approximately 2112000000
```

If values drop during inference, check:

- thermal throttling
- governor override
- missing boot service
- wrong devfreq path
- insufficient power supply

#### Camera kernel FPS validation

Before launching openpilot, test the kernel camera path directly:

```bash
v4l2-ctl -d /dev/video11 \
  --stream-mmap \
  --stream-count=600 \
  --stream-poll
```

Expected:

```text
20 FPS target -> no drops
60 FPS sensor test -> stable only if the selected sensor mode supports it
```

Verify active format and frame interval:

```bash
v4l2-ctl -d /dev/video11 --get-fmt-video
v4l2-ctl -d /dev/video11 --get-parm
v4l2-ctl -d /dev/video11 --list-formats-ext
```

Do not assume `1920x1080@60` is the runtime model mode. For openpilot road-model bring-up, prefer a validated `1280x720@20` path unless the repository expects another model input path.

#### IRQ and kernel-thread check

Find camera, CSI, ISP, RGA and NPU interrupt activity:

```bash
cat /proc/interrupts | grep -Ei "isp|cif|rga|rknpu|npu|mipi|csi|dphy"
```

During camera/model run, interrupt counts should increase smoothly.

Optional advanced tuning:

- Pin heavy camera/ISP/NPU IRQs away from UI cores.
- Avoid placing all IRQs on the same A76 core used by `modeld`.
- Only tune IRQ affinity after baseline latency logs prove IRQ contention.

Do not start with kernel boot isolation options such as `isolcpus`, `nohz_full` or `PREEMPT_RT`. Those are later experiments after the userspace pipeline is correct.

#### DMA/CMA memory and IOMMU checks

DMA-BUF, RGA, RKISP and RKNN may fail or jitter if contiguous memory or dma-heap memory is unstable.

Check kernel logs:

```bash
dmesg | grep -Ei "cma|dma|dma_heap|ion|iommu|rga|rkisp|rkcif|rknpu|npu"
```

Check memory and dma-heap availability:

```bash
cat /proc/meminfo | grep -i cma || true
ls -l /dev/dma_heap 2>/dev/null || true
ls -l /dev/ion 2>/dev/null || true
```

Rules:

- No DMA allocation errors in `dmesg`.
- No repeated IOMMU faults.
- No RGA import/export errors.
- No RKNN memory allocation failures.
- No VisionIPC buffer allocation failures.

If DMA-BUF zero-copy is unstable, fall back to the copy-first VisionIPC path and validate correctness before optimizing again.

#### Realtime permissions and systemd limits

`SCHED_FIFO`, CPU affinity and frequency locking may require root or capabilities.

For a `systemd`-launched manager, use limits similar to:

```ini
[Service]
LimitRTPRIO=95
LimitMEMLOCK=infinity
CPUSchedulingPolicy=fifo
CPUSchedulingPriority=50
```

If not using `systemd` scheduling directly, make sure the process has permission for:

- `CAP_SYS_NICE`
- realtime priority
- CPU affinity setting
- memlock if using locked DMA/model buffers

Failure symptom:

```text
Code requests SCHED_FIFO but silently runs under the normal scheduler.
Latency spikes appear even though model inference is fast.
```

#### Thermal throttling check

Monitor temperature and frequencies together:

```bash
watch -n 1 'cat /sys/class/thermal/thermal_zone*/temp; echo NPU; cat /sys/class/devfreq/*npu*/cur_freq; echo DMC; cat /sys/class/devfreq/*dmc*/cur_freq'
```

Rules:

| Temperature | Interpretation |
|---:|---|
| below 65 C | Normal |
| 65-75 C | Increase fan |
| 75-85 C | Warning, possible throttling |
| 85 C and above | Unsafe for stable latency |

If thermal throttling starts, do not tune model code first. Fix cooling, fan PWM, case airflow and power-supply stability.

---

## Practical bottlenecks

Even when a hardware block is fast, the whole application may be slow because of:

- memory copies
- poor drivers
- CPU preprocessing
- storage speed
- thermal throttling
- unsupported hardware acceleration
- inefficient software
- bad power supply
- slow microSD card
- excessive background services
- incompatible model operators
- large display resolution
- high camera frame rate

The real performance of the board is determined by the complete software and hardware system.

---

## Best-practice checklist

### Hardware

- Use a reliable power supply.
- Use active cooling for heavy workloads.
- Prefer NVMe or eMMC over low-quality microSD for demanding use.
- Check GPIO voltage levels.
- Protect external interfaces.
- Use good-quality cables.
- Ensure adequate enclosure airflow.

### Software

- Use a board-supported kernel.
- Install the correct GPU driver.
- Install Rockchip multimedia libraries when needed.
- Install the correct RKNN runtime for NPU use.
- Confirm hardware video acceleration.
- Confirm camera driver and device-tree support.
- Monitor temperature and clock speed.
- Update carefully because vendor hardware support may depend on a specific kernel.

### Performance

- Use the correct hardware accelerator.
- Avoid unnecessary image copies.
- Avoid unnecessary colour conversion.
- Use DMA-BUF where supported.
- Use RGA for standard image operations.
- Use the VPU for video.
- Use the NPU for supported AI models.
- Keep the CPU for application logic.
- Measure real end-to-end performance.

---

## Simple decision guide

### Use the CPU when

- running Linux applications
- handling logic
- processing small amounts of data
- controlling services
- compiling software
- running unsupported operations

### Use the GPU when

- rendering graphics
- running OpenGL or Vulkan
- processing data with OpenCL
- applying custom shaders
- drawing a user interface

### Use the NPU when

- running a converted RKNN neural network
- performing object detection
- classifying images
- running segmentation or pose models

### Use the ISP when

- receiving raw camera sensor data
- correcting camera images
- generating usable YUV/RGB frames

### Use RGA when

- resizing
- cropping
- rotating
- converting image formats
- composing 2D images

### Use the VPU when

- decoding video
- encoding video
- recording camera streams
- playing high-resolution media

### Use a microcontroller when

- precise timing is required
- controlling motors
- handling safety logic
- reading fast encoders
- generating deterministic PWM

---

# Part 10: Capability Summary

## What the main hardware blocks do

```text
CPU
  runs Linux and applications

GPU
  renders graphics and performs parallel compute

NPU
  runs neural networks

ISP
  processes raw camera data

RGA
  resizes, crops and converts images

VPU
  encodes and decodes video

Display engine
  outputs the final image to a screen

DMA-BUF
  shares buffers between hardware blocks

EGLImage
  exposes shared images to graphics APIs

RAM
  stores active code and data

Storage
  stores the operating system and files

PMIC
  controls power and voltage
```

---

## Tasks the board can perform simultaneously

Because the SoC contains dedicated accelerators, the board can perform several different tasks at once.

Example:

```text
CPU:
  runs Linux applications

GPU:
  renders a user interface

NPU:
  runs object detection

VPU:
  decodes a video

ISP:
  processes a camera

RGA:
  resizes images

Display engine:
  outputs the final picture
```

The practical limit depends on:

- memory bandwidth
- heat
- power
- drivers
- software efficiency
- input resolution
- frame rate

---

## One-page summary

```text
Orange Pi 5
│
├── RK3588S SoC
│
├── CPU
│   ├── 4 × Cortex-A76
│   ├── 4 × Cortex-A55
│   └── 64-bit ARM
│
├── GPU
│   ├── Mali-G610 MP4
│   ├── OpenGL ES
│   ├── Vulkan
│   └── OpenCL
│
├── NPU
│   ├── Up to 6 TOPS
│   ├── INT4
│   ├── INT8
│   └── INT16
│
├── ISP
│   └── Raw-camera processing
│
├── RGA
│   └── Resize, crop, rotate and conversion
│
├── VPU
│   └── Hardware video encode/decode
│
├── Display engine
│   └── High-resolution display output
│
├── RAM
│   └── LPDDR4/LPDDR4X
│
├── Storage
│   ├── microSD
│   ├── eMMC
│   ├── NVMe
│   └── USB
│
├── Expansion
│   ├── USB
│   ├── PCIe
│   ├── GPIO
│   ├── UART
│   ├── I2C
│   └── SPI
│
└── Main uses
    ├── AI
    ├── computer vision
    ├── robotics
    ├── media
    ├── servers
    ├── automation
    ├── desktop
    └── industrial edge computing
```

---

## Final statement

The Orange Pi 5 is best understood as a compact heterogeneous computing platform.

It is not only an eight-core Linux computer.

It also contains dedicated hardware for:

```text
graphics
artificial intelligence
camera processing
image manipulation
video compression
video playback
display output
high-speed storage
external hardware control
```

Its strongest advantage is that different hardware blocks can work together while keeping the CPU available for general application logic.

The board can be used for many new projects, including:

- AI cameras
- robotics
- multimedia systems
- home servers
- industrial control
- edge computing
- computer vision
- desktop Linux
- digital signage
- automation

The final performance depends on:

- operating-system support
- drivers
- cooling
- power supply
- memory size
- storage
- software optimization
- correct use of the hardware accelerators

---

## One-line description

> **The Orange Pi 5 is an eight-core 64-bit ARM single-board computer with a Mali-G610 GPU, a 6-TOPS NPU, a camera ISP, a 2D RGA accelerator, hardware video engines, high-resolution display support, and enough expansion capability for AI, robotics, media, server, desktop, and industrial edge projects.**

---
## 2026-06-28 Measured RKNN cpp_remap Result

On the Orange Pi 5/RK3588 target, the current fastest measured model path is:

```text
IMX415 /dev/video11
-> copy-first VisionIPC
-> C++ cpp_remap preprocessing
-> RKNN vision and policy on NPU_CORE_0
```

Measured timing:

```text
cpp_remap preprocess avg:       3.325 ms
vision RKNN avg:               23.601 ms
policy RKNN avg:                2.329 ms
preprocess + vision + policy:  29.255 ms avg
```

Hardware implication:

```text
The NPU is not the immediate bottleneck at FP16 model size.
The major removable bottleneck was CPU preprocessing, now reduced to about 3.3 ms.
Further large gains require INT8/smaller models or larger pipeline changes, not small preprocess tuning.
```
