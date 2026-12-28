# Dressing a one-piece sculpt without UVs or textures

Case: a character, creature or object sculpted, scanned or generated as one fused mesh (skin, leather, metal, cloth or stone in a single surface), often already rigged and animated.

## 1. Material zones per vertex
1. Render orthographic clay views of the rest pose, part by part (front, back, sides), hiding the parts that cover each other.
2. For each view obtain an identifier map in flat colours, painted by hand or drafted by an image generator (same outlines to the pixel, one pure colour per material). Lay it over the clay view to check alignment. The map is only a label: none of its pixels reaches the render.
3. Project it on the visible vertices by ray casting, let the views vote with a weight that follows the angle of the face, then propagate along the edges with a brake in the creases: material limits then follow the sculpted relief.
4. For a symmetric part, project the mirrored map instead of copying labels from the other side: the copy bleeds when the mesh is not symmetric.
5. Absorb small islands, then check a sheet in vivid colours, including small parts sculpted into the body (teeth, nails, buckles, rivets).
6. Replace undefined values on isolated vertices before computing any percentile.

## 2. Attributes the shader needs
- Rest position: every procedural texture reads it, otherwise the pattern slides during the animation.
- Convexity (worn edges), concavity and occlusion (dirt, oxidation, dust), and a mask for local tint (blood under thin skin, heat marks on metal).
- Stack materials through masks whose edge is broken by a fine noise. A clean limit between two materials reads as paint.
- Check the vertex density where two materials meet: a limit cannot be sharper than the mesh. Refine locally or break the edge in the shader.

## 3. Bench
- One framing per zone of attention (for a character: face, torso, arm, full foot, back), each under a warm and a cool light.
- Settle eyes and teeth, or the equivalent focal detail, before the set. A strongly emissive iris or lamp turns white under a filmic view transform.

## 4. Light over several shots
Keep the sources of the location fixed. Add a few sources for the subject (three or four is a starting point) whose position, power and colour change by constant keys at the cut.

## 5. Construction pitfalls
- A function that deletes and recreates a material of the same name empties the objects already dressed with it: create it once, outside the loop.
- A shot marker bound to a camera takes control again at render time: clear the markers in a bench.
- Always give an absolute output path: a relative one can resolve to the root of the drive.
- Never lay the lower face of a mist volume exactly on the ground: coincident faces give black triangles.
- A value used inside a deferred function (a driver, a callback) must be bound for each item; otherwise only the last value of the loop counts.

Effects seen by a moving camera (sparks, shock rings, particles): `references/workbench.md` section 11.
