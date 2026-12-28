# rgfx.py - drawing code for ROADSTER AIR (keep it in the same folder as the game file)
import thumby, math
from random import random as rnd
D = thumby.display
dl = D.drawLine; dp = D.setPixel
sqrt = math.sqrt; floor = math.floor; sin = math.sin; cos = math.cos
FX = 52.0; CX = 36; CY = 21

_B = ((-75,30,210),(75,30,210),(-95,55,120),(95,55,120),(-85,110,-10),(85,110,-10),(-85,100,-90),
      (85,100,-90),(-80,65,-210),(80,65,-210),(-95,20,120),(95,20,120))
HV = tuple((p[0] * .01, p[1] * .01, p[2] * .01) for p in _B if p[0] > 0) + tuple((1.0, y, z) for z in (1.25, -1.15) for y in (0.7, 0.0))
EP = ((0,1),(0,2),(1,3),(2,3),(2,4),(3,5),(4,5),(4,6),(5,7),(6,7),(6,8),(7,9),(8,9),(2,10),(3,11),
      (10,11),(10,8),(11,9),(0,10),(1,11),(12,14),(13,15),(16,18),(17,19))
PX = [0] * 20; PY = [0] * 20
SX = (-1.0, 1.0, -1.0, 1.0)
SZ = (1.0, 1.0, -1.0, -1.0)

SC = tuple((cos(q * 2.399 + 0.5), sin(q * 2.399 + 0.5)) for q in range(5))

ccx = ccy = ccz = cfx = cfy = cfz = crx = cry = crz = cux = cuy = cuz = 0.0
ox = oy = LD = 0
GD = (110.0, 110.0, 80.0, 55.0)
px = pz = chx = chz = 0.0


def setcam(a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p, q, r, lo):
    global ccx, ccy, ccz, cfx, cfy, cfz, crx, cry, crz, cux, cuy, cuz, ox, oy, px, pz, chx, chz, LD
    ccx = a; ccy = b; ccz = c; cfx = d; cfy = e; cfz = f; crx = g; cry = h; crz = i; cux = j; cuy = k; cuz = l
    ox = m; oy = n; px = o; pz = p; chx = q; chz = r; LD = lo



def cam(x, y, z):
    x -= ccx; y -= ccy; z -= ccz
    return (x * crx + y * cry + z * crz, x * cux + y * cuy + z * cuz, x * cfx + y * cfy + z * cfz)


def pr(x, y, z):
    a, b, d = cam(x, y, z)
    if d < 0.3: return None
    s = FX / d
    a = CX + ox + a * s; b = CY + oy - b * s
    return (int(a), int(b)) if -300 < a < 300 and -300 < b < 300 else None


def lb(xa, ya, xb, yb):
    if xa < 0 or xa > 71 or xb < 0 or xb > 71:
        if (xa < 0 and xb < 0) or (xa > 71 and xb > 71): return
        m = (yb - ya) / (xb - xa)
        if xa < 0: ya -= xa * m; xa = 0.0
        elif xa > 71: ya += (71 - xa) * m; xa = 71.0
        if xb < 0: yb -= xb * m; xb = 0.0
        elif xb > 71: yb += (71 - xb) * m; xb = 71.0
    if ya < 0 or ya > 39 or yb < 0 or yb > 39:
        if (ya < 0 and yb < 0) or (ya > 39 and yb > 39): return
        m = (xb - xa) / (yb - ya)
        if ya < 0: xa -= ya * m; ya = 0.0
        elif ya > 39: xa += (39 - ya) * m; ya = 39.0
        if yb < 0: xb -= yb * m; yb = 0.0
        elif yb > 39: xb += (39 - yb) * m; yb = 39.0
    dl(int(xa), int(ya), int(xb), int(yb), 1)


def clip(a0, b0, d0, a1, b1, d1):
    if d0 < 0.5:
        if d1 < 0.5: return
        t = (0.5 - d0) / (d1 - d0); a0 += (a1 - a0) * t; b0 += (b1 - b0) * t; d0 = 0.5
    elif d1 < 0.5:
        t = (0.5 - d1) / (d0 - d1); a1 += (a0 - a1) * t; b1 += (b0 - b1) * t; d1 = 0.5
    lb(CX + ox + a0 * FX / d0, CY + oy - b0 * FX / d0, CX + ox + a1 * FX / d1, CY + oy - b1 * FX / d1)


def seg(x0, y0, z0, x1, y1, z1):
    a0, b0, d0 = cam(x0, y0, z0)
    a1, b1, d1 = cam(x1, y1, z1)
    clip(a0, b0, d0, a1, b1, d1)


def grid(Gs, n):
    i0 = floor((px + chx * Gs) / Gs) - n // 2
    j0 = floor((pz + chz * Gs) / Gs) - n // 2
    XL = []; ZL = []
    for i in range(n):
        v = (i0 + i) * Gs - ccx; w = (j0 + i) * Gs - ccz
        XL.append((v * crx, v * cux, v * cfx))
        ZL.append((w * crz - ccy * cry, w * cuz - ccy * cuy, w * cfz - ccy * cfy))
    xa = XL[0]; xb = XL[n - 1]; za = ZL[0]; zb = ZL[n - 1]
    for i in range(n):
        x = XL[i]; z = ZL[i]
        clip(x[0] + za[0], x[1] + za[1], x[2] + za[2], x[0] + zb[0], x[1] + zb[1], x[2] + zb[2])
        clip(z[0] + xa[0], z[1] + xa[1], z[2] + xa[2], z[0] + xb[0], z[1] + xb[1], z[2] + xb[2])


def bld(b):
    h = b[2]; ex = ccx - b[0]; ez = ccz - b[1]
    if ex * cfx + ez * cfz > b[3] + b[4] + 4.0: return
    nr = ex * ex + ez * ez
    if nr > 12100.0:
        return
    if nr > 8100.0:
        seg(b[0], 0.0, b[1], b[0], h, b[1])
        return
    hb = h * cuy; hd = h * cfy; hr = h * cry; yy = -ccy
    X = CX + ox; Y = CY + oy
    P = []; S = []
    for v, w in ((b[0] - b[3], b[1] - b[4]), (b[0] + b[3], b[1] - b[4]), (b[0] + b[3], b[1] + b[4]), (b[0] - b[3], b[1] + b[4])):
        v -= ccx; w -= ccz
        a = v * crx + yy * cry + w * crz; c_ = v * cux + yy * cuy + w * cuz; d = v * cfx + yy * cfy + w * cfz
        P.append((a, c_, d))
        if d > 0.6 and d + hd > 0.6:
            k = FX / d; k2 = FX / (d + hd)
            S.append((X + a * k, Y - c_ * k, X + (a + hr) * k2, Y - (c_ + hb) * k2, d * 0.02 * k2))
        else: S.append(None)
    dd = sqrt(nr); sh = FX * 0.02
    for i in range(4):
        s = S[i]; t = S[(i + 1) & 3]
        if s and t:
            lb(s[0], s[1], s[2], s[3]); lb(s[2], s[3], t[2], t[3]); lb(s[0], s[1], t[0], t[1])
            if dd < 70.0 and LD < 2:
                lb(s[0] + sh, s[1], s[2] + sh, s[3]); lb(s[2], s[3] - s[4], t[2], t[3] - t[4])
        else:
            p = P[i]; q = P[(i + 1) & 3]
            clip(p[0], p[1], p[2], p[0] + hr, p[1] + hb, p[2] + hd)
            clip(p[0] + hr, p[1] + hb, p[2] + hd, q[0] + hr, q[1] + hb, q[2] + hd)
            clip(p[0], p[1], p[2], q[0], q[1], q[2])
            if dd < 70.0 and LD < 2:
                clip(p[0] + p[2] * 0.02, p[1], p[2], p[0] + hr + (p[2] + hd) * 0.02, p[1] + hb, p[2] + hd)
                clip(p[0] + hr, p[1] + hb + p[2] * 0.02, p[2] + hd, q[0] + hr, q[1] + hb + q[2] * 0.02, q[2] + hd)
    if dd < GD[LD]:
        m = (-ez - b[4], ex - b[3], ez - b[4], -ex - b[3])
        gy = 6.0 if dd < 45.0 else (12.0 if dd < 80.0 else 24.0)
        ym = min(h, 6.0 + dd * 0.6)
        for i in range(4):
            if m[i] > 0:
                p = P[i]; q = P[(i + 1) & 3]
                nc = int((b[3] if i & 1 == 0 else b[4]) * 0.4)
                a0 = p[0]; b0 = p[1]; d0 = p[2]; a1 = q[0]; b1 = q[1]; d1 = q[2]
                if d0 > 0.6 and d1 > 0.6 and d0 + hd > 0.6 and d1 + hd > 0.6:
                    y = gy
                    while y < ym:
                        k = FX / (d0 + y * cfy); k2 = FX / (d1 + y * cfy)
                        lb(X + (a0 + y * cry) * k, Y - (b0 + y * cuy) * k, X + (a1 + y * cry) * k2, Y - (b1 + y * cuy) * k2)
                        y += gy
                    for j in range(1, nc):
                        t = j / nc
                        a = a0 + (a1 - a0) * t; c_ = b0 + (b1 - b0) * t; e = d0 + (d1 - d0) * t
                        k = FX / e; k2 = FX / (e + hd)
                        lb(X + a * k, Y - c_ * k, X + (a + hr) * k2, Y - (c_ + hb) * k2)
                else:
                    y = gy
                    while y < ym:
                        clip(a0 + y * cry, b0 + y * cuy, d0 + y * cfy, a1 + y * cry, b1 + y * cuy, d1 + y * cfy)
                        y += gy
                    for j in range(1, nc):
                        t = j / nc
                        a = a0 + (a1 - a0) * t; c_ = b0 + (b1 - b0) * t; e = d0 + (d1 - d0) * t
                        clip(a, c_, e, a + hr, c_ + hb, e + hd)


def cockpit(ja, tf, bon, sp, tt, vx, vy, vz, frame):
    dl(16, 34, 55, 34, 1); dl(16, 34, 0, 36, 1); dl(55, 34, 71, 36, 1); dl(36, 34, 36, 37, 1)
    if ja and tf > 0.0:
        dl(20, 35, 20, 37 + (frame & 1), 1); dl(51, 35, 51, 37 + (frame & 1), 1)
    if cuy > 0.05 or cuy < -0.05:
        sl = cry / cuy; ll = 1.0 + sl * sl; gg = FX * cfy / cuy
        if -50.0 < gg < 50.0:
            ll = sqrt(ll); sg = 9.2 if cuy > 0 else -9.2
            mx = sl / ll * sg; my = -1.0 / ll * sg; tx_ = 6.0 / ll; ty_ = 6.0 * sl / ll
            cxp = CX - gg * sl / (ll * ll); cyp = CY + oy + gg / (ll * ll)
            for q in (-2, -1, 1, 2):
                xr = cxp + mx * q; yr = cyp + my * q
                dl(int(xr - tx_), int(yr - ty_), int(xr + tx_), int(yr + ty_), 1)
    if sp > 3.0:
        xc, yc, zc = cam(ccx + vx, ccy + vy, ccz + vz)
        if zc > 0.5:
            xs = int(CX + xc * FX / zc); ys = int(CY + oy - yc * FX / zc)
            if 3 < xs < 68 and 3 < ys < 36:
                dl(xs - 3, ys, xs - 1, ys, 1); dl(xs + 1, ys, xs + 3, ys, 1); dp(xs, ys - 2, 1); dp(xs, ys + 2, 1)
    if bon or sp > 30.0:
        for q in range(5 if bon else 3):
            ph = (tt * (1.2 + sp * 0.02) + q * 0.2357) % 1.0
            r0 = 12.0 + ph * ph * 34.0; r1 = r0 + 2.0 + ph * 9.0
            dl(int(CX + SC[q][0] * r0), int(17 + SC[q][1] * r0 * 0.75), int(CX + SC[q][0] * r1), int(17 + SC[q][1] * r1 * 0.75), 1)


def drawcar(dx, dy, dz, R, U, F, br=0.0):
    r0, r1, r2 = R; u0, u1, u2 = U; f0, f1, f2 = F
    k = 0
    for a, b, c in HV:
        x = dx + b * u0 + c * f0; y = dy + b * u1 + c * f1; z = dz + b * u2 + c * f2
        a0 = a * r0; a1 = a * r1; a2 = a * r2
        e = z - a2; s = FX / (e if e > 0.3 else 0.3)
        PX[k] = int(CX + (x - a0) * s); PY[k] = int(CY - (y - a1) * s)
        e = z + a2; s = FX / (e if e > 0.3 else 0.3)
        PX[k + 1] = int(CX + (x + a0) * s); PY[k + 1] = int(CY - (y + a1) * s)
        k += 2
    if br == 0.0:
        for p, q in EP: dl(PX[p], PY[p], PX[q], PY[q], 1)
    else:
        for p, q in EP:
            if rnd() > br: dl(PX[p], PY[p], PX[q], PY[q], 1)


DOT = tuple((cos(k * 2.39996), sin(k * 2.39996), (k * 0.618034) % 1.0) for k in range(12))


def splash(W, T, fh, tt, bd):
    hg, rx, ry, rz, ux, uy, uz, fx, fy, fz = W
    sq = min(1.0, 0.2 + abs(cfy) * 1.2)
    for j in range(4):
        s = T[j]
        if s < 0.05: continue
        sx = SX[j] * 0.9; sz = SZ[j] * 1.2
        hj = hg + sx * ry + sz * fy + 0.22 * uy
        if hj > 9.0: continue
        t = 0.22 - hj / uy
        ix = px + rx * sx + fx * sz + ux * t; iz = pz + rz * sx + fz * sz + uz * t
        if bd and (abs(ix - bd[0]) > bd[3] or abs(iz - bd[1]) > bd[4]): continue
        xc, yc, zc = cam(ix, fh + 0.05, iz)
        if zc < 0.6: continue
        k = FX / zc; xp = CX + ox + xc * k; yp = CY + oy - yc * k
        q = 0.7 + 2.2 * s * (1.0 - hj * 0.1); t = tt * 3.0 + j * 0.21; kc = 1.4 * k
        for i in range(12 - LD * 3 + (LD > 2)):
            ca, sa, pk = DOT[i]
            h = (t + pk) % 1.0
            r = (0.12 + h * h * q) * k
            xs = int(xp + ca * r); ys = int(yp + sa * r * sq - h * (1.0 - h) * kc)
            if 1 <= xs < 70 and 0 <= ys < 40:
                dl(xs - (h < 0.35), ys, xs + 1, ys, 1)


def jets(dx, dy, dz, R, U, F, T, sl, sr, bo, W=None):
    def ln(a, b, c, a2, b2, c2):
        z = dz + a * R[2] + b * U[2] + c * F[2]
        z2 = dz + a2 * R[2] + b2 * U[2] + c2 * F[2]
        if z > 0.3 and z2 > 0.3:
            dl(int(CX + (dx + a * R[0] + b * U[0] + c * F[0]) * FX / z), int(CY - (dy + a * R[1] + b * U[1] + c * F[1]) * FX / z),
               int(CX + (dx + a2 * R[0] + b2 * U[0] + c2 * F[0]) * FX / z2), int(CY - (dy + a2 * R[1] + b2 * U[1] + c2 * F[1]) * FX / z2), 1)
    for j in range(4):
        if T[j] > 0.04:
            e = 0.4 + T[j] * 2.0 * (0.75 + rnd() * 0.5)
            if W and W[1] > 0.05:
                h = W[0] + SX[j] * 0.9 * W[2] + SZ[j] * 1.2 * W[3] + 0.22 * W[1]
                if h < W[1] * e: e = h / W[1] if h > 0.0 else 0.0
            ln(SX[j] * 0.9, 0.22, SZ[j] * 1.2, SX[j] * 0.9, 0.22 - e, SZ[j] * 1.2)
    if sl > 0.1: ln(-1.05, 0.35, 1.25, -1.3 - sl * 1.4 * (0.7 + rnd() * 0.6), 0.35, 1.25)
    if sr > 0.1: ln(1.05, 0.35, 1.25, 1.3 + sr * 1.4 * (0.7 + rnd() * 0.6), 0.35, 1.25)
    if bo:
        h = 2.0 + rnd() * 2.0
        ln(0.0, 0.45, -2.1, 0.0, 0.45, -2.1 - h)
        ln(0.0, 0.45, -2.1, 0.35, 0.5, -2.1 - h * 0.6)
        ln(0.0, 0.45, -2.1, -0.35, 0.5, -2.1 - h * 0.6)
