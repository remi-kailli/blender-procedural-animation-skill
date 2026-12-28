# Action of a living being, from zero to the final render

The chain for an articulated person, animal or creature that performs a strong action (jump, leap, run, fall, fight) in a set. Follow the order: each stage avoids an expensive redo of the next one.

## The chain
| Stage | Product | Judged on | Detail |
|---|---|---|---|
| 1. Character sheet | neutral views, plus the same in clay without fur or clothing | agreement between views | `three-d-modeling/references/reference-sheets.md` |
| 2. Golden poses of the whole sequence | one picture per pose in the shot camera, plus its view at 90 degrees | action named without a caption, anatomy, identity | `references/pose-matching.md` |
| 2b. Breakdowns | A→B→C sheet, sourced real motion, one pose per change of support | both-ways test | `references/breakdown-logic.md` |
| 3. Clay of **each** golden pose | the picture of the pose redone in clay, matching the original | overlay | `three-d-rigging/references/drawn-volume-correctives.md` |
| 4. Volumes drawn per pose | masses traced on the clay, common bone lengths | grey against clay: side, three-quarter, front | same |
| 5. One skin, one skeleton, correctives | a single surface carried by the bones | extreme and in-between poses in grey | same |
| 6. Motion | physical path, supports, limbs, lags | **every** frame in grey, then video | this document |
| 7. Light and coat, cloth or materials | in parallel, each in its own copy | shot image beside the reference | `three-d-lookdev/references/workbench.md`, `three-d-modeling/references/furred-animals.md` |
| 8. Render | a few test frames at final quality, then everything | frames, then playback | § Render |

Stages 3 to 5 matter when bending the neutral model loses its drawing; a rigid robot or a simple toy can skip them, in writing. Settle each stage before the next, above all 2, 5 and 6. Never start the long render to show a movement: a grey preview costs a fraction of it and shows every body defect.

## Write the motion as a pure function
`at(frame) -> bones, corrective weights, head`. No open scene, no hidden state: many settings can be tried and measured quickly, then the keys are written on the skeleton. The skin is never retouched frame by frame.

1. **Golden poses in world coordinates.** Each pose is read on its picture, then placed in the set by a single translation. Supports shared by two poses are in the same place.
2. **One instant per event**, named in the code: last push, apex, first contact, contact of the other limbs, absorption. Everything else is tied to them.
3. **Trunk:** interpolation that never overshoots its keys (monotone cubic), for the **shape** only; the position comes from the centre of gravity (`references/weight-and-gravity.md`).
4. **Supporting limbs:** contact point fixed in the frame of its support (the world for a still floor), middle joint solved from the bone lengths. **Airborne limbs:** interpolate the angles of each segment, never the position of the tip. Constant lengths everywhere.
5. **Support → flight:** at take-off as at landing, the angles are computed from the supported pose of that exact frame, otherwise the limb jumps.
6. **Lags:** head slightly after the chest, each link of a tail or other appendage a little after the previous one.
7. **Living end:** small variations of the last pose (breathing, gaze, appendages), supports still.
8. **Camera:** follow a point of the set or a smoothed body path with a soft start and stop; check that the whole body, appendages included, stays in frame at its highest point.

## One corrective per drawn pose
Two poses that look alike (gathered at the start, gathered on arrival) do not have the limbs in the same place: each has its own clay, volumes and corrective. The weight is driven by the joint angle, or by the phase of the motion when two correctives share the same angles; the new one then replaces the old one instead of adding to it. When the limbs take the weight at different instants, weight the corrective **per limb**: a single weight creases the thigh or crumples the shoulder for a few frames.

## Checks in figures, before looking
Probe every frame, without rendering:
- joint limits and twist of each bone (`scripts/joint_limits_audit.py`, limits adapted to the species);
- speed and acceleration of the joints: an isolated peak locates a hitch;
- extension of each supporting limb: under about 95 % of its length as a starting alert;
- contact points: still during support, never under the surface;
- neck and trunk length on every frame: a neck that shrinks does not show in skin tests;
- skin stretch, with the rest position of the worst points.

Then look: a sheet of all the frames of the action, consecutive and large enough; then the video. Measurements find the hitches, the eye finds the wrong poses.

## Frequent causes of a redo
- Generic volumes simply bent: the pose is right and the character loses its drawing. Draw the volumes of each pose.
- Face count blamed by mistake: check shape and masses first; a light skin is often enough.
- Shoulder and upper limb modelled as one block: a hump hides the neck.
- Landing supports too far ahead: lower limb lying flat, wrists or ankles broken. Move the body or the support.
- Heel raised before the hip rises: the knee dives to the ground during the push. Hip, knee, ankle, toes, in that order.
- Acting added without a request: keep the golden pose, propose the rest.
- Trunk interpolated between two airborne poses: the body floats, even when the motion is smooth (`references/weight-and-gravity.md`).

## Work in parallel
Motion, light and surface work share no file: one agent per subject, each in its own working copy, heavy assets linked read-only. Give each one: the files it owns, those it must not touch, the reference pictures, the current state, the ranked list of gaps, the test commands, a memory limit. Forbid stopping a program by its name. Merge, then redo the test frames together: a new light changes the colour of coat, skin and cloth. Correct the base colour then, not the approved light.

## Render
- Test frames at final quality: start, fastest or most extended instant, end. Measure the time and announce the total. Redo them after any change of motion: a more curved or stretched pose can open folds that the grey barely showed.
- Settle the last corrections on these frames before the full render (`procedural-blender-animation/references/field-lessons.md`).
- Short motion blur on a fast gesture, so the pose stays readable; compare two or three shutter values on the fastest frame.
- A render that resumes where it stopped: skip the frames already written, in a new folder for each version.
- Look at the first final frames during the computation, then a sheet spread over the shot and a slowed-down playback.
