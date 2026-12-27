"""The four art bands between sections of the homepage.
  print  images/work/band-print-*.webp   metal of the co-designed driver, one ink per layer
  rays   _includes/bands/rays.svg        two sets of circles, filled even-odd (js/motion.js moves the centers)
  eye    images/work/band-eye.webp       PAM4 traces of the co-designed modulator, piled up
  tile   images/work/band-tile.svg       one waveguide tile, turned at random on the page
Run: python3 _tools/bands.py path/to/Codesigned_distributed_amplifier_MZM
Needs gdstk, numpy and Pillow."""
import os, sys, math, gdstk, numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); WORK = os.path.join(ROOT, 'images', 'work')
repo = sys.argv[1]
rgb = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))

def inks():
    W, H, cx, w = 5760, 2160, 640, 590; k = W/w                 # um across the picture
    cell = gdstk.read_gds(os.path.join(repo, 'layout', 'out', 'eic.gds')).top_level()[0]; ps = {}
    for p in cell.get_polygons():
        if p.layer in (126, 134, 67, 8) and p.datatype == 0: ps.setdefault(p.layer, []).append(p.points)
    for n, l, ink in ((1, 126, '#ffba1a'), (2, 134, '#ff4a1c'), (3, 67, '#f75fa0'), (4, 8, '#2f3fe0')):
        m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
        for q in ps[l]:
            if q[:, 0].max() > cx-w/2 and q[:, 0].min() < cx+w/2: d.polygon([((x-cx+w/2)*k, H/2-y*k) for x, y in q], fill=255)
        im = Image.new('RGBA', (W//2, H//2), rgb(ink)+(0,)); im.putalpha(m.resize((W//2, H//2), Image.LANCZOS))
        f = os.path.join(WORK, 'band-print-%d.webp' % n); im.save(f, quality=82, alpha_quality=80, method=6); print(f, os.path.getsize(f)//1024, 'KB')

def rays():
    W, H, STEP, SEP = 1440, 540, 6.75, 200; d = ''
    for cx in (W/2-SEP, W/2+SEP):
        for i in range(1, int(math.hypot(W/2+SEP, H+10)/STEP)+2):
            r = i*STEP; d += 'M%g %ga%g %g 0 1 0 %g 0a%g %g 0 1 0 %g 0' % (cx-r, H+10, r, r, 2*r, r, r, -2*r)
    os.makedirs(os.path.join(ROOT, '_includes', 'bands'), exist_ok=True)
    open(os.path.join(ROOT, '_includes', 'bands', 'rays.svg'), 'w').write('<svg viewBox="0 0 %d %d" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><path fill-rule="evenodd" d="%s"/></svg>\n' % (W, H, d))

def eye():
    P = np.load(os.path.join(repo, 'results', 'eyes_si.npz'))['P']; P = (P-P.min())/(P.max()-P.min()); n = 32; N = len(P)//n
    W, H, UI = 3600, 1200, 3.0; xs = np.linspace(0, W, 361); acc = np.zeros((H, W, 3), np.float32)
    cols = ('#3a3aff', '#8a5bff', '#f75fa0', '#ff4a1c', '#ffba1a'); pile = [np.zeros((H, W), np.float32) for _ in cols]
    for u in range(N-4):
        v = np.interp(u*n+n/2+np.linspace(0, UI*n, 361), np.arange(len(P)), P)
        c = int(np.clip(round((P[u*n+n]+P[(u+2)*n])*2), 0, 4)); im = Image.new('L', (W, H), 0)
        ImageDraw.Draw(im).line(list(zip(xs, H*1.05-v*H*1.1)), fill=255, width=12, joint='curve'); pile[c] += np.asarray(im, np.float32)/255
    for m, c in zip(pile, cols):
        g = np.asarray(Image.fromarray(np.clip(m*14, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(18)), np.float32)/255
        acc += ((1-np.exp(-m*.36))*.9+g*.7)[..., None]*np.array(rgb(c), np.float32)/255
    a = np.array(rgb('#0b0b0d'))/255+1-np.exp(-1.7*acc); f = os.path.join(WORK, 'band-eye.webp')
    Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8')).resize((2700, 900), Image.LANCZOS).save(f, quality=72, method=6); print(f, os.path.getsize(f)//1024, 'KB')

def tile():
    cols = ('#0b0b0d', '#f75fa0', '#f3ecdf', '#2727c7', '#f3ecdf', '#f75fa0', '#0b0b0d', '#ffba1a'); s = ''
    for c in (0, 100):
        for i, b in enumerate(cols): s += '<circle cx="%d" cy="%d" r="%.2f" fill="%s"/>' % (c, c, 86-i*72/7, b)
    open(os.path.join(WORK, 'band-tile.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 100 100"><path fill="#ffba1a" d="M0 0h100v100H0z"/>%s</svg>\n' % s)

inks(); rays(); eye(); tile()
