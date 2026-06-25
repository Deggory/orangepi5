# Logging And Replay Pipeline

## Logging Services

1. VERIFIED: `loggerd`, `encoderd`, `stream_encoderd`, `logmessaged`, `deleter`, and `uploader` are process-managed (`system/manager/process_config.py:97`, `system/manager/process_config.py:98`, `system/manager/process_config.py:99`, `system/manager/process_config.py:100`, `system/manager/process_config.py:123`, `system/manager/process_config.py:136`).
2. VERIFIED: `loggerd_thread()` subscribes to all loggable services from generated `services`, skipping non-loggable non-encoder and livestream encode services (`system/loggerd/loggerd.cc:212`, `system/loggerd/loggerd.cc:225`, `system/loggerd/loggerd.cc:226`, `system/loggerd/loggerd.cc:229`).
3. VERIFIED: logger route rotation writes the current route param and rotates either when encoders are ready or timeout fallback triggers (`system/loggerd/loggerd.cc:24`, `system/loggerd/loggerd.cc:32`, `system/loggerd/loggerd.cc:36`, `system/loggerd/loggerd.cc:51`, `system/loggerd/loggerd.cc:246`, `system/loggerd/loggerd.cc:247`).

## Encoder Flow

1. VERIFIED: encoderd chooses V4L encoder under `QCOM2` and ffmpeg encoder otherwise (`system/loggerd/encoderd.cc:6`, `system/loggerd/encoderd.cc:9`).
2. VERIFIED: encoder threads connect to `VisionIpcClient("camerad", stream_type)`, initialize encoders from VisionIPC buffer dimensions, receive frames with `VisionIpcBufExtra`, sync encoders by frame id, rotate by segment length, encode frames, and optionally generate thumbnails (`system/loggerd/encoderd.cc:48`, `system/loggerd/encoderd.cc:52`, `system/loggerd/encoderd.cc:63`, `system/loggerd/encoderd.cc:82`, `system/loggerd/encoderd.cc:96`, `system/loggerd/encoderd.cc:101`, `system/loggerd/encoderd.cc:111`, `system/loggerd/encoderd.cc:120`).
3. VERIFIED: main encoderd discovers available camerad streams, starts one encoder thread per stream, and supports `--stream` mode (`system/loggerd/encoderd.cc:131`, `system/loggerd/encoderd.cc:140`, `system/loggerd/encoderd.cc:142`, `system/loggerd/encoderd.cc:154`, `system/loggerd/encoderd.cc:162`).

## Encode Data In Loggerd

1. VERIFIED: loggerd writes encoder data to video files only after keyframes and always writes encode index packets into the qlog stream (`system/loggerd/loggerd.cc:67`, `system/loggerd/loggerd.cc:72`, `system/loggerd/loggerd.cc:82`, `system/loggerd/loggerd.cc:103`, `system/loggerd/loggerd.cc:109`, `system/loggerd/loggerd.cc:115`).
2. VERIFIED: loggerd queues future-segment encode packets until rotation and drops oversized queues (`system/loggerd/loggerd.cc:119`, `system/loggerd/loggerd.cc:159`, `system/loggerd/loggerd.cc:161`, `system/loggerd/loggerd.cc:170`, `system/loggerd/loggerd.cc:175`).
3. VERIFIED: `userFlag` can preserve the current segment and add the route to `AthenadRecentlyViewedRoutes` (`system/loggerd/loggerd.cc:189`, `system/loggerd/loggerd.cc:193`, `system/loggerd/loggerd.cc:205`, `system/loggerd/loggerd.cc:207`).

## Replay

1. VERIFIED: replay writes `CarParams` and `CarParamsPersistent` from route events before replaying (`tools/replay/replay.cc:181`, `tools/replay/replay.cc:192`, `tools/replay/replay.cc:193`).
2. VERIFIED: replay creates a VisionIPC camera server unless `REPLAY_FLAG_NO_VIPC` is set (`tools/replay/replay.cc:198`, `tools/replay/replay.cc:206`).
3. VERIFIED: replay publishes messages through `PubMaster` or updates an attached `SubMaster`; camera encode-index events are converted to camera frames sent through `CameraServer` (`tools/replay/replay.cc:215`, `tools/replay/replay.cc:218`, `tools/replay/replay.cc:226`, `tools/replay/replay.cc:232`, `tools/replay/replay.cc:247`).
4. VERIFIED: replay stream thread publishes events with timing synchronization and waits for camera frames to be sent before progressing (`tools/replay/replay.cc:252`, `tools/replay/replay.cc:269`, `tools/replay/replay.cc:271`, `tools/replay/replay.cc:309`, `tools/replay/replay.cc:325`).

## Unknowns

- UNKNOWN: Actual route segment integrity, encoder behavior, and replay determinism require running logger/replay tests or inspecting logs.

