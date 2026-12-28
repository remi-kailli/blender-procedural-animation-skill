# Measured Cage: Creatures, Humanoids, Hands, Heads with Relief

For any anatomical form that must match reference sheets **and** deform. A described shape is the target; a simple, clean cage is laid on it, then refined. Never the reverse: a merged form that is remeshed gives a lumpy surface with no loops around the eyes, the mouth and the joints.

Tools: `scripts/sheet_measure.py` (measuring), `scripts/cage_kit.py` (cage, surface, checks). `python cage_kit.py` builds a demo head; `demo_head()` is the complete example to read before writing your own. Usage is at the top of each file. Copy both into the project.

## Order of work
| Step | Gate |
|---|---|
| 1. Agreement of the views | Small gaps, disagreements settled in writing |
| 2. Dimensions in a single file | Every shape value comes from a reading |
| 3. Target shape (field) | Silhouettes right in every view |
| 4. Simple cage | **0 flipped faces**, loops in place, cage inspected as a wireframe |
| 5. Dense surface, fairing | Smooth in grey, gaps measured |
| 6. Test poses | Little stretching and crushing, seen in close-up |
| 7. Fine relief | Lips, nostrils, nails, creases |
| 8. Color | Clean borders |

Do not move on with a defect from the previous step: a fold in the cage comes back at every refinement, and no smoothing removes it cleanly.

## 1. Do the views show the same object?
- The front gives width and height, the side gives depth and height: together they **predict** the three-quarter view. `sheet_measure.py agree` compares the prediction with the sheet. It needs four landmarks seen in all three views; with two or three, the agreement is always perfect and proves nothing.
- A view that disagrees on one part is not used to dimension that part. Write it down.
- Hands and feet: check left or right view by view (side of the thumb, palm or back). One sheet often mixes both hands.
- The same creature changes scale from one sheet to another: align on a shared width.

## 2. Measure sheet and model with the same tool
- Render the model in flat colors, in the layout of the sheet, then run `compare`. Never set an eyeballed reading against a computed one.
- First look at the outlines read on the sheet (`overlay`): a color tolerance that is too wide swallows the background, and a shadow can pass for an edge (`shade`).
- Read whole widths and heights too: two sides that are each 3 % off make a part 6 % off.
- **Say what is not measured.** The tool lists it; the list goes in the report. A value dropped from a bench because it is awkward becomes a defect nobody looks for.
- A low mean hides a local defect: treat the largest gaps one by one, and quote the worst.

## 3. Describe the target shape
- **Body**: one rounded cone or ellipsoid per muscle, ends attached to the bones (`cone`, `ellipsoid`, `smin`). A muscle that shortens bulges: multiply its radius by the square root of rest length / current length, within bounds.
- **Head**: skull and muzzle are two volumes, each with its own center and its front, back and side contours (`polar`). The skull axis is often tilted.
- **Brow ridge, roll, lip**: `Tube`, a curve of varying radius. A chain of cones leaves facets.
- The blend width `k` changes with the place: sharp crease in the armpit or under the brow, soft blend on the shoulder or towards the forehead.
- **Curvature between two views**: two correct silhouettes leave the cheek free. Solve, height by height, the front and back roundness (two exponents) from two readings: an inner border seen from the front and the rear outline seen in three-quarter. If no single value satisfies both views, the shape lacks a parameter; do not look for a compromise. **Keep these exponents close to round (2 to 3)** and look at top, underside and back after each fit: beyond that, the numbers improve and the skull turns into a box. If the bound is reached, the outline or the center is wrong.
- **A gap that shrinks does not prove a better form.** The measurement only sees what it reads. Every pass accepted on numbers is looked at next to the previous one, in all views.

## 4. Build the cage
- Half model, exact midline, mirrored at the end. A few hundred points are enough for a head, a hand or half a body.
- Grid with holes (`Cage.grid`), warped so that its nodes fall on the features (`grid_from_landmarks`), then concentric loops in each hole (`rings`). Eyes, nostrils and mouth need their loops from the cage on, otherwise they will never open.
- Poles closed with a patch of quads (`cap`), never a fan of triangles.
- Limbs: a tube continued from a hole in the torso; fingers and toes pulled from the front faces. Two loops of different sizes: `bridge`.
- An existing clean cage with reuse rights fits the dimensions faster than a new one, above all for a hand. Fingers: rings carried along a measured axis. Palm: soft deformation, then projection.
- **Eye loops in the plane of the eyeball**, not read from the front view: they would land on the brow ridge and cross.
- **Pinned mouth loops**, the outer one included: while relaxing, the cage slides under the corner of the lips.
- Space the loops: too tight at the corner of a lip, nostril or eyelid, they pucker.
- Keep the mouth slit in the cage (`zip_slit`), closed at rest.

## 5. Surface
- `subdivide` returns a matrix: weights, zones and labels follow with the same one. `cast` for a head (no fold possible when the shape is star-shaped), `relax` elsewhere.
- `fair` tightens the surface: strong on large domes, almost nothing on the features. Always on the whole model, otherwise the midline becomes a seam.
- `patch` for a wrist, a neck, a weld band. `extend_loop` continues the neck **into** the skull with its slope; check the nape in profile and rear three-quarter.
- Horizontal steps on a torso: dimension curves with continuous curvature, then fairing.
- **Border of a color zone**: smooth it on the surface, not in the front view (`smooth_curve`, low weight where the surface turns away). A border that is perfect from the front can be jagged from above. Compute the limit per pixel in the material rather than per vertex.

## 6. Checks
- `flipped` compares each face with the target shape, not with its neighbours: two fingers side by side also have opposite normals.
- **A defect that resists two adjustments: open the cage as a wireframe, flipped faces in red.** The cause is visible at once. No further adjustment before that.
- `pose_report` on raised arms, squat and fist, before any detail.
- Fist and grips: find the angles by optimization (`penetration`, fingers tight and coupled, joint limits), not by hand. Then look.
- Also check **top, underside and back**, plus a close-up of every feature.

## 7. Expressions
Test open mouth, anger, surprise and sadness **before** the body color and the rig: they prove the cage is good.
- **No expression without an approved sheet.** Poses set by eye prove that the skin deforms well, not that the expression belongs to the character. Produce the expression sheet from the front, plus a three-quarter view of the open mouths, and have teeth, tongue and eyelids decided before fitting the model. Without a sheet, present the result as a technical test only. The sheet gives the emotion, the approved model keeps its proportions (`SKILL.md`, "When the reference does not fit the model").
- Really open the slit: remove its faces, roll the lip inwards over a quarter circle, then add a pocket down to the back. The line at rest is the gap between the two lips, not a painted groove.
- `Deformer`: impose only lips, corners, chin, crest of the brow ridge and cheekbones, and fix skull, nostrils and lower eye rims. The whole skin follows. No part moves alone.
- **Common base before the expressions**: eyelids, teeth, tongue, a mouth that opens, and one named setting per intention (brow, eyelid, corner, chin, cheek). Prove it on the neutral face, a wide-open mouth and a closed eye: these three reveal almost every shared defect. Only then is an expression a small file of settings.
- **Raised brow: erase its relief too.** Lifting the crest of a frowning brow keeps the crease in the middle, and joy or surprise reads as anger. Smooth the zone after the displacement, using neighbours from the skin only: a neighbour not placed yet (eyelid, mouth pocket) pulls the surface into long spikes. Then free the crest near the socket, otherwise its old edge stays as a point above the eye.
- **Eyelid**: a band welded to the rim of the socket, free edge laid on the eyeball, then joined with `patch`. Closed eye: move the eyeball back and lay the eyelid on a wider, flatter cap, tangent at the same front point; on the eyeball itself it looks like a marble. Add a tapered dark line where the lids meet, if the style draws it.
- **Chin**: on a round muzzle let it follow only part of the opening (starting point: half); a rigid jaw drops it under the skull.
- **Tongue**: place its tip just behind the lower lip and rotate around that tip; a pivot at the centre pushes it out through the chin. **Teeth**: a band that follows the upper lip, with the hidden part counted in its height.
- Lips: draw the wanted closed line from the front, lay it back on the surface, then turn the lower lip around a jaw hinge. Spread the opening along an ellipse, zero at the corner, otherwise the mouth is square. Smooth the corner.
- A rest shape that already frowns or smiles needs a large displacement to read as the opposite. Inner end of the brow very high for sadness and surprise.
- Look in grey, in close-up, then in profile: a wide opening seen from the side soon becomes a beak.

## 8. Going fast
- Time every step once. Separate the description of the shape (imported everywhere) from the construction of the cage (run once): an import that rebuilds the whole body is paid at every trial.
- Group field evaluations: one call with a thousand points costs barely more than a call with one. `gradient` needs four.
- One adjustment pass = wireframe cage + measurement. Lit render once the measurement is good. All views, grey and color, at delivery only.
- Rewriting a script: compare the surface before and after before going on; the gap must be negligible.
- Throwaway trial: delete it once it has answered.

## Limits
Proven on stylized forms only. `cast` needs a shape that is star-shaped around a center; a hollow ear, a coiled horn or a wide-open mouth are built separately. Realistic human face, pores and wrinkles: sculpting or scan, `NOT_OBSERVED` here.
