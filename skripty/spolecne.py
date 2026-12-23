"""Společné funkce: stažení zdrojů, manifest, čtení dat Eurostatu, scénáře.

Jen standardní knihovna Pythonu (3.9+).
"""
import csv
import datetime
import hashlib
import html
import json
import os
import re
import time
import urllib.error
import urllib.parse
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


# Zástupný text za API klíč v adresách, které jdou do manifestu a do repozitáře.
MISTO_KLICE = "<vlastní klíč>"


def zdroj(id_, popis, vydavatel, url, soubor, stahnout, archiv="", klic_env=None,
          zacatek=None):
    """Vrátí cestu k souboru zdroje.

    S stahnout=True soubor stáhne a zapíše do manifestu. Jinak ověří, že
    otisk souboru v data/ odpovídá manifestu, a při neshodě skončí chybou.

    Potřebuje-li zdroj API klíč, obsahuje `url` místo něj MISTO_KLICE
    a `klic_env` je jméno proměnné prostředí s klíčem. Klíč se doplní jen
    do adresy, ze které se stahuje; do manifestu jde adresa bez klíče.
    Je-li dán `zacatek` (bajty), obsah jím musí začínat, jinak se nic neuloží.
    """
    cesta = DATA / soubor
    manifest = nacti_manifest()
    if stahnout:
        obsah = stahni(url, klic_env)
        if zacatek is not None and not obsah.startswith(zacatek):
            raise SystemExit(f"Zdroj {id_}: odpověď nemá očekávaný formát, nic neukládám.")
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


def stahni(url, klic_env=None):
    """Stáhne adresu a vrátí obsah. Klíč z prostředí se v chybách nevypisuje."""
    klic = ""
    if klic_env:
        klic = os.environ.get(klic_env, "")
        if not klic:
            raise SystemExit(f"Chybí proměnná prostředí {klic_env} s API klíčem.")
        url = url.replace(MISTO_KLICE, urllib.parse.quote(klic, safe=""))
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    chyba = None
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        chyba = f"HTTP {e.code} {e.reason}: {e.url}"
    except (urllib.error.URLError, OSError) as e:
        chyba = f"{type(e).__name__}: {e}"
    # Mimo blok except, aby výjimka nenesla původní adresu s klíčem.
    if klic:
        chyba = chyba.replace(klic, "***").replace(urllib.parse.quote(klic, safe=""), "***")
    raise SystemExit(f"Stažení selhalo: {chyba}")


def vynos_a_inflace_cz(stahnout):
    """Výnos 10letých dluhopisů ČR a inflace HICP ČR v % za rok (METODIKA.md § 7)."""
    eurostat = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
    zeme = ["CZ"] + sorted(EURO_OD)
    cesta_vynosy = zdroj(
        "eurostat_irt_lt_mcby_a",
        "Dlouhodobé úrokové sazby pro hodnocení konvergence (10leté státní dluhopisy), roční průměr",
        "Eurostat",
        f"{eurostat}/irt_lt_mcby_a?format=JSON&lang=en&sinceTimePeriod=2003&"
        + "&".join(f"geo={z}" for z in zeme),
        "eurostat_irt_lt_mcby_a.json", stahnout)
    cesta_hicp = zdroj(
        "eurostat_prc_hicp_aind_cz",
        "HICP Česko, roční průměr indexu (2015 = 100)",
        "Eurostat",
        f"{eurostat}/prc_hicp_aind?format=JSON&lang=en&geo=CZ&coicop=CP00&unit=INX_A_AVG"
        "&sinceTimePeriod=2003",
        "eurostat_prc_hicp_aind_cz.json", stahnout)
    hicp = eurostat_rada(cesta_hicp, "CZ")
    inflace = {r: (hicp[r] / hicp[r - 1] - 1) * 100 for r in hicp if r - 1 in hicp}
    return cesta_vynosy, eurostat_rada(cesta_vynosy, "CZ"), inflace


# Eurozóna v platební bilanci: EA20 tam, kde ji Eurostat vykazuje (od 2013),
# před tím EA19 (bez Chorvatska; rozdíl je pod 1 % obratu, viz 2013).
PARTNER_EUROZONA = ("EA20", "EA19")


def obchod_s_eurozonou(stahnout):
    """Toky ČR s eurozónou z platební bilance a převodní řady (METODIKA.md § 3.1, § 3.2).

    Vrací slovník řad {rok: hodnota}: `vyvoz` a `dovoz` zboží a služeb
    a `cesty` (výdaje rezidentů ČR na cesty, debet položky Cestovní ruch)
    v mil. EUR, `partner` (který agregát eurozóny rok nese), `kurz` (průměrný
    kurz CZK/EUR) a `hdp` (HDP ČR v mil. Kč, běžné ceny).
    """
    eurostat = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
    cesta_pb = zdroj(
        "eurostat_bop_c6_a_cz_eurozona",
        "Platební bilance ČR podle partnera (BPM6), ročně: zboží a služby (GS) a cestovní ruch (SD), kredit a debet, partner EA19 a EA20",
        "Eurostat",
        f"{eurostat}/bop_c6_a?format=JSON&lang=en&geo=CZ&currency=MIO_EUR&sector10=S1&sectpart=S1"
        "&bop_item=GS&bop_item=SD&stk_flow=CRE&stk_flow=DEB&partner=EA19&partner=EA20&sinceTimePeriod=2004",
        "eurostat_bop_c6_a_cz_eurozona.json", stahnout, zacatek=b"{")
    cesta_kurz = zdroj(
        "eurostat_ert_bil_eur_a_czk",
        "Kurz CZK/EUR, roční průměr",
        "Eurostat",
        f"{eurostat}/ert_bil_eur_a?format=JSON&lang=en&currency=CZK&statinfo=AVG&sinceTimePeriod=2004",
        "eurostat_ert_bil_eur_a_czk.json", stahnout, zacatek=b"{")
    cesta_hdp = zdroj(
        "eurostat_nama_10_gdp_cz",
        "HDP ČR v běžných cenách, mil. Kč",
        "Eurostat",
        f"{eurostat}/nama_10_gdp?format=JSON&lang=en&geo=CZ&na_item=B1GQ&unit=CP_MNAC&sinceTimePeriod=2004",
        "eurostat_nama_10_gdp_cz.json", stahnout, zacatek=b"{")
    rady = {"vyvoz": {}, "dovoz": {}, "cesty": {}, "partner": {}}
    for partner in reversed(PARTNER_EUROZONA):  # EA19 napřed, EA20 ji přepíše
        vyvoz = eurostat_rada(cesta_pb, "CZ", bop_item="GS", stk_flow="CRE", partner=partner)
        dovoz = eurostat_rada(cesta_pb, "CZ", bop_item="GS", stk_flow="DEB", partner=partner)
        cesty = eurostat_rada(cesta_pb, "CZ", bop_item="SD", stk_flow="DEB", partner=partner)
        for rok in vyvoz.keys() & dovoz.keys():
            rady["vyvoz"][rok], rady["dovoz"][rok] = vyvoz[rok], dovoz[rok]
            rady["partner"][rok] = partner
            # cesty jen ze stejného agregátu jako obchod v tomtéž roce
            rady["cesty"].pop(rok, None)
            if rok in cesty:
                rady["cesty"][rok] = cesty[rok]
    rady["kurz"] = eurostat_rada(cesta_kurz, "CZ")  # řada kurzu rozměr geo nemá
    rady["hdp"] = eurostat_rada(cesta_hdp, "CZ")
    return rady


# --- ČNB ARAD -------------------------------------------------------------

ARAD_API = "https://www.cnb.cz/aradb/api/v1/data"
ARAD_KLIC_ENV = "CNB_ARAD_APIK"


def arad_zdroj(id_, popis, kody, soubor, stahnout):
    """Stáhne řady ARAD (měsíční data, CSV) přes API v1. Klíč z CNB_ARAD_APIK."""
    url = (f"{ARAD_API}?indicator_id_list={','.join(kody)}&delimiter=semicolon"
           f"&decimal_separator=point&period_sort=asc&api_key={MISTO_KLICE}")
    return zdroj(id_, popis, "Česká národní banka, ARAD", url, soubor, stahnout,
                 klic_env=ARAD_KLIC_ENV, zacatek=b"indicator_id;")


def arad_rady(cesta):
    """Z CSV ARAD vrátí {kód: {(rok, měsíc): hodnota}}."""
    rady = {}
    with Path(cesta).open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            obdobi = r["period"]
            if r["value"] in ("", None):
                continue
            rady.setdefault(r["indicator_id"], {})[(int(obdobi[:4]), int(obdobi[4:6]))] = float(r["value"])
    return rady


# --- ECB Data Portal --------------------------------------------------------

ECB_API = "https://data-api.ecb.europa.eu/service/data"
ECB_PAUZA_S = 3.5
_posledni_ecb = [0.0]


def ecb_zdroj(dataset, klic, stahnout):
    """Stáhne jednu sérii ECB s přesným klíčem (bez zástupných znaků) do data/ecb/.

    Mezi dotazy drží pauzu ECB_PAUZA_S. Když ECB odpoví blokací nebo jinou
    stránkou než CSV, skončí chybou a dál se neptá.
    """
    if any(z in klic for z in "+*") or ".." in klic:
        raise ValueError(f"Klíč {klic} není přesný.")
    if stahnout:
        cekat = _posledni_ecb[0] + ECB_PAUZA_S - time.monotonic()
        if cekat > 0:
            time.sleep(cekat)
        _posledni_ecb[0] = time.monotonic()
    cesta = zdroj(f"ecb_{dataset}_{klic}", f"ECB {dataset} {klic}", "Evropská centrální banka",
                  f"{ECB_API}/{dataset}/{klic}?format=csvdata",
                  f"ecb/{dataset}.{klic}.csv", stahnout, zacatek=b"KEY,")
    return cesta


def ecb_rada(cesta):
    """Z CSV ECB (format=csvdata) vrátí {(rok, měsíc): hodnota}."""
    rada = {}
    with Path(cesta).open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["OBS_VALUE"]:
                rada[(int(r["TIME_PERIOD"][:4]), int(r["TIME_PERIOD"][5:7]))] = float(r["OBS_VALUE"])
    return rada


# --- Rozdíl sazeb vážený objemem (kanály 3.3 a 5) ----------------------------

def sazba_srovnani(sazby, zeme, rok, mesic, jen_s_eurem):
    """Prostý průměr sazeb srovnávacích zemí v měsíci; (sazba, počet zemí)."""
    hodnoty = [sazby[z][(rok, mesic)] for z in zeme
               if (rok, mesic) in sazby.get(z, {}) and (not jen_s_eurem or rok >= EURO_OD[z])]
    return (sum(hodnoty) / len(hodnoty), len(hodnoty)) if hodnoty else (None, 0)


def rocni_rozdil(bunky, rok, zeme, jen_s_eurem, podil_roku):
    """Roční částka (r_CZ − r_srovnání) × objem za všechny buňky a měsíce roku.

    bunky: seznam slovníků s klíči "sazba_cz" a "objem_cz" ({(rok, měsíc): hodnota},
    sazby v %, objemy v Kč) a "srovnani" ({země: {(rok, měsíc): sazba v %}}).
    podil_roku: 1 pro objem nových obchodů za měsíc (každý měsíc se počítá celý),
    1/12 pro stav (měsíční stav nese úrok jen za jednu dvanáctinu roku).
    Vrací (částka v Kč, objem celkem, objem s porovnatelnou sazbou, nejmenší
    počet zemí ve srovnání). Buňka a měsíc bez sazby srovnání se vynechá.
    """
    castka = objem = pokryto = 0.0
    nejmene = None
    for b in bunky:
        for m in range(1, 13):
            v = b["objem_cz"].get((rok, m))
            r_cz = b["sazba_cz"].get((rok, m))
            if v is None:
                continue
            v *= podil_roku
            objem += v
            r_s, pocet = sazba_srovnani(b["srovnani"], zeme, rok, m, jen_s_eurem)
            if r_s is None or r_cz is None:
                continue
            nejmene = pocet if nejmene is None else min(nejmene, pocet)
            castka += (r_cz - r_s) / 100 * v
            pokryto += v
    return castka, objem, pokryto, nejmene or 0


# Rok vstupuje do součtu scénáře, jen když sazbu srovnání má aspoň tento
# podíl objemu v buňkách výpočtu (kanály 3.3 a 5). Jinak by se za rok
# sčítala jen část expozice a výsledek by vypadal úplný.
MIN_POKRYTI = 0.95


def rok_pokryty(objem, pokryto):
    return objem > 0 and pokryto >= MIN_POKRYTI * objem


def posledni_uplny_rok(rady):
    """Poslední rok, kdy mají všechny řady všech 12 měsíců."""
    roky = None
    for rada in rady:
        uplne = {r for r, _ in rada if all((r, m) in rada for m in range(1, 13))}
        roky = uplne if roky is None else roky & uplne
    return max(roky)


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
