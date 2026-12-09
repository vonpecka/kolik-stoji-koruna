# Zdroje

## `manifest.csv`

Každý zdroj, ze kterého studie bere data nebo odhad (METODIKA.md § 9).

| Sloupec | Obsah |
|---|---|
| `id` | identifikátor; zdroje rešerše mají předponu podle skupiny (`s1_` až `s4_`) |
| `popis`, `vydavatel`, `url`, `rok` | co to je, kdo to vydal, odkud se to stáhlo, rok vydání |
| `soubor` | kopie v repozitáři (`data/` pro data, `zdroje/archiv/` pro dokumenty); prázdné, pokud dílo kopírovat nesmíme |
| `sha256` | otisk staženého souboru, i když kopie v repozitáři není |
| `stazeno` | datum stažení |
| `archiv` | existující snímek v archive.org, pokud je |
| `licence` | `uredni_dilo` (§ 3 zákona č. 121/2000 Sb.), `cc-by-4.0`, `eu-2011-833` (opakované použití dokumentů Komise), `volne-s-uvedenim-zdroje`, `nekomercni` (šíření jen k nekomerčním účelům), `chranene`, `nejiste` |
| `skupina` | `data` (vstup skriptů) nebo skupina rešerše: 1 vláda a centrální banky, 2 akademické studie, 3 noví členové eurozóny, 4 podnikatelská data |
| `licence_pozn` | doslovná licenční doložka nebo odkaz na podmínky |

Do `zdroje/archiv/` jdou jen úřední díla a díla s licencí, která šíření
dovoluje. U ostatních je v manifestu adresa a otisk.

## `odhady.csv`

Číselné údaje převzaté z literatury, jeden řádek na údaj.

| Sloupec | Obsah |
|---|---|
| `id`, `zdroj_id` | identifikátor údaje a zdroje z manifestu |
| `kanal` | kanál podle METODIKA.md (`3.1`–`3.6`, `5-…` výhody koruny a náklady eura, `8` vrstva 2, `kontext`, `jine`) |
| `zeme`, `obdobi` | na co se údaj vztahuje |
| `hodnota`, `jednotka` | údaj tak, jak ho uvádí zdroj (rozpětí i slovní údaj zůstávají v původním znění, desetinná čárka), nebo `nenalezeno` |
| `metodika` | jak zdroj k údaji došel |
| `stranka` | strana v PDF; kde se liší od tištěné, je uvedena i ta |
| `citace` | krátká doslovná citace ze zdroje |
| `poznamka` | výhrady; u `nenalezeno` co jsme prošli |

Údaj, který se nenašel, je `nenalezeno`. Nenahrazujeme ho podobným zdrojem.

## Žádosti o informace

Data, která nejsou veřejná, žádáme podle zákona č. 106/1999 Sb.,
o svobodném přístupu k informacím. Text žádosti je v repozitáři, odpověď
přidáme do manifestu jako zdroj.

| Žádost | Kanál | Stav |
|---|---|---|
| [`zadost-mf-kurzove-rozdily.md`](zadost-mf-kurzove-rozdily.md): kurzové rozdíly Národního fondu 2004–2025, Ministerstvo financí | 3.6 | návrh textu, zatím nepodáno |
