# ThumbyCraft simulation part A: fluids, falling blocks, redstone, TNT, furnaces
VER = 18
import math
from array import array
import tc_base as D
import tc_base as R

DV = ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0))
SMELT = {2: 140, 13: 15, 4: 10, 8: 1, 26: 30, 27: 31, 28: 32, 29: 33, 5: 11, 104: 105, 106: 107, 108: 109, 110: 111}
FUEL = {11: 40, 5: 15, 9: 10, 14: 5, 114: 300}
HP = (6.0, 5.0, 5.0, 5.0, 6.0, 5.0, 3.0, 5.0, 6.0, 5.0, 6.0, 8.0, 6.0, 5.0)
K = array("i", [0] * 8)
KL = array("i", [0] * 10)

def c565(r, g, b):
    return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)

def sx(g, i, w):
    x, y, z = g.xyz(i)
    g.set(x, y, z, w)

def ig(g, i):
    x, y, z = g.xyz(i)
    g.ignite(x, y, z)

def nb(g, i, d):
    x, y, z = g.xyz(i)
    v = DV[d]
    x = (x + v[0]) % g.SX
    y += v[1]
    z = (z + v[2]) % g.SZ
    if y < 1 or y >= g.SY:
        return -1
    return (x * g.SZ + z) * g.SY + y

LSRC = 4

def flevel(b):
    if b == 7:
        return 1, 8
    if 64 <= b <= 70:
        return 1, b - 63
    if b == 91:
        return 2, LSRC
    if 96 <= b <= 98:
        return 2, b - 95
    if 118 <= b <= 121:
        return 2, b - 114
    return 0, 0

def fid(f, lvl):
    if f == 1:
        return 7 if lvl >= 8 else 63 + lvl
    if lvl >= LSRC:
        return 91
    return 95 + lvl if lvl <= 3 else 114 + lvl

def passable(f, q):
    return q == 0 or q == 87 or flevel(q)[0] == f

def enter(g, f, q, nl, x, y, z):
    if q != 0 and q != 87:
        fo, lq = flevel(q)
        if fo == f:
            if lq >= nl:
                return None
        elif fo:
            return 92 if (f == 1 and q == 91) else 8
        else:
            return None
    if f == 2:
        for v in DV[0:5]:
            if flevel(g.get(x + v[0], y + v[1], z + v[2]))[0] == 1:
                return 8
    return fid(f, nl)

def hole_dist(g, f, x, y, z, k, maxd):
    v = DV[k]
    for j in range(1, maxd + 1):
        a = x + v[0] * j
        c = z + v[2] * j
        if not passable(f, g.get(a, y, c)):
            return 99
        bb = g.get(a, y - 1, c)
        if bb == 0 or bb == 87 or flevel(bb)[0] == f:
            return j
    return 99

def fluid_begin(g, lava_tick):
    global LSRC
    LSRC = 8 if g.dim else 4
    cur = []
    for i in list(g.fq):
        f = flevel(g.W[i])[0]
        if not f:
            g.fq.discard(i)
            continue
        if f == 2:
            x, y, z = g.xyz(i)
            wet = False
            for v in DV:
                q = g.get(x + v[0], y + v[1], z + v[2])
                if q == 57:
                    g.ignite(x + v[0], y + v[1], z + v[2])
                elif v[1] >= 0 and flevel(q)[0] == 1:
                    wet = True
            if wet:
                g.fq.discard(i)
                g.set(x, y, z, 92 if g.W[i] == 91 else 8)
                continue
            if not lava_tick:
                continue
        if len(cur) < 40:
            cur.append(i)
    g.fcur = cur

def fluid_work(g, n):
    global LSRC
    LSRC = 8 if g.dim else 4
    while g.fcur and n > 0:
        i = g.fcur.pop()
        n -= 1
        b = g.W[i]
        f, L = flevel(b)
        if not f:
            continue
        g.fq.discard(i)
        x, y, z = g.xyz(i)
        maxl = 7 if f == 1 else LSRC - 1
        src = 8 if f == 1 else LSRC
        if L < src:
            if f == 1:
                ns = 0
                for v in DV[0:4]:
                    if g.get(x + v[0], y, z + v[2]) == 7:
                        ns += 1
                if ns >= 2:
                    bb = g.get(x, y - 1, z)
                    if bb == 7 or D.SOLID[bb]:
                        g.set(x, y, z, 7)
                        continue
            ff, la = flevel(g.get(x, y + 1, z))
            sup = 0
            if ff == f:
                sup = maxl
            else:
                for v in DV[0:4]:
                    ff, ln = flevel(g.get(x + v[0], y, z + v[2]))
                    if ff == f and ln - 1 > sup:
                        sup = ln - 1
            if sup < L:
                g.set(x, y, z, 0 if L <= 1 else fid(f, L - 1))
                continue
            if sup > L:
                L = sup
                g.set(x, y, z, fid(f, L))
        if y > 1:
            bb = g.get(x, y - 1, z)
            r = enter(g, f, bb, maxl, x, y - 1, z)
            if r is not None:
                g.set(x, y - 1, z, r)
                if L < src:
                    continue
            elif L < src and flevel(bb)[0] == f:
                continue
        if L <= 1:
            continue
        nl = L - 1
        if nl > maxl:
            nl = maxl
        ds = [99, 99, 99, 99]
        rs = [None, None, None, None]
        best = 99
        for k in range(4):
            v = DV[k]
            a = x + v[0]
            c = z + v[2]
            q = g.get(a, y, c)
            r = enter(g, f, q, nl, a, y, c)
            if r is None and flevel(q)[0] != f:
                continue
            rs[k] = r
            bb = g.get(a, y - 1, c)
            if bb == 0 or bb == 87 or flevel(bb)[0] == f:
                ds[k] = 0
            else:
                ds[k] = hole_dist(g, f, a, y, c, k, 3 if (f == 1 or g.dim) else 1)
                if ds[k] < 99:
                    ds[k] += 1
            if ds[k] < best:
                best = ds[k]
        for k in range(4):
            if rs[k] is not None and (best == 99 or ds[k] == best):
                v = DV[k]
                g.set(x + v[0], y, z + v[2], rs[k])

def fall_step(g):
    n = 0
    while g.fall and n < 30:
        i = g.fall.pop()
        n += 1
        b = g.W[i]
        if b in (4, 93):
            x, y, z = g.xyz(i)
            if y > 1 and D.SOLID[g.get(x, y - 1, z)] == 0:
                g.set(x, y, z, 0)
                g.set(x, y - 1, z, b)

def explode(g, x, y, z, r=3):
    g.shake = 0.5
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if dx * dx + dy * dy + dz * dz <= r * r + 1:
                    b = g.get(x + dx, y + dy, z + dz)
                    if b == 0 or b == 92 or b == 95:
                        continue
                    if b == 57:
                        g.ignite(x + dx, y + dy, z + dz)
                        g.timers[g.idx(x + dx, y + dy, z + dz)] = 0.4
                    elif b != 58:
                        g.break_block(x + dx, y + dy, z + dz, 0, False)
    g.set(x, y, z, 0)
    d = math.sqrt((g.px - x - 0.5) ** 2 + (g.py + 1 - y) ** 2 + (g.pz - z - 0.5) ** 2)
    if d < r * 2.4:
        # deadly close up: next to the blast = dead, still hurts at range
        if d < r * 1.5:
            g.inv_t = 0.0
        g.hurt((1.0 - d / (r * 2.4)) * 60.0 + 4.0, "EXPLOSION")
        k = 10.0 / (d + 0.5)
        g.vx += (g.px - x - 0.5) / (d + 0.1) * k
        g.vz += (g.pz - z - 0.5) / (d + 0.1) * k
        g.vy += 6
    for it in g.items[:]:
        if (it[0] - x) ** 2 + (it[1] - y) ** 2 + (it[2] - z) ** 2 < (r * 2.0) ** 2:
            g.items.remove(it)
            if len(g.parts) < 40:
                g.parts.append([it[0], it[1] + 0.2, it[2], 0.0, 2.0, 0.0, 0.4, 0xFFE0])
    for m in g.mobs:
        dm = math.sqrt((m[1] - x) ** 2 + (m[2] - y) ** 2 + (m[3] - z) ** 2)
        if dm < r * 2.5:
            m[4] -= 60

def move_data(g, i0, i1):
    for dct in (g.meta, g.chests, g.furn):
        if i0 in dct:
            dct[i1] = dct.pop(i0)

def piston_extend(g, i):
    b = D.PB[g.W[i]]
    d = g.meta.get(i, 4)
    x, y, z = g.xyz(i)
    dx, dy, dz = DV[d]
    cx, cy, cz = x + dx, y + dy, z + dz
    chain = []
    while True:
        q = g.get(cx, cy, cz)
        if q == 0 or (D.RF[q] & 8) or q == 87 or q == 88:
            break
        if D.PB[q] in (92, 95, 55, 56, 83, 58) or len(chain) >= 12 or cy < 2 or cy >= g.SY - 1:
            return
        chain.append((cx, cy, cz, q))
        cx += dx
        cy += dy
        cz += dz
    for (a, bq, c, q) in reversed(chain):
        g.set(a + dx, bq + dy, c + dz, q)
        move_data(g, g.idx(a, bq, c), g.idx(a + dx, bq + dy, c + dz))
        g.set(a, bq, c, 0)
    ax, ay, az = x + dx, y + dy, z + dz
    g.set(ax, ay, az, 56, d | (8 if b == 82 else 0))
    g.meta[g.idx(ax, ay, az)] = d
    g.set(x, y, z, 55 if b == 54 else 83, d)
    g.meta[i] = d
    if abs(g.px - ax - 0.5) < 0.8 and abs(g.pz - az - 0.5) < 0.8 and g.py < ay + 1 and g.py + 1.7 > ay:
        g.px += dx * 1.0
        g.pz += dz * 1.0
        g.py += max(0, dy) * 1.2
        g.vy += dy * 6

def piston_retract(g, i):
    b = D.PB[g.W[i]]
    d = g.meta.get(i, 4)
    x, y, z = g.xyz(i)
    dx, dy, dz = DV[d]
    ax, ay, az = x + dx, y + dy, z + dz
    if D.PB[g.get(ax, ay, az)] == 56:
        g.set(ax, ay, az, 0)
        g.meta.pop(g.idx(ax, ay, az), None)
        if b == 83:
            fx, fy, fz = ax + dx, ay + dy, az + dz
            q = g.get(fx, fy, fz)
            if D.PB[q] not in (0, 92, 95, 55, 56, 83, 58) and not (D.RF[q] & 8):
                g.set(ax, ay, az, q)
                move_data(g, g.idx(fx, fy, fz), g.idx(ax, ay, az))
                g.set(fx, fy, fz, 0)
    g.set(x, y, z, 54 if b == 55 else 82, d)
    g.meta[i] = d

def dispense(g, i):
    ch = g.chests.get(i)
    if not ch:
        return
    for k in range(24):
        if ch[0][k] == 23:
            ch[1][k] -= 1
            if ch[1][k] == 0:
                ch[0][k] = 0
            x, y, z = g.xyz(i)
            v = DV[g.meta.get(i, 2)]
            g.arrows.append([x + 0.5 + v[0] * 0.7, y + 0.5 + v[1] * 0.7, z + 0.5 + v[2] * 0.7, v[0] * 18.0, v[1] * 18.0 + 2, v[2] * 18.0, 6.0, 1])
            return

def rs_tick(g):
    W = g.W
    g.rs_dirty = False
    P = set()
    PW = set()
    omni = set()
    outs = set()
    stack = []
    rsd = g.rsd
    pressed = set()
    pxi = g.idx(int(g.px), int(g.py + 0.1), int(g.pz))
    pressed.add(pxi)
    for m in g.mobs:
        pressed.add(g.idx(int(m[1]), int(m[2] + 0.1), int(m[3])))

    def power(c):
        if c < 0:
            return
        if W[c] == 46 or W[c] == 47:
            if c not in P:
                P.add(c)
                stack.append(c)
        else:
            PW.add(c)

    for i in g.rsset:
        b = D.PB[W[i]]
        if b in (45, 43, 79) or (b == 53 and i in pressed):
            omni.add(i)
            for d in range(6):
                power(nb(g, i, d))
        elif b in (74, 75):
            c = nb(g, i, g.meta.get(i, 0))
            if c >= 0:
                outs.add(c)
                power(c)
        elif b == 71:
            c = nb(g, i, g.meta.get(i, 0) ^ 1)
            if c >= 0:
                outs.add(c)
                power(c)
    while stack:
        w = stack.pop()
        for d in range(6):
            c = nb(g, w, d)
            if c >= 0:
                power(c)
        x, y, z = g.xyz(w)
        for d in range(4):
            v = DV[d]
            for dy in (-1, 1):
                q = g.get(x + v[0], y + dy, z + v[2])
                if q == 46 or q == 47:
                    c = g.idx(x + v[0], y + dy, z + v[2])
                    if c not in P:
                        P.add(c)
                        stack.append(c)
    pend = False
    for i in list(g.rsset):
        b = D.PB[W[i]]
        on = i in PW or i in outs
        if b == 46 or b == 47:
            w = 47 if i in P else 46
            if w != b:
                sx(g, i, w)
        elif b == 61 or b == 73:
            w = 73 if on else 61
            if w != b:
                sx(g, i, w)
        elif b == 57:
            if on:
                ig(g, i)
        elif b in (54, 82):
            if on:
                piston_extend(g, i)
        elif b in (55, 83):
            if not on:
                piston_retract(g, i)
        elif b == 76 or b == 77:
            if on and b == 76:
                sx(g, i, 77)
                dispense(g, i)
            elif not on and b == 77:
                sx(g, i, 76)
        elif b == 60 or b == 72:
            if on and not rsd.get(i):
                sx(g, i, 72)
                g.timers[i] = 0.3
            rsd[i] = 1 if on else 0
        elif b in (62, 74, 63, 75):
            d = g.meta.get(i, 0)
            back = nb(g, i, d ^ 1)
            inp = False
            if back >= 0:
                inp = back in P or back in omni or i in outs
            if b in (62, 74):
                want = 74 if not inp else 62
                if want != b:
                    sx(g, i, want)
                    pend = True
            else:
                want = 75 if inp else 63
                if want != b:
                    c = rsd.get(i, 0) + 1
                    if c >= 2:
                        sx(g, i, want)
                        rsd[i] = 0
                    else:
                        rsd[i] = c
                        pend = True
        elif b in (59, 71):
            d = g.meta.get(i, 0)
            c = nb(g, i, d)
            if c >= 0:
                last = rsd.get(i)
                if last is None:
                    rsd[i] = W[c]
                elif last != W[c]:
                    rsd[i] = W[c]
                    if b == 59:
                        sx(g, i, 71)
                        g.timers[i] = 0.25
                    pend = True
    if pend or any(W[i] == 53 for i in g.rsset):
        g.rs_dirty = True
    g.rs_P = P

def timers_step(g, dt):
    for i, t in list(g.timers.items()):
        t -= dt
        if t > 0:
            g.timers[i] = t
            continue
        del g.timers[i]
        b = g.W[i]
        x, y, z = g.xyz(i)
        if b == 58:
            explode(g, x, y, z, 5)
        elif b == 72:
            g.set(x, y, z, 60)
        elif b == 79:
            g.set(x, y, z, 78)
        elif b == 71:
            g.set(x, y, z, 59)
        g.rs_dirty = True

def furnace_step(g, dt):
    for i, f in g.furn.items():
        if f[6] > 0:
            f[6] -= dt
        inn = f[0]
        can = inn in SMELT and f[1] > 0 and (f[4] == 0 or f[4] == SMELT[inn]) and f[5] < 64
        if can and f[6] <= 0 and f[3] > 0 and f[2] in FUEL:
            f[6] = FUEL[f[2]]
            if f[2] == 114:
                f[2] = 112
            else:
                f[3] -= 1
                if f[3] == 0:
                    f[2] = 0
        if can and f[6] > 0:
            f[7] += dt
            if f[7] >= 3.0:
                f[7] = 0.0
                f[1] -= 1
                f[4] = SMELT[inn]
                f[5] += 1
                if f[1] == 0:
                    f[0] = 0
        else:
            f[7] = 0.0
