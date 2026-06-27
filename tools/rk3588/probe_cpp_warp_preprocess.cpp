// Bench exact C++ NV12 perspective warp + openpilot model packing.
//
// Rockchip RGA is very fast for NV12 resize, but the installed im2d API only
// exposes crop/resize/rotate/flip transforms, not the arbitrary 3x3 homography
// used by modeld's calibrated warpPerspective OpenCL kernel. This probe mirrors
// the OpenCL kernel math in C++ and packs directly into the (6,128,256) model
// tensor, giving us a realistic CPU fallback/validation baseline.

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>

namespace {

constexpr int kSrcWidth = 1280;
constexpr int kSrcHeight = 720;
constexpr int kDstWidth = 512;
constexpr int kDstHeight = 256;
constexpr int kModelWidth = 256;
constexpr int kModelHeight = 128;
constexpr int kUvWidth = kDstWidth / 2;
constexpr int kUvHeight = kDstHeight / 2;
constexpr int kPlaneSize = kModelWidth * kModelHeight;
constexpr int kTensorSize = 6 * kPlaneSize;

constexpr int kInterBits = 5;
constexpr int kInterTabSize = 1 << kInterBits;
constexpr int kInterRemapCoefBits = 15;
constexpr int kInterRemapCoefScale = 1 << kInterRemapCoefBits;

struct Mat3 {
  float v[9];
};

double now_ms() {
  using clock = std::chrono::steady_clock;
  return std::chrono::duration<double, std::milli>(clock::now().time_since_epoch()).count();
}

double mean(const std::vector<double> &values) {
  return std::accumulate(values.begin(), values.end(), 0.0) / static_cast<double>(values.size());
}

double percentile(std::vector<double> values, double p) {
  std::sort(values.begin(), values.end());
  const double idx = (static_cast<double>(values.size()) - 1.0) * p;
  return values[static_cast<size_t>(idx)];
}

Mat3 matmul3(const Mat3 &a, const Mat3 &b) {
  Mat3 ret = {{0.0f}};
  for (int r = 0; r < 3; ++r) {
    for (int c = 0; c < 3; ++c) {
      for (int k = 0; k < 3; ++k) {
        ret.v[r * 3 + c] += a.v[r * 3 + k] * b.v[k * 3 + c];
      }
    }
  }
  return ret;
}

Mat3 transform_scale_buffer(const Mat3 &in, float s) {
  const Mat3 transform_out = {{
    1.0f / s, 0.0f, 0.5f,
    0.0f, 1.0f / s, 0.5f,
    0.0f, 0.0f, 1.0f,
  }};
  const Mat3 transform_in = {{
    s, 0.0f, -0.5f * s,
    0.0f, s, -0.5f * s,
    0.0f, 0.0f, 1.0f,
  }};
  return matmul3(transform_in, matmul3(in, transform_out));
}

Mat3 scale_projection_for_1280x720_to_512x256() {
  return {{
    static_cast<float>(kSrcWidth) / static_cast<float>(kDstWidth), 0.0f, 0.0f,
    0.0f, static_cast<float>(kSrcHeight) / static_cast<float>(kDstHeight), 0.0f,
    0.0f, 0.0f, 1.0f,
  }};
}

void fill_synthetic_nv12(std::vector<uint8_t> &nv12) {
  const int y_size = kSrcWidth * kSrcHeight;
  for (int y = 0; y < kSrcHeight; ++y) {
    for (int x = 0; x < kSrcWidth; ++x) {
      nv12[y * kSrcWidth + x] = static_cast<uint8_t>((x + 2 * y) & 0xff);
    }
  }

  uint8_t *uv = nv12.data() + y_size;
  for (int y = 0; y < kSrcHeight / 2; ++y) {
    for (int x = 0; x < kSrcWidth; x += 2) {
      uv[y * kSrcWidth + x] = static_cast<uint8_t>(96 + ((x / 2) & 0x1f));
      uv[y * kSrcWidth + x + 1] = static_cast<uint8_t>(128 + (y & 0x1f));
    }
  }
}

uint8_t sample_plane_bilinear(const uint8_t *src, int src_rows, int src_cols,
                              int src_row_stride, int src_px_stride,
                              int src_offset, int dx, int dy, const Mat3 &m) {
  const float x0 = m.v[0] * dx + m.v[1] * dy + m.v[2];
  const float y0 = m.v[3] * dx + m.v[4] * dy + m.v[5];
  const float w0 = m.v[6] * dx + m.v[7] * dy + m.v[8];
  const float w = w0 != 0.0f ? static_cast<float>(kInterTabSize) / w0 : 0.0f;
  const int x = static_cast<int>(std::rint(x0 * w));
  const int y = static_cast<int>(std::rint(y0 * w));

  const int sx = x >> kInterBits;
  const int sy = y >> kInterBits;
  const int sx0 = std::clamp(sx, 0, src_cols - 1);
  const int sx1 = std::clamp(sx + 1, 0, src_cols - 1);
  const int sy0 = std::clamp(sy, 0, src_rows - 1);
  const int sy1 = std::clamp(sy + 1, 0, src_rows - 1);

  const int v0 = src[sy0 * src_row_stride + src_offset + sx0 * src_px_stride];
  const int v1 = src[sy0 * src_row_stride + src_offset + sx1 * src_px_stride];
  const int v2 = src[sy1 * src_row_stride + src_offset + sx0 * src_px_stride];
  const int v3 = src[sy1 * src_row_stride + src_offset + sx1 * src_px_stride];

  const int ay = y & (kInterTabSize - 1);
  const int ax = x & (kInterTabSize - 1);
  const float taby = static_cast<float>(ay) / static_cast<float>(kInterTabSize);
  const float tabx = static_cast<float>(ax) / static_cast<float>(kInterTabSize);

  const int itab0 = static_cast<int>(std::lrint((1.0f - taby) * (1.0f - tabx) * kInterRemapCoefScale));
  const int itab1 = static_cast<int>(std::lrint((1.0f - taby) * tabx * kInterRemapCoefScale));
  const int itab2 = static_cast<int>(std::lrint(taby * (1.0f - tabx) * kInterRemapCoefScale));
  const int itab3 = static_cast<int>(std::lrint(taby * tabx * kInterRemapCoefScale));
  const int val = v0 * itab0 + v1 * itab1 + v2 * itab2 + v3 * itab3;
  return static_cast<uint8_t>(std::clamp((val + (1 << (kInterRemapCoefBits - 1))) >> kInterRemapCoefBits, 0, 255));
}

void warp_nv12_to_model_tensor(const uint8_t *src, uint8_t *out, const Mat3 &projection) {
  const uint8_t *src_y = src;
  const uint8_t *src_uv = src + kSrcWidth * kSrcHeight;
  const Mat3 projection_uv = transform_scale_buffer(projection, 0.5f);

  uint8_t *y0 = out;
  uint8_t *y1 = out + kPlaneSize;
  uint8_t *y2 = out + 2 * kPlaneSize;
  uint8_t *y3 = out + 3 * kPlaneSize;
  uint8_t *u = out + 4 * kPlaneSize;
  uint8_t *v = out + 5 * kPlaneSize;

  for (int oy = 0; oy < kModelHeight; ++oy) {
    for (int ox = 0; ox < kModelWidth; ++ox) {
      const int dx = 2 * ox;
      const int dy = 2 * oy;
      const int idx = oy * kModelWidth + ox;
      y0[idx] = sample_plane_bilinear(src_y, kSrcHeight, kSrcWidth, kSrcWidth, 1, 0, dx, dy, projection);
      y2[idx] = sample_plane_bilinear(src_y, kSrcHeight, kSrcWidth, kSrcWidth, 1, 0, dx + 1, dy, projection);
      y1[idx] = sample_plane_bilinear(src_y, kSrcHeight, kSrcWidth, kSrcWidth, 1, 0, dx, dy + 1, projection);
      y3[idx] = sample_plane_bilinear(src_y, kSrcHeight, kSrcWidth, kSrcWidth, 1, 0, dx + 1, dy + 1, projection);
    }
  }

  for (int oy = 0; oy < kUvHeight; ++oy) {
    for (int ox = 0; ox < kUvWidth; ++ox) {
      const int idx = oy * kUvWidth + ox;
      u[idx] = sample_plane_bilinear(src_uv, kSrcHeight / 2, kSrcWidth / 2, kSrcWidth, 2, 0, ox, oy, projection_uv);
      v[idx] = sample_plane_bilinear(src_uv, kSrcHeight / 2, kSrcWidth / 2, kSrcWidth, 2, 1, ox, oy, projection_uv);
    }
  }
}

}  // namespace

int main(int argc, char **argv) {
  int loops = 200;
  if (argc >= 2) {
    loops = std::max(1, std::stoi(argv[1]));
  }

  std::vector<uint8_t> src(kSrcWidth * kSrcHeight * 3 / 2);
  std::vector<uint8_t> packed(kTensorSize);
  fill_synthetic_nv12(src);
  const Mat3 projection = scale_projection_for_1280x720_to_512x256();

  std::vector<double> warp_ms;
  warp_ms.reserve(loops);
  for (int i = 0; i < loops; ++i) {
    const double t0 = now_ms();
    warp_nv12_to_model_tensor(src.data(), packed.data(), projection);
    const double t1 = now_ms();
    warp_ms.push_back(t1 - t0);
  }

  uint64_t checksum = 0;
  for (uint8_t v : packed) checksum += v;

  std::cout << "C++ warp preprocess probe loops=" << loops << "\n";
  std::cout << "src=" << kSrcWidth << "x" << kSrcHeight
            << " NV12 -> packed=(6,128,256) using OpenCL-equivalent bilinear homography\n";
  std::cout << "cpp_warp_pack_ms avg=" << mean(warp_ms)
            << " p50=" << percentile(warp_ms, 0.50)
            << " p95=" << percentile(warp_ms, 0.95)
            << " max=" << *std::max_element(warp_ms.begin(), warp_ms.end()) << "\n";
  std::cout << "checksum=" << checksum << "\n";
  return 0;
}
