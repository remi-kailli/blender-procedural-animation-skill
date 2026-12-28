"""Joint audit on EVERY frame, and export of the joints projected in the camera of the shot.

blender -b scene.blend --python joint_limits_audit.py -- --armature NAME [--map map.json] [--frames 1-250]
        [--out audit.json] [--project 12,40,85 --points points.json --skeleton rig2d.json]

Twist: rotation of the child bone on itself relative to its parent (swing/twist, zero at rest).
Limits are starting alerts for a humanoid: adapt them to the species and the character, then write them in the project.
Exit code 2 when a limit is exceeded (start Blender with --python-exit-code 1 to tell it from an error).

map.json: {"twist": [{"name","parent","child","axis","max"}], "bend": [{"name","upper","lower","min","max","rate"}]}
  axis = bone whose rest direction is the twist axis (shin for shin/foot, forearm for elbow).
points.json: {"point name": ["bone", "head"|"tail"|[x,y,z at rest in the armature]]}
"""
import argparse
import json
import math
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def default_map(names):
    twist = [("pelvis/chest", "pelvis", "spine_03", "spine_03", 55), ("chest/head", "spine_03", "head", "head", 75)]
    bend = []
    for s in "lr":
        twist += [(f"hip {s}", "pelvis", f"thigh_{s}", f"thigh_{s}", 45),
                  (f"shin/foot {s}", f"calf_{s}", f"foot_{s}", f"calf_{s}", 25),
                  (f"elbow {s}", f"upperarm_{s}", f"lowerarm_{s}", f"lowerarm_{s}", 95),
                  (f"wrist {s}", f"lowerarm_{s}", f"hand_{s}", f"hand_{s}", 45)]
        bend += [(f"knee {s}", f"thigh_{s}", f"calf_{s}", 0, 150, 30), (f"elbow {s}", f"upperarm_{s}", f"lowerarm_{s}", 0, 150, 35)]
    return {"twist": [dict(zip(("name", "parent", "child", "axis", "max"), t)) for t in twist],
            "bend": [dict(zip(("name", "upper", "lower", "min", "max", "rate"), b)) for b in bend]}


def ranges(frames):
    out = []
    for f in frames:
        if out and f - out[-1][1] <= 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--armature", required=True)
    p.add_argument("--map")
    p.add_argument("--frames")
    p.add_argument("--out")
    p.add_argument("--project")
    p.add_argument("--points")
    p.add_argument("--skeleton")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    sc = bpy.context.scene
    arm = bpy.data.objects[a.armature]
    pose, rest = arm.pose.bones, arm.data.bones
    cfg = json.load(open(a.map, encoding="utf-8")) if a.map else default_map(rest.keys())
    need = {t[k] for t in cfg.get("twist", []) for k in ("parent", "child", "axis")} | {b[k] for b in cfg.get("bend", []) for k in ("upper", "lower")}
    missing = sorted(n for n in need if n not in rest)
    if missing:
        raise SystemExit(f"Missing bones, give --map: {missing}")

    if a.project:                                             # joints in pixels, origin top left
        pts = json.load(open(a.points, encoding="utf-8"))
        w, h = sc.render.resolution_x, sc.render.resolution_y
        res = {"size": [w, h], "poses": {}}
        for f in (int(x) for x in a.project.split(",")):
            sc.frame_set(f)
            row = {}
            for name, (bone, where) in pts.items():
                b = pose[bone]
                v = b.head if where == "head" else b.tail if where == "tail" else b.matrix @ rest[bone].matrix_local.inverted() @ Vector(where)
                c = world_to_camera_view(sc, sc.camera, arm.matrix_world @ v)
                row[name] = [c.x * w, (1 - c.y) * h]
            res["poses"][str(f)] = row
        json.dump(res, open(a.skeleton, "w", encoding="utf-8"), indent=1)
        print("SKELETON", a.skeleton)

    lo, hi = (int(x) for x in a.frames.split("-")) if a.frames else (sc.frame_start, sc.frame_end)
    hidden = [(o, m, m.show_viewport) for o in sc.objects for m in o.modifiers]      # the skin is not measured here
    for _, m, _ in hidden:
        m.show_viewport = False
    series = {}
    for f in range(lo, hi + 1):
        sc.frame_set(f)
        delta = {n: (pose[n].matrix @ rest[n].matrix_local.inverted()).to_quaternion() for n in need}
        for t in cfg.get("twist", []):
            q = delta[t["parent"]].inverted() @ delta[t["child"]]
            ax = (rest[t["axis"]].tail_local - rest[t["axis"]].head_local).normalized()
            v = math.degrees(2 * math.atan2(Vector((q.x, q.y, q.z)).dot(ax), q.w))
            series.setdefault(("twist", t["name"]), []).append((v + 180) % 360 - 180)
        for b in cfg.get("bend", []):
            u, l = pose[b["upper"]], pose[b["lower"]]
            series.setdefault(("bend", b["name"]), []).append(math.degrees((u.tail - u.head).angle(l.tail - l.head)))
    for _, m, v in hidden:
        m.show_viewport = v

    lim = {("twist", t["name"]): (-t["max"], t["max"], t.get("rate", 25)) for t in cfg.get("twist", [])}
    lim.update({("bend", b["name"]): (b["min"], b["max"], b.get("rate", 30)) for b in cfg.get("bend", [])})
    report, bad = [], 0
    for k, v in series.items():
        mn, mx, rate = lim[k]
        over = [lo + i for i, x in enumerate(v) if not mn - .5 <= x <= mx + .5]
        d = [abs((y - x + 180) % 360 - 180) for x, y in zip(v, v[1:])] or [0]
        fast = [lo + i + 1 for i, x in enumerate(d) if x > rate]
        worst = max(range(len(v)), key=lambda i: max(mn - v[i], v[i] - mx))
        bad += len(over)
        report.append({"type": k[0], "name": k[1], "worst": round(v[worst], 1), "frame": lo + worst, "limits": [mn, mx], "over": ranges(over),
                       "max_step": round(max(d), 1), "step_frame": lo + d.index(max(d)) + 1, "fast": ranges(fast)})
        r = report[-1]
        print(f"JOINT {'REVISE' if over else 'PASS  '} {k[0]:8} {k[1]:14} worst {r['worst']:7} frame {r['frame']:5} limits [{mn}, {mx}] over {r['over']}"
              f" | max step {r['max_step']} frame {r['step_frame']}{' LOOK AT ' + str(r['fast']) if fast else ''}")
    print(f"SUMMARY {'REVISE' if bad else 'PASS'} frames over a limit (total): {bad}")
    if a.out:
        json.dump({"frames": [lo, hi], "over_total": bad, "joints": report}, open(a.out, "w", encoding="utf-8"), indent=1)
    if bad:
        sys.exit(2)


main()
