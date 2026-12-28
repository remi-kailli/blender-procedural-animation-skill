# Golden poses and pose fidelity

For every sequence of an articulated living being, biped or quadruped. A golden pose is the instant that carries the intention; a breakdown is the pose that explains how one becomes the next.

## Two references per pose
| | Reference 1: the visual | Reference 2: the opposite view |
|---|---|---|
| Shows | the image wanted, in the camera of the shot | the same frozen instant, camera turned 90 degrees |
| Used for | judging the scene | understanding depth: what is in front, behind, bent, loaded |
| Authority | **rules** | never a target: no position is measured on it |

Producing, reading and reproducing these pictures: `references/pose-matching.md`. Breakdowns: `references/breakdown-logic.md`.

Generate reference 1 from a real picture of the model, reference 2 from reference 1. Check each image before using it: number of limbs, contacts, near and far side. **A generated image often swaps the near and far leg**: compare the order of contacts with a real recording of the gait, then keep the silhouette and correct the limb.

## Measure, do not look
Two pictures side by side hide a back that is 20 degrees too upright. For each pose:
1. **Draw a skeleton on reference 1**, enlarged with a graduated grid: pelvis, neck base, ear, nose, shoulders, elbows, wrists, knuckles, hips, knees, ankles, toes, near and far side apart. Lay it over the image and look at it: a wrong point falsifies everything after it.
2. **Project the same points of the rig** in the same camera: `scripts/joint_limits_audit.py --project`.
3. **Compare**: `scripts/pose_skeleton_check.py`. Starting limits: 15 degrees per bone, 5 % of the standing height per distance.
4. **Show** reference and rig with their skeletons, then both laid over each other.

| Check | Catches | Misses |
|---|---|---|
| Tilt of each bone | trunk too upright, hanging limb | a bone turning on itself, depth |
| Side of the bend | reversed knee or elbow | a nearly straight limb |
| Distances between body parts | arm glued to the body, short stride | orientation of hands and feet |
| Orientation of hands, feet, kneecaps, head | palm or sole the wrong way | what happens between the poses |
| Joint limits on **every** frame | impossible twist between two good poses | likeness to the reference |

The first three come from the script. The fourth is looked at in close-up; the fifth is `joint_limits_audit.py` without `--project`.

**Distances to measure at least:** each hand and each elbow to the trunk, hand to hand, hand to head, shoulder to shoulder, hip to hip, knee to knee, foot to foot, foot to pelvis, head to pelvis. Angles alone are not enough: of two arms with the same tilt, one can be open and the other glued to the body. The gap between the shoulders against the gap between the hips shows the twist of the trunk; without it the body moves as a block. To recover a distance: move the clavicle, turn the chest against the pelvis, open the supports. Never lengthen a bone.

## Orientation of the ends
A 2D line does not say how a bone turns on itself. For each hand, foot, kneecap and for the head, look at reference and render in close-up: back of the hand or fingers, thumb, top or sole of the foot, face of the kneecap, tilt and heading of the face.
- In case of a gap or a doubt, `scripts/roll_sheet.py` renders several rotations in the real camera; choose the closest, then refine. Identical thumbnails mean the rotation does not reach the render: conclude nothing.
- Spread a large hand rotation between the shoulder (above all with a straight arm), the forearm and the wrist.
- **Check again after any refit:** an arm that changes depth changes the apparent orientation of its hand.

## When the numbers do not come down
- **The same bias on every pose** (the head too high everywhere, for example): suspect the landmark first. See where that point falls on the rendered rig, correct it, compute again. If it stays, it is a proportion.
- **Compare bone lengths first**, segment by segment, reference against rig, on the least foreshortened pose. The same gap on every pose is a proportion, not an angle.
- **Then compare the rig with the approved model sheet.** One segment far too long may be a modeling mistake, not the drawing's: correct the model.
- Otherwise the approved model rules: transpose the pose, and write which gap cannot close, with its figure. Never blame the proportions without having measured them.
- **Hips too high** shorten every stride and straighten the back. Check hip height before touching anything else.

- **A pose that asks more than the joint allows gives way**, not the anatomy. Write it in the remaining gaps.
- Drawn proportions differ: set the scale of the drawing on the least foreshortened segments, ignoring a limb that is clearly too long.

## Computing the pose without letting it cheat
An automatic fit satisfies the picture by any means. Impose from the start:
- the five checks together, angle and distance as a compromise; neither may crush the other;
- the depth read on the depth sheet, with a pull toward it;
- the joint limits and a minimum bend, about 10 to 15 degrees, so that a knee or elbow keeps a defined side;
- a chest that does not lie toward the camera to look shorter, and feet that do not cross;
- supports on the same ground, shared with the neighbouring poses;
- several starting points, with the twist of the trunk explored on both sides: a single solution can be a poor local one.

## The nearly straight limb
When a knee or elbow is almost straight, the side it points to depends on a tiny difference in depth. The pose looks right in side view, then the interpolation turns the kneecap while the foot stays on the ground: the shin twists.
- Under about 15 degrees of bend, take that side from the foot (knee) or from the hand and chest (elbow). Between about 15 and 40 degrees, blend gradually with the real plane of the limb.
- Bound the lateral gap between knee and foot at each frame, interpolation included.
- Loaded, the foot sets the direction; in the air, the foot follows the shin.

## Every frame
Run `scripts/joint_limits_audit.py` on the whole range after each change of pose, rhythm or support. Its default limits are alerts for a humanoid, to be adapted to the species. "LOOK AT" marks a fast variation: normal in a push or a strike, suspect elsewhere. Then look at the **consecutive** frames of the passages, cropped on the body, and at the three-quarter view: right golden poses prove nothing about what happens between them.

**Push from the ground:** hip, knee, ankle, toes, then chest and arms. If chest or arms rise too early while the centre of gravity is imposed, the pelvis goes down again and the knee dives. Check that the bend of the knee decreases without going up again until take-off.

Before delivering, compare the new version with the previous one on the five checks: correcting one often degrades another. Give the figures before and after, the limits exceeded and what was not looked at.

## Fitting a whole cycle
Fit the parameters of the motion on the real rig, all poses together: angles and distances, plus guards on every frame (reach under about 97 %, targets reached, ground, speed breaks). Without the guards the fit imitates the drawing with a knee that snaps. Poses drawn separately may ask for different strides from the hands and from the feet; feet on the ground win.

## Stage gate
In `three-d-modeling/templates/stages-animation.json` the pose stage carries `"measure": "pose_skeleton_check"`: `stage_gate.py done poses` is refused until the check has been run through `stage_gate.py measure` on the current files, and remaining gaps must be written with `--gaps`.
