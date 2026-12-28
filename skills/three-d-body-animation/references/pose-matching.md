# Golden poses: from the two references to the scene

Default method for any sequence of an articulated living being: person, creature, biped or quadruped. A golden pose is the instant that carries the intention and energy of the gesture; the animation is the logical path from one to the next. The role of each reference and the checks are in `references/pose-fidelity.md`; this document covers producing the pictures, reading them and reproducing them.

Exceptions: a realistic humanoid walk or run, where a transferred capture comes first (`references/mocap-locomotion.md`); a micro-movement (breathing, blink), a tiny figure in the background, a touch-up of a few frames whose poses are already approved. Write it down when the method is skipped.

## Consequences of "reference 1 rules"
- Never place a limb from its position measured on reference 2, and never compare the scene with it to accept a pose. Two generated pictures do not agree in distances.
- If they contradict each other, reference 1 wins. If the contradiction changes the meaning (wrong limb in front, support reversed), generate reference 2 again.
- Never change the shot camera to come closer to reference 2.
- Neither of them repaints the render.

## Order of work and stops
1. **Diagnose** the existing gesture if there is one: sheet of consecutive frames, what does not move, number of frames given to the accent.
2. **Write the golden poses**, one mechanical sentence each, usually 3 to 6 per sequence. Forceful gesture: gather, cock, tip, strike or release, impact. Other gestures: start, commitment, extreme, reception, resolution. For an animal, see below.
   Reference a sequence **completely before animating**: a single pose generated in the middle of a gesture leaves the others to be invented. A test pose for the rig is also taken from these references, not from memory. When the subject travels a lot, plan from this list the poses where the camera moves and keep a common element of the set in frame.
3. **Produce reference 1** of each pose, look at it, redo it if anatomy, identity or framing changed.
4. **Produce reference 2** from the selected reference 1, never from another pose nor from text alone.
5. **Fill in the depth sheet** (`templates/golden-poses.md`): reference 2 is read once, translated into sentences, then put away.
6. **First stop:** show the pairs, say what the rig cannot do yet (knee, waist, shoulder blade, open hand), wait for approval of reference 1.
7. **Reproduce each pose in the real scene**, with the shot camera. Validate it with `references/pose-fidelity.md`, then present reference 1 | render side by side, same size, skeletons overlaid, with the remaining gaps. **Second stop.**
8. **Animate the passages** (below), check the joints on every frame, then show a short extract, with its sound if it has one.

If the brief allows continuing without a stop, keep the checks and skip only the waiting. Work in a copy of the scene: the delivered version stays intact.

**Without an image generator:** reference 1 drawn, photographed or taken from a video of the same gesture; reference 2 filmed from another angle or obtained with a simple dummy posed by hand. The roles do not change.

## Producing the pictures
Request templates ready to fill in: `templates/golden-poses.md`.
- **Reference 1:** start from a picture of the shot, join a second view of the character. Say that only the body changes: same design, limb lengths, camera, set, light and other subjects; line of action; no blur; a single picture. Name each limb by the side of the PICTURE: the subject's left and right get confused.
- **Reference 2:** say "same frozen instant, not a new pose", give the new place of the camera and the side of the picture the subject faces, then describe the pose again as seen from there, limb by limb (nearest, farthest), **from the picture received and not from the request for reference 1**: near and far limbs are easily swapped. From the front, the subject's right side is on the left of the picture. Horizontal view without perspective, even light, neutral background, gridded floor, whole body in frame.
- **Which opposite angle to choose:**

| Reference 1 | Reference 2 |
|---|---|
| front or back | side, on the side of the limb that acts |
| side | front; along the axis of the gesture if it goes toward someone or something |
| three-quarter | the side or front view that unfolds the most foreshortened limb |
| high or low angle | the horizontal view on the side of the gesture |

- Add a top view only if the question is about the curve of the back or the place of the supports.
- Send lighter pictures, one request after the other, if grouped requests fail.

## Reading reference 2
Write relations, not measurements. For each part: in front of, level with or behind the chest; nearer or farther from the shot camera; bent toward where; loaded or in the air. For the trunk: leaning, arched, turned, and which way. For the whole: which support carries the weight, where the mass goes. These sentences serve to write the starting pose and to choose between two solutions that give the same silhouette in the camera.

Each view flattens what comes toward it: from the front, a body lying toward the camera looks upright. Read the lean of the trunk and the length of a limb in the view where they unfold, and look in reference 2 only for what reference 1 hides: lateral spread, masked limb, side of each extremity.

## Fitting the pose to reference 1
Setting angles by eye costs many renders. A dummy made of boxes, projected in the shot camera, is compared in a moment.
1. Write the skeleton as a pure function: pose → origin and rotation of each part. Parameters: pelvis, chest, head, segment directions, ground supports.
2. Check the projection on a fixed element already rendered (horizon, another subject) before any fitting: a camera tilt with the wrong sign falsifies every pose without an error.
3. Write the starting pose from the depth sheet. Mark on reference 1 head, shoulders, elbows, extremities, pelvis, knees, feet. The distance of the large masses comes from their apparent size in that same picture.
4. Minimise the pixel gap to reference 1, with a pull toward the starting pose. The sheet enters only as a guard: front/behind order, side of the bends. Constrain the rotation of pelvis and chest strongly: an optimiser readily turns them the wrong way to gain a few pixels. Other guards: `references/pose-fidelity.md` § Computing the pose without letting it cheat.
5. Lay the dummy over reference 1, correct, and only then render.
6. **Look at your own scene from the opposite angle**, only to find errors invisible in the shot: head diving, detached hand, floating foot, reversed knee, body out of balance. Do not look for a likeness with reference 2.
7. Keep the last word by hand. A limb reduced to a dot by foreshortening or hidden behind the head cannot be read: compare two or three rendered orientations and choose the most readable.

**Normal gaps with a generated picture:** it cheats on the relative sizes of two subjects, lengthens the legs, sinks the head. Keep the real sizes and find the composition again through the pose; add the freedom that carries the pose (knee, waist, neck), give up the rest and say so. Contact must be redone: place the touching surface first, then derive the limb.

## Going from one golden pose to the next
- **Common supports first:** two poses fitted separately do not put the feet in the same place. Impose the same position on the supports that do not move, and a real step on the others, then check that each pose still looks like its reference 1.
- **A passing pose between two golden poses** whenever the path is not obvious: `references/breakdown-logic.md`.
- Mechanical order: support, pelvis, chest, limb, extremity. Reduce these offsets near the accent so that the golden pose is complete on its frame.
- Set the accents on the sound or the contact, then spread the other poses. If time is short, start earlier rather than crush the anticipation.
- Choose for each joint the path that keeps the bone from turning on itself and the elbow or knee on the same side. Draw the path of the extremity in the camera and list its displacement frame by frame.
- Check everything with the dummy drawn frame by frame before rendering, then on a sheet of consecutive frames.
- The frame of an accent must stay sharp: reduce the blur on it alone if the extremity disappears.

## Quadrupeds and other bodies on four supports
Same method. What changes:
- **Animal to be built:** build it in a neutral pose with its skeleton before reproducing the golden poses. A body sculpted directly in a pose proves the look, not the animation. Body and coat: `three-d-modeling/references/furred-animals.md`.
- **Choice of views:** in side view, the limbs of the far side are hidden and merge; a front or back reference 2 shows the spread of the feet and the shift of the weight. If reference 1 is a front view, the side shows the curve of the back and how the feet gather.
- **Name the four limbs** by pair and side of the picture: near fore, far fore, near hind, far hind. This is where generated pictures fail most: count the legs and check where they attach before selecting a picture.
- **Joints not to confuse:** in an animal that walks on its toes (dog, cat), the bend that points backward halfway up the hind leg is the ankle, and the true knee is higher, against the belly; on the fore leg, the low bend is the wrist and the elbow is against the rib cage. In a hoofed animal the same joints sit higher still. A monkey rests palm and sole; its knee and elbow read like a human's.
- **Shoulder blade:** it slides on the rib cage and lengthens the front stride; without it, the fore leg looks planted in the body.
- **Trunk:** back, neck and head form the line of action. Describe its bend (gathered, stretched, turned) in each pose. Very supple in a feline, firmer in most dogs, stiffer still in a horse.
- **Tail and ears:** intention or balance, with their own lag, unless the brief says otherwise. A tail grips only in some species.
- **Usual golden poses, to be adapted:** leap: gathered, hind push, stretched flight, landing on the fore feet, hind feet gathering; gallop: gathered, push, stretched, landing; stalking: stop, weight back, release; climbing: high grip, pull, feet taking over, new grip.
- **Order of the supports:** read it on a video of the wanted species and gait. At a walk, dogs and cats most often move the hind then the fore of the same side; many primates cross. At a trot, the diagonals work together.
- **Passage:** note for each frame which limbs carry. A loaded foot does not slide, and the trunk must stay reachable by every supporting limb.

Bodies with more than four limbs, wings or fins: same pair of references, replacing the supports with whatever really pushes (air, water, wall).
