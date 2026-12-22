#!/usr/bin/env python3
"""Baut den Testauftritt der Kinderklinik aus der Quelle.

Aufbau der Quelle
  seiten/<de|en>/<pfad>/index.html   Inhalt einer Seite (Teil innerhalb von <main>).
                                     Erste Zeile: <!--meta {...} --> mit pfad, title, desc, akt.
                                     Links absolut schreiben: /schwerpunkte/rheumatologie/, /static/...
                                     Platzhalter: {{brot}} Brotkrumen, {{subnav}} Seitennavigation,
                                     {{feed}} ganzer Feed mit Filter, {{feed3}} drei neueste Beiträge,
                                     {{weitere}} drei weitere Beiträge (auf Beitragsseiten)
  daten/baum_<lang>.json             Navigationsnamen ("nav": pfad -> Name) und Reihenfolge ("kinder")
  daten/feed_<lang>.json             Feed-Karten, neueste zuerst
  daten/filter_<lang>.html           Filterleiste des Feeds
  daten/weiterleitungen.json         alte Adresse -> neue Adresse (Umleitungsseiten)
  vorlagen/layout_<lang>.html        Seitenrahmen (Kopf, Menü, Fuß)
  static/                            CSS, JS, Bilder

Aufruf:  python3 build.py [Zielordner]   (Standard: dist)
Offline-Fassung mit echtem Logo:  LOGO=offline/logo_uka.svg python3 build.py dist_offline
         (das Logo nur offline verwenden, nicht in der öffentlichen Testseite)
Neue Seite: Datei anlegen, Pfad in daten/baum_<lang>.json unter "nav" und in "kinder" beim Elternpfad eintragen.
Neuer Beitrag: Seite unter seiten/<lang>/alltag/beitraege/<name>/ anlegen und Karte oben in daten/feed_<lang>.json einfügen.
"""
import hashlib, html, json, os, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).parent
ZIEL = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist"
SPRACHEN = {"de": "", "en": "/en"}
TEXT = {
    "de": {"start": "Start", "brot": "Brotkrumen", "subnav": "In diesem Bereich"},
    "en": {"start": "Home", "brot": "Breadcrumb", "subnav": "In this section"},
}

def lade():
    seiten = {}
    for lang in SPRACHEN:
        for f in sorted((ROOT / "seiten" / lang).rglob("index.html")):
            t = f.read_text(encoding="utf-8")
            kopf, _, inhalt = t.partition("\n")
            m = re.fullmatch(r"<!--meta (\{.*\}) -->", kopf.strip())
            if not m:
                sys.exit(f"Kopfzeile fehlt: {f}")
            meta = json.loads(m.group(1))
            meta["inhalt"] = inhalt
            meta["datei"] = f
            seiten[meta["pfad"]] = meta
    baum = {l: json.loads((ROOT / "daten" / f"baum_{l}.json").read_text(encoding="utf-8")) for l in SPRACHEN}
    feed = {l: json.loads((ROOT / "daten" / f"feed_{l}.json").read_text(encoding="utf-8")) for l in SPRACHEN}
    return seiten, baum, feed

def tiefe(pfad):
    return 0 if pfad in ("/", "/404/") else pfad.strip("/").count("/") + 1

def eltern(pfad):
    if pfad == "/":
        return None
    return pfad.rstrip("/").rsplit("/", 1)[0] + "/"

def brotkrumen(s, baum):
    lang = s["lang"]; nav = baum[lang]["nav"]; wurzel = SPRACHEN[lang] + "/"
    kette = []
    p = eltern(s["pfad"])
    while p is not None and len(p) >= len(wurzel):
        if p in nav or p == wurzel:
            kette.insert(0, p)
        if p == wurzel:
            break
        p = eltern(p)
    teile = [f'<a href="{p}">{TEXT[lang]["start"] if p == wurzel else nav[p]}</a>' for p in kette]
    teile.append(f'<span aria-current="page">{nav[s["pfad"]]}</span>')
    return f'<nav class="brot" aria-label="{TEXT[lang]["brot"]}">' + ' <span aria-hidden="true">›</span> '.join(teile) + "</nav>"

def seitennavigation(s, baum):
    lang = s["lang"]; nav = baum[lang]["nav"]; kinder = baum[lang]["kinder"]
    rest = s["pfad"][len(SPRACHEN[lang]):]
    top = SPRACHEN[lang] + "/" + rest.strip("/").split("/")[0] + "/"
    def item(p):
        akt = ' aria-current="page"' if p == s["pfad"] else ""
        cls = "offen" if s["pfad"].startswith(p) else ""
        out = f'<li class="{cls}"><a href="{p}"{akt}>{nav[p]}</a>'
        if s["pfad"].startswith(p) and kinder.get(p):
            out += "<ul>" + "".join(item(c) for c in kinder[p]) + "</ul>"
        return out + "</li>"
    return (f'<nav class="subnav" aria-label="{TEXT[lang]["subnav"]}"><p class="kt"><a href="{top}">{nav[top]}</a></p>'
            "<ul>" + "".join(item(c) for c in kinder[top]) + "</ul></nav>")

def kurz(karte):
    return re.sub(r'class="post ([^"]*?) hoch"', r'class="post \1"', karte, count=1)

def feed_teile(s, feed):
    lang = s["lang"]
    filt = (ROOT / "daten" / f"filter_{lang}.html").read_text(encoding="utf-8")
    alle = feed[lang]
    kurzliste = [e for e in alle if e["kurz"]]
    weitere = [e for e in kurzliste if e["href"] != s["pfad"]][:3]
    return {
        "{{feed}}": filt + '<div class="feed" id="feed">' + "".join(e["karte"] for e in alle) + "</div>",
        "{{feed3}}": '<div class="raster">' + "".join(kurz(e["karte"]) for e in kurzliste[:3]) + "</div>",
        "{{weitere}}": '<div class="raster">' + "".join(kurz(e["karte"]) for e in weitere) + "</div>",
    }

def sprachknopf(s, seiten):
    lang = s["lang"]
    if lang == "de":
        ziel = "/en" + s["pfad"]
        return ziel if ziel in seiten else "/en/"
    ziel = s["pfad"][3:]
    return ziel if ziel in seiten else "/"

def rahmen(s, seiten, inhalt):
    v = (ROOT / "vorlagen" / f"layout_{s['lang']}.html").read_text(encoding="utf-8")
    if s.get("akt"):
        href = f'href="{SPRACHEN[s["lang"]]}/{s["akt"]}/" class="'
        if s["akt"] == "kontakt":
            v = v.replace(href + 'kontakt "', href + 'kontakt aktiv" aria-current="true"', 1)
        else:
            v = v.replace(href + '"', href + 'aktiv" aria-current="true"', 1)
    if os.environ.get("LOGO"):
        v = re.sub(r'<span class="logo-platz">[^<]*</span>', '<img class="logo-bild" src="/static/logo_uka.svg" alt="Uniklinik RWTH Aachen">', v)
    return (v.replace("{{title}}", s["title"]).replace("{{desc}}", s["desc"])
             .replace("{{sprache}}", sprachknopf(s, seiten)).replace("{{main}}", inhalt))

HREF = re.compile(r'(href|src)="(/[^"]*)"')

def relativ(text, pfad):
    d = tiefe(pfad)
    root = "../" * d if d else "./"
    def rep(m):
        attr, url = m.group(1), m.group(2)
        if url.startswith("//"):
            return m.group(0)
        p, sep, anker = url.partition("#")
        p, qs, q = p.partition("?")
        p = p.lstrip("/")
        if p == "" or p.endswith("/"):
            p += "index.html"
        return f'{attr}="{root}{p}{("?" + q) if qs else ""}{("#" + anker) if sep else ""}"'
    return HREF.sub(rep, text).replace('data-root="__ROOT__"', f'data-root="{root}"')

def nur_text(h):
    t = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()

def bauen():
    seiten, baum, feed = lade()
    if ZIEL.exists():
        shutil.rmtree(ZIEL)
    shutil.copytree(ROOT / "static", ZIEL / "static")
    if os.environ.get("LOGO"):
        shutil.copy(ROOT / os.environ["LOGO"], ZIEL / "static" / "logo_uka.svg")
    for extra in ("robots.txt", ".nojekyll"):
        if (ROOT / extra).exists():
            shutil.copy(ROOT / extra, ZIEL / extra)
    h = hashlib.md5()
    for f in ("static/site.css", "static/site.js"):
        h.update((ROOT / f).read_bytes())
    for s in seiten.values():
        h.update(s["inhalt"].encode())
    version = h.hexdigest()[:8]
    index = {l: [] for l in SPRACHEN}
    links = []
    for s in seiten.values():
        inhalt = s["inhalt"]
        if "{{brot}}" in inhalt:
            inhalt = inhalt.replace("{{brot}}", brotkrumen(s, baum))
        if "{{subnav}}" in inhalt:
            inhalt = inhalt.replace("{{subnav}}", seitennavigation(s, baum))
        for k, w in feed_teile(s, feed).items():
            inhalt = inhalt.replace(k, w)
        voll = rahmen(s, seiten, inhalt).replace("__V__", version)
        links += [(s["pfad"], m.group(2)) for m in HREF.finditer(voll)]
        if s["pfad"] != "/404/":
            nav = baum[s["lang"]]["nav"]
            wurzel = SPRACHEN[s["lang"]] + "/"
            rest = s["pfad"][len(SPRACHEN[s["lang"]]):].strip("/").split("/")
            bereich = SPRACHEN[s["lang"]] + "/" + rest[0] + "/" if rest[0] else ""
            index[s["lang"]].append({
                "t": html.unescape(nav.get(s["pfad"], TEXT[s["lang"]]["start"])),
                "u": s["pfad"].lstrip("/"),
                "b": nav.get(bereich, "") if bereich and bereich != s["pfad"] else "",
                "x": nur_text(inhalt)[:4000]})
        ziel = ZIEL / "404.html" if s["pfad"] == "/404/" else ZIEL / s["pfad"].lstrip("/") / "index.html"
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(relativ(voll, s["pfad"]), encoding="utf-8")
    wl = ROOT / "daten" / "weiterleitungen.json"
    for alt, neu in (json.loads(wl.read_text(encoding="utf-8")).items() if wl.exists() else []):
        if alt in seiten:
            sys.exit(f"Weiterleitung überschreibt Seite: {alt}")
        z = ZIEL / alt.lstrip("/") / "index.html"
        z.parent.mkdir(parents=True, exist_ok=True)
        seite = (f'<!doctype html>\n<html lang="de"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow">'
                 f'<meta http-equiv="refresh" content="0; url={neu}"><title>Weitergeleitet</title></head>'
                 f'<body><p>Diese Seite ist umgezogen: <a href="{neu}">{neu}</a></p></body></html>')
        z.write_text(relativ(seite.replace('url=' + neu, 'url=__NEU__'), alt).replace("__NEU__", relativ(f'href="{neu}"', alt)[6:-1]), encoding="utf-8")
        links.append((alt, neu))
    for l, name in (("de", "suchindex.js"), ("en", "suchindex_en.js")):
        (ZIEL / "static" / name).write_text("window.SUCHINDEX=" + json.dumps(index[l], ensure_ascii=False) + ";", encoding="utf-8")
    kaputt = []
    for src, url in links:
        if url.startswith("//"):
            continue
        p = url.split("#")[0].split("?")[0].lstrip("/")
        z = ZIEL / (p + "index.html" if p == "" or p.endswith("/") else p)
        if not z.exists():
            kaputt.append((src, url))
    print(f"{len(seiten)} Seiten, {len(links)} interne Links, {len(kaputt)} kaputt")
    for k in sorted(set(kaputt)):
        print("  KAPUTT", k)
    return kaputt

if __name__ == "__main__":
    sys.exit(1 if bauen() else 0)
