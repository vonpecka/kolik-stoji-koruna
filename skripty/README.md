# Skripty

Každé číslo studie vzniká některým ze skriptů v tomto adresáři z dat
v `data/` (METODIKA.md § 9). Potřebují jen Python 3.9 nebo novější, bez
dalších knihoven.

```bash
python3 skripty/spust.py              # přepočítá výsledky z dat v data/
python3 skripty/spust.py --stahnout   # nejdřív znovu stáhne zdroje a přepíše manifest
python3 -m unittest discover skripty  # kontroly výpočtů
```

Stažení dat ČNB ARAD potřebuje vlastní API klíč (zdarma po registraci
v aplikaci ARAD) v proměnné prostředí `CNB_ARAD_APIK`. Klíč se do
`data/` ani do manifestu nezapisuje; manifest uvádí adresu s textem
`<vlastní klíč>` místo klíče. Data ECB se stahují po jednotlivých sériích
s přesným klíčem a s pauzou 3,5 s mezi dotazy.

Bez `--stahnout` skript ověří, že otisk SHA-256 každého souboru v `data/`
odpovídá `zdroje/manifest.csv`, a při neshodě skončí chybou.

| Skript | Kanál | Výsledky |
|---|---|---|
| `kanal_3_1_konverze.py` | § 3.1 konverze měn: firmy (obchod s eurozónou) a domácnosti (cesty), tři varianty spreadu | `vysledky/kanal_3_1_konverze_*.csv` |
| `kanal_3_2_zajisteni.py` | § 3.2 kurzové zajištění: zajištěný vývoz do eurozóny × přirážka forwardu, tři varianty | `vysledky/kanal_3_2_zajisteni_*.csv` |
| `kanal_3_4_kurzove_riziko.py` | § 3.4 kurzové riziko nezajištěných firem, NÁVRH podle NBS 2006: čistá salda běžného účtu s eurozónou × cena opce z volatility kurzu, tři varianty | `vysledky/kanal_3_4_kurzove_riziko_*.csv` |
| `kanal_3_3_uvery.py` | § 3.3 úroky z úvěrů firem a domácností: hlavní varianta ze stavu úvěrů, citlivost z nových úvěrů | `vysledky/kanal_3_3_uvery_stav_*.csv` (hlavní), `vysledky/kanal_3_3_uvery_po_letech.csv` a `_scenare.csv` (citlivost) |
| `kanal_3_5_statni_dluh.py` | § 3.5 úroky ze státního dluhu: hlavní varianta ze stavu dluhu, citlivost z hrubé emise | `vysledky/kanal_3_5_statni_dluh_stav_*.csv` (hlavní), `vysledky/kanal_3_5_statni_dluh_po_letech.csv` a `_scenare.csv` (citlivost) |
| `kanal_5_vklady.py` | § 5 úroky z korunových vkladů (výhoda koruny) | `vysledky/kanal_5_vklady_*.csv` |
| `naklady_eura.py` | § 5 náklady, které by přineslo euro, NÁVRH: vklad do ESM, jednorázové náklady přechodu, jednorázový efekt na ceny | `vysledky/naklady_eura_*.csv` |
| `vyhody_koruny.py` | § 5 kurzový závazek ČNB 2013–2017: přehled nákladu intervencí z účetních údajů ČNB (saldo kurzových rozdílů, hospodářský výsledek), NÁVRH | `vysledky/vyhody_koruny_zavazek_*.csv` |
| `vrstva_2.py` | § 8 vrstva 2: převzaté odhady dopadu eura na HDP, roztříděné do skupin, nic nepřepočítává; rozsah publikovaných čísel pro Česko | `vysledky/vrstva_2_hdp.md` |
| `synteticka_kontrola.py` | § 6 test robustnosti, NÁVRH: syntetická kontrola HDP na obyvatele ve stálých PPS pro země, které přijaly euro (SK hlavní), s Českem mezi dárci; placebo v prostoru; citlivosti | `vysledky/synteticka_kontrola_*.csv` |

## Stav přepočtu podle metodiky verze 3

Metodika verze 3 (odpovědi na `DOTAZNIK.md`) mění, co je hlavní varianta
a jaký objem se násobí rozdílem sazeb. Stav k 9. 12. 2026:

| Změna (METODIKA.md) | Stav |
|---|---|
| hlavní varianta srovnání je `jen_s_eurem` = 1, varianta 0 je citlivost (§ 6) | obě varianty jsou ve výsledcích, hlavní je řádek s `jen_s_eurem` = 1 |
| státní dluh jen z korunových dluhopisů, bez emisí na zahraničních trzích (§ 3.5) | hotovo v obou variantách kanálu 3.5 |
| státní dluh: úrok po celou dobu splatnosti, do té doby ze stavu korunového dluhu (§ 3.5) | hotovo ze stavu dluhu (hlavní varianta, viz kanál 3.5 níž); výpočet po jednotlivých emisích podle splatnosti zatím ne, chybí data o emisích podle splatnosti; hrubá emise zůstává jako citlivost |
| úvěry: hlavní varianta ze stavu úvěrů, nové úvěry jako citlivost (§ 3.3) | hotovo, viz kanál 3.3 níž |
| vklady ze stavu (§ 5) | hotovo už od verze 2 |
| u úroků zatím jen hrubý náklad, symetricky (§ 4) | platí, kanály 3.3 a § 5 počítají hrubě |
| evropské fondy: skutečné kurzové rozdíly Národního fondu (§ 3.6) | skript zatím není, data nejsou veřejná; text žádosti Ministerstvu financí je v [`zdroje/zadost-mf-kurzove-rozdily.md`](../zdroje/zadost-mf-kurzove-rozdily.md), žádost zatím nebyla podána |

Otevřené k posouzení:

- Kanál 3.5 ze stavu násobí stav dluhu rozdílem **aktuálních** výnosů
  10letých dluhopisů v daném roce, ne rozdílem sazeb, za které byly
  jednotlivé dluhopisy vydány. Přesnější je výpočet po emisích, na který
  chybí data o emisích podle splatnosti.
- Tabulky MF dělí dluh podle trhu vydání (domácí, zahraniční), ne podle
  měny. Jestli domácí střednědobé a dlouhodobé dluhopisy obsahují i emise
  v eurech, z tabulek nevyplývá.
- Spotřebitelské a ostatní úvěry domácností ze stavu se srovnávají se
  stejnou sazbou ECB (položka A25), ECB je u stavů nerozlišuje.

## Kanál 3.5, hlavní varianta: ze stavu korunového dluhu

**Vzorec.** Náklad v roce t = (výnos 10letých dluhopisů ČR − výnos
srovnání) / 100 × průměrný stav střednědobých a dlouhodobých státních
dluhopisů na domácím trhu v roce t, tj. průměr stavu ke konci roku t−1
a t. Stav je z tabulek Ministerstva financí
[Struktura a vývoj státního dluhu](https://mf.gov.cz/cs/rozpoctova-politika/rizeni-statniho-dluhu/statistiky/struktura-a-vyvoj-statniho-dluhu),
řádek „Střednědobé a dlouhodobé státní dluhopisy“ pod „Domácí dluh“.
Dluhopisy vydané na zahraničních trzích jsou v zahraničním dluhu a do
výpočtu nevstupují, a to ve všech letech, i 2004–2007. Státní pokladniční
poukázky a spořicí dluhopisy zahrnuté nejsou.

`kanal_3_5_statni_dluh_stav_po_letech.csv`: rok, srovnání, `jen_s_eurem`,
výnosy v %, rozdíl v procentních bodech, stav ke konci roku
(`stav_konec_roku_mld_kc`), průměrný stav (`prumerny_stav_mld_kc`)
a náklad v mld. Kč. `kanal_3_5_statni_dluh_stav_scenare.csv`: součet za
scénáře A–D jako u ostatních kanálů.

Ruční kontrola: rok 2019, srovnání se Slovenskem. Stav ke konci 2018
1 377,1 mld. Kč a 2019 1 419,2 mld. Kč, průměr 1 398,15 mld. Kč, rozdíl
výnosů 1,55 − 0,25 = 1,30 p. b., náklad 18,176 mld. Kč. Test
`Kanal35.test_stav_domacich_dluhopisu` hlídá načtení stavu ze všech tří
tabulek MF.

## Kanál 3.5, citlivost: z hrubé emise, sloupce výsledků

`kanal_3_5_statni_dluh_po_letech.csv`: rok, srovnání (`SK`, `skupina`,
`skupina_bez_pobalti`), `jen_s_eurem` (1 = ve srovnání jsou jen země v letech,
kdy používaly euro), výnosy v %, rozdíl v procentních bodech, hrubá emise
korunových státních dluhopisů (`emise_mld_kc`), emise na zahraničních trzích,
která se do výpočtu nezapočítává (`emise_zahranicni_vyrazena_mld_kc`, od
roku 2008; v letech 2008–2012 celkem 222,5 mld. Kč), a náklad v mld. Kč.
Kladný náklad je náklad koruny, záporný výhoda koruny. Tabulka Ministerstva
financí pro roky 2004–2007 domácí a zahraniční emise nerozlišuje, tyto roky
obsahují všechny emise státních dluhopisů.

`kanal_3_5_statni_dluh_scenare.csv`: součet za scénáře A–D nominálně
a v hodnotě ke konci posledního roku s daty, převedený výnosem 10letých
dluhopisů ČR a inflací (HICP), METODIKA.md § 7.

## Kanál 3.3, hlavní varianta: úroky ze stavu úvěrů

**Vzorec.** Náklad v roce t = Σ přes měsíce roku a buňky (sazba ze stavů
ČR − sazba ze stavů srovnání) / 100 × stav korunových úvěrů v ČR na konci
měsíce / 12. Stejný postup jako u vkladů (kanál 5): sazba ze stavů je
průměrná sazba všech nesplacených úvěrů, takže výsledek odpovídá úroku,
který dlužníci za rok skutečně zaplatí. Kladné číslo je náklad koruny.

**Buňky** jsou sektor, druh úvěru a původní splatnost, jak je ČNB i ECB
vykazují u stavů obchodů ve statistice MIR. Fixaci sazby statistika
u stavů nevykazuje.

| Buňka | Řada ARAD (sazba / stav) | Série ECB MIR (sazba) |
|---|---|---|
| podniky; do 1 roku, 1–5 let, nad 5 let | `SMIRSTOBUVM{IRS,OBJ}201CZK{2,3,4}` | `M.<země>.B.A20.{F,I,J}.R.A.2240.EUR.O` |
| domácnosti na bydlení; do 1 roku, 1–5 let, nad 5 let | `SMIRSTOBUVM{IRS,OBJ}305CZK{2,3,4}` | `M.<země>.B.A22.{F,I,J}.R.A.2250.EUR.O` |
| domácnosti spotřebitelské; do 1 roku, 1–5 let, nad 5 let | `SMIRSTOBUVM{IRS,OBJ}322CZK{2,3,4}` | `M.<země>.B.A25.{F,I,J}.R.A.2250.EUR.O` |
| domácnosti ostatní; do 1 roku, 1–5 let, nad 5 let | `SMIRSTOBUVM{IRS,OBJ}325CZK{2,3,4}` | `M.<země>.B.A25.{F,I,J}.R.A.2250.EUR.O` |

Podniky jsou nefinanční podniky celkem, domácnosti domácnosti a neziskové
instituce sloužící domácnostem. U stavů obsahují úvěry i kontokorenty,
revolvingy a pohledávky z karet, na obou stranách stejně (ARAD řada 322
„včetně KTK, BÚ a karet“, ECB A20 a A25). ECB u stavů nerozlišuje
spotřebitelské a ostatní úvěry domácností; obě české buňky se proto
srovnávají se sazbou A25. Na rozdíl od nových úvěrů tu nic nechybí: buňky
pokrývají celý stav korunových úvěrů podnikům a domácnostem (kontrolní
řady `SMIRSTOBUVMOBJ{201,301}CZK1`; ve sloupcích výsledků se shodují).

Řady ARAD jsou měsíční od roku 2001, ECB u Slovenska od ledna 2005
(úvěry na bydlení se splatností do 1 roku od února 2008, jejich podíl na
stavu je malý), u Chorvatska od prosince 2011. Pravidlo pokrytí
95 % a srovnání jsou stejné jako u nových úvěrů.

`kanal_3_3_uvery_stav_po_letech.csv`: rok, srovnání, `jen_s_eurem`,
nejmenší počet zemí ve srovnání, průměrný stav korunových úvěrů celkem,
v buňkách a se sazbou srovnání (mld. Kč), rozdíl sazeb vážený stavem
v procentních bodech, náklad celkem a po segmentech v mld. Kč.
`kanal_3_3_uvery_stav_scenare.csv`: součet za scénáře A–D jako u ostatních
kanálů.

Ruční kontrola: rok 2019, srovnání se Slovenskem. Průměrný stav v buňkách
2 463,7 mld. Kč, náklad 19,105 mld. Kč, z toho úvěry na bydlení
9,027 mld. Kč. Test `Kanal33Stav` v `test_vypocty.py` to hlídá.

## Kanál 3.3, citlivost: úroky z nových úvěrů

**Vzorec.** Náklad v roce t = Σ přes měsíce roku a buňky (sazba ČR − sazba
srovnání) / 100 × objem nových korunových úvěrů v ČR za měsíc. Rozdíl sazeb
se tak váží měsíčním objemem nových obchodů v každé buňce; jiné vážení by
dalo větší váhu měsícům a druhům úvěru, kterých se v ČR půjčilo málo. Kladné
číslo je náklad koruny, záporné výhoda koruny.

**Buňky** jsou druh úvěru a doba počáteční fixace sazby, které ČNB i ECB
vykazují ve statistice úrokových sazeb MFI (MIR) podle stejného nařízení ECB.
Nové obchody zahrnují i znovu sjednané úvěry, na obou stranách stejně.

| Segment | Fixace | Řada ARAD (sazba / objem) | Série ECB MIR (sazba) |
|---|---|---|---|
| domácnosti, na bydlení | do 1 roku; 1–5 let; 5–10 let; nad 10 let | `SMIRNOOBUVM{IRS,OBJ}305CZK{05,03,06,07}1111` | `M.<země>.B.A2C.{F,I,O,P}.R.A.2250.EUR.N` |
| domácnosti, spotřebitelské | do 1 roku; 1–5 let; nad 5 let | `SMIRNOOBUVM{IRS,OBJ}304CZK{05,03,12}1111` | `M.<země>.B.A2B.{F,I,J}.R.A.2250.EUR.N` |
| domácnosti, ostatní | do 1 roku; 1–5 let; nad 5 let | `SMIRNOOBUVM{IRS,OBJ}325CZK{05,03,12}1111` | `M.<země>.B.A2D.{F,I,J}.R.A.2250.EUR.N` |
| podniky, úvěr do 30 mil. Kč (ECB: do 1 mil. EUR) | do 1 roku; 1–5 let; nad 5 let | `SMIRNOOBUVM{IRS,OBJ}237CZK{05,03,12}1411` | `M.<země>.B.A2A.{F,I,J}.R.0.2240.EUR.N` |
| podniky, úvěr nad 30 mil. Kč (ECB: nad 1 mil. EUR) | do 1 roku | `SMIRNOOBUVM{IRS,OBJ}237CZK051511` | `M.<země>.B.A2A.F.R.1.2240.EUR.N` |

Domácnosti jsou sektor domácnosti a neziskové instituce sloužící
domácnostem (ARAD „Domácnosti + NISD“, ECB 2250), podniky nefinanční
podniky (ECB 2240). U podniků jde o úvěry bez kontokorentů, revolvingů
a pohledávek z kreditních karet (ARAD účel 37, ECB A2A), u domácností
rovněž bez nich. Řady ARAD jsou za banky včetně stavebních spořitelen,
měsíční, od ledna 2004; sazby v % p. a., objemy v Kč. Kontrolní řady
nových úvěrů celkem: `SMIRNOOBUVMOBJ{237,304,305,325}CZK011111`.

ARAD nezveřejňuje sazbu ani objem pro podnikové úvěry nad 30 mil. Kč
s fixací nad 1 rok. Tyto úvěry ve výpočtu chybí; kolik objemu tím
vypadne, ukazuje rozdíl sloupců `objem_nove_uvery_celkem_mld_kc`
a `objem_v_bunkach_mld_kc`.

**Srovnání.** Sazba srovnání je prostý průměr sazeb srovnávacích zemí, které
mají v daném měsíci a buňce údaj (u `jen_s_eurem` = 1 jen v letech, kdy
zemi platilo euro). Řady ECB začínají u Slovenska v lednu 2008, u Chorvatska
v roce 2011, u Litvy u fixací nad 1 rok v roce 2009. Pro roky, kdy srovnávací
země v datech ECB není, se varianta nedá spočítat a rok chybí (sloupec
`roku_bez_dat` ve scénářích). Série ECB mají v klíči i v roce před
přijetím eura měnu EUR; zda jde v těch letech o obchody v národní měně,
nebo v eurech, z metadat série nevyplývá.

Rok se do součtu scénáře započítá, jen když má sazbu srovnání aspoň 95 %
objemu v buňkách (`MIN_POKRYTI` ve `spolecne.py`); jinak by se sečetla jen
část expozice. Tak vypadne například rok 2008 ve srovnání se Slovenskem:
část slovenských řad začíná až v roce 2009. Po letech se částka za takový
rok uvádí, s objemem, který pokrývá.

**Konverzní kurz (METODIKA.md § 2) do výpočtu nevstupuje:** rozdíl sazeb
v procentních bodech se násobí objemem v korunách a výsledek je v korunách,
takže kurz koruny k euru by se při převodu tam a zpět zkrátil.

`kanal_3_3_uvery_po_letech.csv`: rok, srovnání (`SK`, `skupina`,
`skupina_bez_pobalti`), `jen_s_eurem`, nejmenší počet zemí ve srovnání
v některé buňce a měsíci, objem nových korunových úvěrů celkem, objem
v buňkách výpočtu a objem, pro který je sazba srovnání (vše mld. Kč za rok),
rozdíl sazeb vážený objemem v procentních bodech, náklad celkem a po
segmentech v mld. Kč.

`kanal_3_3_uvery_scenare.csv`: součet za scénáře A–D nominálně a v hodnotě
ke konci posledního roku s úplnými daty, převedený výnosem 10letých
dluhopisů ČR a inflací (HICP), METODIKA.md § 7. Poslední rok je poslední
rok, za který má ARAD všech 12 měsíců.

Ruční kontrola: rok 2019, srovnání se Slovenskem. Z řad v `data/` vychází
objem v buňkách 952,3 mld. Kč, náklad 10,748 mld. Kč, z toho podniky nad
30 mil. Kč s pohyblivou sazbou 5,333 mld. Kč (384,8 mld. Kč nových úvěrů,
rozdíl 1,386 p. b.). Test `Kanal33` v `test_vypocty.py` to hlídá.

## Kanál 5: úroky z korunových vkladů (výhoda koruny)

**Znaménko.** Skript počítá **výhodu** koruny jako kladné číslo
(sloupce `vyhoda_*`): kladná výhoda znamená, že vkladatelé v ČR dostali na
korunových vkladech víc, než by dostali za sazby srovnávacích zemí. Ve
výsledku vrstvy 1 se odečítá (METODIKA.md § 5). Záporná výhoda je náklad
koruny.

**Vzorec.** Výhoda v roce t = Σ přes měsíce roku a buňky (sazba ČR − sazba
srovnání) / 100 × stav korunových vkladů v ČR na konci měsíce / 12. Rozdíl
sazeb se tak váží stavem vkladů a dvanáctina převádí měsíční stav na úrok
za jeden měsíc. Ve výsledcích je uveden průměrný stav za rok.

**Proč stav, ne nové obchody.** METODIKA.md § 5 násobí rozdíl sazeb
objemem korunových vkladů, ne objemem nových vkladů. U jednodenních vkladů
a vkladů s výpovědní lhůtou jsou podle metodiky MIR nové obchody totéž co
stav. U vkladů s dohodnutou splatností se krátké vklady obnovují několikrát
do roka a každá obnova je nový obchod: v roce 2023 bylo nových korunových
vkladů domácností se splatností do 2 let 1 282,7 mld. Kč, průměrný stav
474,2 mld. Kč. Roční rozdíl sazeb násobený novými obchody by tak úrok
nadsadil zhruba 2,7krát. Úrok, který vkladatelé za rok skutečně dostanou,
odpovídá sazbě ze stavů × stav. Proto obě strany berou sazby ze stavů.

| Buňka | Řada ARAD (sazba / stav) | Série ECB MIR (sazba) |
|---|---|---|
| domácnosti, jednodenní | `SMIRSTOBVKM{IRS,OBJ}302CZK1` | `M.<země>.B.L21.A.R.A.2250.EUR.N` |
| domácnosti, s dohodnutou splatností do 2 let | `SMIRSTOBVKM{IRS,OBJ}306CZK6` | `M.<země>.B.L22.L.R.A.2250.EUR.O` |
| domácnosti, s dohodnutou splatností nad 2 roky | `SMIRSTOBVKM{IRS,OBJ}306CZK7` | `M.<země>.B.L22.H.R.A.2250.EUR.O` |
| podniky, jednodenní | `SMIRSTOBVKM{IRS,OBJ}202CZK1` | `M.<země>.B.L21.A.R.A.2240.EUR.N` |
| podniky, s dohodnutou splatností do 2 let | `SMIRSTOBVKM{IRS,OBJ}206CZK6` | `M.<země>.B.L22.L.R.A.2240.EUR.O` |
| podniky, s dohodnutou splatností nad 2 roky | `SMIRSTOBVKM{IRS,OBJ}206CZK7` | `M.<země>.B.L22.H.R.A.2240.EUR.O` |
| domácnosti a podniky, s výpovědní lhůtou | `SMIRSTOBVKM{IRS,OBJ}607CZK1` | `M.<země>.B.L23.D.R.A.2250.EUR.N` |

Řady ARAD jsou ze statistiky úrokových sazeb MFI, stavy obchodů, vklady
v CZK, měsíční; sazby v % p. a., stavy v Kč. Domácnosti jsou domácnosti
a neziskové instituce sloužící domácnostem. Vklady s výpovědní lhůtou
vykazuje ECB podle metodiky MIR za domácnosti a podniky dohromady (přiřazené
domácnostem), ARAD je proto bere za nefinanční sektory. ARAD je nedělí podle
délky výpovědní lhůty, srovnávací sazba je sazba ECB pro výpovědní lhůtu do
3 měsíců. Repo obchody nejsou v buňkách; kontrolní řady stavu vkladů celkem
(`SMIRSTOBVKMOBJ{301,201}CZK1`) je obsahují.

Řady ECB začínají u Slovenska u jednodenních vkladů a vkladů s výpovědní
lhůtou v lednu 2008, u vkladů s dohodnutou splatností v roce 2005,
u Chorvatska v prosinci 2011. Pravidlo pokrytí 95 % a srovnání jsou stejné
jako u kanálu 3.3. Konverzní kurz do výpočtu nevstupuje ze stejného důvodu
jako u kanálu 3.3.

`kanal_5_vklady_po_letech.csv`: rok, srovnání, `jen_s_eurem`, nejmenší
počet zemí ve srovnání, průměrný stav korunových vkladů celkem, v buňkách
výpočtu a se sazbou srovnání (mld. Kč), rozdíl sazeb vážený stavem
v procentních bodech, výhoda celkem a po segmentech v mld. Kč.

`kanal_5_vklady_scenare.csv`: součet výhody za scénáře A–D nominálně
a v hodnotě ke konci posledního roku s úplnými daty (výnos 10letých
dluhopisů ČR, inflace HICP).

Ruční kontrola: rok 2023, srovnání se Slovenskem. Průměrný stav v buňkách
4 495,1 mld. Kč, výhoda 83,919 mld. Kč, z toho jednodenní vklady domácností
38,855 mld. Kč (průměrný stav 2 570,3 mld. Kč, rozdíl 1,512 p. b.). Test
`Kanal5` v `test_vypocty.py` to hlídá.

## Kanály 3.1 a 3.2: konverze měn a kurzové zajištění

**Bez srovnávacích zemí.** U úrokových kanálů je náklad rozdíl sazeb proti
srovnávací zemi. Konverze CZK↔EUR a jejich zajištění by s eurem vůči
eurozóně odpadly celé, náklad se proto počítá jen podle scénáře začátku
(§ 2). Sloupce `srovnani` a `jen_s_eurem` tu nejsou, místo nich je
`varianta` (`nizka`, `stredni`, `vysoka`) jednotkového nákladu.

**Expozice z platební bilance.** Eurostat `bop_c6_a`, Česko podle partnera,
zboží a služby (GS) a cestovní ruch (SD), v mil. EUR, převod na Kč ročním
průměrným kurzem (`ert_bil_eur_a`). Partner je EA20 od 2013, kdy ho Eurostat
vykazuje, před tím EA19 (bez Chorvatska; v roce 2013 je rozdíl 0,5 %
vývozu). Cestovní ruch podle partnera je od 2008. Platební bilance podle
partnera za 2025 zatím není, rok 2025 je proto u obou kanálů rok bez dat
(`roku_bez_dat`), u ostatních kanálů ho součty scénářů obsahují.

**Kanál 3.1.** Náklad = (vývoz + dovoz zboží a služeb s eurozónou) ×
spread pro firmy + výdaje rezidentů na cesty do eurozóny × spread a poplatky
pro drobné klienty. Varianty a jejich zdroje jsou v `PARAMETRY` ve skriptu:

| Skupina | Nízká | Střední | Vysoká |
|---|---|---|---|
| firmy, obchod s eurozónou | 0,10 % (předpoklad) | 0,25 % (Úřad vlády 2014, `s1_o001`) | 0,50 % (obchodní kurz ČNB pro klienty, `s4_o27`) |
| domácnosti, cesty | 1,0 % (karta s nízkým poplatkem, `s4_o29`) | 2,25 % (lístek bank, `s4_o28`) | 4,0 % (lístek bank, `s4_o25`, `s4_o26`) |

Nespočítané skupiny z § 3.1: eurové platby mezi tuzemskými firmami (známe
podíl kolem 20 %, ne objem, `s4_o07`, `s4_n02`), převody domácností
a DCC (podíl transakcí s DCC nenalezen, `s4_n03`). Kanál je v tom
dolním odhadem. Střední varianta dává 0,19–0,24 % HDP ročně, Úřad vlády
odhadl 0,22 % HDP (2013, `s1_o001`), NBS ex post pro Slovensko 0,3 % HDP
(`s3_o36`).

**Kanál 3.2.** Náklad = vývoz zboží a služeb do eurozóny × podíl vývozu
zajištěného deriváty × přirážka forwardu **nad spotový spread**. Zajištěný
vývoz se převádí forwardem místo spotu a spotový spread za něj už nese
kanál 3.1; plná marže forwardu by ho započítala dvakrát.

| Parametr | Nízká | Střední | Vysoká |
|---|---|---|---|
| podíl zajištěného vývozu | 30 % (2017, `s4_o21`) | 36 % (2025, `s4_o14`) | 45 % (2024, čtvrtletí, `s4_o08`) |
| přirážka forwardu nad spot | 0,05 % | 0,15 % | 0,50 % |

**Přirážka forwardu nemá zdroj.** Ceníky bank uvádějí jen horní mez podle
MiFID II (2,5–4,5 % nominálu, `s4_o23`, `s4_o24`), typickou marži jsme
nenašli (`s4_n01`); všechny tři varianty jsou předpoklad k posouzení
(`DOTAZNIK-3-1-3-2.md`). Podíl zajištění má body jen od 2017; vzorek velkých
exportérů 2005–2009 udává 88 % (`s1_o059`), ten ale nepokrývá celý vývoz.

**Kontrola z obratu devizového trhu.** BIS Triennial Survey (ČNB, `s1_o060`,
`s1_o061`) uvádí obrat CZK proti EUR s nefinančními klienty v dubnu: spot
3,7 mld. USD denně, forwardy 2,0 mld. (2025). Za rok je to řádově
několikanásobek obratu s eurozónou; hrubý obrat zahrnuje obchody
nadnárodních skupin a opakované obchody téže firmy. Jako expozici ho
nepoužíváme, je v dotazníku jako otázka.

**Ověření.** Rok 2019 přepočtený vlastním kódem přímo z JSON odpovědí
Eurostatu (bez `spolecne.py`): firmy 11,768, domácnosti 2,144, zajištění
1,441 mld. Kč ve střední variantě, shodně s výsledky. Testy
`Kanal31a32` zčervenaly na mutacích (jen vývoz místo obratu, opačné pořadí
EA19/EA20, přirážka bez dělení stem).

## Kanál 3.4: kurzové riziko nezajištěných firem (návrh)

**Stav: návrh k posouzení** (`DOTAZNIK-3-4.md`). Metodika § 3.4 kanál
započítává, jen když najdeme spolehlivá data a metodu. Rešerše 24. 12. 2026
přímou kvantifikaci pro Česko nenašla; metodu ale má studie NBS pro
Slovensko (Šuster a kol. 2006, PDF s. 20–21, manifest `s1_nbs2006_suster`,
odhad `s1_o047`: 0,02 % HDP, rozsah 0,01–0,08). Skript ji počítá pro Česko
po letech z dat.

**Vzorec.** Náklad v roce t = expozice × (1 − podíl zajištěný deriváty)
× ½ × cena opce, kde

- **expozice** je součet absolutních čistých sald běžného účtu ČR
  s eurozónou po položkách: zboží (G), služby (S), náhrady zaměstnancům
  (D1) a druhotné důchody (IN2), Eurostat `bop_c6_a` (zdroj
  `eurostat_bop_c6_a_cz_eurozona_bu`), převod ročním průměrným kurzem.
  Čisté saldo vynechává obchody, které se přirozeně zajistí příjmy
  a výdaji v eurech. Investiční důchody, které NBS započítává, chybí:
  jejich debet vůči eurozóně (ani debet primárních důchodů celkem) Eurostat
  za ČR nezveřejňuje. Finanční a kapitálové transakce včetně eurových úvěrů
  firem se nezapočítávají, stejně jako u NBS;
- **podíl zajištěný deriváty** se odečítá, protože jeho cenu nese kanál 3.2.
  Hodnoty jsou z 3.2 (30/36/45 %), nízký náklad bere vysoký podíl;
- **cena opce** je cena ATM-forward opce podle Garmana a Kohlhagena jako
  podíl z hodnoty 1 eura, 2N(σ√T/2) − 1, s r_EUR = 0 (nadsazuje nejvýš
  o r_EUR·T). σ je roční volatilita: směrodatná odchylka denních log změn
  referenčního kurzu ECB CZK/EUR v roce × odmocnina z jejich počtu (zdroj
  `ecb_EXR_D.CZK.EUR.SP00.A`). Změna přes přelom roku se nepočítá;
- **½** je předpoklad NBS: za úplné zajištění firmy nejsou ochotné platit
  plnou teoretickou cenu.

| Parametr | Nízká | Střední | Vysoká |
|---|---|---|---|
| doba zajištění T | 90 dní (předpoklad) | 180 dní (NBS) | 365 dní (předpoklad, roční horizont šetření ČNB a SP ČR) |
| podíl přijatelné ceny | ½ (NBS) | ½ (NBS) | ½ (NBS) |
| podíl zajištěný deriváty (odečte se) | 45 % | 36 % | 30 % |

Sloupec `expozice_saldo_bu_mld_kc` je citlivost: absolutní saldo všech čtyř
položek dohromady (v letech 2009–2024 je to 94 % hlavní expozice). Volatilita
je nejnižší v letech kurzového závazku ČNB (0,6 % v roce 2016), nejvyšší
v letech 2008–2009 a 2020 (přes 7 %). Rok 2025 chybí jako u 3.1 a 3.2.

**Ověření.** Vzorec dává pro parametry NBS (σ 1,6 %, 180 dní, kurz
38 SKK/EUR) cenu opce 0,17 SKK, stejně jako NBS. Rok 2020 jsem přepočetla
vlastním kódem přímo z JSON Eurostatu a CSV ECB (bez `spolecne.py`):
expozice 721,92 mld. Kč, σ 7,52 %, náklad ve střední variantě 4,87 mld. Kč
(s T = 0,5 roku 4,90, poměr odpovídá √(180/182,5)). Testy `Kanal34`
zčervenaly na šesti mutacích (½ → 1, 360 místo 365 dní, saldo celkem místo
součtu sald, bez odečtu zajištění, σ√T místo σ√T/2, změna přes přelom
roku).


## § 5: náklady, které by přineslo euro (návrh)

**Stav: návrh k posouzení** (`DOTAZNIK-5-naklady-eura.md`). Druhá tabulka
§ 5 metodiky: náklady eura, které se odečítají od vrstvy 1. Do mezistavu
ve `vysledky/README.md` se nezapočítávají, dokud Tomáš neodpoví.

**Vklad do ESM** (deterministicky ze Smlouvy o ESM, manifest
`s1_esm_treaty2026`, a klíče ECB, `s1_ecb_capkey`):

- příspěvkový klíč (čl. 11) je podíl ČNB na kapitálu ECB mezi národními
  bankami členů ESM a ČR; klíče ECB platné od 1. 1. 2024 jsou ve skriptu
  opsané ze stránky ECB „Capital subscription“ (aktualizace 1. 1. 2026,
  čteno 24. 12. 2026), stránku nearchivujeme kvůli licenci;
- kapitál ESM se při přistoupení zvýší v poměru vah nového a stávajících
  členů (čl. 10 odst. 3), splacený kapitál ČR je tedy splacený kapitál
  stávajících členů × k / (1 − k). Splacený kapitál stávajících členů
  bereme úměrně jejich klíči ECB z dnešních 81 677,1 mil. EUR (čl. 8
  odst. 2) a 21 členů;
- dočasná korekce (čl. 42 odst. 2): je-li HDP na obyvatele ČR v eurech
  v roce před přistoupením pod 75 % průměru EU (Eurostat `nama_10_pc`),
  je klíč 25 % podílu na kapitálu ECB + 75 % podílu na HND eurozóny
  (Eurostat `nasa_10_nf_tr`, B5G, součet členů ESM v roce přistoupení
  a ČR), oba podíly zaokrouhlené na 0,0001 p. b. Korekce platí 12 let od
  přijetí eura (čl. 42 odst. 3), pak ČR doplatí do plného klíče;
- splátky: pět ročních po 20 % od přistoupení (čl. 41 odst. 1). ESM vznikl
  v roce 2012, ve scénářích A–C by ČR byla zakládajícím členem;
- převod na koruny konverzním kurzem scénáře K1 a K2 (§ 2), denní kurzy
  devizového trhu ČNB (`cnb_kurzy_rok_*`);
- splacený kapitál je aktivum (akcie ESM). Položka `esm_alternativni_naklad`
  je proto citlivost: úrok z kapitálu splaceného do konce předchozího roku
  výnosem 10letých dluhopisů ČR.

| Scénář | Přistoupení k ESM (rok testu) | HDP na obyv. v % EU | Korekce do | Klíč | Splaceno při vstupu | Doplatek po korekci |
|---|---|---:|---|---:|---:|---:|
| A | 2012 (2011) | 61,3 | 2016 | 1,7427 % | 1 406,4 mil. EUR | 530,5 mil. EUR |
| B | 2012 (2011) | 61,3 | 2021 | 1,7427 % | 1 406,4 mil. EUR | 530,5 mil. EUR |
| C | 2012 (2011) | 61,3 | 2024 | 1,7427 % | 1 406,4 mil. EUR | 530,5 mil. EUR |
| D | 2019 (2018) | 66,1 | 2031 (po konci dat) | 1,8483 % | 1 508,1 mil. EUR | 428,8 mil. EUR |

Plný klíč (bez korekce) dává 1 936,9 mil. EUR splaceného a 16 948 mil. EUR
upsaného kapitálu. MF a ČNB (Vyhodnocení 2025, s. 29, `s1_o026`, `s1_o027`)
uvádějí 49,1 a 429,8 mld. Kč při 25,2 Kč/EUR, tj. 1 948 a 17 056 mil. EUR;
rozdíl je 0,6 %. Při přistoupení v roce 2026 by korekce neplatila: HDP na
obyvatele ČR byl v roce 2025 na 76,3 % průměru EU (v roce 2024 na 73,4 %).

Sloupec `ecb_doplatek_kapitalu_mil_eur` v `naklady_eura_esm.csv` je
informativní (do součtu nejde): zbytek upsaného kapitálu ECB, který by ČNB
doplatila při přijetí eura, 204,5 mil. EUR (MF a ČNB: 0,2 mld. EUR,
`s1_o028`).

**Jednorázové náklady přechodu:** % HDP × HDP v roce přijetí eura
(`eurostat_nama_10_gdp_cz`). Vlastní odhad pro ČR ÚV ani ČNB nepublikovaly
(`s1_o037`, `s1_o038`), proto převzaté rozpětí:

| Varianta | % HDP | Zdroj |
|---|---:|---|
| nízká | 0,3 | ÚV 2014 podle Laciny a Šustera (`s1_o016`), NBS 2006 pro SK (`s1_o048`) |
| střední | 0,55 | předpoklad: střed rozsahu |
| vysoká | 0,8 | ÚV 2014 podle Laciny a Šustera (`s1_o017`) |

**Jednorázový efekt na ceny:** p. b. × výdaje domácností na konečnou
spotřebu v roce přijetí eura (Eurostat `nama_10_gdp`, P31_S14, zdroj
`eurostat_nama_10_gdp_cz_p31_s14`). Odhady Eurostatu pro nové členy
(changeover reporty v `zdroje/archiv/`): SI ≈0,3 (`s3_o06`), SK 0–0,3
(`s3_o01`), EE 0,2–0,3 (`s3_o08`), LV 0,12–0,21 (`s3_o11`), LT 0,04–0,11
(`s3_o13`), HR 0,04–0,20 (`s3_o15`). Nízká varianta je nejmenší střed
intervalu (0,075 p. b.), střední medián středů (0,158), vysoká největší
horní mez (0,3).

**Výsledky.** `naklady_eura_esm.csv` (klíč a splátky po scénářích),
`naklady_eura_po_letech.csv` (po scénářích, kurzech K1/K2 a letech),
`naklady_eura_scenare.csv` (součty po položkách: `esm_splaceny_kapital`,
`esm_alternativni_naklad`, `prechod`, `ceny`, `celkem` = splacený
kapitál + přechod + ceny). Scénář B, K1, střední varianta, nominálně:
ESM 52,2, přechod 21,7, ceny 3,0, celkem 76,9 mld. Kč.

**Ověření.** Klíč a splátky scénáře D jsem přepočetla vlastním kódem
přímo z JSON Eurostatu (bez `spolecne.py` a funkcí skriptu): HDP na
obyvatele 66,07 % EU, podíl na HND 1,6773 %, klíč 1,8483 %, splaceno
1 508,14 mil. EUR, při K1 25,725 Kč/EUR 38,80 mld. Kč, shodně se skriptem.
Testy `NakladyEura` zčervenaly na deseti mutacích (hranice 75 % včetně,
prohozené váhy korekce, k/100 místo k/(1 − k), bez doplatku, K1 z prvního
dne roku, alternativní náklad ze stavu běžného roku, členové ESM bez
ohledu na rok, průměr místo mediánu, jednorázové položky o rok dřív, rok
testu korekce = rok přistoupení).

## § 5: výhody koruny, které nejsou kanálem (návrh)

Metodika v § 5 uvádí čtyři výhody koruny. Úroky z vkladů počítá
`kanal_5_vklady.py`, levnější státní dluh kanál 3.5. Zbylé dvě nemají
výpočet z dat, jen převzaté odhady v `zdroje/odhady.csv`:

- **Kurzový závazek ČNB 2013–2017** (kanál `5-zavazek`, `s1_o062`
  až `s1_o091`). Dopad na inflaci, HDP, spotřebu a nezaměstnanost podle
  CNB WP 4/2017 (Brůha, Tonner), model g3 a alternativní model, roky 2014
  a 2015. Z téže práce i přehled dalších odhadů (Svačina, Caselli,
  Opatrný), ty jsou sekundární. Zvlášť náklad intervencí: objemy nákupů
  deviz, saldo kurzových rozdílů a hospodářský výsledek ČNB 2013–2018 podle
  Ročních zpráv o výsledku hospodaření ČNB.
- **Měnová politika v krizích** (kanál `5-mena-politika`, `s1_o092` až
  `s1_o103`, vedle dřívějších `s1_o008`, `s1_o019`, `s1_o049`, `s2_o21`,
  `s2_o39`, `s2_o40`). Kontrafakt „Česko v eurozóně“ pro krize 2008–2009,
  2020 a 2022 nikdo nespočítal. Nejblíž je simulace ČNB pro roky 2021–2022
  („ČNB nezvyšuje sazby“), ostatní je popis. Proti výhodě koruny mluví
  vyšší růst cen v ČR než na Slovensku 2021–2022 (asi 2 p. b.).

`vyhody_koruny.py` jen sečte účetní údaje ČNB za tři okna (jen 2017,
2013–2017, 2013–2018). Výsledky: `vyhody_koruny_zavazek_po_letech.csv`
a `vyhody_koruny_zavazek_okna.csv`, v mil. Kč, kladné = zisk ČNB. Saldo
kurzových rozdílů 2013–2017 je −176 156 mil. Kč, hospodářský výsledek
−67 647 mil. Kč. Do vrstvy 1 se nic nezapočítává, dokud o tom nerozhodne
dotazník [`DOTAZNIK-5-vyhody.md`](../DOTAZNIK-5-vyhody.md).

**Ověření.** Všech 42 nových údajů je opsaných z PDF nebo stránky zdroje
(strana v `stranka`), ne ze souhrnu vyhledávače. Součty oken sedí
s ručním součtem hodnot z Ročních zpráv. Test `VyhodyKoruny` zčervená,
když se okno sčítá bez posledního roku.
