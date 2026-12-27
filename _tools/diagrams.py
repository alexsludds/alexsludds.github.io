#!/usr/bin/env python3
"""Draws the architecture diagrams on the Lightmatter page.

Everything here comes from Lightmatter's public slides (Hot Chips 2025, OFC 2026).

    python3 _tools/diagrams.py      # rewrites _includes/diagrams/*.svg
"""
import colorsys, pathlib, random

OUT = pathlib.Path(__file__).resolve().parent.parent / "_includes" / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)


def n(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def hue(i, count):
    """violet (short wavelength) to red (long wavelength)"""
    r, g, b = colorsys.hls_to_rgb(.76*(1-i/(count-1)), .62, .95)
    return "#%02x%02x%02x" % tuple(round(255*c) for c in (r, g, b))


def link(name, label, bidi, levels):
    """16 wavelengths as 16 lanes in one enlarged fiber, a microring at each end"""
    W, L, pitch, top, bits, unit = 1600, 16, 34, 58, 40, 26
    H = top*2+pitch*(L-1)
    x0, x1 = 370, 1230
    tube = 'x="%d" y="%d" width="%d" height="%d" rx="30"' % (x0, top-32, x1-x0, pitch*15+64)
    rnd = random.Random(7)
    o = ['<rect class="chip" x="0" y="0" width="330" height="%d"/><rect class="chip" x="1270" y="0" width="330" height="%d"/>' % (H, H),
         '<rect class="fiber" %s/>' % tube]
    rows = []
    for i in range(L):
        y, c = top+pitch*i, hue(i, L)
        back = bidi and i % 2                    # odd channels run right to left
        left, right = (250, 1350) if i % 2 else (120, 1480)
        o.append('<g stroke="%s"><path class="guide" d="M%d %dH%d"/>' % (c, left, y, right))
        for x in (left, right):
            if x == (right if back else left):
                o.append('<circle class="tx" cx="%d" cy="%d" r="21" fill="%s"/>' % (x, y, c))
            else:
                o.append('<rect class="rx" x="%d" y="%d" width="36" height="36" fill="%s"/>' % (x-18, y-18, c))
        o.append("</g>")
        seq = [rnd.randrange(levels) for _ in range(bits)]
        d = ""
        for k in range(bits*2):                  # two copies, so the loop is seamless
            h = 22*seq[k % bits]/(levels-1)
            if h:
                d += "M%d %sh%dv%sh-%dz" % (k*unit, n(y+11-h), unit, n(h), unit)
        rows.append('<path class="bits %s" fill="%s" d="%s"/>' % ("back" if back else "fwd", c, d))
    o.append('<clipPath id="%s-c"><rect %s/></clipPath>' % (name, tube))
    o.append('<g clip-path="url(#%s-c)"><g transform="translate(%d 0)">%s</g></g>' % (name, x0, "".join(rows)))
    (OUT/(name+".svg")).write_text('<svg class="arch link" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>\n' % (W, H, label, "".join(o)))


def path(pts, r):
    """polyline with rounded corners"""
    d = "M%s %s" % (n(pts[0][0]), n(pts[0][1]))
    for a, p, b in zip(pts, pts[1:], pts[2:]):
        u, v = [((q[0]-p[0]), (q[1]-p[1])) for q in (a, b)]
        lu, lv = abs(u[0])+abs(u[1]), abs(v[0])+abs(v[1])
        k = min(r, lu/2, lv/2)
        d += "L%s %sQ%s %s %s %s" % tuple(n(x) for x in (p[0]+u[0]/lu*k, p[1]+u[1]/lu*k, p[0], p[1], p[0]+v[0]/lv*k, p[1]+v[1]/lv*k))
    return d+"L%s %s" % (n(pts[-1][0]), n(pts[-1][1]))


def tree(x, y, w, h, edge, reach):
    """laser H-tree: one input at the edge, sixteen equal branches. reach: leaf stops this far from a bank centre"""
    cx, cy = x+w/2, y+h/2
    d = ["M%s %sV%s" % (n(cx), n(edge), n(cy)), "", ""]
    for sx in (-1, 1):
        qx = cx+sx*w/4
        d[0] += "M%s %sH%s" % (n(cx), n(cy), n(qx))
        for sy in (-1, 1):
            qy = cy+sy*h/4
            d[1] += "M%s %sV%s" % (n(qx), n(cy), n(qy))
            for tx in (-1, 1):
                bx = qx+tx*w/8
                d[1] += "M%s %sH%s" % (n(qx), n(qy), n(bx))
                for ty in (-1, 1):
                    d[2] += "M%s %sV%s" % (n(bx), n(qy), n(qy+ty*(h/8-reach)))
    return "".join('<path class="l%d" d="%s"/>' % (i, p) for i, p in enumerate(d))


def reticle():
    """one reticle: 4 x 4 banks, laser tree, and four switches stepping through north, east, south, west"""
    W, H, X, Y, TW, TH = 580, 900, 80, 90, 420, 722
    cx = lambda c: X+TW*(c+.5)/4
    cy = lambda r: Y+TH*(r+.5)/4
    o = ['<g class="tiles"><rect class="ghost" x="%d" y="%d" width="%d" height="%d"/><rect class="ghost" x="%d" y="%d" width="%d" height="%d"/><rect class="ghost" x="%d" y="%d" width="%d" height="%d"/>'
         % (X-TW, Y, TW, TH, X+TW, Y, TW, TH, X, Y+TH, TW, TH),
         '<rect x="%d" y="%d" width="%d" height="%d"/></g>' % (X, Y, TW, TH)]
    wg = "".join("M0 %sH%d" % (n(cy(r)-46+j*4), W) for r in range(4) for j in (-1, 0, 1))
    wg += "".join("M%s 0V%d" % (n(cx(c)+42+j*4), H) for c in range(4) for j in (-1, 0, 1))
    o.append('<path class="wg" d="%s"/><g class="laser">%s</g>' % (wg, tree(X, Y, TW, TH, 0, 33)))
    for r in range(4):
        for c in range(4):
            x, y = cx(c), cy(r)
            o.append('<rect class="bank" x="%s" y="%s" width="66" height="66" rx="6"/>' % (n(x-33), n(y-33)))
            for i in range(8):
                px, py = x-22.5+(i % 4)*15, y-22.5+(i//4)*15
                o.append('<circle cx="%s" cy="%s" r="6" fill="%s"/><rect x="%s" y="%s" width="11" height="11" fill="%s"/>' % (n(px), n(py), hue(i, 8), n(px-5.5), n(py+24.5), hue(i, 8)))
            o.append('<path class="switch" d="M%s %sl8 8l-8 8l-8-8z"/>' % (n(x+20), n(y-54)))
    for k, (r, c) in enumerate([(0, 1), (1, 3), (2, 0), (3, 2)]):
        x, y, v = cx(c)+20, cy(r)-46, cx(c)+42
        ways = [[(v, y), (v, 0)], [(W, y)], [(v, y), (v, H)], [(0, y)]]
        for w, way in enumerate(ways):
            d = path([(x, y+13), (x, y)]+way, 8)
            trains = "".join('<path class="run" style="--o:%d" stroke="%s" d="%s"/>' % (i*12, hue(i, 8), d) for i in range(8))
            o.append('<g class="way" style="animation-delay:-%ds"><path class="lit" stroke="#fff" d="%s"/>%s</g>' % (12-3*((w+k) % 4), d, trains))
    o.append('<text class="gold" x="%s" y="26">Laser in</text>' % n(X+TW/2+12))
    label = ("One M1000 reticle. Laser light enters from off chip and splits through an H-shaped tree to a four by four array of banks. "
             "Each bank has eight transmitters (circles) and eight receivers (squares), one per wavelength, and a switch that sends its light north, south, east or west.")
    (OUT/"m1000-reticle.svg").write_text('<svg class="arch plan" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>\n' % (W, H, label, "".join(o)))


def m1000():
    """2 x 4 stitched reticles, the same sixteen-bank array in each, switching between two sets of routes"""
    W, H, X, Y, TW, TH = 820, 878, 30, 112, 190, 327
    cx = lambda c: X+TW*(c+.5)/4
    cy = lambda r: Y+TH*(r+.5)/4
    o = ['<g class="tiles">%s</g>' % "".join('<rect x="%d" y="%d" width="%d" height="%d"/>' % (X+c*TW, Y+r*TH, TW, TH) for r in range(2) for c in range(4))]
    wg = "".join("M%d %sH%d" % (X, n(cy(r)-20+j*3), X+4*TW) for r in range(8) for j in (-1, 0, 1))
    wg += "".join("M%s 0V%d" % (n(cx(c)+18+j*3), H) for c in range(16) for j in (-1, 0, 1))
    o.append('<path class="wg" d="%s"/><g class="laser fine">' % wg)
    for r in range(2):
        for c in range(4):
            o.append(tree(X+c*TW, Y+r*TH, TW, TH, 0 if r == 0 else H, 12))
    o.append("</g>"+"".join('<rect class="bank" x="%s" y="%s" width="24" height="24" rx="3"/>' % (n(cx(c)-12), n(cy(r)-12)) for r in range(8) for c in range(16)))

    def route(color, r, c, to):
        """to: ("bank", r2, c2), ("out", c2) to a fiber or ("in", c2) from one, at the nearer edge"""
        x, y = cx(c)+6, cy(r)-20
        pts, tx, rx, text = [(x, y+8), (x, y)], (r, c), None, ""
        if to[0] != "bank":
            v, side = cx(to[1])+18, -1 if to[1] in (4, 12) else 1     # label on the side away from the laser
            pts += [(v, y), (v, 0 if r < 4 else H)]
            if to[0] == "in":
                pts, tx, rx = pts[::-1], None, tx
            text = '<text fill="%s" x="%s" y="%d" text-anchor="%s">Data %s</text>' % (color, n(v+side*10), 24 if r < 4 else H-10, "end" if side < 0 else "start", to[0])
        else:
            r2, c2 = to[1:]
            rx = r2, c2
            if r2 != r:
                v = cx(c2)+18
                pts += [(v, y), (v, cy(r2)), (cx(c2)+12, cy(r2))]
            else:
                pts += [(cx(c2)-6, y), (cx(c2)-6, y+8)]
        d = path(pts, 7)
        on = '<circle fill="%s" cx="%s" cy="%s" r="12"/>' % (color, n(cx(tx[1])), n(cy(tx[0]))) if tx else ""
        on += '<rect fill="%s" x="%s" y="%s" width="24" height="24"/>' % (color, n(cx(rx[1])-12), n(cy(rx[0])-12)) if rx else ""
        return '<g stroke="%s"><path class="lit" d="%s"/><path class="run one" d="%s"/></g>%s%s' % (color, d, d, on, text)

    src = [("#ff4a1c", 0, 2), ("#f75fa0", 1, 9), ("#00d9c0", 2, 5), ("#8a9bff", 3, 13), ("#f75fa0", 4, 1), ("#8a9bff", 5, 6), ("#ff4a1c", 6, 14), ("#00d9c0", 7, 10)]
    plans = [[("bank", 0, 9), ("out", 12), ("bank", 6, 5), ("bank", 3, 7), ("bank", 4, 11), ("in", 4), ("bank", 1, 14), ("bank", 7, 4)],
             [("out", 2), ("bank", 1, 3), ("bank", 2, 14), ("bank", 5, 13), ("in", 4), ("bank", 5, 10), ("bank", 6, 8), ("out", 11)]]
    for k, plan in enumerate(plans):
        o.append('<g class="plan%d">%s</g>' % (k, "".join(route(*s, to) for s, to in zip(src, plan))))
    label = ("All eight M1000 reticles stitched together in two rows of four, each with its own laser tree and sixteen banks. "
             "Links run between banks on different reticles, in from fibers and out to fibers, and alternate between two programmed sets of routes.")
    (OUT/"m1000.svg").write_text('<svg class="arch plan" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>\n' % (W, H, label, "".join(o)))


link("evk50", "Two chips joined by one fiber, drawn enlarged to show 16 wavelengths. Even channels carry bits left to right, "
     "odd channels right to left. Each wavelength has a microring at both ends.", True, 2)
reticle()
m1000()
