# A film built on supplied music

Load this when the client supplies a track and wants the picture to answer it. Criterion: the viewer should believe that the music was composed for the film. The music therefore drives the breakdown; do not edit first and lay the sound afterwards.

## 1. Prepare the track
1. Extract exactly the requested portion (the client's start and duration) to an uncompressed file. This file becomes the only clock of the project.
2. Measure the tempo and above all the **phase**: the time of the first beat in the extract. A correct tempo with a wrong phase shifts the whole film.
3. Convert to frames: `frames_per_beat = fps * 60 / BPM`. If the result is not a whole number, compute each beat from zero and round it; adding rounded durations makes the edit drift. If the tempo varies (live recording, rubato), use a measured list of beat times instead of one tempo.
4. List the sections and the isolated accents: sharp attacks, silences, build-up, break, chorus, last chord. Note the frame and the strength of each.

## 2. Write the action from the music
- Draw a table section -> energy -> action -> camera -> effect before any animation.
- Keep the strongest event of the story for the main break, and prepare it with visible restraint during the build-up. If everything is at its maximum before it, the break goes unnoticed.
- Give **silences** a visible answer as much as hits: freeze, slow motion, suspension, black.
- Put the **impact** on the beat, not the start of the gesture: anticipation starts before, recoil and debris follow.
- Vary what marks the beats (hit, cut, step, light, change of axis). A cut on every beat turns mechanical and erases the accents.
- At a fast tempo a beat lasts only a few frames. Successive hits that each change place, axis and target become unreadable: keep one element constant (axis, direction or target), or give each hit two beats.
- End on a chord or the end of a phrase. Failing that, extend the last note with a reverb rather than cutting or fading in the middle of a bar.

## 3. Build it
- Write shots and events in **beat numbers**, converted to frames by one function shared by animation, camera, effects and sound effects.
- Put the converted cuts in the EDL on the frame grid and run `scripts/edl_check.py` as usual: the music does not replace the named effect and the prediction of each shot.
- Keep the track intact. Sound effects complete the actions without doubling the percussion: place them where the music leaves room.
- Watch a complete low-resolution preview with sound first: rhythm is judged over the whole duration, not shot by shot.

## 4. Check the synchronisation
- Choose accents spread over the whole film (about twenty is a starting point; all of them in a very short film). For each, compare the measured sound attack with the start of the impact frame; report the median and the worst offset. Aim for one frame at most.
- Do not conclude from a global correlation between motion and volume: a difference between successive frames alone introduces a shift of about one frame. Confirm on isolated accents before moving anything.
- Check start, middle and end: an offset that grows points at a wrong tempo, a constant one at a wrong phase.
- Measure again on the encoded file. Without real listening, the musical feel stays `NOT_OBSERVED`.

## 5. Deliver
- State that a commercial track needs a licence before publication or use by a brand.
- For an edit rich in flashes, say so and advise a photosensitivity warning.
