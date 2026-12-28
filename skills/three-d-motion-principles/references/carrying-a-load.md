# Walking with something heavy

**Doubt answered:** what changes in a walk under a load, and how long is a step?
**In one line:** the body stays low, the knees never straighten, the feet skim the ground, and the load hardly rises.

## Signs
The usual walk with an object glued to the hands: legs straighten, body and object bounce at each step.

## Classical practice
| | On the back | In front, arms down |
|---|---|---|
| Trunk | Leans forward under the load | Leans back to balance, back rounded |
| Head and shoulders | Head low | Shoulders dragged down |
| Legs | Bent, body lowered | Bent through the whole step |
| Feet | Turned out, close to the ground | Turned out, barely lifted |

- Starting point: about 16 frames per step at 24 fps for a load carried in front (0.67 s), slower than an ordinary walk.
- As the legs pass, the body rises very slightly; the load does not.
- Unequal steps with short pauses tell fatigue. The other solution is to hurry in small sliding steps before the grip gives way.

## 3D adaptation
- Load: near-constant height in world space. The arms absorb the small rise of the trunk.
- Cap the pelvis below its usual walking height so that no leg can straighten.
- During a pause the weight still settles: the pelvis sinks, the chest breathes. A total freeze reads as a stopped playback.
- Planted feet stay planted. If a foot must slide, write it in the shot notes so that the check treats it as intended.
- Cycle construction: `three-d-body-animation/references/locomotion-cycles.md`.
- **Dose:** the ratio of load to carrier decides. A strong carrier walks evenly; a weak one shortens its steps and pauses more often.

## Check
- Height of the load: flat curve. Height of the pelvis: almost flat. No straight leg. Step durations differ.
- Ask, with the load hidden: "Is it carrying something?"
