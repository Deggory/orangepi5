#!/usr/bin/env python3
import gc
import os
from typing import Any
from openpilot.system.hardware import TICI
from tinygrad.tensor import Tensor
from tinygrad.dtype import dtypes
if TICI:
  from openpilot.selfdrive.modeld.runners.tinygrad_helpers import qcom_tensor_from_opencl_address
  os.environ['QCOM'] = '1'
else:
  os.environ['GPU'] = '1'
import time
import pickle
import numpy as np
import cereal.messaging as messaging
from cereal import car, log
from pathlib import Path
from setproctitle import setproctitle
from cereal.messaging import PubMaster, SubMaster
from msgq.visionipc import VisionIpcClient, VisionStreamType, VisionBuf
from openpilot.common.swaglog import cloudlog
from openpilot.common.params import Params
from openpilot.common.filter_simple import FirstOrderFilter
from openpilot.common.realtime import config_realtime_process
from openpilot.common.transformations.camera import DEVICE_CAMERAS, CameraConfig
from openpilot.common.transformations.model import get_warp_matrix
from openpilot.system import sentry
from openpilot.selfdrive.controls.lib.desire_helper import DesireHelper
from openpilot.selfdrive.modeld.parse_model_outputs import Parser
from openpilot.selfdrive.modeld.fill_model_msg import fill_model_msg, fill_pose_msg, PublishState
from openpilot.selfdrive.modeld.constants import ModelConstants
from openpilot.selfdrive.modeld.models.commonmodel_pyx import DrivingModelFrame, CLContext
try:
  from openpilot.selfdrive.modeld.models.commonmodel_pyx import pack_nchw_u8_to_nhwc_fp16_into
except ImportError:
  pack_nchw_u8_to_nhwc_fp16_into = None


PROCESS_NAME = "selfdrive.modeld.modeld"
SEND_RAW_PRED = os.getenv('SEND_RAW_PRED')
IMX415_LATENCY_LOG = os.getenv("IMX415_LATENCY_LOG") is not None
IMX415_LATENCY_LOG_EVERY = int(os.getenv("IMX415_LATENCY_LOG_EVERY", "30"))
MODELD_BACKEND = os.getenv("OPENPILOT_MODELD_BACKEND", os.getenv("MODELD_BACKEND", "tinygrad")).lower()
USE_RKNN = MODELD_BACKEND == "rknn" or os.getenv("USE_RKNN") == "1"
RKNN_TINYGRAD_FALLBACK = os.getenv("RKNN_TINYGRAD_FALLBACK", "1") != "0"
RKNN_VISION_CORE = os.getenv("RKNN_VISION_CORE", "NPU_CORE_0_1_2")
RKNN_POLICY_CORE = os.getenv("RKNN_POLICY_CORE", "NPU_CORE_0")
RKNN_VISION_LAYOUT = os.getenv("RKNN_VISION_LAYOUT", "nhwc").lower()
RKNN_INPUT_DTYPE = os.getenv("RKNN_INPUT_DTYPE", "float16").lower()
RKNN_CPU_PREPROCESS_ENV = os.getenv("RKNN_CPU_PREPROCESS")
RKNN_PREPROCESS_BACKEND = os.getenv("RKNN_PREPROCESS_BACKEND", "python_cpu" if RKNN_CPU_PREPROCESS_ENV == "1" else "cpp_remap").lower()
RKNN_TIMING_LOG_EVERY = int(os.getenv("RKNN_TIMING_LOG_EVERY", "20"))
RKNN_STAGE_TIMING_LOG_EVERY = int(os.getenv("RKNN_STAGE_TIMING_LOG_EVERY", "0"))
RKNN_CPP_PACK = os.getenv("RKNN_CPP_PACK", "0") != "0"
RKNN_VISION_OUTPUT_ABS_LIMIT = float(os.getenv("RKNN_VISION_OUTPUT_ABS_LIMIT", "1000000"))
RKNN_POLICY_OUTPUT_ABS_LIMIT = float(os.getenv("RKNN_POLICY_OUTPUT_ABS_LIMIT", "1000000"))
RKNN_DUPLICATE_CURRENT_FRAME = os.getenv("RKNN_DUPLICATE_CURRENT_FRAME", "0") != "0"
RKNN_CALIB_DUMP_DIR = os.getenv("RKNN_CALIB_DUMP_DIR", "")
RKNN_CALIB_DUMP_EVERY = max(1, int(os.getenv("RKNN_CALIB_DUMP_EVERY", "1")))
RKNN_CALIB_DUMP_LIMIT = max(0, int(os.getenv("RKNN_CALIB_DUMP_LIMIT", "0")))
RKNN_DISABLE_GC = os.getenv("RKNN_DISABLE_GC", "1" if USE_RKNN else "0") != "0"
RKNN_GC_COLLECT_EVERY = max(0, int(os.getenv("RKNN_GC_COLLECT_EVERY", "0")))

if RKNN_DISABLE_GC:
  gc.collect()
  gc.disable()

VISION_PKL_PATH = Path(__file__).parent / 'models/driving_vision_tinygrad.pkl'
POLICY_PKL_PATH = Path(__file__).parent / 'models/driving_policy_tinygrad.pkl'
VISION_METADATA_PATH = Path(__file__).parent / 'models/driving_vision_metadata.pkl'
POLICY_METADATA_PATH = Path(__file__).parent / 'models/driving_policy_metadata.pkl'
def model_path_from_env(env_name: str, default_name: str) -> Path:
  raw_path = os.getenv(env_name, "")
  if raw_path:
    path = Path(raw_path)
    return path if path.is_absolute() else Path(__file__).parent / "models" / path
  return Path(__file__).parent / "models" / default_name


VISION_RKNN_PATH = model_path_from_env("MODELD_VISION_RKNN_PATH", "driving_vision_rk3588.rknn")
POLICY_RKNN_PATH = model_path_from_env("MODELD_POLICY_RKNN_PATH", "driving_policy_rk3588.rknn")

TICI_REPLAY_FCAM = CameraConfig(1928, 1208, 2648.0)


def replay_road_camera_config(sensor: str, stream_width: int, stream_height: int) -> CameraConfig | None:
  if stream_width == TICI_REPLAY_FCAM.width and stream_height == TICI_REPLAY_FCAM.height and sensor in ("ar0231", "ox03c10"):
    return TICI_REPLAY_FCAM
  return None


def set_if_capnp_field(msg: Any, field: str, value: Any) -> None:
  try:
    setattr(msg, field, value)
  except AttributeError:
    pass


class RKNNModelRuntime:
  def __init__(self):
    if TICI:
      raise RuntimeError("RKNN backend is only expected on RK3588, not TICI")
    if RKNN_VISION_LAYOUT not in ("nchw", "nhwc"):
      raise RuntimeError(f"unsupported RKNN_VISION_LAYOUT={RKNN_VISION_LAYOUT}")
    if RKNN_INPUT_DTYPE not in ("float16", "float32", "uint8"):
      raise RuntimeError(f"unsupported RKNN_INPUT_DTYPE={RKNN_INPUT_DTYPE}")
    if RKNN_PREPROCESS_BACKEND not in ("opencl", "cpp", "cpp_remap", "python_cpu"):
      raise RuntimeError(f"unsupported RKNN_PREPROCESS_BACKEND={RKNN_PREPROCESS_BACKEND}")

    from rknnlite.api import RKNNLite

    self.RKNNLite = RKNNLite
    self.vision = self._load_model("vision", VISION_RKNN_PATH, RKNN_VISION_CORE)
    self.policy = self._load_model("policy", POLICY_RKNN_PATH, RKNN_POLICY_CORE)
    self.vision_nhwc_buffers: dict[str, np.ndarray] = {}
    self.policy_float16_inputs: dict[str, np.ndarray] = {}
    self.last_stage_times: dict[str, float] = {}
    self.cpp_pack_unavailable_logged = False
    # Pre-allocated output copy buffers — sized lazily on first inference to avoid
    # depending on metadata at RKNNModelRuntime init time.
    self._vision_out_buf: np.ndarray | None = None
    self._policy_out_buf: np.ndarray | None = None
    cloudlog.warning(
      "RKNN modeld backend ready: vision=%s core=%s layout=%s policy=%s core=%s dtype=%s preprocess=%s",
      VISION_RKNN_PATH, RKNN_VISION_CORE, RKNN_VISION_LAYOUT,
      POLICY_RKNN_PATH, RKNN_POLICY_CORE, RKNN_INPUT_DTYPE, RKNN_PREPROCESS_BACKEND,
    )

  def _core_mask(self, name: str) -> int:
    if not hasattr(self.RKNNLite, name):
      raise RuntimeError(f"RKNNLite has no core mask {name}")
    return getattr(self.RKNNLite, name)

  def _load_model(self, name: str, path: Path, core: str) -> Any:
    if not path.exists():
      raise RuntimeError(f"{name} RKNN model missing: {path}")

    rknn = self.RKNNLite()
    ret = rknn.load_rknn(str(path.resolve()))
    if ret != 0:
      raise RuntimeError(f"{name} load_rknn failed ret={ret}: {path}")
    ret = rknn.init_runtime(core_mask=self._core_mask(core))
    if ret != 0:
      rknn.release()
      raise RuntimeError(f"{name} init_runtime failed ret={ret} core={core}: {path}")
    return rknn

  def _cast_input(self, arr: np.ndarray) -> np.ndarray:
    if RKNN_INPUT_DTYPE == "float16":
      return arr.astype(np.float16)
    if RKNN_INPUT_DTYPE == "float32":
      return arr.astype(np.float32)
    return arr.astype(np.uint8)

  def run_vision(self, vision_inputs: dict[str, np.ndarray]) -> tuple[np.ndarray, float]:
    stage_times = {}
    t_cast0 = time.perf_counter()
    kwargs = {}
    input_key = "input_imgs" if "input_imgs" in vision_inputs else "img"
    big_input_key = "big_input_imgs" if "big_input_imgs" in vision_inputs else "big_img"
    if RKNN_VISION_LAYOUT == "nhwc" and RKNN_INPUT_DTYPE == "float16":
      input_imgs = self._to_nhwc_float16(input_key, vision_inputs[input_key])
      big_input_imgs = self._to_nhwc_float16(big_input_key, vision_inputs[big_input_key])
      kwargs["data_format"] = "nhwc"
    else:
      input_imgs = self._cast_input(vision_inputs[input_key])
      big_input_imgs = self._cast_input(vision_inputs[big_input_key])
      if RKNN_VISION_LAYOUT == "nhwc":
        input_imgs = np.ascontiguousarray(np.transpose(input_imgs, (0, 2, 3, 1)))
        big_input_imgs = np.ascontiguousarray(np.transpose(big_input_imgs, (0, 2, 3, 1)))
        kwargs["data_format"] = "nhwc"
    stage_times["vision_input_pack"] = time.perf_counter() - t_cast0

    t0 = time.perf_counter()
    # inputs_pass_through=1: skip RKNN internal copy — safe because input_imgs and
    # big_input_imgs point to persistent pre-allocated vision_nhwc_buffers that
    # outlive this call. Only valid for the nhwc+fp16 path; the else-branch above
    # creates temporaries so it keeps the default copy mode.
    if RKNN_VISION_LAYOUT == "nhwc" and RKNN_INPUT_DTYPE == "float16":
      kwargs["inputs_pass_through"] = [1, 1]
    outputs = self.vision.inference(inputs=[input_imgs, big_input_imgs], **kwargs)
    elapsed = time.perf_counter() - t0
    t_out0 = time.perf_counter()
    raw = np.asarray(outputs[0]).reshape(-1)
    if self._vision_out_buf is None or self._vision_out_buf.shape != raw.shape:
      self._vision_out_buf = np.empty(raw.shape, dtype=np.float32)
    np.copyto(self._vision_out_buf, raw, casting="unsafe")
    output = self._vision_out_buf
    stage_times["vision_output_copy"] = time.perf_counter() - t_out0
    self.last_stage_times = stage_times
    return output, elapsed

  def _to_nhwc_float16(self, name: str, arr: np.ndarray) -> np.ndarray:
    src = np.transpose(arr, (0, 2, 3, 1))
    out = self.vision_nhwc_buffers.get(name)
    if out is None or out.shape != src.shape:
      out = np.empty(src.shape, dtype=np.float16)
      self.vision_nhwc_buffers[name] = out
    if RKNN_CPP_PACK and arr.dtype == np.uint8 and arr.flags.c_contiguous and pack_nchw_u8_to_nhwc_fp16_into is not None:
      return pack_nchw_u8_to_nhwc_fp16_into(arr, out)
    if RKNN_CPP_PACK and pack_nchw_u8_to_nhwc_fp16_into is None and not self.cpp_pack_unavailable_logged:
      cloudlog.warning("RKNN_CPP_PACK requested but commonmodel_pyx lacks C++ pack helper; using Python copy pack")
      self.cpp_pack_unavailable_logged = True
    np.copyto(out, src, casting="unsafe")
    return out

  def run_policy(self, numpy_inputs: dict[str, np.ndarray]) -> tuple[np.ndarray, float]:
    t_cast0 = time.perf_counter()
    if "desire_pulse" in numpy_inputs:
      input_names = ["desire_pulse", "traffic_convention", "features_buffer"]
    else:
      input_names = ["desire", "traffic_convention", "lateral_control_params", "prev_desired_curv", "features_buffer"]
    inputs = [self._policy_float16(name, numpy_inputs[name]) for name in input_names]
    self.last_stage_times["policy_input_pack"] = time.perf_counter() - t_cast0
    t0 = time.perf_counter()
    # inputs_pass_through=1: skip RKNN internal copy — safe because policy_float16_inputs
    # are persistent pre-allocated buffers that outlive this call.
    outputs = self.policy.inference(inputs=inputs, inputs_pass_through=[1] * len(inputs))
    elapsed = time.perf_counter() - t0
    t_out0 = time.perf_counter()
    raw = np.asarray(outputs[0]).reshape(-1)
    if self._policy_out_buf is None or self._policy_out_buf.shape != raw.shape:
      self._policy_out_buf = np.empty(raw.shape, dtype=np.float32)
    np.copyto(self._policy_out_buf, raw, casting="unsafe")
    output = self._policy_out_buf
    self.last_stage_times["policy_output_copy"] = time.perf_counter() - t_out0
    return output, elapsed

  def _policy_float16(self, name: str, arr: np.ndarray) -> np.ndarray:
    out = self.policy_float16_inputs.get(name)
    if out is None or out.shape != arr.shape:
      out = np.empty(arr.shape, dtype=np.float16)
      self.policy_float16_inputs[name] = out
    np.copyto(out, arr, casting="unsafe")
    return out

  def release(self) -> None:
    self.vision.release()
    self.policy.release()


def vipc_nv12_to_6ch(buf: VisionBuf) -> np.ndarray:
  import cv2

  raw = np.asarray(buf.data, dtype=np.uint8)
  nv12 = raw.reshape((raw.size // buf.stride, buf.stride))[:buf.height * 3 // 2, :buf.width]
  bgr = cv2.cvtColor(nv12, cv2.COLOR_YUV2BGR_NV12)
  resized = cv2.resize(bgr, (512, 256), interpolation=cv2.INTER_AREA)
  i420 = cv2.cvtColor(resized, cv2.COLOR_BGR2YUV_I420)
  return np.concatenate([
    i420[0:256:2, 0::2],
    i420[1:256:2, 0::2],
    i420[0:256:2, 1::2],
    i420[1:256:2, 1::2],
    i420[256:320].reshape((128, 256)),
    i420[320:384].reshape((128, 256)),
  ], axis=0).reshape((6, 128, 256))


def vipc_to_rknn_vision_input(buf: VisionBuf) -> np.ndarray:
  current = vipc_nv12_to_6ch(buf)
  return np.concatenate([current, current], axis=0).reshape((1, 12, 128, 256))

class FrameMeta:
  frame_id: int = 0
  timestamp_sof: int = 0
  timestamp_eof: int = 0

  def __init__(self, vipc=None):
    if vipc is not None:
      self.frame_id, self.timestamp_sof, self.timestamp_eof = vipc.frame_id, vipc.timestamp_sof, vipc.timestamp_eof


def log_imx415_latency(stage: str, frame_id: int, camera_ts_ns: int, event_ts_ns: int, **fields):
  if not IMX415_LATENCY_LOG or frame_id % IMX415_LATENCY_LOG_EVERY != 0:
    return
  age_ms = (event_ts_ns - camera_ts_ns) / 1e6 if camera_ts_ns else -1.0
  extra = " ".join(f"{k}={v}" for k, v in fields.items())
  print(
    f"IMX415_LATENCY {stage} frame={frame_id} "
    f"camera_ts_ns={camera_ts_ns} event_ns={event_ts_ns} age_ms={age_ms:.3f}"
    + (f" {extra}" if extra else ""),
    flush=True,
  )

class ModelState:
  frames: dict[str, DrivingModelFrame]
  inputs: dict[str, np.ndarray]
  output: np.ndarray
  prev_desire: np.ndarray  # for tracking the rising edge of the pulse

  def __init__(self, context: CLContext):
    self.use_rknn = USE_RKNN
    self.tinygrad_available = False
    self.rknn: RKNNModelRuntime | None = None
    self.rknn_run_count = 0
    self.last_rknn_vision_time = 0.0
    self.last_rknn_policy_time = 0.0
    self.last_rknn_preprocess_time = 0.0
    self.last_rknn_stage_times: dict[str, float] = {}
    frame_temporal_skip = 0 if self.use_rknn and RKNN_DUPLICATE_CURRENT_FRAME else ModelConstants.TEMPORAL_SKIP
    self.frames = {
      'input_imgs': DrivingModelFrame(context, frame_temporal_skip),
      'big_input_imgs': DrivingModelFrame(context, frame_temporal_skip)
    }
    if self.use_rknn and RKNN_DUPLICATE_CURRENT_FRAME:
      cloudlog.warning("RKNN smoke mode: duplicating current frame for both vision inputs to bypass RK OpenCL history shift")
    self.prev_desire = np.zeros(ModelConstants.DESIRE_LEN, dtype=np.float32)

    self.full_features_buffer = np.zeros((1, ModelConstants.FULL_HISTORY_BUFFER_LEN,  ModelConstants.FEATURE_LEN), dtype=np.float32)
    self.full_desire = np.zeros((1, ModelConstants.FULL_HISTORY_BUFFER_LEN, ModelConstants.DESIRE_LEN), dtype=np.float32)
    self.full_prev_desired_curv = np.zeros((1, ModelConstants.FULL_HISTORY_BUFFER_LEN, ModelConstants.PREV_DESIRED_CURV_LEN), dtype=np.float32)
    self.temporal_idxs = slice(-1-(ModelConstants.TEMPORAL_SKIP*(ModelConstants.INPUT_HISTORY_BUFFER_LEN-1)), None, ModelConstants.TEMPORAL_SKIP)

    # policy inputs
    self.numpy_inputs = {
      'desire': np.zeros((1, ModelConstants.INPUT_HISTORY_BUFFER_LEN, ModelConstants.DESIRE_LEN), dtype=np.float32),
      'traffic_convention': np.zeros((1, ModelConstants.TRAFFIC_CONVENTION_LEN), dtype=np.float32),
      'lateral_control_params': np.zeros((1, ModelConstants.LATERAL_CONTROL_PARAMS_LEN), dtype=np.float32),
      'prev_desired_curv': np.zeros((1, ModelConstants.INPUT_HISTORY_BUFFER_LEN, ModelConstants.PREV_DESIRED_CURV_LEN), dtype=np.float32),
      'features_buffer': np.zeros((1, ModelConstants.INPUT_HISTORY_BUFFER_LEN,  ModelConstants.FEATURE_LEN), dtype=np.float32),
    }

    with open(VISION_METADATA_PATH, 'rb') as f:
      vision_metadata = pickle.load(f)
      self.vision_input_shapes =  vision_metadata['input_shapes']
      self.vision_output_slices = vision_metadata['output_slices']
      vision_output_size = vision_metadata['output_shapes']['outputs'][1]
      self.vision_input_key = "input_imgs" if "input_imgs" in self.vision_input_shapes else "img"
      self.vision_big_input_key = "big_input_imgs" if "big_input_imgs" in self.vision_input_shapes else "big_img"

    with open(POLICY_METADATA_PATH, 'rb') as f:
      policy_metadata = pickle.load(f)
      self.policy_input_shapes =  policy_metadata['input_shapes']
      self.policy_output_slices = policy_metadata['output_slices']
      policy_output_size = policy_metadata['output_shapes']['outputs'][1]
      self.policy_uses_desire_pulse = "desire_pulse" in self.policy_input_shapes
    if self.policy_uses_desire_pulse:
      self.numpy_inputs['desire_pulse'] = np.zeros(self.policy_input_shapes['desire_pulse'], dtype=np.float32)

    # img buffers are managed in openCL transform code
    self.vision_numpy_inputs: dict[str, np.ndarray] = {}
    self.vision_inputs: dict[str, Tensor] = {}
    self.vision_output = np.zeros(vision_output_size, dtype=np.float32)
    self.policy_inputs: dict[str, Tensor] = {}
    self.policy_output = np.zeros(policy_output_size, dtype=np.float32)
    self.parser = Parser()
    self.rknn_split_parser = Parser(ignore_missing=True)
    self.calib_dump_dir = Path(RKNN_CALIB_DUMP_DIR).expanduser() if RKNN_CALIB_DUMP_DIR else None
    self.calib_dump_seen = 0
    self.calib_dump_count = 0
    self.calib_dump_next_idx = 1
    if self.calib_dump_dir is not None:
      self.calib_dump_dir.mkdir(parents=True, exist_ok=True)
      existing = [int(p.stem.rsplit("_", 1)[-1]) for p in self.calib_dump_dir.glob("input_imgs_*.npy") if p.stem.rsplit("_", 1)[-1].isdigit()]
      self.calib_dump_next_idx = max(existing, default=0) + 1
      cloudlog.warning("RKNN calibration dump enabled: dir=%s every=%d limit=%d next_idx=%d",
                       self.calib_dump_dir, RKNN_CALIB_DUMP_EVERY, RKNN_CALIB_DUMP_LIMIT, self.calib_dump_next_idx)

    need_tinygrad = not self.use_rknn or RKNN_TINYGRAD_FALLBACK
    if need_tinygrad:
      try:
        self.policy_inputs = {k: Tensor(v, device='NPY').realize() for k,v in self.numpy_inputs.items()}
        with open(VISION_PKL_PATH, "rb") as f:
          self.vision_run = pickle.load(f)
        with open(POLICY_PKL_PATH, "rb") as f:
          self.policy_run = pickle.load(f)
        self.tinygrad_available = True
      except FileNotFoundError:
        if not self.use_rknn:
          raise
        cloudlog.exception("tinygrad model files missing; RKNN backend will run without tinygrad fallback")

    if self.use_rknn:
      try:
        self.rknn = RKNNModelRuntime()
      except Exception:
        if not self.tinygrad_available:
          raise
        cloudlog.exception("RKNN backend init failed; falling back to tinygrad")
        self.use_rknn = False

  def slice_outputs(self, model_outputs: np.ndarray, output_slices: dict[str, slice]) -> dict[str, np.ndarray]:
    parsed_model_outputs = {k: model_outputs[np.newaxis, v] for k,v in output_slices.items()}
    return parsed_model_outputs

  def check_model_output(self, name: str, output: np.ndarray, abs_limit: float) -> None:
    if output.size == 0:
      raise RuntimeError(f"{name} RKNN output is empty")
    finite = np.isfinite(output)
    if not finite.all():
      raise RuntimeError(f"{name} RKNN output has non-finite values finite_ratio={float(finite.mean()):.6f}")
    max_abs = float(np.max(np.abs(output)))
    if max_abs > abs_limit:
      raise RuntimeError(f"{name} RKNN output max_abs={max_abs:.6g} exceeds limit={abs_limit:.6g}")

  def maybe_dump_calibration_sample(self) -> None:
    if self.calib_dump_dir is None:
      return
    if RKNN_CALIB_DUMP_LIMIT and self.calib_dump_count >= RKNN_CALIB_DUMP_LIMIT:
      return
    self.calib_dump_seen += 1
    if self.calib_dump_seen % RKNN_CALIB_DUMP_EVERY != 0:
      return

    idx = self.calib_dump_next_idx
    vision_names = (self.vision_input_key, self.vision_big_input_key)
    policy_names = ("desire_pulse", "traffic_convention", "features_buffer") if self.policy_uses_desire_pulse else (
      "desire", "traffic_convention", "lateral_control_params", "prev_desired_curv", "features_buffer")
    for name in vision_names:
      np.save(self.calib_dump_dir / f"{name}_{idx}.npy", np.ascontiguousarray(self.vision_numpy_inputs[name]))
    for name in policy_names:
      np.save(self.calib_dump_dir / f"{name}_{idx}.npy", np.ascontiguousarray(self.numpy_inputs[name]))

    with open(self.calib_dump_dir / "vision_dataset.txt", "a", encoding="utf-8") as f:
      f.write(f"{self.vision_input_key}_{idx}.npy {self.vision_big_input_key}_{idx}.npy\n")
    with open(self.calib_dump_dir / "policy_dataset.txt", "a", encoding="utf-8") as f:
      f.write(" ".join(f"{name}_{idx}.npy" for name in policy_names) + "\n")
    self.calib_dump_count += 1
    self.calib_dump_next_idx += 1
    if idx == 1 or idx % 50 == 0:
      cloudlog.warning("RKNN calibration dumped sample=%d dir=%s", idx, self.calib_dump_dir)

  def run_tinygrad(self) -> dict[str, np.ndarray]:
    if not self.tinygrad_available:
      raise RuntimeError("tinygrad fallback is unavailable")

    self.vision_output = self.vision_run(**self.vision_inputs).numpy().flatten()
    vision_outputs_dict = self.parser.parse_vision_outputs(self.slice_outputs(self.vision_output, self.vision_output_slices))

    self.full_features_buffer[0,:-1] = self.full_features_buffer[0,1:]
    self.full_features_buffer[0,-1] = vision_outputs_dict['hidden_state'][0, :]
    self.numpy_inputs['features_buffer'][:] = self.full_features_buffer[0, self.temporal_idxs]

    self.policy_output = self.policy_run(**self.policy_inputs).numpy().flatten()
    policy_outputs_dict = self.parser.parse_policy_outputs(self.slice_outputs(self.policy_output, self.policy_output_slices))

    # TODO model only uses last value now
    self.full_prev_desired_curv[0,:-1] = self.full_prev_desired_curv[0,1:]
    self.full_prev_desired_curv[0,-1,:] = policy_outputs_dict['desired_curvature'][0, :]
    self.numpy_inputs['prev_desired_curv'][:] = self.full_prev_desired_curv[0, self.temporal_idxs]

    return {**vision_outputs_dict, **policy_outputs_dict}

  def run_rknn(self) -> dict[str, np.ndarray]:
    if self.rknn is None:
      raise RuntimeError("RKNN backend is not initialized")

    vision_output, vision_time = self.rknn.run_vision(self.vision_numpy_inputs)
    self.last_rknn_vision_time = vision_time
    self.check_model_output("vision", vision_output, RKNN_VISION_OUTPUT_ABS_LIMIT)
    self.vision_output = vision_output
    stage_times = dict(self.rknn.last_stage_times)
    t_vision_parse0 = time.perf_counter()
    vision_outputs_dict = self.parser.parse_vision_outputs(self.slice_outputs(self.vision_output, self.vision_output_slices))
    vision_outputs_dict = self.rknn_split_parser.parse_policy_outputs(vision_outputs_dict)
    stage_times["vision_parse"] = time.perf_counter() - t_vision_parse0

    t_feature0 = time.perf_counter()
    self.full_features_buffer[0,:-1] = self.full_features_buffer[0,1:]
    self.full_features_buffer[0,-1] = vision_outputs_dict['hidden_state'][0, :]
    self.numpy_inputs['features_buffer'][:] = self.full_features_buffer[0, self.temporal_idxs]
    self.maybe_dump_calibration_sample()
    stage_times["feature_buffer_update"] = time.perf_counter() - t_feature0

    policy_output, policy_time = self.rknn.run_policy(self.numpy_inputs)
    self.last_rknn_policy_time = policy_time
    stage_times.update(self.rknn.last_stage_times)
    self.check_model_output("policy", policy_output, RKNN_POLICY_OUTPUT_ABS_LIMIT)
    self.policy_output = policy_output
    t_policy_parse0 = time.perf_counter()
    policy_outputs_dict = self.parse_rknn_policy_outputs(self.slice_outputs(self.policy_output, self.policy_output_slices))
    stage_times["policy_parse"] = time.perf_counter() - t_policy_parse0

    # TODO model only uses last value now
    t_curv0 = time.perf_counter()
    self.full_prev_desired_curv[0,:-1] = self.full_prev_desired_curv[0,1:]
    self.full_prev_desired_curv[0,-1,:] = policy_outputs_dict['desired_curvature'][0, :]
    self.numpy_inputs['prev_desired_curv'][:] = self.full_prev_desired_curv[0, self.temporal_idxs]
    stage_times["prev_curv_update"] = time.perf_counter() - t_curv0
    self.last_rknn_stage_times = stage_times

    self.rknn_run_count += 1
    if self.rknn_run_count == 1 or (RKNN_TIMING_LOG_EVERY > 0 and self.rknn_run_count % RKNN_TIMING_LOG_EVERY == 0):
      cloudlog.warning(
        "RKNN modeld timing run=%d vision_ms=%.3f policy_ms=%.3f layout=%s vision_core=%s policy_core=%s",
        self.rknn_run_count, vision_time * 1000.0, policy_time * 1000.0,
        RKNN_VISION_LAYOUT, RKNN_VISION_CORE, RKNN_POLICY_CORE,
      )
    if RKNN_STAGE_TIMING_LOG_EVERY > 0 and (self.rknn_run_count == 1 or self.rknn_run_count % RKNN_STAGE_TIMING_LOG_EVERY == 0):
      timing_msg = " ".join(f"{name}_ms={elapsed * 1000.0:.3f}" for name, elapsed in sorted(stage_times.items()))
      cloudlog.warning("RKNN stage timing run=%d %s", self.rknn_run_count, timing_msg)

    return {**vision_outputs_dict, **policy_outputs_dict}

  def parse_rknn_policy_outputs(self, raw_outputs: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    if "lane_lines" in raw_outputs or "road_edges" in raw_outputs or "lead" in raw_outputs:
      return self.rknn_split_parser.parse_policy_outputs(raw_outputs)

    self.rknn_split_parser.parse_mdn('plan', raw_outputs, in_N=0, out_N=0,
                                     out_shape=(ModelConstants.IDX_N, ModelConstants.PLAN_WIDTH))
    self.rknn_split_parser.parse_categorical_crossentropy('desire_state', raw_outputs,
                                                          out_shape=(ModelConstants.DESIRE_PRED_WIDTH,))
    self.rknn_split_parser.parse_mdn('desired_curvature', raw_outputs, in_N=0, out_N=0,
                                     out_shape=(ModelConstants.DESIRED_CURV_WIDTH,))
    return raw_outputs

  def run(self, buf: VisionBuf, wbuf: VisionBuf, transform: np.ndarray, transform_wide: np.ndarray,
                inputs: dict[str, np.ndarray], prepare_only: bool) -> dict[str, np.ndarray] | None:
    # Model decides when action is completed, so desire input is just a pulse triggered on rising edge
    inputs['desire'][0] = 0
    new_desire = np.where(inputs['desire'] - self.prev_desire > .99, inputs['desire'], 0)
    self.prev_desire[:] = inputs['desire']

    self.full_desire[0,:-1] = self.full_desire[0,1:]
    self.full_desire[0,-1] = new_desire
    self.numpy_inputs['desire'][:] = self.full_desire.reshape((1,ModelConstants.INPUT_HISTORY_BUFFER_LEN,ModelConstants.TEMPORAL_SKIP,-1)).max(axis=2)
    if self.policy_uses_desire_pulse:
      self.numpy_inputs['desire_pulse'][:] = self.numpy_inputs['desire']

    self.numpy_inputs['traffic_convention'][:] = inputs['traffic_convention']
    self.numpy_inputs['lateral_control_params'][:] = inputs['lateral_control_params']
    if self.use_rknn and RKNN_PREPROCESS_BACKEND == "python_cpu":
      self.vision_numpy_inputs[self.vision_input_key] = vipc_to_rknn_vision_input(buf)
      self.vision_numpy_inputs[self.vision_big_input_key] = vipc_to_rknn_vision_input(wbuf)
      if prepare_only:
        return None
      try:
        combined_outputs_dict = self.run_rknn()
      except Exception:
        if not self.tinygrad_available or not RKNN_TINYGRAD_FALLBACK:
          raise
        cloudlog.exception("RKNN CPU-preprocess run failed; falling back to tinygrad for this frame")
        combined_outputs_dict = self.run_tinygrad()
      if SEND_RAW_PRED:
        combined_outputs_dict['raw_pred'] = np.concatenate([self.vision_output.copy(), self.policy_output.copy()])
      return combined_outputs_dict

    if self.use_rknn and RKNN_PREPROCESS_BACKEND == "cpp":
      t_preprocess0 = time.perf_counter()
      self.vision_numpy_inputs[self.vision_input_key] = self.frames['input_imgs'].prepare_cpu(buf, transform.flatten()).reshape(self.vision_input_shapes[self.vision_input_key])
      self.vision_numpy_inputs[self.vision_big_input_key] = self.frames['big_input_imgs'].prepare_cpu(wbuf, transform_wide.flatten()).reshape(self.vision_input_shapes[self.vision_big_input_key])
      preprocess_time = time.perf_counter() - t_preprocess0
      self.last_rknn_preprocess_time = preprocess_time
      if prepare_only:
        return None
      try:
        combined_outputs_dict = self.run_rknn()
        if self.rknn_run_count == 1 or (RKNN_TIMING_LOG_EVERY > 0 and self.rknn_run_count % RKNN_TIMING_LOG_EVERY == 0):
          cloudlog.warning("RKNN C++ preprocess timing run=%d preprocess_ms=%.3f", self.rknn_run_count, preprocess_time * 1000.0)
      except Exception:
        if not self.tinygrad_available or not RKNN_TINYGRAD_FALLBACK:
          raise
        cloudlog.exception("RKNN C++ preprocess run failed; falling back to tinygrad for this frame")
        combined_outputs_dict = self.run_tinygrad()
      if SEND_RAW_PRED:
        combined_outputs_dict['raw_pred'] = np.concatenate([self.vision_output.copy(), self.policy_output.copy()])
      return combined_outputs_dict

    if self.use_rknn and RKNN_PREPROCESS_BACKEND == "cpp_remap":
      t_preprocess0 = time.perf_counter()
      self.vision_numpy_inputs[self.vision_input_key] = self.frames['input_imgs'].prepare_cpu_remap(buf, transform.flatten()).reshape(self.vision_input_shapes[self.vision_input_key])
      self.vision_numpy_inputs[self.vision_big_input_key] = self.frames['big_input_imgs'].prepare_cpu_remap(wbuf, transform_wide.flatten()).reshape(self.vision_input_shapes[self.vision_big_input_key])
      preprocess_time = time.perf_counter() - t_preprocess0
      self.last_rknn_preprocess_time = preprocess_time
      if prepare_only:
        return None
      try:
        combined_outputs_dict = self.run_rknn()
        if self.rknn_run_count == 1 or (RKNN_TIMING_LOG_EVERY > 0 and self.rknn_run_count % RKNN_TIMING_LOG_EVERY == 0):
          cloudlog.warning("RKNN C++ remap preprocess timing run=%d preprocess_ms=%.3f", self.rknn_run_count, preprocess_time * 1000.0)
      except Exception:
        if not self.tinygrad_available or not RKNN_TINYGRAD_FALLBACK:
          raise
        cloudlog.exception("RKNN C++ remap preprocess run failed; falling back to tinygrad for this frame")
        combined_outputs_dict = self.run_tinygrad()
      if SEND_RAW_PRED:
        combined_outputs_dict['raw_pred'] = np.concatenate([self.vision_output.copy(), self.policy_output.copy()])
      return combined_outputs_dict

    # Use model-specific input key names (may be 'img'/'big_img' for older models
    # or 'input_imgs'/'big_input_imgs' for current models). Hardcoding 'input_imgs'
    # here caused KeyError when running with models that use the 'img' naming scheme.
    imgs_cl = {
      self.vision_input_key: self.frames['input_imgs'].prepare(buf, transform.flatten()),
      self.vision_big_input_key: self.frames['big_input_imgs'].prepare(wbuf, transform_wide.flatten()),
    }
    _frame_keys = [(self.vision_input_key, 'input_imgs'), (self.vision_big_input_key, 'big_input_imgs')]

    if TICI:
      # The imgs tensors are backed by opencl memory, only need init once
      for vipc_key, _frame_key in _frame_keys:
        if vipc_key not in self.vision_inputs:
          self.vision_inputs[vipc_key] = qcom_tensor_from_opencl_address(imgs_cl[vipc_key].mem_address, self.vision_input_shapes[vipc_key], dtype=dtypes.uint8)
    else:
      for vipc_key, frame_key in _frame_keys:
        frame_input = self.frames[frame_key].buffer_from_cl(imgs_cl[vipc_key]).reshape(self.vision_input_shapes[vipc_key])
        self.vision_numpy_inputs[vipc_key] = frame_input
        if self.tinygrad_available:
          self.vision_inputs[vipc_key] = Tensor(frame_input, dtype=dtypes.uint8).realize()

    if prepare_only:
      return None

    if self.use_rknn:
      features_backup = self.full_features_buffer.copy()
      prev_curv_backup = self.full_prev_desired_curv.copy()
      try:
        combined_outputs_dict = self.run_rknn()
      except Exception:
        self.full_features_buffer[:] = features_backup
        self.full_prev_desired_curv[:] = prev_curv_backup
        self.numpy_inputs['features_buffer'][:] = self.full_features_buffer[0, self.temporal_idxs]
        self.numpy_inputs['prev_desired_curv'][:] = self.full_prev_desired_curv[0, self.temporal_idxs]
        if not self.tinygrad_available or not RKNN_TINYGRAD_FALLBACK:
          raise
        cloudlog.exception("RKNN modeld run failed; falling back to tinygrad for this frame")
        combined_outputs_dict = self.run_tinygrad()
    else:
      combined_outputs_dict = self.run_tinygrad()

    if SEND_RAW_PRED:
      combined_outputs_dict['raw_pred'] = np.concatenate([self.vision_output.copy(), self.policy_output.copy()])

    return combined_outputs_dict


def main(demo=False):
  cloudlog.warning("modeld init")

  sentry.set_tag("daemon", PROCESS_NAME)
  cloudlog.bind(daemon=PROCESS_NAME)
  setproctitle(PROCESS_NAME)
  config_realtime_process(7, 54)

  cloudlog.warning("setting up CL context")
  cl_context = CLContext()
  cloudlog.warning("CL context ready; loading model")
  model = ModelState(cl_context)
  cloudlog.warning("models loaded, modeld starting")

  # visionipc clients
  while True:
    available_streams = VisionIpcClient.available_streams("camerad", block=False)
    if available_streams:
      use_extra_client = VisionStreamType.VISION_STREAM_WIDE_ROAD in available_streams and VisionStreamType.VISION_STREAM_ROAD in available_streams
      main_wide_camera = VisionStreamType.VISION_STREAM_ROAD not in available_streams
      break
    time.sleep(.1)

  vipc_client_main_stream = VisionStreamType.VISION_STREAM_WIDE_ROAD if main_wide_camera else VisionStreamType.VISION_STREAM_ROAD
  vipc_client_main = VisionIpcClient("camerad", vipc_client_main_stream, True, cl_context)
  vipc_client_extra = VisionIpcClient("camerad", VisionStreamType.VISION_STREAM_WIDE_ROAD, False, cl_context)
  cloudlog.warning(f"vision stream set up, main_wide_camera: {main_wide_camera}, use_extra_client: {use_extra_client}")

  while not vipc_client_main.connect(False):
    time.sleep(0.1)
  while use_extra_client and not vipc_client_extra.connect(False):
    time.sleep(0.1)

  cloudlog.warning(f"connected main cam with buffer size: {vipc_client_main.buffer_len} ({vipc_client_main.width} x {vipc_client_main.height})")
  if use_extra_client:
    cloudlog.warning(f"connected extra cam with buffer size: {vipc_client_extra.buffer_len} ({vipc_client_extra.width} x {vipc_client_extra.height})")

  # messaging
  pm = PubMaster(["modelV2", "drivingModelData", "cameraOdometry"])
  sm = SubMaster(["deviceState", "carState", "roadCameraState", "liveCalibration", "driverMonitoringState", "carControl"])

  publish_state = PublishState()
  params = Params()

  # setup filter to track dropped frames
  frame_dropped_filter = FirstOrderFilter(0., 10., 1. / ModelConstants.MODEL_FREQ)
  frame_id = 0
  last_vipc_frame_id = 0
  run_count = 0

  model_transform_main = np.zeros((3, 3), dtype=np.float32)
  model_transform_extra = np.zeros((3, 3), dtype=np.float32)
  live_calib_seen = False
  replay_intrinsics_logged = False
  buf_main, buf_extra = None, None
  meta_main = FrameMeta()
  meta_extra = FrameMeta()


  if demo:
    CP = car.CarParams.new_message()
    CP.brand = "mock"
    CP.steerActuatorDelay = 0.1
  else:
    CP = messaging.log_from_bytes(params.get("CarParams", block=True), car.CarParams)
  cloudlog.warning("modeld got CarParams: %s", CP.brand)

  # TODO this needs more thought, use .2s extra for now to estimate other delays
  steer_delay = CP.steerActuatorDelay + .3

  DH = DesireHelper()

  while True:
    # Keep receiving frames until we are at least 1 frame ahead of previous extra frame
    modeld_receive_ns = time.monotonic_ns()
    while meta_main.timestamp_sof < meta_extra.timestamp_sof + 25000000:
      buf_main = vipc_client_main.recv()
      modeld_receive_ns = time.monotonic_ns()
      meta_main = FrameMeta(vipc_client_main)
      if buf_main is None:
        break

    if buf_main is None:
      cloudlog.debug("vipc_client_main no frame")
      continue
    if getattr(buf_main, "external_fd", False):
      cloudlog.error("modeld cannot consume fd-only external VisionIPC buffers yet; use copy-first camerad for model overlays")
      time.sleep(0.1)
      continue
    log_imx415_latency("modeld_receive", meta_main.frame_id, meta_main.timestamp_eof, modeld_receive_ns)

    if use_extra_client:
      # Keep receiving extra frames until frame id matches main camera
      while True:
        buf_extra = vipc_client_extra.recv()
        meta_extra = FrameMeta(vipc_client_extra)
        if buf_extra is None or meta_main.timestamp_sof < meta_extra.timestamp_sof + 25000000:
          break

      if buf_extra is None:
        cloudlog.debug("vipc_client_extra no frame")
        continue
      if getattr(buf_extra, "external_fd", False):
        cloudlog.error("modeld cannot consume fd-only external wide VisionIPC buffers yet; use copy-first camerad for model overlays")
        time.sleep(0.1)
        continue

      if abs(meta_main.timestamp_sof - meta_extra.timestamp_sof) > 10000000:
        cloudlog.error(f"frames out of sync! main: {meta_main.frame_id} ({meta_main.timestamp_sof / 1e9:.5f}),\
                         extra: {meta_extra.frame_id} ({meta_extra.timestamp_sof / 1e9:.5f})")

    else:
      # Use single camera
      buf_extra = buf_main
      meta_extra = meta_main

    sm.update(0)
    desire = DH.desire
    is_rhd = sm["driverMonitoringState"].isRHD
    frame_id = sm["roadCameraState"].frameId
    v_ego = max(sm["carState"].vEgo, 0.)
    lateral_control_params = np.array([v_ego, steer_delay], dtype=np.float32)
    if sm.updated["liveCalibration"] and sm.seen['roadCameraState'] and sm.seen['deviceState']:
      device_from_calib_euler = np.array(sm["liveCalibration"].rpyCalib, dtype=np.float32)
      device_type = str(sm['deviceState'].deviceType)
      road_sensor = str(sm['roadCameraState'].sensor)
      replay_fcam = replay_road_camera_config(road_sensor, vipc_client_main.width, vipc_client_main.height)
      camera_key = (device_type, road_sensor)
      if replay_fcam is not None and camera_key not in DEVICE_CAMERAS:
        # Bench replay can publish PC deviceState with tici camera frames.
        camera_key = ("tici", road_sensor)
      dc = DEVICE_CAMERAS[camera_key]
      if replay_fcam is not None and not replay_intrinsics_logged:
        cloudlog.warning(
          "modeld using tici replay road intrinsics sensor=%s frame=%dx%d focal=%.1f",
          road_sensor, vipc_client_main.width, vipc_client_main.height, replay_fcam.focal_length,
        )
        replay_intrinsics_logged = True
      fcam = replay_fcam if replay_fcam is not None else dc.fcam
      model_transform_main = get_warp_matrix(device_from_calib_euler, dc.ecam.intrinsics if main_wide_camera else fcam.intrinsics, False).astype(np.float32)
      model_transform_extra = get_warp_matrix(device_from_calib_euler, dc.ecam.intrinsics, True).astype(np.float32)
      live_calib_seen = True

    traffic_convention = np.zeros(2)
    traffic_convention[int(is_rhd)] = 1

    vec_desire = np.zeros(ModelConstants.DESIRE_LEN, dtype=np.float32)
    if desire >= 0 and desire < ModelConstants.DESIRE_LEN:
      vec_desire[desire] = 1

    # tracked dropped frames
    vipc_dropped_frames = max(0, meta_main.frame_id - last_vipc_frame_id - 1)
    frames_dropped = frame_dropped_filter.update(min(vipc_dropped_frames, 10))
    if run_count < 10: # let frame drops warm up
      frame_dropped_filter.x = 0.
      frames_dropped = 0.
    run_count = run_count + 1

    frame_drop_ratio = frames_dropped / (1 + frames_dropped)
    prepare_only = vipc_dropped_frames > 0
    if prepare_only:
      cloudlog.error(f"skipping model eval. Dropped {vipc_dropped_frames} frames")
    prepare_only = prepare_only or run_count % 2 == 0

    inputs:dict[str, np.ndarray] = {
      'desire': vec_desire,
      'traffic_convention': traffic_convention,
      'lateral_control_params': lateral_control_params,
      }

    mt1 = time.perf_counter()
    model_output = model.run(buf_main, buf_extra, model_transform_main, model_transform_extra, inputs, prepare_only)
    mt2 = time.perf_counter()
    model_execution_time = mt2 - mt1

    if model_output is not None:
      t_msg_create0 = time.perf_counter()
      modelv2_send = messaging.new_message('modelV2')
      drivingdata_send = messaging.new_message('drivingModelData')
      posenet_send = messaging.new_message('cameraOdometry')
      msg_create_time = time.perf_counter() - t_msg_create0
      t_fill0 = time.perf_counter()
      fill_model_msg(drivingdata_send, modelv2_send, model_output, v_ego, steer_delay,
                     publish_state, meta_main.frame_id, meta_extra.frame_id, frame_id,
                     frame_drop_ratio, meta_main.timestamp_eof, model_execution_time, live_calib_seen)
      set_if_capnp_field(modelv2_send.modelV2, "rknnVisionExecutionTime", model.last_rknn_vision_time)
      set_if_capnp_field(modelv2_send.modelV2, "rknnPolicyExecutionTime", model.last_rknn_policy_time)
      set_if_capnp_field(modelv2_send.modelV2, "rknnPreprocessExecutionTime", model.last_rknn_preprocess_time)
      fill_model_time = time.perf_counter() - t_fill0

      t_desire0 = time.perf_counter()
      desire_state = modelv2_send.modelV2.meta.desireState
      l_lane_change_prob = desire_state[log.Desire.laneChangeLeft]
      r_lane_change_prob = desire_state[log.Desire.laneChangeRight]
      lane_change_prob = l_lane_change_prob + r_lane_change_prob
      DH.update(sm['carState'], sm['carControl'].latActive, lane_change_prob)
      modelv2_send.modelV2.meta.laneChangeState = DH.lane_change_state
      modelv2_send.modelV2.meta.laneChangeDirection = DH.lane_change_direction
      drivingdata_send.drivingModelData.meta.laneChangeState = DH.lane_change_state
      drivingdata_send.drivingModelData.meta.laneChangeDirection = DH.lane_change_direction
      desire_update_time = time.perf_counter() - t_desire0

      t_pose0 = time.perf_counter()
      fill_pose_msg(posenet_send, model_output, meta_main.frame_id, vipc_dropped_frames, meta_main.timestamp_eof, live_calib_seen)
      fill_pose_time = time.perf_counter() - t_pose0
      t_pub_model0 = time.perf_counter()
      pm.send('modelV2', modelv2_send)
      pub_model_time = time.perf_counter() - t_pub_model0
      modelv2_publish_ns = time.monotonic_ns()
      t_pub_other0 = time.perf_counter()
      pm.send('drivingModelData', drivingdata_send)
      pm.send('cameraOdometry', posenet_send)
      pub_other_time = time.perf_counter() - t_pub_other0
      if RKNN_STAGE_TIMING_LOG_EVERY > 0 and model.rknn_run_count > 0 and (model.rknn_run_count == 1 or model.rknn_run_count % RKNN_STAGE_TIMING_LOG_EVERY == 0):
        cloudlog.warning(
          "modeld publish timing run=%d msg_create_ms=%.3f fill_model_ms=%.3f desire_update_ms=%.3f "
          "fill_pose_ms=%.3f pub_model_ms=%.3f pub_other_ms=%.3f model_execution_ms=%.3f",
          model.rknn_run_count,
          msg_create_time * 1000.0,
          fill_model_time * 1000.0,
          desire_update_time * 1000.0,
          fill_pose_time * 1000.0,
          pub_model_time * 1000.0,
          pub_other_time * 1000.0,
          model_execution_time * 1000.0,
        )
      log_imx415_latency(
        "modelV2_publish",
        meta_main.frame_id,
        meta_main.timestamp_eof,
        modelv2_publish_ns,
        model_execution_ms=f"{model_execution_time * 1000.0:.3f}",
        prepare_only=prepare_only,
      )
      if RKNN_GC_COLLECT_EVERY and model.rknn_run_count > 0 and model.rknn_run_count % RKNN_GC_COLLECT_EVERY == 0:
        gc.collect()
    last_vipc_frame_id = meta_main.frame_id


if __name__ == "__main__":
  try:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--demo', action='store_true', help='A boolean for demo mode.')
    args = parser.parse_args()
    main(demo=args.demo)
  except KeyboardInterrupt:
    cloudlog.warning(f"child {PROCESS_NAME} got SIGINT")
  except Exception:
    sentry.capture_exception()
    raise
