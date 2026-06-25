# Panda/CAN Pipeline

- VERIFIED: Python `pandad` wrapper is always registered (`system/manager/process_config.py:126`).
- VERIFIED: wrapper flashes/recover Pandas, writes `PandaSignatures`, checks health, and then spawns native `./pandad` with connected serials (`selfdrive/pandad/pandad.py:24`, `selfdrive/pandad/pandad.py:39`, `selfdrive/pandad/pandad.py:86`, `selfdrive/pandad/pandad.py:139`, `selfdrive/pandad/pandad.py:172`).
- INFERRED: CAN data enters the rest of openpilot through native pandad cereal services such as `can`, `sendcan`, `pandaStates`, and `carOutput`, based on `cereal/services.py:26`, `cereal/services.py:29`, `cereal/services.py:34`, and `cereal/services.py:42`.
- UNKNOWN: actual Panda USB presence, firmware flashing, and safety-mode behavior require hardware runtime validation.


## Confidence

All bullets labelled VERIFIED are direct source citations from commit `3ad69b20b2c38172ea24c8388354ee95eca8412a`. INFERRED bullets are cross-process relationships derived from matching services/params/VisionIPC names; runtime timing and hardware availability remain UNKNOWN unless separately validated on target hardware.
