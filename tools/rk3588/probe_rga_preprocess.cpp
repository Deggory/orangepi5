// Bench Rockchip RGA for the RK3588 modeld preprocessing path.
//
// This is a bring-up probe, not production modeld code. It measures whether
// librga can resize a tight 1280x720 NV12 frame into the 512x256 NV12 image
// used by openpilot's 6-plane model packing, then times the remaining CPU
// repack into a (6, 128, 256) tensor.

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>

#include <rga/im2d.h>
#include <rga/rga.h>

namespace {

constexpr int kSrcWidth = 1280;
constexpr int kSrcHeight = 720;
constexpr int kDstWidth = 512;
constexpr int kDstHeight = 256;
constexpr int kModelWidth = 256;
constexpr int kModelHeight = 128;
constexpr int kModelPlaneSize = kModelWidth * kModelHeight;
constexpr int kModelTensorSize = 6 * kModelPlaneSize;

double now_ms() {
  using clock = std::chrono::steady_clock;
  return std::chrono::duration<double, std::milli>(clock::now().time_since_epoch()).count();
}

double mean(const std::vector<double> &values) {
  if (values.empty()) return 0.0;
  return std::accumulate(values.begin(), values.end(), 0.0) / static_cast<double>(values.size());
}

double percentile(std::vector<double> values, double p) {
  if (values.empty()) return 0.0;
  std::sort(values.begin(), values.end());
  const double idx = (static_cast<double>(values.size()) - 1.0) * p;
  return values[static_cast<size_t>(idx)];
}

void fill_synthetic_nv12(std::vector<uint8_t> &nv12, int width, int height) {
  const int y_size = width * height;
  for (int y = 0; y < height; ++y) {
    for (int x = 0; x < width; ++x) {
      nv12[y * width + x] = static_cast<uint8_t>((x + 2 * y) & 0xff);
    }
  }

  uint8_t *uv = nv12.data() + y_size;
  for (int y = 0; y < height / 2; ++y) {
    for (int x = 0; x < width; x += 2) {
      uv[y * width + x] = static_cast<uint8_t>(96 + ((x / 2) & 0x1f));
      uv[y * width + x + 1] = static_cast<uint8_t>(128 + (y & 0x1f));
    }
  }
}

void pack_nv12_512x256_to_6ch(const uint8_t *nv12, uint8_t *out) {
  const uint8_t *y_plane = nv12;
  const uint8_t *uv_plane = nv12 + kDstWidth * kDstHeight;

  uint8_t *y0 = out;
  uint8_t *y1 = out + kModelPlaneSize;
  uint8_t *y2 = out + 2 * kModelPlaneSize;
  uint8_t *y3 = out + 3 * kModelPlaneSize;
  uint8_t *u = out + 4 * kModelPlaneSize;
  uint8_t *v = out + 5 * kModelPlaneSize;

  for (int oy = 0; oy < kModelHeight; ++oy) {
    const uint8_t *row0 = y_plane + (2 * oy) * kDstWidth;
    const uint8_t *row1 = row0 + kDstWidth;
    uint8_t *dst_y0 = y0 + oy * kModelWidth;
    uint8_t *dst_y1 = y1 + oy * kModelWidth;
    uint8_t *dst_y2 = y2 + oy * kModelWidth;
    uint8_t *dst_y3 = y3 + oy * kModelWidth;
    for (int ox = 0; ox < kModelWidth; ++ox) {
      dst_y0[ox] = row0[2 * ox];
      dst_y1[ox] = row1[2 * ox];
      dst_y2[ox] = row0[2 * ox + 1];
      dst_y3[ox] = row1[2 * ox + 1];
    }
  }

  for (int oy = 0; oy < kModelHeight; ++oy) {
    const uint8_t *uv_row = uv_plane + oy * kDstWidth;
    uint8_t *dst_u = u + oy * kModelWidth;
    uint8_t *dst_v = v + oy * kModelWidth;
    for (int ox = 0; ox < kModelWidth; ++ox) {
      dst_u[ox] = uv_row[2 * ox];
      dst_v[ox] = uv_row[2 * ox + 1];
    }
  }
}

bool ok_status(IM_STATUS status) {
  return status == IM_STATUS_SUCCESS || status == IM_STATUS_NOERROR;
}

}  // namespace

int main(int argc, char **argv) {
  int loops = 500;
  if (argc >= 2) {
    loops = std::max(1, std::stoi(argv[1]));
  }

  const IM_STATUS header_status = imcheckHeader();
  if (!ok_status(header_status)) {
    std::cerr << "imcheckHeader failed: " << imStrError(header_status) << "\n";
    return 2;
  }

  std::vector<uint8_t> src(kSrcWidth * kSrcHeight * 3 / 2);
  std::vector<uint8_t> resized(kDstWidth * kDstHeight * 3 / 2);
  std::vector<uint8_t> packed(kModelTensorSize);
  fill_synthetic_nv12(src, kSrcWidth, kSrcHeight);

  rga_buffer_t src_buf = wrapbuffer_virtualaddr(src.data(), kSrcWidth, kSrcHeight, RK_FORMAT_YCbCr_420_SP);
  rga_buffer_t dst_buf = wrapbuffer_virtualaddr(resized.data(), kDstWidth, kDstHeight, RK_FORMAT_YCbCr_420_SP);

  const IM_STATUS check_status = imcheck(src_buf, dst_buf, {}, {});
  if (!ok_status(check_status)) {
    std::cerr << "imcheck resize failed: " << imStrError(check_status) << "\n";
    return 3;
  }

  std::vector<double> rga_ms;
  std::vector<double> pack_ms;
  rga_ms.reserve(loops);
  pack_ms.reserve(loops);

  for (int i = 0; i < loops; ++i) {
    const double t0 = now_ms();
    const IM_STATUS resize_status = imresize(src_buf, dst_buf, 0, 0, INTER_LINEAR, 1);
    const double t1 = now_ms();
    if (!ok_status(resize_status)) {
      std::cerr << "imresize failed at loop " << i << ": " << imStrError(resize_status) << "\n";
      return 4;
    }

    pack_nv12_512x256_to_6ch(resized.data(), packed.data());
    const double t2 = now_ms();
    rga_ms.push_back(t1 - t0);
    pack_ms.push_back(t2 - t1);
  }

  uint64_t checksum = 0;
  for (uint8_t v : packed) checksum += v;

  std::cout << "RGA preprocess probe loops=" << loops << "\n";
  std::cout << "src=" << kSrcWidth << "x" << kSrcHeight << " NV12 dst=" << kDstWidth << "x" << kDstHeight << " NV12\n";
  std::cout << "rga_resize_ms avg=" << mean(rga_ms)
            << " p50=" << percentile(rga_ms, 0.50)
            << " p95=" << percentile(rga_ms, 0.95)
            << " max=" << *std::max_element(rga_ms.begin(), rga_ms.end()) << "\n";
  std::cout << "cpu_pack_6ch_ms avg=" << mean(pack_ms)
            << " p50=" << percentile(pack_ms, 0.50)
            << " p95=" << percentile(pack_ms, 0.95)
            << " max=" << *std::max_element(pack_ms.begin(), pack_ms.end()) << "\n";
  std::cout << "checksum=" << checksum << "\n";
  return 0;
}
