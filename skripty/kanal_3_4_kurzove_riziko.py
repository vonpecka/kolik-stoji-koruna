"""Kanál 3.4: kurzové riziko nezajištěných firem (METODIKA.md § 3.4), NÁVRH.

Metoda je převzatá ze studie NBS (Šuster a kol. 2006, s. 20–21; manifest
s1_nbs2006_suster), která ji použila pro Slovensko ex ante. Tady ji
počítáme pro Česko po letech z dat:

Náklad v roce t = expozice × (1 − podíl zajištěný deriváty)
                  × podíl přijatelné ceny × cena opce na 1 Kč.

- Expozice: součet absolutních čistých sald běžného účtu ČR s eurozónou
  po položkách (zboží, služby, náhrady zaměstnancům, druhotné důchody).
  NBS započítává i investiční důchody; jejich debet (ani debet primárních
  důchodů celkem) vůči eurozóně Eurostat za ČR nezveřejňuje, proto chybí
  a expozice je proti metodě NBS spíš podhodnocená. Čisté saldo vylučuje transakce, které se přirozeně
  zajistí příjmy a výdaji v téže měně. Finanční a kapitálové transakce
  (včetně eurových úvěrů firem) se nezapočítávají, stejně jako u NBS.
- Podíl zajištěný deriváty: tutéž část expozice už nese kanál 3.2 (marže
  forwardu), proto se odečte. Parametr je tentýž jako v 3.2; nízká varianta
  nákladu bere vysoký podíl zajištění a naopak.
- Cena opce: Garman–Kohlhagen s realizační cenou rovnou forwardu, tedy
  e^(−r_EUR·T)·(2N(σ√T/2) − 1) z hodnoty 1 eura. Diskont eurovou sazbou
  vynecháváme (r_EUR = 0), cenu to nadsadí nejvýš o r_EUR·T. σ je roční
  volatilita denních změn kurzu CZK/EUR v daném roce.
- Podíl přijatelné ceny 1/2 je předpoklad NBS: firmy za úplné zajištění
  nejsou ochotné platit plnou teoretickou cenu.

Otevřené volby jsou v DOTAZNIK-3-4.md.
"""
import csv
import math
import statistics
import sys
from pathlib import Path

import spolecne as s
import kanal_3_2_zajisteni as k32

POLOZKY = {  # Eurostat bop_item: popis
    "G": "zboží",
    "S": "služby",
    "D1": "náhrady zaměstnancům",
    "IN2": "druhotné důchody",
}

PARAMETRY = {
    "doba_zajisteni_dni": {
        "nizka": (90, "předpoklad; kratší obchodní cyklus"),
        "stredni": (180, "NBS 2006, s. 20: příprava, uskutečnění a vyrovnání běžné transakce"),
        "vysoka": (365, "předpoklad; roční horizont jako v šetření zajištění ČNB a SP ČR"),
    },
    "podil_prijatelne_ceny": {
        "nizka": (0.5, "NBS 2006, s. 21"),
        "stredni": (0.5, "NBS 2006, s. 21"),
        "vysoka": (0.5, "NBS 2006, s. 21"),
    },
    # nízký náklad = vysoký podíl už zajištěný (a zaplacený v 3.2) a naopak
    "podil_zajisteni": {
        "nizka": k32.PARAMETRY["podil_zajisteni"]["vysoka"],
        "stredni": k32.PARAMETRY["podil_zajisteni"]["stredni"],
        "vysoka": k32.PARAMETRY["podil_zajisteni"]["nizka"],
    },
}
VARIANTY = ["nizka", "stredni", "vysoka"]


def cena_opce(sigma, dni):
    """Cena ATM-forward opce (Garman–Kohlhagen, r_EUR = 0) jako podíl z hodnoty 1 eura."""
    t = dni / 365
    d1 = sigma * math.sqrt(t) / 2
    return 2 * _n(d1) - 1


def _n(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def bezny_ucet_s_eurozonou(stahnout):
    """Kredit a debet položek běžného účtu ČR s eurozónou, mil. EUR, {položka: {rok: (cre, deb)}}."""
    eurostat = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
    cesta = s.zdroj(
        "eurostat_bop_c6_a_cz_eurozona_bu",
        "Platební bilance ČR podle partnera (BPM6), ročně: položky běžného účtu (G, S, D1, IN2), kredit a debet, partner EA19 a EA20",
        "Eurostat",
        f"{eurostat}/bop_c6_a?format=JSON&lang=en&geo=CZ&currency=MIO_EUR&sector10=S1&sectpart=S1"
        + "".join(f"&bop_item={p}" for p in POLOZKY)
        + "&stk_flow=CRE&stk_flow=DEB&partner=EA19&partner=EA20&sinceTimePeriod=2004",
        "eurostat_bop_c6_a_cz_eurozona_bu.json", stahnout, zacatek=b"{")
    vysledek = {p: {} for p in POLOZKY}
    partner_roku = {}
    for partner in reversed(s.PARTNER_EUROZONA):  # EA19 napřed, EA20 ji přepíše
        rady = {(p, f): s.eurostat_rada(cesta, "CZ", bop_item=p, stk_flow=f, partner=partner)
                for p in POLOZKY for f in ("CRE", "DEB")}
        roky = set.intersection(*(set(r) for r in rady.values()))
        for rok in roky:  # rok bereme jen se všemi položkami z téhož agregátu
            partner_roku[rok] = partner
            for p in POLOZKY:
                vysledek[p][rok] = (rady[(p, "CRE")][rok], rady[(p, "DEB")][rok])
    return vysledek, partner_roku


def denni_kurz(stahnout):
    """Denní referenční kurz ECB CZK za 1 EUR, {datum: kurz}."""
    cesta = s.ecb_zdroj("EXR", "D.CZK.EUR.SP00.A", stahnout)
    kurz = {}
    with Path(cesta).open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["OBS_VALUE"]:
                kurz[r["TIME_PERIOD"]] = float(r["OBS_VALUE"])
    return kurz


def volatilita_po_letech(kurz):
    """Roční volatilita: směrodatná odchylka denních log změn × odmocnina z jejich počtu v roce."""
    data = sorted(kurz)
    zmeny = {}
    for a, b in zip(data, data[1:]):
        if a[:4] == b[:4]:
            zmeny.setdefault(int(b[:4]), []).append(math.log(kurz[b] / kurz[a]))
    return {rok: statistics.stdev(z) * math.sqrt(len(z)) for rok, z in zmeny.items() if len(z) > 200}


def naklady_po_letech(bu, partner_roku, sigma, rady):
    vysledek = {}
    for rok in sorted(partner_roku):
        if rok not in rady["kurz"] or rok not in sigma:
            continue
        kurz = rady["kurz"][rok]
        salda = {p: (bu[p][rok][0] - bu[p][rok][1]) * kurz / 1e3 for p in POLOZKY}  # mld. Kč
        expozice = sum(abs(x) for x in salda.values())
        radek = {"rok": rok, "partner": partner_roku[rok], "kurz_czk_eur": kurz,
                 "volatilita_pct": sigma[rok] * 100}
        radek.update({f"saldo_{p}_mld_kc": x for p, x in salda.items()})
        radek["expozice_mld_kc"] = expozice
        radek["expozice_saldo_bu_mld_kc"] = abs(sum(salda.values()))
        radek["hdp_mld_kc"] = rady["hdp"][rok] / 1e3 if rok in rady["hdp"] else None
        for v in VARIANTY:
            cena = cena_opce(sigma[rok], PARAMETRY["doba_zajisteni_dni"][v][0])
            nezajisteno = expozice * (1 - PARAMETRY["podil_zajisteni"][v][0])
            radek[f"cena_rizika_{v}_pct"] = cena * PARAMETRY["podil_prijatelne_ceny"][v][0] * 100
            radek[f"naklad_{v}_mld_kc"] = nezajisteno * cena * PARAMETRY["podil_prijatelne_ceny"][v][0]
        vysledek[rok] = radek
    return vysledek


def main():
    stahnout = "--stahnout" in sys.argv
    rady = s.obchod_s_eurozonou(stahnout)
    _, vynos_cz, inflace = s.vynos_a_inflace_cz(stahnout)
    bu, partner_roku = bezny_ucet_s_eurozonou(stahnout)
    sigma = volatilita_po_letech(denni_kurz(stahnout))
    roky = naklady_po_letech(bu, partner_roku, sigma, rady)
    konec = max(rady["kurz"])

    po_letech = [{k: (_r(x, 4) if isinstance(x, float) else x) for k, x in r.items()} for r in roky.values()]
    scenare = []
    for scenar, rok0 in s.SCENARE.items():
        for v in VARIANTY:
            n = {rok: r[f"naklad_{v}_mld_kc"] for rok, r in roky.items() if rok0 <= rok <= konec}
            scenare.append({
                "scenar": scenar, "zacatek": rok0, "konec": konec, "varianta": v,
                "roku_s_daty": len(n), "roku_bez_dat": konec - rok0 + 1 - len(n),
                "nominalne_mld_kc": _r(sum(n.values()), 2),
                "dnesni_hodnota_vynos_mld_kc": _r(s.dnesni_hodnota(n, vynos_cz, konec), 2),
                "dnesni_hodnota_inflace_mld_kc": _r(s.dnesni_hodnota(n, inflace, konec), 2),
            })
    s.zapis_csv("kanal_3_4_kurzove_riziko_po_letech.csv", po_letech, list(po_letech[0]))
    s.zapis_csv("kanal_3_4_kurzove_riziko_scenare.csv", scenare, list(scenare[0]))
    print(f"Kanál 3.4 (kurzové riziko): roky {min(roky)}–{konec}, výsledky ve vysledky/.")


def _r(x, n):
    return None if x is None else round(x, n)


if __name__ == "__main__":
    main()
