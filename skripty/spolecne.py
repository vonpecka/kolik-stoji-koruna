"""Společné funkce: stažení zdrojů, manifest, čtení dat Eurostatu, scénáře.

Jen standardní knihovna Pythonu (3.9+).
"""
import csv
import datetime
import hashlib
import html
import json
import re
import urllib.request
from pathlib import Path

KOREN = Path(__file__).resolve().parent.parent
DATA = KOREN / "data"
VYSLEDKY = KOREN / "vysledky"
MANIFEST = KOREN / "zdroje" / "manifest.csv"
# rok vydání, licence (kód, viz zdroje/README.md), skupina (data nebo skupina rešerše 1–4), licence_pozn
SLOUPCE_MANIFESTU = ["id", "popis", "vydavatel", "url", "soubor", "sha256", "stazeno", "archiv", "rok", "licence", "skupina", "licence_pozn"]

# METODIKA.md § 2
SCENARE = {"A": 2004, "B": 2009, "C": 2012, "D": 2019}

# METODIKA.md § 6: srovnávací země a rok, od kterého používají euro
EURO_OD = {"SK": 2009, "SI": 2007, "EE": 2011, "LV": 2014, "LT": 2015, "HR": 2023}
SROVNANI = {
    "SK": ["SK"],
    "skupina": ["SK", "SI", "EE", "LV", "LT", "HR"],
    "skupina_bez_pobalti": ["SK", "SI", "HR"],
}

USER_AGENT = "kolik-stoji-koruna (https://github.com/vonpecka/kolik-stoji-koruna)"


def sha256(cesta):
    return hashlib.sha256(Path(cesta).read_bytes()).hexdigest()


def nacti_manifest():
    if not MANIFEST.exists():
        return {}
    with MANIFEST.open(encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def uloz_manifest(zaznamy):
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SLOUPCE_MANIFESTU)
        w.writeheader()
        for k in sorted(zaznamy):
            w.writerow(zaznamy[k])


def zdroj(id_, popis, vydavatel, url, soubor, stahnout, archiv=""):
    """Vrátí cestu k souboru zdroje.

    S stahnout=True soubor stáhne a zapíše do manifestu. Jinak ověří, že
    otisk souboru v data/ odpovídá manifestu, a při neshodě skončí chybou.
    """
    cesta = DATA / soubor
    manifest = nacti_manifest()
    if stahnout:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=120) as r:
            obsah = r.read()
        cesta.parent.mkdir(parents=True, exist_ok=True)
        cesta.write_bytes(obsah)
        stary = manifest.get(id_, {})
        manifest[id_] = {
            "id": id_, "popis": popis, "vydavatel": vydavatel, "url": url,
            "soubor": f"data/{soubor}", "sha256": sha256(cesta),
            "stazeno": datetime.date.today().isoformat(),
            "archiv": archiv or stary.get("archiv", ""),
            "rok": stary.get("rok", ""), "licence": stary.get("licence", ""),
            "skupina": stary.get("skupina", "data"), "licence_pozn": stary.get("licence_pozn", ""),
        }
        uloz_manifest(manifest)
        return cesta
    if id_ not in manifest:
        raise SystemExit(f"Zdroj {id_} chybí v manifestu, spusť se --stahnout.")
    if not cesta.exists():
        raise SystemExit(f"Chybí soubor {cesta}, spusť se --stahnout.")
    if sha256(cesta) != manifest[id_]["sha256"]:
        raise SystemExit(f"Otisk {cesta} neodpovídá manifestu.")
    return cesta


def eurostat_rada(cesta, geo, **filtry):
    """Z odpovědi Eurostat API (JSON-stat 2.0) vrátí {rok: hodnota} pro jednu zemi."""
    d = json.loads(Path(cesta).read_text(encoding="utf-8"))
    dims, velikosti = d["id"], d["size"]
    vyber = dict(filtry, geo=geo)
    vysledek = {}
    for rok, ti in d["dimension"]["time"]["category"]["index"].items():
        index = 0
        for dim, vel in zip(dims, velikosti):
            kategorie = d["dimension"][dim]["category"]["index"]
            if dim == "time":
                i = ti
            elif dim in vyber:
                i = kategorie[vyber[dim]]
            elif vel == 1:
                i = 0
            else:
                raise ValueError(f"Rozměr {dim} má {vel} hodnot, chybí filtr.")
            index = index * vel + i
        hodnota = d["value"].get(str(index))
        if hodnota is not None:
            vysledek[int(rok)] = float(hodnota)
    return vysledek


def html_tabulky(cesta):
    """Vrátí tabulky z HTML stránky jako seznam řádků se seznamem textů buněk."""
    s = Path(cesta).read_text(encoding="utf-8")
    tabulky = []
    for tb in re.findall(r"<table.*?</table>", s, flags=re.S):
        radky = []
        for tr in re.findall(r"<tr.*?</tr>", tb, flags=re.S):
            bunky = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, flags=re.S)
            radky.append([re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", b))).strip()
                          for b in bunky])
        tabulky.append(radky)
    return tabulky


def cislo(text):
    """'1 234,5' -> 1234.5; '-' a prázdná buňka -> 0.0."""
    t = text.replace("\xa0", "").replace(" ", "").replace(",", ".")
    return 0.0 if t in ("", "-") else float(t)


def dnesni_hodnota(naklady, sazby_pct, konec):
    """Převede {rok: částka} na hodnotu ke konci roku `konec`.

    Částka z roku t se úročí sazbami let t+1..konec (sazby v %), METODIKA.md § 7.
    Chybí-li sazba pro některý z let, vrací None.
    """
    soucet = 0.0
    for rok, castka in naklady.items():
        faktor = 1.0
        for s in range(rok + 1, konec + 1):
            if s not in sazby_pct:
                return None
            faktor *= 1 + sazby_pct[s] / 100
        soucet += castka * faktor
    return soucet


def zapis_csv(nazev, radky, sloupce):
    VYSLEDKY.mkdir(parents=True, exist_ok=True)
    with (VYSLEDKY / nazev).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sloupce)
        w.writeheader()
        w.writerows(radky)
