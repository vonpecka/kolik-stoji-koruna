"""Kanál 3.5: úroky ze státního dluhu (METODIKA.md § 3.5).

Náklad v roce t = (výnos 10letých dluhopisů ČR − výnos srovnávacích zemí)
× hrubá emise státních dluhopisů ČR v roce t. Kladné číslo je náklad koruny,
záporné výhoda koruny.

Výnosy: Eurostat irt_lt_mcby_a (dlouhodobé úrokové sazby pro hodnocení
konvergence, roční průměr). Emise: Ministerstvo financí ČR, tabulky
výpůjční potřeby (2004–2012) a potřeby a zdrojů financování (od 2008).

Srovnání v letech, kdy srovnávací země euro ještě neměla, počítáme ve dvou
variantách (sloupec jen_s_eurem): se všemi roky, nebo jen s roky, kdy země
euro používala.
"""
import sys

import spolecne as s

EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
ZEME = ["CZ"] + sorted(s.EURO_OD)
MF_URL = ("https://mf.gov.cz/cs/rozpoctova-politika/rizeni-statniho-dluhu/"
          "statistiky/vypujcni-pozadavky-a-kryti")


def stahni_zdroje(stahnout):
    vynosy = s.zdroj(
        "eurostat_irt_lt_mcby_a",
        "Dlouhodobé úrokové sazby pro hodnocení konvergence (10leté státní dluhopisy), roční průměr",
        "Eurostat",
        f"{EUROSTAT}/irt_lt_mcby_a?format=JSON&lang=en&sinceTimePeriod=2003&"
        + "&".join(f"geo={z}" for z in ZEME),
        "eurostat_irt_lt_mcby_a.json", stahnout)
    hicp = s.zdroj(
        "eurostat_prc_hicp_aind_cz",
        "HICP Česko, roční průměr indexu (2015 = 100)",
        "Eurostat",
        f"{EUROSTAT}/prc_hicp_aind?format=JSON&lang=en&geo=CZ&coicop=CP00&unit=INX_A_AVG"
        "&sinceTimePeriod=2003",
        "eurostat_prc_hicp_aind_cz.json", stahnout)
    mf = s.zdroj(
        "mf_vypujcni_pozadavky",
        "Výpůjční požadavky a krytí; Potřeba a zdroje financování (mld. Kč)",
        "Ministerstvo financí ČR",
        MF_URL, "mf_vypujcni_pozadavky.html", stahnout)
    return vynosy, hicp, mf


def emise_statnich_dluhopisu(cesta_mf):
    """{rok: hrubá emise státních dluhopisů v mld. Kč}, domácí i zahraniční trh.

    Do roku 2007 řádek „hrubá emise státních dluhopisů“ z tabulky výpůjční
    potřeby, od roku 2008 součet „Hrubá emise SDD na domácím trhu“
    a „na zahraničních trzích“ z tabulky potřeby a zdrojů financování.
    Spořicí dluhopisy a nástroje peněžního trhu nejsou zahrnuté.
    """
    stara, nova = {}, {}
    for tab in s.html_tabulky(cesta_mf):
        hlavicka = next((r for r in tab if any(b.isdigit() and len(b) == 4 for b in r)), None)
        if not hlavicka:
            continue
        roky = {i: int(b) for i, b in enumerate(hlavicka) if b.isdigit() and len(b) == 4}
        for r in tab:
            popis = " ".join(r[:2]).lower()
            if "hrubá emise státních dluhopisů" in popis:
                cil, pricist = stara, False
            elif popis.startswith("hrubá emise sdd"):
                cil, pricist = nova, True
            else:
                continue
            for i, rok in roky.items():
                hodnota = s.cislo(r[i])
                cil[rok] = cil.get(rok, 0.0) + hodnota if pricist else hodnota
    if not nova or not stara:
        raise SystemExit("V tabulkách MF chybí řádky s hrubou emisí, změnil se formát stránky?")
    # Kontrola návaznosti: roky, které jsou v obou tabulkách, se musí shodovat.
    for rok in sorted(set(stara) & set(nova)):
        if abs(stara[rok] - nova[rok]) > 0.05:
            raise SystemExit(f"Emise {rok}: stará tabulka {stara[rok]}, nová {nova[rok]}.")
    return {**{r: v for r, v in stara.items() if r < min(nova)}, **nova}


def vynos_srovnani(vynosy, zeme, rok, jen_s_eurem):
    hodnoty = [vynosy[z][rok] for z in zeme
               if rok in vynosy[z] and (not jen_s_eurem or rok >= s.EURO_OD[z])]
    return (sum(hodnoty) / len(hodnoty), len(hodnoty)) if hodnoty else (None, 0)


def main():
    stahnout = "--stahnout" in sys.argv
    cesta_vynosy, cesta_hicp, cesta_mf = stahni_zdroje(stahnout)
    vynosy = {z: s.eurostat_rada(cesta_vynosy, z) for z in ZEME}
    hicp = s.eurostat_rada(cesta_hicp, "CZ")
    inflace = {r: (hicp[r] / hicp[r - 1] - 1) * 100 for r in hicp if r - 1 in hicp}
    emise = emise_statnich_dluhopisu(cesta_mf)

    konec = max(r for r in emise if r in vynosy["CZ"])
    po_letech, scenare = [], []
    for nazev, zeme in s.SROVNANI.items():
        for jen_s_eurem in (False, True):
            naklady = {}
            for rok in range(min(s.SCENARE.values()), konec + 1):
                y_srov, pocet = vynos_srovnani(vynosy, zeme, rok, jen_s_eurem)
                y_cz = vynosy["CZ"].get(rok)
                naklad = None
                if y_srov is not None and y_cz is not None and rok in emise:
                    naklad = (y_cz - y_srov) / 100 * emise[rok]
                    naklady[rok] = naklad
                po_letech.append({
                    "rok": rok, "srovnani": nazev, "jen_s_eurem": int(jen_s_eurem),
                    "zemi_ve_srovnani": pocet,
                    "vynos_cz_pct": y_cz, "vynos_srovnani_pct": _r(y_srov, 4),
                    "rozdil_pb": _r(None if y_srov is None or y_cz is None else y_cz - y_srov, 4),
                    "emise_mld_kc": _r(emise.get(rok), 1), "naklad_mld_kc": _r(naklad, 3),
                })
            for scenar, zacatek in s.SCENARE.items():
                v = {r: n for r, n in naklady.items() if r >= zacatek}
                scenare.append({
                    "scenar": scenar, "zacatek": zacatek, "konec": konec,
                    "srovnani": nazev, "jen_s_eurem": int(jen_s_eurem),
                    "roku_s_daty": len(v), "roku_bez_dat": konec - zacatek + 1 - len(v),
                    "nominalne_mld_kc": _r(sum(v.values()), 2),
                    "dnesni_hodnota_vynos_mld_kc": _r(s.dnesni_hodnota(v, vynosy["CZ"], konec), 2),
                    "dnesni_hodnota_inflace_mld_kc": _r(s.dnesni_hodnota(v, inflace, konec), 2),
                })
    s.zapis_csv("kanal_3_5_statni_dluh_po_letech.csv", po_letech, list(po_letech[0]))
    s.zapis_csv("kanal_3_5_statni_dluh_scenare.csv", scenare, list(scenare[0]))
    print(f"Kanál 3.5: roky {min(s.SCENARE.values())}–{konec}, výsledky ve vysledky/.")


def _r(x, n):
    return None if x is None else round(x, n)


if __name__ == "__main__":
    main()
