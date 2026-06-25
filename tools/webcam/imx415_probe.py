#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
from pathlib import Path


FORMAT_RE = re.compile(r"\[\d+\]:\s+'([^']+)'")


def run_cmd(cmd: list[str]) -> tuple[int, str]:
  if shutil.which(cmd[0]) is None:
    return 127, f"{cmd[0]} not found"

  proc = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
  return proc.returncode, proc.stdout.strip()


def parse_formats(text: str) -> list[str]:
  formats = []
  for match in FORMAT_RE.finditer(text):
    fmt = match.group(1).strip()
    if fmt not in formats:
      formats.append(fmt)
  return formats


def recommend(formats: list[str]) -> tuple[str, list[str]]:
  fmt_set = set(formats)

  if "NV12" in fmt_set:
    return "CameraV4L2NV12 copy-first", [
      "Request V4L2_PIX_FMT_NV12 at 1280x720 and 20 FPS.",
      "Use mmap/read buffers and verify tight NV12 size: width * height * 3 / 2.",
      "Send native NV12 bytes through the existing VisionIPC send path.",
      "Validate UI colors, modeld frame age, modelV2, and frame drops before DMA-BUF.",
    ]

  if "NM12" in fmt_set or "NV12M" in fmt_set:
    return "CameraV4L2NV12M copy-first", [
      "Request the multi-plane NV12 format reported by the driver.",
      "Read plane 0 as Y and plane 1 as interleaved UV.",
      "Verify per-plane stride, bytesused, and total payload.",
      "Copy planes into one tight NV12 buffer for current VisionIPC before trying DMA-BUF fd passing.",
    ]

  if "YUYV" in fmt_set or "UYVY" in fmt_set:
    return "Packed-YUV to NV12 copy-first", [
      "Use this only if NV12/NV12M is unavailable.",
      "Convert YUYV/UYVY to NV12 with libyuv/RGA later; avoid OpenCV BGR if possible.",
      "Validate colors carefully because packed-YUV order mistakes are obvious in UI.",
    ]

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
  parser = argparse.ArgumentParser(description="Probe the IMX415 /dev/video11 V4L2 formats and recommend the next camera path.")
  parser.add_argument("--device", default="/dev/video11", help="V4L2 device to inspect. Default: /dev/video11")
  parser.add_argument("--save", default="AI/imx415_probe_latest.md", help="Markdown report path. Use empty string to disable saving.")
  parser.add_argument("--json", default="", help="Optional JSON report path.")
  args = parser.parse_args()

  commands = {
    "list-formats-ext": ["v4l2-ctl", "-d", args.device, "--list-formats-ext"],
    "get-fmt-video": ["v4l2-ctl", "-d", args.device, "--get-fmt-video"],
    "get-parm": ["v4l2-ctl", "-d", args.device, "--get-parm"],
    "media-ctl": ["media-ctl", "-p"],
  }

  results = {}
  for name, cmd in commands.items():
    returncode, output = run_cmd(cmd)
    results[name] = {
      "cmd": cmd,
      "returncode": returncode,
      "output": output,
    }

  formats = parse_formats(results["list-formats-ext"]["output"])
  rec, steps = recommend(formats)

  report = markdown_report(args.device, results, formats, rec, steps)
  print(report)

  if args.save:
    save_path = Path(args.save)
    save_path.parent.mkdir(parents=True, exist_ok=True)
    save_path.write_text(report + "\n", encoding="utf-8")

  if args.json:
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
