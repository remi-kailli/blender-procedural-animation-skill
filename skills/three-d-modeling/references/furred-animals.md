# Furry Animals and Furred Characters

Load to build any furry animal or character by script (cat, dog, bear, ape, rodent...), or to give a realistic coat to an existing character that is already rigged and animated (§7). Anatomy, coat and eyes differ from one species to the next: read them on the references of this subject, never from the last animal built.

## 0. Still or animated: decide first
- **Still image or look test**: sculpting directly in the pose of the reference is quick, but the result has no skeleton. Record that limit in the handoff.
- **Animation planned**: build in a neutral pose with a skeleton, attach the hair to the skin, then pose. A body sculpted in one key pose cannot be reused for the next.

## 1. Order of work
1. Keep the reference open next to every render from the first form on. Record silhouette, coat, hair length per zone, shape of eyes, ears and muzzle **before** writing any colour: a coat set from memory drifts away in value and contrast.
2. Take a fraction of the reference image as the unit (for example 100 px) and place the side camera accordingly: the points read become coordinates, and the overlay needs no realignment.
3. Bare body in grey: render overlaid on the reference, plus front, three-quarter head and front head. Correct masses and joints here only.
4. Trial coat on a neutral background, with a reduced strand count and few samples: side, front and two head close-ups.
5. Set and light of the shot, then the final render at full density.
6. Compare reference and render side by side for each view and record the remaining gaps.

## 2. Body
- Target shape as a distance field: one chain (points, radii) smoothed by a spline for the trunk, the tail and each limb; extra masses for shoulder, chest and thigh; soft blend between limbs and trunk. Between two segments of the same chain keep the blend very small and add spline points: a large blend swells every junction into a sausage.
- Evaluate the field on a coarse grid, then exactly near the skin only. A head can be meshed separately at a finer step, with an overlap hidden in the neck; give the hair to only one of the two meshes on each side of the cut.
- **Feet: identify the type of support first.** Walking on the toes with a high heel (cat, dog), flat on the sole (bear, ape), or with grasping hands (ape). Then draw the real joints, the pads and the number of digits of the species, separated by grooves that stay visible **under the hair**. Hair thickens and rounds everything: carve deeper than on a bare model, and count the hair thickness when placing the foot on the ground.
- A head from a distance field is enough for a first version if the sockets are carved and the eyelids cut into the volume. Cheeks, muzzle and forehead soon reach a ceiling; for a final close-up, move to a modeled or sculpted surface (`measured-cage.md`).

### Body meant for animation
- For the final skin, lay a clean cage on the target shape (`measured-cage.md`); a field that is only remeshed has no loops at the joints.
- **Neutral pose in the middle of the ranges, not necessarily standing at rest**: measure in the key poses the extreme angles of each joint relative to the trunk, and place the neutral limb between them. A neutral limb too close to one extreme must turn too far to reach the other, and its root wrinkles.
- Read bone lengths in the view where the limb unfolds; both sides keep the same ones. A limb hidden by the other in the reference bends sideways or away from the camera; it must not come out of the silhouette.
- **Weights computed from the form**: membership of a limb by comparing distances to the limb and to the trunk, then position along the bone, then diffusion over the mesh. Compare each part with its neighbours too: a tail or an ear that passes near another part takes weights from it, and the skin tears at the first pose.
- Widen the transition at armpits, groin and tail base; keep it short at digits and wrists.
- **Hair attached to the skin**: each strand keeps its place on the surface (a unique UV per face is enough, one small cell per quad) and follows the deformed skin through a modifier. It is scattered once, in the neutral pose. Hide the coat in the working view, keep it at render.
- Check the extreme poses **without hair first**: the coat hides tears. Measure body volume and edge stretch, and trace the worst zones back to their weights (method in the `three-d-rigging` skill).

## 3. Eyes and ears
- Check on the front view the ratios pupil spacing / face width and eye width / face width: a wrong spacing does not show from the side.
- Pupil shape, iris size and visible white belong to the species (vertical slit, round, horizontal bar) and to the light. Read them on the reference.
- The iris must fill the eyelid opening unless the reference shows white: a dark gap above or beside it gives a startled look. Reduce the opening before enlarging the eye. For a calm look the upper eyelid covers a little of the iris.
- Dark eyelid rim: a thin line, not a ring. Remove the hairs scattered inside the socket, they make a stain seen from the side.
- Too many highlights make the gaze nervous or glassy: keep one readable main reflection.
- Ear: thin curved shell with hair on its edges; the shape comes from the reference (pointed, round, drooping). A width that reaches zero too late gives a tip cut off square.
- Where the skin faces along the axis of a part (ear tip, tail tip, end of a digit), the projected hair direction is undefined and makes a pompom: raise very short hair there, or give the direction explicitly.

## 4. Hair
- **Check that normals point out of the body before scattering**: on a sample of vertices, compare the field slightly in front of and behind the skin. Inverted normals grow the hair inwards; nothing crashes, the render only shows specks on smooth skin and a few isolated fringes.
- Direction: read it on the reference. Usual start: from the nose backwards on head and trunk, towards the end on limbs and tail. Add whorls, crests and partings where the species has them. Blend these directions by distance to each part, project on the skin, then add a broad noise and a small variation per strand.
- Length per zone, measured on the reference: usually very short on nose, eye rims, digits and ears, longer on neck, belly or back of the thighs. Change length gradually, otherwise the coat shows steps.
- Bald zone where hair is expected: the hair is too short or too flat to leave the skin. Set a minimum length, reduce root depth, raise the hair and increase density there. Flattening the whole coat brings this defect back wherever it is short: keep a separate lift for the head.
- Spread density by surface area, then multiply it on head and feet. The denser the coat, the thinner the hair must be.
- Plush-toy look: add a small share of longer guard hairs and some tips of another value; then roots darker than tips, clumps at two sizes, flatter hair and a tighter highlight, one change at a time.
- Skin underneath in the colour of the coat, darkened: gaps then hardly show.
- Whiskers and long brow hairs: separate curves, long, thin, drooping. Set them on a frame in full motion as well as at rest: thickened to show at rest, they are enlarged by motion blur and foreshortening and read as solid spikes.
- Wet or matted hair: vary clump size and convergence per strand; if the coat turns white in backlight, lower the refraction index of the hair shader.

## 5. Coat colour and markings
- Compute colour per strand, at the root, in the frame of each body part.
- **Name the type of coat before choosing a method**: plain, gradient (darker back, lighter belly), patches, spots, bands, darker extremities, mixed hairs. The rest of this section applies only to what the reference shows; a plain coat still needs small variations of value between strands and zones.
- **Trace markings on the sheet instead of inventing them**: when the neutral pose is aligned with the side view, record each mark in sheet pixels (outline for a patch, centre and size for a spot, centre line and half-width for a band), read on a blurred, contrasted crop with a grid. Project the strands into that frame, then distort, thin and break the marks with noise. Use the front view for face markings.
- Repeated marks: vary width, spacing, interruptions and curvature. Equal copies read as a toy, and sine waves stay regular even with noise.
- Marks placed by position along the body: use the position **projected on the axis**, not the length along a curve, which jumps in bends. On a limb that length stays constant before the first joint and draws a plain disc at its root: blend the start of the limb into the trunk pattern.
- Soft edge of a mark: draw a random mix of the two colours per strand instead of blurring the colour.
- Check the limits of light zones in side view **and** front view: a limit that is right from the side can cover the whole belly from the front.
- A hair shader lightens the supplied colour, because light bounces between strands: start darker than the tint seen on the reference and set it under the light of the shot, not only on a neutral background.
- Bright rim around the coat: it comes from a back light placed so that it crosses the edge of the hair. Check it before adding density or samples.
- Border between coat and bare skin: a strand that takes the colour of the neighbouring vertex comes out in skin colour and makes a fringe. Force the coat colour near the border.

## 6. Opposite view and cost
The front view serves to find spacing and proportions. If it contradicts the tilt of the body, keep the side view and write it down: likeness to both cannot be total (`three-d-body-animation/references/pose-matching.md`).

Cost: measure memory and render time at two strand counts on the real machine, then extrapolate before choosing the density. A head close-up costs several times a wide shot: test it separately.

## 7. Dressing an already rigged and animated character with hair
Model, colour zones and motion stay as approved; only strands, skin and light are added.

**Strands or shader only:** a fur shader on smooth skin keeps a smooth silhouette, reacts wrongly to backlight and does not hold in close-up. Keep it for real time or distant subjects. For realism: real strands (hair curves) with a hair shader in a path tracer, and bare skin as a shader. Strands scattered by script do not replace hand grooming where a precise hairstyle is needed.

1. **Record the skin at rest**: position, normal, faces and model colour per vertex (bake colour to a vertex attribute). Existing colour zones become the coat and the bare-skin masks.
2. **Cache the deformed skin** for the whole action, without the character's travel: posing strands becomes an array computation, and neighbouring frames are available for inertia.
3. **Scatter once** (face + coordinates in the face). Direction from the bones on limbs, downwards and backwards on the trunk, from the centre of the face on the head, geodesic distance from the base for a crest or tuft; correct from the reference. Bare zones from the weights of digits, palms and soles when the subject has them, with a gradual transition at wrist and ankle.
4. **Store each strand in the frame of its face** (tangent, normal, cross direction), then place it again on every frame with the same frame computation: it follows the skin without sliding. Add a slight, bounded lag on root acceleration and a little gravity towards the tip; judge this lag in motion.
5. **Bare skin**: fine stretched wrinkles, pores, uneven tint, darkened hollows, varying roughness, all in rest space. Coloured cell noise makes a mosaic on a face and scales on a hand: keep it small, weak and in relief only. Subsurface scattering at a small scale, otherwise a halo appears around thin parts. A real glossy coat on the eye replaces a painted highlight; do not keep both.
6. **Neutral bench** before the set: whole body, head, back, extremities, with a reduced strand count and few samples. Then one frame in the real scene, with the light set again if the render engine changed: the same lights can come out darker or duller.
7. **Motion blur**: turn it off until strand velocity is supplied, otherwise the body blurs and the coat does not.
8. Test stills, then a clip of a few seconds, before redoing the whole scene. Stills prove neither the absence of flicker nor good hair motion.

Limit: a realistic coat on simplified shapes gives a believable creature, not a documentary. Going further means resculpting, which changes the approved model.
