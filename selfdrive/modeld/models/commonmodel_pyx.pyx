# distutils: language = c++
# cython: c_string_encoding=ascii, language_level=3

import numpy as np
cimport numpy as cnp
from libc.string cimport memcpy
from libc.stdint cimport uintptr_t

from msgq.visionipc.visionipc cimport cl_mem
from msgq.visionipc.visionipc_pyx cimport VisionBuf, CLContext as BaseCLContext
from .commonmodel cimport CL_DEVICE_TYPE_DEFAULT, cl_get_device_id, cl_create_context, cl_release_context
from .commonmodel cimport pack_nchw_u8_to_nhwc_fp16
from .commonmodel cimport mat3, ModelFrame as cppModelFrame, DrivingModelFrame as cppDrivingModelFrame, MonitoringModelFrame as cppMonitoringModelFrame


def pack_nchw_u8_to_nhwc_fp16_array(cnp.ndarray[cnp.uint8_t, ndim=4, mode="c"] arr):
  if arr.ndim != 4:
    raise ValueError("expected NCHW uint8 array")
  cdef int n = arr.shape[0]
  cdef int c = arr.shape[1]
  cdef int h = arr.shape[2]
  cdef int w = arr.shape[3]
  cdef cnp.ndarray out = np.empty((n, h, w, c), dtype=np.float16)
  pack_nchw_u8_to_nhwc_fp16(
    <const unsigned char*>cnp.PyArray_DATA(arr),
    <unsigned short*>cnp.PyArray_DATA(out),
    n, c, h, w,
  )
  return out


def pack_nchw_u8_to_nhwc_fp16_into(cnp.ndarray[cnp.uint8_t, ndim=4, mode="c"] arr,
                                   cnp.ndarray out):
  if arr.ndim != 4:
    raise ValueError("expected NCHW uint8 array")
  if out.ndim != 4 or out.dtype != np.float16:
    raise ValueError("expected NHWC float16 output array")
  if out.shape[0] != arr.shape[0] or out.shape[1] != arr.shape[2] or out.shape[2] != arr.shape[3] or out.shape[3] != arr.shape[1]:
    raise ValueError("output shape must be (N, H, W, C)")
  if not out.flags.c_contiguous:
    raise ValueError("output array must be C-contiguous")
  cdef int n = arr.shape[0]
  cdef int c = arr.shape[1]
  cdef int h = arr.shape[2]
  cdef int w = arr.shape[3]
  pack_nchw_u8_to_nhwc_fp16(
    <const unsigned char*>cnp.PyArray_DATA(arr),
    <unsigned short*>cnp.PyArray_DATA(out),
    n, c, h, w,
  )
  return out


cdef class CLContext(BaseCLContext):
  def __cinit__(self):
    self.device_id = cl_get_device_id(CL_DEVICE_TYPE_DEFAULT)
    self.context = cl_create_context(self.device_id)

  def __dealloc__(self):
    if self.context:
      cl_release_context(self.context)

cdef class CLMem:
  @staticmethod
  cdef create(void * cmem):
    mem = CLMem()
    mem.mem = <cl_mem*> cmem
    return mem

  @property
  def mem_address(self):
    return <uintptr_t>(self.mem)

def cl_from_visionbuf(VisionBuf buf):
  return CLMem.create(<void*>&buf.buf.buf_cl)


cdef class ModelFrame:
  cdef cppModelFrame * frame
  cdef int buf_size

  def __dealloc__(self):
    del self.frame

  def prepare(self, VisionBuf buf, float[:] projection):
    cdef mat3 cprojection
    memcpy(cprojection.v, &projection[0], 9*sizeof(float))
    cdef cl_mem * data
    data = self.frame.prepare(buf.buf.buf_cl, buf.width, buf.height, buf.stride, buf.uv_offset, cprojection)
    return CLMem.create(data)

  def buffer_from_cl(self, CLMem in_frames):
    cdef unsigned char * data2
    data2 = self.frame.buffer_from_cl(in_frames.mem, self.buf_size)
    return np.asarray(<cnp.uint8_t[:self.buf_size]> data2)


cdef class DrivingModelFrame(ModelFrame):
  cdef cppDrivingModelFrame * _frame

  def __cinit__(self, CLContext context, int temporal_skip):
    self._frame = new cppDrivingModelFrame(context.device_id, context.context, temporal_skip)
    self.frame = <cppModelFrame*>(self._frame)
    self.buf_size = self._frame.buf_size

  def prepare_cpu(self, VisionBuf buf, float[:] projection):
    if buf.buf.addr == <void *>0:
      raise BufferError("VisionBuf has no CPU mapping; use copy-first camerad for RKNN_PREPROCESS_BACKEND=cpp")
    cdef mat3 cprojection
    memcpy(cprojection.v, &projection[0], 9*sizeof(float))
    cdef unsigned char * data
    data = self._frame.prepare_cpu(<const unsigned char*>buf.buf.addr, buf.width, buf.height, buf.stride, buf.uv_offset, cprojection)
    return np.asarray(<cnp.uint8_t[:self.buf_size]> data)

  def prepare_cpu_remap(self, VisionBuf buf, float[:] projection):
    if buf.buf.addr == <void *>0:
      raise BufferError("VisionBuf has no CPU mapping; use copy-first camerad for RKNN_PREPROCESS_BACKEND=cpp_remap")
    cdef mat3 cprojection
    memcpy(cprojection.v, &projection[0], 9*sizeof(float))
    cdef unsigned char * data
    data = self._frame.prepare_cpu_remap(<const unsigned char*>buf.buf.addr, buf.width, buf.height, buf.stride, buf.uv_offset, cprojection)
    return np.asarray(<cnp.uint8_t[:self.buf_size]> data)

cdef class MonitoringModelFrame(ModelFrame):
  cdef cppMonitoringModelFrame * _frame

  def __cinit__(self, CLContext context):
    self._frame = new cppMonitoringModelFrame(context.device_id, context.context)
    self.frame = <cppModelFrame*>(self._frame)
    self.buf_size = self._frame.buf_size
