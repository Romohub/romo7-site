#!/usr/bin/env python3
"""Romo7 pixel-art generator.

Draws every asset on an integer pixel grid and writes compact SVGs
(one <path> per colour, rectangles merged from horizontal runs and
then stacked vertically) with shape-rendering="crispEdges".

Re-run:  python3 make_pixel.py [--out DIR] [--previews]
Default out: /home/claude/romo7-site/assets/pixel
"""
import os
import sys

OUT = "/home/claude/romo7-site/assets/pixel"
PREV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "previews")

# ---------------------------------------------------------------- palette
# Brand: ink, paper, white, yellow. Environment grey: one light grey.
# Mascot colours sampled from assets/romo-avatar.png with Pillow.
PAL = {
    "K": "#16191d",  # ink (site --ink); mascot outline #1e1b22 folded into it
    "P": "#fafaf7",  # paper (site --paper)
    "W": "#ffffff",  # white (screens, bubbles, sneaker highlights)
    "Y": "#ffd43b",  # brand yellow
    "L": "#d9dbd5",  # the one environment grey (shadows, floor, keys)
    # mascot
    "G": "#595553",  # hoodie / cap grey
    "D": "#2a262a",  # trousers / cap brim / dark fabric
    "S": "#ffbf81",  # fur / skin
    "O": "#f5934f",  # inner ear, neck shade, stripes
    "B": "#412321",  # hair tufts, sunglass lenses
    "R": "#e14622",  # cap patch red (also mug, rec dot)
    "C": "#fef5e6",  # sneaker cream
}


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[None] * w for _ in range(h)]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return None

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.set(i, j, c)

    def box(self, x, y, w, h, fill, line="K", shadow=None):
        """Outlined box; optional 1-cell hard shadow bottom-right."""
        if shadow:
            self.rect(x + 1, y + 1, w, h, shadow)
        self.rect(x, y, w, h, line)
        if fill:
            self.rect(x + 1, y + 1, w - 2, h - 2, fill)

    def rbox(self, x, y, w, h, fill, line="K", shadow=None):
        """Box with 1-cell rounded (clipped) corners."""
        if shadow:
            self.rect(x + 2, y + 1, w - 2, h, shadow)
            self.rect(x + 1, y + 2, w, h - 2, shadow)
        self.rect(x + 1, y, w - 2, h, line)
        self.rect(x, y + 1, w, h - 2, line)
        if fill:
            self.rect(x + 1, y + 1, w - 2, h - 2, fill)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for j in range(-r, r + 1):
            for i in range(-r, r + 1):
                if i * i + j * j <= r * r + r * 0.8:
                    self.set(cx + i, cy + j, c)

    def ring(self, cx, cy, r, c, fill=None):
        self.disc(cx, cy, r, c)
        if fill is not None:
            self.disc(cx, cy, r - 1, fill)
        else:
            for j in range(-r, r + 1):
                for i in range(-r, r + 1):
                    if i * i + j * j <= (r - 1) ** 2 + (r - 1) * 0.8:
                        self.set(cx + i, cy + j, None)

    def sprite(self, rows, x, y, flip=False):
        for j, row in enumerate(rows):
            if flip:
                row = row[::-1]
            for i, ch in enumerate(row):
                if ch not in ". ":
                    self.set(x + i, y + j, ch)

    def tri_right(self, x, y, h, c):
        """Play triangle pointing right, height h (odd)."""
        half = h // 2
        for j in range(h):
            w = half - abs(j - half) + 1
            self.hline(x, y + j, w, c)

    # ------------------------------------------------------------ output
    def svg(self, scale_hint=None, title=None):
        by = {}
        for y in range(self.h):
            x = 0
            while x < self.w:
                c = self.px[y][x]
                if c is None:
                    x += 1
                    continue
                x0 = x
                while x < self.w and self.px[y][x] == c:
                    x += 1
                by.setdefault(c, []).append((x0, y, x - x0))
        paths = []
        order = list(PAL.keys())
        for c in sorted(by, key=lambda k: order.index(k)):
            runs = by[c]
            # merge identical runs on consecutive rows into rectangles
            open_ = {}
            rects = []
            for (x0, y, w) in runs:
                key = (x0, w)
                if key in open_ and open_[key][1] + open_[key][3] == y:
                    r = open_[key]
                    r[3] += 1
                else:
                    r = [x0, y, w, 1]
                    rects.append(r)
                    open_[key] = r
            d = "".join(f"M{x} {y}h{w}v{h}h-{w}z" for x, y, w, h in rects)
            paths.append(f'<path fill="{PAL[c]}" d="{d}"/>')
        wh = ""
        if scale_hint:
            wh = f' width="{self.w * scale_hint}" height="{self.h * scale_hint}"'
        t = f"<title>{title}</title>" if title else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}"'
                f'{wh} shape-rendering="crispEdges">{t}' + "".join(paths) + "</svg>\n")


def mirror(half):
    """Build a symmetric sprite from its left half (even width)."""
    return [r + r[::-1] for r in half]


# ---------------------------------------------------------------- mascot
# Redrawn on a clean 24-col grid from romo-avatar.png (the PNG itself is
# resampled, not on an integer grid, so it is re-authored, not traced).
MASCOT_HALF = [
    "....KK......",  # 0  ears
    "...KOK......",  # 1
    "...KOOK.KKKK",  # 2  cap crown
    "...KOOKKGGGG",  # 3
    "...KOOGGGRRR",  # 4  red patch
    "...KKGGGGRWW",  # 5
    "...KGGGGGRRR",  # 6
    "..KGGGGGGGGG",  # 7
    ".KGGGGGGGGGG",  # 8
    "KKDDDDDDDDDD",  # 9  brim
    "KBKKKKKKKKKK",  # 10
    "KBBKSSSSSSSS",  # 11 forehead
    "KBBKKKKKKKKK",  # 12 glasses bar
    "KBKBWBBBBKSS",  # 13 lens + glint
    ".KKBBBBBBKSS",  # 14
    "..KKKKKKKKSS",  # 15
    "..KSSSSSSSSK",  # 16 nose
    "..KOOSSSSSSK",  # 17 stripe / philtrum
    "..KSSSSSSKSS",  # 18 smile corner
    "..KOOSSSSSKK",  # 19 stripe / smile
    "...KSSSSSSSS",  # 20
    "....KKSSSSSS",  # 21
    "......KKKKOO",  # 22 chin / neck
    "....KKKKKKKK",  # 23 collar
    "..KKGGGGGGGG",  # 24
    ".KGGGGGGGGGG",  # 25
    "KGGGGGGGGGGG",  # 26
    "KGGDGGGGGGGG",  # 27
    "KGGDGGGGGGGG",  # 28
    "KGGDGGGGGGGG",  # 29
    "KGGDGGGGGGGG",  # 30
    "KGGDGGGGGGGG",  # 31
    "KGGDGGGGGGGG",  # 32
    "KGGDGGGGGGGG",  # 32b
    "KGGDKKKKKKKK",  # 33 hem
    "KSSKDDDDDDDD",  # 34 hands
    ".KKKDDDDDDDD",  # 35
    "...KDDDDDDDK",  # 36 legs
    "...KDDDDDDDK",  # 37
    "...KDDDDDDDK",  # 38
    "...KDDDDDDDK",  # 39
    "...KDDDDDDDK",  # 39b
    "...KDDDDDDDK",  # 39c
    "..KKKKKKKKK.",  # 40 shoes
    ".KCCWKKKKKK.",  # 41
    ".KCCCCCCCCK.",  # 42
    "..KKKKKKKK..",  # 43
]
MASCOT = mirror(MASCOT_HALF)
MW, MH = len(MASCOT[0]), len(MASCOT)
HEM = next(i for i, r in enumerate(MASCOT) if r.startswith("KGGDK"))  # hoodie hem row


def mascot_on(cv, x, y, rows=None):
    cv.sprite(MASCOT if rows is None else rows, x, y)


# ---------------------------------------------------------------- tiny font
FONT = {
    "r": ["....", "K.KK", "KK..", "K...", "K..."],
    "7": ["KKKK", "...K", "..K.", ".K..", ".K.."],
    "?": [".KKK.", "K...K", "...K.", "..K..", ".....", "..K.."],
}


R7_BIG = [
    "KKKKK..KKKKKK",
    "KK..KK.....KK",
    "KKKKK.....KK.",
    "KK.KK....KK..",
    "KK..KK..KK...",
    "KK..KK..KK...",
]


CHECK7 = [
    ".......",
    "......K",
    ".....KK",
    "K...KK.",
    "KK.KK..",
    ".KKK...",
    "..K....",
]


def glyph(cv, ch, x, y, c="K", s=1):
    for j, row in enumerate(FONT[ch]):
        for i, v in enumerate(row):
            if v != ".":
                cv.rect(x + i * s, y + j * s, s, s, c)


# ---------------------------------------------------------------- hero
def hero():
    W, H = 96, 64
    cv = Canvas(W, H)
    floor = 61
    dy = 44  # top of desk slab

    # yellow highlighter block behind the scene (the memorable shape)
    cv.rect(20, 3, 60, dy - 3, "Y")
    cv.hline(3, floor, 90, "L")

    # framed R7 tile on the wall, left
    cv.box(2, 8, 17, 12, "Y", shadow="L")
    cv.sprite(R7_BIG, 4, 11)

    # ---- monitor (right)
    mx, my, mw, mh = 55, 7, 37, 27
    cv.box(mx, my, mw, mh, "P", shadow="K")
    # vertical video frame (9:16-ish)
    vx, vy = mx + 3, my + 3
    cv.box(vx, vy, 12, 21, "K")
    cv.rect(vx + 1, vy + 1, 10, 19, "D")
    cv.tri_right(vx + 5, vy + 6, 7, "Y")
    cv.rect(vx + 2, vy + 2, 2, 2, "R")          # rec dot
    cv.hline(vx + 2, vy + 17, 8, "G")           # timeline
    cv.hline(vx + 2, vy + 17, 5, "Y")
    # chat bubble with check
    bx, by = mx + 17, my + 3
    cv.rbox(bx, by, 17, 11, "W")
    for j in range(3):
        cv.hline(bx + 3, by + 10 + j, 3 - j, "K")
    cv.hline(bx + 4, by + 10, 1, "W")
    cv.rect(bx + 2, by + 2, 7, 7, "Y")
    cv.sprite(CHECK7, bx + 2, by + 2)
    cv.hline(bx + 10, by + 3, 5, "K")
    cv.hline(bx + 10, by + 6, 4, "L")
    # reply bubble
    cv.rbox(bx + 4, by + 14, 13, 6, "L", line="L")
    cv.hline(bx + 6, by + 16, 7, "W")
    # stand
    cv.rect(mx + 17, my + mh + 1, 5, dy - my - mh - 3, "K")
    cv.rect(mx + 12, dy - 2, 15, 2, "K")

    # ---- desk lamp (left): base, two-segment arm, shade aiming at keyboard
    cv.rect(15, dy - 2, 9, 2, "K")
    cv.line(18, dy - 3, 13, 32, "K"); cv.line(19, dy - 3, 14, 32, "K")
    cv.line(13, 31, 21, 24, "K"); cv.line(14, 31, 22, 24, "K")
    cv.rect(13, 31, 2, 2, "G")                    # elbow joint
    shade = [
        "...KKK...",
        "..KDDDK..",
        ".KDDDDDK.",
        "KDDDDDDDK",
        "KKKKKKKKK",
        "...WWW...",
    ]
    cv.sprite(shade, 18, 21)

    # ---- mascot, seated behind the desk (upper body)
    sx, sy = 30, dy - HEM
    mascot_on(cv, sx, sy, MASCOT[:HEM])

    # ---- desk
    cv.rect(5, dy, 88, 3, "K")
    cv.hline(6, dy + 1, 86, "G")
    cv.rect(8, dy + 3, 2, floor - dy - 3, "K")
    cv.rect(88, dy + 3, 2, floor - dy - 3, "K")
    # keyboard + paws
    cv.rect(32, dy - 3, 20, 3, "K")
    cv.hline(33, dy - 2, 18, "L")
    for i in range(34, 50, 2):
        cv.set(i, dy - 2, "W")
    cv.sprite(["KKKK", "KSSK"], 32, dy - 4)
    cv.sprite(["KKKK", "KSSK"], 48, dy - 4)
    # mug with steam
    cv.box(80, dy - 6, 6, 6, "R")
    cv.hline(81, dy - 5, 4, "R")
    cv.sprite(["KK", ".K", "KK"], 86, dy - 5)
    cv.sprite(["K.", ".K", "K."], 82, dy - 10)
    cv.sprite(["K.", ".K", "K."], 84, dy - 11)
    # sticky note
    cv.rect(87, dy - 4, 5, 4, "Y")
    cv.hline(87, dy - 4, 5, "K")
    cv.hline(88, dy - 2, 3, "K")

    # ---- legs and sneakers under the desk (seated, feet on the floor)
    shoes = MASCOT[-4:]
    top = dy + 3
    bot = floor - len(shoes)
    for lx in (sx + 3, sx + 12):
        cv.rect(lx, top, 9, bot - top + 1, "K")
        cv.rect(lx + 1, top, 7, bot - top + 1, "D")
    mascot_on(cv, sx, bot + 1, shoes)
    return cv


# ---------------------------------------------------------------- icons
def icon_base():
    return Canvas(32, 32)


def icon_ad():
    cv = icon_base()
    cv.rbox(9, 2, 15, 27, "K", shadow="L")
    cv.rect(11, 5, 11, 19, "Y")
    cv.hline(14, 3, 5, "G")
    cv.rect(15, 25, 3, 2, "G")
    cv.tri_right(14, 9, 9, "K")
    cv.hline(12, 21, 9, "K")
    cv.hline(12, 21, 4, "R")
    # sparkle (ad)
    for (x, y) in [(27, 4), (27, 6), (26, 5), (28, 5), (4, 22), (4, 24), (3, 23), (5, 23)]:
        cv.set(x, y, "K")
    return cv


def icon_qa():
    cv = icon_base()
    cv.rbox(3, 4, 25, 18, "W", shadow="L")
    # tail
    for j in range(4):
        cv.hline(7, 21 + j, 4 - j, "K")
    cv.hline(8, 21, 2, "W")
    cv.set(8, 22, "W")
    cv.disc(15, 12, 5, "Y")
    for (i, j) in [(11, 12), (12, 13), (13, 14), (14, 15), (15, 14), (16, 13), (17, 12), (18, 11), (19, 10)]:
        cv.set(i, j, "K"); cv.set(i, j - 1, "K")
    return cv


def icon_research():
    cv = icon_base()
    cv.box(4, 2, 18, 24, "W", shadow="L")
    cv.rect(17, 2, 5, 5, None)
    cv.rect(17, 2, 1, 5, "K"); cv.rect(17, 6, 5, 1, "K"); cv.line(17, 2, 21, 6, "K")
    for k, w in enumerate([10, 12, 8, 11, 6]):
        cv.hline(7, 9 + k * 3, w, "L")
    cv.hline(7, 9, 6, "K")
    # magnifier
    cv.disc(19, 18, 6, "K")
    cv.disc(19, 18, 4, "Y")
    cv.rect(17, 15, 2, 2, "W")
    for d in range(5):
        cv.rect(23 + d, 22 + d, 3, 2, "K")
    return cv


def icon_video():
    cv = icon_base()
    # clapper top (striped, tilted look via steps)
    cv.box(4, 6, 24, 6, "W", shadow="L")
    for i in range(6, 26, 6):
        cv.rect(i, 7, 3, 4, "K")
    cv.rect(4, 3, 3, 4, "K")  # hinge-ish slant
    cv.line(4, 3, 26, 1, "K"); cv.line(4, 4, 26, 2, "K")
    cv.box(4, 11, 24, 17, "D", shadow="L")
    cv.tri_right(13, 14, 11, "Y")
    return cv


def icon_localize():
    cv = icon_base()
    # back bubble (yellow) top-left
    cv.rbox(2, 3, 18, 13, "Y", shadow="L")
    for j in range(3):
        cv.hline(5, 15 + j, 3 - j, "K")
    cv.set(6, 15, "Y")
    # RTL-ish line marks (aligned right) - no text
    cv.hline(9, 7, 8, "K"); cv.hline(12, 10, 5, "K")
    cv.set(9, 6, "K"); cv.set(13, 11, "K")  # dots as nods to Persian letters
    # front bubble (white) bottom-right
    cv.rbox(12, 13, 18, 13, "W", shadow="L")
    for j in range(3):
        cv.hline(24 + j, 25 + j, 3 - j, "K")
    cv.set(25, 25, "W")
    cv.hline(15, 17, 8, "K"); cv.hline(15, 20, 11, "K")
    return cv


def icon_clip():
    cv = icon_base()
    # film strip
    cv.box(2, 17, 28, 12, "D", shadow="L")
    for i in range(4, 29, 4):
        cv.rect(i, 18, 2, 1, "W"); cv.rect(i, 27, 2, 1, "W")
    cv.rect(4, 20, 7, 6, "G"); cv.rect(13, 20, 7, 6, "Y"); cv.rect(22, 20, 6, 6, "G")
    for j in range(15, 31, 2):           # dashed cut line
        cv.set(12, j, "K")
    # scissors: red handle rings on the left, blades crossing to the right
    for cy in (4, 12):
        cv.disc(6, cy, 3, "K"); cv.disc(6, cy, 2, "R"); cv.set(6, cy, "P")
    for k in range(19):
        x = 9 + k
        y1 = 5 + round(k * 6 / 18)        # upper ring -> lower tip
        y2 = 11 - round(k * 6 / 18)       # lower ring -> upper tip
        cv.rect(x, y1, 1, 2, "K"); cv.rect(x, y2, 1, 2, "K")
    cv.rect(16, 7, 3, 3, "Y"); cv.set(17, 8, "K")   # pivot
    return cv


def icon_prompt():
    cv = icon_base()
    # notebook with spiral + a prompt card
    cv.box(5, 3, 20, 26, "W", shadow="L")
    cv.rect(5, 3, 4, 26, "K")
    for j in range(6, 28, 4):
        cv.rect(4, j, 3, 1, "G")
    cv.hline(11, 8, 10, "K")
    cv.hline(11, 11, 8, "L"); cv.hline(11, 14, 11, "L")
    # yellow prompt card tucked in
    cv.box(15, 16, 14, 10, "Y", shadow="K")
    cv.sprite(["K..", ".K.", "K.."], 17, 19)   # > prompt caret
    cv.hline(21, 21, 5, "K")
    return cv


# ---------------------------------------------------------------- divider
def divider():
    cv = Canvas(120, 10)
    cv.hline(0, 5, 44, "L"); cv.hline(76, 5, 44, "L")
    for x in (46, 72):
        cv.rect(x, 4, 2, 2, "K")
    cv.box(51, 0, 18, 10, "Y")
    cv.sprite(R7_BIG, 54, 2)
    return cv


# ---------------------------------------------------------------- 404
def lost():
    W, H = 64, 64
    cv = Canvas(W, H)
    floor = 60
    cv.hline(4, floor, 56, "L")
    # dotted wandering path behind
    # signpost (left) with arrows pointing both ways
    cv.rect(9, 22, 2, floor - 22, "K")
    cv.box(3, 24, 13, 6, "W")
    cv.set(2, 26, "K"); cv.set(2, 27, "K"); cv.set(1, 26, None)
    cv.hline(5, 26, 8, "L"); cv.hline(5, 27, 8, "L")
    cv.box(5, 31, 13, 6, "Y")
    cv.set(18, 33, "K"); cv.set(18, 34, "K")
    cv.hline(7, 33, 8, "K"); cv.hline(7, 34, 8, "K")
    # mascot (full body), standing on floor
    mx = 30
    my = floor - MH
    mascot_on(cv, mx, my)
    # head-scratch: raise right hand next to the cap
    # big question mark above, yellow with ink outline
    q = [
        "..KKKKKKKK..",
        ".KYYYYYYYYK.",
        "KYYYKKKKYYYK",
        "KYYK....KYYK",
        "KKKK....KYYK",
        "......KKYYYK",
        ".....KYYYYK.",
        ".....KYYKK..",
        ".....KYYK...",
        ".....KKKK...",
        "............",
        ".....KKKK...",
        ".....KYYK...",
        ".....KYYK...",
        ".....KKKK...",
    ]
    cv.sprite(q, 51, 0)
    # small sweat drop
    cv.sprite([".K.", "KWK", "KWK", ".K."], 26, 14)
    return cv


ASSETS = {
    "hero": hero, "ad": icon_ad, "qa": icon_qa, "research": icon_research,
    "video": icon_video, "localize": icon_localize, "clip": icon_clip,
    "prompt": icon_prompt, "divider": divider, "lost": lost,
}


def main():
    out = OUT
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
    os.makedirs(out, exist_ok=True)
    for name, fn in ASSETS.items():
        cv = fn()
        s = cv.svg()
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(s)
        print(f"{name}.svg  {cv.w}x{cv.h}  {len(s)} bytes")


if __name__ == "__main__":
    main()
