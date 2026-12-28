# Line of action: the curve that runs through the whole body

Work on it after gravity and golden poses, before rendering. Right poses and a right path can stay stiff: what is missing is the large common curve and its reversal.

## Method
1. **Draw the line on the reference** of each golden pose: from the supports that push to the muzzle, the head or the reaching hand, through pelvis and spine. Tail, hair or cloth extend it.
2. **Draw the same line on the grey preview**, at every frame, in the shot camera. One simple curve (a cubic) fitted on the body; count the limbs only when they stretch out.
3. **Measure:**
   - bulge: height of the spine above the pelvis-to-skull chord, divided by the chord, signed (round +, hollow -);
   - bends: angle between neighbouring segments; a single large bend = broken line, a shared bend = clear line;
   - appendage joint: angle between the end of the back and the start of the tail, if there is one.
4. **Compare with the values read on the reference**, not with an ideal: the reference can be almost straight during a push.
5. **Look for the reversal.** In a jump: round (load), hollow or stretched (push), arc (flight), round (contact). In a throw: chest open and hollow (cocked), then rounded over the front support (release). For realistic motion the bulge can be a few per cent only; take its size from the reference, or the body looks elastic.

## Unroll instead of interpolating as a block
Between two golden poses, direct interpolation starts the whole body together. Add one or two passing poses where each part is at its own stage: the leading part ahead, the trailing part late. Blend the **angles** of the segments, not their positions, to keep the lengths. Limbs that have just pushed trail in the line, then fold quickly before contact.

## Cartoon version: exaggerate without redrawing the poses
Start from the approved version close to the references, in a separate copy. Add three global curves, applied to the **shape** of the trunk before the centre of gravity is computed, so the path stays that of the throw:
1. **Curvature:** total rotation spread from pelvis to skull, round or hollow. For an even arc the bulge is about total angle (radians) / 8: aim first at twice the realistic version, then judge by eye.
2. **Length:** stretch during the push, squash in the load and the landing, small rebound before rest. Multiply the trunk's thickness by 1/√length, otherwise the body seems to swell or melt. Limbs keep a constant length.
3. **Whip:** progressive rotation along the tail or appendage, to finish the arc as an S.

All return to zero before the approved final pose. **Finding the amplitude:** raise one curve at a time on the extreme frame, in grey, until the skin folds or the silhouette loses its drawing, then come back below that point. Going beyond it needs a redrawn volume, not a larger number.

- **Pelvis almost left out of the curvature while the pushing legs are on the ground:** otherwise the thigh swallows the foot in the load and the hip breaks in the push. Give the curvature back to the pelvis after take-off.
- **Neck that compensates on landing:** a rounder back dives the head toward the support. Raise the neck and measure the height of the chin above the set.
- **Appendage:** the curve of the back drags its base toward the ground in the load; raise it with the whip and run the set probe again.
- **Pushing leg:** the stretch brings the hip closer to the foot. Check that the leg still straightens on the last supported frame, otherwise move the take-off point forward a little.
- **Frame:** stretch and arc leave a framing tuned for the other version; check the extremities on every frame.
- Too small a difference does not read: compare the two versions side by side, line drawn, before showing them. A mix can be proposed, each phase taken from a different version.

## Pitfalls
- Reversal in two frames: the head is shaken and the measured gravity goes wrong. Spread it over more frames, then run the path probe again.
- Tail lagged both in its target shape AND by its spring: the tip curls up and breaks the line. Bring its target shape early and let the spring create the lag.
- Changing the shape of the trunk moves the centre of gravity: place the root again from the approved path, never the reverse.
- After adding curvature, zoom on groin, armpit and neck against the old version before deciding to recompute the skin.
- Do not touch poses already approved; show reference, before and now side by side with the line.
