"""Printi, die Aachener Printe: parametrisierbare Figur als SVG, für Posen und GIFs."""
import math

BRAUN = "#4A2A12"
DUNKEL = "#3A2210"

def _arm(schulter, a1, a2, l1=30, l2=28, hand="offen", klenkes_w=0):
    sx, sy = schulter
    ex, ey = sx + l1 * math.cos(math.radians(a1)), sy + l1 * math.sin(math.radians(a1))
    hx, hy = ex + l2 * math.cos(math.radians(a2)), ey + l2 * math.sin(math.radians(a2))
    s = f'<path d="M{sx:.1f} {sy:.1f} Q{ex:.1f} {ey:.1f} {hx:.1f} {hy:.1f}" stroke="{BRAUN}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    w = a2  # Blickrichtung der Hand
    if hand == "offen":
        fing = ""
        for d in (-38, 0, 38):
            r = math.radians(w + d)
            fing += f'<path d="M{hx + 9 * math.cos(r):.1f} {hy + 9 * math.sin(r):.1f} L{hx + 17 * math.cos(r):.1f} {hy + 17 * math.sin(r):.1f}" stroke="{DUNKEL}" stroke-width="3.5" stroke-linecap="round"/>'
        s += fing + f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="12" fill="#fff" stroke="{DUNKEL}" stroke-width="3.5"/>'
    elif hand == "daumen":
        s += (f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="12" fill="#fff" stroke="{DUNKEL}" stroke-width="3.5"/>'
              f'<path d="M{hx - 3:.1f} {hy - 8:.1f} L{hx - 3:.1f} {hy - 22:.1f}" stroke="{DUNKEL}" stroke-width="12" stroke-linecap="round"/>'
              f'<path d="M{hx - 3:.1f} {hy - 8:.1f} L{hx - 3:.1f} {hy - 22:.1f}" stroke="#fff" stroke-width="5.5" stroke-linecap="round"/>'
              f'<path d="M{hx - 8:.1f} {hy - 1:.1f} h11 M{hx - 8:.1f} {hy + 5:.1f} h11" stroke="{DUNKEL}" stroke-width="2" stroke-linecap="round"/>')
    elif hand == "klenkes":
        # Faust mit eingerollten Fingern, nur der kleine Finger steht nach oben (Klenkes)
        w = math.radians(-112 + klenkes_w)
        bx, by = hx - 10, hy - 6
        tx, ty = bx + 14 * math.cos(w), by + 14 * math.sin(w)
        s += (f'<path d="M{bx:.1f} {by:.1f} L{tx:.1f} {ty:.1f}" stroke="{DUNKEL}" stroke-width="9.5" stroke-linecap="round"/>'
              f'<path d="M{bx:.1f} {by:.1f} L{tx:.1f} {ty:.1f}" stroke="#fff" stroke-width="3.8" stroke-linecap="round"/>'
              f'<rect x="{hx - 13:.1f}" y="{hy - 11:.1f}" width="26" height="22" rx="9" fill="#fff" stroke="{DUNKEL}" stroke-width="3.5"/>'
              f'<path d="M{bx + .5:.1f} {by + 1:.1f} L{tx + .5:.1f} {ty + 1:.1f}" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/>'
              f'<path d="M{hx - 4:.1f} {hy - 11:.1f} v6 M{hx + 3:.1f} {hy - 11:.1f} v6 M{hx + 9:.1f} {hy - 10:.1f} v5" stroke="{DUNKEL}" stroke-width="2" stroke-linecap="round"/>'
              f'<path d="M{hx + 12:.1f} {hy + 1:.1f} Q{hx + 2:.1f} {hy + 3:.1f} {hx - 5:.1f} {hy - 1:.1f}" stroke="{DUNKEL}" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
    else:  # faust
        s += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="11" fill="#fff" stroke="{DUNKEL}" stroke-width="3.5"/>'
    return s

def _schuh(x, y):
    return (f'<path d="M{x - 20} {y + 10} C{x - 20} {y - 4} {x - 8} {y - 8} {x + 2} {y - 6} C{x + 12} {y - 4} {x + 16} {y + 4} {x + 16} {y + 10} Z" fill="#E2462F" stroke="{DUNKEL}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M{x - 16} {y + 6} H{x + 12}" stroke="#fff" stroke-width="3" stroke-linecap="round"/>')

def _augen(modus, px, py, brauen_hoch, brauen_kipp):
    s = ""
    for i, (cx, cy) in enumerate(((128, 118), (172, 118))):
        m = modus[i] if isinstance(modus, (list, tuple)) else modus
        if m == "auf":
            s += (f'<ellipse cx="{cx}" cy="{cy}" rx="16" ry="19" fill="#fff" stroke="{DUNKEL}" stroke-width="3.5"/>'
                  f'<circle cx="{cx + 4 + px:.1f}" cy="{cy + 4 + py:.1f}" r="8.5" fill="#2A1A10"/>'
                  f'<circle cx="{cx + 7 + px:.1f}" cy="{cy + py:.1f}" r="3" fill="#fff"/>')
        elif m == "gross":
            s += (f'<ellipse cx="{cx}" cy="{cy - 2}" rx="18" ry="22" fill="#fff" stroke="{DUNKEL}" stroke-width="3.5"/>'
                  f'<circle cx="{cx + px:.1f}" cy="{cy + py:.1f}" r="5" fill="#2A1A10"/>')
        elif m == "halb":
            s += (f'<ellipse cx="{cx}" cy="{cy}" rx="16" ry="19" fill="#fff" stroke="{DUNKEL}" stroke-width="3.5"/>'
                  f'<circle cx="{cx + 3 + px:.1f}" cy="{cy + 6 + py:.1f}" r="8" fill="#2A1A10"/>'
                  f'<path d="M{cx - 16} {cy - 1} Q{cx} {cy - 22} {cx + 16} {cy - 1} Z" fill="#9A5B2A" stroke="{DUNKEL}" stroke-width="3.5" stroke-linejoin="round"/>')
        elif m == "froh":
            s += f'<path d="M{cx - 13} {cy + 4} Q{cx} {cy - 14} {cx + 13} {cy + 4}" stroke="{DUNKEL}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
        elif m == "kneif":
            r = 1 if i == 0 else -1
            s += f'<path d="M{cx - 12 * r} {cy - 9} L{cx + 10 * r} {cy} L{cx - 12 * r} {cy + 9}" stroke="{DUNKEL}" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        else:  # zu
            s += f'<path d="M{cx - 13} {cy + 2} Q{cx} {cy + 10} {cx + 13} {cy + 2}" stroke="{DUNKEL}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
    for i, (x0, x1, ym) in enumerate(((112, 140, 92), (160, 188, 92))):
        k = brauen_kipp * (1 if i == 0 else -1)
        y0, y1 = ym - brauen_hoch + k, ym - brauen_hoch - k
        s += f'<path d="M{x0} {y0:.1f} Q{(x0 + x1) / 2} {min(y0, y1) - 8:.1f} {x1} {y1:.1f}" stroke="{DUNKEL}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    return s

def _mund(typ):
    if typ == "grins":
        return (f'<path d="M118 146 Q150 190 182 146 Q150 158 118 146 Z" fill="#6B1F1F" stroke="{DUNKEL}" stroke-width="3.5" stroke-linejoin="round"/>'
                f'<path d="M120 147 Q150 158 180 147 L178 153 Q150 162 122 153 Z" fill="#fff"/>'
                f'<path d="M136 166 Q150 176 164 166 Q150 160 136 166Z" fill="#F07C8C"/>')
    if typ == "o":
        return f'<ellipse cx="150" cy="160" rx="9" ry="11" fill="#6B1F1F" stroke="{DUNKEL}" stroke-width="3.5"/>'
    if typ == "hatschi":
        return (f'<path d="M122 148 Q150 140 178 148 Q176 184 150 186 Q124 184 122 148 Z" fill="#6B1F1F" stroke="{DUNKEL}" stroke-width="3.5" stroke-linejoin="round"/>'
                f'<path d="M134 174 Q150 166 166 174 Q160 184 150 184 Q140 184 134 174Z" fill="#F07C8C"/>')
    if typ == "zitter":
        return f'<path d="M126 160 q6 -6 12 0 t12 0 t12 0 t12 0" stroke="{DUNKEL}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    if typ == "schmal":
        return f'<path d="M130 154 Q150 168 170 154" stroke="{DUNKEL}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    return (f'<path d="M124 150 Q150 178 176 150 Q150 160 124 150 Z" fill="#6B1F1F" stroke="{DUNKEL}" stroke-width="3.5" stroke-linejoin="round"/>'
            f'<path d="M138 162 Q150 170 162 162 Q150 156 138 162Z" fill="#F07C8C"/>')

MANDELN = ['M124 222 c-8 -10 -4 -22 8 -24 c4 10 2 20 -8 24z', 'M150 226 c-6 -12 0 -22 10 -22 c2 10 -2 20 -10 22z', 'M176 222 c-4 -12 4 -22 14 -20 c0 10 -6 18 -14 20z']
KRISTALLE = [(106, 190, 20), (190, 176, -30), (112, 72, 40), (176, 206, 0), (138, 212, -15), (104, 140, 0), (194, 128, 25), (150, 70, 0)]

def figur(dx=0, dy=0, rot=0, sx=1, sy=1, augen="auf", px=0, py=0, brauen_hoch=0, brauen_kipp=0, mund="laecheln",
          arm_l=(200, 235, "offen"), arm_r=(20, 110, "faust"), fuss_l=(0, 0), fuss_r=(0, 0), mandeln=(1, 1, 1),
          baeckchen=1.0, id_suffix="a", thermometer=False, arm_vorne=(), klenkes_w=0):
    """Gibt die Figur als SVG-Gruppe zurück (Koordinaten 300×300, Füße bei y≈276)."""
    mid = f"biss_{id_suffix}"
    s = []
    s.append(f'<g transform="translate({dx:.1f} {dy:.1f}) translate(150 276) rotate({rot:.1f}) scale({sx:.3f} {sy:.3f}) translate(-150 -276)">')
    s.append(f'<defs><mask id="{mid}"><rect x="-200" y="-200" width="700" height="700" fill="#fff"/><circle cx="212" cy="62" r="16" fill="#000"/><circle cx="198" cy="52" r="12" fill="#000"/><circle cx="216" cy="80" r="11" fill="#000"/></mask>'
             f'<linearGradient id="teig_{id_suffix}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#B06E35"/><stop offset="1" stop-color="#8A5226"/></linearGradient></defs>')
    # Beine
    lx, ly = 124 + fuss_l[0], 266 + fuss_l[1]
    rx, ry = 178 + fuss_r[0], 266 + fuss_r[1]
    s.append(f'<path d="M130 236 L{lx} {ly}" stroke="{BRAUN}" stroke-width="7" stroke-linecap="round"/>')
    s.append(f'<path d="M170 236 L{rx} {ry}" stroke="{BRAUN}" stroke-width="7" stroke-linecap="round"/>')
    s.append(_schuh(lx - 2, ly + 2)); s.append(_schuh(rx + 6, ry + 2))
    # Arme hinter dem Körper? Nein, Arme liegen vorne an den Seiten
    if "l" not in arm_vorne:
        s.append(_arm((94, 150), arm_l[0], arm_l[1], hand=arm_l[2], klenkes_w=klenkes_w))
    if "r" not in arm_vorne:
        s.append(_arm((206, 160), arm_r[0], arm_r[1], hand=arm_r[2], klenkes_w=klenkes_w))
    # Körper
    s.append(f'<g mask="url(#{mid})"><rect x="88" y="44" width="124" height="196" rx="20" fill="url(#teig_{id_suffix})" stroke="{BRAUN}" stroke-width="5"/>'
             f'<rect x="98" y="54" width="104" height="176" rx="13" fill="none" stroke="#C78A4E" stroke-width="2.5" stroke-dasharray="5 6" opacity=".8"/>')
    for x, y, r in KRISTALLE:
        s.append(f'<rect x="{x}" y="{y}" width="6" height="4" rx="1" fill="#F2DDB8" transform="rotate({r} {x + 3} {y + 2})"/>')
    for i, m in enumerate(MANDELN):
        if mandeln[i]:
            s.append(f'<path d="{m}" fill="#F4E3C3" stroke="#B98A55" stroke-width="2"/>')
        else:
            s.append(f'<path d="{m}" fill="#6E3E18" opacity=".7"/>')
    s.append('</g>')
    s.append(f'<path d="M184 44 A12 12 0 0 0 198 64 A16 16 0 0 0 212 78 A11 11 0 0 0 212 91" fill="none" stroke="{BRAUN}" stroke-width="4" stroke-linecap="round"/>')
    s.append('<g transform="rotate(42 204 72)"><rect x="178" y="62" width="54" height="20" rx="10" fill="#F6D2B0" stroke="#B9875E" stroke-width="2.5"/>'
             '<rect x="196" y="64" width="18" height="16" rx="3" fill="#FBE7D3"/><g fill="#D9A77F"><circle cx="186" cy="68" r="1.4"/><circle cx="186" cy="76" r="1.4"/><circle cx="224" cy="68" r="1.4"/><circle cx="224" cy="76" r="1.4"/></g></g>')
    # Gesicht
    s.append(_augen(augen, px, py, brauen_hoch, brauen_kipp))
    if baeckchen:
        s.append(f'<ellipse cx="110" cy="146" rx="10" ry="6" fill="#F07C7C" opacity="{.6 * baeckchen:.2f}"/><ellipse cx="190" cy="146" rx="10" ry="6" fill="#F07C7C" opacity="{.6 * baeckchen:.2f}"/>')
    s.append(_mund(mund))
    if thermometer:
        s.append(f'<g transform="rotate(-22 150 158)"><rect x="150" y="153" width="46" height="9" rx="4.5" fill="#fff" stroke="{DUNKEL}" stroke-width="3"/>'
                 f'<rect x="153" y="156" width="20" height="3" rx="1.5" fill="#E2462F"/><circle cx="150" cy="157.5" r="7" fill="#E2462F" stroke="{DUNKEL}" stroke-width="3"/></g>')
    if "l" in arm_vorne:
        s.append(_arm((94, 150), arm_l[0], arm_l[1], hand=arm_l[2], klenkes_w=klenkes_w))
    if "r" in arm_vorne:
        s.append(_arm((206, 160), arm_r[0], arm_r[1], hand=arm_r[2], klenkes_w=klenkes_w))
    s.append('</g>')
    return "".join(s)

def mandel(x, y, rot, skal=1.0):
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({skal})"><path d="M-6 8 c-6 -10 -2 -20 8 -20 c2 10 -2 18 -8 20z" fill="#F4E3C3" stroke="#B98A55" stroke-width="2"/></g>'

def kruemel(x, y, r, rot=0):
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})"><path d="M{-r} {-r * .6} L{r * .8} {-r} L{r} {r * .7} L{-r * .5} {r}Z" fill="#9A5B2A" stroke="{BRAUN}" stroke-width="1.5" stroke-linejoin="round"/></g>'
