# Shaking, shivering, vibrating without looking like a bug

**Doubt answered:** how do I make a body or an object vibrate cleanly?
**In one line:** a good shake is an **action that progresses**, whose order is shuffled or which alternates between two paths.

## Signs
Two alternating poses that flicker, constant amplitude, the whole body shaken as one block.

## Classical practice
| Recipe | Principle | Use |
|---|---|---|
| Step-back | Two positions forward, one back, along one action | Reed in a breeze, light quiver |
| Settling | From one extreme to the other, closer to rest each time | Plucked ruler, struck blade, object that ends its vibration |
| Two-path | The same action on two paths, alternating, close at both ends and apart in the middle | Head nodding with age or anger, trembling hand, scraping feet |

- Two-path is the most alive: the shake is born, grows and dies. Step-back soon looks mechanical.
- The two paths need not be regular; they can cross and spread unequally.
- Different amplitudes per part avoid the block: in the cold, knees more than head. A shake can also travel up the body.
- Holding a position for one more frame now and then breaks the regularity.

## 3D adaptation
- `python scripts/shake_order.py step-back 9`, `settling 17` or `two-path 12` prints the order; `--range 10 40` prints the time at which the action is evaluated.
- Animate the action **without** the shake, approve it, then add the offset to one part, across its path.
- Lengths: step-back of n positions, 2n - 4 frames; settling, n frames; two-path, 2n frames. Start with 8 to 15 positions for two-path.
- Alternating at every frame interacts with motion blur and with the frame rate of the delivery: judge on the final render at real speed.
- On a character, declare the shake in the shot notes. In an effort, try without it first: tension often comes better from the pelvis and the back.
- Check penetrations at both extreme offsets.

## Check
- The action moves on while it shakes; amplitude starts and ends near zero.
- Ask: "Intended or a defect?" If the reviewer hesitates, remove it.
