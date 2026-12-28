# Arc or straight line: which path?

**Doubt answered:** which trajectory for a hand, a head or a thrown object?
**In one line:** an arc by default, often a wave or a figure of eight; a straight line for a short direct trip, on purpose.

## Signs
The hand goes from pose to pose in a straight line, or out and back use exactly the same path.

## Classical practice
| Path | Use |
|---|---|
| Arc | Most actions |
| Wave, figure of eight | An action that continues or returns |
| Straight line, corner | Rarer; gives force |
| Long arc | A projectile at long range; at short range it looks straight |

Positions tighten in the bends and at the end, and spread between them.

## 3D adaptation
- Two IK keys give a straight line: add a passage key off the line, or animate with rotations.
- Back and forth of a hand or a head: separate the two paths to form a narrow eight.
- Plot the dots with `three-d-body-animation/scripts/motion_path.py`, in the shot camera.
- Hit, sharp pointing, start: the straight line is allowed. A robot or a machine tool may need it everywhere.

## Check
- Each straight line has a reason. Dots tight in the bends, wide between them.
- Ask: "Is the path of the hand pleasing by itself?"
