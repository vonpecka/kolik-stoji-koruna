"""Kanál 3.2: kurzové zajištění (METODIKA.md § 3.2).

Náklad v roce t = vývoz zboží a služeb do eurozóny × podíl vývozu zajištěného
finančními deriváty × marže banky na forwardu.

Marže je tu PŘIRÁŽKA forwardu nad spotový spread. Zajištěný vývoz se
převádí forwardem místo spotu, spotový spread za něj už nese kanál 3.1
(obrat s eurozónou), takže plná marže forwardu by ho započítala dvakrát.
Forwardové body se nezapočítávají (METODIKA.md § 3.2).

Podíl zajištění je ze šetření ČNB a SP ČR v nefinančních podnicích (od 2017,
roční horizont) a platí jen pro vývoz; zajištění dovozu data nemají. Marže
nemá veřejný zdroj: ceníky bank uvádějí jen horní mez (MiFID II, 2,5–4,5 %
nominálu), typickou marži jsme nenašli (zdroje/odhady.csv, s4_n01). Obě
veličiny jsou tři konstantní varianty (PARAMETRY).
"""
import sys

import spolecne as s

# (hodnota, zdroj nebo předpoklad). shortcut: konstantní po celé období;
# podíl zajištění má body 2017–2025 (s4_o14 až s4_o21), před 2017 jen vzorek
# velkých exportérů (s1_o059), až bude ucelená řada, použít ji po letech.
PARAMETRY = {
    "podil_zajisteni": {
        "nizka": (0.30, "šetření ČNB a SP ČR 2017, roční horizont (s4_o21)"),
        "stredni": (0.36, "šetření ČNB a SP ČR 2025, roční horizont (s4_o14)"),
        "vysoka": (0.45, "šetření ČNB a SP ČR 2024, zajištění v daném čtvrtletí (s4_o08)"),
    },
    "prirazka_forwardu_pct": {
        "nizka": (0.05, "předpoklad bez zdroje, typická marže nenalezena (s4_n01)"),
        "stredni": (0.15, "předpoklad bez zdroje, typická marže nenalezena (s4_n01)"),
        "vysoka": (0.50, "předpoklad bez zdroje; horní mez ceníků 2,5–4,5 % (s4_o23, s4_o24) je maximum, ne typická hodnota"),
    },
}
VARIANTY = ["nizka", "stredni", "vysoka"]


def naklady_po_letech(rady):
    vysledek = {}
    for rok in sorted(rady["vyvoz"]):
        if rok not in rady["kurz"]:
            continue
        vyvoz = rady["vyvoz"][rok] * rady["kurz"][rok] / 1e3  # mil. EUR -> mld. Kč
        radek = {"rok": rok, "partner": rady["partner"][rok], "kurz_czk_eur": rady["kurz"][rok],
                 "vyvoz_do_eurozony_mld_kc": vyvoz,
                 "hdp_mld_kc": rady["hdp"][rok] / 1e3 if rok in rady["hdp"] else None}
        for v in VARIANTY:
            zajisteno = vyvoz * PARAMETRY["podil_zajisteni"][v][0]
            radek[f"zajisteny_vyvoz_{v}_mld_kc"] = zajisteno
            radek[f"naklad_{v}_mld_kc"] = zajisteno * PARAMETRY["prirazka_forwardu_pct"][v][0] / 100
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

    po_letech = [{k: (_r(x, 3) if isinstance(x, float) else x) for k, x in r.items()} for r in roky.values()]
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
    s.zapis_csv("kanal_3_2_zajisteni_po_letech.csv", po_letech, list(po_letech[0]))
    s.zapis_csv("kanal_3_2_zajisteni_scenare.csv", scenare, list(scenare[0]))
    print(f"Kanál 3.2 (zajištění): roky {min(roky)}–{konec}, výsledky ve vysledky/.")


def _r(x, n):
    return None if x is None else round(x, n)


if __name__ == "__main__":
    main()
