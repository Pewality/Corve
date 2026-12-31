# ThumbyCraft world generator (overworld). Loaded only while a world is being made.
import math
import gc
import tc_base as D
from tc_gst import structs, _free, _fort

LOOT = D.LOOT
floor = math.floor
sin = math.sin
cos = math.cos

def hh(x, y, s):
    n = (x * 1619 + y * 31337 + s * 6971) & 0x3FFFF
    n ^= (n << 5) & 0x3FFFF
    n = (n * 3571 + 7) & 0x3FFFF
    n ^= n >> 7
    return n & 1023

_PX = 64

_PZ = 64

def vn(x, z, c, s):
    nx = _PX // c
    nz = _PZ // c
    if nx < 2:
        nx = 2
    if nz < 2:
        nz = 2
    x %= _PX
    z %= _PZ
    u = x * nx
    v = z * nz
    gx = u // _PX
    gz = v // _PZ
    fx = (u - gx * _PX) * 256 // _PX
    fz = (v - gz * _PZ) * 256 // _PZ
    fx = (fx * fx * (768 - 2 * fx)) >> 16
    fz = (fz * fz * (768 - 2 * fz)) >> 16
    hx = (gx + 1) % nx
    hz = (gz + 1) % nz
    a = hh(gx, gz, s)
    b = hh(hx, gz, s)
    c2 = hh(gx, hz, s)
    d = hh(hx, hz, s)
    t = a + (((b - a) * fx) >> 8)
    u = c2 + (((d - c2) * fx) >> 8)
    return t + (((u - t) * fz) >> 8)

class Rnd:
    def __init__(self, s):
        self.s = ((s * 2654435 + 12345) & 0x3FFFFFFF) | 1

    def r(self, n):
        s = self.s
        s ^= (s & 0x1FFFF) << 13
        s ^= s >> 17
        s ^= (s & 0x1FFFFFF) << 5
        self.s = s
        return (s >> 4) % n

def gen(W, SX, SY, SZ, seed, prog=None):
    setp(SX, SZ)
    """Fill W (world part) and return (spawnx, spawny, spawnz, portal pos)."""
    sea = SY * 14 // 32
    del LOOT[:]
    R = Rnd(seed)
    if D.SCR and len(D.SCR[0]) >= SX * SZ:
        hts, bio = D.SCR
    else:
        hts = bytearray(SX * SZ)
        bio = bytearray(SX * SZ)
    bc = SX // 4 if SX >= 40 else 10
    sn = sea + SY // 4
    for x in range(SX):
        if prog and (x & 3) == 0:
            prog(x * 40 // SX)
        for z in range(SZ):
            n1 = vn(x, z, 24, seed)
            n2 = vn(x, z, 12, seed + 5)
            n3 = vn(x, z, 6, seed + 9)
            h = sea - (5 if SX >= 48 else 3) + ((n1 * (SY // 4) + n2 * (SY // 8) + n3 * (SY // 16)) >> 10) + 2
            tp = vn(x, z, bc, seed + 77)
            ms = vn(x, z, bc, seed + 31)
            mt = vn(x, z, bc, seed + 123)
            oc = vn(x, z, bc, seed + 55)
            b = 1
            if mt > 740 and tp < 780:
                b = 6
            elif tp < 300:
                b = 2
            elif tp > 640 and ms < 580:
                b = 3
            elif 380 < tp < 700 and ms > 650:
                b = 5
            elif ms > 560:
                b = 4
            if b == 1 or b == 3:
                h = sea + 2 + (((h - sea - 2) * 3) >> 2)
            if mt > 650:
                h += ((mt - 650) * (SY // 3)) >> 9
            elif oc > 700 and b != 6:
                h -= ((oc - 700) * (SY // 4)) >> 8
            if b == 5:
                h = sea - 1 + ((n3 * 3) >> 10)
            if h > SY - 8:
                h = SY - 8
            if h < 3:
                h = 3
            beach = h <= sea + 1 and b != 5
            if h < sea - 1 and b != 5:
                b = 7
            hts[x * SZ + z] = h
            bio[x * SZ + z] = b
            col = bytearray(SY)
            col[0] = 122
            lo = h - 3 if h > 4 else 1
            col[1:lo] = b'\x01' * (lo - 1)
            if hh(x, z, 77) < 420:
                col[1] = 122
                if hh(x, z, 78) < 220 and lo > 3:
                    col[2] = 122
            dsr = b == 3 or (beach and b != 6 and b != 2)
            for y in range(lo, h):
                col[y] = 1 if b == 6 else (85 if (b == 3 and y < h - 1) else (4 if dsr else 2))
            if b == 7:
                col[h] = 93 if hh(x, z, 79) < 380 else 4
            elif b == 6:
                col[h] = 84 if h >= sn else (93 if (beach or hh(x, z, 79) < 150) else 1)
            elif dsr:
                col[h] = 4
            elif b == 2:
                col[h] = 84
            else:
                col[h] = 3
            if h < sea:
                for y in range(h + 1, sea + 1):
                    col[y] = 7
                if b == 2 or (b == 7 and tp < 300):
                    col[sea] = 90
            i0 = (x * SZ + z) * SY
            W[i0:i0 + SY] = col
    if prog:
        prog(45)

    def getb(x, y, z):
        return W[(x * SZ + z) * SY + y]

    def setb(x, y, z, v):
        if 0 <= x < SX and 0 <= z < SZ and 0 <= y < SY:
            W[(x * SZ + z) * SY + y] = v

    CO = (4, 4, 3, 2, 0, -2, -3, -4, -4, -4, -3, -2, 0, 2, 3, 4)
    for k in range(SX * SZ // 55):
        x = R.r(SX) * 4
        z = R.r(SZ) * 4
        y = 3 + R.r(max(1, sea))
        a = R.r(16)
        for s in range(30 + R.r(40)):
            a = (a + R.r(3) - 1) & 15
            x += CO[a]
            z += CO[(a + 12) & 15]
            if R.r(4) == 0:
                y += R.r(3) - 1
            if y < 3:
                y = 3
            cx = x >> 2
            cz = z >> 2
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for dy in (0, 1, 2):
                        px = (cx + dx) % SX
                        pz = (cz + dz) % SZ
                        py = y + dy
                        if 2 <= py < SY - 2:
                            if (abs(dx) + abs(dz) < 2 or dy == 1) and getb(px, py, pz) in (1, 2, 3, 4, 85):
                                if py <= 3:
                                    setb(px, py, pz, 91)
                                elif py < int(hts[px * SZ + pz]) - 1:
                                    setb(px, py, pz, 0)
    if prog:
        prog(60)
    for oid, y0, y1, cnt, size in ((11, 3, 18, 60, 6), (13, 3, 14, 40, 5), (26, 3, 11, 18, 4), (27, 2, 8, 12, 3),
                                   (29, 2, 7, 14, 4), (28, 1, 5, 7, 3), (93, 4, 14, 14, 7)):
        n = cnt * SX * SZ // 4096 + 1
        for k in range(n):
            x = R.r(SX)
            z = R.r(SZ)
            y = y0 + R.r(max(1, y1 - y0))
            for s in range(size):
                if getb(x, y, z) == 1 and y < int(hts[x * SZ + z]) - 2:
                    setb(x, y, z, oid)
                x = (x + R.r(3) - 1) % SX
                z = (z + R.r(3) - 1) % SZ
                y = min(SY - 2, max(1, y + R.r(3) - 1))
    if prog:
        prog(75)
    TD = (0, 8, 3, 0, 90, 40, 14, 0)
    for x in range(2, SX - 2):
        for z in range(2, SZ - 2):
            h = hts[x * SZ + z]
            b = bio[x * SZ + z]
            t = getb(x, h, z)
            r = R.r(1000)
            if b == 3:
                if h > sea and t == 4 and r < 22 and getb(x, h + 1, z) == 0:
                    for k in range(1, 2 + R.r(3)):
                        setb(x, h + k, z, 86)
            elif b == 5 and h < sea and r < 130 and getb(x, sea, z) == 7:
                setb(x, sea + 1, z, 88)
            elif t in (3, 84, 2) and h > sea and r < TD[b] and h + 8 < SY:
                th = 4 + R.r(2) + (b == 4)
                for k in range(1, th + 1):
                    setb(x, h + k, z, 5)
                for dy in range(th - 1, th + 2):
                    rr = 2 if dy < th + 1 else 1
                    for dx in range(-rr, rr + 1):
                        for dz in range(-rr, rr + 1):
                            if (abs(dx) + abs(dz) < rr * 2 or R.r(3)) and getb(x + dx, h + dy, z + dz) == 0:
                                setb(x + dx, h + dy, z + dz, 6)
                setb(x, h + th, z, 5)
    if prog:
        prog(88)
    structs(setb, getb, hts, R, SX, SY, SZ, sea, bio)
    if prog:
        prog(92)
    px = SX * 3 // 4
    pz = SZ * 3 // 4
    gy = int(hts[px * SZ + pz])
    if gy <= sea:
        gy = sea + 1
    for dz in range(-2, 4):
        for dx in range(-2, 3):
            for dy in range(1, 7):
                setb(px + dx, gy + dy, pz + dz, 0)
            setb(px + dx, gy, pz + dz, 8)
    for zz in range(4):
        for yy in range(5):
            edge = zz in (0, 3) or yy in (0, 4)
            setb(px, gy + yy, pz + zz, 92 if edge else 95)
    for dz in (-2, 4):
        for dx in (-2, 3):
            setb(px + dx, gy + 1, pz + dz, 91)
    sx = SX // 2
    sz = SZ // 2
    best = None
    for rr in range(0, SX // 2 - 3):
        for dx in range(-rr, rr + 1):
            for dz in (-rr, rr):
                for (ax, az) in ((sx + dx, sz + dz), (sx + dz, sz + dx)):
                    if 2 <= ax < SX - 2 and 2 <= az < SZ - 2 and hts[ax * SZ + az] > sea + 1 and bio[ax * SZ + az] in (1, 2, 3, 4) and getb(ax, hts[ax * SZ + az] + 1, az) == 0:
                        best = (ax, hts[ax * SZ + az] + 1, az)
                        break
                if best:
                    break
            if best:
                break
        if best:
            break
    if not best:
        best = (sx, hts[sx * SZ + sz] + 1, sz)
        setb(best[0], best[1] - 1, best[2], 3)
    if prog:
        prog(100)
    gc.collect()
    return best, (px, gy + 1, pz + 1)

def setp(x, z):
    global _PX, _PZ
    _PX = x
    _PZ = z
