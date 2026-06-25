# Panda And CAN Pipeline

## Panda Discovery And Firmware

1. VERIFIED: Python `pandad` wrapper is registered as an always-run process (`system/manager/process_config.py:126`).
2. VERIFIED: `flash_panda()` connects to a Panda, computes expected firmware signature, flashes when bootstub/signature mismatch is detected, recovers bootstub if needed, and verifies the final signature (`selfdrive/pandad/pandad.py:24`, `selfdrive/pandad/pandad.py:32`, `selfdrive/pandad/pandad.py:39`, `selfdrive/pandad/pandad.py:44`, `selfdrive/pandad/pandad.py:56`).
3. VERIFIED: wrapper handles missing internal panda, DFU recovery, Panda sorting, signature logging, health checks, and finally spawns native `./pandad` with connected serials (`selfdrive/pandad/pandad.py:93`, `selfdrive/pandad/pandad.py:103`, `selfdrive/pandad/pandad.py:131`, `selfdrive/pandad/pandad.py:139`, `selfdrive/pandad/pandad.py:141`, `selfdrive/pandad/pandad.py:172`).

## Car Interface Startup

1. VERIFIED: `card` subscribes to raw `can`, and `pandaStates`/`carControl`/`onroadEvents`/`carControlSP`, then publishes `sendcan`, `carState`, `carParams`, `carOutput`, `liveTracks`, and `carParamsSP` (`selfdrive/car/card.py:75`, `selfdrive/car/card.py:76`, `selfdrive/car/card.py:77`).
2. VERIFIED: when no interface is injected, `card` waits for CAN, reads experimental longitudinal setting and Panda count, consults cached/fixed fingerprint params, calls `get_car()`, configures sunnypilot interface extensions, creates RadarInterface, and marks `FirmwareQueryDone` (`selfdrive/car/card.py:91`, `selfdrive/car/card.py:99`, `selfdrive/car/card.py:102`, `selfdrive/car/card.py:108`, `selfdrive/car/card.py:110`, `selfdrive/car/card.py:111`, `selfdrive/car/card.py:117`).
3. VERIFIED: `card` writes `CarParams`, `CarParamsCache`, `CarParamsPersistent`, `CarParamsSP`, `CarParamsSPCache`, and `CarParamsSPPersistent` (`selfdrive/car/card.py:171`, `selfdrive/car/card.py:173`, `selfdrive/car/card.py:174`, `selfdrive/car/card.py:177`, `selfdrive/car/card.py:181`).

## Runtime CAN Loop

1. VERIFIED: `state_update()` drains raw CAN, updates `CarInterface`, optionally updates mock state, updates RadarInterface tracks, updates subscribed control messages, and computes cruise helper state (`selfdrive/car/card.py:197`, `selfdrive/car/card.py:200`, `selfdrive/car/card.py:204`, `selfdrive/car/card.py:208`, `selfdrive/car/card.py:211`, `selfdrive/car/card.py:222`).
2. VERIFIED: `state_publish()` periodically publishes `carParams`, always publishes `carOutput` and `carState`, publishes `liveTracks` when radar data exists, and periodically publishes `carParamsSP` (`selfdrive/car/card.py:233`, `selfdrive/car/card.py:236`, `selfdrive/car/card.py:243`, `selfdrive/car/card.py:249`, `selfdrive/car/card.py:257`, `selfdrive/car/card.py:263`).
3. VERIFIED: `controls_update()` initializes the interface once controls are ready, sets `ControlsReady`, applies `carControl` to generate CAN sends, and publishes `sendcan` (`selfdrive/car/card.py:270`, `selfdrive/car/card.py:273`, `selfdrive/car/card.py:279`, `selfdrive/car/card.py:281`, `selfdrive/car/card.py:284`, `selfdrive/car/card.py:285`).

## Security/Safety Notes

1. VERIFIED: `SecOCKey` is marked `DONT_LOG` in params (`common/params_keys.h:101`).
2. VERIFIED: if SecOC is required and not on release branch, card can copy a user key from `/cache/params/SecOCKey` and attach it to car state/controller objects when valid (`selfdrive/car/card.py:145`, `selfdrive/car/card.py:148`, `selfdrive/car/card.py:155`, `selfdrive/car/card.py:159`).
3. UNKNOWN: actual safety model selection, Panda USB reliability, bus traffic, and SecOC correctness require hardware validation.

