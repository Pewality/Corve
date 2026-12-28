# rbphys.py - BALL mode physics for ROADSTER AIR: the ball, the goals and the car's walls (keep it next to the game file)
import math
sqrt = math.sqrt

XW = 26.0; ZW = 42.0; H = 18.0
CH = 5.0
GW = 10.0; GH = 8.0; GD = 6.0
BR = 3.0
MC = 10.0
KC = XW + ZW - CH - BR * 1.4142
RR = BR + 1.15

B = [0.0, BR, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0, 0]
MD = [0]
W = [0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0]
FR = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]


def spin(a, c, dt):
    w = sqrt(a * a + c * c)
    t = w / BR * dt
    kx = c / w; kz = -a / w
    cs = math.cos(t); sn = math.sin(t); om = 1.0 - cs
    for i in (0, 3, 6):
        x = FR[i]; y = FR[i + 1]; z = FR[i + 2]
        d = (kx * x + kz * z) * om
        FR[i] = x * cs - kz * y * sn + kx * d
        FR[i + 1] = y * cs + (kz * x - kx * z) * sn
        FR[i + 2] = z * cs + kx * y * sn + kz * d


def catch(px, pz, vx, vy, vz, fx, fy, fz, nx, nz):
    vn = -(vx * nx + vz * nz)
    if vn < 4.0: return
    d = fx * nx + fz * nz
    tx = fx - d * nx; ty = fy + 0.7; tz = fz - d * nz
    m = sqrt(tx * tx + ty * ty + tz * tz)
    if m < 0.3: tx = 0.0; ty = 1.0; tz = 0.0; m = 1.0
    tx /= m; ty /= m; tz /= m
    W[0] = 1; W[1] = nx; W[2] = nz; W[3] = tx; W[4] = ty; W[5] = tz
    W[6] = (vx + vn * nx) * tx + vy * ty + (vz + vn * nz) * tz + 0.5 * vn
    W[8] = nx * px + nz * pz


def stick(dt, px, py, pz, yin, fwd, ka, bon):
    nx = W[1]; nz = W[2]
    tx = W[3]; ty = W[4]; tz = W[5]; s = W[6]
    t = yin * 1.9 * dt
    c = math.cos(t); sn = math.sin(t)
    tx, ty, tz = tx * c - nz * ty * sn, ty * c + (nz * tx - nx * tz) * sn, tz * c + nx * ty * sn
    m = 1.0 / sqrt(tx * tx + ty * ty + tz * tz)
    tx *= m; ty *= m; tz *= m
    if fwd > 0: s += ((25.0 if bon else 13.0) - s) * min(1.0, 3.0 * dt)
    elif fwd < 0: s += (-6.0 - s) * min(1.0, 4.0 * dt)
    else: s -= s * min(1.0, 1.6 * dt)
    px += tx * s * dt; py += ty * s * dt; pz += tz * s * dt
    k = (px if px > 0 else -px) + (pz if pz > 0 else -pz) - KC + 0.5
    if k > 0.1: mx = -0.7071 if px > 0 else 0.7071; mz = -0.7071 if pz > 0 else 0.7071; d = -0.7071 * (KC - 0.5)
    elif px > XW - 1.4: mx = -1.0; mz = 0.0; d = -(XW - 1.5)
    elif px < 1.4 - XW: mx = 1.0; mz = 0.0; d = -(XW - 1.5)
    elif pz > ZW - 1.4: mx = 0.0; mz = -1.0; d = -(ZW - 1.5)
    elif pz < 1.4 - ZW: mx = 0.0; mz = 1.0; d = -(ZW - 1.5)
    else: mx = nx; mz = nz; d = W[8]
    if mx != nx or mz != nz:
        n = tx * mx + tz * mz
        tx -= n * mx; tz -= n * mz
        m = sqrt(tx * tx + ty * ty + tz * tz)
        if m < 0.1: tx = 0.0; ty = 1.0; tz = 0.0; m = 1.0
        tx /= m; ty /= m; tz /= m
        nx = mx; nz = mz; W[1] = nx; W[2] = nz; W[8] = d
    k = d - (nx * px + nz * pz)
    px += nx * k; pz += nz * k
    vx = tx * s; vy = ty * s; vz = tz * s
    if py < 0.9 and vy > -0.1: py = 0.9
    if ka:
        W[0] = 0; W[7] = 0.6; vx += nx * 8.0; vy += 2.0; vz += nz * 8.0
    elif fwd == 0 and -3.0 < s < 3.0:
        W[0] = 0; W[7] = 0.6; vx += nx * 3.0; vz += nz * 3.0
    elif py > H - 2.0:
        W[0] = 0; W[7] = 0.6; py = H - 2.0; vx = nx * 6.0; vy = -1.0; vz = nz * 6.0
    elif py < 1.2 and vy < -0.1:
        W[0] = 0; W[7] = 0.6; py = 0.0; vx = nx * 4.0; vy = 0.0; vz = nz * 4.0
    W[3] = tx; W[4] = ty; W[5] = tz; W[6] = s
    return (px, py, pz, vx, vy, vz, tx, ty, tz)


def init():
    B[10] = 0; B[11] = 0
    W[0] = 0; W[7] = 0.0
    reset()


def reset():
    B[0] = 0.0; B[1] = BR + 0.01; B[2] = 0.0
    B[3] = B[4] = B[5] = 0.0
    B[9] = 0.0


def hit(x, y, z, a, b, c, cx, cy, cz, vx, vy, vz, fx, fy, fz, ux, uy, uz):
    ct = 0
    for o in (1.5, 0.0, -1.5):
        dx = x - (cx + fx * o + ux * 0.55); dy = y - (cy + fy * o + uy * 0.55); dz = z - (cz + fz * o + uz * 0.55)
        d2 = dx * dx + dy * dy + dz * dz
        if 0.0001 < d2 < RR * RR:
            d = sqrt(d2); dx /= d; dy /= d; dz /= d
            vn = (a - vx) * dx + (b - vy) * dy + (c - vz) * dz
            if vn < 0.0:
                j = -(1.65 if vn < -2.0 else 1.2) * vn / (1.0 + 1.0 / MC)
                a += j * dx; b += j * dy; c += j * dz
                j /= MC; vx -= j * dx; vy -= j * dy; vz -= j * dz
                ct = 1
            k = RR - d; x += dx * k; y += dy * k; z += dz * k
    return (x, y, z, a, b, c, vx, vy, vz, ct)


def step(dt, g, px, py, pz, vx, vy, vz, fx, fy, fz, ux, uy, uz, ka=0):
    ev = 0
    x = B[0]; y = B[1]; z = B[2]; a = B[3]; b = B[4]; c = B[5]
    pl = B[9] <= 0.0
    if (x - px) ** 2 + (z - pz) ** 2 > 64.0 and y < BR + 0.03 and a * a + c * c < 0.02:
        a = c = b = 0.0
    else:
        n = 2 if (a * a + b * b + c * c) * dt * dt > 0.6 else 1
        hh = dt / n
        for q in range(n):
            b -= g * hh
            k = 1.0 - 0.07 * hh; a *= k; b *= k; c *= k
            x += a * hh; y += b * hh; z += c * hh
            if (x - px) ** 2 + (z - pz) ** 2 < 64.0 and -7.0 < y - py < 7.0:
                x, y, z, a, b, c, vx, vy, vz, k = hit(x, y, z, a, b, c, px, py, pz, vx, vy, vz, fx, fy, fz, ux, uy, uz)
                if k and (a * a + b * b + c * c) > 100.0: ev = ev or 4
            if z > ZW or z < -ZW:
                lx = GW - BR; ly = GH - BR; lz = ZW + GD - BR
                k = 1.0 - 3.0 * hh; a *= k; c *= k
            elif abs(x) < GW - BR and y < GH - BR:
                lx = XW - BR; ly = H - BR; lz = ZW + GD - BR
            else:
                lx = XW - BR; ly = H - BR; lz = ZW - BR
            if x > lx: x = lx; a = -a * 0.62 if a > 0 else a; b *= 0.97; c *= 0.97
            elif x < -lx: x = -lx; a = -a * 0.62 if a < 0 else a; b *= 0.97; c *= 0.97
            if z > lz: z = lz; c = -c * 0.62 if c > 0 else c; a *= 0.97; b *= 0.97
            elif z < -lz: z = -lz; c = -c * 0.62 if c < 0 else c; a *= 0.97; b *= 0.97
            if y > ly: y = ly; b = -b * 0.62 if b > 0 else b
            if -ZW < z < ZW:
                k = (x if x > 0 else -x) + (z if z > 0 else -z) - KC
                if k > 0.0:
                    sx = -0.7071 if x > 0 else 0.7071; sz = -0.7071 if z > 0 else 0.7071
                    x += sx * k * 0.7071; z += sz * k * 0.7071
                    k = -(a * sx + c * sz)
                    if k > 0.0: k *= 1.62; a += k * sx; c += k * sz
            if y < BR:
                y = BR
                if b < 0.0:
                    b = 0.0 if b > -1.5 else -b * 0.62
                    a *= 0.97; c *= 0.97
            if y < BR + 0.05:
                k = 1.0 - 0.3 * hh; a *= k; c *= k
                if a * a + c * c < 0.02: a = c = 0.0
    sp = sqrt(a * a + c * c)
    if sp > 38.0: k = 38.0 / sp; a *= k; c *= k; sp = 38.0
    B[6] += dt
    if B[6] > 0.045:
        if sp > 0.4: spin(a, c, B[6])
        B[6] = 0.0
    B[0] = x; B[1] = y; B[2] = z; B[3] = a; B[4] = b; B[5] = c
    if not pl:
        B[9] -= dt
        if B[9] <= 0.0: reset(); ev = 3
    elif z > ZW + 0.5 or z < -ZW - 0.5:
        B[9] = 1.5; ev = 1
        if MD[0] and z < 0.0: B[11] += 1
        else: B[10] += 1
    inz = pz > ZW or pz < -ZW
    if inz or (-GW + 1.2 < px < GW - 1.2 and py < GH - 0.8): lz = ZW + GD - 1.5
    else: lz = ZW - 1.5
    lx = GW - 1.3 if inz else XW - 1.5
    W[7] -= dt
    cn = W[7] <= 0.0 and not ka and not W[0] and not inz
    if px > lx:
        px = lx
        if cn: catch(px, pz, vx, vy, vz, fx, fy, fz, -1.0, 0.0)
        vx = -vx * 0.3 if vx > 0 else vx
    elif px < -lx:
        px = -lx
        if cn: catch(px, pz, vx, vy, vz, fx, fy, fz, 1.0, 0.0)
        vx = -vx * 0.3 if vx < 0 else vx
    if pz > lz:
        pz = lz
        if cn and lz < ZW: catch(px, pz, vx, vy, vz, fx, fy, fz, 0.0, -1.0)
        vz = -vz * 0.3 if vz > 0 else vz
    elif pz < -lz:
        pz = -lz
        if cn and lz < ZW: catch(px, pz, vx, vy, vz, fx, fy, fz, 0.0, 1.0)
        vz = -vz * 0.3 if vz < 0 else vz
    if not inz:
        k = (px if px > 0 else -px) + (pz if pz > 0 else -pz) - (KC - 0.5)
        if k > 0.0:
            sx = -0.7071 if px > 0 else 0.7071; sz = -0.7071 if pz > 0 else 0.7071
            px += sx * k * 0.7071; pz += sz * k * 0.7071
            k = -(vx * sx + vz * sz)
            if k > 0.0:
                if cn: catch(px, pz, vx, vy, vz, fx, fy, fz, sx, sz)
                vx += k * sx * 1.3; vz += k * sz * 1.3
    ly = GH - 0.9 if inz else H - 1.0
    if py > ly: py = ly; vy = -vy * 0.3 if vy > 0 else vy
    return (px, py, pz, vx, vy, vz, ev)
