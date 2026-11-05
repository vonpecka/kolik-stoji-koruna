"""Kanál 5: úroky z korunových vkladů (METODIKA.md § 5, výhoda koruny).

Výhoda v roce t = Σ přes měsíce a buňky (sazba ČR − sazba srovnání)
× stav korunových vkladů v ČR na konci měsíce / 12. Buňka je druh vkladu
a sektor, ve kterém statistika úrokových sazeb MFI (MIR) ČNB i ECB vykazuje
sazbu ze stavů vkladů podle stejné metodiky.

Znaménko: kladné číslo je VÝHODA koruny (vkladatelé v ČR dostali víc než
ve srovnávacích zemích); ve vrstvě 1 se odečítá. Záporné číslo znamená, že
vkladatelé v ČR dostali méně, tedy náklad koruny.

Česká strana: ČNB ARAD, statistika úrokových sazeb, stavy obchodů, vklady
v CZK (sazba i objem). Srovnávací země: ECB, dataset MIR, sazby ze stavů
vkladů v eurech. Varianty srovnání a jen_s_eurem jako u kanálu 3.5.
"""
import sys

import spolecne as s

# Buňky: (segment, popis, kód ARAD bez prefixu sazby/objemu, klíč ECB bez země).
# Kód ARAD: sektor (3 domácnosti + NISD, 2 nefinanční podniky, 6 nefinanční
# sektory), druh vkladu, měna, splatnost (1 celkem, 6 do 2 let, 7 nad 2 roky).
# Klíč ECB: B (vykazující sektor), položka, splatnost, R (sazba), A, protistrana,
# EUR, pokrytí (N u jednodenních vkladů a vkladů s výpovědní lhůtou, kde
# nové obchody = stav; O stav u vkladů s dohodnutou splatností).
ARAD_PREFIX = "SMIRSTOBVKM"
BUNKY = [
    ("domacnosti_jednodenni", "domácnosti, jednodenní", "302CZK1", "B.L21.A.R.A.2250.EUR.N"),
    ("domacnosti_splatnost", "domácnosti, s dohodnutou splatností do 2 let", "306CZK6", "B.L22.L.R.A.2250.EUR.O"),
    ("domacnosti_splatnost", "domácnosti, s dohodnutou splatností nad 2 roky", "306CZK7", "B.L22.H.R.A.2250.EUR.O"),
    ("podniky_jednodenni", "podniky, jednodenní", "202CZK1", "B.L21.A.R.A.2240.EUR.N"),
    ("podniky_splatnost", "podniky, s dohodnutou splatností do 2 let", "206CZK6", "B.L22.L.R.A.2240.EUR.O"),
    ("podniky_splatnost", "podniky, s dohodnutou splatností nad 2 roky", "206CZK7", "B.L22.H.R.A.2240.EUR.O"),
    ("vypovedni_lhuta", "domácnosti a podniky, s výpovědní lhůtou", "607CZK1", "B.L23.D.R.A.2250.EUR.N"),
]
SEGMENTY = list(dict.fromkeys(b[0] for b in BUNKY))
# Kontrola pokrytí: korunové vklady celkem (bez rep) podle ARAD.
CELKEM = ["301CZK1", "201CZK1"]
ZEME = sorted(s.EURO_OD)
STAV = 1 / 12  # měsíční stav nese úrok za dvanáctinu roku


def stahni_zdroje(stahnout):
    kody = ([f"{ARAD_PREFIX}{t}{b[2]}" for b in BUNKY for t in ("IRS", "OBJ")]
            + [f"{ARAD_PREFIX}OBJ{k}" for k in CELKEM])
    arad = s.arad_zdroj(
        "cnb_arad_mir_stavy_vkladu_czk",
        "Statistika úrokových sazeb MFI, stavy obchodů, vklady v CZK: sazby (% p.a.) a stavy (Kč) podle druhu vkladu",
        kody, "cnb_arad_mir_stavy_vkladu_czk.csv", stahnout)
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
            vyhody = {}
            for rok in range(zacatek, konec + 1):
                vyhoda, objem, pokryto, pocet = s.rocni_rozdil(bunky, rok, zeme, jen_s_eurem, STAV)
                vsechny = sum(r.get((rok, m), 0.0) for r in celkem for m in range(1, 13)) * STAV
                radek = {
                    "rok": rok, "srovnani": nazev, "jen_s_eurem": int(jen_s_eurem),
                    "zemi_ve_srovnani": pocet,
                    "prumerny_stav_vkladu_celkem_mld_kc": _r(vsechny / 1e9, 1),
                    "prumerny_stav_v_bunkach_mld_kc": _r(objem / 1e9, 1),
                    "prumerny_stav_se_srovnanim_mld_kc": _r(pokryto / 1e9, 1),
                    "rozdil_vazeny_pb": _r(vyhoda / pokryto * 100 if pokryto else None, 4),
                    "vyhoda_mld_kc": _r(vyhoda / 1e9 if pokryto else None, 3),
                }
                for seg in SEGMENTY:
                    v, _, p, _ = s.rocni_rozdil([b for b in bunky if b["segment"] == seg],
                                                rok, zeme, jen_s_eurem, STAV)
                    radek[f"vyhoda_{seg}_mld_kc"] = _r(v / 1e9 if p else None, 3)
                po_letech.append(radek)
                if s.rok_pokryty(objem, pokryto):
                    vyhody[rok] = vyhoda / 1e9
            for scenar, rok0 in s.SCENARE.items():
                v = {r: n for r, n in vyhody.items() if r >= rok0}
                scenare.append({
                    "scenar": scenar, "zacatek": rok0, "konec": konec,
                    "srovnani": nazev, "jen_s_eurem": int(jen_s_eurem),
                    "roku_s_daty": len(v), "roku_bez_dat": konec - rok0 + 1 - len(v),
                    "vyhoda_nominalne_mld_kc": _r(sum(v.values()), 2),
                    "vyhoda_dnesni_hodnota_vynos_mld_kc": _r(s.dnesni_hodnota(v, vynos_cz, konec), 2),
                    "vyhoda_dnesni_hodnota_inflace_mld_kc": _r(s.dnesni_hodnota(v, inflace, konec), 2),
                })
    s.zapis_csv("kanal_5_vklady_po_letech.csv", po_letech, list(po_letech[0]))
    s.zapis_csv("kanal_5_vklady_scenare.csv", scenare, list(scenare[0]))
    print(f"Kanál 5 (vklady): roky {zacatek}–{konec}, výsledky ve vysledky/.")


def _r(x, n):
    return None if x is None else round(x, n)


if __name__ == "__main__":
    main()
