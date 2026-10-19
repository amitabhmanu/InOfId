#!/usr/bin/env python3
"""Strip 21: Statutor. Draws the strip as SVG in the house style, renders via Chromium."""
import math, random

W, H = 2170, 725
random.seed(21)

def P(d, w=4, fill="none", extra=""):
    return f'<path d="{d}" stroke="#111" stroke-width="{w}" fill="{fill}" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke" {extra}/>'

def L(x1, y1, x2, y2, w=4):
    return P(f"M {x1} {y1} L {x2} {y2}", w)

def G(content, tx=0, ty=0, s=1, sx=None):
    sx = s if sx is None else sx
    return f'<g transform="translate({tx} {ty}) scale({sx} {s})">{content}</g>'

def hatch(x0, y0, x1, y1, gap=9, w=1.6, angle=1.0, jitter=2):
    """Diagonal pen hatching inside a box (clipped by caller)."""
    out = []
    h = y1 - y0
    x = x0 - h * angle
    while x < x1:
        j = random.uniform(-jitter, jitter)
        out.append(L(round(x + j, 1), y1, round(x + h * angle + j, 1), y0, w))
        x += gap + random.uniform(-1.5, 1.5)
    return "".join(out)

# ---------------------------------------------------------------- characters
def specs_head(mood="talk"):
    """Specs: big square glasses, swept-up quiff, long nose. Faces right, 3/4. Head centre ~ (0,0)."""
    s = []
    WF = 'fill="#fff"'
    # face silhouette (white, to occlude) then lines
    s.append(P("M -30 -22 C -34 6 -30 30 -16 46 C -6 56 10 57 20 47 C 30 37 33 14 33 -6 C 33 -20 30 -28 26 -32 Z", 0.1, "#fff"))
    s.append(P("M -30 -22 C -34 6 -30 30 -16 46 C -6 56 10 57 20 47 C 30 37 33 14 33 -6"))
    # ear
    s.append(P("M -29 -4 C -40 -9 -42 10 -30 14", 3.5))
    s.append(P("M -33 0 C -36 3 -35 7 -32 8", 2))
    # quiff
    s.append(P("M -31 -18 C -38 -40 -24 -58 -2 -60 C 14 -64 30 -74 46 -66 C 38 -62 42 -56 46 -46 C 40 -44 38 -36 34 -24", 4, "#fff"))
    s.append(P("M -18 -50 C -6 -56 10 -58 26 -64", 2.2))
    s.append(P("M -24 -38 C -12 -46 6 -48 20 -52", 2.2))
    s.append(P("M 30 -60 C 36 -58 40 -54 42 -50", 2))
    s.append(P("M 34 -26 C 36 -34 40 -40 44 -44", 2.2))
    # glasses
    s.append(P("M -18 -18 L 3 -18 L 3 2 L -17 2 Z", 4.5))
    s.append(P("M 9 -18 L 33 -18 L 32 2 L 9 2 Z", 4.5))
    s.append(L(3, -12, 9, -12, 3.5)); s.append(L(-18, -14, -29, -12, 3.5))
    if mood in ("smug", "sip"):
        s.append(P("M -13 -7 C -9 -10 -4 -10 -1 -7", 2.6)); s.append(P("M 13 -7 C 17 -10 23 -10 27 -7", 2.6))
    else:
        s.append(P("M -12 -8 L -2 -8", 2.4)); s.append(P("M 14 -8 L 25 -8", 2.4))
        s.append(P("M -6 -7 m -2 0 a 2 2 0 1 0 4 0 a 2 2 0 1 0 -4 0", 2.6, "#111"))
        s.append(P("M 20 -7 m -2 0 a 2 2 0 1 0 4 0 a 2 2 0 1 0 -4 0", 2.6, "#111"))
    # nose (long, as in the originals)
    s.append(P("M 8 2 C 12 12 24 20 22 27 C 20 31 13 30 10 27", 3.5))
    # mouth
    if mood == "talk":
        s.append(P("M 2 37 C 8 42 16 42 22 36 C 16 38 8 38 2 37 Z", 3, "#111"))
    elif mood == "smug":
        s.append(P("M 3 37 C 9 41 16 40 21 35", 3.2))
    elif mood == "sip":
        s.append(P("M 6 38 C 10 39 15 39 19 37", 3))
    else:
        s.append(P("M 4 38 L 20 37", 3))
    # cheek line
    s.append(P("M -22 18 C -20 26 -18 32 -14 36", 2))
    return "".join(s)


def curly_head(mood="talk"):
    """Curly: round face, mop of curly hair, wide eyes, no glasses. Faces left, 3/4."""
    s = []
    s.append(P("M 30 -14 C 34 10 28 34 10 44 C -4 52 -22 46 -30 32 C -36 20 -36 0 -32 -14 Z", 0.1, "#fff"))
    s.append(P("M 30 -10 C 34 12 28 34 10 44 C -4 52 -22 46 -30 32 C -36 20 -36 2 -33 -10"))
    # ear on the right
    s.append(P("M 30 0 C 42 -4 42 16 30 16", 3.5))
    # curly mop: ring of loops
    loops = []
    cx, cy = 0, -22
    for i in range(15):
        a = math.pi * (1.02 + i / 14 * 1.0)
        r = 38 + random.uniform(-3, 3)
        x = cx + r * math.cos(a); y = cy + r * 0.85 * math.sin(a)
        rr = 9 + random.uniform(-2, 2)
        loops.append(f"M {x - rr:.1f} {y:.1f} a {rr:.1f} {rr*0.9:.1f} 0 1 1 {rr*1.6:.1f} {rr*0.5:.1f}")
    s.append(P("M -40 -10 C -46 -40 -24 -66 4 -64 C 30 -64 46 -44 40 -8 C 30 -22 -26 -22 -40 -10 Z", 0.1, "#fff"))
    s.append(P(" ".join(loops), 3.2))
    for (x, y) in [(-18, -40), (2, -46), (20, -38)]:
        s.append(P(f"M {x} {y} a 6 5 0 1 1 9 3", 2.4))
    s.append(P("M -36 -12 C -34 -4 -36 4 -38 8", 3))  # side lock
    # wide eyes
    ey = -2
    for ex in (-18, 6):
        if mood == "nod":
            s.append(P(f"M {ex-8} {ey} C {ex-4} {ey+6} {ex+4} {ey+6} {ex+8} {ey}", 3))
            continue
        s.append(P(f"M {ex-8} {ey} a 8 9 0 1 0 16 0 a 8 9 0 1 0 -16 0", 3))
        if mood == "blank":
            s.append(P(f"M {ex-1} {ey} m -2 0 a 2 2 0 1 0 4 0 a 2 2 0 1 0 -4 0", 3, "#111"))
        else:
            s.append(P(f"M {ex-4} {ey+1} m -2.5 0 a 2.5 2.5 0 1 0 5 0 a 2.5 2.5 0 1 0 -5 0", 3, "#111"))
    # brows
    if mood == "ask":
        s.append(P("M -26 -16 C -22 -21 -14 -21 -10 -17", 3)); s.append(P("M 0 -19 C 4 -23 12 -22 15 -18", 3))
    else:
        s.append(P("M -26 -14 L -11 -15", 3)); s.append(P("M 0 -15 L 14 -14", 3))
    # nose, small
    s.append(P("M -8 6 C -14 14 -16 18 -10 20", 3))
    # mouth
    if mood == "ask":
        s.append(P("M -16 31 a 5 6 0 1 0 10 0 a 5 6 0 1 0 -10 0", 3, "#111"))
    elif mood == "talk":
        s.append(P("M -22 30 C -16 36 -4 36 2 29 C -6 31 -14 31 -22 30 Z", 3, "#111"))
    elif mood == "blank":
        s.append(P("M -18 32 L -4 32", 3))
    elif mood == "nod":
        s.append(P("M -18 30 C -14 33 -8 33 -4 30", 3))
        s.append(P("M 44 -30 C 50 -20 50 -8 46 2 M 52 -24 C 56 -16 56 -6 53 2", 2.2))
    else:
        s.append(P("M -20 30 C -14 34 -6 34 0 29", 3))
    return "".join(s)


def chai_glass(x, y, s=1.0):
    """Ribbed 'cutting chai' glass, base at (x,y)."""
    g = []
    g.append(P("M -11 -30 L 11 -30 L 8 0 L -8 0 Z", 3.2, "#fff"))
    g.append(P("M -10.5 -22 L 10.3 -22", 2))
    for xx in (-5, 0, 5):
        g.append(P(f"M {xx*1.2:.1f} -19 L {xx:.1f} -2", 1.4))
    return G("".join(g), x, y, s)


def seated_specs(head_mood="talk", glass_up=False):
    """Specs seated on the curb, facing right. Origin = hip on curb top."""
    s = []
    # far leg (behind) — just a shin and foot peeking
    s.append(P("M 82 -40 C 92 0 96 50 98 92 L 140 96 L 140 104 L 92 103 C 86 60 76 10 66 -22", 3.5, "#fff"))
    # torso (shirt)
    s.append(P("M -44 -185 C -30 -198 -12 -200 -8 -198 L 24 -199 C 38 -197 50 -190 54 -172 C 58 -120 54 -60 46 -14 L 40 2 L -30 2 C -46 -50 -52 -130 -44 -185 Z", 4, "#fff"))
    s.append(P("M -16 -198 L -2 -176 L 6 -196", 3)); s.append(P("M 6 -196 L 14 -176 L 26 -198", 3))
    s.append(P("M 6 -178 L 9 -40", 2));
    for yy in (-150, -115, -80):
        s.append(P(f"M 6 {yy} m -2 0 a 2 2 0 1 0 4 0 a 2 2 0 1 0 -4 0", 2, "#111"))
    s.append(P("M -38 -120 C -36 -100 -34 -80 -30 -60", 2))  # fold
    # belt
    s.append(P("M -34 -30 C -10 -26 20 -26 46 -30", 3)); s.append(P("M -34 -20 C -10 -16 20 -16 44 -20", 3))
    s.append(P("M 6 -29 L 6 -18", 2.5))
    # near leg: thigh to raised knee, shin down to the road
    s.append(P("M 30 -30 C 70 -50 110 -60 130 -52 C 142 -46 140 -30 134 -18 C 132 20 134 56 136 92 L 176 95 C 182 97 182 104 176 105 L 112 104 C 110 70 108 30 104 -10 C 80 -2 40 4 -20 4", 4, "#fff"))
    s.append(P("M 112 104 L 176 105", 3)); s.append(P("M 120 96 C 128 90 140 90 150 96", 2.5))  # chappal strap
    s.append(P("M 104 -10 C 110 -20 118 -30 128 -40", 2))
    # near arm
    if glass_up:
        s.append(P("M 34 -168 C 44 -140 50 -110 52 -92 C 54 -82 62 -80 70 -86 L 84 -118 C 86 -126 76 -130 72 -124 L 64 -104 C 60 -124 56 -150 50 -170", 4, "#fff"))
        s.append(P("M 28 -186 C 44 -186 56 -176 58 -160 L 50 -140 L 30 -150 Z", 3.5, "#fff"))
        s.append(P("M 32 -152 L 52 -142", 2.5))
        s.append(chai_glass(82, -112, 1.0))
        s.append(P("M 70 -128 C 66 -120 70 -112 78 -110 L 90 -114 C 92 -122 90 -130 84 -132", 3.5, "#fff"))
        for x in (76, 86):
            s.append(P(f"M {x} -148 C {x-6} -158 {x+6} -166 {x} -176", 1.8))
    else:
        s.append(P("M 34 -168 C 52 -150 60 -120 62 -100 C 76 -86 96 -70 112 -62 C 118 -58 116 -48 108 -46 C 86 -52 60 -70 42 -88 C 34 -110 28 -140 26 -160", 4, "#fff"))
        s.append(P("M 28 -186 C 44 -186 56 -176 58 -160 L 50 -140 L 30 -150 Z", 3.5, "#fff"))  # rolled sleeve
        s.append(P("M 32 -152 L 52 -142", 2.5))
        s.append(chai_glass(118, -46, 1.0))
        s.append(P("M 104 -66 C 112 -70 124 -66 126 -58 C 126 -50 120 -46 108 -46", 3.5, "#fff"))
        s.append(P("M 112 -58 L 124 -59 M 111 -52 L 123 -52", 2))
    s.append(G(specs_head(head_mood), 4, -250))
    return "".join(s)


def seated_curly(head_mood="talk", paratha=True):
    """Curly seated on the curb, facing left. Origin = hip on curb top."""
    s = []
    s.append(P("M -78 -36 C -88 0 -92 50 -94 90 L -134 94 L -134 102 L -88 101 C -82 60 -72 12 -62 -20", 3.5, "#fff"))
    # T-shirt torso
    s.append(P("M 42 -170 C 30 -182 14 -186 4 -184 L -20 -184 C -34 -182 -46 -174 -50 -160 C -54 -110 -50 -60 -42 -14 L -36 2 L 30 2 C 44 -50 50 -120 42 -170 Z", 4, "#fff"))
    s.append(P("M -22 -184 C -12 -172 2 -172 8 -184", 3))
    s.append(P("M 30 -110 C 32 -90 32 -70 30 -50", 2)); s.append(P("M -12 -60 C -4 -64 6 -64 14 -60", 2))
    # trousers / near leg
    s.append(P("M -28 -30 C -66 -46 -104 -56 -124 -48 C -136 -42 -134 -26 -128 -14 C -126 22 -128 58 -130 92 L -170 95 C -176 97 -176 104 -170 105 L -106 104 C -104 70 -102 30 -98 -8 C -74 0 -36 4 20 4", 4, "#fff"))
    s.append(P("M -106 104 L -170 105", 3)); s.append(P("M -114 96 C -122 90 -134 90 -144 96", 2.5))
    s.append(P("M -98 -8 C -104 -18 -112 -28 -122 -36", 2))
    # near arm holding a torn piece of paratha
    s.append(P("M -26 -176 C -40 -176 -52 -168 -54 -152 L -32 -140 Z", 3.5, "#fff"))  # sleeve
    s.append(P("M -50 -150 C -60 -120 -66 -100 -66 -84 C -80 -74 -96 -62 -108 -58 C -116 -54 -114 -44 -106 -42 C -86 -48 -64 -60 -48 -76 C -40 -96 -36 -120 -34 -142", 4, "#fff"))
    if paratha:
        s.append(P("M -112 -64 C -126 -76 -146 -72 -150 -58 C -152 -46 -140 -38 -126 -40 C -122 -48 -114 -50 -110 -52 Z", 3.2, "#fff"))
        s.append(P("M -142 -60 l 3 2 M -132 -66 l 2 3 M -136 -48 l 3 1", 2))
    s.append(P("M -110 -60 C -118 -62 -122 -56 -118 -50 L -106 -44", 3.5, "#fff"))
    s.append(G(curly_head(head_mood), -2, -232))
    return "".join(s)


def plate(x, y, s=1.0):
    """Steel plate with a folded paratha, a dollop of butter and achaar, seen from a low angle."""
    g = [P("M -46 0 C -46 -12 46 -12 46 0 C 46 10 -46 10 -46 0 Z", 3.2, "#fff"),
         P("M -38 -1 C -38 -8 38 -8 38 -1", 1.6),
         P("M -30 -4 C -26 -20 10 -24 22 -10 C 18 -4 -10 -2 -30 -4 Z", 3, "#fff"),
         P("M -18 -10 l 3 1 M -4 -14 l 3 2 M 8 -12 l 2 2", 1.8),
         P("M -6 -20 C -8 -26 2 -28 3 -22 Z", 2.4, "#fff"),
         P("M 26 -6 C 26 -12 38 -12 38 -6 Z", 2.4, "#111")]
    return G("".join(g), x, y, s)


def cook(steam=True, bidi=False):
    """The paratha-wallah, squatting over a kerosene stove, facing right. Origin = feet on shop floor."""
    s = []
    # squatting on his haunches in a banian (vest) and folded lungi
    s.append(P("M -12 -132 C -28 -110 -36 -80 -34 -50 L 14 -60 C 22 -84 24 -110 18 -134 Z", 3.4, "#fff"))   # torso
    s.append(P("M -12 -136 C -6 -126 8 -126 14 -136", 2.4))
    s.append(P("M -34 -62 C -16 -56 4 -58 16 -62", 2))
    s.append(P("M -40 -6 C -48 -26 -42 -50 -24 -58 L 32 -80 C 46 -84 56 -74 50 -60 L 36 -6 Z", 3.4, "#fff"))  # haunches
    s.append(P("M 34 -6 L 58 -6 C 60 -10 56 -14 46 -14", 3, "#fff"))   # foot
    s.append(P("M -40 -6 L 36 -6", 3))
    s.append(P("M -26 -36 l 14 -8 M -14 -24 l 16 -9", 1.8))
    # arm over the knee to the tawa
    s.append(P("M 8 -128 C 22 -112 32 -96 40 -86 C 50 -76 60 -68 70 -64 L 74 -72 C 62 -76 54 -84 48 -96 C 40 -110 30 -124 20 -136 Z", 3.2, "#fff"))
    s.append(P("M 70 -66 L 94 -60", 3))
    s.append(P("M 72 -70 L 96 -64", 3))
    # head with mustache, towel on shoulder
    s.append(P("M -12 -150 C -22 -162 -20 -186 -4 -192 C 12 -196 26 -186 26 -172 C 30 -168 32 -164 28 -160 C 24 -152 14 -146 4 -146 C -4 -146 -10 -148 -12 -150 Z", 3.2, "#fff"))
    s.append(P("M -12 -186 C -4 -196 14 -198 24 -186 C 12 -188 0 -186 -12 -178", 3, "#111"))  # hair
    s.append(P("M 12 -158 C 18 -162 26 -160 28 -156", 3.4))  # mustache
    s.append(P("M 14 -172 l 4 0", 3)); s.append(P("M 26 -170 C 30 -166 28 -164 25 -164", 2.4))
    s.append(P("M -2 -170 C -8 -174 -10 -166 -4 -162", 2.4))  # ear
    s.append(P("M -20 -140 C -26 -120 -24 -100 -18 -90 L -8 -92 C -12 -110 -12 -126 -6 -142", 2.6, "#fff"))  # gamchha
    s.append(P("M -16 -128 l 8 2 M -16 -116 l 8 2 M -15 -104 l 8 2", 1.6))
    if bidi:
        s.append(L(26, -156, 38, -152, 3.4))
        s.append(P("M 40 -154 C 46 -162 40 -168 46 -176 C 52 -184 46 -190 52 -198", 1.8))
    # kerosene stove + tawa + stack of parathas
    s.append(P("M 70 -4 L 74 -40 L 126 -40 L 130 -4", 3, "#fff"))
    s.append(P("M 66 -4 L 134 -4", 3)); s.append(P("M 78 -24 L 122 -24", 1.8))
    s.append(P("M 62 -48 C 70 -40 130 -40 138 -48", 3.4, "#fff"))
    s.append(P("M 58 -50 L 142 -50", 3.4))
    s.append(P("M 78 -52 C 86 -60 116 -60 124 -52", 2.6, "#fff"))
    s.append(P("M 90 -56 l 3 2 M 104 -57 l 3 2", 1.6))
    s.append(P("M 66 -42 l 4 -6 M 80 -42 l 2 -7 M 120 -42 l -2 -7 M 132 -42 l -4 -6", 2, extra='stroke-dasharray="0"'))  # flames
    if steam:
        for i, x in enumerate((90, 104, 118)):
            s.append(P(f"M {x} -66 C {x-8} -78 {x+8} -88 {x} -100 C {x-8} -112 {x+6} -120 {x} -130", 1.8))
    # stack of parathas on a plate beside him
    s.append(P("M 148 -4 C 148 -12 196 -12 196 -4 C 196 2 148 2 148 -4 Z", 2.6, "#fff"))
    for k in range(4):
        y = -10 - k * 6
        s.append(P(f"M 154 {y} C 154 {y-6} 190 {y-6} 190 {y} C 190 {y+4} 154 {y+4} 154 {y} Z", 2.2, "#fff"))
    # chai kettle
    s.append(P("M -96 -4 L -92 -38 C -84 -48 -66 -48 -58 -38 L -54 -4 Z", 3, "#fff"))
    s.append(P("M -58 -30 C -46 -34 -42 -44 -38 -52", 3)); s.append(P("M -90 -44 C -96 -60 -54 -60 -60 -44", 2.4))
    return "".join(s)


def shanty(w, floor):
    """Roadside dhaba: tin roof, bamboo poles, dingy hatched interior, a hand-painted board."""
    s = []
    # dingy interior (hatched back wall)
    s.append(f'<clipPath id="inside{w}"><path d="M 40 118 L {w-40} 104 L {w-40} {floor} L 40 {floor} Z"/></clipPath>')
    s.append(f'<g clip-path="url(#inside{w})">{hatch(40, 100, w-40, floor, gap=18, w=1.2)}</g>')
    # back-wall details: shelf with jars, calendar, hanging bulb
    shelf_y = 186
    s.append(P(f"M 60 {shelf_y} L 186 {shelf_y} M 60 {shelf_y+6} L 186 {shelf_y+6}", 3))
    for i, x in enumerate((70, 102, 136)):
        hgt = 34 if i % 2 == 0 else 26
        s.append(P(f"M {x} {shelf_y} L {x} {shelf_y-hgt} C {x} {shelf_y-hgt-6} {x+24} {shelf_y-hgt-6} {x+24} {shelf_y-hgt} L {x+24} {shelf_y} Z", 2.6, "#fff"))
        s.append(P(f"M {x+2} {shelf_y-hgt-2} L {x+22} {shelf_y-hgt-2}", 2))
    s.append(P(f"M {w-170} 140 L {w-110} 140 L {w-110} 210 L {w-170} 210 Z", 2.6, "#fff"))  # calendar
    s.append(P(f"M {w-164} 150 L {w-116} 150 L {w-116} 180 L {w-164} 180 Z", 1.6))
    s.append(P(f"M {w-140} 156 C {w-150} 164 {w-130} 174 {w-140} 176", 1.6))
    for r in range(2):
        s.append(P(f"M {w-162} {190+r*8} L {w-118} {190+r*8}", 1.4, extra='stroke-dasharray="4 4"'))
    s.append(L(w // 2 + 10, 110, w // 2 + 10, 150, 2))
    s.append(P(f"M {w//2+2} 150 L {w//2+18} 150 L {w//2+16} 158 C {w//2+24} 168 {w//2+18} 180 {w//2+10} 180 C {w//2+2} 180 {w//2-4} 168 {w//2+4} 158 Z", 2.6, "#fff"))
    for a in (-60, -20, 20, 60, 100, 140, 180):
        r1, r2 = 16, 24
        cx, cy = w // 2 + 10, 168
        ca, sa = math.cos(math.radians(a + 90)), math.sin(math.radians(a + 90))
        if sa > -0.2:
            s.append(L(round(cx + r1 * ca, 1), round(cy + r1 * sa, 1), round(cx + r2 * ca, 1), round(cy + r2 * sa, 1), 1.6))
    # floor slab of the shop
    s.append(P(f"M 30 {floor} L {w-30} {floor}", 4)); s.append(P(f"M 30 {floor+14} L {w-30} {floor+14}", 3))
    s.append(P(f"M 30 {floor} L 30 {floor+14} M {w-30} {floor} L {w-30} {floor+14}", 3))
    # bamboo poles
    for x in (46, w - 46):
        s.append(P(f"M {x-6} 112 L {x-7} {floor} M {x+6} 110 L {x+5} {floor}", 3.4))
        for yy in range(150, floor, 70):
            s.append(P(f"M {x-6} {yy} C {x-2} {yy+3} {x+2} {yy+3} {x+6} {yy}", 2.2))
    # corrugated tin roof
    s.append(P(f"M 10 120 L {w-10} 102 L {w-30} 70 L 30 84 Z", 4, "#fff"))
    n = 22
    for i in range(1, n):
        t = i / n
        x_top = 30 + t * (w - 60); y_top = 84 - t * 14
        x_bot = 10 + t * (w - 20); y_bot = 120 - t * 18
        s.append(P(f"M {x_top:.1f} {y_top:.1f} L {x_bot:.1f} {y_bot:.1f}", 1.8))
    s.append(P(f"M 10 120 L {w-10} 102", 4))
    # patched tin side wall at left with rivets
    s.append(P(f"M 40 128 L 40 {floor}", 3))
    # hand-painted board nailed to the left pole
    bx, by = 196, 128
    s.append(P(f"M {bx-8} {by} L {bx+98} {by+4} L {bx+96} {by+112} L {bx-10} {by+108} Z", 3.4, "#fff"))
    s.append(f'<text class="sign" font-size="17" transform="rotate(2 {bx+45} {by+50})"><tspan x="{bx+45}" y="{by+30}" text-anchor="middle">ALOO</tspan><tspan x="{bx+45}" y="{by+54}" text-anchor="middle">PARATHA</tspan><tspan x="{bx+45}" y="{by+78}" text-anchor="middle">+ CHAI</tspan><tspan x="{bx+45}" y="{by+100}" text-anchor="middle" font-size="16">RS. 20</tspan></text>')
    return "".join(s)


def curb(w, top):
    s = []
    s.append(P(f"M 0 {top} L {w} {top}", 4))
    s.append(P(f"M 0 {top+30} L {w} {top+30}", 4))
    for x in range(60, w, 150):
        j = random.uniform(-6, 6)
        s.append(P(f"M {x+j:.0f} {top} L {x+j:.0f} {top+30}", 3))
        s.append(P(f"M {x+j+20:.0f} {top} L {x+j+10:.0f} {top-24}", 1.6))   # slab joint receding
    # footpath strip between curb and shop: a few stones / cracks
    s.append(P(f"M 0 {top-26} L {w} {top-26}", 2.4))
    for (x, y) in [(300, top-12), (560, top-14), (220, top+60), (420, top+100), (600, top+70)]:
        s.append(P(f"M {x} {y} c 4 -4 10 -4 12 0 c -2 3 -8 4 -12 0 Z", 1.8))
    s.append(P(f"M 0 {top+120} C 120 {top+116} 300 {top+124} 400 {top+118}", 1.4, extra='stroke-dasharray="14 10"'))
    return "".join(s)


def caption(x, y, lines, size=30, anchor="start", cls="lt"):
    t = [f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" text-anchor="{anchor}">']
    for i, ln in enumerate(lines):
        t.append(f'<tspan x="{x}" dy="{0 if i == 0 else size*1.22:.0f}">{ln}</tspan>')
    t.append("</text>")
    return "".join(t)


def tail(x1, y1, x2, y2):
    return P(f"M {x1} {y1} Q {(x1+x2)/2 + 6} {(y1+y2)/2} {x2} {y2}", 3.2)

# ---------------------------------------------------------------- panels
PW, PH = 670, 585
PX = [40, 750, 1460]
PY = 65
CURB = 452

SH_DY, FLOOR, CB = 100, 300, 480
FS = 0.85

def backdrop(bidi=False, steam=True):
    return G(shanty(PW, FLOOR) + G(cook(steam=steam, bidi=bidi), 330, FLOOR, 0.72), 0, SH_DY)


def panel1():
    s = [backdrop(), curb(PW, CB)]
    s.append(plate(262, CB - 4, 0.85))
    s.append(G(seated_specs("talk"), 110, CB, FS))
    s.append(G(seated_curly("smile"), 556, CB, FS))
    s.append(plate(420, CB - 4, 0.85))
    s.append(caption(26, 48, ["“THE UNEXAMINED LIFE IS NOT", "WORTH LIVING.” SOCRATES."], 27))
    s.append(tail(92, 96, 100, 128))
    s.append(caption(PW - 24, 116, ["“LET THEM EAT CAKE.”", "MARIE ANTOINETTE!"], 27, "end"))
    s.append(tail(610, 160, 600, 190))
    return "".join(s)


def panel2():
    s = [backdrop(), curb(PW, CB)]
    s.append(plate(420, CB - 4, 0.85))
    s.append(G(seated_specs("smug"), 110, CB, FS))
    s.append(G(seated_curly("ask"), 556, CB, FS))
    s.append(plate(262, CB - 4, 0.85))
    s.append(caption(26, 52, ["“CIGARETTE SMOKING IS", "INJURIOUS TO HEALTH.”"], 29))
    s.append(tail(110, 104, 104, 140))
    s.append(caption(PW - 40, 126, ["WHO SAID THAT?"], 29, "end"))
    s.append(tail(600, 140, 594, 172))
    return "".join(s)


def panel3():
    """Same camera, the deadpan beat: Specs sips serenely, Curly nods at the wisdom, the cook lights a bidi."""
    s = [backdrop(bidi=True, steam=False), curb(PW, CB)]
    s.append(plate(262, CB - 4, 0.85))
    s.append(G(seated_specs("sip", glass_up=True), 110, CB, FS))
    s.append(G(seated_curly("nod"), 556, CB, FS))
    s.append(plate(420, CB - 4, 0.85))
    s.append(caption(40, 74, ["STATUTOR."], 46, cls="lt big"))
    s.append(tail(110, 100, 104, 140))
    return "".join(s)


def build():
    frames, art = [], []
    for i, (px, fn) in enumerate(zip(PX, (panel1, panel2, panel3))):
        art.append(f'<clipPath id="pc{i}"><rect x="0" y="0" width="{PW}" height="{PH}"/></clipPath>')
        art.append(f'<g transform="translate({px} {PY})"><g clip-path="url(#pc{i})"><rect width="{PW}" height="{PH}" fill="#fff"/>{fn()}</g></g>')
        frames.append(P(f"M {px} {PY} L {px+PW} {PY} L {px+PW} {PY+PH} L {px} {PY+PH} Z", 5))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<style>
@font-face {{ font-family: Letter; src: url(ArchitectsDaughter.ttf); }}
.lt {{ font-family: Letter; fill: #111; stroke: #111; stroke-width: 0.9px; letter-spacing: 1.5px; }}
.big {{ letter-spacing: 3px; }}
.sign {{ font-family: Letter; fill: #111; stroke: #111; stroke-width: 0.6px; letter-spacing: 1px; }}
</style>
<filter id="ink" x="-2%" y="-2%" width="104%" height="104%">
  <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="7" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="3.2" xChannelSelector="R" yChannelSelector="G"/>
</filter>
</defs>
<rect width="{W}" height="{H}" fill="#fff"/>
<g filter="url(#ink)">
{P(f"M 20 45 L {W-20} 45 L {W-20} {H-40} L 20 {H-40} Z", 4)}
{"".join(art)}
{"".join(frames)}
</g>
</svg>'''
    return svg

if __name__ == "__main__":
    svg = build()
    open("strip.svg", "w").write(svg)
    open("strip.html", "w").write(f'<!doctype html><html><body style="margin:0;background:#fff">{svg}</body></html>')
