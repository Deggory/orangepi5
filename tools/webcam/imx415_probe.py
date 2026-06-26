#!/usr/bin/env python3
"""Probe the Orange Pi 5 IMX415 V4L2 node and recommend the next camera path.

Purpose:
- Run the exact commands we need during IMX415 bring-up.
- Parse the pixel formats exposed by /dev/video11.
- Save a small markdown report in AI/imx415_probe_latest.md for future agents.
- Recommend whether userspace should use native NV12, NV12M, packed YUV, or
  the older MJPG fallback.

This script does not capture frames. It answers the first question: what does
the kernel/RKISP/RKCIF node claim it can output?
"""

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
from pathlib import Path


FORMAT_RE = re.compile(r"\[\d+\]:\s+'([^']+)'")


def run_cmd(cmd: list[str]) -> tuple[int, str]:
  """Run one probe command and return both exit code and combined output."""
  # Missing v4l2-ctl/media-ctl should produce a readable report, not a crash.
  if shutil.which(cmd[0]) is None:
    return 127, f"{cmd[0]} not found"

  # check=False keeps probing going even when one ioctl fails, such as get-parm.
  proc = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
  return proc.returncode, proc.stdout.strip()


def parse_formats(text: str) -> list[str]:
  """Extract unique fourcc strings from v4l2-ctl --list-formats-ext output."""
  formats = []
  for match in FORMAT_RE.finditer(text):
    fmt = match.group(1).strip()
    if fmt not in formats:
      formats.append(fmt)
  return formats


def recommend(formats: list[str]) -> tuple[str, list[str]]:
  """Choose the safest first userspace transport based on reported formats."""
  fmt_set = set(formats)

  # Native NV12 is ideal because VisionIPC already expects NV12-like image data.
  if "NV12" in fmt_set:
    return "CameraV4L2NV12 copy-first", [
      "Request V4L2_PIX_FMT_NV12 at 1280x720 and 20 FPS.",
      "Use mmap/read buffers and verify tight NV12 size: width * height * 3 / 2.",
      "Send native NV12 bytes through the existing VisionIPC send path.",
      "Validate UI colors, modeld frame age, modelV2, and frame drops before DMA-BUF.",
    ]

  # Rockchip may expose not-quite-standard names such as NM12 for native memory.
  if "NM12" in fmt_set or "NV12M" in fmt_set:
    return "CameraV4L2NV12M copy-first", [
      "Request the multi-plane NV12 format reported by the driver.",
      "Read plane 0 as Y and plane 1 as interleaved UV.",
      "Verify per-plane stride, bytesused, and total payload.",
      "Copy planes into one tight NV12 buffer for current VisionIPC before trying DMA-BUF fd passing.",
    ]

  # Packed YUV is usable but needs conversion before the existing VisionIPC path.
  if "YUYV" in fmt_set or "UYVY" in fmt_set:
    return "Packed-YUV to NV12 copy-first", [
      "Use this only if NV12/NV12M is unavailable.",
      "Convert YUYV/UYVY to NV12 with libyuv/RGA later; avoid OpenCV BGR if possible.",
      "Validate colors carefully because packed-YUV order mistakes are obvious in UI.",
    ]

  # MJPG keeps the current OpenCV path alive if native YUV is not available.
  if "MJPG" in fmt_set or "JPEG" in fmt_set:
    return "Stay on CameraMJPG temporarily", [
      "Confirm whether another RKISP output node exposes NV12/NV12M.",
      "Check whether v4l2-ctl can set a native YUV format on /dev/video11.",
      "Keep CameraMJPG only as the temporary baseline if no native YUV path is available.",
    ]

  return "Manual inspection required", [
    "No known first-choice format was found.",
    "Inspect media-ctl output and try other RKISP video nodes if present.",
  ]


def markdown_report(device: str, commands: dict[str, dict], formats: list[str], rec: str, steps: list[str]) -> str:
  """Format the probe result as a durable AI/ markdown note."""
  now = dt.datetime.now().isoformat(timespec="seconds")
  lines = [
    "# IMX415 V4L2 Probe Result",
    "",
    f"- Time: `{now}`",
    f"- Device: `{device}`",
    "",
    "## Detected Formats",
    "",
  ]

  if formats:
    lines.extend(f"- `{fmt}`" for fmt in formats)
  else:
    lines.append("- No formats parsed")

  lines.extend([
    "",
    "## Recommendation",
    "",
    f"`{rec}`",
    "",
    "## Next Steps",
    "",
  ])
  lines.extend(f"- {step}" for step in steps)

  lines.extend([
    "",
    "## Raw Command Output",
    "",
  ])

  for name, result in commands.items():
    # Keep raw output in the report so later debugging can inspect exact ioctls.
    lines.extend([
      f"### `{name}`",
      "",
      f"- Exit code: `{result['returncode']}`",
      "",
      "```text",
      result["output"] or "(no output)",
      "```",
      "",
    ])

  return "\n".join(lines)


def main() -> int:
  """CLI entrypoint for target-board camera probing."""
  parser = argparse.ArgumentParser(description="Probe the IMX415 /dev/video11 V4L2 formats and recommend the next camera path.")
  parser.add_argument("--device", default="/dev/video11", help="V4L2 device to inspect. Default: /dev/video11")
  parser.add_argument("--save", default="AI/imx415_probe_latest.md", help="Markdown report path. Use empty string to disable saving.")
  parser.add_argument("--json", default="", help="Optional JSON report path.")
  args = parser.parse_args()

  # These mirror the manual commands in AI/step.md.
  commands = {
    "list-formats-ext": ["v4l2-ctl", "-d", args.device, "--list-formats-ext"],
    "get-fmt-video": ["v4l2-ctl", "-d", args.device, "--get-fmt-video"],
    "get-parm": ["v4l2-ctl", "-d", args.device, "--get-parm"],
    "media-ctl": ["media-ctl", "-p"],
  }

  results = {}
  for name, cmd in commands.items():
    # Run every command, even if an earlier one fails, to collect full context.
    returncode, output = run_cmd(cmd)
    results[name] = {
      "cmd": cmd,
      "returncode": returncode,
      "output": output,
    }

  # The format list drives the recommendation, but raw command output is saved too.
  formats = parse_formats(results["list-formats-ext"]["output"])
  rec, steps = recommend(formats)

  report = markdown_report(args.device, results, formats, rec, steps)
  print(report)

  if args.save:
    # The default save path makes the latest hardware result easy to find.
    save_path = Path(args.save)
    save_path.parent.mkdir(parents=True, exist_ok=True)
    save_path.write_text(report + "\n", encoding="utf-8")

  if args.json:
    # JSON is optional for future tooling; markdown is the human default.
    json_path = Path(args.json)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps({
      "device": args.device,
      "formats": formats,
      "recommendation": rec,
      "next_steps": steps,
      "commands": results,
    }, indent=2) + "\n", encoding="utf-8")

  return 0


if __name__ == "__main__":
  raise SystemExit(main())
