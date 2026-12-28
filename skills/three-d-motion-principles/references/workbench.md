# Workbench: reading a motion, translating timing, testing one rule

General theory lives in `three-d-body-animation`: spacing and measures in `three-d-body-animation/references/timing-and-spacing.md`, passages in `three-d-body-animation/references/breakdown-logic.md`, the whole-body curve in `three-d-body-animation/references/line-of-action.md`, gravity in `three-d-body-animation/references/weight-and-gravity.md`. This file only says how to find the right sheet, apply it in 3D and prove its effect.

## 1. Read the motion, in this order
Stop at the first level that fails: a later level cannot repair an earlier one.
1. **Story.** What must be understood, and is it visible in the shot camera? If not, `references/unreadable-action.md`.
2. **Poses.** Held one after another without interpolation, do they tell the action? If not, correct the poses.
3. **Passages.** Is the middle frame of each transition possible, then meaningful? `references/wrong-in-between.md`, then `references/breakdown-with-intent.md`.
4. **Supports and weight.** What carries, what resists, what brakes? `references/missing-weight.md`.
5. **Durations.** Are slow and fast moments different? `references/rhythm-contrast.md`.
6. **Spacing and paths.** Where are the widest gaps, and what is the shape of the path? `references/arcs-and-straight-lines.md`.
7. **Offsets.** What leaves first, what stops last? `references/correct-but-stiff.md`.
8. **Soft parts, face, shakes.** Last, on an approved body.

Look at consecutive frames cropped on the part in doubt, then at real speed. A sheet of spaced thumbnails hides spacing defects.

## 2. Write the doubt
One sentence: action, body type or temperament, what hesitates, frames.
- Too vague: "Is the walk good?"
- Usable: "Between frames 40 and 56, how many frames per step for a slow, heavy character that carries a crate in front?"

If two sheets answer, take the one closest to the cause and note the other. If none answers, look in the sibling skills, then at a filmed reference. A rule recalled from memory is written "assumed" until it is tested.

## 3. Translate drawn timing into 3D
- **Frame rate.** Figures here are at 24 fps. Frames in another rate = frames x rate / 24. At 25 fps the same counts can be kept; at 30 or 60, convert.
- **On ones or on twos.** A drawing held for two frames doubles the duration between two drawings. Find out before copying a count: convert drawings to frames first.
- **Interpolation makes averages.** Between two keys, software gives a smooth middle. A chosen passage or spacing must be keyed.
- **Spacing.** Place the frames themselves for a gesture under about 6 frames; use tangents for longer ones. Read the evaluated positions, not only the curve: a parent, a constraint or a solver changes the path.
- **Impact.** Flat tangents at a contact brake before it. Break the tangent or put the far key after the contact.
- **Sudden change of shape.** Stepped interpolation, or a key right at the contact.
- **FK or IK.** Free gestures with joint rotations, planted or gripping ends with IK. An end led by IK erases the lag of the hand.
- **Offsets.** Shift keys in time, keep the amplitudes. None at a grip, a support or an impact.
- **Limits stay.** A drawing can cheat on lengths, joints and volumes. Here, limb length, joint limits and the absence of penetration hold, unless the brief asks for a declared stretch.
- **Motion blur** hides alternations of one frame and the tip of fast gestures. Judge these on the final render.
- **Simulation** gives neither an intent nor a chosen frame. Pose the accent, simulate what follows it.

## 4. Before/after test, 3 seconds
Aim: judge **one rule**. Same poses, starts, durations, camera, light and sound on both sides; only what the sheet says differs. Otherwise two animations are compared, not a rule.

1. **Scene.** A copy of the shot, or a small scene in a separate folder. Never write in the approved shot or its renders. Include the normal case and, if the sheet has one, its exception.
2. **Before.** An honest version that follows the current rules; do not weaken it so that the sheet wins.
3. **Rough previews** of both, all frames, fast display. Make a sheet of consecutive frames cropped on the gesture, before above after. Correct here.
4. **Checks on both versions:** penetrations on all frames, limb lengths, joint limits, planted feet. Measure the original too: a defect may already be in it.
5. **One final frame per version**, at the widest pose: hands, tail and props inside the frame.
6. **Render**, into an empty folder: frames left from an older camera or pose mix two versions.
7. **Edit side by side**, labelled, real speed, then slowed three times, then real speed again:
```
ffmpeg -i before.mp4 -i after.mp4 -filter_complex "[0:v][1:v]hstack=inputs=2" -an compare.mp4
```
8. **Watch it entirely** before showing it.

Several sheets on one shot: first test the one with the largest visible effect. If they must change together, list them with their frames and do not credit one of them with the result.

## 5. Decide
- **Kept:** write the values that worked in the production's own rules, with the shot conditions. Propose a measurable check if the defect came back twice.
- **Too much, not enough:** change the values, redo only the "after".
- **Refused:** note the reason in the production notes, so that it is not proposed again.
- **No visible difference at real speed:** remove the change; it only adds keys.

## 6. Add or correct a sheet
Keep the plan of the others: doubt answered, one line, signs, rules, check, limits. One problem per sheet. Label each group of rules `classical practice` (long-known hand-drawn craft) or `3D adaptation` (deduced or tested in 3D), write it in your own words, and call every figure a starting point. Add its row to the index of `SKILL.md`.
