# ThumbyCraft Nether generator. Loaded only while a Nether is being made.
import math
import tc_base as D
from tc_gen import hh, vn, Rnd, setp
from tc_gst import _free, _fort

LOOT = D.LOOT
floor = math.floor
sin = math.sin
cos = math.cos

def _nhut(setb, x0, z0, f, R):
    for dx in range(4):
        for dz in range(4):
            edge = dx in (0, 3) or dz in (0, 3)
            setb(x0 + dx, f, z0 + dz, 8)
            for y in range(f + 1, f + 3):
                setb(x0 + dx, y, z0 + dz, 8 if edge else 0)
            setb(x0 + dx, f + 3, z0 + dz, 8)
    side = R.r(4)
    mx = (1, 1, 0, 3)[side]
    mz = (0, 3, 1, 1)[side]
    setb(x0 + mx, f + 1, z0 + mz, 0)
    setb(x0 + mx, f + 2, z0 + mz, 0)
    setb(x0 + 1, f + 1, z0 + 1, 102)
    setb(x0 + 2, f + 1, z0 + 2, 25)
    LOOT.append((x0 + 2, f + 1, z0 + 2, 2))

def _nshrine(setb, x0, z0, f):
    for dx in range(3):
        for dz in range(3):
            setb(x0 + dx, f, z0 + dz, 92)
    for y in range(f + 1, f + 3):
        setb(x0 + 1, y, z0 + 1, 92)
    setb(x0 + 1, f + 3, z0 + 1, 102)
    setb(x0, f + 1, z0, 102)
    setb(x0 + 2, f + 1, z0 + 2, 102)
    setb(x0 + 2, f + 1, z0, 27)
    setb(x0, f + 1, z0 + 2, 27)

def _nruin(setb, x0, z0, f, R):
    for zz in range(4):
        for yy in range(5):
            if (zz in (0, 3) or yy in (0, 4)) and (R.r(4) or yy == 0):
                setb(x0 + 1, f + yy, z0 + zz, 92)
    setb(x0, f + 1, z0, 25)
    LOOT.append((x0, f + 1, z0, 2))

def _nlamp(setb, x0, z0, f, R):
    h = 3 + R.r(3)
    for y in range(f, f + h):
        setb(x0, y, z0, 101)
    setb(x0, f + h, z0, 102)

def gen_nether(W, SX, SY, SZ, seed, prog=None):
    setp(SX, SZ)
    """netherrack caves with a lava sea. returns (spawn cell, portal pos)"""
    del LOOT[:]
    R = Rnd(seed + 99)
    top = SY - 3
    fb = SY // 6 + 1
    hmax = max(fb + 3, top - 9)
    amp = hmax - fb
    lv = fb
    if D.SCR and len(D.SCR[0]) >= SX * SZ:
        fh, ch = D.SCR
    else:
        fh = bytearray(SX * SZ)
        ch = bytearray(SX * SZ)
    for x in range(SX):
        if prog and (x & 3) == 0:
            prog(x * 60 // SX)
        for z in range(SZ):
            t = (vn(x, z, 22, seed + 3) * 6 + vn(x, z, 11, seed + 4) * 3 + vn(x, z, 5, seed + 5)) // 10
            t = (t - 230) * 3 // 2
            if t < 0:
                t = 0
            if t > 1023:
                t = 1023
            f = fb + ((t * (amp + 1)) >> 10)
            r = vn(x, z, 26, seed + 7) - 512
            if r < 0:
                r = -r
            if r < 40:
                f = min(f, lv - 1 - ((40 - r) >> 4))
            if vn(x, z, 30, seed + 9) < 110:
                f -= 2
            if f < 2:
                f = 2
            if f > hmax:
                f = hmax
            c = top - ((vn(x, z, 18, seed + 8) * 6) >> 10) - ((vn(x, z, 7, seed + 10) * 3) >> 10)
            if c < f + 8:
                c = f + 8
            if c > top:
                c = top
            fh[x * SZ + z] = f
            ch[x * SZ + z] = c
            col = bytearray(SY)
            for y in range(SY):
                if y < f or y > c:
                    col[y] = 101
                elif y <= lv:
                    col[y] = 91
            W[(x * SZ + z) * SY:(x * SZ + z) * SY + SY] = col

    def setb(x, y, z, v):
        if 0 <= x < SX and 0 <= z < SZ and 0 <= y < SY:
            W[(x * SZ + z) * SY + y] = v
    for x in range(SX):
        for z in range(SZ):
            setb(x, SY - 1, z, 122)
            setb(x, 0, z, 122)
            if R.r(3) == 0:
                setb(x, SY - 2, z, 122)
            if R.r(4) == 0:
                setb(x, 1, z, 122)
    for k in range(SX * SZ // 30):
        x = 1 + R.r(SX - 2)
        z = 1 + R.r(SZ - 2)
        c = ch[x * SZ + z]
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if R.r(3):
                    setb(x + dx, c, z + dz, 102)
                    if not dx and not dz:
                        setb(x, c - 1, z, 102)
    for k in range(SX * SZ // 150):
        x = 1 + R.r(SX - 2)
        z = 1 + R.r(SZ - 2)
        for y in range(fh[x * SZ + z], ch[x * SZ + z] + 1):
            setb(x, y, z, 101)
    if prog:
        prog(70)
    px = SX // 2
    pz = SZ // 2
    cands = []
    for cx in range(11, SX - 13, 4):
        for cz in range(10, SZ - 15, 4):
            wet = 0
            lo = 99
            hi = 0
            cl = 99
            for dx in range(-6, 7):
                for dz in range(-5, 10):
                    a = (cx + dx) * SZ + cz + dz
                    if fh[a] <= lv:
                        wet += 1
                    if -3 <= dx <= 3 and -2 <= dz <= 5:
                        lo = min(lo, fh[a])
                        hi = max(hi, fh[a])
                        cl = min(cl, ch[a])
            d = hi - lo - 3
            sc = wet * 40 + (d if d > 0 else -d) * 5
            if cl - hi < 9:
                sc += 100
            cands.append((sc, cx, cz))
    if cands:
        best = min(cands)[0]
        good = [c for c in cands if c[0] <= best + 20]
        pick = good[R.r(len(good))]
        px = pick[1]
        pz = pick[2]
    used = [(px - 10, pz - 9, 20)]
    for k in range(SX * SZ // 45):
        x = 1 + R.r(SX - 2)
        z = 1 + R.r(SZ - 2)
        if abs(x - px) < 12 and -12 < z - pz < 14:
            continue
        c = ch[x * SZ + z]
        for y in range(c, max(fh[x * SZ + z] + 5, c - 2 - R.r(4)), -1):
            setb(x, y, z, 101)
    for k in range(SX * SZ // 420 + 1):
        x = 2 + R.r(SX - 4)
        z = 2 + R.r(SZ - 4)
        if abs(x - px) < 24 and -24 < z - pz < 26:
            continue
        c = ch[x * SZ + z]
        f = fh[x * SZ + z]
        if c - f > 14 or f <= lv:
            continue
        for y in range(f, c + 2):
            setb(x, y, z, 91)
    want = SX * SZ // 1000 + 1
    for tries in range(want * 10):
        if want <= 0:
            break
        x0 = 4 + R.r(SX - 15)
        z0 = 4 + R.r(SZ - 15)
        if not _free(used, x0, z0, 7):
            continue
        f = 0
        lo = 99
        cm = 99
        for dx in (0, 3, 6):
            for dz in (0, 3, 6):
                v = fh[(x0 + dx) * SZ + z0 + dz]
                f = max(f, v)
                lo = min(lo, v)
                cm = min(cm, ch[(x0 + dx) * SZ + z0 + dz])
        if f < lv + 1:
            f = lv + 1
        if f - lo > 5 or cm - f < 9:
            continue
        for dx in range(7):
            for dz in range(7):
                for y in range(fh[(x0 + dx) * SZ + z0 + dz], f):
                    setb(x0 + dx, y, z0 + dz, 101)
                for y in range(f + 1, f + 7):
                    setb(x0 + dx, y, z0 + dz, 0)
        _fort(setb, x0, z0, f)
        used.append((x0, z0, 7))
        want -= 1
    want = SX * SZ // 380 + 3
    for tries in range(want * 14):
        if want <= 0:
            break
        x0 = 4 + R.r(SX - 11)
        z0 = 4 + R.r(SZ - 11)
        if not _free(used, x0, z0, 4):
            continue
        f = 0
        lo = 99
        cm = 99
        for dx in (0, 3):
            for dz in (0, 3):
                v = fh[(x0 + dx) * SZ + z0 + dz]
                f = max(f, v)
                lo = min(lo, v)
                cm = min(cm, ch[(x0 + dx) * SZ + z0 + dz])
        if f < lv + 1:
            f = lv + 1
        if f - lo > 3 or cm - f < 7:
            continue
        for dx in range(4):
            for dz in range(4):
                for y in range(fh[(x0 + dx) * SZ + z0 + dz], f):
                    setb(x0 + dx, y, z0 + dz, 101)
                for y in range(f + 1, f + 6):
                    setb(x0 + dx, y, z0 + dz, 0)
        k = want & 3
        if k == 0:
            _nhut(setb, x0, z0, f, R)
        elif k == 1:
            _nshrine(setb, x0, z0, f)
        elif k == 2:
            _nruin(setb, x0, z0, f, R)
        else:
            _nlamp(setb, x0 + 1, z0 + 1, f, R)
        used.append((x0, z0, 4))
        want -= 1
    if prog:
        prog(80)
    tot = 0
    for dx in range(-3, 4):
        for dz in range(-2, 6):
            tot += fh[(px + dx) * SZ + pz + dz]
    pf = tot // 56
    if pf < lv + 2:
        pf = lv + 2
    for dx in range(-11, 12):
        for dz in range(-10, 14):
            a = px + dx
            c = pz + dz
            if not (0 < a < SX - 1 and 0 < c < SZ - 1):
                continue
            ex = 0
            if dx < -3:
                ex = -3 - dx
            elif dx > 3:
                ex = dx - 3
            ez = 0
            if dz < -2:
                ez = -2 - dz
            elif dz > 5:
                ez = dz - 5
            d = max(ex, ez)
            nat = fh[a * SZ + c]
            tg = nat
            if tg > pf + d:
                tg = pf + d
            if tg < pf - d:
                tg = pf - d
            if tg < lv + 1:
                tg = lv + 1
            if d == 0:
                tg = pf
            cc = ch[a * SZ + c]
            if tg + 7 > cc:
                tg = max(lv + 1, cc - 7)
            if tg > nat:
                for y in range(nat, tg):
                    setb(a, y, c, 101)
            elif tg < nat:
                for y in range(tg, nat):
                    setb(a, y, c, 0)
            if d == 0:
                for y in range(pf, min(SY - 2, pf + 7)):
                    setb(a, y, c, 0)
            setb(a, tg - 1, c, 101)
    for zz in range(4):
        for yy in range(5):
            edge = zz in (0, 3) or yy in (0, 4)
            setb(px, pf - 1 + yy, pz + zz, 92 if edge else 95)
    if prog:
        prog(100)
    return (px - 1, pf, pz + 1), (px, pf, pz)
