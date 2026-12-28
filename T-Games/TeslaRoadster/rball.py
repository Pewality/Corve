# rball.py - BALL mode drawing for ROADSTER AIR: arena, grid and ball (keep it next to the game file, with rbphys.py)
import math
import rgfx as G
from rbphys import B, FR, W, stick, XW, ZW, H, CH, GW, GH, GD, BR, init, step
CP = None
sqrt = math.sqrt; sin = math.sin; cos = math.cos; floor = math.floor

RH = 8.0
FL = ((-XW + CH, -ZW), (XW - CH, -ZW), (XW, -ZW + CH), (XW, ZW - CH), (XW - CH, ZW), (-XW + CH, ZW), (-XW, ZW - CH), (-XW, -ZW + CH))
V = [(p[0], 0.0, p[1]) for p in FL]
for s in (-1.0, 1.0): V += [(-GW, 0.0, s * ZW), (-GW, GH, s * ZW), (GW, GH, s * ZW), (GW, 0.0, s * ZW)]
V += [(-XW, 0.0, 0.0), (XW, 0.0, 0.0)]
V += [(p[0], RH, p[1]) for p in FL]
for s in (-1.0, 1.0): V += [(-GW, 0.0, s * (ZW + GD)), (-GW, GH, s * (ZW + GD)), (GW, GH, s * (ZW + GD)), (GW, 0.0, s * (ZW + GD))]
for x in (-XW, XW):
    for z in (-21.0, 0.0, 21.0): V += [(x, 0.0, z), (x, RH, z)]
V += [(p[0], H, p[1]) for p in FL]
V = tuple(V)
E = [(i, (i + 1) % 8) for i in range(8)]
for g in (8, 12): E += [(g, g + 1), (g + 1, g + 2), (g + 2, g + 3)]
E += [(16, 17)]
E += [(18 + i, 18 + (i + 1) % 8) for i in range(8)]
E += [(i, 18 + i) for i in range(8)]
for g, k in ((8, 26), (12, 30)):
    E += [(k + 1, k + 2), (k + 2, k + 3), (k, k + 1), (g + 1, k + 1), (g + 2, k + 2)]
E += [(34 + 2 * i, 35 + 2 * i) for i in range(6)]
E += [(46 + i, 46 + (i + 1) % 8) for i in range(8)]
NE = (55, 41, 23, 15)
NV = (54, 34, 26, 18)
ET = tuple(tuple(E[:n]) for n in NE)


def arena():
    o0, o1, o2 = G.cam(0.0, 0.0, 0.0)
    r0 = G.crx; r1 = G.cux; r2 = G.cfx; s0 = G.cry; s1 = G.cuy; s2 = G.cfy; t0 = G.crz; t1 = G.cuz; t2 = G.cfz
    lo = G.LD
    C = [(o0 + x * r0 + y * s0 + z * t0, o1 + x * r1 + y * s1 + z * t1, o2 + x * r2 + y * s2 + z * t2) for x, y, z in V[:NV[lo]]]
    clip = G.clip
    for i, j in ET[lo]:
        p = C[i]; q = C[j]
        if p[2] > 0.5 or q[2] > 0.5: clip(p[0], p[1], p[2], q[0], q[1], q[2])


def grid(cx, cz):
    lo = G.LD
    if lo > 2: return
    W = (2, 1, 1)[lo]
    clip = G.clip
    i0 = int(floor(cx / 8.0)) - W + 1; j0 = int(floor(cz / 8.0)) - W + 1
    o0, o1, o2 = G.cam(0.0, 0.0, 0.0)
    r0 = G.crx * 8.0; r1 = G.cux * 8.0; r2 = G.cfx * 8.0; t0 = G.crz * 8.0; t1 = G.cuz * 8.0; t2 = G.cfz * 8.0
    L = 20.0
    for q in range(2 * W):
        i = i0 + q; X = i * 8.0
        if -XW < X < XW:
            m = ZW - (X if X > 0 else -X) + XW - CH
            m = ZW if m > ZW else m
            za = cz - L; zb = cz + L
            if za < -m: za = -m
            if zb > m: zb = m
            if za < zb:
                za /= 8.0; zb /= 8.0
                clip(o0 + i * r0 + za * t0, o1 + i * r1 + za * t1, o2 + i * r2 + za * t2, o0 + i * r0 + zb * t0, o1 + i * r1 + zb * t1, o2 + i * r2 + zb * t2)
        j = j0 + q; Z = j * 8.0
        if -ZW < Z < ZW:
            m = XW - (Z if Z > 0 else -Z) + ZW - CH
            m = XW if m > XW else m
            xa = cx - L; xb = cx + L
            if xa < -m: xa = -m
            if xb > m: xb = m
            if xa < xb:
                xa /= 8.0; xb /= 8.0
                clip(o0 + xa * r0 + j * t0, o1 + xa * r1 + j * t1, o2 + xa * r2 + j * t2, o0 + xb * r0 + j * t0, o1 + xb * r1 + j * t1, o2 + xb * r2 + j * t2)


def wgrid(px, py, pz):
    lo = G.LD
    nx = W[1]; nz = W[2]
    hx = -nz; hz = nx
    S = 6.0 if lo < 1 else 8.0
    e = S * 1.5 if lo < 1 else S
    a = hx * px + hz * pz
    o0, o1, o2 = G.cam(px - nx * 1.2, py, pz - nz * 1.2)
    h0 = hx * G.crx + hz * G.crz; h1 = hx * G.cux + hz * G.cuz; h2 = hx * G.cfx + hz * G.cfz
    v0 = G.cry; v1 = G.cuy; v2 = G.cfy
    clip = G.clip
    b0 = (py - e if py > e else 0.0) - py; b1 = (py + e if py + e < H else H) - py
    for i in range(int(floor((a - e) / S)) + 1, int(floor((a + e) / S)) + 1):
        d = i * S - a
        clip(o0 + d * h0 + b0 * v0, o1 + d * h1 + b0 * v1, o2 + d * h2 + b0 * v2, o0 + d * h0 + b1 * v0, o1 + d * h1 + b1 * v1, o2 + d * h2 + b1 * v2)
    for j in range(int(floor((py - e) / S)) + 1, int(floor((py + e) / S)) + 1):
        if j < 0 or j * S > H: continue
        d = j * S - py
        clip(o0 - e * h0 + d * v0, o1 - e * h1 + d * v1, o2 - e * h2 + d * v2, o0 + e * h0 + d * v0, o1 + e * h1 + d * v1, o2 + e * h2 + d * v2)


def circ(cx, cy, r):
    x = r; y = 0; e = 1 - r
    dp = G.dp
    while x >= y:
        for a, b in ((cx + x, cy + y), (cx - x, cy + y), (cx + x, cy - y), (cx - x, cy - y), (cx + y, cy + x), (cx - y, cy + x), (cx + y, cy - x), (cx - y, cy - x)):
            if 0 <= a < 72 and 0 <= b < 40: dp(a, b, 1)
        y += 1
        if e < 0: e += 2 * y + 1
        else: x -= 1; e += 2 * (y - x) + 1


def ball():
    lo = G.LD
    x = B[0]; z = B[2]
    xc, yc, zc = G.cam(x, B[1], z)
    if 0.5 < zc < 1.2: return
    k = G.FX / zc if zc > 1.2 else 0.0
    r = BR * k
    xs = G.CX + G.ox + xc * k; ys = G.CY + G.oy - yc * k
    if k == 0.0 or not (-r - 1 < xs < 73 + r and -r - 1 < ys < 41 + r):
        m = sqrt(xc * xc + yc * yc) + 0.001
        s = 1.0 if zc > 0.5 else -1.0
        xe = int(G.CX + s * xc / m * 30.0); ye = int(G.CY - s * yc / m * 15.0)
        G.dl(xe - 2, ye, xe + 2, ye, 1); G.dl(xe, ye - 2, xe, ye + 2, 1)
        return
    if r > 40.0: return
    ri = int(r + 0.5) if r > 2.0 else 2; xi = int(xs + 0.5); yi = int(ys + 0.5)
    for q in range(-ri, ri + 1):
        w = int(sqrt(ri * ri - q * q)); y = yi + q
        if 0 <= y < 40 and xi + w >= 0 and xi - w <= 71: G.dl(xi - w if xi > w else 0, y, xi + w if xi + w < 71 else 71, y, 0)
    circ(xi, yi, ri)
    if r >= 3.0:
        crx = G.crx; cry = G.cry; crz = G.crz; cux = G.cux; cuy = G.cuy; cuz = G.cuz; cfx = G.cfx; cfy = G.cfy; cfz = G.cfz
        for q in range(1 if lo > 2 else 3):
            a = FR[q * 3]; b = FR[q * 3 + 1]; c = FR[q * 3 + 2]
            v0 = (a * crx + b * cry + c * crz) * ri; v1 = (a * cux + b * cuy + c * cuz) * ri; v2 = a * cfx + b * cfy + c * cfz
            for s in (1, -1):
                if s * v2 < 0.15:
                    mx = xi + int(s * v0); my = yi - int(s * v1)
                    if 1 <= mx < 71 and 1 <= my < 39:
                        if ri >= 6: G.dl(mx - 1, my, mx + 1, my, 1); G.dl(mx, my - 1, mx, my + 1, 1)
                        else: G.dp(mx, my, 1)
    if lo < 3:
        xa, ya, za = G.cam(x - BR, 0.02, z); xb, yb, zb = G.cam(x + BR, 0.02, z)
        G.clip(xa, ya, za, xb, yb, zb)
        if B[1] > BR + 1.5:
            xa, ya, za = G.cam(x, 0.02, z); xb, yb, zb = G.cam(x, B[1] - BR, z)
            G.clip(xa, ya, za, xb, yb, zb)
