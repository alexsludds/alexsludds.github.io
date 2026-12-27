#!/usr/bin/env python3
"""Draws the numerals on the site as bundles of parallel waveguides.

Each digit is one centre line with rounded corners. The bundle is that line
offset n times, so every bend stays concentric, and every 0 is a closed ring.

    python3 _tools/numerals.py      # rewrites _includes/numerals/*.svg
"""
import math, pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "_includes" / "numerals"
H, W, GAP = 1000, 660, 70

def digit(ch, B):
    """centre-line points, corner radius per interior point, closed?, advance"""
    t, b, m = B/2, H-B/2, H/2
    l, r = B/2, W-B/2
    R = (m-t)/2                      # largest radius that fits the 2 and the 5
    if ch == "0":
        return [(l,t),(r,t),(r,b),(l,b)], [(r-l)/2]*4, True, W
    if ch == "1":
        x = B*1.12
        return [(0,t),(x,t),(x,H)], [B*.56], False, x+B/2
    if ch == "2":
        return [(l,m-B/2-34),   # hook stops short of the body
                (l,t),(r,t),(r,m),(l,m),(l,b),(W,b)], [R,R,R,R,0], False, W
    if ch == "5":
        return [(W,t),(l,t),(l,m),(r,m),(r,b),(0,b)], [0,0,R,R], False, W
    raise ValueError(ch)

def offset(pts, radii, closed, d):
    n = len(pts)
    def unit(a, b):
        L = math.hypot(b[0]-a[0], b[1]-a[1]); return ((b[0]-a[0])/L, (b[1]-a[1])/L)
    q = []                           # (point, radius, dir in, dir out)
    for i, p in enumerate(pts):
        if not closed and i in (0, n-1):
            u = unit(pts[0], pts[1]) if i == 0 else unit(pts[-2], pts[-1])
            q.append(((p[0]-u[1]*d, p[1]+u[0]*d), None, u, u)); continue
        u, v = unit(pts[i-1], p), unit(p, pts[(i+1) % n])
        turn = u[0]*v[1]-u[1]*v[0]   # +1 clockwise on screen
        r = radii[i if closed else i-1]
        o = (p[0]-(u[1]+v[1])*d, p[1]+(u[0]+v[0])*d)
        q.append((o, r-turn*d if r else 0, u, v))
    f = lambda v: ("%.1f" % v).rstrip("0").rstrip(".")
    out = []
    for i, (p, r, u, v) in enumerate(q):
        if r is None:
            out.append(("M" if i == 0 else "L")+f(p[0])+" "+f(p[1])); continue
        if r <= 0:
            out.append("L"+f(p[0])+" "+f(p[1])); continue
        a, b = (p[0]-u[0]*r, p[1]-u[1]*r), (p[0]+v[0]*r, p[1]+v[1]*r)
        sweep = 1 if u[0]*v[1]-u[1]*v[0] > 0 else 0
        out.append(("M" if i == 0 else "L")+f(a[0])+" "+f(a[1]))
        out.append("A%s %s 0 0 %d %s %s" % (f(r), f(r), sweep, f(b[0]), f(b[1])))
    return "".join(out)+("Z" if closed else "")

def number(text, lines, name, bidi=False, B=250, duty=.62):
    """bidi: outer half of the bundle carries light one way, inner half the other"""
    pitch = B/lines; sw = pitch*duty; x = 0; guides = []; light = []
    for k, ch in enumerate(text):
        pts, rad, closed, adv = digit(ch, B)
        for i in range(lines):
            d = -B/2+pitch*(i+.5)
            path = offset(pts, rad, closed, d)
            grp = "b" if bidi and i >= lines/2 else "a"
            attr = 'class="%s" d="%s"' % (grp, path)
            if x: attr += ' transform="translate(%g)"' % round(x, 1)
            guides.append('<path pathLength="100" %s/>' % attr)
            delay = -((i*7) % lines)/lines*6-k*.8
            light.append('<path pathLength="100" style="animation-delay:%.2fs" %s/>' % (delay, attr))
        x += adv+GAP
    w = round(x-GAP)
    svg = ('<svg class="num num-%s" viewBox="0 0 %d %d" aria-hidden="true" focusable="false">'
           '<g class="guides" stroke-width="%.2f">%s</g><g class="light" stroke-width="%.2f">%s</g></svg>\n'
           % (name, w, H, sw, "".join(guides), sw, "".join(light)))
    (OUT/(name+".svg")).write_text(svg); print(name, w, len(svg))

OUT.mkdir(parents=True, exist_ok=True)
number("1000", 8,  "1000")             # M1000: 8 wavelengths per fiber
number("100",  16, "100")              # EVK100: 16 wavelengths, one direction
number("50",   16, "50", bidi=True)    # EVK50: 16 wavelengths, 8 each way
number("20",   4,  "20", bidi=True)    # L20: bidirectional
number("2",    1,  "2",  duty=1)       # OCI: one solid stroke, says nothing about the link
