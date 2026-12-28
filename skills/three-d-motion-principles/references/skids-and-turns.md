# Skidding or changing direction at speed

**Doubt answered:** how do I show weight when a launched body must turn?
**In one line:** it leans into the bend, its feet slide and slow down, then the pelvis leads the way out.

## Signs
The character pivots on the spot, or changes direction without losing speed.

## Classical practice
- Three stages: arrival, skid, exit. The body leans toward the inside of the bend.
- Positions are far apart at the start of the skid and tighten; the path itself turns.
- A small alternating offset of the **feet** gives the scraping; the body does not shake.

## 3D adaptation
1. Path of the body: one curve that brakes, without any shake.
2. Lean from the entry, strongest in the tightest part of the bend.
3. Feet only: a small sideways offset, alternating, that dies out (`two-path` in `scripts/shake_order.py`).
4. Exit: the pelvis goes, the feet catch up.

- Starting point: half a second to one second, that is 12 to 24 frames at 24 fps.
- The same logic holds for a vehicle or a hoofed animal, but the lean differs: a car body rolls outward, a motorcycle leans in.
- Write the slide in the shot notes.

## Check
- Feet shake, body does not. Speed drops through the bend.
- Ask: "Does it lean to the right side?"
