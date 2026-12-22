"""Printi zeigt den Aachener Gruß (Klenkes): winken, überlegen, Klenkes, stolz, zwinkern."""
import io, math, sys
import cairosvg
from PIL import Image
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from printi import figur

W = H = 480
SK = 1.22
OX, OY = (W - 300 * SK) / 2 + 14, 58
BODEN = 279

def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def stern(x, y, r, rot, farbe="#FFD23F"):
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({r / 14:.2f})">'
            f'<path d="M0 -14 L4 -4 L14 0 L4 4 L0 14 L-4 4 L-14 0 L-4 -4Z" fill="{farbe}" stroke="#E2A400" stroke-width="2"/></g>')

def text(t, x, y, gr, farbe, rot=0):
    attr = f'x="{x}" y="{y}" text-anchor="middle" font-family="Fredoka Light" font-weight="700" font-size="{gr:.1f}" transform="rotate({rot} {x} {y})"'
    return (f'<text {attr} fill="#FFF3E0" stroke="#FFF3E0" stroke-width="8" stroke-linejoin="round">{t}</text>'
            f'<text {attr} fill="{farbe}">{t}</text>')

N = 62
frames = []
for f in range(N):
    p = dict(id_suffix=str(f))
    deko = []; oben = []
    atem = math.sin(f * .35) * .008
    if f < 10:                                    # schaut zur Seite
        p.update(augen="auf", px=-11, py=2, mund="schmal", sy=1 + atem, arm_l=(115, 95, "faust"))
    elif f < 15:                                  # Blick zum Betrachter
        t = ease((f - 10) / 4)
        p.update(augen="zu" if f == 12 else "auf", px=lerp(-11, 0, t), py=lerp(2, 0, t), mund="schmal", sy=1 + atem, arm_l=(115, 95, "faust"))
    elif f < 21:                                  # lächelt
        t = ease((f - 15) / 4)
        p.update(augen="auf", mund="laecheln" if t > .4 else "schmal", brauen_hoch=4 * t, baeckchen=1 + .5 * t, sy=1 + atem, arm_l=(115, 95, "faust"))
    elif f < 26:                                  # Hand hoch zur Faust
        t = ease((f - 21) / 4)
        p.update(augen="auf", mund="laecheln", brauen_hoch=4, baeckchen=1.5, arm_l=(lerp(115, 215, t), lerp(95, 256, t), "faust"))
    else:                                         # Klenkes
        k = f - 26
        wackel = 18 * math.sin((k - 8) * 1.3) if 8 <= k <= 15 else 0
        p.update(augen="froh" if k > 2 else "auf", mund="grins" if k > 2 else "laecheln", brauen_hoch=5, baeckchen=1.5,
                 arm_l=(215, 256, "klenkes"), klenkes_w=wackel,
                 sx=1 + .03 * math.exp(-k / 3), sy=1 - .04 * math.exp(-k / 3) + atem,
                 dy=-8 * abs(math.sin(min(k, 5) / 5 * math.pi)) if k < 6 else 0)
        if k >= 1:
            fx = 94 + 30 * math.cos(math.radians(215)) + 28 * math.cos(math.radians(256)) - 13
            fy = 150 + 30 * math.sin(math.radians(215)) + 28 * math.sin(math.radians(256)) - 20
            for i, (ox, oy, r) in enumerate(((-14, -14, 9), (10, -20, 6), (-22, 4, 5))):
                g_ = r * (.8 + .4 * math.sin(f * 1.3 + i * 2)) * min(1, k / 3)
                deko.append(stern(fx + ox, fy + oy, g_, f * 9 + i * 30))
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="#FFF3E0"/>',
           f'<rect y="{OY + BODEN * SK - 8}" width="{W}" height="{H}" fill="#F7E2C4"/>',
           f'<ellipse cx="{OX + 150 * SK}" cy="{OY + 280 * SK}" rx="{80 + p.get("dy", 0) * 1.2}" ry="10" fill="#000" opacity=".1"/>',
           f'<g transform="translate({OX:.1f} {OY:.1f}) scale({SK})">', figur(**p), *deko, '</g>', *oben, '</svg>']
    png = cairosvg.svg2png(bytestring="".join(svg).encode(), output_width=W, output_height=H)
    frames.append(Image.open(io.BytesIO(png)).convert("RGB"))

probe = Image.new("RGB", (W * 4, H))
for i, k in enumerate((5, 18, 30, 50)):
    probe.paste(frames[k], (i * W, 0))
pal = probe.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
gif = [fr.quantize(palette=pal, dither=Image.Dither.NONE) for fr in frames]
dauer = [75] * N
dauer[9] = 400; dauer[-1] = 1800
gif[0].save("printi_klenkes.gif", save_all=True, append_images=gif[1:], duration=dauer, loop=0, optimize=True)
print("ok")
