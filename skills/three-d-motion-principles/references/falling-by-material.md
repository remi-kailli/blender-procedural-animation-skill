# Something falls: the material decides

**Doubt answered:** bounce, squash, break, glide or splash?
**In one line:** hard, no deformation and it leaves at once; elastic, it squashes and recovers; soft, it spreads and stays; light, the air carries it; in water, the splash tells the mass.

## Signs
All objects bounce alike, a hard object flattens, or every fall in water makes the same splash.

## Classical practice
| Material | At contact | Afterwards |
|---|---|---|
| Small and hard (marble, steel ball) | Contact shown, no squash | Leaves at once, shorter and lower bounces, rolls |
| Very heavy and hard (cannonball, engine block) | No squash | Hardly bounces, then rolls or stays |
| Elastic (rubber ball) | Squashes | Recovers its shape as it leaves |
| Soft (dough, wet clay, mud) | Goes straight to the spread shape | Stays spread |
| Thin box or panel | A corner lands first and gives | The rest lies down more slowly |
| Leaf, sheet of paper | No impact | Loops, slowed at each change of direction |
| Light cloth | Lands with air still under it | Flattens afterwards |
| Thick cloth | Falls fast, without floating | Sinks into a heap |

- The shape changes at the contact, not before.
- A hard object that is **struck** very hard may deform for an instant, if it recovers within a few frames. One that simply falls does not.
- Believable matters more than real: a fragile object can survive improbable bounces if a pause lets us think it is saved before it breaks.

**In water:**
| Object | Water | Rings |
|---|---|---|
| Leaf | No splash | A few, soon gone |
| Pebble | Thin vertical jet | Small circles |
| Large rock | Wide crown, then a column that rises in the centre | Far from the contact |

## 3D adaptation
- Fall: gaps that open until the contact, one contact frame, departure on the next one. Take the count from height and gravity.
- Hard object: constant scale. Soft spread: stepped key between the two shapes, or a simulation when the flow itself is the subject.
- Leaf: draw the looping path, tight at the turns; the orientation follows the curve.
- Rolling: angle = distance / radius, otherwise it slides.
- Splash: three offset stages, crown, centre column as the crown falls back, rings that widen and slow. Choose between drawn shapes and simulation with `procedural-blender-animation/references/fx-and-simulation.md`.
- An object keeps the same material through the whole film.

## Check
- Material written before animating, one row of the table followed. Bounces shorter and lower.
- Ask, without sound: "What is it made of?" For water: "How heavy was it?"
