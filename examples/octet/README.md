# Octet: worked example

This is the production code of the **first Octet short** (15 s, December 2026), kept as a **worked example** of the skill's methods. The main README now shows a newer film, whose code is not published. One method here has since been dropped: stretching arms and driving them with automatic springs (see `three-d-body-animation`, § 3b). It is tuned to this character, set and Blender 5.3, and it is published without the voice recordings, renders and `.blend` files. Read it to see how each technique is implemented, not to run it as-is.

## Build and render

```bash
# build sequence N into build/shot_sN.blend (sequence 1 → build/shot.blend)
KAILLI_SEQ=2 blender -b --factory-startup -P src/robot.py
# preview / final render: blender -b build/shot_s2.blend -P src/rend.py -- <outdir>/f <spp> <percent> <frames> <format>
blender -b build/shot_s2.blend -P src/rend.py -- renders/final_s2/f 64 100 1-90 png png16
python src/post.py ...            # grade the frames
bash tools/encode_final.sh        # montage: in/out points + voice offsets, master + web encodes
```

`KAILLI_DECOR=OLD` switches back to the original cream set (the A/B test is in `media/decor_contrast_test.jpg`).

## Files

| File | What it shows |
|---|---|
| `src/robot.py` | Procedural character (primitives, blends, remesh, vinyl/clay materials, LED screen face), set, lights, decor switch. Imports the acting of the current sequence. |
| `src/set_dressing.py` | Desk props: monitor with typed code and banners, lamp, plant, pencils, branded mug. |
| `src/anim.py` | `Clip` (eased keys, damped springs, drift), `bake()` NumPy → F-curves, rotation helpers. |
| `src/acting_seq1-4.py` | One file per sequence. The docstring at the top is the **beat sheet** (frames ↔ words ↔ acting ↔ camera). The code holds golden poses as quaternions, springs for overlap, cameras per shot, lip sync. |
| `src/hands.py` | The definitive hand solution: one local convention, a shape library (open / point / fist / relaxed), `aim_wrist()` from world-words directions, `aim_track()` with rotation-rate limiting, and the `fingers_visible()` and `contact()` checks. |
| `src/rend.py`, `src/post.py`, `src/sheet.py` | Render driver, grade, contact sheets. |
| `tools/solve_s2.py`, `solve_s3.py`, `solve_s4.py` | Pose solvers: search arm angles that reach a target (mug rim, logo, hip) while keeping clearance from the head and body. |
| `tools/probe_rim.py`, `probe_pair.py` | Contact and penetration probes (BVH distances per frame). |
| `tools/hand_audit.py`, `hand_px.py`, `handsheet.py` | Hand audit: wrist rotation per frame, palm, finger and thumb world directions, finger visibility, crops. |
| `tools/frame_c.py` | Framing search: camera distance and target that keep the whole character and the monitor text in frame. |
| `tools/decor_test.py` | Renders the same frame under alternative decor and light setups for A/B. |
| `tools/dump_end.py`, `build/seq*_end.json` | Dump the last pose of a sequence so the next one starts exactly there. |
| `tools/encode_final.sh` | Final montage: in/out points, `adelay` voice placement, master CRF 15 + web version. |

---
The Octet character, the Kailli brand and all media are © Rémi Carbonne / [Kailli](https://kail.li/en), all rights reserved; only the code is MIT. Contact: [remi@kail.li](mailto:remi@kail.li)
