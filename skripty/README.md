# Skripty

Každé číslo studie vzniká některým ze skriptů v tomto adresáři z dat
v `data/` (METODIKA.md § 9). Potřebují jen Python 3.9 nebo novější, bez
dalších knihoven.

```bash
python3 skripty/spust.py              # přepočítá výsledky z dat v data/
python3 skripty/spust.py --stahnout   # nejdřív znovu stáhne zdroje a přepíše manifest
python3 -m unittest discover skripty  # kontroly výpočtů
```

Bez `--stahnout` skript ověří, že otisk SHA-256 každého souboru v `data/`
odpovídá `zdroje/manifest.csv`, a při neshodě skončí chybou.

| Skript | Kanál | Výsledky |
|---|---|---|
| `kanal_3_5_statni_dluh.py` | § 3.5 úroky ze státního dluhu | `vysledky/kanal_3_5_statni_dluh_*.csv` |

## Kanál 3.5: sloupce výsledků

`kanal_3_5_statni_dluh_po_letech.csv`: rok, srovnání (`SK`, `skupina`,
`skupina_bez_pobalti`), `jen_s_eurem` (1 = ve srovnání jsou jen země v letech,
kdy používaly euro), výnosy v %, rozdíl v procentních bodech, hrubá emise
státních dluhopisů a náklad v mld. Kč. Kladný náklad je náklad koruny,
záporný výhoda koruny.

`kanal_3_5_statni_dluh_scenare.csv`: součet za scénáře A–D nominálně
a v hodnotě ke konci posledního roku s daty, převedený výnosem 10letých
dluhopisů ČR a inflací (HICP), METODIKA.md § 7.
