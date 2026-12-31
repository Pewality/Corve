# ThumbyCraft simulation part B: mobs, items, arrows, sprites, main step (part A is star-imported)
VER = 18
import math
from array import array
import tc_base as D
import tc_base as R
from tc_sima import *
from tc_sima import HP, K, KL, c565
from tc_mob import an, los, hitfx, mob_step, ext

def spawn_mob(g):
    if g.mode == 1 or g.dead > 0 or g.dim:
        return
    h = 0
    for m in g.mobs:
        if not an(m[0]):
            h += 1
    if h >= 5:
        return
    import random
    for k in range(8):
        a = random.random() * 6.283
        r = 14 + random.random() * 10
        x = int(g.px + math.sin(a) * r)
        z = int(g.pz + math.cos(a) * r)
        y = int(g.py) + random.randint(-6, 6)
        if y < 2 or y >= g.SY - 3:
            continue
        if g.get(x, y, z) == 0 and g.get(x, y + 1, z) == 0 and D.SOLID[g.get(x, y - 1, z)]:
            cave = False
            for h in range(y + 2, min(g.SY, y + 9)):
                if D.SOLID[g.get(x, h, z)]:
                    cave = True
                    break
            if g.dark >= 2 or cave or g.weather == 2:
                r = random.random()
                t = 2 if r < 0.15 else (7 if r < 0.3 else (1 if r < 0.5 else 0))
                if cave and random.random() < 0.2:
                    t = 13
                g.mobs.append([t, x + 0.5, float(y), z + 0.5, HP[t], 0.0, 1.5, 0.0, 1.0, 0.0, 0.0, 0.0, -1.0])
                return

def spawn_nether(g):
    if g.dead > 0 or not g.dim:
        return
    n = 0
    for m in g.mobs:
        if m[0] > 7:
            n += 1
    if n >= 8:
        return
    want = 4 if n == 0 else 1
    import random
    for k in range(24):
        if want <= 0:
            return
        a = random.random() * 6.283
        r = 8 + random.random() * 12
        x = int(g.px + math.sin(a) * r)
        z = int(g.pz + math.cos(a) * r)
        for y in range(min(g.SY - 4, int(g.py) + 7), max(3, int(g.py) - 8), -1):
            b = g.get(x, y - 1, z)
            if D.SOLID[b] and not (D.RF[b] & 8) and g.get(x, y, z) == 0 and g.get(x, y + 1, z) == 0 and g.get(x, y + 2, z) == 0:
                q = random.random()
                t = 8 if q < 0.45 else (9 if q < 0.75 else 10)
                g.mobs.append([t, x + 0.5, float(y), z + 0.5, HP[t], random.random() * 6.28, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, -1.0])
                want -= 1
                break
            if D.SOLID[g.get(x, y, z)]:
                break

def spawn_pig(g):
    if g.dark >= 2 or g.dim or g.mode == 1 or g.dead > 0:
        return
    n = 0
    nv = 0
    for m in g.mobs:
        if 2 < m[0] < 7:
            n += 1
        elif m[0] == 12:
            nv += 1
    if n >= 7 and nv >= 3:
        return
    import random
    for k in range(8):
        a = random.random() * 6.283
        r = 10 + random.random() * 14
        x = int(g.px + math.sin(a) * r)
        z = int(g.pz + math.cos(a) * r)
        for y in range(min(g.SY - 3, int(g.py) + 6), max(2, int(g.py) - 8), -1):
            gb = g.get(x, y - 1, z)
            if (gb == 3 and n < 7 or gb == 135 and nv < 3) and g.get(x, y, z) == 0 and g.get(x, y + 1, z) == 0:
                t = 12 if gb == 135 else (11 if random.random() < 0.15 else 3 + int(random.random() * 4))
                g.mobs.append([t, x + 0.5, float(y), z + 0.5, HP[t], random.random() * 6.28, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, -1.0])
                return
            if D.SOLID[g.get(x, y, z)]:
                break

def icol(g, i):
    c = g.icc.get(i)
    if c is None:
        D.icon(i, D.ICP, 20480)
        d = D.ICP
        q = 20480
        c = 0xFFFF
        for p in (136, 120, 152, 104, 168, 88, 72):
            v = d[q + p * 2] | (d[q + p * 2 + 1] << 8)
            if v != 0xF81F:
                c = v
                break
        g.icc[i] = c
    return c

def ic8(g, i):
    # icon squeezed to 8x8 and stored as colour runs [row, col, end, colour]... (cached per item id)
    c = g.ic8.get(i)
    if c is None:
        if len(g.ic8) > 10:
            g.ic8.clear()
        D.icon(i, D.ICP, 20480)
        d = D.ICP
        c = array("H")
        for cy in range(8):
            pv = 0
            for cx in range(9):
                v = 0
                if cx < 8:
                    n = 0
                    r = 0
                    gg = 0
                    b = 0
                    for dy in range(2):
                        for dx in range(2):
                            q = 20480 + ((cy * 2 + dy) * 16 + cx * 2 + dx) * 2
                            w = d[q] | (d[q + 1] << 8)
                            if w != 0xF81F:
                                n += 1
                                r += w >> 11
                                gg += (w >> 5) & 63
                                b += w & 31
                    if n:
                        v = ((r // n) << 11) | ((gg // n) << 5) | (b // n) | 1
                if v != pv:
                    if pv:
                        c[-2] = cx
                    if v:
                        c.append(cy)
                        c.append(cx)
                        c.append(0)
                        c.append(v)
                    pv = v
        g.ic8[i] = c
    return c

def items_step(g, dt):
    fl = math.floor
    items = g.items
    for idx in range(len(items) - 1, -1, -1):
        it = items[idx]
        it[8] += dt
        if it[9] > 0:
            it[9] += dt
            k = 14.0 * dt
            if k > 1.0:
                k = 1.0
            it[0] += (g.px - it[0]) * k
            it[1] += (g.py + 0.9 - it[1]) * k
            it[2] += (g.pz - it[2]) * k
            if it[9] > 0.22:
                del items[idx]
            continue
        if it[8] > 180 or it[1] < 0.5:
            del items[idx]
            continue
        it[4] -= 20.0 * dt
        if it[8] < 0 and len(g.parts) < 20 and g.frame & 1:
            g.parts.append([it[0], it[1] + 0.2, it[2], 0.0, 0.3, 0.0, 0.3, D.AVG[it[6]] if it[6] < len(D.AVG) else 0xFFFF])
        nx = it[0] + it[3] * dt
        if D.SOLID[g.get(int(fl(nx)), int(fl(it[1] + 0.1)), int(fl(it[2])))]:
            it[3] = 0.0
        else:
            it[0] = nx
        nz = it[2] + it[5] * dt
        if D.SOLID[g.get(int(fl(it[0])), int(fl(it[1] + 0.1)), int(fl(nz)))]:
            it[5] = 0.0
        else:
            it[2] = nz
        k = 1.0 - 3.0 * dt
        it[3] *= k
        it[5] *= k
        ny = it[1] + it[4] * dt
        if D.SOLID[g.get(int(fl(it[0])), int(fl(ny)), int(fl(it[2])))]:
            if it[4] < 0:
                it[1] = fl(ny) + 1.0
            it[4] = 0.0
        else:
            it[1] = ny
        b = g.get(int(fl(it[0])), int(fl(it[1] + 0.1)), int(fl(it[2])))
        if b in D.LAVA:
            del items[idx]
            continue
        if it[8] > 0.5 and g.dead <= 0:
            dx = g.px - it[0]
            dz = g.pz - it[2]
            if dx * dx + dz * dz < 1.3 and abs(g.py + 0.9 - it[1]) < 1.7:
                n0 = it[7]
                left = g.add_item(it[6], n0)
                if left < n0:
                    g.say("+%d %s" % (n0 - left, D.NAMES[it[6]].upper()), 1.4)
                    g.mi = it[6]
                if left <= 0:
                    it[9] = 0.01
                else:
                    it[7] = left

def arrow_step(g, dt):
    for a in g.arrows[:]:
        a[6] -= dt
        a[5] += 0.0
        a[4] -= 9.0 * dt
        a[0] += a[3] * dt
        a[1] += a[4] * dt
        a[2] += a[5] * dt
        bx = int(math.floor(a[0]))
        by = int(math.floor(a[1]))
        bz = int(math.floor(a[2]))
        b = g.get(bx, by, bz)
        if a[6] <= 0:
            g.arrows.remove(a)
            continue
        if b != 0 and not (D.RF[b] & 8) and D.SOLID[b]:
            if b == 78:
                g.set(bx, by, bz, 79)
                g.timers[g.idx(bx, by, bz)] = 1.5
                g.rs_dirty = True
            g.arrows.remove(a)
            continue
        if a[7] >= 2:
            if abs(g.px - a[0]) < 0.5 and abs(g.pz - a[2]) < 0.5 and g.py - 0.1 < a[1] < g.py + 1.8:
                g.hurt(1.8 if a[7] == 2 else 2.4, "SKELETON" if a[7] == 2 else "FIREBALL")
                g.arrows.remove(a)
            continue
        for m in g.mobs:
            if m[12] < 0 and abs(m[1] - a[0]) < 0.8 and abs(m[3] - a[2]) < 0.8 and m[2] - 0.2 < a[1] < m[2] + 2.0:
                m[4] -= 0.25 * math.sqrt(a[3] * a[3] + a[4] * a[4] + a[5] * a[5])
                m[10] = 0.25
                hitfx(g, m)
                g.arrows.remove(a)
                break

def attack(g, dmg):
    ex, ey, ez, fx, fy, fz = g.cam[0:6]
    best = None
    bd = 5.2
    dmg = max(4.0, dmg * 2.0)
    for m in g.mobs:
        if m[12] >= 0:
            continue
        rx = m[1] - ex
        ry = m[2] + 0.9 - ey
        rz = m[3] - ez
        t = rx * fx + ry * fy + rz * fz
        if 0.2 < t < bd:
            lx = rx - fx * t
            ly = ry - fy * t
            lz = rz - fz * t
            if lx * lx + ly * ly + lz * lz < 1.9 + t * 0.08:
                best = m
                bd = t
    if best:
        best[4] -= dmg
        best[10] = 0.25
        hitfx(g, best)
        d = math.sqrt((best[1] - g.px) ** 2 + (best[3] - g.pz) ** 2) + 0.01
        ext(best)
        best[13] += (best[1] - g.px) / d * 8.0
        best[14] += (best[3] - g.pz) / d * 8.0
        best[19] = 1.0 if best[0] in (0, 1, 2, 7, 10) else best[19]
        best[7] = 5.0
        return True
    return False

SH = (
    ((-0.25, -0.02, 0.0, 0.7, 4), (0.02, 0.25, 0.0, 0.7, 5), (-0.28, 0.28, 0.7, 1.35, 1), (-0.55, -0.28, 0.95, 1.3, 2), (0.28, 0.55, 0.95, 1.3, 2), (-0.25, 0.25, 1.35, 1.85, 3)),
    ((-0.15, -0.02, 0.0, 0.7, 4), (0.02, 0.15, 0.0, 0.7, 5), (-0.2, 0.2, 0.7, 1.35, 1), (-0.4, -0.2, 0.95, 1.3, 2), (0.2, 0.4, 0.95, 1.3, 2), (-0.22, 0.22, 1.35, 1.85, 3), (0.42, 0.5, 0.75, 1.5, 6)),
    ((-0.25, -0.03, 0.0, 0.45, 4), (0.03, 0.25, 0.0, 0.45, 5), (-0.25, 0.25, 0.45, 1.2, 1), (-0.28, 0.28, 1.2, 1.75, 2)),
    ((-0.3, -0.05, 0.0, 0.3, 4), (0.05, 0.3, 0.0, 0.3, 5), (-0.38, 0.38, 0.3, 0.75, 1), (-0.22, 0.22, 0.5, 0.95, 2)),
    ((-0.4, -0.12, 0.0, 0.55, 4), (0.12, 0.4, 0.0, 0.55, 5), (-0.45, 0.45, 0.55, 1.2, 1), (-0.26, 0.26, 0.85, 1.4, 2), (-0.14, 0.14, 0.85, 1.0, 3)),
    ((-0.38, -0.1, 0.0, 0.5, 4), (0.1, 0.38, 0.0, 0.5, 5), (-0.48, 0.48, 0.5, 1.15, 1), (-0.22, 0.22, 0.85, 1.35, 2)),
    ((-0.12, -0.02, 0.0, 0.25, 4), (0.02, 0.12, 0.0, 0.25, 5), (-0.2, 0.2, 0.25, 0.62, 1), (-0.1, 0.1, 0.55, 0.9, 2), (-0.03, 0.03, 0.86, 0.96, 3)),
    ((-0.95, -0.55, 0.05, 0.3, 4), (0.55, 0.95, 0.05, 0.3, 5), (-0.55, 0.55, 0.2, 0.6, 1), (-0.28, 0.28, 0.3, 0.62, 2), (-0.18, 0.18, 0.45, 0.55, 3)),
    ((-0.25, -0.02, 0.0, 0.7, 4), (0.02, 0.25, 0.0, 0.7, 5), (-0.28, 0.28, 0.7, 1.35, 1), (-0.55, -0.28, 0.95, 1.3, 2), (0.28, 0.55, 0.95, 1.3, 2), (-0.3, 0.3, 1.35, 1.85, 3), (-0.12, 0.12, 1.4, 1.52, 2), (0.45, 0.53, 0.75, 1.5, 6)),
    ((-0.5, 0.5, 0.0, 1.0, 1), (-0.36, 0.36, 0.14, 0.86, 2), (-0.32, -0.12, 0.52, 0.7, 3), (0.12, 0.32, 0.52, 0.7, 3)),
    ((-0.2, 0.2, 0.0, 0.5, 2), (-0.22, 0.22, 0.5, 1.1, 1), (-0.62, -0.4, 0.35, 1.0, 2), (0.4, 0.62, 0.35, 1.0, 2), (-0.24, 0.24, 1.1, 1.6, 3), (-0.1, 0.1, 1.28, 1.38, 0)),
)
PAL = ((c565(60, 60, 130), c565(50, 150, 150), c565(100, 170, 80), c565(90, 160, 80)),
       (c565(190, 190, 190), c565(215, 215, 215), c565(170, 170, 170), c565(225, 225, 225)),
       (c565(40, 140, 40), c565(60, 170, 60), c565(75, 190, 75), 0),
       (c565(210, 130, 140), c565(240, 160, 170), c565(250, 190, 195), 0),
       (c565(70, 50, 38), c565(120, 86, 56), c565(236, 236, 230), c565(240, 240, 235)),
       (c565(100, 90, 80), c565(238, 238, 232), c565(120, 108, 96), 0),
       (c565(230, 190, 60), c565(250, 250, 248), c565(250, 250, 248), c565(220, 40, 40)),
       (c565(60, 44, 40), c565(70, 58, 56), c565(52, 40, 40), c565(230, 30, 30)),
       (c565(120, 70, 55), c565(215, 175, 70), c565(225, 150, 130), c565(235, 165, 145)),
       (c565(90, 20, 10), c565(150, 40, 15), c565(245, 125, 20), c565(255, 230, 90)),
       (c565(200, 120, 20), c565(250, 190, 40), c565(255, 150, 30), c565(255, 225, 100)))
SH = SH + (
    ((-0.32, -0.1, 0.0, 0.4, 4), (0.1, 0.32, 0.0, 0.4, 5), (-0.4, 0.4, 0.35, 0.82, 1), (-0.22, 0.22, 0.62, 1.05, 2), (-0.22, -0.1, 1.05, 1.22, 3), (0.1, 0.22, 1.05, 1.22, 3), (-0.07, 0.07, 0.66, 0.78, 3)),
    ((-0.22, -0.01, 0.0, 0.62, 4), (0.01, 0.22, 0.0, 0.62, 5), (-0.28, 0.28, 0.62, 1.3, 1), (-0.3, 0.3, 0.92, 1.18, 1), (-0.22, 0.22, 1.3, 1.78, 3), (-0.05, 0.05, 1.42, 1.62, 2)),
    ((-0.46, 0.46, 0.0, 0.92, 1), (-0.32, 0.32, 0.14, 0.78, 2), (-0.27, -0.1, 0.5, 0.66, 3), (0.1, 0.27, 0.5, 0.66, 3), (-0.12, 0.12, 0.2, 0.3, 3)),
)
PAL = PAL + ((c565(150, 150, 152), c565(196, 196, 198), c565(214, 214, 216), c565(70, 70, 74)),
             (c565(96, 68, 48), c565(122, 94, 66), c565(186, 134, 98), c565(222, 176, 138)),
             (c565(60, 150, 56), c565(92, 200, 84), c565(130, 232, 118), c565(28, 80, 28)))
RDP = (c565(150, 25, 25), c565(210, 45, 40), c565(240, 85, 75), c565(190, 35, 35))
ARC = c565(210, 190, 130)
ARS = c565(200, 150, 70)
ARL = c565(250, 240, 200)
FBA = c565(255, 120, 20)
FBL = c565(255, 235, 100)

def project(g, x, y, z):
    ex, ey, ez, fx, fy, fz, rx, _, rz, ux, uy, uz = g.cam
    rx_ = x - ex
    ry_ = y - ey
    rz_ = z - ez
    zc = rx_ * fx + ry_ * fy + rz_ * fz
    if zc < 0.4:
        return None
    xc = rx_ * rx + rz_ * rz
    yc = rx_ * ux + ry_ * uy + rz_ * uz
    RW = g.RW
    px = RW / 2.0 * (1 + xc / (zc * g.tw))
    py = RW / 2.0 * (1 - yc / (zc * g.th))
    return px, py, zc, RW / 2.0 / (g.tw * zc)

def draw_sprites(g, F):
    S = g.S
    W = g.W
    g.F128 = F
    fr = g.frame * 0.42
    for m in g.mobs:
        p = project(g, m[1], m[2], m[3])
        if not p:
            continue
        px, py, zc, ppb = p
        dp = int(zc * 8)
        if dp > 250:
            continue
        t = m[0]
        pal = PAL[t]
        hurt = m[10] > 0
        fl = t == 2 and m[5] > 0 and (int(m[5] * 8) & 1)
        if len(m) < 24:
            ext(m)
        sq = 1.0
        sx = 1.0
        if m[12] >= 0:
            sq = m[12] / 0.3
            if sq < 0.08:
                sq = 0.08
            sx = 1.0 + (1.0 - sq) * 0.5
        elif m[16] < 0.4:
            sq = 0.3 + 1.75 * m[16]
            sx = 1.0 + (1.0 - sq) * 0.4
        elif m[17] > 0:
            sq = 1.0 - m[17]
            sx = 1.0 + m[17]
        elif m[7] > 1.0:
            j = m[7] if m[7] < 8.0 else 8.0
            sq = 1.0 + j * 0.02
            sx = 1.0 - j * 0.012
        elif t == 2 and m[5] > 0:
            sq = sx = 1.0 + m[5] * 0.23
        mvg = m[11]
        ph = math.sin(m[23] * 3.0 + m[1] * 0.7) if mvg else math.sin(fr + m[1] * 2.3 + m[3])
        # facing: seen from the side a mob is narrower and leans toward where it looks
        wb = 1.0
        lat = 0.0
        if m[21] != 0.0 or m[22] != 0.0:
            tx = g.cam[0] - m[1]
            tz = g.cam[2] - m[3]
            tn = math.sqrt(tx * tx + tz * tz) + 0.001
            hn = math.sqrt(m[21] * m[21] + m[22] * m[22]) + 0.001
            fc = (m[21] * tx + m[22] * tz) / (tn * hn)
            lat = (m[21] * g.cam[6] + m[22] * g.cam[8]) / hn
            wb = 0.7 + 0.3 * abs(fc)
        sx *= wb
        if mvg == 0.0:
            sq *= 1.0 + 0.025 * math.sin(g.frame * 0.12 + m[1] * 3.0)
        bob = abs(ph) * 0.07 * mvg
        for (x0, x1, y0, y1, c) in SH[t]:
            ya = 0.0
            if c == 4:
                ya = (ph if ph > 0 else 0.0) * 0.2 * mvg
            elif c == 5:
                ya = (-ph if ph < 0 else 0.0) * 0.2 * mvg
            elif c == 2 and t == 0:
                ya = ph * 0.09 + 0.02 + (0.14 if m[19] else 0.0)
                if m[8] > 0.5:
                    ya += (m[8] - 0.5) * 0.5
            elif c == 2 and (t == 1 or t == 10):
                if m[6] < 0.6:
                    ya = 0.12 + (0.6 - m[6]) * 0.3
            elif c == 3 and t in (3, 4, 5) and mvg == 0.0:
                u = math.sin(g.frame * 0.05 + m[1] * 5.0)
                if u > 0.6:
                    ya = -0.14 * (u - 0.6) * 2.5
            elif c > 0:
                ya = bob
            if c == 6:
                col = ARC
            elif c > 3:
                col = pal[0]
            else:
                col = pal[c]
            if hurt:
                col = RDP[c if c < 4 else 0]
            elif fl:
                col = 0xFFFF
            lo = lat * 0.12 * y0
            K[0] = int(px + (x0 * sx + lo) * ppb)
            K[2] = int(px + (x1 * sx + lo) * ppb) + 1
            K[1] = int(py - (y1 + ya) * sq * ppb)
            K[3] = int(py - (y0 + ya) * sq * ppb) + 1
            K[4] = dp
            K[5] = col
            R.rect_d(S, W, F, K)
    ex, ey, ez, fx, fy, fz = g.cam[0:6]
    bl = 9.0
    bi = None
    fr = g.frame
    nic = 0
    for it in g.items:
        rx = it[0] - ex
        ry = it[1] + 0.25 - ey
        rz = it[2] - ez
        t = rx * fx + ry * fy + rz * fz
        if 0.3 < t < 6.0:
            l2 = rx * rx + ry * ry + rz * rz - t * t
            if l2 < 0.6 + 0.12 * t * t and l2 < bl:
                bl = l2
                bi = it
        p = project(g, it[0], it[1] + 0.25 + 0.08 * math.sin(it[8] * 4.0), it[2])
        if not p:
            continue
        sz = p[3] * 0.36 + 1.0
        if it[8] > 170.0 and (fr >> 2) & 1:
            continue
        if it[9] > 0:
            sz *= 1.0 - it[9] * 4.0
            if sz < 0.5:
                continue
        dp = int(p[2] * 8) - 3
        c = icol(g, it[6])
        w = sz * (0.3 + 0.7 * abs(math.cos(it[8] * 3.2)))
        x0 = int(p[0] - w)
        x1 = int(p[0] + w) + 1
        y0 = int(p[1] - sz)
        y1 = int(p[1] + sz) + 1
        if it[9] <= 0:
            q = project(g, it[0], it[1], it[2])
            if q:
                K[0] = int(q[0] - sz * 0.8)
                K[2] = int(q[0] + sz * 0.8) + 1
                K[1] = int(q[1])
                K[3] = K[1] + 1
                K[4] = dp + 2
                K[5] = 0x2104
                R.rect_d(S, W, F, K)
        if it[8] < 0 and (fr >> 1) & 1:
            c = 0xFFFF
        n = it[7]
        if sz >= 3.4 and nic < 3 and it[6] < 232:
            nic += 1
            cg = ic8(g, it[6])
            cw = (x1 - x0) / 8.0
            ch = (y1 - y0) / 8.0
            blink = it[8] < 0 and (fr >> 1) & 1
            for q in range(0, len(cg), 4):
                K[0] = x0 + int(cg[q + 1] * cw)
                K[2] = x0 + int(cg[q + 2] * cw + 0.99)
                K[1] = y0 + int(cg[q] * ch)
                K[3] = y0 + int((cg[q] + 1) * ch + 0.99)
                K[4] = dp - 1
                K[5] = 0xFFFF if blink else cg[q + 3]
                R.rect_d(S, W, F, K)
            if ((fr + int(it[0] * 7.0)) & 31) < 3:
                K[0] = int(p[0] + sz)
                K[2] = K[0] + 1
                K[1] = int(p[1] - sz * 1.3)
                K[3] = K[1] + 1
                K[4] = dp - 4
                K[5] = 0xFFFF
                R.rect_d(S, W, F, K)
            continue
        for k in range(2 if n >= 16 else (1 if n > 1 else 0), -1, -1):
            K[0] = x0 + k - 1
            K[2] = x1 + k + 1
            K[1] = y0 - k - 1
            K[3] = y1 - k + 1
            K[4] = dp + k
            K[5] = (c >> 1) & 0x7BEF
            R.rect_d(S, W, F, K)
            K[0] = x0 + k
            K[2] = x1 + k
            K[1] = y0 - k
            K[3] = y1 - k
            K[4] = dp + k - 1
            K[5] = c
            R.rect_d(S, W, F, K)
        if sz > 1.6:
            K[0] = x0 + 1
            K[2] = K[0] + 1
            K[1] = y0 + 1
            K[3] = K[1] + 1
            K[4] = dp - 2
            K[5] = ((c >> 1) & 0x7BEF) + 0x7BEF
            R.rect_d(S, W, F, K)
        if ((fr + int(it[0] * 7.0)) & 31) < 3:
            K[0] = int(p[0] + sz)
            K[2] = K[0] + 1
            K[1] = int(p[1] - sz * 1.6)
            K[3] = K[1] + 1
            K[4] = dp - 4
            K[5] = 0xFFFF
            R.rect_d(S, W, F, K)
    if bi:
        k = bi[6] * 256 + bi[7]
        if k != g.itk:
            g.itk = k
            g.itl = "%d %s" % (bi[7], D.NAMES[bi[6]].upper())
            g.iti = bi[6]
    elif g.itk:
        g.itk = 0
        g.itl = ""
        g.iti = 0
    for a in g.arrows:
        p = pj(g, a[0], a[1], a[2])
        q = pj(g, a[0] - a[3] * 0.11, a[1] - a[4] * 0.11, a[2] - a[5] * 0.11)
        c1 = FBA if a[7] == 3 else ARS
        c2 = FBL if a[7] == 3 else ARL
        seg(g, p, q, c1, 14)
        seg(g, p, q, c2, 14, 1)
        seg(g, p, q, c1, 14, 2)
        seg(g, p, p, 0xFFFF, 14, 0)
    for a in g.parts:
        p = project(g, a[0], a[1], a[2])
        if not p:
            continue
        K[0] = int(p[0])
        K[1] = int(p[1])
        K[2] = K[0] + 1
        K[3] = K[1] + 1
        if p[2] < 3.5:
            K[2] += 1
            K[3] += 1
        K[4] = int(p[2] * 8) - 2
        K[5] = a[7]
        R.rect_d(S, W, F, K)

def parts_step(g, dt):
    for a in g.parts[:]:
        a[6] -= dt
        a[4] -= 14.0 * dt
        a[0] += a[3] * dt
        a[1] += a[4] * dt
        a[2] += a[5] * dt
        if a[6] <= 0 or D.SOLID[g.get(int(math.floor(a[0])), int(math.floor(a[1])), int(math.floor(a[2])))]:
            g.parts.remove(a)

EDG = ((0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7))
CR = ((0.5, 0.5, 0.35, 0.3), (0.35, 0.3, 0.2, 0.35), (0.5, 0.5, 0.7, 0.6), (0.7, 0.6, 0.85, 0.55),
      (0.35, 0.3, 0.4, 0.1), (0.7, 0.6, 0.65, 0.85), (0.2, 0.35, 0.1, 0.55), (0.5, 0.5, 0.45, 0.75),
      (0.85, 0.55, 0.95, 0.4), (0.4, 0.1, 0.6, 0.05), (0.65, 0.85, 0.8, 0.95), (0.2, 0.35, 0.3, 0.6))

def pj(g, x, y, z):
    ex, ey, ez, fx, fy, fz, rx, _, rz, ux, uy, uz = g.cam
    a = x - ex
    b = y - ey
    c = z - ez
    return (a * rx + c * rz, a * ux + b * uy + c * uz, a * fx + b * fy + c * fz)

def seg(g, p, q, col, bias, o=0):
    pz = p[2]
    qz = q[2]
    if pz < 0.3:
        if qz < 0.3:
            return
        f = (0.3 - pz) / (qz - pz)
        p = (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, 0.3)
    elif qz < 0.3:
        f = (0.3 - qz) / (pz - qz)
        q = (q[0] + (p[0] - q[0]) * f, q[1] + (p[1] - q[1]) * f, 0.3)
    x0 = int(64 * (1 + p[0] / (p[2] * 0.78))) + o
    y0 = int(64 * (1 - p[1] / (p[2] * 0.78))) + o
    x1 = int(64 * (1 + q[0] / (q[2] * 0.78))) + o
    y1 = int(64 * (1 - q[1] / (q[2] * 0.78))) + o
    if (x0 < 0 and x1 < 0) or (x0 > 127 and x1 > 127) or (y0 < 0 and y1 < 0) or (y0 > 127 and y1 > 127):
        return
    dx = x1 - x0
    dy = y1 - y0
    n = abs(dx) if abs(dx) > abs(dy) else abs(dy)
    if n > 600:
        return
    if n < 1:
        n = 1
    k = KL
    k[0] = x0
    k[1] = y0
    k[2] = dx
    k[3] = dy
    k[4] = int(p[2] * 8)
    k[5] = int(q[2] * 8) - k[4]
    k[6] = 65536 // n
    k[7] = n
    k[8] = col
    k[9] = bias
    R.line_d(g.S, g.W, g.F128, k)

def draw_target(g, F):
    tg = g.tg
    h = g.held()
    if g.lq and D.PLACE[h] and h < 112 and not (g.brk is not None and g.brk_t > 0):
        tg = g.lq
    if not tg or g.cam is None:
        return
    g.F128 = F
    x, y, z, nx, ny, nz, b = tg
    br = g.brk is not None and g.brk_t > 0
    P = []
    for a in (0, 1):
        for c in (0, 1):
            for d in (0, 1):
                P.append(pj(g, x + a, y + c, z + d))
    col = 0xFFE0 if br else 0xFFFF
    for (i, j) in EDG:
        seg(g, P[i], P[j], 0x2104, 8, 1)
    for (i, j) in EDG:
        seg(g, P[i], P[j], col, 8)
    if not br:
        fs = []
        for k in range(8):
            a = k >> 2
            c = (k >> 1) & 1
            d = k & 1
            if (nx and a == (1 if nx > 0 else 0)) or (ny and c == (1 if ny > 0 else 0)) or (nz and d == (1 if nz > 0 else 0)):
                fs.append(k)
        for (i, j) in EDG:
            if i in fs and j in fs:
                seg(g, P[i], P[j], 0x07FF, 8)
    if br and g.brk_need > 0:
        f = g.brk_t / g.brk_need
        n = 1 + int(f * (len(CR) - 1))
        if nx:
            o = x + (1 if nx > 0 else 0)
            c0 = pj(g, o, y, z)
            c1 = pj(g, o, y, z + 1)
            c2 = pj(g, o, y + 1, z)
        elif ny:
            o = y + (1 if ny > 0 else 0)
            c0 = pj(g, x, o, z)
            c1 = pj(g, x + 1, o, z)
            c2 = pj(g, x, o, z + 1)
        else:
            o = z + (1 if nz > 0 else 0)
            c0 = pj(g, x, y, o)
            c1 = pj(g, x + 1, y, o)
            c2 = pj(g, x, y + 1, o)
        du = (c1[0] - c0[0], c1[1] - c0[1], c1[2] - c0[2])
        dv = (c2[0] - c0[0], c2[1] - c0[1], c2[2] - c0[2])
        for k in range(n):
            u0, v0, u1, v1 = CR[k]
            a = (c0[0] + du[0] * u0 + dv[0] * v0, c0[1] + du[1] * u0 + dv[1] * v0, c0[2] + du[2] * u0 + dv[2] * v0)
            c = (c0[0] + du[0] * u1 + dv[0] * v1, c0[1] + du[1] * u1 + dv[1] * v1, c0[2] + du[2] * u1 + dv[2] * v1)
            seg(g, a, c, 0x2104, 4)

def draw_weather(g, F):
    if g.bolt > 0 and g.wl > 1.0:
        x = g.bx
        y = 0
        k = 0
        while y < 84:
            h = 10 + ((k * 7) & 7)
            R.fill(F, x | (y << 8), 2 | (h << 8), 0xFFFF)
            y += h
            x += ((k * 5) % 11) - 5
            k += 1
    if g.wl < 0.3:
        return
    x = int(g.px)
    z = int(g.pz)
    y = int(g.py + 2)
    for yy in range(y, min(g.SY, y + 12)):
        if D.SOLID[g.get(x, yy, z)]:
            return
    f = g.frame
    for i in range(18 if g.wl < 1.5 else 32):
        R.fill(F, ((i * 53 + f * 3) % 128) | (((i * 37 + f * (7 + (i & 3))) % 118) << 8), 1 | (4 << 8), 0xAEDF)

def step(g, dt):
    if g.boom:
        b = g.boom
        g.boom = None
        explode(g, b[0], b[1], b[2], 5)
    timers_step(g, dt)
    g.t_fluid += dt
    if g.fcur:
        fluid_work(g, 3)
    elif g.t_fluid > 0.5:
        g.t_fluid = 0.0
        g.t_lava += 1
        lt = g.dim == 1 or g.t_lava >= 6
        if lt:
            g.t_lava = 0
        fluid_begin(g, lt)
    g.t_fall += dt
    if g.t_fall > 0.1:
        g.t_fall = 0.0
        fall_step(g)
    g.rs_t += dt
    if g.rs_t > 0.12:
        g.rs_t = 0.0
        if g.rs_dirty or g.rsset:
            if g.rs_dirty or (g.frame & 7) == 0:
                rs_tick(g)
    furnace_step(g, dt)
    g.t_mob += dt
    if g.t_mob > (1.2 if g.dim else 2.5):
        g.t_mob = 0.0
        spawn_mob(g)
        spawn_pig(g)
        spawn_nether(g)
    mob_step(g, dt)
    items_step(g, dt)
    arrow_step(g, dt)
    parts_step(g, dt)
