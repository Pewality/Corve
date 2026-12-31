import tc_base as D

LOOT = D.LOOT


def _house(setb, x0, z0, h, R):
    for dx in range(5):
        for dz in range(5):
            edge = dx in (0, 4) or dz in (0, 4)
            corner = dx in (0, 4) and dz in (0, 4)
            setb(x0 + dx, h, z0 + dz, 8 if edge else 9)
            for y in range(h + 1, h + 4):
                setb(x0 + dx, y, z0 + dz, (5 if corner else 9) if edge else 0)
            setb(x0 + dx, h + 4, z0 + dz, 9)
    side = R.r(4)
    for k in range(4):
        mx = (2, 2, 0, 4)[k]
        mz = (0, 4, 2, 2)[k]
        if k == side:
            setb(x0 + mx, h + 1, z0 + mz, 0)
            setb(x0 + mx, h + 2, z0 + mz, 0)
            setb(x0 + mx + (0, 0, -1, 1)[k], h, z0 + mz + (-1, 1, 0, 0)[k], 9)
        else:
            setb(x0 + mx, h + 2, z0 + mz, 10)
    setb(x0 + 1, h + 1, z0 + 1, 99)
    setb(x0 + 3, h + 1, z0 + 1, 12)
    setb(x0 + 3, h + 1, z0 + 3, 25)
    LOOT.append((x0 + 3, h + 1, z0 + 3, 0))

def _well(setb, x0, z0, h):
    for dx in range(3):
        for dz in range(3):
            c = dx == 1 and dz == 1
            setb(x0 + dx, h, z0 + dz, 7 if c else 8)
            if c:
                setb(x0 + dx, h - 1, z0 + dz, 7)
            for y in range(h + 1, h + 4):
                setb(x0 + dx, y, z0 + dz, 5 if (dx != 1 and dz != 1) and y < h + 4 else 0)
            setb(x0 + dx, h + 4, z0 + dz, 9)

def _tower(setb, x0, z0, h, R):
    for dx in range(5):
        for dz in range(5):
            edge = dx in (0, 4) or dz in (0, 4)
            setb(x0 + dx, h, z0 + dz, 8 if edge else 9)
            for y in range(h + 1, h + 10):
                setb(x0 + dx, y, z0 + dz, 8 if edge else 0)
    for k in range(4):
        mx = (2, 2, 0, 4)[k]
        mz = (0, 4, 2, 2)[k]
        for y in (h + 4, h + 7):
            setb(x0 + mx, y, z0 + mz, 10)
    setb(x0 + 1, h + 1, z0, 0)
    setb(x0 + 1, h + 2, z0, 0)
    ring = ((1, 1), (2, 1), (3, 1), (3, 2), (3, 3), (2, 3), (1, 3))
    for k in range(7):
        sx, sz = ring[k]
        for y in range(h + 1, h + 2 + k):
            setb(x0 + sx, y, z0 + sz, 8)
    setb(x0 + 3, h + 6, z0 + 2, 12)
    setb(x0 + 2, h + 1, z0 + 2, 25)
    LOOT.append((x0 + 2, h + 1, z0 + 2, 1))

def _fort(setb, x0, z0, f):
    for dx in range(7):
        for dz in range(7):
            edge = dx in (0, 6) or dz in (0, 6)
            corner = dx in (0, 6) and dz in (0, 6)
            setb(x0 + dx, f, z0 + dz, 8)
            for y in range(f + 1, f + 6):
                setb(x0 + dx, y, z0 + dz, (92 if corner else 8) if edge else 0)
            setb(x0 + dx, f + 5, z0 + dz, 8)
    for k in range(4):
        mx = (3, 3, 0, 6)[k]
        mz = (0, 6, 3, 3)[k]
        setb(x0 + mx, f + 3, z0 + mz, 0)
    setb(x0 + 3, f + 1, z0, 0)
    setb(x0 + 3, f + 2, z0, 0)
    setb(x0 + 3, f + 5, z0 + 3, 102)
    setb(x0 + 1, f + 1, z0 + 1, 102)
    setb(x0 + 5, f + 1, z0 + 5, 102)
    setb(x0 + 5, f + 1, z0 + 1, 25)
    LOOT.append((x0 + 5, f + 1, z0 + 1, 2))

def _village(setb, x0, z0, h, R):
    for d in range(15):
        setb(x0 + 7, h, z0 + d, 135)
        setb(x0 + d, h, z0 + 7, 135)
    _well(setb, x0 + 6, z0 + 6, h)
    for (ax, az) in ((1, 1), (9, 1), (1, 9), (9, 9)):
        _house(setb, x0 + ax, z0 + az, h, R)
        setb(x0 + ax + 1, h + 1, z0 + az + 3, 138)
        setb(x0 + ax + 1, h + 2, z0 + az + 3, 138)
        if R.r(2):
            for dx in range(5):
                for dz in range(5):
                    setb(x0 + ax + dx, h + 4, z0 + az + dz, 139)
    for (a, b) in ((7, 0), (7, 14), (0, 7), (14, 7)):
        setb(x0 + a, h + 1, z0 + b, 135)
        setb(x0 + a, h + 2, z0 + b, 12)
    for (a, b, y, v) in ((6, 3, 1, 139), (6, 3, 2, 139), (8, 3, 1, 142), (6, 11, 1, 141), (8, 11, 1, 139), (8, 11, 2, 141), (3, 6, 1, 139), (11, 8, 1, 141)):
        setb(x0 + a, h + y, z0 + b, v)

def _pyramid(setb, x0, z0, h, R):
    for lv in range(7):
        for dx in range(lv, 13 - lv):
            for dz in range(lv, 13 - lv):
                edge = dx in (lv, 12 - lv) or dz in (lv, 12 - lv)
                setb(x0 + dx, h + 1 + lv, z0 + dz, 137 if edge and lv % 2 else 136)
    for dx in range(4, 9):
        for dz in range(4, 9):
            for y in range(h + 1, h + 4):
                setb(x0 + dx, y, z0 + dz, 0)
            setb(x0 + dx, h, z0 + dz, 137 if dx in (4, 8) or dz in (4, 8) else 136)
    for dz in range(0, 5):
        setb(x0 + 6, h + 1, z0 + dz, 0)
        setb(x0 + 6, h + 2, z0 + dz, 0)
    setb(x0 + 6, h + 1, z0 + 6, 25)
    setb(x0 + 4, h + 1, z0 + 8, 25)
    setb(x0 + 8, h + 1, z0 + 8, 25)
    setb(x0 + 6, h + 3, z0 + 6, 102)
    setb(x0 + 6, h + 7, z0 + 6, 41)
    LOOT.append((x0 + 6, h + 1, z0 + 6, 3))
    LOOT.append((x0 + 4, h + 1, z0 + 8, 3))
    LOOT.append((x0 + 8, h + 1, z0 + 8, 4))

def _dungeon(setb, x0, y0, z0, R):
    for dx in range(7):
        for dz in range(7):
            for dy in range(5):
                wall = dx in (0, 6) or dz in (0, 6) or dy in (0, 4)
                setb(x0 + dx, y0 + dy, z0 + dz, (134 if R.r(2) else 8) if wall else 0)
    setb(x0 + 3, y0 + 1, z0 + 3, 25)
    setb(x0 + 1, y0 + 1, z0 + 1, 12)
    setb(x0 + 5, y0 + 1, z0 + 5, 12)
    LOOT.append((x0 + 3, y0 + 1, z0 + 3, 4))

def _free(used, x, z, w):
    for (a, b, c) in used:
        if x < a + c + 2 and a < x + w + 2 and z < b + c + 2 and b < z + w + 2:
            return False
    return True


def structs(setb, getb, hts, R, SX, SY, SZ, sea, bio):
    used = [(SX * 3 // 4 - 8, SZ * 3 // 4 - 8, 16)]
    def site(w, tol, ok):
        for k in range(500):
            x0 = 5 + R.r(SX - 10 - w)
            z0 = 5 + R.r(SZ - 10 - w)
            if not _free(used, x0, z0, w) or bio[(x0 + w // 2) * SZ + z0 + w // 2] not in ok:
                continue
            lo = 99
            hi = 0
            for dx in (0, w // 2, w - 1):
                for dz in (0, w // 2, w - 1):
                    v = hts[(x0 + dx) * SZ + z0 + dz]
                    lo = min(lo, v)
                    hi = max(hi, v)
            if lo > sea and hi - lo <= tol and hi + 9 < SY:
                for dx in range(-1, w + 1):
                    for dz in range(-1, w + 1):
                        for y in range(hi + 1, hi + 10):
                            setb(x0 + dx, y, z0 + dz, 0)
                        for y in range(int(hts[(x0 + dx) * SZ + z0 + dz]) + 1, hi + 1):
                            setb(x0 + dx, y, z0 + dz, 8)
                used.append((x0, z0, w))
                return x0, z0, hi
        return None
    if SX >= 40:
        for k in range(SX * SZ // 5000 + 1):
            s = site(15, 5, (1, 3))
            if s:
                _village(setb, s[0], s[1], s[2], R)
        s = site(13, 6, (3,))
        if s:
            _pyramid(setb, s[0], s[1], s[2], R)
    want = SX * SZ // 800 + 1
    for tries in range(want * 8):
        if want <= 0:
            break
        kind = R.r(10)
        w = 3 if kind in (5, 6) else 5
        x0 = 5 + R.r(SX - 10 - w)
        z0 = 5 + R.r(SZ - 10 - w)
        if not _free(used, x0, z0, w):
            continue
        lo = 99
        hi = 0
        for dx in (0, w - 1, w // 2):
            for dz in (0, w - 1, w // 2):
                v = hts[(x0 + dx) * SZ + z0 + dz]
                lo = min(lo, v)
                hi = max(hi, v)
        if lo <= sea + 1 or hi - lo > 2 or hi + 12 >= SY or bio[x0 * SZ + z0] in (5, 6, 7):
            continue
        for dx in range(-1, w + 1):
            for dz in range(-1, w + 1):
                for y in range(hi + 1, hi + 12):
                    setb(x0 + dx, y, z0 + dz, 0)
                for y in range(int(hts[(x0 + dx) * SZ + z0 + dz]) + 1, hi):
                    setb(x0 + dx, y, z0 + dz, 8)
        if kind < 5:
            _house(setb, x0, z0, hi, R)
        elif kind < 7:
            _well(setb, x0, z0, hi)
        else:
            if hi + 12 >= SY:
                continue
            _tower(setb, x0, z0, hi, R)
        used.append((x0, z0, w))
        want -= 1
    for k in range(SX * SZ // 1400 + 1):
        x0 = 3 + R.r(SX - 12)
        z0 = 3 + R.r(SZ - 12)
        top = int(hts[(x0 + 3) * SZ + z0 + 3])
        if top > 9:
            _dungeon(setb, x0, 2 + R.r(top - 8), z0, R)
    for k in range(SX * SZ // 450 + 1):
        x0 = 4 + R.r(SX - 8)
        z0 = 4 + R.r(SZ - 8)
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                hy = int(hts[(x0 + dx) * SZ + z0 + dz])
                if hy > sea and R.r(5) < 3 and bio[(x0 + dx) * SZ + z0 + dz] in (1, 4) and getb(x0 + dx, hy, z0 + dz) == 3 and getb(x0 + dx, hy + 1, z0 + dz) == 0:
                    setb(x0 + dx, hy + 1, z0 + dz, 141)
