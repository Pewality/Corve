# ThumbyCraft mobs: behaviour (AI) and animation state. Slots 13-20 of a mob list are added on first use.
VER = 18
import math
import tc_base as D
from tc_sima import HP, explode

def an(t):
    return t in (3, 4, 5, 6, 11, 12)

def los(g, m):
    ex = m[1]
    ey = m[2] + 1.4
    ez = m[3]
    for k in range(1, 6):
        f = k / 6.0
        if D.SOLID[g.get(int(ex + (g.px - ex) * f), int(ey + (g.py + 1.2 - ey) * f), int(ez + (g.pz - ez) * f))]:
            return False
    return True

def hitfx(g, m, n=5):
    import random
    if len(g.parts) > 40:
        return
    for k in range(n):
        g.parts.append([m[1], m[2] + 0.3 + random.random() * 1.2, m[3], (random.random() - 0.5) * 4, random.random() * 3 + 1, (random.random() - 0.5) * 4, 0.45, 0xD0A5 if k & 1 else 0xF9A6])

def ext(m):
    # 13 knock x, 14 knock z, 15 side-step/panic timer, 16 age, 17 landing timer, 18 side dir, 19 aggro / last hp, 20 stuck timer, 21-22 facing, 23 walk phase
    if len(m) < 24:
        m.extend([0.0] * (24 - len(m)))

def wander(m, dt, sp):
    m[6] -= dt
    if m[6] <= 0:
        m[6] = 2.0 + (int(m[1] * 17 + m[3] * 5) & 3)
        m[5] = (m[5] + 1.7 + (int(m[3] * 11) & 3)) % 6.283
        m[9] = 0.0 if (int(m[1] * 7) & 3) == 0 else 1.0
    return math.sin(m[5]), math.cos(m[5]), sp * m[9]

def mob_step(g, dt):
    for m in g.mobs[:]:
        t = m[0]
        if len(m) < 24:
            ext(m)
        if m[12] >= 0:
            m[12] -= dt
            if m[12] < 0:
                g.burst(int(m[1]), int(m[2]), int(m[3]), 6, 5)
                g.mobs.remove(m)
            continue
        if m[10] > 0:
            m[10] -= dt
        m[16] += dt
        if m[17] > 0:
            m[17] -= dt
        if m[15] > 0:
            m[15] -= dt
        dx = g.px - m[1]
        dz = g.pz - m[3]
        d = math.sqrt(dx * dx + dz * dz) + 0.001
        if d > 42:
            g.mobs.remove(m)
            continue
        if m[4] <= 0:
            if not an(t):
                g.kills += 1
            r = int(m[1] * 13) & 3
            if t == 3:
                g.drop_item(104, 1 + (r & 1), m[1], m[2] + 0.5, m[3])
            elif t == 4:
                g.drop_item(106, 1 + (r & 1), m[1], m[2] + 0.5, m[3])
                if r:
                    g.drop_item(150, (r + 1) >> 1, m[1], m[2] + 0.5, m[3])
            elif t == 5:
                g.drop_item(108, 1 + (r & 1), m[1], m[2] + 0.5, m[3])
                g.drop_item(148, 1, m[1], m[2] + 0.5, m[3])
            elif t == 6:
                g.drop_item(110, 1, m[1], m[2] + 0.5, m[3])
                if r:
                    g.drop_item(151, (r + 1) >> 1, m[1], m[2] + 0.5, m[3])
            elif t == 7:
                g.drop_item(149, 1 + (r & 1), m[1], m[2] + 0.5, m[3])
                if r == 3:
                    g.drop_item(23, 1, m[1], m[2] + 0.5, m[3])
            elif t == 8:
                if r < 2:
                    g.drop_item(31, 1, m[1], m[2] + 0.5, m[3])
                elif r == 2:
                    g.drop_item(117, 1, m[1], m[2] + 0.5, m[3])
            elif t == 9:
                g.drop_item(102, 1, m[1], m[2] + 0.5, m[3])
            elif t == 10:
                g.drop_item(33, 1 + (r & 1), m[1], m[2] + 0.5, m[3])
            elif t == 11:
                g.drop_item(146, 1 + (r & 1), m[1], m[2] + 0.5, m[3])
            elif t == 13:
                g.drop_item(81, 1 + (r & 1), m[1], m[2] + 0.5, m[3])
            elif t == 0:
                if r == 0:
                    g.drop_item(94, 1, m[1], m[2] + 0.5, m[3])
                elif r < 3:
                    g.drop_item(117, r, m[1], m[2] + 0.5, m[3])
            elif t == 1:
                if r < 3:
                    g.drop_item(23, 1 + (r & 1), m[1], m[2] + 0.5, m[3])
                if r & 1:
                    g.drop_item(146, 1, m[1], m[2] + 0.5, m[3])
            elif t == 2 and r < 3:
                g.drop_item(147, 1 + (r & 1), m[1], m[2] + 0.5, m[3])
            hitfx(g, m, 10)
            m[12] = 0.3
            m[10] = 0.3
            continue
        hurt = m[4] < HP[t]
        hostile = t in (0, 1, 2, 7, 10)
        if hostile and g.mode != 1:
            if m[19] == 0.0:
                if (d < 6 or (d < 13 and ((g.frame + int(m[1])) & 3) == 0 and los(g, m)) or hurt) and (t != 7 or g.dark >= 1 or hurt):
                    m[19] = 1.0
            elif d > 24 and not hurt:
                m[19] = 0.0
        sp = 2.3 if d < 20 else 0.0
        if an(t) or (g.mode == 1 and not an(t)) or (hostile and m[19] == 0.0):
            if an(t):
                if m[19] == 0.0:
                    m[19] = m[4]
                elif m[4] < m[19]:
                    m[15] = 4.0
                    m[19] = m[4]
            fast = 1.3 if t == 6 else 0.9
            if not an(t):
                fast = 0.7
            dx, dz, sp = wander(m, dt, fast)
            d = 1.0
            if an(t) and (m[15] > 0 or (t == 11 and hurt)) and g.mode != 1:
                dx = m[1] - g.px
                dz = m[3] - g.pz
                d = math.sqrt(dx * dx + dz * dz) + 0.001
                sp = 3.0 if t == 6 else 2.6
                if t == 11:
                    dx = -dx
                    dz = -dz
                    sp = 3.2
        elif t == 7:
            sp = 3.3
            if d < 4.6 and d > 2.0 and m[8] <= 0 and m[7] == 0.0 and g.mode != 1:
                m[8] = 1.9
                m[7] = 6.0
                m[13] = dx / d * 8.0
                m[14] = dz / d * 8.0
        elif t == 8:
            if hurt or m[10] > 0:
                sp = 2.8
            else:
                dx, dz, sp = wander(m, dt, 0.9)
                d = 1.0
        elif t == 9 or t == 13:
            sp = 2.2 if d < 18 else 0.0
        elif t == 1 or t == 10:
            if d > 10:
                sp = 2.0
            elif d < 5:
                sp = -2.0
            else:
                if m[15] <= 0:
                    m[15] = 1.2 + (int(m[1] * 9 + m[3] * 4) & 3) * 0.4
                    m[18] = -1.0 if m[18] > 0 else 1.0
                dx, dz = -dz * m[18], dx * m[18]
                sp = 1.4
            if d > 22:
                sp = 0.0
            m[6] -= dt
            if m[6] <= 0 and d < 20 and g.dead <= 0 and los(g, m):
                import random
                m[6] = 2.2 + random.random() * 0.8
                tt = d / 12.0
                ex = (random.random() - 0.5) * 1.6
                g.arrows.append([m[1], m[2] + 1.4, m[3], (g.px - m[1] + ex) / tt, (g.py + 1.2 - m[2] - 1.4) / tt + 4.5 * tt, (g.pz - m[3] + ex) / tt, 3.0, 2 if t == 1 else 3])
        elif t == 2:
            sp = 2.0
            if d < 2.8:
                m[5] += dt
                sp = 0.0
            else:
                m[5] = max(0.0, m[5] - dt)
            if m[5] > 1.5:
                g.mobs.remove(m)
                explode(g, int(m[1]), int(m[2] + 0.5), int(m[3]), 3)
                continue
        if m[15] > 0 and sp > 0 and not an(t) and t != 1 and t != 10:
            c = 1.1 * m[18] if m[18] != 0.0 else 1.1
            sn = math.sin(c)
            cs = math.cos(c)
            dx, dz = dx * cs - dz * sn, dx * sn + dz * cs
        m[11] = 1.0 if (sp != 0 or abs(m[13]) + abs(m[14]) > 1.0) else 0.0
        if sp != 0:
            if t == 1 or t == 10:
                fx = g.px - m[1]
                fz = g.pz - m[3]
                fd = d
            else:
                fx = dx
                fz = dz
                fd = d if d > 0.01 else 1.0
            k = 8.0 * dt
            if k > 1.0:
                k = 1.0
            m[21] += (fx / fd - m[21]) * k
            m[22] += (fz / fd - m[22]) * k
            m[23] += (abs(sp) + abs(m[13]) * 0.3) * dt * 2.2
        vx = dx / d * sp
        vz = dz / d * sp
        m[8] -= dt
        if sp != 0 or m[7] != 0.0 or (g.frame & 3) == 0 or m[13] != 0.0 or m[14] != 0.0:
            nx = m[1] + (vx + m[13]) * dt
            nz = m[3] + (vz + m[14]) * dt
            ground = g.hits(m[1], m[2] - 0.05, m[3]) or D.SOLID[g.get(int(m[1]), int(m[2] - 0.1), int(m[3]))]
            kd = 1.0 - (7.0 if ground else 0.6) * dt
            if kd < 0.0:
                kd = 0.0
            m[13] *= kd
            m[14] *= kd
            if abs(m[13]) + abs(m[14]) < 0.3:
                m[13] = 0.0
                m[14] = 0.0
            if t == 9 or t == 13:
                m[6] -= dt
                if ground:
                    nx = m[1]
                    nz = m[3]
                    if m[6] <= 0 and d < 18:
                        m[7] = 7.6
                        m[6] = 1.0
            bl = 0
            if not g.hits(nx, m[2], m[3]):
                m[1] = nx
            else:
                bl = 1
                m[13] = 0.0
                if ground:
                    m[7] = 7.0
            if not g.hits(m[1], m[2], nz):
                m[3] = nz
            else:
                bl += 1
                m[14] = 0.0
                if ground:
                    m[7] = 7.0
            if bl and sp != 0:
                m[20] += dt
                if m[20] > 0.7:
                    m[20] = 0.0
                    m[15] = 0.9
                    m[18] = -1.0 if (int(m[1] * 13 + m[3] * 7) & 1) else 1.0
            elif bl == 0:
                m[20] = 0.0
            m[7] -= 24.0 * dt
            ny = m[2] + m[7] * dt
            if g.hits(m[1], ny, m[3]):
                if m[7] < 0:
                    m[2] = math.floor(ny) + 1.0
                    if m[7] < -4.0:
                        m[17] = 0.2
                m[7] = 0.0
            else:
                m[2] = ny
            if D.RF[g.get(int(m[1]), int(m[2] + 0.3), int(m[3]))] & 8:
                m[7] = 2.0
        if g.mode != 1 and (t == 0 or t == 7 or t == 9 or t == 13 or ((t == 8 or t == 11) and hurt)) and d < 1.25 and abs(g.py - m[2]) < 1.6 and m[8] <= 0:
            m[8] = 1.3 if (t == 0 or t == 8) else 1.0
            g.hurt(2.0 if (t == 0 or t == 8) else 1.5, {0: "ZOMBIE", 7: "SPIDER", 8: "PIGLIN", 9: "MAGMA CUBE", 11: "WOLF", 13: "SLIME"}[t])
            g.vx += dx / d * 4
            g.vz += dz / d * 4
            g.vy = 4.0
        if m[2] < 1:
            m[4] = 0
