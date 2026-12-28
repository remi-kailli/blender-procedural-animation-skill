# Changelog

All notable changes to the skill suite. Dates are commit or merge dates. Published versions are listed under GitHub Releases.

## 2026-12-29 — v2.2.0: faces, whole characters, motion principles, measured creatures

**Three new skills**
- `three-d-face-modeling` (v0.4.0): a stylized face as one smooth skin fitted to the sheets, with eyelids, lips and cheeks that move as skin. Nine gated steps, a stopping rule, a close-up that reveals hidden edges, and advice for making expressions act. Scripts: `face_kit.py`, `face_pass.py`, `face_render.py`, `face_sheets.py`, `sheet_profile.py`.
- `three-d-character-modeling` (v0.5.0): order of work from casting to an approved group, one head approved first, split between agents, passage from form to rig. Script `body_kit.py` and a starting body.
- `three-d-motion-principles` (v0.1.0): 35 sheets, one per motion problem (weight, lifting, impacts, stopping, passages, stiffness, soft parts, face...). State one doubt, open one sheet, test that rule in a 3 s before/after. Script `shake_order.py`.

**Modeling and rigging**
- `three-d-modeling` (v0.6.0): new `measured-cage.md` for creatures, hands and heads (views checked against each other, simple cage laid on a described shape, expressions tested before color and rig), with `sheet_measure.py` and `cage_kit.py`. New `stage_gate.py` with three plans: stages that refuse to start, approvals tied to the exact files shown, skipped stages always visible. New `furred-animals.md`. Reference sheets: casting in one image, straight views and part map.
- `three-d-rigging` (v0.5.0): correctives computed from volumes drawn per pose, opening a mouth sculpted closed, secondary motion on a one-piece sculpt, quadruped rig, stretch and thickness measured over the whole action.

**Animation**
- `three-d-body-animation` (v0.4.0): golden poses measured by skeleton against their reference (`pose_skeleton_check.py`, `joint_limits_audit.py`). New references on line of action, breakdowns, timing and spacing, weight and gravity, pose matching, pose repair and strong creature actions. New scripts `motion_path.py`, `ballistic_body.py`, `roll_sheet.py`.
- `three-d-hands-contacts` (v0.5.0): `clearance_check.py` finds objects that pass through each other, frame by frame; fists solved by optimization; walking on the hands or front limbs.

**Image, directing, finishing**
- `three-d-lookdev` (v0.4.0): hand-drawn looks (wash, pastel, ink, hatching), one-piece sculpts without textures, fur, glowing materials, particles seen by a moving camera, matching a set to a reference.
- `three-d-mise-en-scene` (v0.4.0): films built on supplied music, choreography ported from another engine, readable impacts under a shaken camera.
- `three-d-finishing` (v0.5.0): correcting a finished render from cut to cut, first frame of social versions, two-pass encoding for a size limit.
- `three-d-quality-review` and `three-d-staging` (v0.5.0): golden poses judged on the visual reference only; effects used to guide the eye; vertical formats.

**Pilot (`procedural-blender-animation`, v2.2.0)**
- Sequence and design boards approved before the first 3D shape. Each role gets a ceiling of passes, not a quota.
- `gpu_lock.py` serves requests in order of arrival and reports time waited and held per role. New `frame_cache.py` redoes only the frames that changed. `render_frames.py` denoises on the GPU.
- Starting base for explosions and large flames, ink-style impact frames.
- One agent per sequence, auditing the time of a production, unattended production.
- Project-agnostic pass: personal preferences removed, passages tied to one film rewritten by property.

## 2026-12-24 — v2.1.0: limbs that keep their shape, held ropes, checks during the render

Lessons from a 30 s character film, plus a principle suggested by a professional animator (a body unfolds: parts start and stop at different moments).

**Character animation**
- `three-d-body-animation` (v0.3.0): new section on limbs (constant length, pose to pose with joint rotations, lag by offset keys, no automatic spring, fast gestures that snap, tip readable in the shot camera, technique proven on 2 to 3 s first). Unfolding is planned in the blocking and checked on starts and stops. Played stillness includes the face. Pose match at every cut.
- New script `limb_probe.py`: segment length, elbow, holds, key density and tip speed on screen, on the evaluated rig, in IK or FK. It fails on a stretched segment or on a bone that never moves.
- `three-d-hands-contacts`: held flexible links (rope, cable, ribbon): the hand leads, the link follows.
- `three-d-rigging`: stretch at zero by default, secondary motion delivered off, list of the controls that really act in each mode.

**Production**
- Pilot (v2.1.0): remake of an existing film, free hand from the client, animation technique proven before the shots that depend on it, dependencies declared per shot.
- `film_timeline.py`: `shutter_frames` changes the shutter on a few frames.
- `agent-contract.md`: assemble and render in one pass, caches named by content, each shot checked as soon as it is rendered, whole shots redone, planned then published values, one subject shared by two agents.
- `delegation-and-reporting.md`: defect the client saw first, outside critic asked for a yes or no and at most five ranked fixes.
- `three-d-quality-review`: consecutive frames for characters, defects that return at every cycle, technique judged apart from the choice of gesture.
- `three-d-finishing`: local fixes in the edit without a new render, sound effects timed on the final animation and checked on a small speaker, texts that never cover the acting hand.
- `three-d-staging`, `acting-and-shots.md`: brand films, beats carried by light, accents placed around words.

**README**
- The new 30 s **Octet** film replaces the first 15 s short. The code of the short stays in `examples/octet` as a worked example.

## 2026-12-24 — v2.0.1: README, third showcase

- The **Colibri** short (12 s, silent, made with Claude Opus 5.6) joins the README below Noir Braise: preview GIF, video, key frames, how it was made and production figures. No change to the skills.

## 2026-12-23 — v2.0.0: prove early, one owner per component, production scripts

**Pilot (`procedural-blender-animation`, v2.0.0)**
- Rewritten around three ideas: prove the hardest moment at final quality first, give each component one owner from shape to motion, use every tool from the first hour. Six gates replace the previous phases.
- Method chosen per component: classic modelling for what dimensions can describe, GPU simulation (CUDA) for organic matter and shapes born from flow, contact or growth.
- `validate_suite.py`: names of past projects are given with `--forbid` instead of being stored in the script.
- Project-agnostic pass after two independent audits: passages that still described one film were rewritten by property, and contradictory rules were settled (falls, organic matter, subsurface, stylised locomotion, reveal length).
- `blind_pack.py` keeps the aspect ratio of the source videos.
- Regular progress captures of the assembled scene from fixed cameras, which also produce a time-lapse.
- New references: `physics-simulation.md`, `delegation-and-reporting.md`, `field-lessons.md`, `suite-maintenance.md`.
- New scripts: `preflight.py`, `film_timeline.py`, `assemble_shot.py`, `render_frames.py`, `gpu_lock.py`, `encode_film.py`. They refuse missing modules, outdated scenes and mixed frames, and always release the GPU lock. `rig_lint.py` joins `three-d-rigging`.

**Craft skills**
- Lessons from recent productions merged into modeling, lookdev, directing, staging, finishing and quality review, worded by material property rather than by subject.
- `three-d-quality-review`: artistic review by an agent in the role of the subject expert and target audience.

**README**
- The **Noir Braise** commercial (fictional brand, 10 s) replaces Maison Braise. The model behind each film is stated: Claude Opus 5.5 for Octet, Claude Opus 5.6 for Noir Braise.
- Workflow section and diagram updated to the six gates.

## 2026-12-09 — README: second showcase and current workflow

- README presents the suite for both character shorts and photoreal product films, with the **Maison Braise** commercial (fictional brand, 17.5 s, English voice-over): preview GIF, video, key frames, production figures and the lessons it taught.
- New section **The agent workflow** (phases 0–6 and approvals); the Octet pipeline is now its character example. Skill table, limitations (characters / photoreal products / both), tool list (directing scripts, leak detection), test count, install prompt, layout, versions and licence updated.

## 2026-12-09 — Lessons from a photoreal product film (look, settling, finishing)

- `three-d-lookdev`: plastic/wax diagnosis order on a fixed crop beside the reference; nearly equal subsurface radii (per-channel radii shift thin parts toward wax); never set a colour from reference-photo pixels; wet look from one sharp highlight, not a coat; re-check close-up materials in every shot; thin organic sheets as several separate pieces with ribs, veins and overhanging edges.
- `fx-and-simulation.md` (settling): dense contact check on every vertex after placement; when more clearance does not change the penetration, the fix misses the fault (short search range, wrong shell of a solidified sheet); order drape, place, check, press.
- `techniques.md`: force the GPU explicitly in background renders (silent CPU fallback) and use persistent data for still benches; `collection_objects` has no name lookup, use an inclusion receiver collection for light linking.
- `agent-contract.md`: merge parallel roles with a three-way merge against the common base, then rebuild and re-check.
- `three-d-mise-en-scene`: staging scripts that duplicate lights must keep lookdev light linking; check one final-quality frame per shot.
- `three-d-finishing`: per-frame photographic layer (lens, halation, vignetting, shadow-weighted grain) and grade options (print-film emulation, moderate local contrast, reference colour transfer at half strength with statistics computed once); grain weighs on web encodes.
- `three-d-quality-review`: final-quality control frame per shot before a long render; identical before/after crops mean the fix targets the wrong cause.

## 2026-12-09 — Explicit agent workflow and the directing skill

- **New skill `three-d-mise-en-scene` (directing):** one directing pass designs framing, cuts, speed ramps and retiming for the whole film, each with a named effect and a falsifiable prediction, then delivers an animatic, a re-applicable staging script and a shared timeline for titles. Mandatory for animated shots. Auditing an existing cut, variants and blind tests are optional, on client request. Scripts: `edl_check.py` (EDL rules, render map, `--export-timeline`), `measure_video.py`, `blind_pack.py` (optional); templates for events, EDL, staging script, director report and handoff.
- **Pilot: agent workflow** (`references/agent-contract.md` § Agent workflow): intake → frozen form → parallel production (lookdev, physics settle, directing, titles) → animation → integration → independent review → finishing, with client approvals per phase; shape changes go back to the form phase and re-run physics. Role table extended with directing and resting-contact settling.
- `three-d-staging` links to the directing skill (staging = intent, beats, storyboard; directing = measured framing, cuts and speed).
- Tests: 101 (5 new for `edl_check.py`); `validate_suite.py` covers 10 skills.

## 2026-12-08 — Lessons from a photoreal product commercial

Generic lessons learned while producing a photoreal product commercial (exploded assembly, speed ramps, packshot with 2D titles) with several agents working in parallel.

**Pilot (`procedural-blender-animation`, v1.5.0)**
- New **intake: five essential questions** asked in one form before building, each with a default: goal/format/length; complete visual references (generated and approved as the look lock when missing); available image-generation model; realism level; validation points (short excerpt vs. full preview). Everything else is a reversible default recorded in the brief, and the planned pipeline is announced before launch.
- `fx-and-simulation.md`: new section **Settling stacked or resting objects**: settle simulation instead of offsets, why a full simulation of a detailed stack diverges, a recipe that converges (ray-cast top piece, small locked rigid drops, stiff proxy cloth), per-piece fallback, freezing the equilibrium, timeboxing, two-way contact checks (interpenetration and gap), `BVHTree.overlap` caveat.
- `techniques.md`: frozen part interface for assemblies, re-applicable staging script, absolute paths in background scripts, non-interpenetrating animated layers, node API drift (Mix / Map Range sockets by name, view-transform enums in background mode, `use_nodes` deprecation).
- `agent-contract.md`: preparing a parallel dispatch, resuming the same agent to iterate, monitoring long computations of running agents, shared-GPU discipline, final render only after an approved animated preview.

**Craft skills**
- `three-d-modeling`: break geometric perfection, single-mesh drapes, ray-cast draping with clearance, Subdivision Surface cost on high-valence poles.
- `three-d-lookdev`: photographic textures without baked light (prompting, de-lighting, derived maps), droplets on glossy surfaces, comparing view transforms on saturated subjects, rim lights linked to the subject, versioned lookdev steps, boiling volumes.
- `three-d-staging`: continuous pull-back instead of a cut to reveal the whole subject; workbench section **Product commercial grammar** (structure, speed ramps, motion-control camera profiles, ramp integration across cuts, log-height pull-back, macro focus, light sweep in the dark).
- `three-d-finishing`: titles over a 3D packshot (reserved zone measured on the render, shared timeline file, darkening the title zone without touching set materials, fictional-brand defaults).
- `three-d-quality-review`: agents overrate their own look work (per-element verdicts), contact sheets prove composition, not rhythm.

## 2026-12-07 — Generic lessons ported from the installed suite

Project-agnostic content that existed only in an installed (French) copy, translated and merged without duplicating #1 / #2.
- Pilot: imported characters (intake audit, licence, shared skeleton, rigs with unknown local axes), FX showcase recipes (`fx-showcase.md`), walk/run/jump chain, look-change workflow, Blender inspection and pass pitfalls, cloth-in-wind tuning.
- `three-d-body-animation`: `mocap-locomotion.md` and nine gait / retarget / probe scripts with generic CLI arguments.
- `three-d-rigging`: control-rig recipes, `humanoid_control_rig` and `qualify_control_rig`.
- Finishing, lookdev, quality-review, hands-contacts: missing pitfalls and steps.

## 2026-12-07 — Cinematic quality gates and audits (#2)

- **Visual quality contract** (`visual-quality-contract.md`, templates and a passing example): observable criteria, fidelity tier, asset provenance, budgets, gates in order (baseline still → integration still → motion / effect micro-clip → final).
- New guides: `fx-and-simulation.md` (when to simulate, credibility per effect class, caches, proof ladder, tested recipes), `mechanical-motion.md`, `three-d-modeling/references/environments-and-props.md`, `three-d-quality-review/templates/artistic-review.md`.
- New tools in `procedural-blender-animation/scripts/`: `quality_contract.py`, `approval_manifest.py`, `vehicle_motion_audit.py`, `blender_scene_audit.py`, `blender_recipe_check.py`; `validate_suite.py` extended (leak detection of project names and personal paths).
- Test suite (standard library, optional Blender micro-fixtures): 96 tests.

## 2026-12-07 — Lessons from a physics-driven film (#1)

- `techniques.md`: mechanical and physics-driven motion (simulate then place the set, time-shifted copies, dwell vs. period, junction speed spikes, apparent-gravity banking, loop time guards, probes on built geometry), film-time → sim-time edit map with sub-frame keys, Blender API drift, sync and loudness checks for synthesised sound.
- Staging: follow-camera and empty-frame pitfalls, thin objects seen edge-on.
- Lookdev: set extents per camera, light hot spots after a set-scale change.
- Finishing: verifying a delivery without the usual probing tools.
- Quality review: probe motion-blur sub-samples, combine probes and contact sheets, group failures before fixing.
