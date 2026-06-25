# Controls Pipeline

- VERIFIED: `controlsd` starts onroad for car platforms unless joystick mode is active (`system/manager/process_config.py:119`).
- VERIFIED: `Controls.__init__` waits for `CarParams` and `CarParamsSP`, constructs the car interface, subscribes to model/planner/state messages, and publishes `carControl`, `controlsState`, and `carControlSP` (`selfdrive/controls/controlsd.py:29`, `selfdrive/controls/controlsd.py:33`, `selfdrive/controls/controlsd.py:37`, `selfdrive/controls/controlsd.py:40`, `selfdrive/controls/controlsd.py:42`, `selfdrive/controls/controlsd.py:46`).
- VERIFIED: lateral controller selection depends on `steerControlType` and `lateralTuning` (`selfdrive/controls/controlsd.py:57`, `selfdrive/controls/controlsd.py:59`, `selfdrive/controls/controlsd.py:61`).
- VERIFIED: actuation consumes `longitudinalPlan`, `modelV2`, live parameters, car state, and MADS state before publishing controls (`selfdrive/controls/controlsd.py:90`, `selfdrive/controls/controlsd.py:126`, `selfdrive/controls/controlsd.py:216`, `selfdrive/controls/controlsd.py:222`).


## Confidence

All bullets labelled VERIFIED are direct source citations from commit `3ad69b20b2c38172ea24c8388354ee95eca8412a`. INFERRED bullets are cross-process relationships derived from matching services/params/VisionIPC names; runtime timing and hardware availability remain UNKNOWN unless separately validated on target hardware.
