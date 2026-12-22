"""Einmalig: gewinnt aus der veröffentlichten Seite (Repo-Arbeitskopie) die Quelle zurück.

Ergebnis in quelle/:
  vorlagen/layout_de.html, layout_en.html   Seitenrahmen mit Platzhaltern
  seiten/<de|en>/<pfad>/index.html          Seiteninhalt (<main>) mit Platzhaltern, Links absolut
  daten/baum_<lang>.json                    Menübaum (Navigationsnamen, Reihenfolge)
  daten/feed_<lang>.json                    Feed-Karten in Reihenfolge
  static/                                   Bilder, CSS, JS (ohne Suchindex)
"""
import json, re, shutil, sys
from pathlib import Path

SITE = Path(sys.argv[1])
OUT = Path(sys.argv[2])

def seitenpfad(f):
    rel = f.relative_to(SITE).as_posix()
    if rel == "404.html":
        return "/404/"
    d = rel[: -len("index.html")]
    return "/" + d

def tiefe(pfad):
    return 0 if pfad in ("/", "/404/") else pfad.strip("/").count("/") + 1

def absolut(htmltext, root):
    """relative Links zurück in absolute /pfad/ wandeln"""
    def rep(m):
        attr, url = m.group(1), m.group(2)
        if not url.startswith(root) or url.startswith(("http", "mailto", "tel", "#", "//")):
            return m.group(0)
        rest = url[len(root):]
        pfad, sep, anker = rest.partition("#")
        pfad, qsep, query = pfad.partition("?")
        if pfad == "index.html":
            pfad = ""
        elif pfad.endswith("/index.html"):
            pfad = pfad[: -len("index.html")]
        if query.startswith("v="):
            query = "v=__V__"
        neu = "/" + pfad + (("?" + query) if qsep else "") + (("#" + anker) if sep else "")
        return f'{attr}="{neu}"'
    return re.sub(r'(href|src)="([^"]*)"', rep, htmltext)

KARTE = r'<a class="post [^"]*"[^>]*>.*?</a>'

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "vorlagen").mkdir(parents=True)
    (OUT / "daten").mkdir()
    baum = {"de": {}, "en": {}}         # pfad -> nav
    kinder = {"de": {}, "en": {}}       # parent -> [pfade]
    meta_all = {}
    feeds = {}
    vorlage_done = set()
    files = sorted(p for p in SITE.rglob("*.html") if ".git" not in p.parts)
    for f in files:
        t = f.read_text(encoding="utf-8")
        pfad = seitenpfad(f)
        lang = re.search(r'<html lang="(\w+)">', t).group(1)
        root = re.search(r'data-root="([^"]*)"', t).group(1)
        assert root == ("../" * tiefe(pfad) if tiefe(pfad) else "./"), (f, root)
        a = t.index('<main id="inhalt">') + len('<main id="inhalt">')
        b = t.index("</main>")
        rahmen = absolut(t[:a], root) + "{{main}}" + absolut(t[b:], root)
        inhalt = absolut(t[a:b], root)
        titel = re.search(r"<title>(.*?)</title>", t).group(1)
        desc = re.search(r'<meta name="description" content="([^"]*)">', t).group(1)
        akt = re.search(r'<a href="/(?:en/)?(\w+)/" class="(?:kontakt )?aktiv" aria-current="true">', rahmen)
        # Vorlage je Sprache aus einer Seite mit aktivem Menüpunkt bilden
        if lang not in vorlage_done and akt:
            v = rahmen.replace(f'<title>{titel}</title>', "<title>{{title}}</title>")
            v = v.replace(f'<meta name="description" content="{desc}">', '<meta name="description" content="{{desc}}">')
            v = re.sub(r'<a class="sprache" href="[^"]*"', '<a class="sprache" href="{{sprache}}"', v)
            v = re.sub(r' class="(kontakt )?aktiv" aria-current="true"', r' class="\1"', v)
            v = re.sub(r'data-root="[^"]*"', 'data-root="__ROOT__"', v)
            v = re.sub(r'\?v=[0-9a-f]+"', '?v=__V__"', v)
            (OUT / "vorlagen" / f"layout_{lang}.html").write_text(v, encoding="utf-8")
            vorlage_done.add(lang)
        # Brotkrumen
        brot = re.search(r'<nav class="brot"[^>]*>.*?</nav>', inhalt, flags=re.S)
        if brot:
            for href, label in re.findall(r'<a href="([^"]*)">(.*?)</a>', brot.group(0)):
                baum[lang].setdefault(href, label)
            cur = re.search(r'<span aria-current="page">(.*?)</span>', brot.group(0)).group(1)
            baum[lang][pfad] = cur
            inhalt = inhalt.replace(brot.group(0), "{{brot}}", 1)
        # Seitennavigation
        sn = re.search(r'<nav class="subnav".*?</nav>', inhalt, flags=re.S)
        if sn:
            s = sn.group(0)
            top = re.search(r'<p class="kt"><a href="([^"]*)">(.*?)</a></p>', s)
            baum[lang].setdefault(top.group(1), top.group(2))
            # Listen rekursiv lesen
            def lies(ul_html, parent):
                # oberste Ebene der <li> in ul_html finden
                tiefe_ = 0; i = 0; items = []; start = None
                for m in re.finditer(r"<li[^>]*>|</li>", ul_html):
                    if m.group(0).startswith("<li"):
                        if tiefe_ == 0: start = m.start()
                        tiefe_ += 1
                    else:
                        tiefe_ -= 1
                        if tiefe_ == 0: items.append(ul_html[start:m.end()])
                order = []
                for it in items:
                    mm = re.match(r'<li class="[^"]*"><a href="([^"]*)"(?: aria-current="page")?>(.*?)</a>', it)
                    order.append(mm.group(1)); baum[lang][mm.group(1)] = mm.group(2)
                    inner = it[mm.end():]
                    if inner.startswith("<ul>"):
                        lies(inner[4: inner.rindex("</ul>")], mm.group(1))
                alt = kinder[lang].get(parent)
                if alt and alt != order:
                    print("WARN Reihenfolge abweichend", lang, parent, alt, order)
                kinder[lang][parent] = order
            ul = s[s.index("<ul>") + 4: s.rindex("</ul>")]
            lies(ul, top.group(1))
            inhalt = inhalt.replace(s, "{{subnav}}", 1)
        # Feed-Bereiche
        if 'id="feed"' in inhalt:
            m = re.search(r'<div class="filter".*?</div><div class="feed" id="feed">((?:' + KARTE + r')*)</div>', inhalt, flags=re.S)
            karten = re.findall(KARTE, m.group(1), flags=re.S)
            if pfad.endswith("/beitraege/"):
                feeds[lang] = karten
                filt = re.search(r'<div class="filter".*?</div>', m.group(0), flags=re.S).group(0)
                (OUT / "daten" / f"filter_{lang}.html").write_text(filt, encoding="utf-8")
            inhalt = inhalt.replace(m.group(0), "{{feed}}", 1)
        m = re.search(r'(<h2>(?:Weitere Beiträge|More posts)</h2>)<div class="raster">((?:' + KARTE + r')+)</div>', inhalt, flags=re.S)
        if m:
            inhalt = inhalt.replace(m.group(0), m.group(1) + "{{weitere}}", 1)
        m = re.search(r'(Neu im Feed|New in the feed)</h2></div><a [^>]*>[^<]*</a></div><div class="raster">((?:' + KARTE + r')+)</div>', inhalt, flags=re.S)
        if m:
            inhalt = inhalt.replace('<div class="raster">' + m.group(2) + "</div>", "{{feed3}}", 1)
        meta = {"lang": lang, "title": titel, "desc": desc, "akt": akt.group(1) if akt else ""}
        meta_all[(lang, pfad)] = meta
        ziel = OUT / "seiten" / lang / (pfad.strip("/").removeprefix("en").strip("/") or "_start")
        if pfad == "/404/":
            ziel = OUT / "seiten" / "de" / "_404"
        ziel.mkdir(parents=True, exist_ok=True)
        kopf = "<!--meta " + json.dumps({"pfad": pfad, **meta}, ensure_ascii=False) + " -->\n"
        (ziel / "index.html").write_text(kopf + inhalt, encoding="utf-8")
    for lang in ("de", "en"):
        (OUT / "daten" / f"baum_{lang}.json").write_text(json.dumps({"nav": baum[lang], "kinder": kinder[lang]}, ensure_ascii=False, indent=1), encoding="utf-8")
        eintraege = []
        for k in feeds[lang]:
            href = re.search(r'href="([^"]*)"', k).group(1)
            d = re.search(r'<span>(\d+)\.(\d+)\.(\d+)', k)
            datum = f"{d.group(3)}-{int(d.group(2)):02d}-{int(d.group(1)):02d}" if d else ""
            kurz = not re.search(r'class="post [^"]*\b(zitat|farbe|hinweis)\b', k)
            eintraege.append({"href": href, "datum": datum, "kurz": kurz, "karte": k})
        (OUT / "daten" / f"feed_{lang}.json").write_text(json.dumps(eintraege, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.copytree(SITE / "static", OUT / "static", ignore=shutil.ignore_patterns("suchindex*.js"))
    for extra in ("robots.txt", ".nojekyll"):
        shutil.copy(SITE / extra, OUT / "static_root_" + extra if False else OUT / extra)
    print("Seiten:", len(meta_all), "Vorlagen:", sorted(vorlage_done), "Feed-Karten:", {k: len(v) for k, v in feeds.items()})

main()
