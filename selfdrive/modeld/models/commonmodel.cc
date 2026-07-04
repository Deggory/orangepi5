#include "selfdrive/modeld/models/commonmodel.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>

#include "common/clutil.h"

namespace {

constexpr int INTER_BITS = 5;
constexpr int INTER_TAB_SIZE = 1 << INTER_BITS;
constexpr int INTER_REMAP_COEF_BITS = 15;
constexpr int INTER_REMAP_COEF_SCALE = 1 << INTER_REMAP_COEF_BITS;

static uint16_t float_to_half_bits(float value) {
  uint32_t bits;
  static_assert(sizeof(bits) == sizeof(value));
  std::memcpy(&bits, &value, sizeof(bits));

  const uint32_t sign = (bits >> 16) & 0x8000;
  const int exp = static_cast<int>((bits >> 23) & 0xff) - 127 + 15;
  uint32_t mantissa = bits & 0x7fffff;

  if (exp <= 0) {
    if (exp < -10) {
      return static_cast<uint16_t>(sign);
    }
    mantissa |= 0x800000;
    const uint32_t shifted = mantissa >> (1 - exp);
    return static_cast<uint16_t>(sign | ((shifted + 0x1000) >> 13));
  }
  if (exp >= 31) {
    return static_cast<uint16_t>(sign | 0x7c00);
  }
  return static_cast<uint16_t>(sign | (static_cast<uint32_t>(exp) << 10) | ((mantissa + 0x1000) >> 13));
}

static const std::array<uint16_t, 256>& u8_to_fp16_table() {
  static const std::array<uint16_t, 256> table = [] {
    std::array<uint16_t, 256> values = {};
    for (int i = 0; i < 256; ++i) {
      values[i] = float_to_half_bits(static_cast<float>(i));
    }
    return values;
  }();
  return table;
}

static inline uint8_t sample_plane_bilinear(const uint8_t *src, int src_rows, int src_cols,
                                            int src_row_stride, int src_px_stride,
                                            int src_offset, int dx, int dy, const mat3 &m) {
  const float x0 = m.v[0] * dx + m.v[1] * dy + m.v[2];
  const float y0 = m.v[3] * dx + m.v[4] * dy + m.v[5];
  const float w0 = m.v[6] * dx + m.v[7] * dy + m.v[8];
  const float w = w0 != 0.0f ? static_cast<float>(INTER_TAB_SIZE) / w0 : 0.0f;
  const int x = static_cast<int>(std::rint(x0 * w));
  const int y = static_cast<int>(std::rint(y0 * w));

  const int sx = x >> INTER_BITS;
  const int sy = y >> INTER_BITS;
  const int sx0 = std::min(std::max(sx, 0), src_cols - 1);
  const int sx1 = std::min(std::max(sx + 1, 0), src_cols - 1);
  const int sy0 = std::min(std::max(sy, 0), src_rows - 1);
  const int sy1 = std::min(std::max(sy + 1, 0), src_rows - 1);

  const int v0 = src[sy0 * src_row_stride + src_offset + sx0 * src_px_stride];
  const int v1 = src[sy0 * src_row_stride + src_offset + sx1 * src_px_stride];
  const int v2 = src[sy1 * src_row_stride + src_offset + sx0 * src_px_stride];
  const int v3 = src[sy1 * src_row_stride + src_offset + sx1 * src_px_stride];

  const int ay = y & (INTER_TAB_SIZE - 1);
  const int ax = x & (INTER_TAB_SIZE - 1);
  const float taby = static_cast<float>(ay) / static_cast<float>(INTER_TAB_SIZE);
  const float tabx = static_cast<float>(ax) / static_cast<float>(INTER_TAB_SIZE);

  const int itab0 = static_cast<int>(std::lrint((1.0f - taby) * (1.0f - tabx) * INTER_REMAP_COEF_SCALE));
  const int itab1 = static_cast<int>(std::lrint((1.0f - taby) * tabx * INTER_REMAP_COEF_SCALE));
  const int itab2 = static_cast<int>(std::lrint(taby * (1.0f - tabx) * INTER_REMAP_COEF_SCALE));
  const int itab3 = static_cast<int>(std::lrint(taby * tabx * INTER_REMAP_COEF_SCALE));
  const int val = v0 * itab0 + v1 * itab1 + v2 * itab2 + v3 * itab3;
  return static_cast<uint8_t>(std::min(std::max((val + (1 << (INTER_REMAP_COEF_BITS - 1))) >> INTER_REMAP_COEF_BITS, 0), 255));
}

static inline DrivingModelFrame::RemapEntry build_remap_entry(int src_rows, int src_cols,
                                                              int src_row_stride, int src_px_stride,
                                                              int src_offset, int dx, int dy,
                                                              const mat3 &m) {
  const float x0 = m.v[0] * dx + m.v[1] * dy + m.v[2];
  const float y0 = m.v[3] * dx + m.v[4] * dy + m.v[5];
  const float w0 = m.v[6] * dx + m.v[7] * dy + m.v[8];
  const float w = w0 != 0.0f ? static_cast<float>(INTER_TAB_SIZE) / w0 : 0.0f;
  const int x = static_cast<int>(std::rint(x0 * w));
  const int y = static_cast<int>(std::rint(y0 * w));

  const int sx = x >> INTER_BITS;
  const int sy = y >> INTER_BITS;
  const int sx0 = std::min(std::max(sx, 0), src_cols - 1);
  const int sx1 = std::min(std::max(sx + 1, 0), src_cols - 1);
  const int sy0 = std::min(std::max(sy, 0), src_rows - 1);
  const int sy1 = std::min(std::max(sy + 1, 0), src_rows - 1);

  const int ay = y & (INTER_TAB_SIZE - 1);
  const int ax = x & (INTER_TAB_SIZE - 1);
  const float taby = static_cast<float>(ay) / static_cast<float>(INTER_TAB_SIZE);
  const float tabx = static_cast<float>(ax) / static_cast<float>(INTER_TAB_SIZE);

  DrivingModelFrame::RemapEntry entry;
  entry.offset = {
    sy0 * src_row_stride + src_offset + sx0 * src_px_stride,
    sy0 * src_row_stride + src_offset + sx1 * src_px_stride,
    sy1 * src_row_stride + src_offset + sx0 * src_px_stride,
    sy1 * src_row_stride + src_offset + sx1 * src_px_stride,
  };
  entry.weight = {
    static_cast<int>(std::lrint((1.0f - taby) * (1.0f - tabx) * INTER_REMAP_COEF_SCALE)),
    static_cast<int>(std::lrint((1.0f - taby) * tabx * INTER_REMAP_COEF_SCALE)),
    static_cast<int>(std::lrint(taby * (1.0f - tabx) * INTER_REMAP_COEF_SCALE)),
    static_cast<int>(std::lrint(taby * tabx * INTER_REMAP_COEF_SCALE)),
  };
  return entry;
}

static inline uint8_t sample_remap_entry(const uint8_t *src, const DrivingModelFrame::RemapEntry &entry) {
  const int val = src[entry.offset[0]] * entry.weight[0] +
                  src[entry.offset[1]] * entry.weight[1] +
                  src[entry.offset[2]] * entry.weight[2] +
                  src[entry.offset[3]] * entry.weight[3];
  return static_cast<uint8_t>(std::min(std::max((val + (1 << (INTER_REMAP_COEF_BITS - 1))) >> INTER_REMAP_COEF_BITS, 0), 255));
}

static void warp_nv12_to_model_tensor(const uint8_t *src, int frame_width, int frame_height, int frame_stride,
                                      int frame_uv_offset, uint8_t *out, int out_width, int out_height,
                                      const mat3 &projection) {
  const uint8_t *src_y = src;
  const uint8_t *src_uv = src + frame_uv_offset;
  const mat3 projection_uv = transform_scale_buffer(projection, 0.5f);
  const int model_width = out_width / 2;
  const int model_height = out_height / 2;
  const int plane_size = model_width * model_height;

  uint8_t *y0 = out;
  uint8_t *y1 = out + plane_size;
  uint8_t *y2 = out + 2 * plane_size;
  uint8_t *y3 = out + 3 * plane_size;
  uint8_t *u = out + 4 * plane_size;
  uint8_t *v = out + 5 * plane_size;

  for (int oy = 0; oy < model_height; ++oy) {
    for (int ox = 0; ox < model_width; ++ox) {
      const int dx = 2 * ox;
      const int dy = 2 * oy;
      const int idx = oy * model_width + ox;
      y0[idx] = sample_plane_bilinear(src_y, frame_height, frame_width, frame_stride, 1, 0, dx, dy, projection);
      y2[idx] = sample_plane_bilinear(src_y, frame_height, frame_width, frame_stride, 1, 0, dx + 1, dy, projection);
      y1[idx] = sample_plane_bilinear(src_y, frame_height, frame_width, frame_stride, 1, 0, dx, dy + 1, projection);
      y3[idx] = sample_plane_bilinear(src_y, frame_height, frame_width, frame_stride, 1, 0, dx + 1, dy + 1, projection);
    }
  }

  for (int oy = 0; oy < out_height / 2; ++oy) {
    for (int ox = 0; ox < out_width / 2; ++ox) {
      const int idx = oy * (out_width / 2) + ox;
      u[idx] = sample_plane_bilinear(src_uv, frame_height / 2, frame_width / 2, frame_stride, 2, 0, ox, oy, projection_uv);
      v[idx] = sample_plane_bilinear(src_uv, frame_height / 2, frame_width / 2, frame_stride, 2, 1, ox, oy, projection_uv);
    }
  }
}

static bool same_projection(const mat3 &a, const mat3 &b) {
  return std::memcmp(a.v, b.v, sizeof(a.v)) == 0;
}

}  // namespace

void pack_nchw_u8_to_nhwc_fp16(const uint8_t *src, uint16_t *dst, int n, int c, int h, int w) {
  const auto &half = u8_to_fp16_table();
  const int hw = h * w;
  const int chw = c * hw;

  for (int b = 0; b < n; ++b) {
    const uint8_t *src_b = src + b * chw;
    uint16_t *dst_b = dst + b * chw;
    for (int y = 0; y < h; ++y) {
      for (int x = 0; x < w; ++x) {
        const int hw_idx = y * w + x;
        uint16_t *dst_px = dst_b + hw_idx * c;
        for (int ch = 0; ch < c; ++ch) {
          dst_px[ch] = half[src_b[ch * hw + hw_idx]];
        }
      }
    }
  }
}

DrivingModelFrame::DrivingModelFrame(cl_device_id device_id, cl_context context, int _temporal_skip) : ModelFrame(device_id, context) {
  input_frames = std::make_unique<uint8_t[]>(buf_size);
  temporal_skip = _temporal_skip;
  cpu_img_buffer_20hz = std::make_unique<uint8_t[]>((temporal_skip + 1) * frame_size_bytes);
  input_frames_cl = CL_CHECK_ERR(clCreateBuffer(context, CL_MEM_READ_WRITE, buf_size, NULL, &err));
  img_buffer_20hz_cl = CL_CHECK_ERR(clCreateBuffer(context, CL_MEM_READ_WRITE, (temporal_skip+1)*frame_size_bytes, NULL, &err));
  region.origin = temporal_skip * frame_size_bytes;
  region.size = frame_size_bytes;
  last_img_cl = CL_CHECK_ERR(clCreateSubBuffer(img_buffer_20hz_cl, CL_MEM_READ_WRITE, CL_BUFFER_CREATE_TYPE_REGION, &region, &err));

  loadyuv_init(&loadyuv, context, device_id, MODEL_WIDTH, MODEL_HEIGHT);
  init_transform(device_id, context, MODEL_WIDTH, MODEL_HEIGHT);
}

uint8_t* DrivingModelFrame::prepare_cpu(const uint8_t *yuv, int frame_width, int frame_height, int frame_stride,
                                        int frame_uv_offset, const mat3& projection) {
  for (int i = 0; i < temporal_skip; i++) {
    std::memmove(cpu_img_buffer_20hz.get() + i * frame_size_bytes,
                 cpu_img_buffer_20hz.get() + (i + 1) * frame_size_bytes,
                 frame_size_bytes);
  }

  uint8_t *last_img = cpu_img_buffer_20hz.get() + temporal_skip * frame_size_bytes;
  warp_nv12_to_model_tensor(yuv, frame_width, frame_height, frame_stride, frame_uv_offset,
                            last_img, MODEL_WIDTH, MODEL_HEIGHT, projection);

  std::memcpy(input_frames.get(), cpu_img_buffer_20hz.get(), frame_size_bytes);
  std::memcpy(input_frames.get() + frame_size_bytes, last_img, frame_size_bytes);
  return input_frames.get();
}

void DrivingModelFrame::ensure_cpu_remap(int frame_width, int frame_height, int frame_stride, const mat3& projection) {
  if (remap_valid && remap_frame_width == frame_width && remap_frame_height == frame_height &&
      remap_frame_stride == frame_stride && same_projection(remap_projection, projection)) {
    return;
  }

  const int model_width = MODEL_WIDTH / 2;
  const int model_height = MODEL_HEIGHT / 2;
  const int plane_size = model_width * model_height;
  const mat3 projection_uv = transform_scale_buffer(projection, 0.5f);

  remap_y.resize(4 * plane_size);
  remap_u.resize(plane_size);
  remap_v.resize(plane_size);

  for (int oy = 0; oy < model_height; ++oy) {
    for (int ox = 0; ox < model_width; ++ox) {
      const int dx = 2 * ox;
      const int dy = 2 * oy;
      const int idx = oy * model_width + ox;
      remap_y[idx] = build_remap_entry(frame_height, frame_width, frame_stride, 1, 0, dx, dy, projection);
      remap_y[plane_size + idx] = build_remap_entry(frame_height, frame_width, frame_stride, 1, 0, dx, dy + 1, projection);
      remap_y[2 * plane_size + idx] = build_remap_entry(frame_height, frame_width, frame_stride, 1, 0, dx + 1, dy, projection);
      remap_y[3 * plane_size + idx] = build_remap_entry(frame_height, frame_width, frame_stride, 1, 0, dx + 1, dy + 1, projection);
      remap_u[idx] = build_remap_entry(frame_height / 2, frame_width / 2, frame_stride, 2, 0, ox, oy, projection_uv);
      remap_v[idx] = build_remap_entry(frame_height / 2, frame_width / 2, frame_stride, 2, 1, ox, oy, projection_uv);
    }
  }

  remap_projection = projection;
  remap_frame_width = frame_width;
  remap_frame_height = frame_height;
  remap_frame_stride = frame_stride;
  remap_valid = true;
}

uint8_t* DrivingModelFrame::prepare_cpu_remap(const uint8_t *yuv, int frame_width, int frame_height, int frame_stride,
                                              int frame_uv_offset, const mat3& projection) {
  ensure_cpu_remap(frame_width, frame_height, frame_stride, projection);

  for (int i = 0; i < temporal_skip; i++) {
    std::memmove(cpu_img_buffer_20hz.get() + i * frame_size_bytes,
                 cpu_img_buffer_20hz.get() + (i + 1) * frame_size_bytes,
                 frame_size_bytes);
  }

  const uint8_t *src_y = yuv;
  const uint8_t *src_uv = yuv + frame_uv_offset;
  uint8_t *last_img = cpu_img_buffer_20hz.get() + temporal_skip * frame_size_bytes;
  const int plane_size = (MODEL_WIDTH / 2) * (MODEL_HEIGHT / 2);

  for (int i = 0; i < 4 * plane_size; ++i) {
    last_img[i] = sample_remap_entry(src_y, remap_y[i]);
  }
  for (int i = 0; i < plane_size; ++i) {
    last_img[4 * plane_size + i] = sample_remap_entry(src_uv, remap_u[i]);
    last_img[5 * plane_size + i] = sample_remap_entry(src_uv, remap_v[i]);
  }

  std::memcpy(input_frames.get(), cpu_img_buffer_20hz.get(), frame_size_bytes);
  std::memcpy(input_frames.get() + frame_size_bytes, last_img, frame_size_bytes);
  return input_frames.get();
}

cl_mem* DrivingModelFrame::prepare(cl_mem yuv_cl, int frame_width, int frame_height, int frame_stride, int frame_uv_offset, const mat3& projection) {
  run_transform(yuv_cl, MODEL_WIDTH, MODEL_HEIGHT, frame_width, frame_height, frame_stride, frame_uv_offset, projection);
  modeld_cl_check(clFinish(q), "DrivingModelFrame::prepare clFinish after transform");

  for (int i = 0; i < temporal_skip; i++) {
    modeld_cl_check(clEnqueueCopyBuffer(q, img_buffer_20hz_cl, img_buffer_20hz_cl, (i+1)*frame_size_bytes, i*frame_size_bytes, frame_size_bytes, 0, nullptr, nullptr),
                    "DrivingModelFrame::prepare history clEnqueueCopyBuffer");
  }
  loadyuv_queue(&loadyuv, q, y_cl, u_cl, v_cl, last_img_cl);

  copy_queue(&loadyuv, q, img_buffer_20hz_cl, input_frames_cl, 0, 0, frame_size_bytes);
  copy_queue(&loadyuv, q, last_img_cl, input_frames_cl, 0, frame_size_bytes, frame_size_bytes);

  // NOTE: Since thneed is using a different command queue, this clFinish is needed to ensure the image is ready.
  modeld_cl_check(clFinish(q), "DrivingModelFrame::prepare clFinish after load/copy kernels");
  return &input_frames_cl;
}

DrivingModelFrame::~DrivingModelFrame() {
  deinit_transform();
  loadyuv_destroy(&loadyuv);
  CL_CHECK(clReleaseMemObject(input_frames_cl));
  CL_CHECK(clReleaseMemObject(img_buffer_20hz_cl));
  CL_CHECK(clReleaseMemObject(last_img_cl));
  CL_CHECK(clReleaseCommandQueue(q));
}


MonitoringModelFrame::MonitoringModelFrame(cl_device_id device_id, cl_context context) : ModelFrame(device_id, context) {
  input_frames = std::make_unique<uint8_t[]>(buf_size);
  input_frame_cl = CL_CHECK_ERR(clCreateBuffer(context, CL_MEM_READ_WRITE, buf_size, NULL, &err));

  init_transform(device_id, context, MODEL_WIDTH, MODEL_HEIGHT);
}

cl_mem* MonitoringModelFrame::prepare(cl_mem yuv_cl, int frame_width, int frame_height, int frame_stride, int frame_uv_offset, const mat3& projection) {
  run_transform(yuv_cl, MODEL_WIDTH, MODEL_HEIGHT, frame_width, frame_height, frame_stride, frame_uv_offset, projection);
  clFinish(q);
  return &y_cl;
}

MonitoringModelFrame::~MonitoringModelFrame() {
  deinit_transform();
  CL_CHECK(clReleaseMemObject(input_frame_cl));
  CL_CHECK(clReleaseCommandQueue(q));
}
