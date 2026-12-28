# Image Reference Pack for a 3D Subject

Goal: give modeling, rigging and animation clear sources (look, orthographic views, head, hands, joint map, key poses) before rebuilding the character. Tool: any image model that accepts a reference image (used through whatever access the environment provides). Discover what is available; do not assume a specific wrapper or account. Assemble the sheets into one contact sheet for review with any image tool.

**Subjects other than a character:** same method, other sheets. Mechanism: front, side, top, exploded view, detail of the links, open and closed states. Place: wide view, top plan, foreground, detail of ground materials, same place under the light of the film. Material: close-up, cut section, initial state and transformed state.

**A subject that transforms:** start from the approved hero image and derive by editing, with the same identity paragraph, three sheets: initial state in strict profile on a neutral background; transformation front in close-up (before, during and after in one image); final state in the pose and angle of the longest-held shot. Shape, material and staging then aim at the same object.

**Taking the blockout from the profile sheet:** choose a scale (pixels per unit), record the centre line with its half-height at each station, the pivots, openings and supports, and write them as dimensions of the shared interface. Compare the silhouette of the blockout with the sheet before detailing.

## Character to invent in a given style
1. **Extract the style**: a few images of the reference, taken at different moments, on one sheet. Look at it before writing the prompt (proportions, eyes, materials, light, palette).
2. **Casting in a single image**: several candidates (starting point: six) standing on the same ground line, from the front, well separated, plain background, with the style sheet as `--ref`. State that the reference is for style only and that the characters must be new, otherwise the model copies its own. One shared image keeps the style even and makes silhouettes comparable.
3. **Choose a contrasting group** (silhouette, colour, temperament), so that each character is recognized at a glance.
4. **Crop each chosen one** out of the casting image: that crop is its hero image. Produce front / side / back and a row of expressions for each.
5. **One or two key images of the story** with the crop of the group as `--ref`, stating the exact number of the props that carry the action: they show whether the idea reads without a caption.
6. Settle casting, sheets and key images before 3D, since a design change afterwards means rebuilding. They are targets, not renders: write down what will be simplified in 3D.

## Procedure
1. **Hero image first** (the casting crop if the character has just been invented). If a model already exists, pass one or two renders of the current blockout as `--ref` (front + one action pose): the generated character thus keeps the proportions and colors of the existing model, but cleaner. Describe 4-6 strong identifiers (colors in hex, silhouette, mask/face, hairstyle, hands) and ask for an original design, plain background, no text or logo.
2. **Look at the hero (vision) before continuing**: it is the anchor for all the other sheets.
3. **Subsequent sheets with the hero as `--ref`** and the same identity paragraph at the start of every prompt; run in batches of 3 in parallel (script: `templates/gen_reference_pack.sh`, which runs your own generator command, read from the `GEN_CMD` environment variable, with a set of prompts per kind of subject). Useful sheets:
   - orthographic turnaround front / side / back, A-pose, same ground line, level lines (head, chin, shoulders, elbows, hips, wrists, knees, ground);
   - 3/4 front and back views;
   - head front / profile / 3/4 / top;
   - hands (palm, back, thumb-side profile, relaxed, fist);
   - joint map overlaid on front + profile;
   - key poses of the action to animate (for a run: contact, down, passing, up/flight, in profile).
4. **Vision check of each sheet** against the defects listed below, then a summary contact sheet with a sheet → use → defects table.

## Modeling patterns: before the first form of a stylized character
A character sheet gives the look, not the dimensions. Modeling from it by eye produces merged balls. First generate, with the sheet as reference:
1. **straight views**: front, side, back, no perspective, arms and legs apart, mouth closed, white background;
2. **part map** made from the straight views: same silhouettes, one flat colour per part, black line between parts;
3. **detail sheet**: hands, feet, clothing alone, eye, open mouth.

Then:
- Measure the part map by script (box and profile of each part, in scene units). Keep only the largest region of each colour: a similar tint elsewhere distorts the whole outline. Complete a zone hidden by another part with a regular curve.
- Smooth, separate parts (clothing, round limbs, accessories) can be sculpted as distance fields on these outlines, outside the 3D software if useful (grid, then surface extraction): soft union for volumes, almost sharp union for creases between fingers or lobes, hems and seams in real relief. A muscular body, a hand with fingers or a face with relief goes through `measured-cage.md` instead.
- Export with each part a weight map computed from the same fields (arm against trunk). Weights deduced from distance alone attach the clothing to the arm.
- Build the rest frame of each limb with the same elbow hint as the IK, otherwise wrists and sleeves twist from the neutral pose on.
- Compare pattern and orthographic render view by view, at the same scale, at every pass, then in three-quarter and with arms raised.
- A good silhouette overlap does not approve a form: automatic fitting can twist parts to fill the outline. Read the axis of each part by hand in two views, keep it fixed, and use the number as an alert only.
- Part made of repeated elements (feather, leaf, frond): describe its construction from a close-up of the reference first: stem, number of lobes, overlap, tip.
- Appendage attached to a round form (ear, horn, fin): place the attachment behind the outline seen from the front, otherwise its base bites into the edge and the roundness is lost. Check: no point of the appendage outside the volume passes in front of the outline. Its secondary elements start from the axis of the stem, at the same depth.
- Eyelid: it belongs to the skin and is not a piece stuck on top, even with a blended edge, which shows in close-up. Move or extend the skin itself, with an opening defined by one continuous curve. Keep only the useful cap of the eyeball, otherwise it sticks out into the mouth.
- Before showing a smooth form: grey close-up of several expressions, plus the same image with local contrast pushed (difference of two blurs). Edges, flats and jagged mesh stand out there, while a reduced sheet hides them.
- Design with saturated flat colours: compare view transforms on the same image, since a filmic transform washes out saturated flats.

## Recurring defects to check before use
- **Hand handedness**: a "right hand" sheet often comes out as a left hand. Check the thumb side in palm view and back view; mirror rather than regenerate.
- **Turnaround not strictly orthographic**: the profile often keeps the arms hanging (not the A-pose) and the head further forward than in the front view. Take heights and widths from the front view, head projection and depth from the profile, and note the discrepancy.
- **False front view**: a subject with a strong forward relief (beak, long muzzle, visor) often comes out in three-quarter even when a strict front is requested. Do not read widths or symmetry from it: take the projection from the side and the widths from the back, or regenerate the front alone, and note the gap.
- **Skeleton map = drawing**, not measurements: profile often without arms, spine stuck to the back. Use it for the front-view placement intent; place the real pivots on the mesh.
- **Action poses in 3/4**: arm/leg opposition is often lost (both fists in front). Judge the mechanics on the profile sheet.
- **Size and quality chosen by the backend**: read the real pixel size of each file; wide sheets often come back in another format than the one requested.

## What the pack does not provide
An image model delivers neither a 3D model nor a rig. Two routes:
1. remodel in Blender from the turnaround (free, clean animation-ready topology, rig refitted to the new proportions);
2. multi-view image-to-3D conversion through a paid service: fast and faithful to the look, but the mesh must be cleaned/retopologized before rigging; verify price and rights before launching. Details: `references/likeness-matching.md`.
