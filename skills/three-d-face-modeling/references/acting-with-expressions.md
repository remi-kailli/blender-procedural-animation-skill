# Making a face act in a shot, from existing expressions

Load this when the head and its expression shapes are approved and the face must be animated in a film. Blending ready-made shapes is not enough: the result reads as a cross-fade between masks.

## Order of work
1. **Write what the face says, moment by moment**, one sentence each, with start and end frames. Find the turning point (discovery, pause, reaction, hold).
2. **Check the framing before animating.** From the side or from far away, a successful grimace is not seen: ask for a close-up or a nearer camera for each strong expression, instead of pushing the shape further.
3. **Sheet of key poses rendered in the real camera**, without interpolation, at the size of the film. Settle it before the transitions.
4. **Build the performance in a single shape computed at each frame from rest**: base of the expressions, plus soft local zones (mouth corners, cheekbones, brow ridges, sides of the nose). Skin, eyeball and glint receive the same opening and the same offset.
5. Animate the transitions, then look at the consecutive frames of the blink, the mouth changes and the joins between shots.
6. Test on a close-up of a few seconds, next to the previous version, before extending it to the whole shot.

## Acting rules
- The eyes understand before the mouth; the old mouth may stay in place while the eyes already change. This delay makes the contradiction readable, for comedy as well as for a polite face hiding worry.
- After a contact, a noise or a piece of news, leave a pause before the reaction. A gaze that already reacts before the event has nothing left to discover.
- One blink per change of thought is a good starting point. In a blink, only the eyelids and a little of the cheeks move, not the forehead.
- Asymmetry through the corners, the cheeks and the brow ridges. **Do not cut the jaw into two halves shifted in time**: the mouth breaks in the centre.
- Broad comedy asks for clear, held poses. Clean but timid acting is corrected by pushing cheeks and eyelids, not by adding movements.
- Soft flesh that rests on a support (cheek on a hand, chin on a table, muzzle on the ground) is squashed and tilts the head: weight tells tiredness or defeat better than the mouth.

## Pitfalls
- Eyelid added as a cap of fixed radius: it leaves a dark crescent or goes through as soon as the eye grows or moves. Move the socket with the eye.
- Replacing the top of the face with the "laugh" shape to close the eyes: the whole forehead changes relief and the eye reopens on an angry look.
- Teeth and tongue as separate objects, triggered by a threshold: they pop up in one frame. Hide them on a soft smile, check their entrance on a wide laugh.
- Old gaze keys left at 1 under the new system: set them explicitly to zero.
- Eye as a plain bead, without an iris: the gaze is hard to read. Carry it with the head and the eyelids; adding an iris changes the design and needs approval.
- Prop, hair or other element in front of the face: check that it does not hide an eye during the hold.

## Check
- Someone who does not know the shot says what the character is thinking at each pose, at the size of the film.
- No isolated frame jumps outside the cuts; joins identical to the neighbouring shots that were not redone.
- Rhythm read on video, otherwise `NOT_OBSERVED`.
