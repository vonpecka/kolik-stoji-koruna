"""Kanál 3.3: úroky z úvěrů firem a domácností (METODIKA.md § 3.3).

Dvě varianty (METODIKA.md verze 3):

- hlavní, ze stavu úvěrů: náklad v roce t = Σ přes měsíce a buňky
  (sazba ze stavů ČR − sazba ze stavů srovnání) × stav korunových úvěrů
  v ČR na konci měsíce / 12. Buňka je sektor, druh úvěru a původní
  splatnost, jak je statistika úrokových sazeb MFI (MIR) ČNB i ECB vykazuje
  u stavů obchodů;
- citlivost, z nových úvěrů: Σ (sazba z nových obchodů ČR − srovnání)
  × objem nových korunových úvěrů v měsíci. Buňka je druh úvěru a doba
  počáteční fixace sazby.

Kladné číslo je náklad koruny, záporné výhoda koruny.

Česká strana: ČNB ARAD, statistika úrokových sazeb, úvěry v CZK (sazba
i objem). Srovnávací země: ECB, dataset MIR, sazby v eurech. Srovnání
v letech, kdy srovnávací země euro ještě neměla, počítáme ve dvou
variantách (sloupec jen_s_eurem), jako u kanálu 3.5.
"""
import sys

import spolecne as s

# Buňky: (segment, popis, kód ARAD bez prefixu sazby/objemu, klíč ECB bez země).
# Kód ARAD: sektor, účel, měna, fixace, typ obchodu (1 = celkem), výše úvěru,
# vykazující subjekty (1 = banky včetně stavebních spořitelen), splatnost (1 = celkem).
# Klíč ECB: B (vykazující sektor), položka, fixace, R (sazba), výše, protistrana,
# EUR, N (nové obchody).
ARAD_PREFIX = "SMIRNOOBUVM"
BUNKY = [
    ("domacnosti_bydleni", "na bydlení, fixace do 1 roku", "305CZK051111", "B.A2C.F.R.A.2250.EUR.N"),
    ("domacnosti_bydleni", "na bydlení, fixace 1–5 let", "305CZK031111", "B.A2C.I.R.A.2250.EUR.N"),
    ("domacnosti_bydleni", "na bydlení, fixace 5–10 let", "305CZK061111", "B.A2C.O.R.A.2250.EUR.N"),
    ("domacnosti_bydleni", "na bydlení, fixace nad 10 let", "305CZK071111", "B.A2C.P.R.A.2250.EUR.N"),
    ("domacnosti_spotrebitelske", "spotřebitelské, fixace do 1 roku", "304CZK051111", "B.A2B.F.R.A.2250.EUR.N"),
    ("domacnosti_spotrebitelske", "spotřebitelské, fixace 1–5 let", "304CZK031111", "B.A2B.I.R.A.2250.EUR.N"),
    ("domacnosti_spotrebitelske", "spotřebitelské, fixace nad 5 let", "304CZK121111", "B.A2B.J.R.A.2250.EUR.N"),
    ("domacnosti_ostatni", "ostatní, fixace do 1 roku", "325CZK051111", "B.A2D.F.R.A.2250.EUR.N"),
    ("domacnosti_ostatni", "ostatní, fixace 1–5 let", "325CZK031111", "B.A2D.I.R.A.2250.EUR.N"),
    ("domacnosti_ostatni", "ostatní, fixace nad 5 let", "325CZK121111", "B.A2D.J.R.A.2250.EUR.N"),
    ("podniky_do_1_mil_eur", "podniky do 30 mil. Kč, fixace do 1 roku", "237CZK051411", "B.A2A.F.R.0.2240.EUR.N"),
    ("podniky_do_1_mil_eur", "podniky do 30 mil. Kč, fixace 1–5 let", "237CZK031411", "B.A2A.I.R.0.2240.EUR.N"),
    ("podniky_do_1_mil_eur", "podniky do 30 mil. Kč, fixace nad 5 let", "237CZK121411", "B.A2A.J.R.0.2240.EUR.N"),
    ("podniky_nad_1_mil_eur", "podniky nad 30 mil. Kč, fixace do 1 roku", "237CZK051511", "B.A2A.F.R.1.2240.EUR.N"),
]
SEGMENTY = list(dict.fromkeys(b[0] for b in BUNKY))
# Kontrola pokrytí: nové korunové úvěry celkem (podniky bez kontokorentů,
# revolvingů a kreditních karet; domácnosti spotřebitelské, na bydlení, ostatní).
CELKEM = ["237CZK011111", "304CZK011111", "305CZK011111", "325CZK011111"]

# Hlavní varianta, stavy obchodů. Kód ARAD: sektor a druh úvěru (201 nefinanční
# podniky celkem, 305 domácnosti + NISD na bydlení, 322 spotřebitelské včetně
# kontokorentů, debetů na běžném účtu a karet, 325 ostatní), měna, původní
# splatnost (2 do 1 roku, 3 nad 1 rok do 5 let, 4 nad 5 let). Klíč ECB: položka
# (A20 úvěry podnikům celkem, A22 na bydlení, A25 spotřebitelské a ostatní),
# původní splatnost (F, I, J), R (sazba), A, protistrana, EUR, O (stavy).
# ECB nevykazuje sazbu ze stavů zvlášť pro spotřebitelské a ostatní úvěry,
# obě české buňky se proto srovnávají se sazbou A25.
ARAD_PREFIX_STAV = "SMIRSTOBUVM"
BUNKY_STAV = [
    ("podniky", "podniky, splatnost do 1 roku", "201CZK2", "B.A20.F.R.A.2240.EUR.O"),
    ("podniky", "podniky, splatnost 1–5 let", "201CZK3", "B.A20.I.R.A.2240.EUR.O"),
    ("podniky", "podniky, splatnost nad 5 let", "201CZK4", "B.A20.J.R.A.2240.EUR.O"),
    ("domacnosti_bydleni", "na bydlení, splatnost do 1 roku", "305CZK2", "B.A22.F.R.A.2250.EUR.O"),
    ("domacnosti_bydleni", "na bydlení, splatnost 1–5 let", "305CZK3", "B.A22.I.R.A.2250.EUR.O"),
    ("domacnosti_bydleni", "na bydlení, splatnost nad 5 let", "305CZK4", "B.A22.J.R.A.2250.EUR.O"),
    ("domacnosti_spotrebitelske", "spotřebitelské, splatnost do 1 roku", "322CZK2", "B.A25.F.R.A.2250.EUR.O"),
    ("domacnosti_spotrebitelske", "spotřebitelské, splatnost 1–5 let", "322CZK3", "B.A25.I.R.A.2250.EUR.O"),
    ("domacnosti_spotrebitelske", "spotřebitelské, splatnost nad 5 let", "322CZK4", "B.A25.J.R.A.2250.EUR.O"),
    ("domacnosti_ostatni", "ostatní, splatnost do 1 roku", "325CZK2", "B.A25.F.R.A.2250.EUR.O"),
    ("domacnosti_ostatni", "ostatní, splatnost 1–5 let", "325CZK3", "B.A25.I.R.A.2250.EUR.O"),
    ("domacnosti_ostatni", "ostatní, splatnost nad 5 let", "325CZK4", "B.A25.J.R.A.2250.EUR.O"),
]
SEGMENTY_STAV = list(dict.fromkeys(b[0] for b in BUNKY_STAV))
# Kontrola pokrytí: stav korunových úvěrů podnikům a domácnostem celkem.
CELKEM_STAV = ["201CZK1", "301CZK1"]
STAV = 1 / 12  # měsíční stav nese úrok za dvanáctinu roku

ZEME = sorted(s.EURO_OD)


# Varianty výpočtu: nádoba s daty ARAD, buňky, kontrolní řady a výsledky.
VARIANTY = {
    "stav": {
        "prefix": ARAD_PREFIX_STAV, "bunky": BUNKY_STAV, "segmenty": SEGMENTY_STAV,
        "celkem": CELKEM_STAV, "podil_roku": STAV,
        "zdroj": "cnb_arad_mir_stavy_uveru_czk",
        "popis": "Statistika úrokových sazeb MFI, stavy obchodů, úvěry v CZK: sazby (% p.a.) a stavy (Kč) podle druhu a původní splatnosti",
        "vysledky": "kanal_3_3_uvery_stav",
        "sloupce": ("prumerny_stav_uveru_celkem", "prumerny_stav_v_bunkach", "prumerny_stav_se_srovnanim"),
    },
    "nove": {
        "prefix": ARAD_PREFIX, "bunky": BUNKY, "segmenty": SEGMENTY,
        "celkem": CELKEM, "podil_roku": 1,
        "zdroj": "cnb_arad_mir_nove_uvery_czk",
        "popis": "Statistika úrokových sazeb MFI, nové obchody, úvěry v CZK: sazby (% p.a.) a objemy (Kč) podle druhu a fixace",
        "vysledky": "kanal_3_3_uvery",
        "sloupce": ("objem_nove_uvery_celkem", "objem_v_bunkach", "objem_se_srovnanim"),
    },
}


def stahni_zdroje(stahnout, varianta="nove"):
    v = VARIANTY[varianta]
    kody = ([f"{v['prefix']}{t}{b[2]}" for b in v["bunky"] for t in ("IRS", "OBJ")]
            + [f"{v['prefix']}OBJ{k}" for k in v["celkem"]])
    arad = s.arad_zdroj(v["zdroj"], v["popis"], kody, f"{v['zdroj']}.csv", stahnout)
    klice = dict.fromkeys(b[3] for b in v["bunky"])
    ecb = {(z, k): s.ecb_zdroj("MIR", f"M.{z}.{k}", stahnout) for k in klice for z in ZEME}
    return arad, ecb


def nacti_bunky(cesta_arad, cesty_ecb, varianta="nove"):
    v = VARIANTY[varianta]
    arad = s.arad_rady(cesta_arad)
    bunky = []
    for segment, popis, kod, klic in v["bunky"]:
        bunky.append({
            "segment": segment, "popis": popis,
            "sazba_cz": arad[f"{v['prefix']}IRS{kod}"],
            "objem_cz": arad[f"{v['prefix']}OBJ{kod}"],
            "srovnani": {z: s.ecb_rada(cesty_ecb[(z, klic)]) for z in ZEME},
        })
    celkem = [arad[f"{v['prefix']}OBJ{k}"] for k in v["celkem"]]
    return bunky, celkem


def main():
    stahnout = "--stahnout" in sys.argv
    _, vynos_cz, inflace = s.vynos_a_inflace_cz(stahnout)
    for varianta in VARIANTY:
        spocitej(varianta, stahnout, vynos_cz, inflace)


def spocitej(varianta, stahnout, vynos_cz, inflace):
    var = VARIANTY[varianta]
    cesta_arad, cesty_ecb = stahni_zdroje(stahnout, varianta)
    bunky, celkem = nacti_bunky(cesta_arad, cesty_ecb, varianta)
    podil, (sl_celkem, sl_bunky, sl_srovnani) = var["podil_roku"], var["sloupce"]

    zacatek = min(s.SCENARE.values())
    konec = s.posledni_uplny_rok([b[k] for b in bunky for k in ("sazba_cz", "objem_cz")])
    po_letech, scenare = [], []
    for nazev, zeme in s.SROVNANI.items():
        for jen_s_eurem in (False, True):
            naklady = {}
            for rok in range(zacatek, konec + 1):
                naklad, objem, pokryto, pocet = s.rocni_rozdil(bunky, rok, zeme, jen_s_eurem, podil)
                vsechny = sum(r.get((rok, m), 0.0) for r in celkem for m in range(1, 13)) * podil
                radek = {
                    "rok": rok, "srovnani": nazev, "jen_s_eurem": int(jen_s_eurem),
                    "zemi_ve_srovnani": pocet,
                    f"{sl_celkem}_mld_kc": _r(vsechny / 1e9, 1),
                    f"{sl_bunky}_mld_kc": _r(objem / 1e9, 1),
                    f"{sl_srovnani}_mld_kc": _r(pokryto / 1e9, 1),
                    "rozdil_vazeny_pb": _r(naklad / pokryto * 100 if pokryto else None, 4),
                    "naklad_mld_kc": _r(naklad / 1e9 if pokryto else None, 3),
                }
                for seg in var["segmenty"]:
                    n, _, p, _ = s.rocni_rozdil([b for b in bunky if b["segment"] == seg],
                                                rok, zeme, jen_s_eurem, podil)
                    radek[f"naklad_{seg}_mld_kc"] = _r(n / 1e9 if p else None, 3)
                po_letech.append(radek)
                if s.rok_pokryty(objem, pokryto):
                    naklady[rok] = naklad / 1e9
            for scenar, rok0 in s.SCENARE.items():
                v = {r: n for r, n in naklady.items() if r >= rok0}
                scenare.append({
                    "scenar": scenar, "zacatek": rok0, "konec": konec,
                    "srovnani": nazev, "jen_s_eurem": int(jen_s_eurem),
                    "roku_s_daty": len(v), "roku_bez_dat": konec - rok0 + 1 - len(v),
                    "nominalne_mld_kc": _r(sum(v.values()), 2),
                    "dnesni_hodnota_vynos_mld_kc": _r(s.dnesni_hodnota(v, vynos_cz, konec), 2),
                    "dnesni_hodnota_inflace_mld_kc": _r(s.dnesni_hodnota(v, inflace, konec), 2),
                })
    s.zapis_csv(f"{var['vysledky']}_po_letech.csv", po_letech, list(po_letech[0]))
    s.zapis_csv(f"{var['vysledky']}_scenare.csv", scenare, list(scenare[0]))
    print(f"Kanál 3.3 ({varianta}): roky {zacatek}–{konec}, výsledky ve vysledky/.")


def _r(x, n):
    return None if x is None else round(x, n)


if __name__ == "__main__":
    main()
