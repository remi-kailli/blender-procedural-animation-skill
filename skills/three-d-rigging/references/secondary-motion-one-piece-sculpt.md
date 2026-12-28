# Secondary Motion on a One-Piece Sculpt

To make an element welded to the body hang or swing (strap, long ear, braid, cloth panel, cable on a machine) without touching the vertices at rest or the existing animation.

1. **Slice the mesh into sections and look at them before choosing.** A front view does not say whether the element is free, moulded or only a relief. Free: chain of bones. Relief: outward lift only. Flat against the body: leave it rigid.
2. **Mask by distance along the surface**, from the tip of the element or from the material border. Straight-line distance catches the neighbouring skin. Place the pivot at the fold where the element detaches: displacement is zero there, so nothing tears.
3. **Take the weight from the parent bone only**: the new bone is a child of the bone that carries the element and gets mask x that bone's weight; the parent keeps the rest and other influences stay untouched. At zero angle the skin is identical, even where several bones mix.
4. **Damped pendulum in the parent's frame, with the exact solution per step** (stable whatever the step). Changes of the parent's speed are impulses; the angle advances with physical time. If the shot changes speed, a shock is then passed on in full and its swing slows down with the action. A world-space simulation with speeds divided by the step diverges when the physical step tends to zero.
5. **Soft stops (tanh) and bounded state**: accelerations in stylized animation are huge, so the stop is reached often. Set the share of the shocks so that the element does not stay stuck to it.
6. **Contact with neighbouring skin**: median profile of the element posed at each instant, signed distance with normals interpolated at the vertices (otherwise the sign jumps and the element flickers), limit smoothed over time, then the state restarted from that limit.
7. **Evidence**: body bones compared BY NAME between two builds of the same code, with and without the system (an old file gives false gaps); vertices outside the mask at 0; largest and 99th percentile edge stretch; displacement in pixels in the cameras of the shots; trials with motion doubled, shaken and time stopped.

Measure the pixels early: a small element may move by only a few pixels in a wide shot. Say so rather than exaggerate the motion.

Deliver the system off by default, with one switch per element (`SKILL.md`, Pitfalls).
