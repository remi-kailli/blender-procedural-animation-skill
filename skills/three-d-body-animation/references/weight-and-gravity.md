# Weight and gravity: a body that does not float

Load this as soon as a body leaves the ground, falls, lands or receives a shock. Tool: `scripts/ballistic_body.py` (scale, path, soft parts, probe).

## Why a body floats
Interpolating between a flight pose and a landing pose gives a smooth motion without weight. Signs, visible even when everything is smooth:
- the apex of the jump falls on the contact frame: the body rises, then stops, it never comes down;
- hips and shoulders go down at the same speed, like a tray;
- the limbs stay folded in the air instead of reaching for the support;
- the body arrives on its final pose without passing it.

## Method
1. **Scale.** One length known in the scene and in reality gives gravity per frame²: `gravity(size_units, size_metres, fps)`. Real motion: the real value. Soft cartoon style: from about 0.55 to 1 times that value as a starting point; under about 0.5 the body floats, unless slow motion is wanted.
2. **Centre of gravity of the whole body**, not the pelvis nor the middle of the back: weighted sum of the segments. Starting shares, to adapt to the build: quadruped, trunk 55 %, head and neck 16 %, each hind limb 9 %, each fore limb 5 to 6 %, tail 2 %; adult human, trunk 50 %, head 8 %, each leg 16 %, each arm 5 %. A large head, armour or a load changes them: use volumes.
3. **A single throw in the air:** constant horizontal speed, one constant gravity, from the last push to the first contact. The **shape** of the body comes from the golden poses, its **position** from the throw: root = wanted centre of gravity − centre of gravity of the shape. Changing shape in flight no longer deflects the body.
4. **Set duration and gravity** so that the apex is inside the flight and the body then **falls** onto the support. On a landing higher than the take-off the apex comes after the middle; on a lower one, before it. If the apex leaves the frame, reduce gravity or duration a little, or raise the camera softly; never flatten the arc.
5. **Push:** the body leans in the direction of travel, straightens, then the pushing limbs accelerate it more and more. On a quadruped the fore limbs raise the chest first. On the last supported frame, position **and** speed are those of the throw.
6. **The axis of the body follows the arc** in a leap: front up while rising, level at the apex, slightly down while falling. A vertical jump, a somersault or a dive has its own rotation: constant while the shape is constant, faster when the body gathers.
7. **Two-stage contact** (poses and measures: `references/breakdown-logic.md`): the first limbs brake the front; the part that nothing holds keeps falling and tips around them. It lands, the body sinks a little **below** its rest height, then rises again.
8. **The limb reaches for the support:** folded to clear the obstacle, then extended toward the landing, and loaded when the weight arrives.
9. **Soft parts** (tail, hair, ears, accessories): one spring per link, shaken by the acceleration of what carries it, softer and softer toward the tip. Limit the amplitude of the head; it must never touch the support unless the action asks for it.

## Force: the wind-up must justify the jump
A right flight looks free of charge if the body leaves almost from its rest position. The energy comes from the distance over which the limbs push.
1. **Measure** the retreat and descent of the centre of gravity before the push, divided by the trunk length, on the reference and on the scene. Without a reference, under about 10 % for a jump as high as the trunk is long is an alert; raise it until the effort reads.
2. **Four beats:** aim (gaze, head), load (retreat and descent, weight on the pushing limbs, rounded back), hold a few almost still frames, explode (hip, knee, ankle, toes).
3. **The maximum load is a golden pose** with its own reference and corrective. Starting from a pose higher than the usual rest makes the compression readable.
4. **Keep the approved flight:** only the start and duration of the load change; position and speed on the last supported frame stay those of the throw.
5. **Small acting before the effort** (shift of weight, tread, new grip): place it once the body has settled. During the descent it is invisible. A lateral sway does not show in side view: add a component in the plane of the camera.

## Set
- Describe the useful set in simple volumes (ground, edge, top) and test each bone at each frame, thickness of flesh included. The edge of the support is the most forgotten place: trailing feet and knees go through it.
- Landing supports are at a plausible distance from the edge, all on the surface.
- The camera keeps the whole body at the apex **and** the feet at the last push: two opposite constraints that set the instant when it rises.

## Checks
| Measure | Expected |
|---|---|
| vertical acceleration of the centre of gravity in flight | constant, close to the chosen gravity (`scripts/ballistic_body.py probe`) |
| frame of the apex | inside the flight, not at contact (except a drop without a push) |
| tilt from pelvis to shoulders | varies as the action asks; reverses or straightens after the first contact |
| height of the pelvis after contact | goes below its rest, then rises again |
| knees, heels, feet | never in the ground nor in the obstacle |
| smallest extension of a limb at landing | not more bent than the absorption pose: otherwise the body falls too fast before contact |

Then a before/after sheet at the same events (first contact, second contact, lowest point, rest), and a slowed-down video.

## Pitfalls
- Limiting the curvature of a soft chain without bringing the difference between two angles back into [-180°, 180°]: the chain flips and goes through the ground. Run the set probe again after each setting.
- Applying the parabola to a point of the back or the pelvis: the curve is right and the body still floats, because the masses move around that point.
- Keeping the duration of a flight judged smooth and only adding a fall at the end: the whole throw must change, take-off included.
- Sending the body forward before raising it: the hip stays low and the knee goes through the ground.
- Trailing contact too late: the hips arrive before the feet and the leg folds the wrong way. Bring the contact forward or lengthen the absorption.
- Correcting everything by hand in the curve editor: the throw is lost at the first change of pose. Keep the computed position and retouch only shapes and instants.
