"""Draws the circuit schematics of the three open source chips into _includes/schematics/.
Values come from each repo: docs/schematic.py for the first two, layout/design.json,
layout/out/eic.cdl, eic.json and pic.json for the codesigned pair.
Run: python3 _tools/schematics.py"""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_includes', 'schematics')

class Sch:
    def __init__(s, w, h, label): s.w, s.h, s.label, s.o = w, h, label, []
    def p(s, d, c='w'): s.o.append(f'<path class="{c}" d="{d}"/>')
    def l(s, *q, c='w'): s.p('M' + 'L'.join(f'{x:g} {y:g}' for x, y in q), c)
    def t(s, x, y, m, a='', c=''):            # a: '' start, 'm' middle, 'e' end
        k = ' '.join(filter(None, [a, c])); s.o.append(f'<text x="{x:g}" y="{y:g}"' + (f' class="{k}"' if k else '') + f'>{m}</text>')
    def dot(s, x, y): s.o.append(f'<circle cx="{x:g}" cy="{y:g}" r="3.6"/>')
    def pin(s, x, y, m='', a='m', dx=0, dy=-14): s.o.append(f'<rect class="pin" x="{x-5:g}" y="{y-5:g}" width="10" height="10"/>'); m and s.t(x+dx, y+dy, m, a, 'net')
    def rail(s, x, y, m='', a='m', dx=0, dy=-10): s.l((x-14, y), (x+14, y), c='sup'); m and s.t(x+dx, y+dy, m, a, 'supt')
    def gnd(s, x, y): s.p(f'M{x-11:g} {y:g}h22M{x-7:g} {y+5:g}h14M{x-3:g} {y+10:g}h6')
    def res(s, x0, y0, x1, y1, m='', side=1):
        v = x0 == x1; a, b = (y0, y1) if v else (x0, x1); g = 1 if b > a else -1; c = (a+b)/2; r = 16
        q = [(a, 0), (c-g*r, 0)] + [(c-g*r+g*(i+.5)*2*r/6, 7*(-1)**i) for i in range(6)] + [(c+g*r, 0), (b, 0)]
        s.l(*[(x0+n, u) if v else (u, y0+n) for u, n in q])
        if m: s.t(x0+16*side, c+5, m, '' if side > 0 else 'e') if v else s.t(c, y0+(28 if side > 0 else -14), m, 'm')
    def ind(s, x, y0, y1, m='', side=1):
        c = (y0+y1)/2; s.p(f'M{x:g} {y0:g}V{c-20:g}' + 'a6 5 0 0 1 0 10'*4 + f'V{y1:g}'); m and s.t(x+16*side, c+5, m, '' if side > 0 else 'e')
    def cap(s, x0, y0, x1, y1, m='', side=1):
        if x0 == x1:
            c = (y0+y1)/2; s.p(f'M{x0:g} {y0:g}V{c-4:g}M{x0:g} {c+4:g}V{y1:g}'); s.p(f'M{x0-12:g} {c-4:g}h24M{x0-12:g} {c+4:g}h24', 'w k'); m and s.t(x0+18*side, c+5, m, '' if side > 0 else 'e')
        else:
            c = (x0+x1)/2; g = 1 if x1 > x0 else -1; s.p(f'M{x0:g} {y0:g}H{c-4*g:g}M{c+4*g:g} {y0:g}H{x1:g}'); s.p(f'M{c-4:g} {y0-12:g}v24M{c+4:g} {y0-12:g}v24', 'w k'); m and s.t(c, y0+(30 if side > 0 else -18), m, 'm')
    def src(s, x, y0, y1, m='', side=1):      # current source to ground
        c = (y0+y1)/2; s.p(f'M{x:g} {y0:g}V{c-14:g}M{x:g} {c+14:g}V{y1:g}M{x-14:g} {c:g}a14 14 0 1 0 28 0a14 14 0 1 0 -28 0M{x:g} {c-7:g}v14m-4 -5l4 5l4 -5'); s.gnd(x, y1); m and s.t(x+22*side, c+5, m, '' if side > 0 else 'e')
    def npn(s, x, y, d=1):                    # collector (x,y-40), emitter (x,y+40), base (x-32d,y)
        b = x-16*d; s.p(f'M{x-32*d:g} {y:g}H{b:g}M{b:g} {y-8:g}L{x:g} {y-22:g}V{y-40:g}M{b:g} {y+8:g}L{x:g} {y+22:g}V{y+40:g}'); s.p(f'M{b:g} {y-19:g}v38', 'w k'); s.o.append(f'<path class="arr" d="M{x:g} {y+22:g}l{-10*d:g} {-2:g}l{5*d:g} -7z"/>')
    def box(s, x0, y0, x1, y1, m, c='cell'):
        s.o.append(f'<rect class="b {c}" x="{x0:g}" y="{y0:g}" width="{x1-x0:g}" height="{y1-y0:g}"/>'); q = m.split('\n')
        for i, z in enumerate(q): s.t((x0+x1)/2, (y0+y1)/2+6+(i-(len(q)-1)/2)*20, z, 'm', 'in '+c)
    def save(s, n):
        os.makedirs(OUT, exist_ok=True)
        open(f'{OUT}/{n}.svg', 'w').write(f'<svg class="sch" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{s.label}">' + ''.join(s.o) + '</svg>')

# ---------------------------------------------------------------- NPO driver: signal chain, simplified (two CTLEs with followers drawn as one block; no ESD or termination)
s = Sch(850, 300, 'Signal chain of the NPO modulator driver: SerDes, lossy trace, then on the chip an equalizer, a pre-driver and the output stages, then the modulator.')
s.p('M284 62H734V278H284Z', 'chipline'); s.p('M60 156H800', 'sig'); s.p('M60 184H800', 'sig')
for x0, x1, m, c in ((4, 104, 'SerDes', 'ext'), (134, 264, 'Trace\n−15 dB\nat 53 GHz', 'ext'), (304, 424, 'CTLE', 'eq'), (452, 572, 'Pre-driver', 'cell'), (600, 714, 'Output\nstages', 'drv'), (754, 848, 'Modulator', 'mod')): s.box(x0, 90, x1, 250, m, c)
s.t(284, 44, 'Driver chip, 130 nm SiGe'); s.save('npo-top')

s = Sch(540, 560, 'First equalizer stage of the NPO driver: a resistor-degenerated pair and a capacitor-coupled pair share one cascode and an inductively peaked load.')
s.l((150, 34), (390, 34)); s.rail(270, 34, 'VCC 2.7 V')
for x, d in ((150, 1), (390, -1)):
    g = -d; s.res(x, 34, x, 84, '27 Ω' if d > 0 else '', 1); s.ind(x, 84, 140, '45 pH' if d > 0 else '', 1); s.l((x, 140), (x, 160)); s.dot(x, 150); s.l((x, 150), (x+g*105, 150)); s.pin(x+g*105, 150, 'OUT−' if d > 0 else 'OUT+')
    s.npn(x, 198, d); s.rail(x+g*46, 198); s.t(x+g*66, 203, 'VCAS', 'e' if d > 0 else '', 'supt'); s.l((x-60, 250), (x+60, 250)); s.l((x, 238), (x, 250)); s.dot(x, 250)
    o, i = x+g*60, x+d*60; s.npn(o, 290, d); s.npn(i, 290, d)
    s.l((o+g*32, 290), (o+g*32, 346)); s.l((i+g*32, 290), (i+g*32, 346), (x+g*130, 346)); s.dot(o+g*32, 346); s.pin(x+g*130, 346, 'IN+' if d > 0 else 'IN−', dy=26)
    s.res(i, 330, i, 392, '35 Ω' if d > 0 else ''); s.l((o, 330), (o, 478)); s.dot(o, 478); s.src(o, 478, 540, '2.4 mA', 1 if d > 0 else -1)
s.l((210, 392), (330, 392)); s.dot(270, 392); s.src(270, 392, 444, '8.1 mA')
s.res(90, 478, 180, 478, '13 Ω', -1); s.cap(180, 478, 360, 478, '140 fF'); s.res(360, 478, 450, 478, '13 Ω', -1); s.save('npo-ctle')

# ---------------------------------------------------------------- distributed amplifier
s = Sch(850, 560, 'Distributed amplifier: eight gain cells tap a differential input line and add their current onto a differential output line that drives the modulator.')
XC = [118+58*i for i in range(8)]
for q, yi, yo, a, b in ((-1, 222, 118, 'INP', 'OUTN'), (1, 338, 442, 'INN', 'OUTP')):
    s.l((6, yi), (596, yi), c='inl'); s.l((70, yo), (800, yo), c='outl'); s.pin(6, yi, a, '', -5, 26 if q > 0 else -14)
    s.res(70, yo, 70, yo+q*66, '45 Ω'); s.rail(70, yo+q*66, 'VTT 4.5 V', dy=-10 if q < 0 else 24); s.dot(70, yo)
    s.res(596, yi, 596, 280, '50 Ω')
    for x in XC: s.l((x-9, yi), (x-9, 280)); s.dot(x-9, yi); s.l((x+9, yo), (x+9, 280)); s.dot(x+9, yo)
    s.pin(626, yo, b, dy=-14); s.res(800, yo, 800, yo-62, '', 1); s.rail(800, yo-62); s.t(784, yo-26, '50 Ω', 'e')
    for x in (680, 716, 752): s.l((x, yo), (x, yo+22)); s.p(f'M{x-9} {yo+22}h18', 'w k'); s.o.append(f'<path class="arr" d="M{x-9} {yo+37}h18l-9 -15z"/>'); s.l((x, yo+37), (x, yo+52)); s.gnd(x, yo+52)
for i, x in enumerate(XC): s.box(x-21, 246, x+21, 314, str(i+1), 'cell')
s.dot(596, 280); s.l((596, 280), (612, 280)); s.t(620, 286, 'VBB', c='supt')
s.p('M656 20H846V522H656Z', 'chipline'); s.t(656, 546, 'Modulator, off chip'); s.t(334, 98, 'Output line', 'm', 'ol'); s.t(546, 207, 'Input line', '', 'il'); s.save('da-top')

s = Sch(540, 560, 'One gain cell: a cascoded differential pair with resistor and capacitor degeneration above a single tail current.')
for x, d, a, b in ((165, 1, 'OUTN', 'INP'), (375, -1, 'OUTP', 'INN')):
    g = -d; s.pin(x, 34, a); s.l((x, 34), (x, 80)); s.npn(x, 120, d); s.l((x, 160), (x, 184)); s.npn(x, 224, d)
    n = x+g*58; s.l((x+g*32, 120), (n, 120)); s.dot(n, 120); s.cap(n, 120, n, 172); s.gnd(n, 172); s.t(n+g*18, 151, '0.9 pF', 'e' if d > 0 else ''); s.res(n, 120, n+g*62, 120); s.t(n+g*30, 106, '20 Ω', 'm'); s.l((n+g*62, 120), (n+g*62, 84)); s.rail(n+g*62, 84, 'VCAS')
    s.l((x+g*32, 224), (x+g*145, 224)); s.pin(x+g*145, 224, b, dy=26, dx=d*6)
    r, c = x+d*74, x+g*92; s.l((c, 288), (r, 288)); s.l((x, 264), (x, 288)); s.dot(x, 288); s.res(r, 288, r, 402); s.cap(x, 288, x, 402, '41 fF', d); s.res(c, 288, c, 345, '45 Ω', g); s.cap(c, 345, c, 402, '200 fF', d); s.dot(x, 402); s.dot(r, 402)
s.t(270, 330, '32 Ω', 'm'); s.l((73, 402), (467, 402)); s.dot(270, 402); s.src(270, 402, 480, '12.5 mA', -1)
s.dot(400, 402); s.res(400, 402, 400, 456, '13 Ω'); s.cap(400, 456, 400, 510, '400 fF'); s.gnd(400, 510); s.save('da-cell')

# ---------------------------------------------------------------- codesigned pair: driver cells to scale (um from the PIC frame),
# equalizers and T-stubs spaced evenly for looks (on the chip the stations sit at 2752, 3806, 4191 and 5078 um)
XC = [90, 269, 462, 653, 875, 1135, 1369, 1603]
X = lambda u: round(92+(u-60)*.2085, 1)
s = Sch(1400, 576, 'Driver and modulator drawn as one circuit: eight cascode cells feed two rails, the rails reach the modulator through 71 T-stubs, and four equalizer stations along the way restore the signal. Light runs through the middle.')
M0, M1, HB = 446, 1240, 26                                     # modulator span, half width of an equalizer box
EQ = [M0+(M1-M0)*(i+1)/5 for i in range(4)]; GR = [M0]+[v for e in EQ for v in (e-HB-5, e+HB+5)]+[M1]
PER = [round(a+(b-a)*(k+.5)/n, 1) for n, a, b in zip((16, 13, 13, 13, 16), GR[::2], GR[1::2]) for k in range(n)]
assert len(PER) == 71
xe = X(5693); YR = (150, 430); YA = (270, 310); xs, xm = X(1610), X(1680)
s.p(f'M0 290H{xs:g}C{xs+9:g} 290 {xs+6:g} 270 {xm:g} 270H{xe+22:g}C{xe+45:g} 270 {xe+42:g} 290 {xe+62:g} 290H1398', 'light'); s.p(f'M{xs:g} 290C{xs+9:g} 290 {xs+6:g} 310 {xm:g} 310H{xe+22:g}C{xe+45:g} 310 {xe+42:g} 290 {xe+62:g} 290', 'light')
s.l((X(1690), 290), (xe, 290), c='bus')
for q, yr, yi, n in ((-1, 150, 222, 'INP'), (1, 430, 358, 'INN')):
    s.l((X(60), yr), (xe, yr), c='outl'); s.l((6, yi), (X(1603)+9, yi), c='inl'); s.pin(6, yi, n, '', -5, -14 if q < 0 else 26)
    for u, m in ((60, '29 Ω'), (5693, '57 Ω')): s.res(X(u), yr, X(u), yr+q*64, m); s.rail(X(u), yr+q*64, 'VTT 3.3 V', dy=-10 if q < 0 else 24)
    a, b = sorted((yr, yr+q*64)); s.ind(X(653), a, b, 'choke'); s.rail(X(653), yr+q*64, '3.3 V', dy=-10 if q < 0 else 24)
    for u in XC: x = X(u); s.l((x+7, yi), (x+7, 290)); s.dot(x+7, yi); s.l((x-7, yr), (x-7, 290)); s.dot(x-7, yr)
    e = 270 if q < 0 else 310; f = 262 if q < 0 else 318; k = 282 if q < 0 else 298
    s.p(''.join(f'M{u:g} {yr}V{f}' for u in PER), 'stub'); s.p(''.join(f'M{u-2.7:g} {f}h5.4' for u in PER), 'stub'); s.o.append('<path class="arr" d="' + ''.join(f'M{u-2.7:g} {k}h5.4l-2.7 {f-k}z' for u in PER) + '"/>')
for i, u in enumerate(XC): s.box(X(u)-14, 246, X(u)+14, 334, str(i+1), 'cell')
xt = X(1603)+9
for q, yi in ((-1, 222), (1, 358)): s.res(xt, yi, xt, yi+q*46); s.l((xt-9, yi+q*46), (xt+9, yi+q*46), c='sup')
for x in EQ: s.l((x, 150), (x, 430)); s.dot(x, 150); s.dot(x, 430); s.box(x-HB, 246, x+HB, 334, 'CTLE', 'eq')
s.t(X(850), 562, '8 driver cells', 'm'); s.t((M0+M1)/2, 562, 'Equalizers along the transmission line fix frequency-dependent loss', 'm'); s.t((M0+M1)/2, 126, 'Rails and 71 T-stubs, 5.6 mm', 'm', 'ol'); s.t(0, 316, 'Light in', c='lt'); s.t(1398, 316, 'Light out', 'e', 'lt'); s.save('co-top')

def half(n, head, label):
    s = Sch(680, 520, label); CP, CN = 220, 460
    for x, d, me, oth, yk, inn in ((CP, 1, 'CP rail', CN, 92, 'INP'), (CN, -1, 'CN rail', CP, 66, 'INN')):
        g = -d; s.pin(x, 34, me); s.l((x, 34), (x, 128)); s.npn(x, 168, d); s.l((x, 208), (x, 228)); s.npn(x, 268, d)
        v = x+g*72; s.l((x+g*32, 168), (v, 168)); s.dot(v-g*18, 168); s.cap(v-g*18, 168, v-g*18, 220); s.gnd(v-g*18, 220); s.rail(v, 168); s.t(v+g*20, 173, 'VCAS', 'e' if d > 0 else '', 'supt'); s.t(v+g*2, 208, '1.4 pF' if head else '0.9 pF', 'e' if d > 0 else '')
        B = x+g*158; s.l((x+g*32, 268), (B, 268)); s.dot(B, 268); s.l((B, 268), (B, yk))
        m = 300 if d > 0 else 380; s.l((B, yk), (m, yk)); s.dot(oth, yk); s.cap(m, yk, oth, yk)
        if head:
            s.l((B, 268), (B+g*40, 268)); s.pin(B+g*40, 268, inn, dy=28); s.l((x, 308), (x, 330)); s.dot(x, 330); s.res(x, 330, x, 440, '12 Ω', g); s.gnd(x, 440); w = x+d*70; s.l((x, 330), (w, 330)); s.res(w, 330, w, 385, '16 Ω' if d > 0 else '', d); s.cap(w, 385, w, 440, '165 fF' if d > 0 else '', d); s.gnd(w, 440)
        else:
            s.res(B, 268, B, 350); s.rail(B, 350, 'VBB 1.6 V', dy=26); s.l((x, 308), (x, 400)); s.dot(x, 345); s.src(x, 380, 450, '2.1 mA', g)
    s.t(340, 124, '1.2 fF each' if head else '8 fF each', 'm')
    if head: s.t(340, 500, 'Driver cell 3', 'm', 'mu')
    else: s.res(CP, 345, 295, 345, '62 Ω', -1); s.cap(295, 345, 340, 345); s.cap(340, 345, 385, 345); s.res(385, 345, CN, 345, '62 Ω', -1); s.t(340, 384, '12 fF each', 'm'); s.t(340, 500, 'Equalizer 1', 'm', 'mu')
    s.save(n)
half('co-cell', True, 'One driver cell: two class AB cascodes with emitters to ground and small capacitors crossed to the opposite rail.')
half('co-ctle', False, 'One equalizer: each half senses the opposite rail through a capacitor and adds current at high frequency only.')
