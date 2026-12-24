"""Náklady, které by přineslo euro (METODIKA.md § 5, druhá tabulka), NÁVRH.

Od vrstvy 1 se odečítají tři položky:

1. Vklad do Evropského mechanismu stability (ESM): splacený kapitál podle
   příspěvkového klíče, spočítaný ze Smlouvy o ESM (manifest
   s1_esm_treaty2026) a klíče pro upisování kapitálu ECB (s1_ecb_capkey).
   - Klíč (čl. 11): podíl ČNB na kapitálu ECB mezi národními bankami členů
     ESM a ČR. Kapitál ESM se při přistoupení zvýší v poměru vah nového
     a stávajících členů (čl. 10 odst. 3), takže splacený kapitál ČR je
     splacený kapitál ESM × k / (1 − k).
   - Dočasná korekce (čl. 42 odst. 2): je-li HDP na obyvatele v eurech
     v roce před přistoupením pod 75 % průměru EU, je klíč 25 % podílu na
     kapitálu ECB + 75 % podílu na HND eurozóny (oba podíly zaokrouhlené na
     0,0001 p. b.), na 12 let od přijetí eura. Pak se doplatí do plného klíče.
   - Splátky: pět ročních po 20 % (čl. 41 odst. 1, tak platili zakládající
     členové i Chorvatsko). ESM vznikl v roce 2012; ve scénářích s dřívějším
     eurem by ČR byla zakládajícím členem.
   - Převod na koruny konverzním kurzem scénáře (K1, K2; METODIKA.md § 2),
     kurzy ČNB.
   - Splacený kapitál je aktivum (akcie ESM). Vedle splátek proto skript
     počítá i alternativní náklad: úrok z dosud splaceného kapitálu výnosem
     10letých dluhopisů ČR. Který z nich se odečte, je otázka dotazníku.
2. Jednorázové náklady přechodu: převzaté odhady v % HDP × HDP v roce
   přijetí eura.
3. Jednorázový efekt na ceny: převzaté odhady Eurostatu pro nové členy
   eurozóny v p. b. × výdaje domácností na konečnou spotřebu v roce
   přijetí eura.

Zjednodušení: klíč ECB a kapitál ESM jsou dnešní pro všechny scénáře. Při
přistoupení se kapitál zvyšuje úměrně vahám (čl. 10 odst. 3), takže splacený
kapitál na jednotku klíče ECB se se složením eurozóny nemění; mění se jen
s aktualizací klíče ECB. Otevřené volby jsou v DOTAZNIK-5-naklady-eura.md.
"""
import json
import statistics
import sys
from pathlib import Path

import spolecne as s

EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"

# Smlouva o ESM, konsolidované znění po přistoupení Bulharska (s1_esm_treaty2026),
# čl. 8 odst. 1 a 2, PDF s. 21–22, mil. EUR
ESM_KAPITAL = 714674.7
ESM_SPLACENY = 81677.1
ESM_VZNIK = 2012          # vstup Smlouvy o ESM v platnost 27. 9. 2012
ESM_SPLATEK = 5           # čl. 41 odst. 1
ESM_KOREKCE_HRANICE = 0.75  # čl. 42 odst. 2
ESM_KOREKCE_LET = 12        # čl. 42 odst. 3

# Klíč pro upisování kapitálu ECB od 1. 1. 2024 v %, stránka ECB „Capital
# subscription“ (s1_ecb_capkey, aktualizace 1. 1. 2026, čteno 24. 12. 2026)
KLIC_ECB = {
    "BE": 3.0005, "BG": 0.9783, "DE": 21.7749, "EE": 0.2437, "IE": 1.7811,
    "EL": 1.8474, "ES": 9.6690, "FR": 16.3575, "HR": 0.6329, "IT": 13.0993,
    "CY": 0.1802, "LV": 0.3169, "LT": 0.4826, "LU": 0.2976, "MT": 0.1053,
    "NL": 4.8306, "AT": 2.4175, "PT": 1.9014, "SI": 0.4041, "SK": 0.9403,
    "FI": 1.4853,
}
KLIC_ECB_CZ = 1.9623
# Kapitál ECB a splacená část ČNB (tamtéž), EUR. Při přijetí eura ČNB
# doplatí zbytek upsaného kapitálu. Informativně, do součtu nejde.
ECB_SPLACENO_CNB = 7965716.76
ECB_PODIL_SPLACENO_MIMO_EUROZONU = 0.0375

# Rok přijetí eura členy ESM (podle něj se skládá eurozóna v roce přistoupení)
EURO_ROK = {
    "BE": 1999, "DE": 1999, "IE": 1999, "ES": 1999, "FR": 1999, "IT": 1999,
    "LU": 1999, "NL": 1999, "AT": 1999, "PT": 1999, "FI": 1999, "EL": 2001,
    "SI": 2007, "CY": 2008, "MT": 2008, "SK": 2009, "EE": 2011, "LV": 2014,
    "LT": 2015, "HR": 2023, "BG": 2026,
}

VARIANTY = ["nizka", "stredni", "vysoka"]

# Jednorázové náklady přechodu, % HDP (zdroje/odhady.csv)
PRECHOD_PCT_HDP = {
    "nizka": (0.3, "s1_o016 (ÚV 2014 podle Laciny a Šustera) a s1_o048 (NBS 2006 pro SK)"),
    "stredni": (0.55, "předpoklad: střed rozsahu 0,3–0,8 % HDP"),
    "vysoka": (0.8, "s1_o017 (ÚV 2014 podle Laciny a Šustera)"),
}

# Odhady Eurostatu: jednorázový dopad přechodu na HICP, p. b., (dolní, horní)
CENY_EUROSTAT = {
    "SI": (0.3, 0.3, "s3_o06, 2007, celkový dopad ≈0,3"),
    "SK": (0.0, 0.3, "s3_o01, 2009, celkový dopad 0–0,3"),
    "EE": (0.2, 0.3, "s3_o08, 2011, celkový dopad 0,2–0,3"),
    "LV": (0.12, 0.21, "s3_o11, 2014, leden meziměsíčně"),
    "LT": (0.04, 0.11, "s3_o13, 2015, leden meziměsíčně"),
    "HR": (0.04, 0.20, "s3_o15, 2023, meziročně leden–březen"),
}


def ceny_pb():
    """Nízká = nejmenší střed intervalu, střední = medián středů, vysoká = největší horní mez."""
    stredy = [(d + h) / 2 for d, h, _ in CENY_EUROSTAT.values()]
    return {"nizka": min(stredy), "stredni": statistics.median(stredy),
            "vysoka": max(h for _, h, _ in CENY_EUROSTAT.values())}


def zaokrouhli_pb(x):
    """Čl. 42 odst. 2: na nejbližší násobek 0,0001 procentního bodu."""
    return round(x, 4)


def klic_esm(rok_vstupu, hdp_na_obyv, hnd):
    """Příspěvkový klíč ČR v ESM (%) při přistoupení v roce `rok_vstupu`.

    hdp_na_obyv: {"CZ": {rok: EUR}, "EU27_2020": {rok: EUR}}, hnd: {země: {rok: mil. EUR}}.
    Vrací slovník s mezivýsledky.
    """
    clenove = [z for z, r in EURO_ROK.items() if r <= rok_vstupu]
    w = sum(KLIC_ECB[z] for z in clenove)
    podil_ecb = KLIC_ECB_CZ / (w + KLIC_ECB_CZ) * 100
    rok_testu = rok_vstupu - 1
    pomer = hdp_na_obyv["CZ"][rok_testu] / hdp_na_obyv["EU27_2020"][rok_testu]
    vysledek = {"rok_vstupu_esm": rok_vstupu, "rok_testu": rok_testu, "clenu_esm": len(clenove),
                "klic_ecb_clenu": w, "podil_ecb_pct": podil_ecb,
                "hdp_na_obyv_pct_eu": pomer * 100, "korekce": pomer < ESM_KOREKCE_HRANICE,
                "podil_hnd_pct": None}
    klic = podil_ecb
    if vysledek["korekce"]:
        hnd_clenu = sum(hnd[z][rok_testu] for z in clenove)
        podil_hnd = hnd["CZ"][rok_testu] / (hnd_clenu + hnd["CZ"][rok_testu]) * 100
        vysledek["podil_hnd_pct"] = podil_hnd
        klic = 0.25 * zaokrouhli_pb(podil_ecb) + 0.75 * zaokrouhli_pb(podil_hnd)
    vysledek["klic_pct"] = klic
    vysledek["klic_plny_pct"] = podil_ecb
    # splacený kapitál stávajících členů úměrně jejich klíči ECB (čl. 10 odst. 3)
    splaceny_clenu = ESM_SPLACENY * w / sum(KLIC_ECB.values())
    vysledek["splaceny_mil_eur"] = splaceny_clenu * klic / (100 - klic)
    vysledek["splaceny_plny_mil_eur"] = splaceny_clenu * podil_ecb / (100 - podil_ecb)
    vysledek["upsany_plny_mil_eur"] = vysledek["splaceny_plny_mil_eur"] * ESM_KAPITAL / ESM_SPLACENY
    return vysledek


def splatky_esm(rok_eura, klic):
    """{rok: mil. EUR}: pět splátek od přistoupení, doplatek po konci korekce."""
    rok_vstupu = klic["rok_vstupu_esm"]
    platby = {rok_vstupu + i: klic["splaceny_mil_eur"] / ESM_SPLATEK for i in range(ESM_SPLATEK)}
    if klic["korekce"]:
        rok = rok_eura + ESM_KOREKCE_LET
        platby[rok] = platby.get(rok, 0.0) + klic["splaceny_plny_mil_eur"] - klic["splaceny_mil_eur"]
    return platby


def konverzni_kurzy(kurzy_cnb, rok_eura):
    """K1: kurz ČNB k poslednímu pracovnímu dni roku před začátkem; K2: průměr dvou let před ním."""
    pred = sorted(d for d in kurzy_cnb if d[0] == rok_eura - 1)
    dva = [kurzy_cnb[d] for d in kurzy_cnb if d[0] in (rok_eura - 2, rok_eura - 1)]
    return {"K1": kurzy_cnb[pred[-1]], "K2": sum(dva) / len(dva)}


def nacti_kurzy_cnb(roky, stahnout):
    """Denní kurzy devizového trhu ČNB CZK za 1 EUR, {(rok, měsíc, den): kurz}."""
    kurzy = {}
    for rok in sorted(roky):
        cesta = s.zdroj(
            f"cnb_kurzy_rok_{rok}", f"Kurzy devizového trhu ČNB, denní, rok {rok}",
            "Česká národní banka",
            "https://www.cnb.cz/cs/financni-trhy/devizovy-trh/kurzy-devizoveho-trhu/"
            f"kurzy-devizoveho-trhu/rok.txt?rok={rok}",
            f"cnb_kurzy/rok_{rok}.txt", stahnout, zacatek=b"Datum|")
        sloupec = None
        for radek in Path(cesta).read_text(encoding="utf-8").splitlines():
            bunky = radek.split("|")
            if bunky[0] == "Datum":
                sloupec = bunky.index("1 EUR")
                continue
            if sloupec is None or len(bunky) <= sloupec:
                continue
            d, m, r = (int(x) for x in bunky[0].split("."))
            kurzy[(r, m, d)] = float(bunky[sloupec].replace(",", "."))
    return kurzy


def eurostat_data(stahnout):
    zeme = sorted(EURO_ROK) + ["CZ"]
    cesta_pc = s.zdroj(
        "eurostat_nama_10_pc_cz_eu",
        "HDP na obyvatele v běžných cenách v EUR, ČR a EU27 (2020)",
        "Eurostat",
        f"{EUROSTAT}/nama_10_pc?format=JSON&lang=en&na_item=B1GQ&unit=CP_EUR_HAB&geo=CZ&geo=EU27_2020"
        "&sinceTimePeriod=2003",
        "eurostat_nama_10_pc_cz_eu.json", stahnout, zacatek=b"{")
    cesta_hnd = s.zdroj(
        "eurostat_nasa_10_nf_tr_hnd",
        "Hrubý národní důchod (B5G, S1) v běžných cenách, mil. EUR, členové ESM a ČR",
        "Eurostat",
        f"{EUROSTAT}/nasa_10_nf_tr?format=JSON&lang=en&na_item=B5G&unit=CP_MEUR&sector=S1&direct=PAID"
        + "".join(f"&geo={z}" for z in zeme) + "&sinceTimePeriod=2003",
        "eurostat_nasa_10_nf_tr_hnd.json", stahnout, zacatek=b"{")
    # Bez sinceTimePeriod: s ním Eurostat u této položky 24. 12. 2026 vracel chybu 500.
    cesta_spotreba = s.zdroj(
        "eurostat_nama_10_gdp_cz_p31_s14",
        "Výdaje domácností na konečnou spotřebu (P31_S14) ČR v běžných cenách, mil. Kč",
        "Eurostat",
        f"{EUROSTAT}/nama_10_gdp?format=JSON&lang=en&na_item=P31_S14&unit=CP_MNAC&geo=CZ",
        "eurostat_nama_10_gdp_cz_p31_s14.json", stahnout, zacatek=b"{")
    hdp_na_obyv = {g: s.eurostat_rada(cesta_pc, g) for g in ("CZ", "EU27_2020")}
    hnd = {z: s.eurostat_rada(cesta_hnd, z) for z in zeme}
    spotreba = s.eurostat_rada(cesta_spotreba, "CZ")
    return hdp_na_obyv, hnd, spotreba


def vypocet(konec, kurzy_k, hdp, spotreba, hdp_na_obyv, hnd, vynos):
    """Vrátí (klíče ESM po scénářích, řádky po letech)."""
    pb = ceny_pb()
    klice, po_letech = {}, []
    for scenar, rok_eura in s.SCENARE.items():
        klic = klic_esm(max(rok_eura, ESM_VZNIK), hdp_na_obyv, hnd)
        klice[scenar] = klic
        platby = splatky_esm(rok_eura, klic)
        for kurz_var, kurz in kurzy_k[scenar].items():
            stav = 0.0
            for rok in range(rok_eura, konec + 1):
                splatka = platby.get(rok, 0.0)
                radek = {"scenar": scenar, "kurz": kurz_var, "rok": rok, "konverzni_kurz": kurz,
                         "esm_splatka_mil_eur": splatka,
                         "esm_splatka_mld_kc": splatka * kurz / 1e3,
                         # úrok z kapitálu splaceného do konce předchozího roku
                         "esm_alternativni_naklad_mld_kc": stav * vynos[rok] / 100 if rok in vynos else None}
                stav += splatka * kurz / 1e3
                radek["esm_stav_mld_kc"] = stav
                for v in VARIANTY:
                    jednou = rok == rok_eura
                    radek[f"prechod_{v}_mld_kc"] = (hdp[rok] / 1e3 * PRECHOD_PCT_HDP[v][0] / 100) if jednou else 0.0
                    radek[f"ceny_{v}_mld_kc"] = (spotreba[rok] / 1e3 * pb[v] / 100) if jednou else 0.0
                po_letech.append(radek)
    return klice, po_letech


def scenare_souhrn(po_letech, konec, vynos, inflace):
    polozky = {
        "esm_splaceny_kapital": lambda r, v: r["esm_splatka_mld_kc"],
        "esm_alternativni_naklad": lambda r, v: r["esm_alternativni_naklad_mld_kc"],
        "prechod": lambda r, v: r[f"prechod_{v}_mld_kc"],
        "ceny": lambda r, v: r[f"ceny_{v}_mld_kc"],
        "celkem": lambda r, v: r["esm_splatka_mld_kc"] + r[f"prechod_{v}_mld_kc"] + r[f"ceny_{v}_mld_kc"],
    }
    vysledek = []
    klice = sorted({(r["scenar"], r["kurz"]) for r in po_letech})
    for scenar, kurz in klice:
        radky = [r for r in po_letech if r["scenar"] == scenar and r["kurz"] == kurz]
        for v in VARIANTY:
            for nazev, f in polozky.items():
                n = {r["rok"]: f(r, v) for r in radky}
                if any(x is None for x in n.values()):
                    continue
                vysledek.append({
                    "scenar": scenar, "zacatek": s.SCENARE[scenar], "konec": konec, "kurz": kurz,
                    "varianta": v, "polozka": nazev,
                    "nominalne_mld_kc": _r(sum(n.values()), 2),
                    "dnesni_hodnota_vynos_mld_kc": _r(s.dnesni_hodnota(n, vynos, konec), 2),
                    "dnesni_hodnota_inflace_mld_kc": _r(s.dnesni_hodnota(n, inflace, konec), 2),
                })
    return vysledek


def main():
    stahnout = "--stahnout" in sys.argv
    rady = s.obchod_s_eurozonou(stahnout)
    _, vynos, inflace = s.vynos_a_inflace_cz(stahnout)
    hdp_na_obyv, hnd, spotreba = eurostat_data(stahnout)
    roky_kurzu = {r for r0 in s.SCENARE.values() for r in (r0 - 2, r0 - 1)}
    kurzy_cnb = nacti_kurzy_cnb(roky_kurzu, stahnout)
    kurzy_k = {sc: konverzni_kurzy(kurzy_cnb, r0) for sc, r0 in s.SCENARE.items()}
    konec = max(rady["kurz"])

    klice, po_letech = vypocet(konec, kurzy_k, rady["hdp"], spotreba, hdp_na_obyv, hnd, vynos)
    esm = []
    for scenar, k in klice.items():
        radek = {"scenar": scenar, "zacatek": s.SCENARE[scenar]}
        radek.update(k)
        radek["konec_korekce"] = s.SCENARE[scenar] + ESM_KOREKCE_LET if k["korekce"] else None
        radek.update({f"konverzni_kurz_{kv}": x for kv, x in kurzy_k[scenar].items()})
        # informativně: doplatek kapitálu ECB při přijetí eura, mil. EUR
        radek["ecb_doplatek_kapitalu_mil_eur"] = (
            ECB_SPLACENO_CNB / ECB_PODIL_SPLACENO_MIMO_EUROZONU * (1 - ECB_PODIL_SPLACENO_MIMO_EUROZONU) / 1e6)
        esm.append(radek)
    zaokr = lambda rr: [{k: (_r(x, 4) if isinstance(x, float) else x) for k, x in r.items()} for r in rr]
    s.zapis_csv("naklady_eura_esm.csv", zaokr(esm), list(esm[0]))
    s.zapis_csv("naklady_eura_po_letech.csv", zaokr(po_letech), list(po_letech[0]))
    souhrn = scenare_souhrn(po_letech, konec, vynos, inflace)
    s.zapis_csv("naklady_eura_scenare.csv", souhrn, list(souhrn[0]))
    print(f"Náklady eura (§ 5): scénáře do roku {konec}, výsledky ve vysledky/.")


def _r(x, n):
    return None if x is None else round(x, n)


if __name__ == "__main__":
    main()
