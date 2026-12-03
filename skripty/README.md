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
| `kanal_3_3_uvery.py` | § 3.3 úroky z nových úvěrů firem a domácností | `vysledky/kanal_3_3_uvery_*.csv` |
| `kanal_3_5_statni_dluh.py` | § 3.5 úroky ze státního dluhu | `vysledky/kanal_3_5_statni_dluh_*.csv` |
| `kanal_5_vklady.py` | § 5 úroky z korunových vkladů (výhoda koruny) | `vysledky/kanal_5_vklady_*.csv` |

## Stav přepočtu podle metodiky verze 3

Metodika verze 3 (odpovědi na `DOTAZNIK.md`) mění, co je hlavní varianta
a jaký objem se násobí rozdílem sazeb. Ve výpočtech je zatím promítnuté:

| Změna (METODIKA.md) | Stav |
|---|---|
| hlavní varianta srovnání je `jen_s_eurem` = 1, varianta 0 je citlivost (§ 6) | obě varianty jsou ve výsledcích, hlavní je řádek s `jen_s_eurem` = 1 |
| státní dluh jen z korunových dluhopisů, bez emisí na zahraničních trzích (§ 3.5) | hotovo, viz kanál 3.5 níž |
| státní dluh: úrok po celou dobu splatnosti, do té doby ze stavu korunového dluhu (§ 3.5) | ještě ne, kanál zatím počítá jeden rok úroku z hrubé emise |
| úvěry: hlavní varianta ze stavu úvěrů, nové úvěry jako citlivost (§ 3.3) | ještě ne, kanál zatím počítá jen z nových úvěrů |
| vklady ze stavu (§ 5) | hotovo už od verze 2 |
| u úroků zatím jen hrubý náklad, symetricky (§ 4) | platí, kanály 3.3 a § 5 počítají hrubě |

Dokud nejsou hotové všechny řádky, čísla kanálů 3.3 a 3.5 neodpovídají
hlavní variantě metodiky a nejsou výsledkem studie.

## Kanál 3.5: sloupce výsledků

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

## Kanál 3.3: úroky z nových úvěrů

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
