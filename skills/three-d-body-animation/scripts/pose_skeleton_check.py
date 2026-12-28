"""Compare the 2D skeleton of a reference picture with the one of the rig projected in the same camera. Standard library, no Blender.

python pose_skeleton_check.py reference.json rig2d.json [--out gaps.json] [--angle 15] [--gap 5]

reference.json:
{"size": [width, height],
 "poses": {"40": {"neck": [x, y], ...}},                    key = frame or pose name, as in rig2d.json
 "segments": [["trunk", "pelvis", "neck"], ...],            tilt of each bone
 "bends": [["near knee", "hip_n", "knee_n", "ankle_n"], ...],     side of the bend
 "gaps": [["far hand-pelvis", "wrist_f", "pelvis"], ...],         distances between body parts
 "height": 480,                                             standing height of the rig in this camera, in pixels of the reference
 "scale": {"40": 1.0}}                                      optional: size of the drawn body / size of the rig
rig2d.json: output of joint_limits_audit.py --project.

A 2D check sees neither a bone turning on itself nor depth: look at hands, feet and head in close-up, and run joint_limits_audit.py.
Without "scale", the scale is the median of the segments: set it by hand when the proportions of the drawing differ.
Exit code 2 when something is out of limits.
"""
import argparse
import json
import math
import statistics
import sys

wrap = lambda a: (a + 180) % 360 - 180


def angle(k, a, b):
    return math.degrees(math.atan2(-(k[b][1] - k[a][1]), k[b][0] - k[a][0]))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("reference")
    p.add_argument("rig")
    p.add_argument("--out")
    p.add_argument("--angle", type=float, default=15)
    p.add_argument("--gap", type=float, default=5, help="in %% of the standing height")
    a = p.parse_args()
    ref, rig = (json.load(open(x, encoding="utf-8")) for x in (a.reference, a.rig))
    k = rig["size"][0] / ref["size"][0]
    height = ref["height"] * k
    out, fails, total = {}, 0, 0
    for f, R in ref["poses"].items():
        if f not in rig["poses"]:
            raise SystemExit(f"Pose {f} missing from the projected rig")
        R, K = {n: (x * k, y * k) for n, (x, y) in R.items()}, rig["poses"][f]
        seg = {n: round(wrap(angle(K, i, j) - angle(R, i, j)), 1) for n, i, j in ref["segments"]}
        ratios = [math.dist(R[i], R[j]) / max(math.dist(K[i], K[j]), 1e-6) for _, i, j in ref["segments"]]
        s = ref.get("scale", {}).get(f) or statistics.median(ratios)
        bends = {}
        for n, i, j, l in ref.get("bends", []):
            r, g = (wrap(angle(Q, j, l) - angle(Q, i, j)) for Q in (R, K))
            state = "REVERSED" if r * g < 0 and min(abs(r), abs(g)) > 8 else "NEARLY_STRAIGHT" if min(abs(r), abs(g)) <= 15 else "ok"
            bends[n] = [round(r), round(g), state]
        gaps = {n: [round(100 * math.dist(R[i], R[j]) / s / height, 1), round(100 * math.dist(K[i], K[j]) / height, 1)] for n, i, j in ref.get("gaps", [])}
        ea, eg = {n: v for n, v in seg.items() if abs(v) > a.angle}, {n: v for n, v in gaps.items() if abs(v[1] - v[0]) > a.gap}
        inv = [n for n, v in bends.items() if v[2] == "REVERSED"]
        near = [n for n, v in bends.items() if v[2] == "NEARLY_STRAIGHT"]
        fails += len(ea) + len(eg) + len(inv)
        total += len(seg) + len(gaps) + len(bends)
        out[f] = {"scale": round(s, 3), "angles": seg, "bends": bends, "gaps": gaps}
        print(f"POSE {f} scale {s:.2f} | mean angle {statistics.mean(map(abs, seg.values())):.1f} deg, out of limits {ea}")
        if gaps:
            print(f"   mean gap {statistics.mean(abs(v[1] - v[0]) for v in gaps.values()):.1f} %, out of limits [reference, rig] {eg}")
        if inv:
            print("   REVERSED BEND", inv)
        if near:
            print("   nearly straight, side of the knee or elbow to be set from the foot or hand:", near)
    print(f"SUMMARY {'REVISE' if fails else 'PASS'} {fails} gap(s) out of {total} checks")
    if a.out:
        json.dump(out, open(a.out, "w", encoding="utf-8"), indent=1)
    sys.exit(2 if fails else 0)


main()
