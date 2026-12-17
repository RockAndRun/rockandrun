"""Añade al mapa los vídeos nuevos del canal y geolocaliza los pueblos sin coordenadas.

Uso: python scripts/update.py   (lo ejecuta GitHub Actions cada día)
Solo librería estándar.
"""
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

CHANNEL_ID = "UCVpWOKv2MLz8Y9VC2Hh_4mA"
FEED = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
NOMINATIM = "https://nominatim.openstreetmap.org/search"
UA = {"User-Agent": "rockandrun-map/1.0 (static site updater)"}
DATA = Path(__file__).resolve().parent.parent / "data"
RACES, PLACES = DATA / "races.json", DATA / "places.json"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "media": "http://search.yahoo.com/mrss/"}
# Frases tras las que suele ir el pueblo en las descripciones.
PLACE_RE = re.compile(
    r"(?:localidad de|celebrad[oa] en|disputad[oa] en|pueblo de|saliendo desde|organizad[oa] en)\s+"
    r"((?:[A-ZÁÉÍÓÚÑ][\wáéíóúñ-]+)(?:\s+(?:de|del|la|las|los|el|[A-ZÁÉÍÓÚÑ][\wáéíóúñ-]+)\b)*)")


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def guess_place(text, known):
    """Pueblo ya conocido mencionado en el texto (el más largo), o el que sigue a una frase típica."""
    t = norm(text)
    hits = [p for p in known if re.search(rf"\b{re.escape(norm(p))}\b", t)]
    if hits:
        return max(hits, key=len)
    m = PLACE_RE.search(text)
    if not m:
        return None
    return re.sub(r"\s+(?:de|del|la|las|los|el)$", "", m.group(1))


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def geocode(place):
    q = urllib.parse.urlencode({"q": place, "countrycodes": "es", "format": "json", "limit": 1})
    res = json.loads(fetch(f"{NOMINATIM}?{q}"))
    time.sleep(1.1)  # política de uso de Nominatim: máx. 1 petición/segundo
    return [round(float(res[0]["lat"]), 5), round(float(res[0]["lon"]), 5)] if res else None


def new_videos(races, known):
    seen = {r["id"] for r in races}
    root = ET.fromstring(fetch(FEED))
    added = []
    for e in root.findall("a:entry", NS):
        vid = e.find("yt:videoId", NS).text
        link = e.find("a:link", NS).get("href", "")
        if vid in seen or "/shorts/" in link:
            continue
        title = e.find("a:title", NS).text.strip()
        desc = e.findtext("media:group/media:description", "", NS)
        added.append({"id": vid, "title": title, "date": e.find("a:published", NS).text[:10],
                      "place": guess_place(f"{title}\n{desc}", known)})
    return added


def main():
    races = json.loads(RACES.read_text(encoding="utf-8"))
    places = json.loads(PLACES.read_text(encoding="utf-8")) if PLACES.exists() else {}
    added = new_videos(races, set(places) | {r["place"] for r in races if r.get("place")})
    races = sorted(races + added, key=lambda r: r["date"], reverse=True)

    for p in sorted({r["place"] for r in races if r.get("place")} - set(places)):
        coords = geocode(p)
        if coords:
            places[p] = coords
        else:
            print(f"AVISO: no encuentro '{p}' en el mapa; corrige el campo place en data/races.json", file=sys.stderr)

    RACES.write_text(json.dumps(races, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PLACES.write_text(json.dumps(dict(sorted(places.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for r in added:
        print(f"Nuevo: {r['title']} -> {r['place'] or 'SIN UBICAR'}")


if __name__ == "__main__":
    main()
