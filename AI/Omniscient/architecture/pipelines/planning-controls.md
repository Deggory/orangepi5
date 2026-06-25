# Planning And Controls Pipeline

## Planner Inputs And Outputs

1. VERIFIED: `plannerd` waits for `CarParams`, constructs `LaneDepartureWarning` and `LongitudinalPlanner`, publishes `longitudinalPlan`, `driverAssistance`, and `longitudinalPlanSP`, and subscribes to `carControl`, `carState`, `controlsState`, `liveParameters`, `radarState`, `modelV2`, and `selfdriveState` (`selfdrive/controls/plannerd.py:14`, `selfdrive/controls/plannerd.py:19`, `selfdrive/controls/plannerd.py:21`, `selfdrive/controls/plannerd.py:22`).
2. VERIFIED: planner updates on `modelV2`, publishes longitudinal planner output, computes lane departure warning, and sends `driverAssistance` (`selfdrive/controls/plannerd.py:25`, `selfdrive/controls/plannerd.py:27`, `selfdrive/controls/plannerd.py:28`, `selfdrive/controls/plannerd.py:32`, `selfdrive/controls/plannerd.py:36`).

## Radar Fusion

1. VERIFIED: `radard` waits for `CarParams`, subscribes to `modelV2`, `carState`, and `liveTracks`, and publishes `radarState` (`selfdrive/controls/radard.py:254`, `selfdrive/controls/radard.py:259`, `selfdrive/controls/radard.py:263`, `selfdrive/controls/radard.py:265`).
2. VERIFIED: `RadarD.update()` fuses live tracks with model leads and emits `leadOne`/`leadTwo` when model leads exist (`selfdrive/controls/radard.py:229`, `selfdrive/controls/radard.py:236`, `selfdrive/controls/radard.py:240`, `selfdrive/controls/radard.py:242`).
3. VERIFIED: `radarState` validity is derived from `sm.all_checks()` and then published (`selfdrive/controls/radard.py:230`, `selfdrive/controls/radard.py:248`, `selfdrive/controls/radard.py:251`).

## Control Loop

1. VERIFIED: `controlsd` waits for `CarParams` and `CarParamsSP`, constructs the vehicle interface, subscribes to planner/model/localization/state services, and publishes `carControl`, `controlsState`, and `carControlSP` (`selfdrive/controls/controlsd.py:29`, `selfdrive/controls/controlsd.py:33`, `selfdrive/controls/controlsd.py:37`, `selfdrive/controls/controlsd.py:40`, `selfdrive/controls/controlsd.py:42`, `selfdrive/controls/controlsd.py:46`).
2. VERIFIED: lateral controller selection depends on angle/PID/torque tuning (`selfdrive/controls/controlsd.py:57`, `selfdrive/controls/controlsd.py:59`, `selfdrive/controls/controlsd.py:61`).
3. VERIFIED: `state_control()` uses car state, live parameters, torque parameters, longitudinal plan, model output and MADS state to decide lateral/longitudinal activeness and actuator commands (`selfdrive/controls/controlsd.py:72`, `selfdrive/controls/controlsd.py:75`, `selfdrive/controls/controlsd.py:81`, `selfdrive/controls/controlsd.py:90`, `selfdrive/controls/controlsd.py:99`, `selfdrive/controls/controlsd.py:105`).
4. VERIFIED: longitudinal acceleration comes from `LongControl.update()`, lateral curvature is clipped from `modelV2.action.desiredCurvature`, and lateral controller outputs torque/angle (`selfdrive/controls/controlsd.py:121`, `selfdrive/controls/controlsd.py:126`, `selfdrive/controls/controlsd.py:128`).
5. VERIFIED: `publish()` sends `controlsState`, `carControl`, and `carControlSP` (`selfdrive/controls/controlsd.py:148`, `selfdrive/controls/controlsd.py:190`, `selfdrive/controls/controlsd.py:216`, `selfdrive/controls/controlsd.py:219`, `selfdrive/controls/controlsd.py:225`).

## CAN Boundary

1. INFERRED: `carControl` is a cereal command boundary from `controlsd` to `card`; `card` translates it to vehicle-specific CAN sends through `CI.apply()` and publishes `sendcan` (`selfdrive/controls/controlsd.py:219`, `selfdrive/car/card.py:270`, `selfdrive/car/card.py:284`, `selfdrive/car/card.py:285`).
2. UNKNOWN: Vehicle actuation safety, physical response, and controller tuning require hardware or replay validation.

