"""Kontroly výpočtů: python3 -m unittest discover skripty"""
import csv
import itertools
import json
import math
import os
import tempfile
import unittest
from unittest import mock

import kanal_3_1_konverze as k31
import kanal_3_2_zajisteni as k32
import kanal_3_4_kurzove_riziko as k34
import kanal_3_3_uvery as k33
import kanal_3_5_statni_dluh as k35
import kanal_5_vklady as k5
import naklady_eura as ne
import vyhody_koruny as vk
import vrstva_2 as v2
import synteticka_kontrola as sk
import spolecne as s


class DnesniHodnota(unittest.TestCase):
    def test_uroceni_od_nasledujiciho_roku(self):
        # 100 z roku 2020 úročené 10 % v letech 2021 a 2022, 50 z roku 2022 neúročené
        self.assertAlmostEqual(s.dnesni_hodnota({2020: 100, 2022: 50}, {2021: 10, 2022: 10}, 2022), 171.0)

    def test_chybejici_sazba(self):
        self.assertIsNone(s.dnesni_hodnota({2020: 100}, {2022: 10}, 2022))


class Kanal31a32(unittest.TestCase):
    RADY = {"vyvoz": {2020: 600.0, 2021: 700.0}, "dovoz": {2020: 400.0, 2021: 300.0},
            "cesty": {2021: 20.0}, "partner": {2020: "EA19", 2021: "EA20"},
            "kurz": {2020: 25.0, 2021: 25.0, 2022: 24.0}, "hdp": {2020: 5000.0, 2021: 5000.0}}

    def test_konverze(self):
        r = k31.naklady_po_letech(self.RADY)
        # obrat 1000 mil. EUR × 25 = 25 mld. Kč; střední spread 0,25 %
        self.assertAlmostEqual(r[2021]["obrat_s_eurozonou_mld_kc"], 25.0)
        self.assertAlmostEqual(r[2021]["naklad_firmy_stredni_mld_kc"], 25.0 * 0.0025)
        # cesty 20 mil. EUR × 25 = 0,5 mld. Kč; střední 2,25 %
        self.assertAlmostEqual(r[2021]["naklad_domacnosti_stredni_mld_kc"], 0.5 * 0.0225)
        # bez dat o cestách není součet, náklad firem ano
        self.assertIsNone(r[2020]["naklad_celkem_stredni_mld_kc"])
        self.assertAlmostEqual(r[2020]["naklad_firmy_vysoka_mld_kc"], 25.0 * 0.005)
        self.assertNotIn(2022, r)  # kurz bez obchodu rok nevytvoří

    def test_zajisteni(self):
        r = k32.naklady_po_letech(self.RADY)
        # vývoz 700 mil. EUR × 25 = 17,5 mld. Kč; zajištěno 36 %; přirážka 0,15 %
        self.assertAlmostEqual(r[2021]["zajisteny_vyvoz_stredni_mld_kc"], 17.5 * 0.36)
        self.assertAlmostEqual(r[2021]["naklad_stredni_mld_kc"], 17.5 * 0.36 * 0.0015)

    def test_eurozona_z_dat(self):
        rady = s.obchod_s_eurozonou(False)
        # Eurostat bop_c6_a, CZ, GS kredit: EA19 2004 = 36 648,1; EA20 2024 = 133 595,1 mil. EUR
        self.assertEqual((rady["partner"][2012], rady["partner"][2013]), ("EA19", "EA20"))
        self.assertAlmostEqual(rady["vyvoz"][2004], 36648.1)
        self.assertAlmostEqual(rady["vyvoz"][2024], 133595.1)
        self.assertAlmostEqual(rady["dovoz"][2024], 98171.5)
        # cesty: EA19 od 2008, od 2013 ze stejného agregátu jako obchod (EA20)
        self.assertNotIn(2007, rady["cesty"])
        self.assertAlmostEqual(rady["cesty"][2008], 1813.0)
        self.assertAlmostEqual(rady["cesty"][2013], 2119.5)
        self.assertAlmostEqual(rady["kurz"][2024], 25.12)


class Kanal35(unittest.TestCase):
    def test_emise_z_dat_mf(self):
        emise = k35.emise_statnich_dluhopisu(s.DATA / "mf_vypujcni_pozadavky.html")
        self.assertAlmostEqual(emise[2004], 165.5)               # stará tabulka
        self.assertAlmostEqual(emise[2008], 123.6)               # jen domácí trh (verze 3)
        self.assertAlmostEqual(emise[2019], 280.9)
        vcetne = k35.emise_statnich_dluhopisu(s.DATA / "mf_vypujcni_pozadavky.html", zahranicni=True)
        self.assertAlmostEqual(vcetne[2008], 123.6 + 48.2)       # domácí + zahraniční trh
        self.assertAlmostEqual(vcetne[2004], emise[2004])        # stará tabulka trhy nerozlišuje
        self.assertAlmostEqual(sum(vcetne[r] - emise[r] for r in range(2008, 2013)), 222.5)

    def test_stav_domacich_dluhopisu(self):
        # Struktura a vývoj státního dluhu, domácí SDD ke konci roku, všechny tři tabulky MF
        stav = k35.stav_domacich_dluhopisu(s.DATA / "mf_struktura_statniho_dluhu.html")
        self.assertAlmostEqual(stav[2004], 397.0)                # tabulka 1993–2004
        self.assertAlmostEqual(stav[2008], 735.6)                # tabulka 2005–2011
        self.assertAlmostEqual(stav[2018], 1377.1)               # tabulka 2012–2025
        self.assertAlmostEqual(stav[2019], 1419.2)
        self.assertAlmostEqual(k35.prumerny_stav(stav)[2019], (1377.1 + 1419.2) / 2)

    def test_srovnani_jen_s_eurem(self):
        vynosy = {"SK": {2008: 4.0, 2009: 5.0}, "SI": {2008: 2.0, 2009: 3.0}}
        self.assertEqual(k35.vynos_srovnani(vynosy, ["SK", "SI"], 2008, True), (2.0, 1))
        self.assertEqual(k35.vynos_srovnani(vynosy, ["SK", "SI"], 2008, False), (3.0, 2))


class RozdilSazeb(unittest.TestCase):
    """Společný výpočet kanálů 3.3 a 5: (r_CZ − r_srovnání) × objem po měsících."""

    def bunka(self, sazba_cz, objem, srovnani):
        return {"sazba_cz": {(2010, m): sazba_cz for m in range(1, 13)},
                "objem_cz": {(2010, m): objem for m in range(1, 13)},
                "srovnani": {z: {(2010, m): r for m in range(1, 13)} for z, r in srovnani.items()}}

    def test_nove_obchody(self):
        # 3 % proti 1 % na 100 Kč měsíčně: 12 × 2 Kč
        b = self.bunka(3.0, 100.0, {"SK": 1.0})
        self.assertEqual(s.rocni_rozdil([b], 2010, ["SK"], False, 1), (24.0, 1200.0, 1200.0, 1))

    def test_stav_dvanactina(self):
        # stav 1200 Kč po celý rok, rozdíl 2 pb: 24 Kč za rok
        b = self.bunka(3.0, 1200.0, {"SK": 1.0})
        castka, objem, _, _ = s.rocni_rozdil([b], 2010, ["SK"], False, 1 / 12)
        self.assertAlmostEqual(castka, 24.0)
        self.assertAlmostEqual(objem, 1200.0)

    def test_prumer_zemi_a_jen_s_eurem(self):
        # SK euro od 2009 (2 %), LT až od 2015 (4 %): bez omezení průměr 3 %, jinak jen SK
        b = self.bunka(5.0, 100.0, {"SK": 2.0, "LT": 4.0})
        self.assertAlmostEqual(s.rocni_rozdil([b], 2010, ["SK", "LT"], False, 1)[0], 24.0)
        self.assertAlmostEqual(s.rocni_rozdil([b], 2010, ["SK", "LT"], True, 1)[0], 36.0)

    def test_chybejici_sazba_srovnani(self):
        b = self.bunka(3.0, 100.0, {"SK": 1.0})
        del b["srovnani"]["SK"][(2010, 5)]
        castka, objem, pokryto, _ = s.rocni_rozdil([b], 2010, ["SK"], False, 1)
        self.assertEqual((castka, objem, pokryto), (22.0, 1200.0, 1100.0))

    def test_pokryti_roku(self):
        self.assertTrue(s.rok_pokryty(100.0, 95.0))
        self.assertFalse(s.rok_pokryty(100.0, 94.9))
        self.assertFalse(s.rok_pokryty(0.0, 0.0))

    def test_posledni_uplny_rok(self):
        rada = {(2024, m): 1.0 for m in range(1, 13)}
        rada.update({(2025, m): 1.0 for m in range(1, 10)})
        self.assertEqual(s.posledni_uplny_rok([rada]), 2024)


class Stahovani(unittest.TestCase):
    def test_klic_neni_v_chybe(self):
        tajne = "TESTKLIC123"
        with mock.patch.dict(os.environ, {"TEST_KLIC": tajne}):
            with self.assertRaises(SystemExit) as e:
                s.stahni(f"http://127.0.0.1:9/?api_key={s.MISTO_KLICE}", "TEST_KLIC")
        self.assertNotIn(tajne, str(e.exception))

    def test_arad_csv(self):
        with tempfile.TemporaryDirectory() as d:
            cesta = os.path.join(d, "a.csv")
            with open(cesta, "w", encoding="utf-8") as f:
                f.write('indicator_id;snapshot_id;period;value\n"X";;"20190131";1.5\n"X";;"20190228";\n')
            self.assertEqual(s.arad_rady(cesta), {"X": {(2019, 1): 1.5}})


class Kanal34(unittest.TestCase):
    def test_cena_opce_nbs(self):
        # NBS 2006, s. 20: σ 1,6 %, 180 dní, kurz 38 SKK/EUR -> cena opce 0,17 SKK
        self.assertAlmostEqual(38 * k34.cena_opce(0.016, 180), 0.17, places=2)
        # ručně: 2·N(0,05·√(180/365)/2) − 1 ≈ 2 · 0,0175562 · 0,398942 = 0,014008
        self.assertAlmostEqual(k34.cena_opce(0.05, 180), 0.0140071, places=6)

    def test_volatilita(self):
        # střídavě ±ln 1,01, 259 změn (130 kladných): výběrový rozptyl
        # (259·l² − l²/259) / 258, volatilita = odmocnina × √259
        kurz, x = {}, 25.0
        for i in range(260):
            kurz[f"2021-{1 + i // 22:02d}-{1 + i % 22:02d}"] = x
            x *= 1.01 if i % 2 == 0 else 1 / 1.01
        kurz["2020-12-31"] = 50.0  # skok přes přelom roku se do roku 2021 nepočítá
        sigma = k34.volatilita_po_letech(kurz)[2021]
        l = math.log(1.01)
        self.assertAlmostEqual(sigma, math.sqrt((259 * l * l - l * l / 259) / 258 * 259), places=9)

    def test_naklad(self):
        bu = {"G": {2021: (500.0, 300.0)}, "S": {2021: (50.0, 80.0)},
              "D1": {2021: (1.0, 1.0)}, "IN2": {2021: (10.0, 20.0)}}
        rady = {"kurz": {2021: 25.0}, "hdp": {2021: 5000.0}}
        r = k34.naklady_po_letech(bu, {2021: "EA20"}, {2021: 0.05}, rady)[2021]
        # |200| + |−30| + 0 + |−10| = 240 mil. EUR × 25 = 6 mld. Kč
        self.assertAlmostEqual(r["expozice_mld_kc"], 6.0)
        self.assertAlmostEqual(r["expozice_saldo_bu_mld_kc"], 4.0)
        cena = k34.cena_opce(0.05, 180)
        self.assertAlmostEqual(r["naklad_stredni_mld_kc"], 6.0 * (1 - 0.36) * 0.5 * cena)
        # nízký náklad bere vysoký podíl zajištění (0,45) a 90 dní
        self.assertAlmostEqual(r["naklad_nizka_mld_kc"], 6.0 * 0.55 * 0.5 * k34.cena_opce(0.05, 90))

    def test_z_dat_2020(self):
        # nezávislý přepočet 24. 12. 2026: expozice 721,92 mld. Kč, σ 7,52 %
        bu, partner = k34.bezny_ucet_s_eurozonou(False)
        sigma = k34.volatilita_po_letech(k34.denni_kurz(False))
        r = k34.naklady_po_letech(bu, partner, sigma, s.obchod_s_eurozonou(False))[2020]
        self.assertAlmostEqual(r["expozice_mld_kc"], 721.92, places=1)
        self.assertAlmostEqual(r["volatilita_pct"], 7.52, places=1)


class Kanal33(unittest.TestCase):
    def test_rok_2019_slovensko(self):
        # Ruční přepočet z dat v data/ (skripty/README.md): 10,748 mld. Kč
        bunky, _ = k33.nacti_bunky(
            s.DATA / "cnb_arad_mir_nove_uvery_czk.csv",
            {(z, b[3]): s.DATA / "ecb" / f"MIR.M.{z}.{b[3]}.csv" for b in k33.BUNKY for z in k33.ZEME})
        naklad, _, pokryto, _ = s.rocni_rozdil(bunky, 2019, ["SK"], True, 1)
        self.assertAlmostEqual(naklad / 1e9, 10.748, places=3)
        self.assertAlmostEqual(pokryto / 1e9, 952.3, places=1)


class Kanal33Stav(unittest.TestCase):
    def test_rok_2019_slovensko(self):
        # Ruční přepočet z dat v data/ (skripty/README.md): 19,105 mld. Kč
        bunky, celkem = k33.nacti_bunky(
            s.DATA / "cnb_arad_mir_stavy_uveru_czk.csv",
            {(z, b[3]): s.DATA / "ecb" / f"MIR.M.{z}.{b[3]}.csv" for b in k33.BUNKY_STAV for z in k33.ZEME},
            "stav")
        naklad, objem, pokryto, _ = s.rocni_rozdil(bunky, 2019, ["SK"], True, k33.STAV)
        self.assertAlmostEqual(naklad / 1e9, 19.105, places=3)
        self.assertAlmostEqual(objem / 1e9, 2463.7, places=1)
        self.assertEqual(objem, pokryto)
        bydleni, _, _, _ = s.rocni_rozdil([b for b in bunky if b["segment"] == "domacnosti_bydleni"],
                                          2019, ["SK"], True, k33.STAV)
        self.assertAlmostEqual(bydleni / 1e9, 9.027, places=3)


class Kanal5(unittest.TestCase):
    def test_rok_2023_slovensko(self):
        # Ruční přepočet z dat v data/ (skripty/README.md): výhoda 83,919 mld. Kč
        bunky, _ = k5.nacti_bunky(
            s.DATA / "cnb_arad_mir_stavy_vkladu_czk.csv",
            {(z, b[3]): s.DATA / "ecb" / f"MIR.M.{z}.{b[3]}.csv" for b in k5.BUNKY for z in k5.ZEME})
        vyhoda, objem, pokryto, _ = s.rocni_rozdil(bunky, 2023, ["SK"], True, k5.STAV)
        self.assertAlmostEqual(vyhoda / 1e9, 83.919, places=3)
        self.assertAlmostEqual(objem / 1e9, 4495.1, places=1)
        self.assertEqual(objem, pokryto)



class NakladyEura(unittest.TestCase):
    # HDP na obyvatele: ČR 80 % průměru EU (bez korekce), 70 % (s korekcí)
    BEZ = {"CZ": {2018: 80.0}, "EU27_2020": {2018: 100.0}}
    S_KOREKCI = {"CZ": {2018: 70.0}, "EU27_2020": {2018: 100.0}}

    def test_klic_bez_korekce(self):
        k = ne.klic_esm(2019, self.BEZ, {})
        self.assertFalse(k["korekce"])
        # splacený kapitál ESM × klíč ČNB / součet klíčů ECB všech 21 členů, nezávisle na roce
        plny = 81677.1 * 1.9623 / 82.7464
        self.assertAlmostEqual(k["splaceny_mil_eur"], plny, places=6)
        self.assertAlmostEqual(ne.klic_esm(2026, self.BEZ | {"CZ": {2025: 80.0}, "EU27_2020": {2025: 100.0}},
                                           {})["splaceny_mil_eur"], plny, places=6)
        # MF a ČNB 2025 (s1_o026): 49,1 mld. Kč při 25,2 Kč/EUR
        self.assertAlmostEqual(plny / (49.1e3 / 25.2), 1.0, delta=0.01)
        # upsaný kapitál: celkový závazek 429,8 mld. Kč (s1_o027)
        self.assertAlmostEqual(k["upsany_plny_mil_eur"] / (429.8e3 / 25.2), 1.0, delta=0.01)
        # přesně 75 % korekci nezakládá (čl. 42: „less than 75 %“)
        hranice = {"CZ": {2018: 75.0}, "EU27_2020": {2018: 100.0}}
        self.assertFalse(ne.klic_esm(2019, hranice, {})["korekce"])

    def test_klic_s_korekci(self):
        # členové ESM v roce 2019: všichni kromě HR a BG; HND každého člena 100, ČR 50
        clenove = [z for z, r in ne.EURO_ROK.items() if r <= 2019]
        self.assertEqual(len(clenove), 19)
        hnd = {z: {2018: 100.0} for z in clenove} | {"CZ": {2018: 50.0}}
        k = ne.klic_esm(2019, self.S_KOREKCI, hnd)
        self.assertTrue(k["korekce"])
        w = sum(ne.KLIC_ECB[z] for z in clenove)
        podil_ecb = 1.9623 / (w + 1.9623) * 100
        podil_hnd = 50 / 1950 * 100
        klic = 0.25 * round(podil_ecb, 4) + 0.75 * round(podil_hnd, 4)
        self.assertAlmostEqual(k["klic_pct"], klic, places=9)
        splaceny_clenu = 81677.1 * w / 82.7464
        self.assertAlmostEqual(k["splaceny_mil_eur"], splaceny_clenu * klic / (100 - klic), places=6)
        self.assertAlmostEqual(k["splaceny_plny_mil_eur"], 81677.1 * 1.9623 / 82.7464, places=6)

    def test_splatky(self):
        k = {"rok_vstupu_esm": 2012, "korekce": True, "splaceny_mil_eur": 100.0, "splaceny_plny_mil_eur": 130.0}
        p = ne.splatky_esm(2009, k)
        self.assertEqual(p, {2012: 20.0, 2013: 20.0, 2014: 20.0, 2015: 20.0, 2016: 20.0, 2021: 30.0})
        # doplatek v roce, kdy se platí i splátka, se přičte
        self.assertAlmostEqual(ne.splatky_esm(2004, k)[2016], 50.0)
        self.assertNotIn(2021, ne.splatky_esm(2009, k | {"korekce": False}))

    def test_konverzni_kurzy(self):
        kurzy = {(2007, 1, 2): 28.0, (2007, 12, 28): 26.0, (2008, 1, 2): 26.0,
                 (2008, 12, 30): 26.6, (2008, 12, 31): 26.93, (2009, 1, 2): 27.0}
        k = ne.konverzni_kurzy(kurzy, 2009)
        self.assertAlmostEqual(k["K1"], 26.93)
        self.assertAlmostEqual(k["K2"], (28.0 + 26.0 + 26.0 + 26.6 + 26.93) / 5)

    def test_ceny_pb(self):
        # středy: SI 0,3, SK 0,15, EE 0,25, LV 0,165, LT 0,075, HR 0,12
        p = ne.ceny_pb()
        self.assertAlmostEqual(p["nizka"], 0.075)
        self.assertAlmostEqual(p["stredni"], (0.15 + 0.165) / 2)
        self.assertAlmostEqual(p["vysoka"], 0.3)

    def test_vypocet(self):
        kurzy_k = {sc: {"K1": 25.0} for sc in s.SCENARE}
        roky = range(2003, 2026)
        hdp = {r: 1000e3 for r in roky}          # mil. Kč -> 1000 mld. Kč
        spotreba = {r: 500e3 for r in roky}
        pc = {"CZ": {r: 80.0 for r in roky}, "EU27_2020": {r: 100.0 for r in roky}}
        vynos = {r: 4.0 for r in roky}
        _, rr = ne.vypocet(2025, kurzy_k, hdp, spotreba, pc, {}, vynos)
        d = [r for r in rr if r["scenar"] == "D"]
        self.assertEqual([r["rok"] for r in d], list(range(2019, 2026)))
        splatka = 81677.1 * 1.9623 / 82.7464 / 5 * 25.0 / 1e3
        self.assertAlmostEqual(d[0]["esm_splatka_mld_kc"], splatka)
        self.assertEqual(d[5]["esm_splatka_mld_kc"], 0.0)
        # alternativní náklad z kapitálu splaceného do konce předchozího roku
        self.assertEqual(d[0]["esm_alternativni_naklad_mld_kc"], 0.0)
        self.assertAlmostEqual(d[2]["esm_alternativni_naklad_mld_kc"], 2 * splatka * 0.04)
        # přechod a ceny jen v roce přijetí eura
        self.assertAlmostEqual(d[0]["prechod_stredni_mld_kc"], 1000 * 0.0055)
        self.assertAlmostEqual(d[0]["ceny_vysoka_mld_kc"], 500 * 0.003)
        self.assertEqual(d[1]["prechod_stredni_mld_kc"], 0.0)

    def test_z_dat(self):
        # nezávislý přepočet 24. 12. 2026 z JSON Eurostatu: scénář D, rok testu 2018,
        # HDP na obyvatele 66,07 % EU, podíl HND 1,6773 %, klíč 1,8483 %
        hdp_na_obyv, hnd, _ = ne.eurostat_data(False)
        k = ne.klic_esm(2019, hdp_na_obyv, hnd)
        self.assertTrue(k["korekce"])
        self.assertAlmostEqual(k["hdp_na_obyv_pct_eu"], 66.07, places=1)
        self.assertAlmostEqual(k["klic_pct"], 1.8483, places=4)


class VyhodyKoruny(unittest.TestCase):
    def test_cislo(self):
        self.assertEqual(vk.cislo("\u2212243 243"), -243243.0)
        self.assertEqual(vk.cislo("1 790"), 1790.0)
        self.assertEqual(vk.cislo("16,9"), 16.9)

    def test_okna_z_odhadu(self):
        # Ruční součet salda kurzových rozdílů z Ročních zpráv ČNB 2013–2017.
        radky = {r["okno"]: r for r in vk.souhrn(vk.nacti())}
        self.assertEqual(radky["zavazek"]["kurzove_rozdily_mil_kc"],
                         46626 + 42815 - 17480 + 22864 - 270981)
        self.assertEqual(radky["exit"]["hospodarsky_vysledek_mil_kc"], -243243)

    def test_chybejici_rok(self):
        data = {"kurzove_rozdily": {2013: (1.0, "x")}, "hospodarsky_vysledek": {2013: (1.0, "y")}}
        with self.assertRaises(ValueError):
            vk.souhrn(data)


class Vrstva2(unittest.TestCase):
    def test_vsechny_radky_zarazene(self):
        skupiny = v2.zatrid(v2.nacti(v2.ODHADY))
        pocet = sum(1 for r in v2.nacti(v2.ODHADY) if r["kanal"] == "8")
        self.assertEqual(sum(len(v) for v in skupiny.values()), pocet)

    def test_nezarazeny_radek(self):
        radky = v2.nacti(v2.ODHADY) + [{"id": "x_novy", "kanal": "8"}]
        with self.assertRaises(ValueError):
            v2.zatrid(radky)

    def test_rozsah_cesko(self):
        # Ručně z odhady.csv: ÚV 2014 0,7 a 2; NERV 1; Semerák a Švejnar 0,9 až 3,2.
        skupiny = v2.zatrid(v2.nacti(v2.ODHADY))
        self.assertEqual(v2.rozsah(skupiny["cz_uroven"]), (0.7, 3.2, 11))
        self.assertIsNone(v2.cislo("1,5–2,5"))
        self.assertEqual(v2.cislo("8,6"), 8.6)


class SyntetickaKontrola(unittest.TestCase):
    @staticmethod
    def presne_vahy(cil, darci):
        """Nezávislé řešení: projde všechny podmnožiny dárců, na každé vyřeší
        nejmenší čtverce s podmínkou součtu 1 (soustava KKT) a vezme nejlepší
        nezáporné řešení."""
        J = len(darci)
        nejlepsi = (math.inf, None)
        for n in range(1, J + 1):
            for S in itertools.combinations(range(J), n):
                # [2 G_S  1; 1' 0] [w; mu] = [2 c_S; 1]
                A = [[2 * sum(darci[i][t] * darci[k][t] for t in range(len(cil))) for k in S] + [1.0]
                     for i in S] + [[1.0] * n + [0.0]]
                b = [2 * sum(darci[i][t] * cil[t] for t in range(len(cil))) for i in S] + [1.0]
                m = len(b)
                M = [radek[:] + [bi] for radek, bi in zip(A, b)]
                try:
                    for k in range(m):
                        piv = max(range(k, m), key=lambda r: abs(M[r][k]))
                        if abs(M[piv][k]) < 1e-12:
                            raise ZeroDivisionError
                        M[k], M[piv] = M[piv], M[k]
                        for r in range(m):
                            if r != k:
                                f = M[r][k] / M[k][k]
                                M[r] = [x - f * y for x, y in zip(M[r], M[k])]
                    x = [M[r][m] / M[r][r] for r in range(m)]
                except ZeroDivisionError:
                    continue
                w = [0.0] * J
                for i, wi in zip(S, x[:n]):
                    w[i] = wi
                if min(w) < -1e-9:
                    continue
                f = sum((cil[t] - sum(w[j] * darci[j][t] for j in range(J))) ** 2 for t in range(len(cil)))
                if f < nejlepsi[0]:
                    nejlepsi = (f, w)
        return nejlepsi[1]

    def test_projekce(self):
        self.assertEqual(sk.projekce_na_simplex([0.2, 0.3, 0.5]), [0.2, 0.3, 0.5])
        self.assertEqual(sk.projekce_na_simplex([5.0, 0.0, 0.0]), [1.0, 0.0, 0.0])
        w = sk.projekce_na_simplex([0.9, 0.9, -3.0])
        self.assertAlmostEqual(w[0], 0.5)
        self.assertAlmostEqual(w[2], 0.0)

    def test_konvexni_kombinace(self):
        d1, d2, d3 = [10.0, 12.0, 15.0, 13.0], [20.0, 18.0, 25.0, 30.0], [5.0, 40.0, 1.0, 7.0]
        cil = [0.3 * a + 0.7 * b for a, b in zip(d1, d2)]
        w, mezera = sk.vahy(cil, [d1, d2, d3])
        for skutecna, ocekavana in zip(w, [0.3, 0.7, 0.0]):
            self.assertAlmostEqual(skutecna, ocekavana, places=6)
        self.assertLess(mezera, 1e-9)

    def test_mimo_obal(self):
        # Cíl nad všemi dárci: celá váha na nejvyšším dárci.
        w, _ = sk.vahy([100.0, 110.0], [[10.0, 11.0], [50.0, 55.0]])
        self.assertAlmostEqual(w[1], 1.0, places=6)

    def test_zasazeni(self):
        self.assertEqual(sk.prvni_cely_rok_erm2("SK"), 2006)
        self.assertEqual(sk.prvni_cely_rok_erm2("DK"), 1999)
        self.assertTrue(sk.zasazena("HR", 2020))
        self.assertFalse(sk.zasazena("HR", 2019))
        self.assertTrue(sk.zasazena("BG", 2025))
        self.assertFalse(sk.zasazena("CZ", 2025))

    def test_p_hodnota(self):
        rady = {z: {r: v for r, v in zip(range(2000, 2006), hodnoty)} for z, hodnoty in {
            "L": [10, 11, 12, 13, 20, 22], "A": [9, 10, 11, 12, 13, 14],
            "B": [11, 12, 13, 14, 15, 16], "C": [10, 11.5, 12, 13.5, 14, 15]}.items()}
        v = sk.synteticka_kontrola(rady, "L", ["A", "B", "C"], 2004, 2005, 2000)
        p, pomery = sk.placebo(rady, v)
        ocekavane = (1 + sum(1 for x in pomery.values() if x >= v["pomer_rmspe"])) / 4
        self.assertEqual(p, ocekavane)
        self.assertEqual(p, 0.25)  # léčená země má po roce 2004 zdaleka největší skok

    def test_nezavisly_prepocet_slovenska(self):
        # Řady vlastním čtením JSON-stat (ne spolecne.eurostat_rada), váhy
        # výčtem podmnožin (ne FISTA), hlavní specifikace pro Slovensko.
        d = json.loads((s.DATA / "eurostat_nama_10_pc_pps_clv.json").read_text(encoding="utf-8"))
        self.assertEqual(d["id"], ["freq", "unit", "na_item", "geo", "time"])
        n_unit, n_geo, n_time = d["size"][1], d["size"][3], d["size"][4]
        ix = {k: d["dimension"][k]["category"]["index"] for k in ("unit", "geo", "time")}

        def hodnota(unit, geo, rok):
            i = (ix["unit"][unit] * n_geo + ix["geo"][geo]) * n_time + ix["time"][str(rok)]
            return d["value"][str(i)]

        def rada(geo, rok):
            return hodnota("CP_PPS_EU27_2020_HAB", geo, 2015) * hodnota("CLV_I15_HAB", geo, rok) / 100

        self.assertEqual(n_unit, 3)
        darci = ["BG", "CZ", "HR", "HU", "PL", "RO"]
        pred = range(1995, 2009)
        w = self.presne_vahy([rada("SK", r) for r in pred], [[rada(z, r) for r in pred] for z in darci])
        po = range(2009, 2020)
        mezery = [100 * (rada("SK", r) / sum(wi * rada(z, r) for wi, z in zip(w, darci)) - 1) for r in po]
        prumer = sum(mezery) / len(mezery)

        cesta = s.DATA / "eurostat_nama_10_pc_pps_clv.json"
        v = sk.synteticka_kontrola(sk.rady_hdp(cesta, ["SK"] + darci), "SK", darci, 2009, 2019)
        for a, b in zip(v["vahy"], w):
            self.assertAlmostEqual(a, b, places=4)
        self.assertAlmostEqual(v["prumer_mezery_po_pct"], prumer, places=3)
        # Výsledek ve vysledky/ odpovídá přepočtu.
        with (s.VYSLEDKY / "synteticka_kontrola_souhrn.csv").open(encoding="utf-8", newline="") as f:
            radek = next(r for r in csv.DictReader(f) if r["specifikace"] == "hlavni" and r["zeme"] == "SK")
        self.assertAlmostEqual(float(radek["prumer_mezery_po_pct"]), prumer, places=2)


if __name__ == "__main__":
    unittest.main()
