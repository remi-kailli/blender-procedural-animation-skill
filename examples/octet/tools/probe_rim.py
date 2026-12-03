import bpy, numpy as np
# how the R hand sits on the mug rim: verts above the rim ring (r 0.151..0.17), their gap to the rim top (z 0.42)
sc = bpy.context.scene; C = np.array([-0.62, 0.38]); TOP = 0.42
V = {n: np.array([v.co[:] for v in bpy.data.objects[n].data.vertices]) for n in ('Hand_R', 'Cuff_R', 'Forearm_R')}
for f in (58, 62, 70, 80, 97, 110):
    sc.frame_set(f); out = []
    for n, v in V.items():
        M = np.array(bpy.data.objects[n].matrix_world); w = v @ M[:3, :3].T + M[:3, 3]
        r = np.hypot(w[:, 0] - C[0], w[:, 1] - C[1])
        ring = (r > 0.146) & (r < 0.175)
        inside_wall = (r < 0.17 + 0.002) & (r > 0.151 - 0.002) & (w[:, 2] < TOP - 0.001)   # in the wall itself
        below_out = (r < 0.17) & (w[:, 2] < TOP)                                               # anything under the rim height inside the cup
        out.append(f"{n}: ring {ring.sum()} gap {((w[ring, 2].min() - TOP) * 1000 if ring.any() else float('nan')):.1f}mm "
                   f"rmin {r.min():.3f} zmin {w[:, 2].min():.3f} wallhits {inside_wall.sum()} under {below_out.sum()}")
    print('RIM', f, ' | '.join(out))
