# Hand-drawn looks: wash, pastel, ink and hatching

Load this for an illustrated render: watercolour, gouache or pastel washes, broken ink line, hatching or stippling in the shadows, paper left bare in the lights. Everything lives in a real-time material and in compositing. No image model repaints a frame.

Every number below is a starting point for a 1080-line frame. Convert widths to a fraction of the frame height, then set them on a 1:1 crop beside the reference. To restyle one finished render from its passes instead, see `procedural-blender-animation/references/fx-showcase.md`.

## 1. Read the reference first
Fill one line per property before building anything. A look is a combination of these answers, not a preset.

| Property | What to observe | What it sets |
|---|---|---|
| Lights | bare paper, a paler pigment, or another hue | the pigment curve |
| Shadow | darker pigment, a tint, hatching, or a mix | shadow colour and strokes |
| Edge of a wash | sharp, broken, bleeding, with a darker rim | threshold width and noise |
| Line | width, pressure, gaps, double strokes, colour | the outline pass |
| Strokes | direction, length, spacing, taper | the hatching |
| Support | grain size, where it shows | the paper layer |
| Motion | still between drawings, or redrawn | the refresh rate |

## 2. Split the work
- **Material** (lighting converted to a value, then output as emission): wash, pigment, overexposure, strokes.
- **Compositing**: outline, wobble of the line, slight bleed of the colour past the line, paper grain.
- The material writes what the outline needs into custom outputs: zone number, depth, normal, and a flag for lines that may be redrawn. These values are smoothed by sampling, unlike the usual depth pass. Check on a crop that the engine really fills them for emissive or blended materials.

## 3. What makes the style
1. **Overexpose the pigment instead of mixing it with white.** Multiply the pigment first (start near 1.7 plus a small offset, capped at 1) and reach the paper only in the brightest values. Hues then shift as a thin wash does: a green goes toward yellow, an earth toward peach. A plain mix with white gives chalky, grey tints. If the reference is gouache or opaque pastel, the paler mix can be the right one: compare both on one swatch sheet.
2. **Short, irregular wash edge.** Add two noises (one broad, one fine) to the light value before a narrow threshold. A wide threshold keeps an airbrushed 3D look.
3. **Tinted shadow.** Multiply the pigment by a hue taken from the reference shadows, often cooler or browner than the light, with a slightly darker rim where the wash would dry.
4. **Strokes that look drawn.** Start near 3 px wide, long, close together, tapered at both ends, with random length and presence. Too thick, they read as a printed pattern. Remove strokes whose width falls close to zero, or light areas fill with stray scratches.
5. **Free strokes outside the shadows.** Place some patches with a noise, on the set as well as the subject, so that hatching is not a mechanical copy of the light.
6. **Outline.** Take the local maximum minus the local minimum of the custom outputs, then displace the result with a two-scale noise, vary the pressure and add a second stroke in places. Extend the image edge in the displacement, or black dashes appear along the frame border.

Tune in this order: values without line, then wash edge, then line, then strokes, then paper. A line or a grain added early hides a wrong value structure.

## 4. Stability in motion
- Read pigment patches from the **rest position** stored per vertex: they follow the deformed surface instead of sliding on it.
- Keep hatching in screen space but relative to a point of the subject: it neither swims when the subject travels nor turns with every fold. Check it also when the camera moves closer, since the spacing must stay readable.
- Redraw the line of the performing subject every 2 or 3 frames as a starting point, in step with the pose rate if the animation is held. **Keep the set still**: a background that shimmers as a whole distracts. Verify with the difference between held frames, which must be zero on the set.
- Judge on a clip at real speed. A frame that looks drawn can boil in motion.

## 5. Pitfalls
- Give the same zone value to parts that must not be separated (pupil, highlight and lashes; buttons on a coat; bolts on a panel) and cut their inner outline, or the area fills with lines.
- Leave large flat receivers (ground, walls) out of the depth test of the outline; separate them by zone number only.
- Thin strands (grass, hair, cables) turn into black sticks under a full outline: give them a zone value close to what lies behind.
- The first frame may include shader compilation, sometimes a minute or more: measure the cost on the following ones.
- A filmic view transform changes flat pigments. Choose the transform with the swatch sheet, before tuning colours.

## 6. Acceptance
- [ ] One frame beside the reference at equal size, and a 1:1 crop of line, wash edge and strokes.
- [ ] The value structure reads with line, strokes and paper switched off.
- [ ] A clip with subject motion and one with camera motion: no sliding pigment, no swimming strokes, still set.
- [ ] Numbers recorded with the frame height they were tuned for.
