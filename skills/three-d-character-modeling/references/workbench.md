# Character workbench: sheets, body, attachments, troubleshooting

## 1. Sheets, in order
| Sheet | Content | Used for |
|---|---|---|
| Casting | Aligned candidates, same ground, plain background, simple clothing | Choosing |
| General | Front, side, back, a few expressions | Identity, reference for all the others |
| Straight views | Front, side, back without perspective; arms away from the body, legs apart, mouth closed | Dimensions |
| Map of the parts | Same views in flat colors, one color per part, black line between them | Outlines per part |
| Details | Hands, feet, clothing alone, attachments, from several angles | Construction |
| Head | Grey, expressions, mouths | `three-d-face-modeling/references/workbench.md` section 1 |

- One identity sentence, copied everywhere: four to six signs readable from far away.
- Ask for the forms of the target style ("full, smooth", "lean, angular"), and **exclude** what does not exist. A prompt that says "three fingers" gives three fingers, even if the style has none.
- Generate a few images at a time, open them all. Measure the straight views by script, keeping only the largest region for each color.
- General method for sheets: `three-d-modeling/references/reference-sheets.md`.

## 2. Body
For rounded bodies made of few volumes. Frame: ground z = 0, face towards -y, same unit as the head. Every number below is a **starting point** in that unit (head about 0.55 wide); the sheet decides.

**Reading the sheets.** `sheet_profile.py` on the headless sheet gives the outlines; it shows the neck and shoulders that the head hides. The full sheet gives only the head/body proportions. Scale `px`: measured head width / width of the modeled head, then the same in height. If the two differ by more than a few percent, the approved head does not have the proportions of the sheet: choose between them by looking at the whole character, not at the number.

| Part | Construction | Settings that matter |
|---|---|---|
| Torso | `Body(front, fore, back, centre, deg=8)`, 10 to 13 points per outline, without arms or clothing | Centre in the middle of the belly; underside closed above the ground |
| Arm, bare leg | `limb(TORSO, axis, radii)`: the root melts into the torso and is recomputed for each pose | Root of the axis **fixed at the core of the torso**; `k` = width of the fillet (0.05) |
| Simplified hand | The same `limb`, radius growing after the elbow | Grow early and softly; a swelling at the end only looks like a balloon |
| Flattened limb (wing, fin, flipper) | `limb(..., field=flat_field(axis, radii, normal, flattening))` | Scalloped edge: `blend` of a few neighbouring volumes, soft hollows |
| Color zone (glove, sock, band) | `axis_param(axis)` on the vertices, `paint`, material `'Col'` | Transition about the size of two or three mesh rows: clean, without notches |
| Foot, boot | `boot`; flat sole at z = 0 | The leg ends **inside** the foot, never below the ground |
| Trousers, shorts, one-piece garment | `Fused(TORSO, volumes around the thighs)` then `garment(..., top=)` | Edge thinned under the armpit with `thin` |
| T-shirt, sweater | `garment(..., neck=radius, bottom=height)`, sleeve = `limb` on the fabric with `lip` | Neckline by radius, not by height |
| Collar, belt | `ring_at` then `loop_on` | Sink it by a third into the fabric |
| Hem | `loop` around the limb, slightly tilted | Wide enough for the two hems to brush each other between the legs |
| Band laid on clothing (strap, sash, harness) | `ribbon` along points of the fabric | Spread the change of support (fabric to skin) over a good part of the length |
| Cloth wrapped around the neck or waist | Thickened torso surface, lower edge given by a smooth function of the azimuth | Rounded points, visible thickness |
| Thick appendage (tail, trunk, tentacle) | `loft` with round sections, radius fading out at both ends | Radius of curvature of the axis > radius of the part everywhere, otherwise the skin folds onto itself |
| Flat appendage in several blades (fan, crest, fin) | Wide flattened `loft` volumes, common root hidden in the body | Overlap of about a third; check the silhouette from behind, and the root after any lengthening |

**Visible or hidden joint.** A limb merged into a surface of the **same color and uncovered** (sleeve, bare thigh) needs `sink=.00003, dive=.0015`, otherwise a thin ridge marks the joint. Under clothing, keep the default settings.

**Hands and feet of a simplified style.** A single volume. Thumb, hollow or lobes only if the sheet shows them clearly. For real fingers: `three-d-modeling/references/measured-cage.md`.

**Proportions.** Read them on the full sheet, in head heights: total height, bust, arm length (where does the hand stop: waist, hip, knee?), foot width against leg width. No default ratio replaces this reading: a mascot, a teenager and a giant share none.

## 3. Whole character
A small module calls the body, then the head, placed on a pivot at `NECK_Z`. Check on the sheet what the chin hides of the collar. Render front, side and back against the full sheet, then a few attitudes with real expressions: a character is judged in action, not in a neutral pose.

## 4. Troubleshooting
| Symptom | Likely cause | Correction |
|---|---|---|
| "It looks amateurish" without a precise defect | Weak volumes, broken curves, gloss that is not on the sheet | Compare the volumes with the sheet, rebuild as smooth surfaces, correct the finish |
| Disturbing character | Only the mouth moves, pupils fixed and centred | Make eyelids, cheeks and eyebrows act together |
| Hands that catch the eye | Too many details for the style | Simplify to the level of detail of the face |
| Sleeve gaping with raised arm | Shell too stiff, badly spread weights | Higher armhole, computed weights, test the pose |
| Gap or hole at the shoulder depending on the pose | The axis of the arm comes out through the top of the torso | Root of the axis fixed at the core of the torso; check `F.open` and a single exit |
| Thin line on the chest or the groin | Joint that dives too abruptly | `sink=.00003, dive=.0015` |
| Pointed neckline | Edge defined by a height on an almost flat surface | `neck=` and `ring_at` |
| Step under the armpit | Edge of the fabric too thick | `thin` |
| Visible ball at the end of an appendage | Radius with non-zero slope before the round end | Radius that fades out, without an added end |
| Render that never comes | Slow part or GPU queue | Time each part; look at who holds the lock |
| Mismatched characters | Different light, gloss or line thickness | Same kit, same check render, group sheet |
| Many retouches without progress | Construction wrong from the start | Back to the construction sheet |
