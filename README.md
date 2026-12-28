# Blender Procedural Animation Skill

**Agent skills that let an LLM agent direct, build, animate, review and deliver short 3D films in Blender, entirely through Python: no GUI, no keyframing by hand.**

Give it a brief and references (and a voice line for a character). A small team of agents shares a rough mock-up of the scene, then each one owns a component from shape to motion, while others handle directing, lighting and titles. The hardest moment is proven at final quality before the rest of the film is built. Four productions are shown here: a cartoon series for children, a character film for a brand mascot, a photoreal product commercial, and a clockwork bird that turns into a living one.

<p align="center">
  <a href="https://www.youtube.com/shorts/sXWUyX5rsxw"><img src="media/lolo_preview.gif" alt="Lolo Capi & Tuki: an alarm clock rings on the capybara's head and his friends panic, from a 71 s cartoon episode" width="300"></a>
</p>

<p align="center"><b><a href="https://www.youtube.com/shorts/sXWUyX5rsxw">▶ Watch a full episode of Lolo Capi & Tuki (71 s, vertical, English voices, on YouTube)</a></b></p>

<p align="center">
  <img src="media/octet_preview.gif" alt="Octet, the Kailli mascot: 30 s character film produced with this suite" width="600">
</p>

<p align="center"><b><a href="media/octet_final.mp4">▶ Watch the Octet film (30 s, 1080p, French voice)</a></b><br>Made with <b>Claude Opus 5.6</b></p>

<p align="center">
  <img src="media/noir_braise_preview.gif" alt="Noir Braise: 10 s photoreal burger commercial produced with this suite" width="600">
</p>

<p align="center"><b><a href="media/noir_braise_ad.mp4">▶ Watch the Noir Braise commercial (10 s, 1080p, silent)</a></b><br>Made with <b>Claude Opus 5.6</b></p>

<p align="center">
  <img src="media/colibri_preview.gif" alt="Colibri: 12 s short in which a clockwork hummingbird grows real feathers and takes off, produced with this suite" width="600">
</p>

<p align="center"><b><a href="media/colibri_film.mp4">▶ Watch the Colibri short (12 s, 1080p, silent)</a></b><br>Made with <b>Claude Opus 5.6</b></p>

---

## Contents

- [What it is](#what-it-is)
- [Results: the Lolo Capi & Tuki series](#results-the-lolo-capi--tuki-series)
- [Results: the Noir Braise commercial](#results-the-noir-braise-commercial)
- [Results: the Colibri film](#results-the-colibri-film)
- [Results: the Octet film](#results-the-octet-film)
- [How it works](#how-it-works)
- [The agent workflow](#the-agent-workflow)
- [Example: the first Octet short, step by step](#example-the-first-octet-short-step-by-step)
- [Quality bar: golden poses and the 12 principles](#quality-bar-golden-poses-and-the-12-principles)
- [Limitations](#limitations)
- [Visual quality contract, gates and checks](#visual-quality-contract-gates-and-checks)
- [Installation](#installation)
- [Repository layout](#repository-layout)
- [Versions](#versions)
- [License](#license)

---

## What it is

This repository holds a family of **agent skills**: Markdown playbooks (`SKILL.md` plus references, templates and scripts) that an LLM agent loads when a task matches. They were written for [Hermes Agent](https://hermes-agent.nousresearch.com/), and the format is the open `SKILL.md` convention, so they also work with other skill-aware agents such as Claude Code.

| Skill | Role |
|---|---|
| [`procedural-blender-animation`](skills/procedural-blender-animation) | **Pilot.** The production frame: short intake, tool check, six gates, one owner per component, choice between classic modelling and GPU simulation, effects and mechanical motion, delegation contract, ready-made assembly, render and encode scripts. |
| [`three-d-modeling`](skills/three-d-modeling) | Building meshes from references: proportions, silhouette, likeness matching, creatures and heads built on a measured cage, furry animals, sets, props and products with real construction detail and a frozen part interface. |
| [`three-d-character-modeling`](skills/three-d-character-modeling) | A whole stylized character, from casting to a model ready to rig: order of stages, sheets, body kit, work split between agents. |
| [`three-d-face-modeling`](skills/three-d-face-modeling) | A smooth stylized face with expressions and speech mouths, checked in close-up against its sheets. |
| [`three-d-motion-principles`](skills/three-d-motion-principles) | One short sheet per motion problem (weight, impacts, stopping, stiffness, passages...), for the moment when a movement feels wrong. |
| [`three-d-rigging`](skills/three-d-rigging) | Rigs and controls, built and validated procedurally. |
| [`three-d-body-animation`](skills/three-d-body-animation) | Body acting: golden poses measured by skeleton against their reference, limbs that keep their shape, weight, timing, overlap, locomotion, and a limb probe. |
| [`three-d-hands-contacts`](skills/three-d-hands-contacts) | Hands, grips and surface contacts: orientation, finger visibility, held ropes and cables, contact audit. |
| [`three-d-staging`](skills/three-d-staging) | Intent, story beats, storyboard, cameras and cutting; product-commercial grammar. |
| [`three-d-mise-en-scene`](skills/three-d-mise-en-scene) | Measured directing for the whole film: framing, cuts, speed ramps and retiming, each with a named effect; animatic, re-applicable staging script and shared timeline. Variants and blind tests on request. |
| [`three-d-lookdev`](skills/three-d-lookdev) | Materials, lighting, contrast and the render look, from stylised to photoreal (photographic textures, anti-plastic diagnosis, light linking). |
| [`three-d-quality-review`](skills/three-d-quality-review) | Independent, evidence-based review: inspect, measure, gate, per-element verdicts. |
| [`three-d-finishing`](skills/three-d-finishing) | Edit, titles over 3D, photographic finishing layer and grade, sound mix, encode and delivery. |

The skills are **project-agnostic**: they hold the method (stages, gates, questions to answer, evidence to collect) and contain no character, product, palette, pose, timing value or tolerance from the example films. The pilot even ships a validator (`scripts/validate_suite.py`) that flags personal paths, and any project name you give it, leaking into the skills. The four productions below show what the method produces in practice; the code of the first Octet short is in [`examples/octet`](examples/octet).

---

## Results: the Lolo Capi & Tuki series

**Lolo Capi & Tuki** is a cartoon series for children: Lolo the axolotl panics, Tuki the toucan is always sure of himself, and Capi the capybara knows the answer but nobody listens. In the episode shown here, *Run! It's the Tick-Tock-osaurus!*, two friends flee a ticking monster and hide behind Capi, who has an alarm clock on his head. The picture is rendered in Blender; there is no generative image or video pass on the frames.

<table>
<tr>
<td><img src="media/frames_lolo/1.jpg" width="180"></td>
<td><img src="media/frames_lolo/2.jpg" width="180"></td>
<td><img src="media/frames_lolo/3.jpg" width="180"></td>
<td><img src="media/frames_lolo/4.jpg" width="180"></td>
</tr>
<tr>
<td><img src="media/frames_lolo/5.jpg" width="180"></td>
<td><img src="media/frames_lolo/6.jpg" width="180"></td>
<td><img src="media/frames_lolo/7.jpg" width="180"></td>
<td><img src="media/frames_lolo/8.jpg" width="180"></td>
</tr>
</table>

How it was made:
- **Sound first.** Voices, effects and music are edited as an audio episode, then frozen; every shot is timed on that track.
- **One reference image per key pose**, compared side by side with the render at the same frame.
- **Strong poses, held long enough to read**, with a number of in-betweens chosen per type of action. Heavy actions are continuous instead.
- **Nothing passes through anything:** distances between bodies, limbs and props are measured before a shot is accepted.

The episode is 71 s long (1,776 frames at 25 fps, 1080×1920). Episode 1, *Where's the Mandarin?*, is [on YouTube too](https://www.youtube.com/shorts/iOGiFobrQeE).

This series fed the face, character and motion-principles skills. Its characters and its production tools are not part of this repository.

## Results: the Noir Braise commercial

**Noir Braise** is a fictional burger chain, invented for this test. The brief: a short, photoreal ad that makes you hungry, where the ingredients fly apart and come back together, ending on a titled packshot. The agents were driven by **Claude Opus 5.6**. Everything on screen is rendered in Blender Cycles; there is no generative image or video pass on the film.

<table>
<tr>
<td><img src="media/frames_noir_braise/1.jpg" width="240"></td>
<td><img src="media/frames_noir_braise/2.jpg" width="240"></td>
<td><img src="media/frames_noir_braise/3.jpg" width="240"></td>
<td><img src="media/frames_noir_braise/4.jpg" width="240"></td>
</tr>
<tr>
<td><img src="media/frames_noir_braise/5.jpg" width="240"></td>
<td><img src="media/frames_noir_braise/6.jpg" width="240"></td>
<td><img src="media/frames_noir_braise/7.jpg" width="240"></td>
<td><img src="media/frames_noir_braise/8.jpg" width="240"></td>
</tr>
</table>

How it was made:
- **Cheese: simulated strings, shaped drips.** The strings that stretch and snap between the patties are viscous chains simulated on the GPU. The swelling edges and part of the drips are shaped by script, to stay directable. Everything is baked to one mesh per film frame.
- **Impact: a simulated bun, art-directed layers.** The top bun is squashed by a finite-element calculation with contact. The other layers follow hand-tuned damped motions, with stops against their neighbours.
- **Simulated steam**, computed as volumes for each shot and kept out of the title area.
- **One module per role.** Cheese, impact, look, steam and directing each deliver a script that can be re-applied, and one assembler builds an independent scene per shot. It refuses to save when a module is missing.
- **Rhythm approved first.** An animatic with the final timing was corrected with the client before the final render: two fly-by shots became one, and the last two shots became a single camera move.

**Production figures** (Blender 5.3, Cycles, 1920×1080, 24 fps, 96 spp, one RTX 3070 8 GB):

| | |
|---|---|
| Film | 10 s, 240 frames, 9 shots, silent |
| Render time | ~15 s per frame, about 59 min for the film |
| Steam | about 3 min of GPU computing for the whole film |
| Web delivery | 6.6 MB (H.264, from a 33 MB master) |

This 10 s cut is a faster version of a 15 s film: it reuses the shapes, materials and part of the simulations of that first version, so these figures do not cover the whole production.

What this production taught the skills (all now written generically in them):
- **Choose the method per component.** If dimensions and a few operations describe the shape, model it. If the shape results from forces, contact or growth, simulate it from the first version.
- **Judge a surface textured and lit, never in grey**, beside the reference and at the size it will have on screen.
- **Prove the hardest moment first**, together with the shot that stays longest on screen. That is where weak materials show.
- **A technically clean film can still leave viewers cold.** Defect reviews do not see it; a reviewer in the role of the target audience has to judge the animatic.
- **Stale scenes are silent errors.** Assembly, render and encode scripts now refuse missing, outdated or mixed inputs.

## Results: the Colibri film

**Colibri** ("hummingbird" in French) is a 12 s short built to answer one question: "how did they do that?" A drop of molten gold wakes a clockwork hummingbird, its brass plates open and become real feathers, and it takes off. The agents were driven by **Claude Opus 5.6**. Everything on screen is rendered in Blender Cycles; there is no generative image or video pass on the film.

<table>
<tr>
<td><img src="media/frames_colibri/1.jpg" width="240"></td>
<td><img src="media/frames_colibri/2.jpg" width="240"></td>
<td><img src="media/frames_colibri/3.jpg" width="240"></td>
<td><img src="media/frames_colibri/4.jpg" width="240"></td>
</tr>
<tr>
<td><img src="media/frames_colibri/5.jpg" width="240"></td>
<td><img src="media/frames_colibri/6.jpg" width="240"></td>
<td><img src="media/frames_colibri/7.jpg" width="240"></td>
<td><img src="media/frames_colibri/8.jpg" width="240"></td>
</tr>
</table>

How it was made:
- **The plates really become the feathers.** Each body plate is a fan of strips lying edge to edge around a central shaft. Closed, they form solid brass; they then separate, curl and lengthen into barbs. The mesh keeps the same vertices throughout, so motion blur stays correct, and the main transformation plays without a cut.
- **Simulated where forces make the shape.** The gold running through the gears is a fluid simulated on the GPU, with the mechanism as its obstacle. The curl of the opening feathers comes from a thin-shell growth simulation. Gears, beak and legs are modelled classically, and the wings are animated by script.
- **Seven roles, one frozen interface.** Bird, mechanism, wings, plumage, gold, set and directing share a single file for timing, anatomy and the path of the gold, so each could work without waiting for the others.
- **Hardest moment first.** A 3 s excerpt of the transformation was rendered at final quality and shown to the client before the rest. The wings were rebuilt after that feedback.

**Production figures** (Blender 5.3, Cycles, 1920×1080, 24 fps, 96 spp, one RTX 3070 8 GB):

| | |
|---|---|
| Film | 12 s, 288 frames, 5 shots, silent |
| Render time | ~47 s per frame, about 3 h 45 min for the film |
| Plumage | about 1.6 million vertices, baked to one cache per shot |
| Web delivery | 8 MB (H.264, from a 23 MB master) |

## Results: the Octet film

**Octet** is the mascot robot of [Kailli](https://kail.li/en), which helps companies put AI to work. This 30 s presentation film replaces the first 15 s Octet short: same character and same voice recordings (in French), everything else rebuilt. The agents were driven by **Claude Opus 5.6**, and an outside critic running on another model reviewed each stage. Everything on screen is rendered in Blender Cycles; there is no generative image or video pass on the film.

**The story:** Octet introduces himself in front of a wall of wool, which turns out to be a giant tangled ball with a whole office caught in it. He pulls a thread, wakes the ball up and runs. Then he turns round, cracks the thread like a whip and untangles everything; the thread ends up underlining the logo.

<table>
<tr>
<td><img src="media/frames/1.jpg" width="240"></td>
<td><img src="media/frames/2.jpg" width="240"></td>
<td><img src="media/frames/3.jpg" width="240"></td>
<td><img src="media/frames/4.jpg" width="240"></td>
</tr>
<tr>
<td><img src="media/frames/5.jpg" width="240"></td>
<td><img src="media/frames/6.jpg" width="240"></td>
<td><img src="media/frames/7.jpg" width="240"></td>
<td><img src="media/frames/8.jpg" width="240"></td>
</tr>
</table>

How it was made:
- **Arms redone in mid-production.** The first version solved the arms with IK targets, stretch and springs: they rippled and changed length. The client pointed it out, and the method was replaced instead of tuned: constant length, joint rotations, a few key poses per gesture. It was proven on a 3 s wave before being extended to the ten shots.
- **The hand leads the thread.** The real path of the fist is published for every half frame and the thread is rebuilt from it in one command. Slack, trailing and falling parts are simulated; the whip wave, the loops and the logo line are drawn, because they have to be read.
- **One interface for ten shots.** Acting, ball, thread, set, cameras, titles and sound share one file for timing and positions, and all worked at the same time on stand-ins.
- **Every shot checked as it came out of the render.** Defects of the edit were fixed without rendering; two shots were rendered again because the thread bent like wire.
- **Sound computed by script**, music included, and timed on the final animation. The voices are real recordings.

**Production figures** (Blender 5.3, Cycles, 1920×1080, 24 fps, 128 spp adaptive, one RTX 3070 8 GB):

| | |
|---|---|
| Film | 30 s, 722 frames, 10 shots, French voice, music and sound effects |
| Render time | ~15 s per frame, about 3 h for the film, plus two shots rendered twice |
| From brief to first complete edit | about 8 h 30, agents and rendering included |
| Arm length, before → after | 15 to 36 cm → 12.9 cm, constant (right arm, 3 s trial) |
| Web delivery | 11 MB (H.264, from an 87 MB master) |

What this production taught the skills (all now written generically in them):
- **A limb keeps its length.** Amplitude comes from the body and the prop, not from a longer arm.
- **A snap lives in the last frame.** The hand must travel furthest just before the accent, or a whip crack reads as a throw.
- **Bodies unfold.** Parts start and stop at different moments; a body that moves as one block looks stiff.
- **A spaced contact sheet hides bad arms.** Character animation is judged on consecutive frames, cropped on each limb.

What still shows: the first strides of the run are very regular, Octet is small during the untangling, and the subtitle of the whispered line is long for the time it stays on screen.

---

## How it works

Everything is **code**. Each asset, pose and camera move is a Python script run by Blender in background mode (`blender -b --factory-startup -P robot.py`). The agent never clicks in a UI; it writes code, renders, **looks at the renders with its own vision**, measures, and iterates.

Key techniques for characters, as applied in the **first Octet short**, whose code is in `examples/octet` (the techniques of the current films are summarised above). The skills describe the *method* generically; the concrete choices below (SDF blends, Rhubarb, warm/cool palette, tolerances) were decisions of this project, not rules of the skill.

- **Procedural modelling from references.** The character is built from simple primitives, SDF-style blends and remeshes, sized from measurements taken on a turnaround image (for example "robot is 0.86 units tall, measured in px on the front view").
- **Pose-to-pose animation in data.** Golden poses are quaternion targets per joint. In-betweens come from eased interpolation plus damped springs for overlap (elbow +2 frames, wrist +4, antenna, body), baked to F-curves with NumPy.
- **Numerical pose solving.** Hard poses (a hand resting *exactly* on a mug rim, pointing at a logo without the arm crossing the head) are solved by small search scripts that score clearance and reach, instead of guessing angles.
- **Measured contacts.** BVH and SDF probes report, frame by frame, the distance between hand and hip, hand and rim, sleeve and ear. Penetrations are fixed before rendering.
- **Hands by intent.** A hand orientation is described in world words ("palm toward the face, fingers up") and solved into a wrist quaternion. Wrist rotation is rate-limited per frame to kill flips, and finger tips are ray-cast from the camera to prove they are visible.
- **Lip sync** from the voice track with [Rhubarb Lip Sync](https://github.com/DanielSWolf/rhubarb-lip-sync) visemes, mapped onto the LED-screen face, plus an amplitude envelope for whisper and shout.
- **Cheap previews first.** 4–8 key frames at low samples and half resolution, labelled contact sheets, then one final render.
- **Look development for readability.** The hero must be the most contrasted element of the frame: warm character on a cool background, cool rim light, no gratuitous light effects.

---

## The agent workflow

Three ideas drive the pilot (v2):
1. **Prove early, produce later.** The hardest part is judged at final quality before the rest is built.
2. **One component, one owner, end to end.** Shape, material and motion of an element are tuned together, not passed from one trade to the next.
3. **Every tool from the first hour.** Generated or scanned textures, simulation, GPU and parallel agents.

```mermaid
flowchart TD
    A["0 · Frame the brief<br/>and prove the tools"] --> B["1 · Split into components<br/>and choose the method"]
    B --> C["2 · Unblock everyone<br/>interface + simple mock-up"]
    C --> P
    subgraph P["Production, in parallel"]
        direction LR
        P1["Hero components<br/>one owner each"]
        P2["Directing<br/>cameras, cuts, rhythm"]
        P3["Lighting<br/>and set"]
        P4["Titles, sound<br/>if needed"]
    end
    P --> D["3 · Judge each hero component<br/>textured and lit + animatic"]
    D --> E["4 · Prove the film<br/>3 s excerpt + longest-held shot"]
    E -->|"✔ critic, then client"| F["5 · Extend<br/>one scene per shot"]
    F --> G["6 · Render, edit, check"]
    G --> H(["Delivery"])
```

| Gate | What must be true to go on |
|---|---|
| 0. Brief and tools | Written brief; GPU render, encoding, simulation and disk space tested for real, or a written fallback |
| 1. Components | Each visible element has a method, an owner and a time budget |
| 2. Mock-up | The mock-up assembles by script and the roles really run at the same time |
| 3. Hero components | Each one is recognisable without a caption and close to its reference; the animatic is accepted |
| 4. Proof | An agent that produced nothing says GO on the excerpt and on the longest-held shot |
| 5. Scenes | Every scene is final and newer than its modules; one final image per shot has been looked at |
| 6. Delivery | The encoded file has been checked, and the remaining limits are written down |

**Classic modelling or GPU simulation?** Classic Blender modelling suits sharp edges, fitted parts, repetition and stable sculpted volumes. GPU simulation (CUDA) suits organic matter and shapes classic modelling cannot make believable: things that flow, melt, stretch, wrinkle or grow.

While the agents work, the pilot renders the assembled scene from fixed cameras every 15 to 20 minutes. It shows conflicts between components early, and gives a time-lapse at the end. Details: [`agent-contract.md`](skills/procedural-blender-animation/references/agent-contract.md) and [`delegation-and-reporting.md`](skills/procedural-blender-animation/references/delegation-and-reporting.md).

---

## Example: the first Octet short, step by step

The character variant of the workflow, as run on the first Octet short (15 s, December 2026) with an earlier version of the pilot: its phase numbers differ from the current gates. The film shown above has since replaced it; the code of the short stays in `examples/octet`.

### 1. Character reference (image generation)

Before any 3D work, the character is designed in 2D with an image model (we used **OpenAI GPT Image**; any capable model works):

| Character sheet | Turnaround | Target render | Blockout |
|---|---|---|---|
| <img src="media/references/1_character_sheet.jpg" width="220"> | <img src="media/references/2_turnaround.jpg" width="220"> | <img src="media/references/3_hero_render.jpg" width="160"> | <img src="media/references/4_blockout.jpg" width="220"> |
| Expressions and poses: the acting vocabulary | Front, 3/4, side and back views, used to **measure proportions** | The look to match (vinyl / clay toy, materials, lighting) | Volume breakdown, used to plan the primitives |

These images are the **contract**. The modelling agent measures them, rebuilds the character procedurally, and compares its renders side by side with the references until the silhouette and proportions match.

### 2. Procedural build

`robot.py` builds the character, the set (desk, branded mug, monitor, lamp, plant) and the lights from code, then saves `shot.blend`. Each sequence's acting lives in its own `acting_seqN.py`, which `robot.py` imports. Rebuilding sequence 2 never changes sequence 1.

### 3. Voice and timing

For each voice line:
- convert the voice to WAV;
- run Rhubarb to get visemes;
- measure the speech envelope (whisper or shout, silences);
- write a **beat sheet**: frame ranges per word, the acting beat, the camera.

Sequences are **chained**: the start pose of sequence N is the end pose of sequence N−1, dumped to JSON (`dump_end.py`), so the film plays as one continuous take across cuts.

### 4. Golden poses first

One strong key pose per beat, rendered as a still in the final camera, plus a black silhouette version. Each pose is checked (intent, line of action, silhouette, balance, contacts, composition) **before** anything is animated. Fixing a pose on a still costs seconds; fixing it after animation costs a full loop.

### 5. Animation, previews, probes

In-betweens, springs, anticipation and squash and stretch, lip sync and camera moves. Then a low-quality animated preview and targeted collision probes on the frames that changed.

### 6. Critique and fixes

An expert-critic agent grades the preview against the 12 principles, the hand checklist and the contrast rules. It writes a prioritised plan (P1, P2, P3) with concrete numbers (frames, angles, camera distances). A fixer agent applies P1 and the cheap P2 items, then runs the single final render.

### 7. Finishing

`post.py` grades the frames. A final editor pass then:
- sets the in and out points of each sequence;
- cuts dead air between voice lines;
- places every voice with `adelay` so the lip sync stays frame-accurate;
- encodes the master in H.264 at CRF 15, plus a light web version.

### 8. The character animation loop

On a character film, this loop runs once per voice sequence. On Octet it looked like this (cameras came from the directing pass; the final render belongs to finishing):

| Step | Agent | Output |
|---|---|---|
| 1 | Poses ∥ Hands, in parallel | Golden poses in the shot camera · hand shapes, wrist aim, contacts |
| 2 | Pilot | Quick pose review on stills: GO, or fix the pose |
| 3 | Animator | In-betweens, lip sync, low-quality animated preview |
| 4 | Critic | Grade against the 12 principles, hands and contrast; P1/P2/P3 plan |
| 5 | Fixer | P1 and cheap P2 fixes, new preview |

On a simple character this loop should stay short: on Octet, spending hours on a 5-second sequence was a sign that something was wrong. Photoreal look work is a different story and is budgeted in the look phase.

Budgets used for Octet (each brief sets its own):

| Stage | Budget |
|---|---|
| Preparation (voice, visemes, end pose of previous sequence, brief) | ~5 min |
| Golden poses ‖ Hands | ~20 min |
| Pose review on stills | ~3 min |
| Animation + preview | ~20–25 min |
| Critique | ~4–6 min |
| Fixes, then final render + encode (Octet) | ~25–40 min |

Lessons that shaped this loop:
- **Sub-agents are slow when they over-verify.** Full-film probes, 100-frame previews and repeated rebuilds dominated the run time. The "fast method" limits previews to a few key frames, probes only the frames that changed, and caps iteration rounds.
- **Hands need a specialist.** Generalist agents repeatedly produced upside-down hands, thumbs sticking up like horns, fingers vanishing into sleeves, and 166° wrist flips in a single frame. A dedicated hands agent with a single hand convention and a wrist-aim solver fixed this class of bug for the whole film.
- **Critique on stills before animating.** It catches reach problems (arms too short to reach the mouth) when they are still cheap to fix.

---

## Quality bar: golden poses and the 12 principles

The skills deliberately do **not** prescribe universal numbers: they ask production questions (which parts deform and why, where attention must go, what duration gives the intended meaning) and require evidence for each answer. See [`quality-pipeline.md`](skills/procedural-blender-animation/references/quality-pipeline.md).

Below is how those questions were answered **for the first Octet short**, as an illustration. The current film dropped two of these answers: arms no longer stretch, and automatic springs no longer drive the limbs.

**Golden-pose checklist used on Octet.** Every item had to pass before animation:
- intent readable in 1 second without sound;
- a single clear line of action;
- the gesture reads in black silhouette, with negative space between the arms and the body;
- no twinning: limbs differ, and shoulders and hips are counter-tilted;
- balance over the supporting foot;
- push the pose 20–30 % past "natural";
- hands validated;
- the face matches the word;
- composition and no tangents;
- the hero is the most contrasted element;
- zero interpenetration, contacts within 0–5 mm.

**The 12 principles of animation** (Johnston and Thomas, *The Illusion of Life*), translated into Octet's parameters:

| Principle | In code |
|---|---|
| Squash and stretch | pelvis −6 to −10 % on anticipation and landing, +4 to +9 % on push-off, volume preserved; arms stretched up to ×1.45 on fast gestures |
| Anticipation | 3–6 frames of counter-movement before every main action, never straddling a cut |
| Follow-through / overlap | elbow +2 frames, wrist +4; damped springs with different frequencies for head, body, hands and antenna |
| Slow in / slow out | keys clustered near the extremes; 70 % of the travel in the first third for snappy gestures |
| Arcs | the hand path is projected into the camera and checked; a passing pose is added when slerp produces a straight line |
| Timing | fast 3–5 frames, normal 6–10, slow 12–20; a golden pose is held ≥ 0.3 s, and accents land 1–2 frames before the stressed syllable |

These values suit a small, bouncy toy robot at 24 fps; another character or style needs its own answers.

---

## Limitations

Be honest about what this is and is not.

**Characters**

- **Simple shapes only.** The method shines on stylised, toy-like characters built from rounded primitives: robots, mascots, vinyl or clay figures. Realistic humans, detailed anatomy, faces with skin deformation, hair, cloth or fur are out of reach of a purely procedural build.
- **Simple hands.** The first short swapped rigid hand meshes; the current film uses simple jointed fingers. That is enough for a mascot, not for nuanced hand acting.
- **Screen face.** Expressions and lip sync are easy because the face is an LED screen of 2D shapes. A sculpted mouth would need a real facial rig.
- **Short arms, limited reach.** The poses are constrained by the character's proportions. The solver can prove that a pose is impossible (for example a hand in front of the mouth), but it cannot invent a better anatomy.
- **Time and compute.** The 30 s film took about 8 h 30 from brief to first complete edit, including about 3 h of rendering on one RTX 3070. This is not real-time and not "one prompt → film".
- **Nobody hears the mix but you.** Agents place and measure the sound; they cannot listen to it.

**Photoreal products**
- **Still CG in macro.** Organic materials (leaves, melted cheese) improve a lot with photographic textures and careful shapes, but in extreme close-up they can still read as CG; a specialised CG artist would go further.
- **Many look iterations.** Photorealism took several rounds of stills and long agent runs; budget days, not hours, and approve look stills before animating.
- **Simulation has a cost.** Soft or melting matter looks better simulated, but each effect needs its own solver tuning and a compatible GPU. Full simulations of detailed stacks remain unstable.
- **Render cost.** Around 15 s per 1080p frame on one 8 GB GPU for the commercial shown here; heavier scenes take longer.
- **Known residual defects are reported, not hidden.** Agents review still images: nobody but the client judged the commercial at real speed before delivery.

**Both**
- **A human director is still needed.** The best fixes came from the director's notes (on the current Octet film: "the arms are rippling"; on the first short: "high-angle shot, not low-angle", "the hand doesn't touch the mug", "the background is too close to the robot's colours", "too many light effects"; on the ad: one fly-by shot instead of two, a single continuous move into the packshot). Appetite appeal and rhythm are judged by a human. The agents execute and self-critique well, but taste and intent come from a human.
- **Vision is a weak judge of motion.** Agents check stills and contact sheets. Subtle timing problems (a pop, a 1-frame flip hidden by motion blur) can slip through, which is why numerical probes such as rotation per frame and contact distance back up the eyes.
- **Brittle example code.** The Octet scripts are a real production log: they work, but they are tuned to that character, set and Blender 5.3. Read them as worked examples, not as a library.

---

## Visual quality contract, gates and checks

For demanding projects, the client's references can be turned into a **quality contract**: observable criteria (scale, macro/meso/micro detail, materials, lighting, composition, atmosphere, motion, delivery), a fidelity tier (high, stylized or labelled proxy), the source and licence of every asset, budgets, and gates in order: baseline still → integration still → motion clip / effect micro-clip → final. Approved milestones are hashed and stay untouched. The method lives in `skills/procedural-blender-animation/references/visual-quality-contract.md`, with companion guides for effects (`fx-and-simulation.md`), mechanical and vehicle motion (`mechanical-motion.md`) and set construction (`three-d-modeling/references/environments-and-props.md`).

Small tools enforce the parts a machine can check. None of them judges how a film looks; the artistic review stays a separate, human-readable pass (`three-d-quality-review/templates/artistic-review.md`).

| Tool (in `skills/procedural-blender-animation/scripts/`) | Checks | Needs |
|---|---|---|
| `quality_contract.py` | contract completeness: inspected references, non-vague criteria, provenance, gate order, temporal review owners, FX proof gates, frames = fps × duration | Python 3 |
| `approval_manifest.py` | approved files unchanged (sha256, paths confined to the root); frame sequences complete, non-empty, padded as declared; reports possibly stale out-of-range frames and byte-identical runs (possible stuck renders) without failing on them | Python 3 |
| `vehicle_motion_audit.py` | sampled rolling, slip, steering, acceleration spikes, spoke strobing | Python 3 |
| `blender_scene_audit.py` | a .blend's delivery facts without running its scripts: missing/external files of every tracked class, packing, scripts, Python drivers on any datablock, cache bake state, frame range, fps, stored resolution, large unmodified boxes in camera; UNVERIFIED (not PASS) when a fact cannot be observed | Blender, headless, no render |
| `blender_recipe_check.py` | the Blender API recipes the skills cite still behave as documented on your version | Blender, headless, no render |
| `validate_suite.py` | skill files, frontmatter, links, orphan documents, Python syntax, personal paths, and leaks of the project names given with `--forbid` | Python 3 |

Production scripts (same folder). They know nothing about the subject of the film:

| Script | Role |
|---|---|
| `preflight.py` | Proves GPU rendering, encoding, simulation and disk space before work starts |
| `film_timeline.py` | Shots, continuous speeds, film frame to local time, shutter (adjustable on a few frames) |
| `assemble_shot.py` | Builds one shot; refuses a missing module |
| `render_frames.py` | Resumable render; refuses draft or outdated scenes and redoes frames from another version |
| `gpu_lock.py` | Shares one GPU between agents in order of arrival and always releases the lock |
| `frame_cache.py` | Redoes only the frames whose inputs changed |
| `encode_film.py` | Refuses missing, draft or mixed frames; encodes, verifies and makes contact sheets |

The modeling skill adds `stage_gate.py` (a stage refuses to start while its references or approvals are missing or out of date; report of what was done, skipped and not verified; standard library only), `sheet_measure.py` (do the reference views agree, gaps between sheet and render, list of what was not measured) and `cage_kit.py` (simple cage laid on a described shape, subdivision, fairing, flipped faces, pose and contact checks), in `skills/three-d-modeling/scripts/`; the last two need numpy and scipy.

The body animation skill adds `limb_probe.py` (segment length, elbow, holds, key density and hand speed on screen, measured on the evaluated rig), `pose_skeleton_check.py` and `joint_limits_audit.py` (poses compared with their reference, joint limits on every frame), `motion_path.py` (spacing and arcs) and `ballistic_body.py` (gravity of a jump). The hands skill adds `clearance_check.py` (objects that pass through each other). The face and character skills bring their own modeling kits and check sheets. The directing skill adds `edl_check.py` (cut list rules, render map, shared timeline export), `measure_video.py` (framing, motion and black-frame measures on a video) and `blind_pack.py` (optional blind comparison of versions), in `skills/three-d-mise-en-scene/scripts/`.

Run the repository tests (173 tests, standard library only except the measured-cage tests, skipped without numpy, scipy and pillow; the Blender micro-fixtures run only when `BLENDER_EXECUTABLE` points to a Blender binary):

```bash
cd tests
python -m unittest -v
BLENDER_EXECUTABLE="/path/to/blender" python -m unittest test_blender_fixtures -v
```

---

## Installation

1. Install [Blender](https://www.blender.org/) (tested with 5.3), Python 3, FFmpeg and optionally [Rhubarb Lip Sync](https://github.com/DanielSWolf/rhubarb-lip-sync).
2. Copy the skill folders into your agent's skills directory:
   ```bash
   # Hermes Agent
   cp -r skills/* ~/.hermes/skills/creative/
   # Claude Code (personal skills)
   cp -r skills/* ~/.claude/skills/
   ```
   Using Claude Code, Codex or another agent? The skills name Hermes tools (`terminal`, `skill_view`, `vision_analyze`…). See **[docs/COMPATIBILITY.md](docs/COMPATIBILITY.md)** for the equivalent of each tool.
3. Ask your agent something like: *"Here is a character sheet and a voice line, make a 5-second Blender animation of this character saying it."* or *"Make a short photoreal product ad in Blender where this burger explodes into its layers and reassembles."* The pilot skill `procedural-blender-animation` asks a few intake questions and takes it from there.

A vision-capable model is strongly recommended: the whole loop relies on the agent looking at its own renders.

---

## Repository layout

```text
skills/                       the agent skills (load these)
  procedural-blender-animation/   pilot: workflow, quality gates, delegation contract
  three-d-*/                      craft skills (modeling, characters, faces, rigging, body, motion principles, hands, staging, directing, lookdev, review, finishing)
tests/                        stdlib tests: suite structure, doc/tool consistency, contract/manifest/vehicle tools, Blender micro-fixture
examples/octet/               the code of the first Octet short (worked example)
  src/                          robot.py (model + set), acting_seq1-4.py, anim.py, hands.py, rend.py, post.py...
  tools/                        pose solvers, contact probes, hand audit, framing search, encode script
  build/                        end poses used to chain sequences
docs/COMPATIBILITY.md         Hermes tool names → Claude Code / other agents
CHANGELOG.md                  dated summary of what changed in the suite
media/                        three films, preview GIFs, key frames, Octet's 2D references, decor contrast test of the first short
```

See [`examples/octet/README.md`](examples/octet/README.md) for how the example scripts fit together.

---

## Versions

Published versions and their notes are under [GitHub Releases](https://github.com/remi-kailli/blender-procedural-animation-skill/releases); the dated history of every change is in [CHANGELOG.md](CHANGELOG.md).

---

## License

The **code and skills** (everything under `skills/` and `examples/`, plus the documentation) are released under the MIT license. See [LICENSE](LICENSE).

The **graphic and brand assets are not covered by the MIT license**. They belong to Rémi Carbonne / [Kailli](https://kail.li/en), all rights reserved:
- the Octet character (design, name, character sheets, turnaround and reference images in `media/references/`);
- the Kailli name and logo;
- the Lolo, Capi and Tuki characters (design, names) and their episodes;
- the Noir Braise brand (fictional), its logo, titles and the commercial;
- the films, renders and frames in `media/`;
- the voice recordings.

They are shown here only to illustrate what the skills can produce. Do not reuse, redistribute or use them to train models without prior written permission.

## Contact

Built by **Rémi Carbonne** at **[Kailli](https://kail.li/en)**.
For any request (licensing of the assets, collaboration, custom animation work): **[remi@kail.li](mailto:remi@kail.li)**
