"""Kanál 3.1: konverze měn, spready a poplatky (METODIKA.md § 3.1).

Náklad v roce t = Σ přes skupiny plátců objem konverzí CZK↔EUR × jednotkový
náklad na korunu konverze. S eurem by konverze vůči eurozóně odpadly celé,
proto se srovnávací země nepoužívají: počítá se jen podle scénáře začátku.

Skupiny, které jde z veřejných dat spočítat:

- firmy, obchod s eurozónou: vývoz + dovoz zboží a služeb s eurozónou
  (platební bilance) × kurzový spread pro firemní klienty. Stejná expozice
  jako u odhadu Úřadu vlády (2014), tam 25 b. b. × obrat.
- domácnosti, cesty: výdaje rezidentů na cesty do eurozóny (debet položky
  Cestovní ruch) × spread a poplatky pro drobné klienty (lístek, karta).

Nespočítané skupiny z METODIKA.md § 3.1 (chybí objem): eurové platby mezi
tuzemskými firmami (podíl kolem 20 % je ze šetření ČNB a SP ČR, objem ne),
převody domácností a DCC (podíl transakcí s DCC není). Výsledek je proto
spíš dolní odhad kanálu.

Jednotkové náklady nemají časovou řadu, jsou to tři konstantní varianty
(PARAMETRY) se zdrojem v zdroje/odhady.csv.
"""
import sys

import spolecne as s

# Jednotkový náklad na korunu konverze v % (nízká, střední, vysoká varianta)
# a zdroj v zdroje/odhady.csv. shortcut: konstantní po celé období, až
# bude řada spreadů po letech, nahradit ji.
PARAMETRY = {
    "firmy": {
        "nizka": (0.10, "předpoklad: polovina spreadu obchodního kurzu ČNB pro klienty (s4_o27)"),
        "stredni": (0.25, "Úřad vlády 2014: spread 25 b. b. (s1_o001)"),
        "vysoka": (0.50, "obchodní kurz ČNB pro klienty, deviza −0,42 / +0,58 % (s4_o27)"),
    },
    "domacnosti": {
        "nizka": (1.0, "předpoklad: platba kartou s nízkým poplatkem za převalutování, v testu odhadem 0,2 % (s4_o29), plus rozdíl kurzu asociace"),
        "stredni": (2.25, "lístek bank, deviza prodej EUR 2,25 % nad kurzem ČNB (s4_o28)"),
        "vysoka": (4.0, "lístek bank, deviza prodej +3,1 až +4,1 % (s4_o25, s4_o26)"),
    },
}
VARIANTY = ["nizka", "stredni", "vysoka"]


def naklady_po_letech(rady):
    """{rok: radek} s objemy v mld. Kč a náklady skupin ve všech variantách."""
    vysledek = {}
    for rok in sorted(rady["vyvoz"]):
        if rok not in rady["kurz"]:
            continue
        kurz = rady["kurz"][rok]
        obrat = (rady["vyvoz"][rok] + rady["dovoz"][rok]) * kurz / 1e3  # mil. EUR -> mld. Kč
        cesty = rady["cesty"][rok] * kurz / 1e3 if rok in rady["cesty"] else None
        radek = {"rok": rok, "partner": rady["partner"][rok], "kurz_czk_eur": kurz,
                 "obrat_s_eurozonou_mld_kc": obrat, "cesty_do_eurozony_mld_kc": cesty,
                 "hdp_mld_kc": rady["hdp"][rok] / 1e3 if rok in rady["hdp"] else None}
        for v in VARIANTY:
            firmy = obrat * PARAMETRY["firmy"][v][0] / 100
            domacnosti = None if cesty is None else cesty * PARAMETRY["domacnosti"][v][0] / 100
            radek[f"naklad_firmy_{v}_mld_kc"] = firmy
            radek[f"naklad_domacnosti_{v}_mld_kc"] = domacnosti
            radek[f"naklad_celkem_{v}_mld_kc"] = None if domacnosti is None else firmy + domacnosti
        vysledek[rok] = radek
    return vysledek


def main():
    stahnout = "--stahnout" in sys.argv
    rady = s.obchod_s_eurozonou(stahnout)
    _, vynos_cz, inflace = s.vynos_a_inflace_cz(stahnout)
    roky = naklady_po_letech(rady)
    # Konec jako u ostatních kanálů (poslední úplný rok); roky, kdy platební
    # bilance podle partnera ještě není, se počítají jako roky bez dat.
    konec = max(rady["kurz"])

    po_letech = []
    for rok, r in roky.items():
        radek = {k: (_r(x, 3) if isinstance(x, float) else x) for k, x in r.items()}
        for v in VARIANTY:
            c = r[f"naklad_celkem_{v}_mld_kc"]
            radek[f"podil_hdp_celkem_{v}_pct"] = _r(c / r["hdp_mld_kc"] * 100 if c is not None and r["hdp_mld_kc"] else None, 3)
        po_letech.append(radek)

    scenare = []
    for scenar, rok0 in s.SCENARE.items():
        for slozka in ("firmy", "domacnosti", "celkem"):
            for v in VARIANTY:
                n = {rok: r[f"naklad_{slozka}_{v}_mld_kc"] for rok, r in roky.items()
                     if rok0 <= rok <= konec and r[f"naklad_{slozka}_{v}_mld_kc"] is not None}
                scenare.append({
                    "scenar": scenar, "zacatek": rok0, "konec": konec,
                    "slozka": slozka, "varianta": v,
                    "roku_s_daty": len(n), "roku_bez_dat": konec - rok0 + 1 - len(n),
                    "nominalne_mld_kc": _r(sum(n.values()), 2),
                    "dnesni_hodnota_vynos_mld_kc": _r(s.dnesni_hodnota(n, vynos_cz, konec), 2),
                    "dnesni_hodnota_inflace_mld_kc": _r(s.dnesni_hodnota(n, inflace, konec), 2),
                })
    s.zapis_csv("kanal_3_1_konverze_po_letech.csv", po_letech, list(po_letech[0]))
    s.zapis_csv("kanal_3_1_konverze_scenare.csv", scenare, list(scenare[0]))
    print(f"Kanál 3.1 (konverze): roky {min(roky)}–{konec}, výsledky ve vysledky/.")


def _r(x, n):
    return None if x is None else round(x, n)


if __name__ == "__main__":
    main()
