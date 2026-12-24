# Dotazník k metodice: náklady, které by přineslo euro (§ 5)

Stav k 24. 12. 2026, větev `naklady-eura`. Metodika v § 5 říká, že od vrstvy 1
odečteme i náklady, které by přineslo euro: vklad do ESM, jednorázové náklady
přechodu a jednorázový efekt přechodu na ceny. Výpočet je hotový jako
**návrh**. Několik voleb metodika neurčuje; než ho zapíšeme do `METODIKA.md`
jako verzi 4, potřebujeme tvůj názor.

| Co | Kde |
|---|---|
| výpočet | [`skripty/naklady_eura.py`](skripty/naklady_eura.py) |
| vzorce, parametry, zdroje, ověření | [`skripty/README.md`](skripty/README.md), oddíl „§ 5: náklady, které by přineslo euro“ |
| výsledky (klíč ESM, po letech, po scénářích) | [`vysledky/naklady_eura_*.csv`](vysledky/) |
| převzaté odhady | [`zdroje/odhady.csv`](zdroje/odhady.csv), kanály `5-esm`, `5-prechod`, `5-ceny`, `jine` |

Odpovídá se jako minule: písmeno varianty, případně pár slov, sem nebo
zprávou. Kde máme doporučení, je u varianty napsané.

## Jak se to počítá

- **Vklad do ESM** počítáme přímo ze Smlouvy o ESM a klíče ECB, bez
  převzatých odhadů. Příspěvkový klíč je podíl ČNB na kapitálu ECB mezi
  národními bankami členů ESM a Česka (čl. 11). Kapitál ESM se při
  přistoupení zvýší v poměru vah (čl. 10 odst. 3). Je-li HDP na obyvatele
  v roce před přistoupením pod 75 % průměru EU, platí 12 let snížený klíč:
  čtvrtina podílu na kapitálu ECB a tři čtvrtiny podílu na HND eurozóny
  (čl. 42). Po 12 letech se doplatí do plného klíče. Platí se pěti ročními
  splátkami (čl. 41). Na koruny převádíme konverzním kurzem scénáře (K1, K2).
  S plným klíčem vychází 1,94 mld. EUR splaceného kapitálu. MF a ČNB
  (Vyhodnocení 2025) uvádějí 1,95 mld. EUR (49,1 mld. Kč), rozdíl je 0,6 %.
- **Jednorázové náklady přechodu:** % HDP v roce přijetí eura. Vlastní odhad
  pro Česko Úřad vlády ani ČNB nepublikovaly, proto bereme rozpětí 0,3–0,8 %
  HDP, které cituje Úřad vlády (2014) podle Laciny a Šustera; 0,3 % čekalo
  ex ante i Slovensko (NBS 2006).
- **Jednorázový efekt na ceny:** p. b. × výdaje domácností na spotřebu v roce
  přijetí eura. Odhady Eurostatu pro Slovinsko, Slovensko, Estonsko, Lotyšsko,
  Litvu a Chorvatsko (0,04–0,3 p. b.): nízká varianta je nejmenší střed
  intervalu (0,075), střední medián středů (0,16), vysoká největší horní mez
  (0,3).

## Co zatím vychází

Scénář B (euro od 2009), kurz K1, roky 2009–2025, nominálně v mld. Kč:

| Položka | Nízká | Střední | Vysoká |
|---|---:|---:|---:|
| ESM, splacený kapitál | 52,2 | 52,2 | 52,2 |
| *ESM, alternativní náklad (úrok), citlivost* | *12,4* | *12,4* | *12,4* |
| náklady přechodu | 11,8 | 21,7 | 31,6 |
| efekt na ceny | 1,4 | 3,0 | 5,7 |
| **celkem** (splacený kapitál + přechod + ceny) | **65,4** | **76,9** | **89,4** |

Ve všech scénářích by Česko mělo snížený klíč ESM (HDP na obyvatele 61 %
průměru EU v roce 2011, 66 % v roce 2018). Celkem ve střední variantě vychází
76–82 mld. Kč nominálně ve všech čtyřech scénářích. Proti nákladovým kanálům je
to malá položka: kanál 3.1 sám vychází u firem ve scénáři B 170 mld. Kč.

## Otázky

### 1. Co u ESM odečíst?

Za splacený kapitál dostane stát akcie ESM ve stejné nominální hodnotě (MF
a ČNB to tak samy píšou). Peníze se neztratí, jen se vážou.

- **a)** Splacený kapitál jako výdaj v roce splátky, jak to dnes říká
  metodika. Je to horní mez.
- **b)** Alternativní náklad: úrok z dosud splaceného kapitálu výnosem
  10letých dluhopisů ČR (stát si na vklad půjčí). Splacený kapitál uvést
  v textu jako aktivum. *(doporučujeme: odpovídá tomu, co vklad státní
  rozpočet skutečně stojí; varianta a by sčítala aktivum s náklady)*
- **c)** Uvést obojí, hlavní a citlivost určím.

### 2. ESM ve scénářích s dřívějším eurem

ESM vznikl v roce 2012. Ve scénářích A–C by Česko bylo zakládajícím členem,
ve scénáři D by přistoupilo v roce 2019. Klíč ECB i kapitál ESM bereme
dnešní. Při přistoupení se kapitál zvyšuje úměrně klíči, takže kapitál na
jednotku klíče ECB se se složením eurozóny nemění; mění se jen s aktualizací
klíče ECB (naposledy k 1. 1. 2024).

- **a)** Dnešní klíč ECB a kapitál ESM pro všechny scénáře. *(doporučujeme:
  rozdíl dává jen aktualizace klíče, ne metoda)*
- **b)** Klíč ECB platný v roce přistoupení. Potřebujeme k tomu historické
  klíče ECB, které zatím v datech nemáme.

Předchůdce ESM (záruky EFSF, půjčky Řecku z roku 2010) do výpočtu nedáváme.
Kdybys je chtěl, napiš.

### 3. Snížený klíč podle čl. 42

- **a)** Uplatnit podle testu HDP na obyvatele v roce před přistoupením,
  jak říká smlouva, a po 12 letech od přijetí eura doplatit. *(doporučujeme)*
- **b)** Počítat s plným klíčem jako MF a ČNB. Pro dnešní přistoupení
  (test 2025: 76,3 % průměru EU) vychází totéž, v minulých letech by Česko
  korekci mělo.

### 4. Splátky

- **a)** Pět ročních splátek po 20 % (čl. 41, tak platili zakládající členové
  i Chorvatsko). *(doporučujeme)*
- **b)** Celé v roce přistoupení.

### 5. Podmíněný (nesplacený) kapitál ESM

Upsaný kapitál je 16,9 mld. EUR, z toho podmíněný 15,0 mld. EUR. Ten se
platí jen na výzvu ESM (čl. 9).

- **a)** Nezapočítávat, uvést v textu jako podmíněný závazek. *(doporučujeme)*
- **b)** Jinak, napiš jak.

### 6. Ostatní platby při vstupu do eurozóny

MF a ČNB uvádějí i další platby: doplatek kapitálu ECB (spočítali jsme
204,5 mil. EUR, MF a ČNB 0,2 mld. EUR), převod části devizových rezerv
ČNB do ECB (asi 1 mld. EUR, ČNB za něj má pohledávku), příspěvek do
rezervních fondů ECB (stovky milionů EUR) a převod Fondu pro řešení krize
do jednotného fondu SRF (peníze bank, souvisí s bankovní unií). Metodika je
v § 5 nemá.

- **a)** Doplatek kapitálu ECB přidat jako další položku, počítanou stejně
  jako ESM (podle odpovědi na otázku 1). Ostatní uvést jen v textu: převod
  rezerv je pohledávka ČNB, SRF se netýká státu ani eura. *(doporučujeme)*
- **b)** Nezapočítat nic, všechno uvést v textu.
- **c)** Započítat všechno.

### 7. Náklady přechodu: kolik

- **a)** Rozpětí 0,3 / 0,55 / 0,8 % HDP, střed jako hlavní varianta.
- **b)** 0,3 % HDP jako hlavní, 0,8 % jako horní mez. *(doporučujeme: 0,3 %
  čekalo Slovensko, nejbližší analogie Česka; podle chorvatské strategie
  čekali noví členové nižší náklady než první vlna v roce 2002, ze které
  rozpětí 0,3–0,8 pochází)*
- **c)** Jinak.

Údaj 0,5 % HDP (asi 20 mld. Kč), který v roce 2016 uvedl Úřad vlády
v tisku, nepoužíváme: dokument, ze kterého by pocházel, jsme nenašli.

### 8. Náklady přechodu: kdy

NBS doporučuje jednorázové náklady pro srovnání s trvalými efekty rozložit
na 7–10 let. My sčítáme po letech a převádíme na dnešní hodnotu, rozložení
proto výsledek skoro nemění.

- **a)** Celé v roce přijetí eura. *(doporučujeme)*
- **b)** Rovnoměrně na 7–10 let od přijetí.

### 9. Efekt na ceny: jak ho započítat

Vyšší ceny zaplatí domácnosti, ale peníze zůstanou prodejcům v Česku. Je to
přesun uvnitř ekonomiky, stejně jako příjem bank z úrokového rozdílu (§ 4).

- **a)** Jednorázově: p. b. × výdaje domácností na spotřebu v roce přijetí.
- **b)** Nezapočítat vůbec, popsat v diskusi se zkušenostmi Slovenska
  a Chorvatska.
- **c)** Trvale: vyšší cenová hladina každý rok.
- **d)** V hrubém nákladu jako a, v čistém nákladu nula, symetricky s § 4.
  *(doporučujeme)*

### 10. Efekt na ceny: které odhady

- **a)** Eurostat pro šest nových členů, medián středů (0,16 p. b.), rozpětí
  0,075–0,3. *(doporučujeme: jedna metoda pro všechny země)*
- **b)** Jako a, ale horní mez 0,4 (HNB a ECB pro Chorvatsko, autoři sami
  píšou, že je to horní mez) nebo 0,5 (NERV 2024, zdroj neuvádí).
- **c)** Jen Slovensko (hlavní srovnávací země): 0,15 p. b. podle NBS.
