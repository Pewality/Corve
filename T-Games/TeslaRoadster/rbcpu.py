# rbcpu.py - the CPU opponent for BALL mode (loaded only when you pick VS CPU; keep it next to the game file)
import math
import rgfx as G
from rbphys import B, XW, ZW, KC, hit
sqrt = math.sqrt; atan2 = math.atan2; sin = math.sin; cos = math.cos

SP = 17.0
C = [0.0, 30.0, 0.0, -1.0, 0.0, 0.0, 0.0, 0.0, 30.0, 8.0]


def reset():
    C[0] = 0.0; C[1] = 30.0; C[2] = 0.0; C[3] = -1.0; C[4] = 0.0; C[5] = 0.0; C[6] = 0.0; C[7] = 0.0; C[8] = 30.0; C[9] = 8.0


def plan(dt):
    x = C[0]; z = C[1]; hx = C[2]; hz = C[3]; s = C[4]
    bx = B[0]; bz = B[2]; bvx = B[3]; bvz = B[5]
    dx = bx - x; dz = bz - z
    t = sqrt(dx * dx + dz * dz) / 18.0
    if t > 1.0: t = 1.0
    qx = bx + bvx * t * 0.8; qz = bz + bvz * t * 0.8
    lim = XW - 5.0
    if qx > lim: qx = lim
    elif qx < -lim: qx = -lim
    lim = ZW - 5.0
    if qz > lim: qz = lim
    elif qz < -lim: qz = -lim
    gx = -qx; gz = -ZW - 2.0 - qz
    m = sqrt(gx * gx + gz * gz) + 0.01
    gx /= m; gz /= m
    ex = qx - x; ez = qz - z
    dc = sqrt(ex * ex + ez * ez)
    along = ex * gx + ez * gz
    side = ex * gz - ez * gx
    vt = SP
    if B[9] > 0.0:
        tx = 0.0; tz = 30.0; vt = 8.0
    elif bvz > 3.0 and bz > 10.0 and z < bz:
        tx = qx if -7.0 < qx < 7.0 else (7.0 if qx > 0 else -7.0); tz = ZW - 6.0; vt = SP + 5.0
    elif along > 1.0 and (side if side > 0 else -side) < 2.5 + 0.55 * along:
        tx = qx; tz = qz
        if dc > 22.0: vt = SP + 6.0
    else:
        tx = qx - gx * 6.0; tz = qz - gz * 6.0
        if along < 4.0:
            sg = -1.0 if side > 0 else 1.0
            tx += gz * sg * 6.0; tz -= gx * sg * 6.0
    if tx > XW - 3.0: tx = XW - 3.0
    elif tx < 3.0 - XW: tx = 3.0 - XW
    if tz > ZW - 4.0: tz = ZW - 4.0
    elif tz < 4.0 - ZW: tz = 4.0 - ZW
    ex = tx - x; ez = tz - z
    dd = sqrt(ex * ex + ez * ez) + 0.01
    ang = atan2(hx * ez - hz * ex, hx * ex + hz * ez)
    if C[6] > 0.0:
        C[6] -= dt; vt = -9.0; ang = 1.2
    else:
        a = ang if ang > 0 else -ang
        if a > 1.0 and dd < 14.0: vt = 7.0
        elif dd < 8.0 and vt > 11.0: vt = 11.0
        if -2.0 < s < 2.0 and dd > 5.0:
            C[5] += dt
            if C[5] > 0.9: C[6] = 0.7; C[5] = 0.0
        else: C[5] = 0.0
    C[7] = tx; C[8] = tz; C[9] = vt


def think(dt, px, py, pz, fr):
    if fr & 1: plan(dt * 2.0)
    x = C[0]; z = C[1]; hx = C[2]; hz = C[3]; s = C[4]
    ex = C[7] - x; ez = C[8] - z
    ang = atan2(hx * ez - hz * ex, hx * ex + hz * ez)
    vt = C[9]
    if C[6] > 0.0: ang = 1.2
    k = 3.0 * dt
    s += (vt - s) * (k if k < 1.0 else 1.0)
    w = ang * 5.0
    if w > 2.8: w = 2.8
    elif w < -2.8: w = -2.8
    w *= (s if s > 0 else -s) / ((s if s > 0 else -s) + 4.0) * dt
    c = cos(w); n = sin(w)
    nx = hx * c - hz * n; nz = hx * n + hz * c
    m = 1.0 / sqrt(nx * nx + nz * nz)
    hx = nx * m; hz = nz * m
    x += hx * s * dt; z += hz * s * dt
    lim = XW - 1.5
    if x > lim: x = lim; s *= 0.4
    elif x < -lim: x = -lim; s *= 0.4
    lim = ZW - 1.5
    if z > lim: z = lim; s *= 0.4
    elif z < -lim: z = -lim; s *= 0.4
    k = (x if x > 0 else -x) + (z if z > 0 else -z) - (KC - 0.5)
    if k > 0.0:
        sx = -0.7071 if x > 0 else 0.7071; sz = -0.7071 if z > 0 else 0.7071
        x += sx * k * 0.7071; z += sz * k * 0.7071
    if B[9] <= 0.0 and (B[0] - x) ** 2 + (B[2] - z) ** 2 < 36.0 and B[1] < 7.0:
        r = hit(B[0], B[1], B[2], B[3], B[4], B[5], x, 0.0, z, hx * s, 0.0, hz * s, hx, 0.0, hz, 0.0, 1.0, 0.0)
        B[0] = r[0]; B[1] = r[1]; B[2] = r[2]; B[3] = r[3]; B[4] = r[4]; B[5] = r[5]
        s = r[6] * hx + r[8] * hz
    C[0] = x; C[1] = z; C[2] = hx; C[3] = hz; C[4] = s
    dx = px - x; dz = pz - z
    d2 = dx * dx + dz * dz
    if d2 < 9.0 and -3.0 < py < 3.0 and d2 > 0.0001:
        d = sqrt(d2); k = (3.0 - d) * 0.5
        C[0] = x - dx / d * k; C[1] = z - dz / d * k
        return (dx / d * k, dz / d * k)
    return (0.0, 0.0)


HV5 = G.HV[:5]
EP13 = G.EP[:13]


def car(dx, dy, dz, R, U, F, safe):
    r0, r1, r2 = R; u0, u1, u2 = U; f0, f1, f2 = F
    fx = G.FX; cx = G.CX; cy = G.CY; px = G.PX; py = G.PY
    k = 0
    for a, b, c in HV5:
        x = dx + b * u0 + c * f0; y = dy + b * u1 + c * f1; z = dz + b * u2 + c * f2
        a0 = a * r0; a1 = a * r1; a2 = a * r2
        e = z - a2; s = fx / (e if e > 0.3 else 0.3)
        px[k] = int(cx + (x - a0) * s); py[k] = int(cy - (y - a1) * s)
        e = z + a2; s = fx / (e if e > 0.3 else 0.3)
        px[k + 1] = int(cx + (x + a0) * s); py[k + 1] = int(cy - (y + a1) * s)
        k += 2
    if safe:
        dl = G.dl
        for p, q in EP13: dl(px[p], py[p], px[q], py[q], 1)
    else:
        lb = G.lb
        for p, q in EP13: lb(px[p], py[p], px[q], py[q])


def draw():
    x = C[0]; z = C[1]
    xc, yc, zc = G.cam(x, 0.0, z)
    if zc < 1.5 or zc > 110.0: return
    k = G.FX / zc
    sx = G.CX + G.ox + xc * k; sy = G.CY + G.oy - yc * k
    if not (-10.0 < sx < 82.0 and -10.0 < sy < 50.0): return
    hx = C[2]; hz = C[3]
    if G.LD < 3 and zc < 50.0:
        R = (hz * G.crx - hx * G.crz, hz * G.cux - hx * G.cuz, hz * G.cfx - hx * G.cfz); U = (G.cry, G.cuy, G.cfy)
        F = (hx * G.crx + hz * G.crz, hx * G.cux + hz * G.cuz, hx * G.cfx + hz * G.cfz)
        if G.LD < 2: G.drawcar(xc, yc, zc, R, U, F)
        else: car(xc, yc, zc, R, U, F, 10.0 < sx < 62.0 and 8.0 < sy < 32.0 and zc > 7.0)
    else:
        xi = int(sx); yi = int(sy); w = int(1.7 * k) + 2; h = int(0.9 * k) + 1
        G.dl(xi - w, yi, xi + w, yi, 1); G.dl(xi - w, yi - h, xi + w, yi - h, 1); G.dl(xi - w, yi - h, xi - w, yi, 1); G.dl(xi + w, yi - h, xi + w, yi, 1)
    zm = zc + 3.0 * G.cfy
    if zm < 0.5: return
    k = G.FX / zm
    xi = int(G.CX + G.ox + (xc + 3.0 * G.cry) * k); yi = int(G.CY + G.oy - (yc + 3.0 * G.cuy) * k)
    if 1 <= xi < 71 and 2 <= yi < 40:
        G.dp(xi, yi, 1); G.dp(xi - 1, yi - 1, 1); G.dp(xi + 1, yi - 1, 1)
