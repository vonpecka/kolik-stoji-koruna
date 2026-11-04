"""Kontroly výpočtů: python3 -m unittest discover skripty"""
import unittest

import kanal_3_5_statni_dluh as k35
import spolecne as s


class DnesniHodnota(unittest.TestCase):
    def test_uroceni_od_nasledujiciho_roku(self):
        # 100 z roku 2020 úročené 10 % v letech 2021 a 2022, 50 z roku 2022 neúročené
        self.assertAlmostEqual(s.dnesni_hodnota({2020: 100, 2022: 50}, {2021: 10, 2022: 10}, 2022), 171.0)

    def test_chybejici_sazba(self):
        self.assertIsNone(s.dnesni_hodnota({2020: 100}, {2022: 10}, 2022))


class Kanal35(unittest.TestCase):
    def test_emise_z_dat_mf(self):
        emise = k35.emise_statnich_dluhopisu(s.DATA / "mf_vypujcni_pozadavky.html")
        self.assertAlmostEqual(emise[2004], 165.5)               # stará tabulka
        self.assertAlmostEqual(emise[2008], 123.6 + 48.2)        # domácí + zahraniční trh
        self.assertAlmostEqual(emise[2019], 280.9)

    def test_srovnani_jen_s_eurem(self):
        vynosy = {"SK": {2008: 4.0, 2009: 5.0}, "SI": {2008: 2.0, 2009: 3.0}}
        self.assertEqual(k35.vynos_srovnani(vynosy, ["SK", "SI"], 2008, True), (2.0, 1))
        self.assertEqual(k35.vynos_srovnani(vynosy, ["SK", "SI"], 2008, False), (3.0, 2))


if __name__ == "__main__":
    unittest.main()
