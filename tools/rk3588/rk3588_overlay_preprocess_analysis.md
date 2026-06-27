# RK3588 주행 경로 Overlay 전처리 분석 보고서

작성일: 2026-04-25
대상 장비: RK3588 / Orange Pi 5
대상 코드: openpilot RK3588 NPU 포팅 코드

## 요약

현재 overlay 이상은 ONNX 모델을 RKNN으로 변환하는 과정의 주된 오류가 아니라, `webcamerad`/video 입력이 `modeld` 전처리 단계에서 잘못 해석되는 문제였다.

확인된 핵심 원인은 두 가지다.

1. 1280x720 webcam 입력은 tight NV12 버퍼인데, `modeld`는 Qualcomm/VENUS padded NV12 layout을 기준으로 frame buffer를 읽고 있었다.
2. `pc/unknown` 카메라 설정이 simulator/TICI AR0231 intrinsics를 사용해, 1280x720 webcam/video 입력 warp가 과도하게 확대되고 하단이 반복/클리핑됐다.

수정 후 실제 GUI에서 camera preview 위에 녹색 주행 경로 overlay가 출력되는 것을 확인했다.

검증 캡처:

`/tmp/openpilot_ui_webcam_overlay_fixed.png`

## 입력 파일

사용자가 언급한 파일명은 `day.mp3`였지만, 현재 작업 경로에는 주행 영상 파일로 `day.mp4`가 존재했다.

확인된 영상 정보:

- 파일: `day.mp4`
- 크기: 약 1.7 GB
- 해상도: 1920x1080
- FPS: 30.000
- 프레임 수: 107910

## 모델 변환 검증

RKNN 변환 자체가 overlay 이상을 만드는지 확인하기 위해 동일한 전처리 입력을 ONNX reference와 RKNN에 넣어 비교했다.

주의할 점:

- 기존 FLOAT16 ONNX를 ONNXRuntime CPU에서 직접 reference로 사용하면 일부 연산에서 부정확한 비교가 발생했다.
- 따라서 vision ONNX를 FP32 reference로 변환한 뒤 비교했다.

대표 비교 결과:

| 대상 | MAE | Relative MAE | Correlation | Cosine |
| --- | ---: | ---: | ---: | ---: |
| vision full output | 0.081435 | 0.020906 | 0.999926 | 0.999928 |
| vision hidden_state | 0.002479 | 0.070183 | 0.997261 | 0.997285 |

이 수치는 RKNN vision 출력이 ONNX FP32 reference와 매우 유사하다는 의미다. 따라서 overlay 이상 현상의 1차 원인은 RKNN 변환 오류가 아니라고 판단했다.

이전 video sample batch 비교에서도 같은 결론이 나왔다.

| 대상 | Correlation | Relative MAE |
| --- | ---: | ---: |
| vision full output | 0.999979 | 0.015581 |
| vision hidden_state | 0.997469 | 0.067368 |
| policy output | 0.999903 | 0.028227 |

## 전처리 Dump 검증

전처리 입력을 명확하게 확인하기 위해 다음 도구를 추가했다.

`tools/rk3588/dump_model_preprocess_video.py`

이 도구는 실제 `modeld`와 같은 warp pkl, `make_input_queues`, tinygrad Tensor 경로를 사용해서 video frame을 모델 입력 tensor로 변환하고, 다음 산출물을 저장한다.

- 원본 resize frame
- model input previous 6ch 복원 이미지
- model input current 6ch 복원 이미지
- 단순 resize reference 6ch 복원 이미지
- current vs simple side-by-side 이미지
- `.npz` 형태의 실제 `img`, `big_img`, transform matrix dump

수정 후 dump 명령:

```bash
env -u DEBUG USE_WEBCAM=1 WEBCAM_WIDTH=1280 WEBCAM_HEIGHT=720 \
  uv run python tools/rk3588/dump_model_preprocess_video.py \
  --video day.mp4 \
  --frame 330 \
  --cam-width 1280 \
  --cam-height 720 \
  --device-type pc \
  --sensor unknown \
  --output-dir /tmp/rk3588_preprocess_report_fixed
```

수정 후 주요 출력:

```text
warp_pkl=/home/orangepi/openpilot/selfdrive/modeld/models/driving_warp_1280x720_webcam_tinygrad.pkl
main_tfm=
[[ 1.0000000e+00  1.7912843e-15  3.8400000e+02]
 [-1.9297715e-17  1.0000000e+00  3.1239999e+02]
 [ 3.3881318e-21  4.6648028e-18  1.0000000e+00]]
current_6ch min=27 max=233 mean=131.688 std=28.352
simple_6ch  min=25 max=223 mean=129.558 std=30.407
```

전처리 비교 이미지:

`/tmp/rk3588_preprocess_report_fixed/compare_current_vs_simple.png`

## 원인 1: NV12 Buffer Layout 불일치

`webcamerad`에서 들어오는 1280x720 NV12 frame은 tight layout이다.

```text
1280 * 720 * 3 / 2 = 1382400 bytes
```

하지만 기존 `modeld` 경로는 `get_nv12_info(1280, 720)`를 사용했고, 이 값은 padded layout을 반환한다.

```text
stride=1280
y_height=736
uv_height=368
size=2220032
```

즉 실제 buffer는 1,382,400 bytes인데 전처리 코드는 2,220,032 bytes layout처럼 읽고 있었다. 이 때문에 UV offset이 틀어지고, 모델 입력 이미지에 색 깨짐과 비정상 패턴이 발생했다. 이전에 `modeld`가 초반 frame 이후 죽던 현상도 이 buffer layout mismatch와 일관된다.

수정:

- `USE_WEBCAM=1`일 때 tight NV12 layout을 사용하도록 `get_modeld_nv12_info()` 추가
- webcam용 warp pkl 이름에 `_webcam` suffix 부여
- `modeld`도 동일 helper를 사용하도록 변경

관련 파일:

- `selfdrive/modeld/helpers.py`
- `selfdrive/modeld/modeld.py`
- `selfdrive/modeld/models/driving_warp_1280x720_webcam_tinygrad.pkl`

## 원인 2: Camera Intrinsics 불일치

기존 `DEVICE_CAMERAS[("pc", "unknown")]`는 simulator/TICI AR0231 설정을 사용한다.

```text
width=1928
height=1208
focal=2648
```

하지만 현재 webcam/video 입력은 1280x720이다. 이 상태에서 warp matrix를 만들면 입력이 과도하게 확대되고 하단이 clip되어, 모델 입력에서 road crop이 정상적으로 들어가지 않았다.

문제 상황의 대표 transform:

```text
[[2.9098902, 0, 219.06813],
 [0, 2.9098902, 465.48923],
 [0, 0, 1]]
```

수정 후 `USE_WEBCAM=1`, `WEBCAM_WIDTH=1280`, `WEBCAM_HEIGHT=720`, `WEBCAM_FOCAL=910.0` 기준 transform:

```text
[[1.0, 0.0, 384.0],
 [0.0, 1.0, 312.4],
 [0.0, 0.0, 1.0]]
```

수정:

- `USE_WEBCAM=1`일 때 `pc/unknown` camera config를 webcam 해상도와 focal 기반으로 override
- 기본 focal은 `910.0`
- 실제 장착 카메라 렌즈/FOV가 다르면 `WEBCAM_FOCAL`로 조정 가능

관련 파일:

- `common/transformations/camera.py`

## GUI 확인

수정 후 다음 환경으로 실제 GUI를 실행했다.

```bash
env -u DEBUG \
  XDG_RUNTIME_DIR=/run/user/1000 \
  DISPLAY=:0 \
  XAUTHORITY=/run/user/1000/.mutter-Xwaylandauth.LL1VN3 \
  BIG=1 \
  USE_WEBCAM=1 \
  ROAD_CAM=0 \
  WEBCAM_WIDTH=1280 \
  WEBCAM_HEIGHT=720 \
  WEBCAM_FPS=5 \
  WEBCAM_FOURCC=MJPG \
  WEBCAM_FLIP=none \
  OPENPILOT_MODELD_BACKEND=rknn \
  MODELD_POLICY_BACKEND=auto \
  uv run python tools/rk3588/run_live_webcam_rknn.py
```

확인 결과:

- `webcamerad`, `ui`, `soundd`, `modeld`, `calibrationd`, `plannerd` 모두 alive 상태 유지
- `modeld`가 이전처럼 초반 frame에서 죽지 않음
- 실제 화면에서 camera preview가 출력됨
- camera preview 위에 녹색 주행 경로 overlay가 출력됨

스크린샷:

`/tmp/openpilot_ui_webcam_overlay_fixed.png`

## Runner 보강

GUI 확인용 runner도 함께 보강했다.

`tools/rk3588/run_live_webcam_rknn.py`

변경 내용:

- `CarParams.notCar=False`로 설정해서 onroad car UI 경로를 타도록 변경
- `wheelbase`, `steerRatio` 기본값 설정
- `selfdriveState`, `onroadEvents`를 publish해서 UI alert/spinner 상태를 줄임

## 현재 산출물

주요 산출물:

- 전처리 dump 도구: `tools/rk3588/dump_model_preprocess_video.py`
- GUI 실행 도구: `tools/rk3588/run_live_webcam_rknn.py`
- webcam tight NV12 warp pkl: `selfdrive/modeld/models/driving_warp_1280x720_webcam_tinygrad.pkl`
- 고정 전처리 dump: `/tmp/rk3588_preprocess_report_fixed`
- GUI overlay 캡처: `/tmp/openpilot_ui_webcam_overlay_fixed.png`

주의:

- `selfdrive/modeld/models/driving_warp_1280x720_webcam_tinygrad.pkl`는 현재 `.gitignore`에 의해 ignored 상태다. 배포/커밋 대상으로 포함하려면 강제 추가하거나 ignore rule을 조정해야 한다.

## 결론

ONNX/RKNN 모델 출력은 충분히 유사했다. Overlay가 정상적으로 출력되지 않았던 핵심 원인은 모델 변환이 아니라, webcam/video 입력 전처리의 buffer layout과 camera intrinsics 불일치였다.

수정 후 실제 RK3588 NPU backend로 GUI를 실행했을 때 camera preview와 주행 경로 overlay가 함께 출력되는 것을 확인했다.

남은 작업은 실제 차량 장착 카메라 기준의 `WEBCAM_FOCAL`/캘리브레이션 튜닝이다. 현재 기본값 `910.0`은 정상 동작 확인용으로는 충분하지만, 실제 주행 overlay 위치 정확도는 렌즈 FOV와 장착 각도에 맞춰 추가 조정해야 한다.
