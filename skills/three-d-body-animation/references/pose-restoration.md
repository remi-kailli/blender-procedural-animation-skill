# Restoring a distorted pose

Use this when a limb looks broken, twisted or impossible on a frame already animated. A hand in the right place proves nothing: the defect comes from the path between shoulder and hand.

## Usual cause
The pose had no golden pose, and the arm was written as a hand target plus a side for the elbow. Inverse kinematics reaches the target with any shoulder. Passing poses and the final pose are the most often forgotten: give them a golden pose too.

## Loop
1. **Measure every frame**, not only those reported. Arms in the frame of the chest: direction of the upper arm (azimuth, height), rotation of the humerus, bend, distance to the head. Legs, neck, feet: `scripts/joint_limits_audit.py`.
2. **Render the faulty frame without blur**, in the shot camera.
3. **Get the right pose from that frame:** draw it over, photograph it, or generate a reference picture with the same camera, body and set, asking to repair that limb only. Describe the anatomy plainly: height of the elbow, where the forearm comes back, where the fist is. Join an approved golden pose. This picture is a reference; it never replaces the frame.
4. **Translate the picture into joint angles**, not into a hand position. The function that writes the key refuses any angle out of limits.
5. **Compare** faulty, reference and model side by side, then check every frame again: repairing a pose moves the defect toward the passages.
6. Look at the held poses in full resolution: the skin can wrap around although the bones are within limits.

## Starting alerts, adult humanoid
Adapt them to the build and the rig, then write them in the project. Another species needs its own, read on a real recording.
| Measure | Alert |
|---|---|
| Upper arm horizontal or higher | more than about 35° behind the plane of the shoulders |
| Upper arm crossed in front of the chest | more than about 45° past the forward axis |
| Rotation of the humerus | internal about 90°, external about 100° |
| Elbow bend | more than about 140° |
| Raised arm, bent elbow | forearm that leaves outward |
| Skin twist of the arm from the clavicle | more than about 65°; visible wrapping well before 120° |
| Head against chest | about 75° |

## Useful points
- **Cocked strike or throw:** elbow at shoulder height, behind; the forearm comes back forward, hand near the chest or the head. Elbow above the shoulder with the forearm pointing backward: impossible.
- **Raised arm, nearly straight:** the rotation of the humerus hardly changes the silhouette; choose the one that cancels the skin twist.
- **Knee:** hip and ankle pull against each other. At each frame, search the pivot of the knee around the hip-ankle axis that respects both, with a pull toward the wanted pose, instead of setting the heading of the foot by hand.
- **Rear foot of a strike, a throw or a swing:** it pivots with the pelvis.
- **A final gesture needs a cause:** a limb raised without preparation seems to come from nowhere, even if the pose is beautiful. Start from the previous pose, let the body gather, then release the final pose.
- **Final pose:** compare several golden poses and discard those that need a control the rig does not have (jaw, fingers, spine bend).
