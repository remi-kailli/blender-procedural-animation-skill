# Breakdown logic: joining two golden poses without cheating

Load this as soon as two golden poses are chosen, **before** animating, and each time a passage looks unnatural although the poses are good. A = start, B = breakdown, C = arrival.

A breakdown is harder than a golden pose: it must be the logical result of A **and** the logical cause of C. A B drawn to extend A often gives a good start and a false arrival. The defect is in the pose, not only in the timing: shifting the keys does not repair it.

## 1. How does the real one do it?
Answer before drawing, from sources, not from memory.
1. Name the exact situation: species or build, action, height, speed, intent, landing support. Getting onto a support, getting off it and crossing a gap do not land the same way.
2. Look for two kinds of evidence: a **side-view video** of the same action, and a **published measurement** (biomechanics, gait, jump) for the durations. Cross-check them.
3. Extract the consecutive frames around the contacts and note: order of the supports, frames between them, place of the pelvis and of the free limbs **at the instant of each contact**, part that carries the weight.
4. Note the source, its frame rate and what the picture does not show. A slowed-down video gives no real duration; without a source, write "assumed".
5. These videos are for observation. Do not deliver them or put them in the film without the right to do so.

## 2. Transition sheet, one per passage (A→B, then B→C)
| Question | A→B | B→C |
|---|---|---|
| What carries the weight at the start, at the end? | | |
| Which support is released, which one lands, in what order? | | |
| Which force causes the change (push, fall, braking, tipping)? | | |
| Where is the pelvis relative to the support? | | |
| Which path does each extremity follow, clear of the set? | | |
| What curve does the back have, and does it reverse? | | |
| Does the real one do the same? Source: | | |

**Test both ways.** Hide C and ask "what happens after B?"; hide A and ask "where does it come from?". If the answer is not C or A, B is wrong.

## 3. One breakdown per change of support
Count the changes of support between A and C: each one needs its pose. If one is missing, interpolation makes everything arrive together.
- **Two-stage landing** (a quadruped, hands then feet, a climber's catch): three poses. *First contact*: body still long, first support nearly straight, pelvis and following limbs still far. *Tipping*: the first support carries and brakes, the pelvis passes over it, the free limbs fold. *Second contact*, and only then the absorption.
- **Typical mistake:** playing the tipping pose at the instant of the first contact. The body arrives already gathered, the second support has no path left, everything seems to land at once.
- The same reasoning applies to sitting down, getting up, stepping over, rolling, catching a ledge.

If B fails the test, **redraw B** (reference 1, reference 2, usual checks) without changing A and C, already approved. Keep the character's lengths: a generated picture often stretches the trunk, so take only its angles.

## 4. Measure the order of the supports
```
python scripts/motion_path.py contacts new.json old.json --points hand.R,hand.L,foot.R,foot.L --body pelvis
```
Read three things:
- **the gap** between first and second contact, against the reference;
- **the distance** of each limb from its landing spot when the first one touches: nearly zero is one block, even if the gap in frames looks right;
- **the travel of the pelvis** between the two contacts: it must keep moving forward.

Adapt the real duration to the gravity of the scene: duration × square root of (real gravity / chosen gravity). A stylised brief may lengthen it a little for readability; write it as a choice.

## 5. Animate
1. Set A, B, C and their instants; watch the poses held without interpolation.
2. The first contact comes earlier than with a gathered pose, because the body is longer: recompute the throw up to that pose.
3. At contact, start from the speed of the flight, then brake in a single forward movement; in height, a short hold-back during the tipping, then the descent. A speed that drops, rises and drops again reads as a hitch.
4. Correctives, curvature, stretch and tail follow the new instants, per limb.
5. Impact effects: one per contact, at its own instant, the first under the first support.
6. Measure set clearance, limb extension and arcs again, then look at **every** frame from the first contact to the end of the absorption.
7. Compare three rows at the same events: real reference, before, now.

## Validation
- [ ] Source of the real motion noted, or "assumed".
- [ ] Sheet filled in for A→B and for B→C, both-ways test passed.
- [ ] One pose per change of support.
- [ ] Order, gap and distances measured and compared with the reference.
