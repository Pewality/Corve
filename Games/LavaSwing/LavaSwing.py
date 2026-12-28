# LAVA SWING - a Thumby MicroPython game
# Swing on a grappling hook through an endless cavern while lava rises.
# Grab gems to push the lava back down. Anchors change as you go:
#   hollow square = solid anchor
#   filled square = moving anchor (appears ~350 px in)
#   corner dots   = crumbling anchor (appears ~700 px in, drops you after ~1.3s)
# Bats show up later. Nothing is ever the same twice.
#
# CONTROLS
#   Hold A (or B) : fire the hook at the best anchor in reach
#   Release       : let go (you get a little hop + speed boost)
#   Left / Right  : pump the swing for more speed
#   Up / Down     : lengthen / shorten the rope while attached

import math
import random
import thumby

W = 72
H = 40
GRAV = 0.13
MAXROPE = 28.0
MINROPE = 7.0

thumby.display.setFPS(30)

try:
    thumby.saveData.setName("LavaSwing")
    HAS_SAVE = True
except:
    HAS_SAVE = False


def load_best():
    if HAS_SAVE:
        try:
            if thumby.saveData.hasItem("best"):
                return int(thumby.saveData.getItem("best"))
        except:
            pass
    return 0


def save_best(v):
    if HAS_SAVE:
        try:
            thumby.saveData.setItem("best", v)
            thumby.saveData.save()
        except:
            pass


def anchor_y(a, t):
    if a[2] == 1:
        return a[1] + math.sin(t * 0.07 + a[4]) * 5
    return a[1]


def wait_release():
    while thumby.buttonA.pressed() or thumby.buttonB.pressed():
        thumby.display.update()


def draw_lava(ly, c, t):
    ly = int(ly)
    for x in range(W):
        yy = ly - 1 + (((x + c + t // 3) // 3) % 2)
        thumby.display.setPixel(x, yy, 1)
    for y in range(ly + 1, H, 2):
        thumby.display.drawLine(0, y, W - 1, y, 1)


def menu():
    # returns 0 for PLAY, 1 for EXIT GAME
    t = 0
    sel = 0
    pu = True
    pd = True
    wait_release()
    while True:
        t += 1
        u = thumby.buttonU.pressed()
        d = thumby.buttonD.pressed()
        if u and not pu:
            sel = 0
        if d and not pd:
            sel = 1
        pu = u
        pd = d
        thumby.display.fill(0)
        thumby.display.drawText("LAVA SWING", 6, 1, 1)
        thumby.display.drawLine(6, 10, 65, 10, 1)
        thumby.display.drawText("PLAY", 14, 14, 1)
        thumby.display.drawText("EXIT GAME", 14, 24, 1)
        cy = 14 + sel * 10
        cx = 2 + ((t // 8) % 2)
        thumby.display.drawText(">", cx, cy, 1)
        draw_lava(35, 0, t)
        thumby.display.update()
        if thumby.buttonA.pressed() or thumby.buttonB.pressed():
            wait_release()
            return sel


def quit_game():
    thumby.display.fill(0)
    thumby.display.drawText("BYE!", 24, 16, 1)
    thumby.display.update()
    try:
        thumby.reset()
    except Exception:
        raise SystemExit


def game_over(sc, best, new):
    t = 0
    while True:
        t += 1
        thumby.display.fill(0)
        thumby.display.drawText("BURNED!", 15, 2, 1)
        thumby.display.drawText("SCORE " + str(sc), 6, 13, 1)
        if new:
            thumby.display.drawText("NEW BEST!", 9, 23, 1)
        else:
            thumby.display.drawText("BEST " + str(best), 6, 23, 1)
        if t > 15 and (t // 10) % 2 == 0:
            thumby.display.drawText("A:AGAIN", 15, 32, 1)
        thumby.display.update()
        if t > 15 and (thumby.buttonA.pressed() or thumby.buttonB.pressed()):
            wait_release()
            return


def play():
    px = 14.0
    py = 14.0
    vx = 1.4
    vy = 0.0
    cam = 0.0
    anchors = [[20, 6, 0, 0, 0.0]]
    gems = []
    bats = []
    next_x = 20
    lava = 37.0
    att = None
    rope = 10.0
    t = 0
    gem_count = 0
    flash = 0
    pull = 0

    while True:
        t += 1

        # ---------- world generation ----------
        while next_x < cam + 130:
            gap = random.randint(20, 30) + min(8, next_x // 200)
            next_x += gap
            kind = 0
            if next_x > 350 and random.randint(0, 3) == 0:
                kind = 1
            if next_x > 700 and random.randint(0, 3) == 0:
                kind = 2
            anchors.append([next_x, random.randint(4, 12), kind, 0,
                            random.random() * 6.28])
            if random.randint(0, 1) == 0:
                gems.append([next_x - gap // 2 + random.randint(-4, 4),
                             random.randint(14, 30)])
            if next_x > 500 and random.randint(0, 4) == 0:
                bats.append([next_x - gap // 2, random.randint(12, 24),
                             random.random() * 6.28])

        # ---------- input ----------
        holding = thumby.buttonA.pressed() or thumby.buttonB.pressed()
        if holding and att is None:
            found = None
            bscore = 999.0
            bd = 0.0
            for a in anchors:
                if a[2] == 3:
                    continue
                ay = anchor_y(a, t)
                dx = a[0] - px
                dy = ay - py
                if dy > -3 or dx < -6:
                    continue
                d = math.sqrt(dx * dx + dy * dy)
                if d > MAXROPE:
                    continue
                s = d + (8 if dx < 2 else 0)
                if s < bscore:
                    bscore = s
                    found = a
                    bd = d
            if found is not None:
                att = found
                rope = max(MINROPE, bd)
                pull = 6
                flash = 2
        elif (not holding) and att is not None:
            att = None
            pull = 0
            vy -= 0.5
            vx = min(3.4, vx * 1.07)

        # ---------- physics ----------
        if att is not None:
            if thumby.buttonR.pressed():
                vx += 0.05
            if thumby.buttonL.pressed():
                vx -= 0.05
            if thumby.buttonU.pressed() and rope < MAXROPE:
                rope += 0.4
            if thumby.buttonD.pressed() and rope > MINROPE:
                rope -= 0.4
        else:
            if thumby.buttonR.pressed():
                vx += 0.02
            if thumby.buttonL.pressed():
                vx -= 0.02

        # grab yank: the hook reels you toward the anchor for a split second
        if att is not None and pull > 0:
            pull -= 1
            ay0 = anchor_y(att, t)
            ddx = att[0] - px
            ddy = ay0 - py
            dd = math.sqrt(ddx * ddx + ddy * ddy)
            if dd > 0.5:
                vx += ddx / dd * 0.45
                vy += ddy / dd * 0.45
            if rope > MINROPE:
                rope = max(MINROPE, rope - 0.7)

        vy += GRAV
        px += vx
        py += vy

        if att is not None:
            ay = anchor_y(att, t)
            dx = px - att[0]
            dy = py - ay
            d = math.sqrt(dx * dx + dy * dy)
            if d > rope and d > 0:
                nx = dx / d
                ny = dy / d
                px = att[0] + nx * rope
                py = ay + ny * rope
                vr = vx * nx + vy * ny
                if vr > 0:
                    vx -= vr * nx
                    vy -= vr * ny
            if att[2] == 2:
                att[3] += 1
                if att[3] > 40:
                    att[2] = 3
                    att = None
                    pull = 0

        vx *= 0.996
        if vx > 3.5:
            vx = 3.5
        if vx < -3.5:
            vx = -3.5
        if vy > 3.5:
            vy = 3.5
        if vy < -3.5:
            vy = -3.5
        if py < 1:
            py = 1.0
            vy = abs(vy) * 0.3
        if px < cam + 2:
            px = cam + 2
            if vx < 0:
                vx = 0.0

        # camera only moves forward
        target = px - 22
        if target > cam:
            cam += (target - cam) * 0.2

        # ---------- lava ----------
        lava -= 0.02 + min(0.04, px / 20000.0)
        if lava < 6:
            lava = 6.0

        # ---------- gems ----------
        for g in gems[:]:
            if abs(g[0] - px) < 4 and abs(g[1] - py) < 4:
                gems.remove(g)
                gem_count += 1
                lava = min(37.0, lava + 5)
                flash = 5

        # ---------- bats ----------
        dead = False
        for b in bats:
            bx = b[0] + math.sin(t * 0.05 + b[2]) * 6
            by = b[1] + math.sin(t * 0.1 + b[2]) * 6
            if abs(bx - px) < 4 and abs(by - py) < 4:
                dead = True

        if py + 1 >= lava:
            dead = True

        sc = int(px // 8) + gem_count * 10

        # ---------- cull ----------
        anchors = [a for a in anchors if a[0] > cam - 30 or a is att]
        gems = [g for g in gems if g[0] > cam - 10]
        bats = [b for b in bats if b[0] > cam - 20]

        # ---------- draw ----------
        c = int(cam)
        thumby.display.fill(0)

        # parallax stars
        for i in range(6):
            sx = (i * 37 + 5 - c // 4) % W
            sy = (i * 13) % 26 + 4
            thumby.display.setPixel(sx, sy, 1)

        for a in anchors:
            sx = int(a[0]) - c
            if sx < -4 or sx > W + 4:
                continue
            sy = int(anchor_y(a, t))
            k = a[2]
            if k == 0:
                thumby.display.drawRectangle(sx - 1, sy - 1, 3, 3, 1)
            elif k == 1:
                thumby.display.drawFilledRectangle(sx - 1, sy - 1, 3, 3, 1)
            elif k == 2:
                if a is att:
                    sx += t % 2
                thumby.display.setPixel(sx - 1, sy - 1, 1)
                thumby.display.setPixel(sx + 1, sy - 1, 1)
                thumby.display.setPixel(sx - 1, sy + 1, 1)
                thumby.display.setPixel(sx + 1, sy + 1, 1)
                thumby.display.setPixel(sx, sy, 1)

        for g in gems:
            sx = int(g[0]) - c
            if sx < -3 or sx > W + 3:
                continue
            sy = g[1]
            thumby.display.setPixel(sx, sy - 1, 1)
            thumby.display.setPixel(sx - 1, sy, 1)
            thumby.display.setPixel(sx, sy, 1)
            thumby.display.setPixel(sx + 1, sy, 1)
            thumby.display.setPixel(sx, sy + 1, 1)

        for b in bats:
            bx = int(b[0] + math.sin(t * 0.05 + b[2]) * 6) - c
            by = int(b[1] + math.sin(t * 0.1 + b[2]) * 6)
            if bx < -4 or bx > W + 4:
                continue
            thumby.display.setPixel(bx, by, 1)
            thumby.display.setPixel(bx - 1, by, 1)
            thumby.display.setPixel(bx + 1, by, 1)
            wy = by - 1 if (t // 4) % 2 == 0 else by + 1
            thumby.display.setPixel(bx - 2, wy, 1)
            thumby.display.setPixel(bx + 2, wy, 1)

        draw_lava(lava, c, t)

        spx = int(px) - c
        spy = int(py)
        if att is not None:
            thumby.display.drawLine(spx, spy, int(att[0]) - c,
                                    int(anchor_y(att, t)), 1)
        thumby.display.drawFilledRectangle(spx - 2, spy - 2, 5, 5, 0)
        thumby.display.drawFilledRectangle(spx - 1, spy - 1, 3, 3, 1)

        # HUD
        s = str(sc)
        thumby.display.drawFilledRectangle(0, 0, 6 * len(s) + 2, 9, 0)
        thumby.display.drawText(s, 1, 1, 1)
        if t < 75:
            thumby.display.drawText("HOLD A", 18, 18, 1)
        if flash > 0:
            flash -= 1
            thumby.display.drawRectangle(0, 0, W, H, 1)

        thumby.display.update()

        if dead:
            return sc


# ---------- main ----------
best = load_best()
while True:
    if menu() == 1:
        quit_game()
    final = play()
    new = final > best
    if new:
        best = final
        save_best(best)
    game_over(final, best, new)
