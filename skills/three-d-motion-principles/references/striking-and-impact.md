# Striking, and placing the sound of an impact

**Doubt answered:** how do I space a hit, and on which frame goes the sound?
**In one line:** the tip trails behind the body, the widest gap is the last one before contact, and the sound comes one frame after the contact.

## Signs
The hit slows down before it lands, the tool leaves with the hands, or the noise seems early.

## Classical practice
- **Heavy tool:** the pelvis goes first and the tool stays on the ground; the back reverses as it passes in front; at the top the eyes find the target; body and head come forward **while the tool is still going back**.
- **Bare hand, stick or light tool:** the elbow comes down while the hand is still rising, leads the descent and holds the wrist back as long as possible; the wrist snaps last. It is easy to overdo it on a small gesture.
- **Descent:** tight at the top, then gaps that open; the last one is clearly the widest, with nothing between it and the contact.
- **After:** a rebound or an absorption, with a new reversal of the back for a large hit.
- **Sound:** on the frame after the contact, when the tool or the object leaves again.

## 3D adaptation
- No flat tangent on the contact key. On a soft target, put the farthest key after the contact; on a hard one, break the tangent at the contact so that the tool arrives at full speed without passing through.
- Starting point for a large two-handed tool: about 7 frames of descent at 24 fps, fewer for a small object.
- Lag belongs to the swing. At the impact, hand, tool and target meet on the same frame.
- The sound offset is for clear impacts only, not for lip sync. In music-driven editing, test it against the one-frame tolerance of `three-d-mise-en-scene/references/music-driven-edit.md`.
- **Temperament:** only the preparation changes: botched, stretched, or overplayed.

## Check
- Speed of the tip is highest on the last interval (`three-d-body-animation/scripts/motion_path.py`).
- Ask: "Is the tool still going back when the body already goes forward?"

## Limits
Exaggerated hit with a pause on impact: `three-d-body-animation/references/workbench.md`.
