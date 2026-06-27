// Probe RK3588 OpenCL buffer copy/read behavior used by modeld preprocessing.

#include <CL/cl.h>

#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

static const char *err_name(cl_int err) {
  switch (err) {
    case CL_SUCCESS: return "CL_SUCCESS";
    case CL_DEVICE_NOT_FOUND: return "CL_DEVICE_NOT_FOUND";
    case CL_DEVICE_NOT_AVAILABLE: return "CL_DEVICE_NOT_AVAILABLE";
    case CL_COMPILER_NOT_AVAILABLE: return "CL_COMPILER_NOT_AVAILABLE";
    case CL_MEM_OBJECT_ALLOCATION_FAILURE: return "CL_MEM_OBJECT_ALLOCATION_FAILURE";
    case CL_OUT_OF_RESOURCES: return "CL_OUT_OF_RESOURCES";
    case CL_OUT_OF_HOST_MEMORY: return "CL_OUT_OF_HOST_MEMORY";
    case CL_PROFILING_INFO_NOT_AVAILABLE: return "CL_PROFILING_INFO_NOT_AVAILABLE";
    case CL_MEM_COPY_OVERLAP: return "CL_MEM_COPY_OVERLAP";
    case CL_IMAGE_FORMAT_MISMATCH: return "CL_IMAGE_FORMAT_MISMATCH";
    case CL_IMAGE_FORMAT_NOT_SUPPORTED: return "CL_IMAGE_FORMAT_NOT_SUPPORTED";
    case CL_BUILD_PROGRAM_FAILURE: return "CL_BUILD_PROGRAM_FAILURE";
    case CL_MAP_FAILURE: return "CL_MAP_FAILURE";
    case CL_INVALID_VALUE: return "CL_INVALID_VALUE";
    case CL_INVALID_DEVICE_TYPE: return "CL_INVALID_DEVICE_TYPE";
    case CL_INVALID_PLATFORM: return "CL_INVALID_PLATFORM";
    case CL_INVALID_DEVICE: return "CL_INVALID_DEVICE";
    case CL_INVALID_CONTEXT: return "CL_INVALID_CONTEXT";
    case CL_INVALID_QUEUE_PROPERTIES: return "CL_INVALID_QUEUE_PROPERTIES";
    case CL_INVALID_COMMAND_QUEUE: return "CL_INVALID_COMMAND_QUEUE";
    case CL_INVALID_HOST_PTR: return "CL_INVALID_HOST_PTR";
    case CL_INVALID_MEM_OBJECT: return "CL_INVALID_MEM_OBJECT";
    case CL_INVALID_IMAGE_FORMAT_DESCRIPTOR: return "CL_INVALID_IMAGE_FORMAT_DESCRIPTOR";
    case CL_INVALID_IMAGE_SIZE: return "CL_INVALID_IMAGE_SIZE";
    case CL_INVALID_SAMPLER: return "CL_INVALID_SAMPLER";
    case CL_INVALID_BINARY: return "CL_INVALID_BINARY";
    case CL_INVALID_BUILD_OPTIONS: return "CL_INVALID_BUILD_OPTIONS";
    case CL_INVALID_PROGRAM: return "CL_INVALID_PROGRAM";
    case CL_INVALID_PROGRAM_EXECUTABLE: return "CL_INVALID_PROGRAM_EXECUTABLE";
    case CL_INVALID_KERNEL_NAME: return "CL_INVALID_KERNEL_NAME";
    case CL_INVALID_KERNEL_DEFINITION: return "CL_INVALID_KERNEL_DEFINITION";
    case CL_INVALID_KERNEL: return "CL_INVALID_KERNEL";
    case CL_INVALID_ARG_INDEX: return "CL_INVALID_ARG_INDEX";
    case CL_INVALID_ARG_VALUE: return "CL_INVALID_ARG_VALUE";
    case CL_INVALID_ARG_SIZE: return "CL_INVALID_ARG_SIZE";
    case CL_INVALID_KERNEL_ARGS: return "CL_INVALID_KERNEL_ARGS";
    case CL_INVALID_WORK_DIMENSION: return "CL_INVALID_WORK_DIMENSION";
    case CL_INVALID_WORK_GROUP_SIZE: return "CL_INVALID_WORK_GROUP_SIZE";
    case CL_INVALID_WORK_ITEM_SIZE: return "CL_INVALID_WORK_ITEM_SIZE";
    case CL_INVALID_GLOBAL_OFFSET: return "CL_INVALID_GLOBAL_OFFSET";
    case CL_INVALID_EVENT_WAIT_LIST: return "CL_INVALID_EVENT_WAIT_LIST";
    case CL_INVALID_EVENT: return "CL_INVALID_EVENT";
    case CL_INVALID_OPERATION: return "CL_INVALID_OPERATION";
    case CL_INVALID_GL_OBJECT: return "CL_INVALID_GL_OBJECT";
    case CL_INVALID_BUFFER_SIZE: return "CL_INVALID_BUFFER_SIZE";
    case CL_INVALID_MIP_LEVEL: return "CL_INVALID_MIP_LEVEL";
    default: return "UNKNOWN";
  }
}

static bool check(cl_int err, const char *what) {
  if (err == CL_SUCCESS) {
    std::printf("PASS %s\n", what);
    return true;
  }
  std::printf("FAIL %s: %d %s\n", what, err, err_name(err));
  return false;
}

int main() {
  cl_int err = CL_SUCCESS;
  cl_uint platform_count = 0;
  if (!check(clGetPlatformIDs(0, nullptr, &platform_count), "clGetPlatformIDs count") || platform_count == 0) {
    return 1;
  }

  std::vector<cl_platform_id> platforms(platform_count);
  if (!check(clGetPlatformIDs(platform_count, platforms.data(), nullptr), "clGetPlatformIDs list")) {
    return 1;
  }

  cl_device_id device = nullptr;
  for (cl_platform_id platform : platforms) {
    cl_uint device_count = 0;
    cl_int ret = clGetDeviceIDs(platform, CL_DEVICE_TYPE_GPU, 1, &device, &device_count);
    if (ret == CL_SUCCESS && device_count > 0 && device != nullptr) {
      break;
    }
  }
  if (device == nullptr) {
    std::printf("FAIL clGetDeviceIDs GPU: no GPU device\n");
    return 1;
  }

  char name[256] = {};
  clGetDeviceInfo(device, CL_DEVICE_NAME, sizeof(name), name, nullptr);
  std::printf("device=%s\n", name);

  cl_context context = clCreateContext(nullptr, 1, &device, nullptr, nullptr, &err);
  if (!check(err, "clCreateContext") || context == nullptr) {
    return 1;
  }

  cl_command_queue queue = clCreateCommandQueue(context, device, 0, &err);
  if (!check(err, "clCreateCommandQueue") || queue == nullptr) {
    clReleaseContext(context);
    return 1;
  }

  constexpr size_t frame_size = 512 * 256 * 3 / 2;
  constexpr int temporal_skip = 4;
  constexpr size_t history_size = (temporal_skip + 1) * frame_size;
  constexpr size_t output_size = 2 * frame_size;

  std::vector<uint8_t> input(history_size);
  for (size_t i = 0; i < input.size(); ++i) {
    input[i] = static_cast<uint8_t>(i & 0xff);
  }

  cl_mem history = clCreateBuffer(context, CL_MEM_READ_WRITE, history_size, nullptr, &err);
  if (!check(err, "clCreateBuffer history") || history == nullptr) {
    return 1;
  }
  cl_mem output = clCreateBuffer(context, CL_MEM_READ_WRITE, output_size, nullptr, &err);
  if (!check(err, "clCreateBuffer output") || output == nullptr) {
    return 1;
  }

  check(clEnqueueWriteBuffer(queue, history, CL_TRUE, 0, input.size(), input.data(), 0, nullptr, nullptr),
        "clEnqueueWriteBuffer history");

  for (int i = 0; i < temporal_skip; ++i) {
    char label[128] = {};
    std::snprintf(label, sizeof(label), "same-buffer copy shift i=%d", i);
    check(clEnqueueCopyBuffer(queue, history, history, (i + 1) * frame_size, i * frame_size,
                              frame_size, 0, nullptr, nullptr), label);
  }
  check(clFinish(queue), "clFinish after same-buffer copies");

  cl_buffer_region region = {temporal_skip * frame_size, frame_size};
  cl_mem last_frame = clCreateSubBuffer(history, CL_MEM_READ_WRITE, CL_BUFFER_CREATE_TYPE_REGION, &region, &err);
  check(err, "clCreateSubBuffer last_frame");

  check(clEnqueueCopyBuffer(queue, history, output, 0, 0, frame_size, 0, nullptr, nullptr),
        "copy history[0] to output[0]");
  if (last_frame != nullptr) {
    check(clEnqueueCopyBuffer(queue, last_frame, output, 0, frame_size, frame_size, 0, nullptr, nullptr),
          "copy last_frame subbuffer to output[1]");
  }
  check(clFinish(queue), "clFinish after output copies");

  std::vector<uint8_t> out(output_size);
  check(clEnqueueReadBuffer(queue, output, CL_TRUE, 0, out.size(), out.data(), 0, nullptr, nullptr),
        "clEnqueueReadBuffer output");

  uint64_t checksum = 0;
  for (uint8_t b : out) {
    checksum += b;
  }
  std::printf("checksum=%llu bytes=%zu\n", static_cast<unsigned long long>(checksum), out.size());

  if (last_frame != nullptr) {
    clReleaseMemObject(last_frame);
  }
  clReleaseMemObject(output);
  clReleaseMemObject(history);
  clReleaseCommandQueue(queue);
  clReleaseContext(context);
  return 0;
}
