# Faithfully Reproducing a Reference Character

Load when the brief requires the model to "look exactly like" reference sheets or images (face, proportions, colors, curves).

## What can and cannot be measured
- An outline overlay (semi-transparent reference over an orthographic render) measures the **silhouette**: masses, heights, widths. It does not see the **interior relief** (depth of the eye sockets, projection of the brow and nose or snout, mouth creases), which is nonetheless what makes a face recognizable.
- To measure this relief: annotate 2D landmarks on each reference view, at every depth change that identifies this face (corners and edges of eyes, brow, nose or snout, mouth, base of the ears, hairline or any added volume), project the corresponding 3D vertices with the same orthographic cameras, and report the offsets in pixels. Correct until the offsets are small in every view.
- Also judge the hero image under the same conditions as the reference (camera angle, focal length, lighting): a different angle makes the comparison unusable.
- Measure the ratios of the face on the front view (eye spacing, eye width, nose or muzzle width, each divided by head width): a well-overlaid profile leaves them wrong.
- Look at comparisons at a size where facial features are readable (head crops), not only full sheets scaled down.

- Before modeling, check that the views describe the same object, then measure sheet and render with the same tool: `scripts/sheet_measure.py`, `measured-cage.md` §1 and §2.

## Choosing the construction method per zone
- **Body masses**: merged implicit primitives (ellipsoids, rounded cones, field + meshing) or quick sculpting fit a silhouette quickly. For a body to animate, they are the **target** of a clean cage (`measured-cage.md`), they are not remeshed.
- **Face and hands**: merged blobs give at best a recognizable first version (sockets carved into the field), then reach a ceiling on cheeks, muzzle and fingers. For the final version use a modeled or sculpted subdivision surface, integrated into the head or arm: method and tools in `measured-cage.md`.
- Build features **into** the head, not placed on top: carved eye sockets with the eye set back, a brow and a nose or snout that emerge from the volume. Rigid pieces added on the surface read as relief and stick out of the face.
- Hand separate from the arm: visible cut at the wrist. Integrate the hand into the arm mesh, or hide the seam under an element of the design (cuff, glove, strap).

## Inherited constraints
- Before asking to "keep the old rig's interface", list what is kept (names, conventions, API) and what is **released**. Otherwise the agent carries over constraints from a previous test (separate hand, perfectly flat palm for a contact), which degrade fidelity without serving the new shot.
- Explicitly arbitrate inconsistencies between sheets (most reliable view per zone) and record them in the handoff.

## Fast route to likeness
- A multi-view image-to-3D conversion (front, profile, back, 3/4) quickly gives the form and the look; its mesh is not animatable as is. Use it as a form base: retopologize or rebuild a clean surface fitted onto it, then connect it to the existing rig.
- Paid service: verify the current price and the usage rights, and get the cost authorized before any call.

## Budget
A faithful remodel of a complete stylized character easily exceeds one hour of agent time. Prioritize: silhouette and proportions, then head and face, then colors and materials, then hands, then curve refinement; deliver a working rig at each step.
