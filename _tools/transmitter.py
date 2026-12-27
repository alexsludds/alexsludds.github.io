"""Eight copies of the co-designed photonic chip behind two 1:4 splitter trees -> images/work/photonflux-1600g.webp
A composed picture: the chips are the real layout, the splitter trees are added here.
Run: python3 _tools/transmitter.py path/to/Codesigned_distributed_amplifier_MZM/layout/out/pic.gds [out.gds]
Needs gdstk and Pillow."""
import os, sys, gdstk
from PIL import Image, ImageDraw
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'work', 'photonflux-1600g.webp')
PITCH, X0, L1, L2, XL = 1130, -545, -1550, -1050, -1900         # um: lane pitch, chip input, first and second splitter, die edge
lib = gdstk.read_gds(sys.argv[1]); pic = lib.top_level()[0]; top = lib.new_cell('tx_1600g')
Y = [(3.5-i)*PITCH for i in range(8)]
for y in Y: top.add(gdstk.Reference(pic, (0, y)))

def wg(*q): top.add(gdstk.FlexPath(q, .6, bend_radius=90, layer=1))
def split(x, y, dy, xe):                                        # 1x2 splitter with the body used inside the chip, arms to (xe, y +- dy)
    top.add(gdstk.rectangle((x, y-1.7), (x+14.1, y+1.7), layer=1))
    for s in (1, -1): wg((x+14, y+s*.95), (x+200, y+s*.95), (x+200, y+s*dy), (xe, y+s*dy))
for g in (Y[:4], Y[4:]):
    c = sum(g)/4; wg((XL, c), (L1, c)); split(L1, c, PITCH, L2)
    for s in (1, -1): split(L2, c+s*PITCH, PITCH/2, X0+1)
if len(sys.argv) > 2: lib.write_gds(sys.argv[2])

x0, x1, y1 = XL, 6717, Y[0]+640; y0 = -y1; k = 3600/(x1-x0); W, H = 3600, round((y1-y0)*k); ps = {}
for p in top.get_polygons(): ps.setdefault(p.layer, []).append(p.points)
im = Image.new('RGB', (W, H), '#0b0b0d'); d = ImageDraw.Draw(im)
for l, c, w in ((49, '#006860', 0), (48, '#00b7a8', 0), (3, '#f75fa0', 0), (41, '#8a5bff', 0), (45, '#ffba1a', 0), (47, '#ff4a1c', 3), (100, '#ff4a1c', 0), (1, '#f75fa0', 5)):
    for q in ps.get(l, []):
        if l == 1 and 3000 < q[:, 0].max()-q[:, 0].min() < 4500:  # modulator arms: thin lines, without the etched strips beside them
            if q[:, 1].max()-q[:, 1].min() > 1: continue
            w = 3
        elif l == 1: w = 5
        P = [((x-x0)*k, (y1-y)*k) for x, y in q]; d.polygon(P, fill=c)
        if w: d.line(P+P[:1], fill=c, width=w)
im = im.resize((W//2, H//2), Image.LANCZOS); im.save(OUT, quality=80, method=6); print(OUT, im.size, os.path.getsize(OUT)//1024, 'KB')
