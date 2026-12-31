# ThumbyCraft interaction: break, place, use, throw, save, load (mixin of Game)
VER = 18
import math
import gc
import tc_base as D
import tc_base as R
import tc_base as H

sin = math.sin
cos = math.cos
floor = math.floor
RS_IDS = (43, 44, 45, 46, 47, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 71, 72, 73, 74, 75, 76, 77, 78, 79, 82, 83)
FOOD = {103: 4.0, 104: 2.0, 105: 8.0, 106: 3.0, 107: 8.0, 108: 2.0, 109: 6.0, 110: 2.0, 111: 6.0, 116: 8.0, 117: 3.0}
LOOT = D.LOOT
EGGHP = (6.0, 5.0, 5.0, 5.0, 6.0, 5.0, 3.0, 5.0, 6.0, 5.0, 6.0, 8.0, 6.0, 5.0)
LT = (
    ((103, 2, 4), (12, 4, 12), (9, 6, 16), (105, 1, 3), (15, 1, 3), (14, 2, 6)),
    ((15, 2, 5), (30, 1, 3), (31, 1, 2), (33, 3, 8), (23, 8, 20), (20, 1, 1), (18, 1, 1)),
    ((102, 4, 10), (100, 1, 1), (31, 2, 6), (32, 1, 2), (92, 4, 8), (107, 2, 4)),
    ((31, 2, 5), (32, 1, 3), (15, 3, 8), (146, 2, 6), (116, 1, 2), (102, 2, 5)),
    ((146, 2, 8), (23, 4, 12), (15, 1, 4), (12, 3, 8), (134, 4, 10), (103, 1, 3)),
)

class Act:
    def break_block(s, x, y, z, tool, drop=True):
        b = s.get(x, y, z)
        if b == 0 or D.RF[b] & 8:
            return
        if b == 122 and (s.mode == 0 or y < 1 or y >= s.SY - s.dim):
            return
        i = s.idx(x, y, z)
        ok = D.TIERV[tool] >= D.NEED[b]
        s.set(x, y, z, 0)
        if drop:
            s.burst(x, y, z, b)
        if i in s.chests:
            ch = s.chests.pop(i)
            for k in range(len(ch[0])):
                if ch[0][k]:
                    s.add_item(ch[0][k], ch[1][k])
        if i in s.furn:
            f = s.furn.pop(i)
            for a, bb in ((f[0], f[1]), (f[2], f[3]), (f[4], f[5])):
                if a:
                    s.add_item(a, bb)
        if i in s.meta:
            del s.meta[i]
        if s.mode == 1 or not drop or not ok or b == 95:
            return
        d = D.DROP[b]
        n = 1
        if b == 29:
            n = 4
        elif b == 6:
            if (int(s.tod * 7919) + x * 7 + y * 3 + z) % 9 == 0:
                d = 103
            elif (int(s.tod * 7919) + x + z) % 3:
                return
        elif b == 93 and (x + z + y) % 7 == 0:
            d = 94
        if d:
            s.add_item(d, n)

    def fill_loot(s):
        for (x, y, z, k) in LOOT:
            ids = bytearray(24)
            ns = bytearray(24)
            n = 0
            for (it, lo, hi) in LT[k]:
                if s.rnd() < 0.75 and n < 24:
                    ids[n] = it
                    ns[n] = lo + int(s.rnd() * (hi - lo + 1))
                    n += 1
            s.chests[s.idx(x, y, z)] = [ids, ns]
        del LOOT[:]

    def break_time(s, b, tool):
        h = D.HARD[b] / 10.0
        if b == 122 and s.mode == 0:
            return 99999.0
        if s.mode == 1 or b == 95:
            return 0.12
        if D.TIERV[tool] >= D.NEED[b]:
            sp = D.SPEED[tool] if D.TIERV[tool] else 1
            return max(0.12, h / sp)
        return h * 3.5

    def use_block(s, x, y, z, b, face):
        i = s.idx(x, y, z)
        if b == 92 and s.held() == 100:
            return s.light(x + face[0], y + face[1], z + face[2])
        if b == 99:
            return s.sleep(x, y, z)
        if b == 25:
            if i not in s.chests:
                s.chests[i] = [bytearray(24), bytearray(24)]
            return ("chest", i)
        if b == 76 or b == 77:
            if i not in s.chests:
                s.chests[i] = [bytearray(24), bytearray(24)]
            return ("chest", i)
        if b == 24:
            if i not in s.furn:
                s.furn[i] = [0, 0, 0, 0, 0, 0, 0.0, 0.0]
            return ("furn", i)
        if b == 44:
            s.set(x, y, z, 45)
            return True
        if b == 45:
            s.set(x, y, z, 44)
            return True
        if b == 49:
            s.set(x, y, z, 50)
            return True
        if b == 50:
            s.set(x, y, z, 49)
            return True
        if b == 51:
            s.set(x, y, z, 52)
            return True
        if b == 52:
            s.set(x, y, z, 51)
            return True
        if b == 60 or b == 72:
            s.timers[i] = 0.3
            s.set(x, y, z, 72)
            return True
        if b == 57 and s.held() in (94, 100):
            s.ignite(x, y, z)
            return True
        if b == 78:
            return True
        return None

    def light(s, x, y, z):
        for ax in (0, 1):
            cells = []
            q = [(x, y, z)]
            seen = set(q)
            ok = True
            while q:
                c = q.pop()
                b = s.get(c[0], c[1], c[2])
                if b == 92:
                    continue
                if b != 0:
                    ok = False
                    break
                cells.append(c)
                if len(cells) > 30:
                    ok = False
                    break
                for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    n = (c[0] + (d[0] if ax == 1 else 0), c[1] + d[1], c[2] + (d[0] if ax == 0 else 0))
                    if n not in seen:
                        seen.add(n)
                        q.append(n)
            if ok and len(cells) >= 6:
                for c in cells:
                    s.set(c[0], c[1], c[2], 95)
                s.won = 1
                s.say("PORTAL LIT!", 2.0)
                return True
        s.say("NEEDS OBSIDIAN FRAME", 2.0)
        return True

    def sleep(s, x, y, z):
        if s.dim == 1:
            s.set(x, y, z, 0)
            s.boom = (x, y, z)
            return True
        s.bed = (x, y, z)
        if s.tod >= 0.55:
            s.tod = 0.02
            s.slept = 1
            s.hp = 20.0
            s.say("GOOD MORNING", 2.0)
        else:
            s.say("SPAWN SET - SLEEP AT NIGHT", 2.0)
        return True

    def ignite(s, x, y, z):
        i = s.idx(x, y, z)
        if s.get(x, y, z) == 57:
            s.set(x, y, z, 58)
            s.timers[i] = 3.0

    def can_place(s, pb, x, y, z, ny, tb):
        sol = D.SOLID
        if pb == 86:
            if s.get(x, y - 1, z) not in (4, 86):
                return "CACTUS NEEDS SAND"
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if sol[s.get(x + dx, y, z + dz)]:
                    return "NO BLOCKS BESIDE CACTUS"
        elif pb == 12:
            if ny < 0 or not sol[tb]:
                return "TORCH NEEDS A WALL OR FLOOR"
        elif pb == 48:
            if ny != 0 or not sol[tb]:
                return "LADDER NEEDS A WALL"
        elif pb == 87:
            if ny > 0 or not sol[tb]:
                return "VINE NEEDS A WALL"
        elif pb in (46, 47, 53, 62, 63, 99, 51, 52):
            if ny != 1 or not sol[tb]:
                return "PUT IT ON TOP OF A BLOCK"
            if pb in (51, 52) and s.get(x, y + 1, z) != 0:
                return "NEEDS 2 FREE BLOCKS"
        return None

    def drop_item(s, i, n, x, y, z, v=2.0):
        if len(s.items) >= 40:
            del s.items[0]
        s.items.append([x, y, z, (s.rnd() - 0.5) * v, 3.5 + s.rnd() * 2.5, (s.rnd() - 0.5) * v, i, n, 0.0, 0.0])
        P = s.parts
        a = D.AVG[i] if i < len(D.AVG) else 0xFFFF
        for k in range(4):
            if len(P) >= 24:
                del P[0]
            P.append([x, y + 0.2, z, (s.rnd() - 0.5) * 3.0, 1.0 + s.rnd() * 2.0, (s.rnd() - 0.5) * 3.0, 0.4 + s.rnd() * 0.3, a])

    def throw(s, i, n):
        sn = sin(s.yaw)
        cs = cos(s.yaw)
        s.drop_item(i, n, s.px + sn * 0.5, s.py + 1.3, s.pz + cs * 0.5, 0.0)
        it = s.items[-1]
        it[3] = sn * 6.5
        it[5] = cs * 6.5
        it[4] = 2.8 + (s.pitch * 4.0 if s.pitch > 0 else 0.0)
        it[8] = -0.6
        s.swing = 0.28

    def drop_held(s, stack):
        h = s.held()
        if not h or s.dead > 0:
            return
        k = s.hot
        n = s.inv_n[k] if stack else 1
        if n > s.inv_n[k]:
            n = s.inv_n[k]
        if n <= 0:
            return
        if s.mode == 0:
            s.inv_n[k] -= n
            if s.inv_n[k] <= 0:
                s.inv_id[k] = 0
                s.inv_n[k] = 0
        s.throw(h, n)
        s.say("DROPPED %d %s" % (n, D.NAMES[h].upper()), 1.6)
        s.mi = h
        s.dirty = True

    def drop_all(s):
        tot = {}
        for k in range(32):
            i = s.inv_id[k]
            if i:
                tot[i] = tot.get(i, 0) + s.inv_n[k]
        for i in tot:
            s.drop_item(i, tot[i], s.px, s.py + 0.8, s.pz, 5.0)
        for i in s.arm:
            if i:
                s.drop_item(i, 1, s.px, s.py + 0.8, s.pz, 5.0)
        s.arm = bytearray(4)
        s.inv_id = bytearray(32)
        s.inv_n = bytearray(32)

    def shoot(s, p):
        # p = how far the bow was drawn (0..1), like Minecraft: a quick tap makes a weak, short shot
        if p < 0.12:
            return
        if not s.take(23):
            s.say("NO ARROWS")
            return
        ex, ey, ez, fx, fy, fz = s.cam[0:6]
        v = 9.0 + 15.0 * p
        s.arrows.append([ex + fx * 0.5, ey + fy * 0.5 - 0.1, ez + fz * 0.5, fx * v, fy * v, fz * v, 6.0, 0])
        s.swing = 0.28
        s.shake = 0.08

    def equip(s, h):
        k = (h - 216) & 3
        o = s.arm[k]
        if o == h:
            s.arm[k] = 0
            s.add_item(h, 1)
            s.say("%s OFF  ARMOR %d" % (D.NAMES[h].upper(), s.armor()), 2.0)
            return None
        if s.mode == 0:
            s.take(h)
            if o:
                s.add_item(o, 1)
        s.arm[k] = h
        s.say("%s ON  ARMOR %d" % (D.NAMES[h].upper(), s.armor()), 2.0)
        s.dirty = True
        return None

    def place(s, rep=False):
        h = s.held()
        if rep and not (D.PLACE[h] and h not in FOOD and h < 112):
            return None
        if 215 < h < 232:
            return s.equip(h)
        t = s.target(5.5, 1 if (h == 88 or h == 112 or h == 113 or h == 114) else (2 if D.PLACE[h] else 0))
        if s.tout:
            t = None
        if h in FOOD:
            if s.mode == 0 and (s.food < 20 or (h == 116 and s.hp < 20)) and s.dead <= 0 and s.take(h):
                s.food = min(20.0, s.food + FOOD[h])
                if h == 116:
                    s.hp = min(20.0, s.hp + 10.0)
                s.say("YUM")
                s.eat = 0.9
                s.eat_i = h
            return None
        if h == 115:
            if s.mode == 0 and (s.food < 20 or s.hp < 20):
                s.food = min(20.0, s.food + 4.0)
                s.hp = min(20.0, s.hp + 4.0)
                s.set_held(112)
                s.say("GLUG")
                s.eat = 0.9
                s.eat_i = 115
            return None
        if h == 112:
            ex, ey, ez, fx, fy, fz = s.cam[0:6]
            for m in s.mobs:
                if m[0] == 4 and m[12] < 0:
                    dx = m[1] - ex
                    dz = m[3] - ez
                    d = math.sqrt(dx * dx + dz * dz) + 0.001
                    if d < 3.2 and abs(m[2] - s.py) < 2.0 and (dx * fx + dz * fz) > 0.5 * d * (math.sqrt(fx * fx + fz * fz) + 0.001):
                        s.set_held(115)
                        s.say("MILK")
                        return None
            if t is not None and t[6] in (7, 91):
                s.set(t[0], t[1], t[2], 0)
                s.set_held(113 if t[6] == 7 else 114)
                s.say("WATER" if t[6] == 7 else "LAVA")
            return None
        if h == 113 or h == 114:
            if t is None:
                return None
            x, y, z, nx, ny, nz, b = t
            if D.RF[b] & 8:
                px, py, pz = x, y, z
            else:
                px, py, pz = x + nx, y + ny, z + nz
            cb = s.get(px, py, pz)
            if (cb != 0 and cb != 87 and not (D.RF[cb] & 8)) or py < 1 or py >= s.SY:
                return None
            if h == 113 and s.dim == 1:
                s.say("IT EVAPORATES")
            else:
                s.set(px, py, pz, 7 if h == 113 else 91)
            s.set_held(112)
            return None
        if 123 <= h <= 133 or 143 <= h <= 145:
            if len(s.mobs) >= 18:
                s.say("TOO MANY MOBS")
                return None
            if t is not None:
                ex = t[0] + t[3] + 0.5
                ey = float(t[1] + t[4])
                ez = t[2] + t[5] + 0.5
            else:
                ex = s.cam[0] + s.cam[3] * 3.0
                ey = s.py
                ez = s.cam[2] + s.cam[5] * 3.0
            k = h - 123 if h < 143 else h - 132
            if 2 < k < 7 or k == 11 or k == 12:
                s.mobs.append([k, ex, ey, ez, EGGHP[k], s.rnd() * 6.28, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, -1.0])
            else:
                s.mobs.append([k, ex, ey, ez, EGGHP[k], 0.0, 1.5, 0.0, 1.0, 0.0, 0.0, 0.0, -1.0])
            if s.mode == 0:
                s.take(h)
            return None
        if h == 22:
            return None
        if t is None:
            return None
        x, y, z, nx, ny, nz, b = t
        if D.RF[b] & 8 or b in D.LAVA:
            if h == 88 and (ny != 1 or not (b == 7 or 64 <= b <= 70)):
                return None
        else:
            if h == 88:
                return None
            if rep and b in (24, 25, 44, 45, 49, 50, 51, 52, 53, 60, 72, 76, 77, 99):
                return None
            r = s.use_block(x, y, z, b, (nx, ny, nz))
            if r:
                return r if r is not True else None
        if h == 0:
            return None
        pb = D.PLACE[h]
        if pb == 0:
            return None
        px = x + nx
        py = y + ny
        pz = z + nz
        cb = s.get(px, py, pz)
        if cb != 0 and cb != 87 and not (D.RF[cb] & 8 or cb in D.LAVA):
            return None
        if py < 1 or py >= s.SY:
            return None
        why = s.can_place(pb, px, py, pz, ny, b)
        if why:
            s.say(why)
            return None
        if D.SOLID[pb]:
            if abs(px + 0.5 - s.px) < 0.8 and abs(pz + 0.5 - s.pz) < 0.8 and py + 1 > s.py and py < s.py + 1.8:
                return None
        if not s.take(h):
            return None
        s.set(px, py, pz, pb)
        i = s.idx(px, py, pz)
        if pb in (54, 82, 62, 63, 59, 76):
            s.meta[i] = s.facing() if pb in (54, 82, 76) else s.facing() & 3
            if pb in (62, 63, 59):
                s.meta[i] = s.facing() if s.facing() < 4 else 0
            if pb in (54, 82, 63):
                s.set(px, py, pz, pb, s.meta[i])
        if pb == 57:
            for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)):
                if s.get(px + v[0], py + v[1], pz + v[2]) in D.LAVA:
                    s.ignite(px, py, pz)
                    break
        if D.SOLID[pb] == 0 and pb in (46,):
            pass
        return None

    def save(s, name, prog=None):
        H.rsv_free()
        try:
            s.save2(name, prog)
        finally:
            H.rsv_take()

    def save2(s, name, prog=None):
        # write to a temp file first so a failed save never wrecks the old one
        import os
        tmp = name + ".tmp"
        try:
            try:
                s.save_to(tmp, prog)
            except MemoryError:
                gc.collect()
                s.save_to(tmp, prog)
        except OSError:
            # flash too full for a 2nd copy: drop the old file and write straight
            gc.collect()
            try:
                os.remove(H.path(tmp))
            except Exception:
                pass
            try:
                os.remove(H.path(name))
            except Exception:
                pass
            s.save_to(name, prog)
            return
        except Exception:
            try:
                os.remove(H.path(tmp))
            except Exception:
                pass
            raise
        try:
            os.remove(H.path(name))
        except Exception:
            pass
        os.rename(H.path(tmp), H.path(name))

    def save_to(s, name, prog=None):
        import json
        gc.collect()
        hd = {"v": 1, "sx": s.SX, "sy": s.SY, "sz": s.SZ, "seed": s.seed, "mode": s.mode,
              "p": [s.px, s.py, s.pz, s.yaw, s.pitch], "hp": s.hp, "food": s.food, "tod": s.tod, "fly": s.fly,
              "hot": s.hot, "inv": [list(s.inv_id), list(s.inv_n)], "spawn": list(s.spawn),
              "portal": list(s.portal), "gl": [s.gmask, s.kills, s.days], "dim": s.dim,
              "bed": list(s.bed) if s.bed else None, "slept": s.slept, "items": [[round(v[0], 1), round(v[1], 1), round(v[2], 1), v[6], v[7]] for v in s.items], "keep": s.keep, "cc": s.cc, "arm": list(s.arm),
              "meta": {str(k): v for k, v in s.meta.items()},
              "chests": {str(k): [list(v[0]), list(v[1])] for k, v in s.chests.items()},
              "furn": {str(k): v for k, v in s.furn.items()},
              "bc": list(s.bc) if s.bc else None, "wc": [s.wx, s.wz]}
        js = json.dumps(hd).encode()
        hd = None
        buf = getattr(s, "BUF", None)
        if buf is None or len(buf) < 4200:
            buf = bytearray(4200)
        f = open(H.path(name), "wb")
        try:
            f.write(b"TCR2")
            f.write(len(js).to_bytes(4, "little"))
            f.write(js)
            js = None
            SY = s.SY
            NC = s.SX * s.SZ
            for y in range(SY):
                c0 = 0
                while c0 < NC:
                    n = min(2048, NC - c0)
                    o = R.rle_encs(s.W, c0 * SY + y, n | (SY << 16), buf)
                    f.write(o.to_bytes(2, "little"))
                    f.write(memoryview(buf)[0:o])
                    c0 += n
                if prog:
                    prog((y + 1) * 100 // SY)
        finally:
            f.close()
        gc.collect()

    def load(s, name, prog=None, wo=False):
        H.rsv_free()
        try:
            return s.load2(name, prog, wo)
        finally:
            H.rsv_take()

    def load2(s, name, prog=None, wo=False):
        import json
        f = open(H.path(name), "rb")
        mg = f.read(4)
        if mg != b"TCR1" and mg != b"TCR2":
            f.close()
            return False
        n = int.from_bytes(f.read(4), "little")
        hd = json.loads(f.read(n))
        if hd["sx"] != s.SX or hd["sy"] != s.SY or hd["sz"] != s.SZ:
            f.close()
            return "size"
        buf = s.BUF if len(s.BUF) >= 4200 else bytearray(4200)
        N = s.N
        if mg == b"TCR2":
            SY = s.SY
            NC = s.SX * s.SZ
            for y in range(SY):
                c0 = 0
                while c0 < NC:
                    o = int.from_bytes(f.read(2), "little")
                    if o > len(buf):
                        buf = bytearray(o)
                    f.readinto(memoryview(buf)[0:o])
                    c0 += R.rle_decs(buf, o | (SY << 16), s.W, c0 * SY + y)
                if prog:
                    prog((y + 1) * 100 // SY)
        else:
            pos = 0
            while pos < N:
                o = int.from_bytes(f.read(2), "little")
                if o > len(buf):
                    buf = bytearray(o)
                f.readinto(memoryview(buf)[0:o])
                pos = R.rle_dec(buf, o, s.W, pos)
                if prog:
                    prog(pos * 100 // N)
        f.close()
        if wo:
            s.meta = {int(k): v for k, v in hd["meta"].items()}
            s.chests = {int(k): [bytearray(v[0]), bytearray(v[1])] for k, v in hd["chests"].items()}
            s.furn = {int(k): v for k, v in hd["furn"].items()}
            s.portal = tuple(hd["portal"])
            s.items = [[v[0], v[1], v[2], 0.0, 0.0, 0.0, v[3], v[4], 0.0, 0.0] for v in hd.get("items", [])]
            s.fq = set()
            s.fcur = []
            s.fall = set()
            s.timers = {}
            s.mobs = []
            s.arrows = []
            s.parts = []
            s.rescan()
            return True
        s.reset_state()
        s.seed = hd["seed"]
        s.mode = hd["mode"]
        s.px, s.py, s.pz, s.yaw, s.pitch = hd["p"]
        s.bc = tuple(hd["bc"]) if hd.get("bc") else None
        s.wx, s.wz = hd.get("wc", (0, 0))
        s.hp = hd["hp"]
        s.tod = hd["tod"]
        s.fly = hd["fly"]
        s.hot = hd["hot"]
        s.inv_id = bytearray(hd["inv"][0])
        s.inv_n = bytearray(hd["inv"][1])
        s.spawn = tuple(hd["spawn"])
        s.portal = tuple(hd["portal"])
        gl = hd.get("gl")
        if gl:
            s.gmask, s.kills, s.days = gl
        s.glast = s.tod
        s.dim = hd.get("dim", 0)
        s.food = float(hd.get("food", 20.0))
        s.items = [[v[0], v[1], v[2], 0.0, 0.0, 0.0, v[3], v[4], 0.0, 0.0] for v in hd.get("items", [])]
        s.keep = hd.get("keep", False)
        s.arm = bytearray(hd.get("arm", (0, 0, 0, 0)))
        s.cc = hd.get("cc", hd["mode"] == 1)
        b = hd.get("bed")
        s.bed = tuple(b) if b else None
        s.slept = hd.get("slept", 0)
        s.meta = {int(k): v for k, v in hd["meta"].items()}
        s.chests = {int(k): [bytearray(v[0]), bytearray(v[1])] for k, v in hd["chests"].items()}
        s.furn = {int(k): v for k, v in hd["furn"].items()}
        s.rescan()
        return True

    def scan(s, b, st, lim):
        p = 0
        bb = bytes((b,))
        n = s.N
        W = s.W
        while True:
            p = W.find(bb, p, n)
            if p < 0 or len(st) >= lim:
                return
            st.add(p)
            p += 1

    def rescan(s):
        s.rsset = set()
        s.lights = set()
        for b in RS_IDS:
            s.scan(b, s.rsset, 99999)
        for g in (152, 160, 168, 176, 184, 192, 200, 208):
            for k in range(6):
                s.scan(g + k, s.rsset, 99999)
        for b in (12, 73, 102, 142):
            s.scan(b, s.lights, 192)
        s.rs_dirty = True
