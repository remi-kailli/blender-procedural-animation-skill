# The computed middle is wrong

**Doubt answered:** what goes between two poses instead of an average?
**In one line:** the passage shows **what really happens at that instant**, and a shape changes only when something touches it.

## Signs
An object deforms before the hit, a foot leaves the ground in one piece, a finger pivots straight, a face loses its volume halfway.

## Classical practice
| Situation | Average, false | Right passage |
|---|---|---|
| Struck object | Half deformed, tool still in the air | Intact until the contact |
| Drop that falls | Already bursting | Drop until the surface |
| Elastic ball | Flat before touching | Round or slightly long until the contact |
| Foot that leaves | Whole foot in the air, tip down | Heel up, front of the foot still on the ground |
| Finger that opens | Straight, halfway | Root opens first, tip still bent |
| Head from side to side | Flat face | A real front view, in volume |

## 3D adaptation
- Interpolation makes these averages by itself; look for them at each transition.
- Shape of a struck object: key it intact on the **last frame before the contact**, then stepped interpolation or a key right at the contact.
- Foot: roll onto the front, then lift. Unfolding limb: root to tip, 1 or 2 frames apart (starting point).
- Look at the middle frame of **each** transition alone. If it makes no sense when stopped, pose it again.
- Large turn of the head or hand: check the rotation path; a badly chosen interpolation of rotations can take the long way round.

## Check
- No motion or deformation of an object before the contact frame.
- Ask: "Is the middle frame, alone, a possible action?"
