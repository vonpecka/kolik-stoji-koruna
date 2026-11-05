"""Kanál 3.3: úroky z nových úvěrů firem a domácností (METODIKA.md § 3.3).

Náklad v roce t = Σ přes měsíce a buňky (sazba ČR − sazba srovnání)
× objem nových korunových úvěrů v ČR v měsíci. Buňka je druh úvěru a doba
fixace sazby, ve které statistika úrokových sazeb MFI (MIR) ČNB i ECB
vykazuje sazbu z nových obchodů podle stejné metodiky. Kladné číslo je
náklad koruny, záporné výhoda koruny.

Česká strana: ČNB ARAD, statistika úrokových sazeb, nové obchody, úvěry
v CZK (sazba i objem). Srovnávací země: ECB, dataset MIR, sazby z nových
obchodů v eurech. Srovnání v letech, kdy srovnávací země euro ještě neměla,
počítáme ve dvou variantách (sloupec jen_s_eurem), jako u kanálu 3.5.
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
ZEME = sorted(s.EURO_OD)


def stahni_zdroje(stahnout):
    kody = ([f"{ARAD_PREFIX}{t}{b[2]}" for b in BUNKY for t in ("IRS", "OBJ")]
            + [f"{ARAD_PREFIX}OBJ{k}" for k in CELKEM])
    arad = s.arad_zdroj(
        "cnb_arad_mir_nove_uvery_czk",
        "Statistika úrokových sazeb MFI, nové obchody, úvěry v CZK: sazby (% p.a.) a objemy (Kč) podle druhu a fixace",
        kody, "cnb_arad_mir_nove_uvery_czk.csv", stahnout)
    ecb = {(z, b[3]): s.ecb_zdroj("MIR", f"M.{z}.{b[3]}", stahnout) for b in BUNKY for z in ZEME}
    return arad, ecb


def nacti_bunky(cesta_arad, cesty_ecb):
    arad = s.arad_rady(cesta_arad)
    bunky = []
    for segment, popis, kod, klic in BUNKY:
        bunky.append({
            "segment": segment, "popis": popis,
            "sazba_cz": arad[f"{ARAD_PREFIX}IRS{kod}"],
            "objem_cz": arad[f"{ARAD_PREFIX}OBJ{kod}"],
            "srovnani": {z: s.ecb_rada(cesty_ecb[(z, klic)]) for z in ZEME},
        })
    celkem = [arad[f"{ARAD_PREFIX}OBJ{k}"] for k in CELKEM]
    return bunky, celkem


def main():
    stahnout = "--stahnout" in sys.argv
    cesta_arad, cesty_ecb = stahni_zdroje(stahnout)
    _, vynos_cz, inflace = s.vynos_a_inflace_cz(stahnout)
    bunky, celkem = nacti_bunky(cesta_arad, cesty_ecb)

    zacatek = min(s.SCENARE.values())
    konec = s.posledni_uplny_rok([b[k] for b in bunky for k in ("sazba_cz", "objem_cz")])
    po_letech, scenare = [], []
    for nazev, zeme in s.SROVNANI.items():
        for jen_s_eurem in (False, True):
            naklady = {}
            for rok in range(zacatek, konec + 1):
                naklad, objem, pokryto, pocet = s.rocni_rozdil(bunky, rok, zeme, jen_s_eurem, 1)
                vsechny = sum(r.get((rok, m), 0.0) for r in celkem for m in range(1, 13))
                radek = {
                    "rok": rok, "srovnani": nazev, "jen_s_eurem": int(jen_s_eurem),
                    "zemi_ve_srovnani": pocet,
                    "objem_nove_uvery_celkem_mld_kc": _r(vsechny / 1e9, 1),
                    "objem_v_bunkach_mld_kc": _r(objem / 1e9, 1),
                    "objem_se_srovnanim_mld_kc": _r(pokryto / 1e9, 1),
                    "rozdil_vazeny_pb": _r(naklad / pokryto * 100 if pokryto else None, 4),
                    "naklad_mld_kc": _r(naklad / 1e9 if pokryto else None, 3),
                }
                for seg in SEGMENTY:
                    n, _, p, _ = s.rocni_rozdil([b for b in bunky if b["segment"] == seg],
                                                rok, zeme, jen_s_eurem, 1)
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
    s.zapis_csv("kanal_3_3_uvery_po_letech.csv", po_letech, list(po_letech[0]))
    s.zapis_csv("kanal_3_3_uvery_scenare.csv", scenare, list(scenare[0]))
    print(f"Kanál 3.3: roky {zacatek}–{konec}, výsledky ve vysledky/.")


def _r(x, n):
    return None if x is None else round(x, n)


if __name__ == "__main__":
    main()
