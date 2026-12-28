# Pulling something that resists

**Doubt answered:** how do I make a load and its resistance felt?
**In one line:** the body gathers before the object moves, the object refuses, the feet lose ground, then the pull starts again, stronger.

All rules here are **3D adaptation**, deduced from lifting, pushing and throwing and tested on few cases.

## Signs
The object gives way at the first pull, then the character keeps the same diagonal: we see that it pulls, not that it is heavy.

## 3D adaptation
| Phase | Relative duration | Body | Object |
|---|---|---|---|
| Gather | Two to three times the pull | Pelvis low and back, knees bent, back round | Still |
| First pull | Short, a few frames | Thrown back in one go | Barely moves, a little later |
| Refusal | As short as the pull | Feet slip toward the object | Stops |
| Lost ground | About as long as the gather | One foot, then the other steps back; sits lower | Slides back |
| Struggle | The longest | Small unequal pulls | Moves in jerks |
| Last effort | Very short gather, then pull | Goes back to the end of the shot | Slows, then accelerates |

- If there is a voice, it decides the frames: `references/effort-on-sound.md`.
- **Two separate traction curves**, one for the puller and one for the object. A single curve shifted by one or two frames shows no resistance.
- **A third curve for the gather**, from 1 (low, round) to 0, passed through pelvis, back, chest and head with small growing delays.
- Compute the place of the body so that the arms stay almost straight and within reach; smooth it, then check limb length again.
- Plant the feet in world space: they step back in the gather and slip in the pull. Otherwise the pelvis moves alone and the legs stretch.
- If the proportions prevent a round back, take the contrast from pelvis height and body angle. Check the arms against head and clothing.
- Close every delay before the last frame if the next shot starts from that pose.

## Check
- Object still during the gather, late at each pull.
- Limb length constant and no penetration, over the whole shot.
- Ask at the first pull: "Do you believe it will not give way?"
