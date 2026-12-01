#!/usr/bin/env python3
"""Pixel frames for the Claude buddy widget.

Builds every frame on a 28 x 11 grid, writes them into applet.js between the
BUDDY FRAMES markers, and can render preview GIFs:

    python3 tools/buddy_frames.py            # update applet.js
    python3 tools/buddy_frames.py --also FILE...   # and other files with the markers (seo-tool claude-pulse.js)
    python3 tools/buddy_frames.py --preview DIR

Grid characters: . empty, B body (widget colour), E eye, H handle, M hammer
head, m hammer head shade, P plank, S spark, s dim spark, Z sleep z, ! alert.
"""
import os
import re
import sys

W, H = 28, 11
HERE = os.path.dirname(os.path.abspath(__file__))
APPLET = os.path.join(HERE, "..", "pc-pulse@puneet", "files", "pc-pulse@puneet", "applet.js")

# The critter in "quadrant" rows; each row is drawn two units tall because the
# terminal block characters it comes from are twice as tall as they are wide.
CRITTER = [
    "...BBBBBBBBBBBB...",
    "...BBEBBBBBBEBB...",
    ".BBBBBBBBBBBBBBBB.",
    "...BBBBBBBBBBBB...",
    "....B.B....B.B....",
]


def blank():
    return [["."] * W for _ in range(H)]


def put(g, x, y, ch):
    if 0 <= x < W and 0 <= y < H:
        g[y][x] = ch


def critter(g, top, eyes="open", legs=2, lift=None):
    """top: first unit row; eyes: open | shut; legs: leg height in units (1 = squashed);
    lift: "left" or "right" raises that pair of feet one unit (a foot tap)."""
    y = top
    for qy, row in enumerate(CRITTER):
        rows = legs if qy == 4 else 2
        for r in range(rows):
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                if ch == "E" and eyes == "shut" and r == 0:
                    ch = "B"
                if ch == "B" and qy == 0 and r == 0:
                    ch = "K"            # lit top edge
                elif ch == "B" and (qy == 4 or (qy == 3 and r == 1)):
                    ch = "N"            # shaded underside and legs
                if qy == 4 and r == 1 and ((lift == "left" and dx < 9) or (lift == "right" and dx >= 9)):
                    continue
                put(g, dx, y, ch)
            y += 1
    return top + 5   # lower arm row (the hand)


def plank(g):
    for x in range(19, W):
        put(g, x, 10, "P")


def hammer_upright(g):
    # standing on its head on the plank, handle up
    for x in range(21, 26):
        put(g, x, 8, "M")
        put(g, x, 9, "m")
    for y in range(5, 8):
        put(g, 23, y, "H")


def hammer_raised(g, hand):
    for y in range(hand - 3, hand + 1):
        put(g, 17, y, "H")
    for x in range(16, 21):
        put(g, x, hand - 5, "M")
        put(g, x, hand - 4, "m")


def hammer_swing(g, hand, streak):
    for i in range(1, 4):
        put(g, 17 + i, hand - i, "H")
    cx, cy = 21, hand - 4
    for i in (-1, 0, 1):
        put(g, cx + i, cy + i, "m")
        put(g, cx + i + 1, cy + i - 1, "M")
    if streak:
        for x, y in ((18, 0), (16, 1)):
            put(g, x, y, "s")


def hammer_down(g, hand):
    for x in range(17, 21):
        put(g, x, hand, "H")
    for y in range(hand - 2, hand + 3):
        put(g, 21, y, "M")
        put(g, 22, y, "m")


def sparks(g, big):
    pts = ((19, 9), (18, 8), (24, 9), (25, 8), (19, 5), (24, 4), (26, 6)) if big else ((18, 7), (26, 7))
    for x, y in pts:
        put(g, x, y, "S" if big else "s")


def zee(g, x, y, small=False):
    if small:
        for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 2), (1, 2)):
            put(g, x + dx, y + dy, "Z")
        return
    for dx in range(3):
        put(g, x + dx, y, "Z")
        put(g, x + dx, y + 2, "Z")
    put(g, x + 1, y + 1, "Z")


def frames():
    f = {}

    def resting(eyes="open"):
        g = blank()
        critter(g, 1, eyes=eyes)
        plank(g)
        hammer_upright(g)
        return g

    f["idle"] = resting()
    f["blink"] = resting("shut")
    for side in ("left", "right"):
        g = blank()
        critter(g, 1, lift=side)
        plank(g)
        hammer_upright(g)
        f["tap_" + side] = g
    g = blank()
    critter(g, 0)
    plank(g)
    hammer_upright(g)
    f["hop"] = g

    g = resting()
    for x in (18, 19):
        for y in (0, 1, 2):
            put(g, x, y, "!")
        put(g, x, 4, "!")
    f["wait"] = g
    f["wait_off"] = resting()

    for i, zs in enumerate((((16, 2, True),), ((16, 2, True), (19, 0, False)), ((19, 0, False),))):
        g = resting("shut")
        for zx, zy, small in zs:
            zee(g, zx, zy, small)
        f["sleep%d" % i] = g

    # work cycle: hop and raise, swing, bonk (squash), recoil
    g = blank()
    hand = critter(g, 0)
    plank(g)
    hammer_raised(g, hand)
    f["work0"] = g

    g = blank()
    hand = critter(g, 1)
    plank(g)
    hammer_swing(g, hand, True)
    f["work1"] = g

    g = blank()
    hand = critter(g, 2, eyes="shut", legs=1)
    plank(g)
    hammer_down(g, hand)
    sparks(g, True)
    f["work2"] = g

    g = blank()
    hand = critter(g, 1)
    plank(g)
    hammer_swing(g, hand, False)
    sparks(g, False)
    f["work3"] = g

    # typing on a laptop that sits on the plank, code scrolling on its screen
    code = ["QQ.q", "Qq..", "QQQ.", ".qQQ", "Qq.Q", "QQ.."]
    for i in range(4):
        g = blank()
        critter(g, 1)
        plank(g)
        for x in range(21, 27):
            put(g, x, 4, "X")
            put(g, x, 8, "X")
        for y in range(5, 8):
            put(g, 21, y, "X")
            put(g, 26, y, "X")
            line = code[(i + y - 5) % len(code)]
            for k, ch in enumerate(line):
                put(g, 22 + k, y, ch if ch != "." else "Y")
        for x in range(19, 27):
            put(g, x, 9, "k")
        put(g, 17, 7, "B")
        if i % 2 == 0:
            put(g, 18, 8, "B")           # hand down on the keys
            put(g, 20, 9, "Q")           # the key lights up
        else:
            put(g, 18, 7, "B")           # hand lifted
        f["type%d" % i] = g

    # watering a plant that grows over the run (stage 0 to 4), two drip phases
    for stage in range(5):
        for ph in range(2):
            g = blank()
            critter(g, 1)
            plank(g)
            put(g, 17, 3, "v"); put(g, 18, 3, "v")
            for y in (4, 5):
                for x in (17, 18, 19):
                    put(g, x, y, "V")
            put(g, 20, 5, "v"); put(g, 21, 6, "v")
            put(g, 21 + ph, 7, "R")
            for x in range(22, 27):
                put(g, x, 8, "o")
            for x in range(23, 26):
                put(g, x, 9, "o")
            for h in range(stage):
                put(g, 24, 7 - h, "l")
            if stage >= 2:
                put(g, 25, 6, "l")
            if stage >= 3:
                put(g, 23, 5, "l")
            if stage >= 4:
                for x, y in ((24, 2), (23, 3), (25, 3)):
                    put(g, x, y, "f")
                put(g, 24, 3, "S")
            f["water%d%d" % (stage, ph)] = g
    return f


def as_js(f):
    out = ["// BEGIN BUDDY FRAMES (generated by tools/buddy_frames.py from buddy_scene.js, do not edit by hand)",
           "var BUDDY_W = %d, BUDDY_H = %d;" % (W, H),
           "var BUDDY = {"]
    for name, g in f.items():
        out.append("    %s: [" % name)
        for row in g:
            out.append('        "%s",' % "".join(row))
        out.append("    ],")
    out.append("};")
    out.append("")
    out.append(open(os.path.join(HERE, "buddy_scene.js"), encoding="utf-8").read().rstrip("\n"))
    out.append("// END BUDDY FRAMES")
    return "\n".join(out)


PALETTE = {
    "B": (217, 119, 87, 255), "K": (234, 151, 122, 255), "N": (184, 95, 66, 255), "E": (38, 24, 18, 255), "H": (176, 122, 69, 255),
    "M": (214, 221, 230, 255), "m": (141, 150, 163, 255), "P": (120, 84, 52, 255),
    "S": (255, 224, 102, 255), "s": (255, 224, 102, 140), "Z": (232, 238, 248, 230),
    "!": (255, 213, 79, 255), "X": (42, 47, 58, 255), "Y": (18, 50, 74, 255), "Q": (124, 224, 138, 255),
    "q": (233, 152, 123, 255), "k": (184, 192, 204, 255), "V": (63, 174, 124, 255), "v": (43, 125, 88, 255),
    "R": (110, 180, 255, 230), "o": (192, 104, 63, 255), "l": (108, 194, 74, 255), "f": (255, 143, 177, 255),
}


def preview(f, outdir):
    from PIL import Image, ImageDraw
    os.makedirs(outdir, exist_ok=True)

    def render(g, scale, bg):
        im = Image.new("RGBA", (W * scale, H * scale), bg)
        d = ImageDraw.Draw(im)
        for y, row in enumerate(g):
            for x, ch in enumerate(row):
                if ch in PALETTE:
                    c = PALETTE[ch]
                    a = c[3] / 255
                    col = tuple(int(c[i] * a + bg[i] * (1 - a)) for i in range(3)) + (255,)
                    d.rectangle([x * scale, y * scale, x * scale + scale - 1, y * scale + scale - 1], fill=col)
        return im

    bg = (118, 132, 172, 255)   # PC Pulse glass, mid tone
    seq = [("work0", 220), ("work1", 90), ("work2", 170), ("work3", 110)] * 3 + \
          [("idle", 900), ("blink", 140), ("idle", 600), ("wait", 450), ("wait_off", 300), ("wait", 450),
           ("sleep0", 650), ("sleep1", 650), ("sleep2", 650)]
    for scale, name in ((12, "buddy_zoom.gif"), (2, "buddy_actual.gif")):
        ims = [render(f[k], scale, bg).convert("P", palette=Image.ADAPTIVE) for k, _ in seq]
        ims[0].save(os.path.join(outdir, name), save_all=True, append_images=ims[1:],
                    duration=[ms for _, ms in seq], loop=0, disposal=2)
    sheet = Image.new("RGBA", ((W + 2) * 10 * 4, (H + 2) * 10 * 4), (40, 40, 48, 255))
    for i, (k, g) in enumerate(f.items()):
        sheet.paste(render(g, 10, bg), ((i % 4) * (W + 2) * 10, (i // 4) * (H + 2) * 10))
    sheet.save(os.path.join(outdir, "buddy_sheet.png"))


def main():
    f = frames()
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        preview(f, sys.argv[2])
        print("previews in", sys.argv[2])
        return
    targets = [APPLET]
    if len(sys.argv) > 2 and sys.argv[1] == "--also":
        targets += sys.argv[2:]
    block = as_js(f)
    for path in targets:
        src = open(path, encoding="utf-8").read()
        new, n = re.subn(r"// BEGIN BUDDY FRAMES.*?// END BUDDY FRAMES", lambda m: block, src, flags=re.S)
        if n != 1:
            sys.exit("BUDDY FRAMES markers not found in " + path)
        if new != src:
            open(path, "w", encoding="utf-8").write(new)
        print(path, "updated" if new != src else "unchanged")


if __name__ == "__main__":
    main()
