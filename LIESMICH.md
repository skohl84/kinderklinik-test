# Testauftritt Kinderklinik – Quelle

Aus diesem Ordner wird die Testseite https://skohl84.github.io/kinderklinik-test/ gebaut (Deutsch und Englisch).

## Ablage (damit nichts verloren geht)
1. **Hauptablage:** OneDrive, Ordner `Dokumente\Homepage\Testauftritt_Quelle` (dieser Ordner).
2. **Zweite Sicherung:** GitHub, Repository `skohl84/kinderklinik-test`, Zweig `quelle` (wird nicht als Webseite veröffentlicht).
3. Die veröffentlichte Seite liegt im Zweig `main` desselben Repositorys.

Arbeitsweise bei jeder Änderung: Quelle aus OneDrive holen (sonst aus dem Zweig `quelle`) → ändern → bauen und prüfen → Quelle nach OneDrive und in den Zweig `quelle` → erst dann die fertige Seite nach `main`.

## Aufbau
- `seiten/de/…`, `seiten/en/…`: je Seite eine `index.html` mit dem Inhalt (Teil innerhalb von `<main>`). Erste Zeile `<!--meta {…} -->` mit Pfad, Seitentitel, Beschreibung und aktivem Menüpunkt. Links absolut schreiben (`/schwerpunkte/rheumatologie/`, `/static/…`). Platzhalter `{{brot}}`, `{{subnav}}`, `{{feed}}`, `{{feed3}}`, `{{weitere}}` füllt der Generator.
- `daten/baum_de.json`, `daten/baum_en.json`: Navigationsnamen und Reihenfolge der Unterseiten.
- `daten/feed_de.json`, `daten/feed_en.json`: Karten des Feeds, neueste zuerst.
- `vorlagen/`: Seitenrahmen (Kopf, Menü, Notfallhinweis, Fuß, Besucherzähler GoatCounter `stkohl`).
- `static/`: CSS, JavaScript, Bilder, Teamfotos, Printi.
- `offline/logo_uka.svg`: echtes UKA-Logo, nur für die Offline-Fassung.
- `werkzeuge/`: Printi-Figur (`printi.py`) und GIF-Skripte, Teamzeichnung, Rekonstruktionsskript vom 22.12.2026.

## Bauen
```
python3 build.py dist                                   # Testseite
LOGO=offline/logo_uka.svg python3 build.py dist_offline # Offline-Fassung mit Logo
```
Der Generator meldet kaputte interne Links. `dist` wird bei jedem Lauf neu angelegt.

## Hinweis
Die Quelle wurde am 22.12.2026 aus der veröffentlichten Seite zurückgewonnen; der Neubau ist mit der Online-Fassung zeichengleich (alle 216 Seiten). Karten- und Teamlisten stehen als HTML direkt in den Seiten: wenn sich der Titel einer Seite ändert, die Karten auf übergeordneten Seiten mit anpassen.
