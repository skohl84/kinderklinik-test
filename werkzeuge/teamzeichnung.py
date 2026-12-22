"""Erzeugt static/team_platzhalter.svg: freundliche Strichmännchen-Gruppe als Platzhalter für das Teamfoto."""
import math, random
from pathlib import Path

random.seed(7)
W, H = 1200, 400
NAVY = "#12304F"
FARBEN = ["#0066B3", "#6A9C00", "#E2462F", "#F2A900", "#00808A", "#8A4FB8", "#F07B22", "#D6337A", "#2E9FD8", "#4CAF6A"]
HAAR = ["#4A3426", "#2B2B2B", "#C8892E", "#8C5A33", "#B5B5B5", "#6B3E26", "#E0B867"]
HAUT = ["#FFE3CC", "#F6CDA8", "#E8B48A", "#C98E62", "#A8714A", "#7A4E33", "#FFE9D6"]

out = []
def a(s): out.append(s)

def figur(x, boden, gr, farbe, haltung, haar, haut, extra=()):
    k = gr / 100  # Skalierung
    kopf_r = 17 * k
    hals = boden - 92 * k
    kopf_y = hals - kopf_r - 2 * k
    huefte = boden - 42 * k
    sw = 6.5 * k
    g = []
    # Beine
    g.append(f'<path d="M{x},{huefte} L{x-11*k},{boden} M{x},{huefte} L{x+11*k},{boden}" stroke="{NAVY}" stroke-width="{sw}" stroke-linecap="round" fill="none"/>')
    # Oberkörper als farbiges Shirt (dicke Linie)
    g.append(f'<path d="M{x},{hals+4*k} L{x},{huefte}" stroke="{farbe}" stroke-width="{16*k}" stroke-linecap="round"/>')
    # Arme
    sy = hals + 10 * k
    arme = {
        "winken":  [(x-8*k, sy, x-28*k, sy+30*k), (x+8*k, sy, x+30*k, sy-34*k)],
        "beide":   [(x-8*k, sy, x-30*k, sy-32*k), (x+8*k, sy, x+30*k, sy-32*k)],
        "huefte":  [(x-8*k, sy, x-22*k, sy+16*k, x-8*k, sy+30*k), (x+8*k, sy, x+22*k, sy+16*k, x+8*k, sy+30*k)],
        "arm":     [(x-8*k, sy, x-34*k, sy+4*k), (x+8*k, sy, x+34*k, sy+4*k)],
        "daumen":  [(x-8*k, sy, x-26*k, sy+30*k), (x+8*k, sy, x+26*k, sy+6*k, x+30*k, sy-12*k)],
        "unten":   [(x-8*k, sy, x-24*k, sy+32*k), (x+8*k, sy, x+24*k, sy+32*k)],
    }[haltung]
    for arm in arme:
        pts = " L".join(f"{arm[i]},{arm[i+1]}" for i in range(0, len(arm), 2))
        g.append(f'<path d="M{pts}" stroke="{NAVY}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
    if haltung == "daumen":
        g.append(f'<circle cx="{x+30*k}" cy="{sy-14*k}" r="{4*k}" fill="{NAVY}"/>')
    # Kopf
    g.append(f'<circle cx="{x}" cy="{kopf_y}" r="{kopf_r}" fill="{haut}" stroke="{NAVY}" stroke-width="{3*k}"/>')
    # Haare
    if haar[0] == "kurz":
        g.append(f'<path d="M{x-kopf_r},{kopf_y-2*k} Q{x-kopf_r+2*k},{kopf_y-kopf_r-6*k} {x},{kopf_y-kopf_r-3*k} Q{x+kopf_r-2*k},{kopf_y-kopf_r-6*k} {x+kopf_r},{kopf_y-2*k} Q{x+6*k},{kopf_y-kopf_r+4*k} {x-kopf_r},{kopf_y-2*k}Z" fill="{haar[1]}"/>')
    elif haar[0] == "lang":
        g.append(f'<path d="M{x-kopf_r-2*k},{kopf_y+16*k} Q{x-kopf_r-6*k},{kopf_y-kopf_r-6*k} {x},{kopf_y-kopf_r-4*k} Q{x+kopf_r+6*k},{kopf_y-kopf_r-6*k} {x+kopf_r+2*k},{kopf_y+16*k} L{x+kopf_r-3*k},{kopf_y-2*k} Q{x},{kopf_y-kopf_r+3*k} {x-kopf_r+3*k},{kopf_y-2*k}Z" fill="{haar[1]}"/>')
    elif haar[0] == "zopf":
        g.append(f'<circle cx="{x+kopf_r+3*k}" cy="{kopf_y-6*k}" r="{7*k}" fill="{haar[1]}"/>')
        g.append(f'<path d="M{x-kopf_r},{kopf_y-2*k} Q{x},{kopf_y-kopf_r-10*k} {x+kopf_r},{kopf_y-2*k} Q{x},{kopf_y-kopf_r+3*k} {x-kopf_r},{kopf_y-2*k}Z" fill="{haar[1]}"/>')
    elif haar[0] == "dutt":
        g.append(f'<circle cx="{x}" cy="{kopf_y-kopf_r-4*k}" r="{7*k}" fill="{haar[1]}"/>')
        g.append(f'<path d="M{x-kopf_r},{kopf_y-2*k} Q{x},{kopf_y-kopf_r-9*k} {x+kopf_r},{kopf_y-2*k} Q{x},{kopf_y-kopf_r+3*k} {x-kopf_r},{kopf_y-2*k}Z" fill="{haar[1]}"/>')
    elif haar[0] == "locken":
        for i in range(7):
            w = math.pi * (0.95 + i * 0.18)
            g.append(f'<circle cx="{x+math.cos(w)*kopf_r*0.95}" cy="{kopf_y+math.sin(w)*kopf_r*0.95-1*k}" r="{6*k}" fill="{haar[1]}"/>')
    elif haar[0] == "muetze":
        g.append(f'<path d="M{x-kopf_r-1*k},{kopf_y-3*k} Q{x},{kopf_y-kopf_r-14*k} {x+kopf_r+1*k},{kopf_y-3*k}Z" fill="{haar[1]}"/>')
    # Gesicht
    g.append(f'<circle cx="{x-6*k}" cy="{kopf_y+1*k}" r="{2.2*k}" fill="{NAVY}"/><circle cx="{x+6*k}" cy="{kopf_y+1*k}" r="{2.2*k}" fill="{NAVY}"/>')
    g.append(f'<path d="M{x-7*k},{kopf_y+7*k} Q{x},{kopf_y+14*k} {x+7*k},{kopf_y+7*k}" stroke="{NAVY}" stroke-width="{2.4*k}" fill="none" stroke-linecap="round"/>')
    g.append(f'<circle cx="{x-11*k}" cy="{kopf_y+7*k}" r="{3.2*k}" fill="#F59AA5" opacity=".7"/><circle cx="{x+11*k}" cy="{kopf_y+7*k}" r="{3.2*k}" fill="#F59AA5" opacity=".7"/>')
    if "brille" in extra:
        g.append(f'<g stroke="{NAVY}" stroke-width="{1.8*k}" fill="none"><circle cx="{x-6*k}" cy="{kopf_y+1*k}" r="{5*k}"/><circle cx="{x+6*k}" cy="{kopf_y+1*k}" r="{5*k}"/><path d="M{x-1*k},{kopf_y+1*k} L{x+1*k},{kopf_y+1*k}"/></g>')
    if "stetho" in extra:
        g.append(f'<path d="M{x-6*k},{hals+3*k} Q{x-9*k},{hals+26*k} {x},{hals+28*k} Q{x+9*k},{hals+26*k} {x+6*k},{hals+3*k}" stroke="#DDE6EF" stroke-width="{2.6*k}" fill="none"/><circle cx="{x}" cy="{hals+30*k}" r="{3.5*k}" fill="#DDE6EF" stroke="{NAVY}" stroke-width="{1*k}"/>')
    if "herz" in extra:
        hx, hy = x + 3 * k, hals + 16 * k
        g.append(f'<path d="M{hx},{hy+5*k} C{hx-9*k},{hy-1*k} {hx-4*k},{hy-8*k} {hx},{hy-3*k} C{hx+4*k},{hy-8*k} {hx+9*k},{hy-1*k} {hx},{hy+5*k}Z" fill="#fff" opacity=".9"/>')
    if "ballon" in extra:
        bx, by = x + 30 * k, hals - 70 * k
        g.append(f'<path d="M{x+30*k},{sy-34*k} Q{x+38*k},{by+40*k} {bx},{by+24*k}" stroke="{NAVY}" stroke-width="{1.5*k}" fill="none"/>')
        g.append(f'<ellipse cx="{bx}" cy="{by}" rx="{17*k}" ry="{21*k}" fill="#E2462F"/><path d="M{bx-2*k},{by+21*k} L{bx+3*k},{by+21*k} L{bx},{by+25*k}Z" fill="#E2462F"/><ellipse cx="{bx-6*k}" cy="{by-8*k}" rx="{4*k}" ry="{6*k}" fill="#fff" opacity=".5"/>')
    a('<g>' + "".join(g) + '</g>')

def hund(x, boden, k=1.0):
    # Therapiehund, freundlich
    c = "#C8892E"
    a(f'<g><path d="M{x-30*k},{boden-24*k} L{x-34*k},{boden} M{x-18*k},{boden-24*k} L{x-16*k},{boden} M{x+14*k},{boden-24*k} L{x+12*k},{boden} M{x+24*k},{boden-24*k} L{x+28*k},{boden}" stroke="{NAVY}" stroke-width="{6*k}" stroke-linecap="round"/>'
      f'<ellipse cx="{x-3*k}" cy="{boden-30*k}" rx="{34*k}" ry="{15*k}" fill="{c}" stroke="{NAVY}" stroke-width="{3*k}"/>'
      f'<path d="M{x-36*k},{boden-36*k} Q{x-54*k},{boden-60*k} {x-46*k},{boden-70*k}" stroke="{NAVY}" stroke-width="{5*k}" fill="none" stroke-linecap="round"/>'
      f'<circle cx="{x+36*k}" cy="{boden-52*k}" r="{18*k}" fill="{c}" stroke="{NAVY}" stroke-width="{3*k}"/>'
      f'<path d="M{x+22*k},{boden-64*k} Q{x+14*k},{boden-46*k} {x+24*k},{boden-40*k}" fill="#8C5A33" stroke="{NAVY}" stroke-width="{2.5*k}"/>'
      f'<circle cx="{x+40*k}" cy="{boden-56*k}" r="{2.4*k}" fill="{NAVY}"/><ellipse cx="{x+53*k}" cy="{boden-50*k}" rx="{4.5*k}" ry="{3.5*k}" fill="{NAVY}"/>'
      f'<path d="M{x+40*k},{boden-44*k} Q{x+46*k},{boden-40*k} {x+51*k},{boden-44*k}" stroke="{NAVY}" stroke-width="{2*k}" fill="none" stroke-linecap="round"/>'
      f'<path d="M{x+44*k},{boden-42*k} Q{x+46*k},{boden-34*k} {x+49*k},{boden-42*k}" fill="#E2462F"/>'
      f'<path d="M{x+20*k},{boden-40*k} L{x+30*k},{boden-36*k}" stroke="#0066B3" stroke-width="{5*k}" stroke-linecap="round"/></g>')

# Hintergrund
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" role="img" aria-label="Gezeichnete Gruppe">')
a('<defs><linearGradient id="himmel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#DCEEFC"/><stop offset="1" stop-color="#F4F9FE"/></linearGradient></defs>')
a(f'<rect width="{W}" height="{H}" fill="url(#himmel)"/>')
# Sonne
a('<g transform="translate(1110,70)"><circle r="30" fill="#FFD23F"/>' + "".join(
    f'<path d="M{math.cos(i*math.pi/6)*40},{math.sin(i*math.pi/6)*40} L{math.cos(i*math.pi/6)*52},{math.sin(i*math.pi/6)*52}" stroke="#FFD23F" stroke-width="5" stroke-linecap="round"/>' for i in range(12)) + '</g>')
# Wolken
for cx, cy, s in [(140, 70, 1), (560, 48, .8), (860, 92, .7)]:
    a(f'<g fill="#fff" transform="translate({cx},{cy}) scale({s})"><ellipse cx="0" cy="0" rx="46" ry="20"/><circle cx="-18" cy="-12" r="20"/><circle cx="14" cy="-18" r="24"/></g>')
# Wimpelkette
pts = [(0, 30), (300, 80), (600, 40), (900, 86), (1200, 36)]
a('<path d="M0,30 Q150,74 300,80 Q450,82 600,40 Q750,60 900,86 Q1050,92 1200,36" stroke="#9FB6CC" stroke-width="2" fill="none"/>')
def kette_y(xx):
    # grob entlang der Kurve
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= xx <= x1:
            t = (xx - x0) / (x1 - x0)
            return y0 + (y1 - y0) * t + math.sin(t * math.pi) * 18
    return 40
for i, xx in enumerate(range(40, 1200, 56)):
    yy = kette_y(xx)
    a(f'<path d="M{xx-11},{yy} L{xx+11},{yy} L{xx},{yy+22}Z" fill="{FARBEN[i % len(FARBEN)]}" opacity=".85"/>')
# Wiese
a(f'<path d="M0,{H-46} Q300,{H-70} 600,{H-52} T1200,{H-58} L1200,{H} L0,{H}Z" fill="#BFE08A"/>')
a(f'<path d="M0,{H-24} Q400,{H-40} 800,{H-26} T1200,{H-30} L1200,{H} L0,{H}Z" fill="#A6D46A"/>')
for i in range(26):
    bx = 25 + i * 46 + random.randint(-10, 10); by = H - 14 - random.randint(0, 16)
    col = random.choice(["#fff", "#FFD23F", "#F59AA5", "#fff"])
    a(f'<g transform="translate({bx},{by})">' + "".join(f'<circle cx="{math.cos(j*1.2566)*4}" cy="{math.sin(j*1.2566)*4}" r="3.2" fill="{col}"/>' for j in range(5)) + '<circle r="2.4" fill="#F2A900"/></g>')

# Hintere Reihe (etwas kleiner, höher)
haltungen = ["winken", "beide", "huefte", "arm", "daumen", "unten"]
frisuren = ["kurz", "lang", "zopf", "dutt", "locken", "muetze", "kurz", "lang"]
extras = [("stetho",), ("brille",), (), ("herz",), ("stetho", "brille"), (), ("brille",), ("herz",)]
hinten = list(range(70, 1180, 78))
for i, x in enumerate(hinten):
    figur(x + random.randint(-6, 6), H - 66, 92 + random.randint(-6, 8), FARBEN[(i * 3) % len(FARBEN)],
          random.choice(["arm", "arm", "winken", "unten", "beide"]),
          (frisuren[(i * 5) % len(frisuren)], HAAR[i % len(HAAR)]), HAUT[(i * 2) % len(HAUT)], extras[i % len(extras)])
# Vordere Reihe
vorne = list(range(110, 1160, 92))
for i, x in enumerate(vorne):
    if i == 6:
        hund(x - 6, H - 20, 1.05); continue
    ex = extras[(i + 3) % len(extras)]
    if i == 9: ex = ex + ("ballon",)
    hal = haltungen[(i * 2) % len(haltungen)]
    if i == 9: hal = "winken"
    figur(x + random.randint(-5, 5), H - 20, 112 + random.randint(-6, 8), FARBEN[(i * 7 + 1) % len(FARBEN)], hal,
          (frisuren[(i * 3 + 1) % len(frisuren)], HAAR[(i + 3) % len(HAAR)]), HAUT[(i * 3 + 1) % len(HAUT)], ex)
a('</svg>')

def r(m):
    return m
svg = "\n".join(out)
import re
svg = re.sub(r"(\d+\.\d{2})\d+", r"\1", svg)
Path(__file__).with_name("static").joinpath("team_platzhalter.svg").write_text(svg, encoding="utf-8")
print(len(svg), "Bytes")
