"""Printi niest, verliert eine Mandel, zuckt mit den Schultern und gibt Daumen hoch."""
import io, math, random, sys
import cairosvg
from PIL import Image
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from printi import figur, mandel, kruemel

random.seed(5)
W = H = 480
SK = 1.22
OX, OY = (W - 300 * SK) / 2, 52

def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def welt(x, y): return OX + x * SK, OY + y * SK  # Figurkoordinaten -> Bild

N = 84
# Krümel beim Niesen
kr = [dict(x=random.uniform(95, 205), y=random.uniform(60, 230), vx=random.uniform(-5, 5), vy=random.uniform(-7, -2),
           r=random.uniform(2.5, 5), rot=random.uniform(0, 360), vr=random.uniform(-20, 20)) for _ in range(16)]
for k in kr:
    k['vx'] += (k['x'] - 150) * .06
BODEN = 279

frames = []
for f in range(N):
    p = dict(id_suffix=str(f))
    text = None; text_gr = 0; extras = []
    # 0-13 winken
    if f < 14:
        w = math.sin(f * .9)
        p.update(arm_l=(200 + 8 * w, 240 + 22 * w, "offen"), dy=-abs(math.sin(f * .45)) * 4)
    # 14-24 die Nase kitzelt
    elif f < 25:
        t = ease((f - 14) / 9)
        p.update(rot=lerp(0, -9, t), dy=-4 * t, augen="halb" if f < 20 else "zu", mund="o", brauen_hoch=6 * t,
                 arm_l=(lerp(200, 160, t), lerp(240, 130, t), "faust"), arm_r=(lerp(20, 30, t), lerp(110, 80, t), "faust"),
                 sy=1 + .04 * t, sx=1 - .02 * t)
        text = "Ha…" if f < 20 else "Ha… Ha…"; text_gr = 30
    # 25-30 HATSCHI
    elif f < 31:
        t = ease((f - 25) / 2)
        p.update(rot=lerp(-9, 12, t), dy=lerp(-4, 0, t), sx=1 + .05 * t, sy=1 - .07 * t, augen="kneif", mund="hatschi", brauen_kipp=-4,
                 arm_l=(150, 120, "faust"), arm_r=(40, 80, "faust"), mandeln=(1, 1, 0))
        text = "HATSCHI!"; text_gr = 58 + (f - 25) * 3
    # 31-50 erschrocken, schaut der Mandel nach
    elif f < 51:
        t = ease((f - 31) / 5)
        blick = min(1, (f - 31) / 14)
        p.update(rot=lerp(12, 0, t), augen="gross", mund="o", brauen_hoch=9, px=lerp(4, 10, blick), py=lerp(-6, 12, blick),
                 arm_l=(190, 210, "offen"), arm_r=(-10, -30, "offen"), mandeln=(1, 1, 0))
    # 51-60 guckt an sich herunter auf das Loch
    elif f < 61:
        p.update(augen="auf", px=-2, py=10, mund="zitter", brauen_kipp=5, brauen_hoch=2, mandeln=(1, 1, 0),
                 arm_l=(150, 100, "faust"), arm_r=(30, 90, "faust"), rot=math.sin(f * 1.4) * 1.5)
    # 61-70 Schulterzucken
    elif f < 71:
        t = ease((f - 61) / 4)
        p.update(augen="froh", mund="schmal", brauen_hoch=8 * t, dy=-5 * t, mandeln=(1, 1, 0),
                 arm_l=(lerp(150, 170, t), lerp(100, 215, t), "offen"), arm_r=(lerp(30, 10, t), lerp(90, -35, t), "offen"))
    # 71-83 Daumen hoch und Zwinkern
    else:
        t = ease((f - 71) / 3)
        p.update(augen=["froh", "auf"], mund="grins", brauen_hoch=3, mandeln=(1, 1, 0), dy=-math.sin(min(1, (f - 71) / 4) * math.pi) * 10,
                 arm_r=(10, lerp(40, -75, t), "daumen"), arm_l=(150, 40, "faust"))
    # Hintergrund
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="#FFF3E0"/>',
           f'<rect y="{OY + BODEN * SK - 8}" width="{W}" height="{H}" fill="#F7E2C4"/>',
           f'<ellipse cx="{W / 2}" cy="{OY + 280 * SK}" rx="{80 - (p.get("dy", 0) * -1.2)}" ry="10" fill="#000" opacity=".1"/>']
    svg.append(f'<g transform="translate({OX:.1f} {OY:.1f}) scale({SK})">')
    svg.append(figur(**p))
    # fliegende Mandel und Krümel
    if f >= 25:
        t = f - 25
        mx, my = 176 + t * 5.5, 214 - 18 * t + 1.3 * t * t
        if my > BODEN - 4:
            my = BODEN - 4; mx = 176 + ((18 + math.sqrt(18 * 18 + 4 * 1.3 * (214 - BODEN + 4))) / (2 * 1.3)) * 5.5
            rot = 80
        else:
            rot = t * 40
        svg.append(mandel(mx, my, rot, 1.1))
        for k in kr:
            x, y = k['x'] + k['vx'] * t, k['y'] + k['vy'] * t + .5 * t * t
            r = k['rot'] + k['vr'] * t
            if y > BODEN - 2:
                tt = (-k['vy'] + math.sqrt(k['vy'] ** 2 + 2 * (BODEN - 2 - k['y']))) / 1
                x, y, r = k['x'] + k['vx'] * tt, BODEN - 2, k['rot'] + k['vr'] * tt
            svg.append(kruemel(x, y, k['r'], r))
    # Stern beim Daumen
    if f >= 74:
        g = 1 + .25 * math.sin(f)
        hx, hy = 268, 110
        svg.append(f'<g transform="translate({hx} {hy}) scale({g:.2f}) rotate({f * 8})"><path d="M0 -14 L4 -4 L14 0 L4 4 L0 14 L-4 4 L-14 0 L-4 -4Z" fill="#FFD23F" stroke="#E2A400" stroke-width="2"/></g>')
    svg.append('</g>')
    if text:
        svg.append(f'<text x="{W / 2 + (60 if text == "HATSCHI!" else 0)}" y="{70 if text != "HATSCHI!" else 64}" text-anchor="middle" font-family="Fredoka Light" font-weight="700" '
                   f'font-size="{text_gr}" fill="#E2462F" stroke="#FFF3E0" stroke-width="3" paint-order="stroke" transform="rotate({-6 if text == "HATSCHI!" else 0} {W / 2} 60)">{text}</text>')
    svg.append('</svg>')
    png = cairosvg.svg2png(bytestring="".join(svg).encode(), output_width=W, output_height=H)
    frames.append(Image.open(io.BytesIO(png)).convert("RGB"))

probe = Image.new("RGB", (W * 4, H))
for i, k in enumerate((5, 22, 27, 76)):
    probe.paste(frames[k], (i * W, 0))
pal = probe.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
gif = [fr.quantize(palette=pal, dither=Image.Dither.NONE) for fr in frames]
dauer = [75] * N
dauer[24] = 260; dauer[27] = 140; dauer[50] = 200; dauer[60] = 160; dauer[-1] = 1400
gif[0].save("printi_hatschi.gif", save_all=True, append_images=gif[1:], duration=dauer, loop=0, optimize=True)
for k in (6, 20, 27, 40, 56, 66, 80):
    frames[k].save(f"/tmp/ph_{k:03d}.png")
print("ok")
