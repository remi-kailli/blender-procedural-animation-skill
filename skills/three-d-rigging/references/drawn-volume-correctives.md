# Correctives Computed from Drawn Volumes

Load to create a stylized living being from scratch when its limbs bend a lot and skin attached to the bones loses the drawing of the character.

## Principle
The form of each extreme position is **drawn**, not deduced from the bones. Bones give the motion; a corrective shape adds the difference between what the bones alone give and the drawing. The work is done once per joint, not once per frame.

## Order
1. **Character sheet** in a neutral pose: side, front, back, top, three-quarter, then the same in grey clay without hair or clothing. Clay shows the volumes that the covering hides. Produce the clay of the extreme poses too.
2. **Common bone lengths**: measure each segment in every pose, brought to the same scale. Generated images can disagree strongly; the neutral sheet decides, and the remaining gap is stated.
3. **Trace each mass on the clay**, in every pose, with the same points at the same place on the flesh: a large flat mass (thigh, shoulder) = an inflated closed outline; trunk, tail, lower limb = a centre line with half-height and half-width. Take widths from front and top views.
4. **Judge these volumes alone**, in grey, in the same frame as the clay, before any skin.
5. **One single skin** on the neutral pose: dense surface, clean remesh, reduction to quads, density added at the digits, then subdivision smoothing.
6. **Carry the skin from one pose to the other** through the local coordinates of the volumes (position along, around, in thickness), blended by distance, then lay it back on the volumes of the target pose.
7. **Corrective** = target point brought back to the neutral pose by the inverse of the bone transform, minus the neutral point. Separate left, right and trunk. Trigger by the joint angle; a compressed or stretched trunk is triggered by a control.
8. **Check**: extreme poses next to the clay, three-quarter, rear, in-between positions, and motion compared as "bones only | bones + corrections".

Start with the hardest limb, alone with its part of the trunk. Extend to the whole body once that limb holds in every pose.

## Pitfalls
### Skin and volumes
- Puckers at the edge of a mass that slides over the trunk: the neighbouring skin stays in place. Extend the influence of the mass outwards and smooth the **displacement**, not the positions.
- Inner face of a limb root: let it pass under the trunk. Outer face: keep it on the visible surface.
- Reduction to quads can fail without stopping the script and leave the mesh dense: check the face count; rebuild a closed surface and reorient the normals first.
- Blends too soft between volumes drown the masses. A short blend keeps the crease that makes the drawing.
- Head and body as two overlapping surfaces: the hidden edge sticks out as soon as the neck bends. Give it the weights and correctives of the visible skin next to it, then push it inwards.
- Skin sliding over the whole volume: leave limb ends on their own flesh, otherwise the thigh and belly swallow them. Then soften only the sharp creases, never the limb ends.
- Wing-shaped fold at the edge of a tightly folded limb: let the skin slide and spread over the whole volume instead of forcing each point to follow its original mass.

### Correctives
- Small spikes that appear only in some blends: fix the correctives (point far from its neighbours, then local smoothing at wrists and heels), not the skin.
- Skin rebuilt: recompute **all** poses. An old corrective on a new skin, even of nearly the same size, tears the surface.
- Do not reuse the corrective of a pose that "looks like" another (two compact poses, for example) when the limbs are placed differently: draw the new pose and give it its own corrective, which replaces the others instead of adding to them.

### Pose defects that look like skin defects
- Shoulder blade lifting like a flap: check the pose first. Compare the height of blade and shoulder above the trunk axis with the drawn pose; trunk and limb must unfold together.
- On a quadruped, withers and upper arm are two masses: the withers follow the line of the back, the elbow is lower and further back. Merging them hides the neck.
- Extensible trunk or neck bones: measure their length on every frame. A neck that shortens goes unnoticed in deformation tests.
- Support placed too far away: the forearm lies down and the wrist breaks. Correct the place of the body or of the support, not the wrist angle.
- Look at every frame in grey before adding any covering: the passage between two good poses can be wrong. Check the order in which the joints open (hip, knee, heel) against the action.

Passing volume or stretch tests says nothing about the appeal of the form: only the comparison with the drawing counts. To measure the skin over the action: `references/workbench.md`.
