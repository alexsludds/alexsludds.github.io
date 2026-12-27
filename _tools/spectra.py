#!/usr/bin/env python3
"""Draws the widget thumbnails from the same equations the widgets use.

    python3 _tools/spectra.py       # rewrites _includes/spectra/*.svg
"""
import cmath, math, pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / "_includes" / "spectra"
OUT.mkdir(parents=True, exist_ok=True)
W, H, N = 600, 400, 700

def path(f, lo, hi):
    pts = []
    for i in range(N+1):
        y = max(lo, min(hi, f(-1+2*i/N)))
        pts.append("%.1f %.1f" % (W*i/N, H-30-(H-60)*(y-lo)/(hi-lo)))
    return "M"+"L".join(pts)

def allpass(phi, t, a):
    c = math.cos(phi)
    return (a*a-2*a*t*c+t*t)/(1-2*a*t*c+a*a*t*t)

def drop(p1, p2, k0, k1, a):
    """series-coupled double ring, drop port power"""
    t0, t1 = math.sqrt(1-k0*k0), math.sqrt(1-k1*k1)
    e1, e2 = a*cmath.exp(1j*p1), a*cmath.exp(1j*p2)
    n = k0*k0*k1*cmath.sqrt(e1*e2)
    return abs(n/(1-t0*t1*e1-t1*t0*e2+t0*t0*e1*e2))**2

def thru(p, k0, k1, a):
    """identical rings, through port power"""
    t0, t1 = math.sqrt(1-k0*k0), math.sqrt(1-k1*k1)
    x = a*cmath.exp(-1j*p)
    return abs((t0-t1*(1+t0*t0)*x+t0*x*x)/(1-2*t0*t1*x+t0*t0*x*x))**2

db = lambda x: 10*math.log10(max(x, 1e-9))
def write(name, *paths):
    (OUT/(name+".svg")).write_text(
        '<svg class="spectrum" viewBox="0 0 %d %d" aria-hidden="true" focusable="false">%s</svg>\n'
        % (W, H, "".join('<path class="s%d" d="%s"/>' % (i+1, p) for i, p in enumerate(paths))))

write("ring-modulator",
      path(lambda x: allpass(x*.32+.05, .98, .985), 0, 1),
      path(lambda x: allpass(x*.32-.05, .98, .985), 0, 1))
write("ring-filter",
      path(lambda x: db(drop(x*1.1, x*1.1, .5, .143, .9995)), -48, 0),
      path(lambda x: db(thru(x*1.1, .5, .143, .9995)), -48, 0))
write("vernier-filter",
      path(lambda x: db(drop(x*math.pi*5, x*math.pi*4, .45, .06, .998)), -42, 0))
