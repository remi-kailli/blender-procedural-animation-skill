# An arm, a hand or a paw moves like a plank

**Doubt answered:** how do I loosen a limb that keeps its bones and its length?
**In one line:** joints bend **one after another**: the elbow leads, the wrist follows, the hand comes last; when the hand ends its rise, the elbow is already going down.

## Signs
A straight arm turns around the shoulder; a paw keeps the same angle to the ground through the whole swing. Bending only the hand, or adding ease-outs, does not help.

## Classical practice
- **Rise:** the elbow leaves while the hand hangs; the elbow arrives; the wrist arrives; the hand straightens.
- **Descent:** the elbow goes down with the hand still up; near the bottom the arm is straight and the hand late.
- **Change of direction:** the elbow leaves the other way while the hand ends its trip.
- **Circle:** the elbow guides.
- First ask where the action starts. For a large gesture, the hips.
- **Paw or swinging hand in a walk:** it drags, folded back, as the limb advances, then turns over just before it lands.

The result is an impression of curve made of straight segments, not a rubber arm.

## 3D adaptation
- Use joint rotations (FK) for these gestures. Starting point: elbow 1 to 2 frames after the shoulder, wrist 1 to 2 after the elbow.
- With a hand driven by IK, the hand leads and the lag disappears: animate its rotation late, or switch to FK.
- Joint limits and constant lengths remain, even where a drawing would bend the wrong way.
- Paw: three offset curves, elbow, wrist, digits; digits reach their fold after the wrist. At loading, wrist and elbow give a little and the shoulder blade rises. The planted point does not slide: all the suppleness is above it.
- Drop the lag at a grip or an impact, and when the hand has too few frames to turn over.
- It can be overdone: an ordinary gesture needs little.

## Check
- Shoulder, elbow and wrist change direction on different frames, in that order. Out and back paths differ.
- Ask: "Does the elbow leave before the hand?"
