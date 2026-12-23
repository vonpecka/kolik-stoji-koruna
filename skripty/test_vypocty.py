"""Kontroly výpočtů: python3 -m unittest discover skripty"""
import os
import tempfile
import unittest
from unittest import mock

import kanal_3_1_konverze as k31
import kanal_3_2_zajisteni as k32
import kanal_3_3_uvery as k33
import kanal_3_5_statni_dluh as k35
import kanal_5_vklady as k5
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


if __name__ == "__main__":
    unittest.main()
