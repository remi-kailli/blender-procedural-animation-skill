# Golden poses: {sequence}

Method: `references/pose-matching.md`. Reference 1 = picture to obtain, it rules. Reference 2 = same instant at 90 degrees, used to understand depth, never to place a limb or judge the render.

## Sequence
- Intention of the gesture in one sentence:
- Shot, camera, frames and imposed accents (sound, contact):
- Subject, morphology, joints available and missing:
- Supports shared between the poses:

| No. | Golden pose, mechanical sentence | Target frame | Reference 1 | Reference 2 and its angle | Status |
|---|---|---|---|---|---|
| 1 | | | | | |

## Transition sheet, one per breakdown
Method: `references/breakdown-logic.md`. Fill in before animating.
- Real motion observed, source, frame rate (or "assumed"):
- Order of the supports and frames between them in the reference:

| Passage | Weight carried by, start then end | Support released, support placed | Force that causes the change | Pelvis relative to the support | Natural? Evidence |
|---|---|---|---|---|---|
| A→B | | | | | |
| B→C | | | | | |
- Test both ways (B announces C, B comes from A):
- Changes of support without a pose:

## Depth sheet, one per pose
Read on reference 2, as relations and not as measurements.
| Part | In front of / level with / behind the chest | Near or far from the shot camera | Bent toward | Loaded or in the air |
|---|---|---|---|---|
| Head and neck | | | | |
| Fore limb or arm, left side of the picture | | | | |
| Fore limb or arm, right side of the picture | | | | |
| Hind limb or leg, left side of the picture | | | | |
| Hind limb or leg, right side of the picture | | | | |
| Tail, wings, accessory | | | | |
- Trunk: leaning, arched, turned, which way:
- Weight carried by:
- Contradictions with reference 1 (it wins):

## Request for reference 1
Source image: a real picture of the shot. Joined image: another view of the same subject.
```text
Edit this film frame: change ONLY the body pose of {subject}. Key pose {n} of {total} of {action}: {POSE NAME}.
{Mechanical description: weight and supports, hips, chest, head, then each limb named by the side of the IMAGE it is on.}
Line of action: {shape and direction}. Very readable silhouette against the background.
Keep strictly identical: the design of {subject} ({4-6 identity features}), its limb lengths and number of limbs, joints bending only where they really bend; same camera and framing, same other subjects in the same place, same set, colours and lighting.
Sharp, no motion blur. One single image, no text, no arrows, no panels.
```

## Request for reference 2
Source image: the selected reference 1. Describe the pose as it is in that picture, not as it was requested. Joined image: a view of the subject from an angle close to the one requested, if it exists.
```text
The first image is one frozen instant of a 3D scene. Show EXACTLY the same frozen instant, same 3D pose, not a new pose, with the camera moved 90 degrees: a pure {side / front / rear} view, a depth reference for an animator.
The camera is now {where, relative to the original picture}, at mid height of {subject}, looking horizontally, orthographic, no perspective. In the new image {subject} faces {left / right / us / away}{, and the other subject stands ...}.
The same pose seen from there: {weight and supports; trunk; head; limb nearest to us; far limb; what is in front of the body, what is behind it}.
Same design, same proportions, same number of limbs. Whole body inside the frame. Even studio light so every limb reads, plain light grey background, flat floor with a regular square grid. No text, no arrows, no panels, one single image.
```

## Check of each picture received
- [ ] Reference 1: identity, number and attachment of the limbs, camera and set unchanged; the action can be named without a caption.
- [ ] Reference 2: same instant, same limbs in front and behind, same support; otherwise generate it again.

## Check of each pose in the scene
- [ ] Reference 1 | render side by side, same camera, same size; remaining gaps written.
- [ ] Tilt of each bone, trunk, neck and head included (2D skeleton):
- [ ] Side of the bend of elbows and knees; nearly straight limbs listed:
- [ ] Distances: hands and elbows to the trunk, shoulders, knees, feet, head to pelvis:
- [ ] Own orientation in close-up: hands, feet, kneecaps, head:
- [ ] Joint limits respected, then checked again on every frame once the passages are animated:
- [ ] Scene looked at from the opposite angle to find body errors, without aiming at a likeness with reference 2.
