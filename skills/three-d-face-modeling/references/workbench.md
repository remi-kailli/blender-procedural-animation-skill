# Face workbench: sheets, construction, settings, troubleshooting

## 1. Sheets to produce
Attach the sheet of the approved character to every request. Repeat the same identity sentence everywhere. Require: smooth surfaces, matte without highlights, plain light background, no text.

| Sheet | Request | Defects to reject |
|---|---|---|
| Grey clay | Head alone, one grey material for everything, three views at the same scale: symmetrical front, three-quarter, strict side; mouth closed | Front view hiding an eye, three-quarter almost in profile, parts changed compared with the character |
| Expressions | Strict front, regular grid; the emotions the story needs, for example calm neutral, joy with open mouth, laugh with closed eyes, surprise, worried, sad, thoughtful, determined; "the whole face acts" | Turned head, added hand or prop (to be ignored in writing), feature the character does not have (white of the eye, lashes, teeth) |
| Expressions from the side | The open mouths and one closed expression: first row in three-quarter view, second in profile, same expressions in the same order | Changed head shape, expression different from the front |
| Mouths | Same framing: M, A, E, I, O, U, F, L, or the sounds of the language spoken | Invented teeth or tongue |

**Producing the expression sheet**
1. Start from the approved head sheet as the image to edit, never from a description alone. Describe each cell by what brow ridges, eyelids, cheeks and mouth do, not only by the name of the emotion.
2. Feature still undecided (teeth, tongue, eyelids): generate two complete variants that differ only by it, and decide on the images.
3. One wrong cell: ask for the change of that head only, everything else identical, then check by image difference that the others did not move. Regenerating the whole sheet would lose the good ones.
4. Generate the side sheet from the chosen front **and** the head sheet: jaw depth, lip projection and mouth corner cannot be read from the front.
5. Settle front and side together before any 3D fitting.

When two sheets contradict each other, redo the grey one with the approved sheet as the **first reference**.

## 2. The kit in short
Frame: x screen right, y backwards, z up; the face looks towards -y. Head about 0.55 unit wide, base at z = 0.

```python
SKULL = Surface(front, fore, back, center)          # three outlines [(distance, z)], from top to bottom
FACE  = Face(SKULL, eye={}, mouth={}, brow={}, mounds=[dict(at=(x, z), w=.30, key='cheek')], base={})
P     = FACE.params(dict(hw=.07, up=.01, dn=.08))   # refuses an unknown setting
v, f, idx = FACE.skin(P)                             # whole skin; idx 1 = inside of the mouth
FACE.eye_parts(P, +1); FACE.brow(P, +1); FACE.tongue(P); FACE.blush(v, (x, z), width)
```

- `eye`: `x, z` position, `a, b, c` half axes (width, depth, height), `tilt`, `open`, `pupil`, `nose` (pupil towards the nose), `line` (thickness of the lash line), `lashes` (none by default), `glint` and optional `glint2`.
- `brow`: `x, z, half, r, arch, drop, flat, taper`. `mouth`: `z, depth, lip_r, lip_w, reach, tongue`.
- `mounds` creates soft animatable volumes: cheeks, chin, cheekbones, forehead. The key becomes an expression setting.
- `base` adds the settings specific to the character (jaw angle, ear spread); read them in `head()`.
- A heavy eyelid is set with `lu` (0 = mid eye, 58 = open) in `base`, not in each expression.
- `res` sets the fineness; lower it for fast trials, never for the close-up.
- The values shipped in `BASE`, `EYE`, `BROW`, `MOUTH` and in the template are neutral demo values. None is a recommendation: replace each one with a reading from the sheet, in percent of the head width.

Primitives: `tube` (rod with round ends), `ball`, `ring` (disc with a round rim), `loft` (volume with oval sections), `spline`, `join`, `mirror`. Every part is a surface described by a formula or a sweep; no remeshing.

## 3. Building according to morphology
**Mouth in the skin of the face** (human face, round mascot): a single `Face` with `eye` and `mouth`.

**Muzzle as a separate volume** (crease visible all around it on the sheet): one `Face` for the skull with `eye` and without `mouth`, a second one for the muzzle, on its own `Surface`, with `mouth` and without `eye`.
- Centre of the muzzle in front of the skull; its back stays sunk inside. The crease comes from the intersection: aim for a clean, even one.
- Open mouth: the jaw goes down with it. One `mound` at the chin of the muzzle, plus a vertical offset of the mouth; check that the lower edge keeps a lip of constant thickness.
- Closed, drooping mouth (sad, M, F): the hanging lips keep **round** lobes and the dark arc of the mouth stays visible; pointed lobes read as a moustache.
- Teeth: attached to the **upper jaw**. Position taken on the upper edge of the mouth at rest; they do not go down when the mouth opens.
- Nostrils: small dark caps slightly sunk in the surface, oriented by the normal. Groove between nose and mouth: soft hollow in the surface or thin line that follows `Surface.on`.

**Rigid jaws** (beak, shell-like mouth, puppet or robot jaw): two `loft` volumes, upper and lower, without `mouth`.
- Read the upper and lower ridges on the side view, the width on the front view. Half width and half heights fall as `sqrt(1 - t^2)` at the end for a round tip; the base enters the skull.
- **The mouth is the space between the two halves**, never a hole cut in one of them. The halves meet at the corners, even wide open. Generated sheets are often wrong here: check it before modeling and write the correction.
- The emotion then goes through the opening angle, the joint line that rises or falls at the corners, and above all eyelids, eyebrows, cheeks and mobile appendages.
- The upper half never changes shape. If its tip hides the mouth from the front, tilt it **as a block** around the corners. Find the angle per expression by comparing the visible share of mouth with the sheet; zero when closed. Paint its underside as the inside of the mouth, otherwise the tilt shows a strip of the outer color.
- The lower half turns around a hinge placed at the mouth corner, **inside** the head; it carries tongue and dark interior.
- The more a rounded lower half opens, the more its edge draws a smile, whatever the corners do. Keep it almost closed for negative emotions, or change the shape of its edge.
- Its edge follows the underside of the upper half along the whole length; otherwise a gap appears when closed.
- Look at several open expressions in three-quarter view: that is where a gap or a part going through is seen.

**Color zones on the skin** (mask, belly, patch, painted band): color per vertex computed by a smooth function of position, material `'Col'`. First find what the drawing follows on the sheet: distance to a tip, to an axis or to a plane. Narrow transition for a clean edge, wider if the sheet shows a fade. A fold drawn between two zones is a real soft step of the surface.

**Round ear**: thick disc with a round rim and a hollow, or tubular ring plus a back; root behind the outline. **Lock of hair, quill or leaf-shaped element**: curved `tube` whose radius grows in the middle; count the elements on the sheet, a few clearly separate ones read better than many thin ones. **Lobes on a rod**: same axis, overlap of about a third.

## 4. Expressions: starting points
Directions relative to the neutral face, to be fitted on the sheet. The numbers are settings of the kit, not proportions.

| Expression | Mouth | Eyelids | Eyebrows | Rest |
|---|---|---|---|---|
| Neutral | that of the character at rest | open | at rest | slight convergence |
| Joy | wide, opening mostly downwards | the lower one rises a little | higher | cheeks up |
| Laugh | wider still | closed, **arc upwards** (`lu` and `ld` equal, around 40) | high | cheeks up, no eyeball |
| Surprise | vertical oval | wide open | very high | smaller pupils |
| Worried | small, corners low, half open | a little low on the outside | `ba` negative, `bc` negative | |
| Sad | closed, corners low | low, tilted outwards | like worried, lower | gaze down |
| Thoughtful | small, off-centre, wavy | one eye narrowed | one low, one very high | gaze up and to the side |
| Determined | small smile | tilted towards the nose | low, `ba` positive, almost straight | |

- Speech: M closed; A tall; E and I wide and low; O oval; U small and round; F almost closed; L half open, tongue up. Eyelids and eyebrows keep the current emotion, speech changes the mouth only.
- The number of vertices of the skin is constant from one expression to the next: interpolate the **settings**, not the positions. At the closed/open transition, check three intermediate images.

## 5. Reading the checks
- `forms`: reference on top, 3D below. Look first at the place and size of the eyes, then the outline, then the parts.
- Silhouette overlap: an alert when it drops (85 % is a starting point), never a proof. A three-quarter view whose angle differs from the sheet gives a worthless number.
- `bands`: a band that wavers, pinches or breaks reveals a bump.
- `closeup`, on the right: black and white lines expected around the eye, the lips, the lashes. A pale oval around the closed eye is the shadow of the volume; a sharp line is a part that sticks out.
- `color_large`: front, three-quarter, opposite side. That is where a floating part or a tongue going through the cheek shows.

## 6. Troubleshooting
| Symptom | Likely cause | Correction |
|---|---|---|
| Line across the cheek or between the eyes | Applied part, or discontinuous function | Put the volume in the skin; limit the function to its zone |
| Spike at the mouth corner | Eyeball, tongue or pocket going through | Smaller cap, tongue narrower than the mouth |
| Notched eye edge | Mesh that does not follow the edge | Line up the vertices on curves parallel to the edge (done by the kit) |
| Dark gap at the eye corner | Opening of the skin larger than the visible eyeball | Lower `open` or enlarge `a`, `c` |
| Bulging eye from the side | Eyeball too far forward | Reduce `b` or sink it more |
| Dented face outline | Appendage in front of the edge | Move the root back, `free_outline` at 0 |
| Dull skin in color | Filmic view transform, color read in the shadow | Standard view, color read in the lit zone |
| Unwanted varnished look | Specular or coat not zero | Specular at 0, roughness at 1 |
| Bent eyebrow on worried or sad | Curve that breaks as it passes over the eyelid edge | One hollow curve over the whole length, inner end high |
| Very slow render on a muzzle or a mask | `Surface.on` called on a large grid | Compute the grid once and keep it, or describe the part by directions |
| Absurd surface points | `Surface.on` called outside the front outline | Stay inside the outline, or place the part by hand |
