# From the computed form to the rig

Read this before freezing the form. General rigging method: `three-d-rigging`. What follows applies to a body built with `scripts/body_kit.py`. Scope of the evidence: numeric checks and a short walk, jump and wave test on one stylized character; anything beyond is `NOT_OBSERVED` until you test it.

## Why freeze
Recomputing the form at each frame gives clean shoulders but costs seconds per character and per frame, and is awkward to animate. So the **neutral skin** is frozen and corrections are computed.

## Order
1. Form approved. Lighten the density of the large parts.
2. Skeleton: pelvis, back, chest, head, shoulder, arm, forearm, hand, leg, foot, long appendages in three or four segments. Elbow slightly bent at rest.
3. Weights written by formula, from the same axes as the form (share of the arm against share of the torso, position along the limb). Buttons, buckles, pockets: rigid, weight of their centre.
4. **Computed shoulder correctives**: for a grid of arm directions (height, forward angle), bend the skin with the bones, bring it back onto the computed form of that pose with `project`, smooth the displacement, then express it in the neutral pose. Same vertices everywhere, so a simple difference.
5. Trigger by the direction of the arm in the frame of the chest, with hat functions whose sum is 1.
6. Checks, then a short animated test before applying it to other characters.

## Lessons
- **Round arm: no twist.** Orient the skin bones by the shortest rotation towards the elbow, the wrist and the end.
- **Root of the arm on a bone that turns without stretching**: otherwise the armpit tears when the arm lengthens.
- **Last hidden rows of the root**: corrective brought to zero and zero weight where they touch the torso; check that they stay inside, stretched arm included.
- **Arm pressed on the body**: leave hidden the skin that entered the contact; trying to bring it out creates spikes.
- **Hem around a limb** (shorts, sleeve): own bone that slides along the limb, not a limb weight.
- **Short arms, large head**: stretching as an option, zero by default.
- **Arm that switches from shoulder-driven to hand-driven**: give the switch more frames than the body action and start it earlier, otherwise the hand jumps from one frame to the next.
- **Stretched arm that trembles during a hold**: an iterative IK solver with stretching can place the elbow elsewhere at each frame while the target barely moves. Find the limit of your solver: move the hand away little by little up to the real stretch of the poses, not only around the straight arm, and record where the elbow starts to jump. Beyond it, compute the elbow directly (triangle shoulder, elbow, wrist, side given by the pole). Check on a held pose with breathing: no back-and-forth of the elbow or the skin from one frame to the next.

## Sculpted body with detailed hands and feet
- **No weight jump at the borders between parts** (wrist, toes): write the limit as a function of position, never as a test on the label of the part. A jump is invisible at rest and tears the skin as soon as the joint turns.
- **Front of the foot: a single oblique line**, from the base of the big toe to that of the small one. Everything in front stays flat when the heel rises; the small toes, set further back, partly follow the foot.
- **Closed or supporting hand: computed form, then corrective.** Build the pose without intersection, bend the skin with the bones, store the gap brought back to rest, and trigger it with the same control as the fingers.
- **Expressions on the same topology**: one shape key per expression. Teeth and tongue: one object per expression, stored at the back of the mouth while the control is low; look at mid-travel too.
- **Four-legged pose from an upright body**: first measure arm + hand against leg. Absorb the difference in the shoulder blades and the hand first, then in elbows, knees and back.

## Minimum checks
Rest unchanged; each control acts; hand on its target; elbow without jump; shoulder/hand switch without gap; foot fixed when the body moves; nothing below the ground; gap between skin and computed form on the grid **and between its points**; root hidden. On the test: greatest speed and greatest jolt per bone, frame by frame.
