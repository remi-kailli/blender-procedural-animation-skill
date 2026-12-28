# Timing and spacing: giving contrast to the motion

Load this when poses and line of action are good but the motion looks even, soft or weightless. Timing = number of frames in each phase. Spacing = distance covered between two frames: close = slow, wide = fast.

## Measure before changing
For each frame, record the distance covered by pelvis, chest, head, hands or feet and any appendage. Plot these speeds with the phases (wind-up, hold, push, flight, impact, return to calm). Look for:
- a speed plateau during a push: it must open from frame to frame;
- a symmetrical bump: identical start and stop, mechanical reading;
- a fall too short compared with the rise: the impact has no speed to absorb;
- a spread-out squash: soft impact;
- a hold filled with small acting until the last instant: no suspense.

## Audit by animation principle
Do it before correcting, in film frames (after any slow motion or time dilation), and start with the defect that shows most. The figures are starting points.

| Principle | Measurement | Defect to correct |
|---|---|---|
| Spacing | distance of the extremity per frame before each contact | speed drops on the last frame: the contact key is an extreme, so at zero speed. Put the farthest key AFTER the contact |
| Overlapping | frame of the speed peak of pelvis, chest, arm, extremity | all peaks on the same frame: offset the keys per channel, 1 to 2 frames from root to tip |
| Hold | displacement per frame during pauses and slow motion | almost nothing for a long moment: settling weight, breathing, gaze, never all together, unless the stillness is played |
| Timing | gap between successive accents | gaps almost equal: group two accents, then leave a breath |
| Arcs | turns above about 60 degrees at notable speed | sort them: a clean return at contact is normal, a wide vibration reads as a bug |
| Follow-through | animated channels for hair, straps, loose parts | no channel: the element is welded to the body |
| Secondary action | curve of the face | expression frozen during effort or impact |
| Supports | horizontal slide of the foot while it touches the ground | visible in the shot camera, outside an intended skid |
| Living end | motion left after the last accent | everything stops together: keep a little life, one part at a time, asymmetrical |
| Symmetry | difference of pose and timing between both sides | keep it if it expresses force, otherwise offset |

A figure marks a place to look at, not a proven defect: confirm on consecutive frames.

## Seeing the dots (motion path)
Tool: `scripts/motion_path.py`, for any bone or object. `sample` reads the positions in Blender and saves nothing in the scene; `draw` plots the dots by phase and the speed per frame, one column per version, then lists peaks, plateaus and turns.
```
blender -b shot.blend --python-exit-code 3 --python scripts/motion_path.py -- sample new.json 1-80 --point pelvis=RIG:hips --point hand=RIG:hand.R:tail
python scripts/motion_path.py draw sheet.png new.json old.json --phase load=1-22 --phase action=23-30
```
In the Blender interface the equivalent is "Motion Paths" (object or armature properties), to be recomputed after each change.

Plot one dot per frame, in world coordinates, for the pelvis, the head and each extremity, coloured by phase. A speed curve hides what the dots show: flat step, corner, sudden change of direction. Check both: the distance between dots (spacing) and the shape of the path (arc).
- **Pelvis first:** during a push, draw its arc directly, starting at zero speed, leaving with the speed and direction of the flight. Letting it follow from the centre of gravity and a chest that straightens gives a flat step, then a stair.
- **Extremities:** a hand or foot several times faster than the head may lack time. Start it earlier and let it reach its pose one or two frames later; remove poses held in the middle of a flight, which make a corner. An intended strike or throw is the exception.
- **Micro-anticipation:** after the hold, push the loaded pose a little further for 1 or 2 frames, just before the release.
- **Stylised suspension:** slow the time of the throw slightly near the apex and speed it up at both ends, with the same speeds at the joins. Cartoon style only; start very low and stop as soon as it can be noticed as slow motion.

## Smears and multiples
Deformation or copies of the body on 1 or 2 frames to suggest speed. Useful in a graphic style, in games or without motion blur. On a detailed or realistic render that already has blur, they easily read as a glitch: test them at real speed first. Correct the spacing first; a smear does not repair a bad one.

## Finding the frame count of a jump, a throw or a fall
A count tuned on another body does not transfer: mass, size and height change it. Take the count from the reference or from physics, and the spacing from this table.
| Phase | Where the count comes from | Spacing |
|---|---|---|
| Wind-up | reference; longer for a heavy body | slow start, peak past the middle, settling |
| Hold | time for the viewer to read the pose | small acting, then a few almost frozen frames |
| Push or release | reference; the shortest phase before the flight | opens until take-off or release |
| Flight | computed from the throw: height, distance, gravity of the scene (`references/weight-and-gravity.md`) | wide, tighter at the apex, wide again in the fall |
| Absorption | short for a stiff landing, longer for a supple or heavy one | tightens quickly |
| Recovery | several times the absorption | slow, then a little life |

## Method
1. Set the durations first, then the distribution. One named instant per event; internal offsets of a phase are fractions of its duration, otherwise shortening the phase crosses the keys.
2. Lengthen a flight by recomputing the throw with the same gravity, never by stretching time: stretching reduces gravity and the body floats. The only exception is the stylised suspension above, light and limited to the apex.
3. Keep the poses and the old version; compare both aligned on the same event, at normal speed then slowed down.

## Pitfalls
- Delaying the rise of the chest to open the spacing can push the elbows of a quadruped above its shoulders and crease the skin. Order to keep: the fore limbs straighten and raise the chest, then the hind limbs push. For a biped: hips and knees open before the arms finish their swing. Check the limb angle at each frame before blaming the skin.
- Shortened push: the camera must rise later. Measure the margin above and below the whole body on every frame.
- "Tight spacing just before the impact" is sometimes read in articles: it is the opposite, the highest speed gives wide frames.
