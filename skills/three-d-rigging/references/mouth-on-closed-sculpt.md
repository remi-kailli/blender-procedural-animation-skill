# Opening the Mouth of a Closed Sculpt

To make a character speak, shout, eat or bite when it was sculpted or generated with a closed mouth and no jaw. With the mouth closed the model must stay identical, so shots already approved do not change.

If the mesh can still be rebuilt, put mouth loops in the cage instead (`three-d-modeling/references/measured-cage.md` §7).

## Look before cutting
Draw vertical slices of the mesh from the middle to the corner of the lips. They show whether a real slit exists, where its bottom is, what the visible teeth are attached to and whether an inner mouth already exists.

## Method
1. **Separate without moving a vertex.** Give each face an upper or lower label by propagation from safe zones (middle of the upper lip, chin, visible teeth), with a high cost for crossing concave edges. The border falls in the natural crease; split those edges. Cutting a coarse mesh with a plane leaves shreds, and deleting the stretched faces makes holes that show with the mouth closed.
2. **Jaw weights by diffusion** over the surface: 1 on the lower lip, chin and lower teeth; 0 on the upper lip, back of the skull and neck. The cheeks follow by themselves. Then remove the few faces that still link the two lips.
3. **Shape key**: rotation around the jaw joint (in front of the ear on most mammals; find it on this skull), with a small forward slide, then upper lip, nostrils and brow. Find the largest angle from the expression sheet, and stop before the cheek or neck collapses. A shape key placed before the armature leaves the closed model intact, which a new bone does not guarantee.
4. **Inside**: dark cavity starting from the smoothed lip edge and tucked under the skin, tongue, lower teeth matched to the upper ones when the design has teeth. Raise any gum that sticks out.
5. **Control**: one property on a control bone, driving all the shape keys.

## Check
- Three views (front, three-quarter, from below) at 0, 50 and 100 %.
- Closed mouth compared with the original: no vertex displacement and no visible difference.
- A driver created in the session may not evaluate at once: reopen the file before concluding that it is wrong.

## Hand over to animation
An open mouth alone does not make a shout or a bite. Tell the animator which range is usable and from which angles the inside is visible; body preparation, accent and hold belong to `three-d-body-animation`.
