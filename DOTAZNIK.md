# Dotazník k metodice: kanály 3.3, 3.5, 3.6 a § 5

**Rozhodnuto 29. 11. 2026:** odpovědi Tomáše Hatara jsou zapsané u každé
otázky a promítnuté do [`METODIKA.md`](METODIKA.md) jako verze 3 (tabulka
verzí na konci). Dotazník zůstává jako záznam, z čeho verze 3 vychází.
Čísla ve výsledcích jsou dál předběžná, dokud nebudou přepočítaná podle
verze 3 (stav přepočtu je v [`skripty/README.md`](skripty/README.md)).

Původně pomocná větev `k-nahlednuti-tomas`, stav k 11. 11. 2026.

## Co v téhle větvi je

Větev spojuje všechnu dosavadní práci, ať se dá projít najednou:

| Co | Kde |
|---|---|
| metodika, verze 2 (konverzní kurz) | [`METODIKA.md`](METODIKA.md) |
| kanál 3.5, úroky ze státního dluhu | [`skripty/kanal_3_5_statni_dluh.py`](skripty/kanal_3_5_statni_dluh.py) |
| kanál 3.3, úroky z úvěrů firem a domácností | [`skripty/kanal_3_3_uvery.py`](skripty/kanal_3_3_uvery.py) |
| § 5, úroky z korunových vkladů (výhoda koruny) | [`skripty/kanal_5_vklady.py`](skripty/kanal_5_vklady.py) |
| výsledky po letech a po scénářích A–D | [`vysledky/`](vysledky/) |
| rešerše: manifest zdrojů, tabulka odhadů, archiv úředních děl | [`zdroje/`](zdroje/) |
| menší volby ve výpočtu (hranice velikosti úvěrů, výpovědní lhůty apod.) | [`skripty/README.md`](skripty/README.md) |

Spuštění: `python3 skripty/spust.py`, kontroly: `python3 -m unittest discover skripty`.
Kanál 3.6 (evropské fondy) skript nemá, veřejná data k němu nejsou (otázky 10–13).

**Prosba:** projdi to klidně se svým agentem. Kromě odpovědí na otázky nás
zajímá cokoli, co vám přijde špatně spočítané, nedoložené nebo snadno
napadnutelné.

## Jak odpovídat

Pod každou otázkou je řádek **Odpověď**. Stačí písmeno varianty, případně
pár slov. Můžeš ho doplnit přímo sem (ty nebo tvůj agent), nebo poslat
čísla otázek s odpověďmi zprávou. Kde máme doporučení, je u varianty
napsané; když souhlasíš, stačí „ano“. Kde doporučení chybí, je otázka
opravdu otevřená. Když si nejsi jistý, napiš „nechám na vás“, rozhodneme
s odborníkem při revizi.

Odpovědi zapíšeme do `METODIKA.md` jako verzi 3, s důvodem v tabulce verzí.

---

## A. S kým se srovnáváme

### 1. Srovnávací země v letech, kdy ještě neměly euro

Slovensko mělo do roku 2008 vlastní korunu, Pobaltí a Chorvatsko přijaly
euro ještě později. Ve scénáři A (od 2004) tak srovnáváme Česko se zeměmi,
které euro tehdy samy neměly. Výsledek se podle toho hodně liší: u státního
dluhu proti skupině zemí ve scénáři A vychází 9,5 mld. Kč, nebo 34,8 mld. Kč.

- **a)** Započítat zemi až od roku, kdy měla euro (přepínač `jen_s_eurem = 1`).
  Srovnání je čisté, ale v prvních letech chybí data.
- **b)** Započítat ji po celé období (`jen_s_eurem = 0`). Dat je víc, jenže
  se pak zčásti srovnáváme s jinou vlastní měnou, ne s eurem.

Doporučení záměrně nedáváme, obě varianty jsou obhajitelné. Ve studii můžeme
ukázat obě, ale jedna musí být hlavní.

**Odpověď:** a) hlavní varianta (zemi započítat až od roku, kdy měla euro), b) jako citlivost.

### 2. Hlavní srovnání u úvěrů: Slovensko, nebo skupina zemí?

U úvěrů firem a domácností (kanál 3.3) vychází proti Slovensku náklad koruny,
proti skupině šesti zemí výhoda. Důvodem jsou vysoké sazby v Pobaltí.
Metodika (§ 6) má jako hlavní srovnání Slovensko a skupinu jako citlivost.

- **a)** Platí, jak to je: hlavní číslo proti Slovensku, skupina jako citlivost,
  rozdíl ve studii vysvětlíme. *(doporučujeme)*
- **b)** Jinak, napiš jak.

**Odpověď:** a) Slovensko hlavní, skupina jako citlivost.

### 3. Kdy je rok porovnatelný

Rok počítáme do scénáře, jen když srovnávací data pokryjí aspoň 95 % objemu
českých obchodů. U úvěrů to vyřadilo Slovensko v roce 2008. Hranici 95 %
jsme zvolili sami.

- **a)** 95 % je v pořádku. *(doporučujeme)*
- **b)** Jiná hranice: ……

**Odpověď:** a) 95 %.

---

## B. Co násobíme rozdílem sazeb

Všechny tři kanály počítají stejně: rozdíl sazeb mezi Českem a srovnávací
zemí × objem v korunách. Otázky 4–8 jsou o tom, jaký objem vzít.

### 4. Státní dluh: dluhopisy vydané v zahraničí

Bereme všechny nově vydané státní dluhopisy, doma i v zahraničí. Jenže
dluhopisy vydané v zahraničí v letech 2008–2012 (asi 222 mld. Kč) byly
v eurech a úrokový rozdíl koruny se na ně nevztahuje. Pro roky 2004–2007
tabulka ministerstva financí domácí a zahraniční emise nerozlišuje.
Krátkodobé nástroje peněžního trhu a spořicí dluhopisy zahrnuté nejsou.

- **a)** Zahraniční emise vyřadit, u let 2004–2007 to výslovně přiznat. *(doporučujeme)*
- **b)** Nechat, jak to je.

**Odpověď:** a) zahraniční emise vyřadit, roky 2004–2007 přiznat.

### 5. Státní dluh: jeden rok úroku, nebo celá doba splatnosti?

Dnes počítáme z každého nově vydaného dluhopisu jen jeden rok úroku. Tak to
doslova říká metodika (§ 3.5), jenže dluhopis se splácí třeba deset let
a úrok se platí každý rok. Náklad je tak nejspíš podhodnocený.

- **a)** Nechat jeden rok. Konzervativní a jednoduché, ve studii to přiznáme.
- **b)** Počítat po celou dobu splatnosti. Přesnější, ale potřebujeme
  emise rozdělené podle splatnosti, a ty teprve musíme dohledat.

**Odpověď:** b) po celou dobu splatnosti, nebo aspoň počítat ze stavu dluhu.

### 6. Úvěry: jeden rok úroku z každého nového úvěru

Stejný problém jako u otázky 5, jen obráceně. Krátké podnikové úvěry se
během roku několikrát obnoví a každé obnovení se počítá jako nový úvěr.
V roce 2019 tvořily polovinu celého nákladu kanálu.

- **a)** Nechat podle metodiky (nové úvěry).
- **b)** Přidat variantu ze stavu úvěrů (kolik dluhu je v daný okamžik
  nesplaceno) a ukázat obě.

**Odpověď:** b) přidat variantu ze stavu úvěrů, a stav jako hlavní.

### 7. Vklady: počítat ze stavu, ne z nových vkladů

U vkladů (§ 5, výhoda koruny) už počítáme ze stavu, ne z nových obchodů, a to
je odchylka od doslovného znění metodiky. Krátké termínované vklady se stále
obnovují: v roce 2023 bylo nových termínovaných vkladů za 1 283 mld. Kč,
přitom na účtech jich leželo 474 mld. Kč. Výpočet z nových obchodů by úrok
nadsadil asi 2,7krát.

- **a)** Schválit výpočet ze stavu. *(doporučujeme)*
- **b)** Vrátit se k novým obchodům.

**Odpověď:** a) výpočet ze stavu.

### 8. Velké podnikové úvěry s delší fixací

ČNB nezveřejňuje sazby u podnikových úvěrů nad 30 mil. Kč s fixací delší než
jeden rok. V roce 2019 to bylo asi 44 z 996 mld. Kč.

- **a)** Nechat mimo výpočet a přiznat to.
- **b)** Dopočítat je jako rozdíl od celku. Pokryje to víc, ale přidá to odhad.

**Odpověď:** a) nechat mimo výpočet a přiznat.

---

## C. Hrubý a čistý náklad

### 9. Jakou část zaplacených úroků odečíst jako příjem tuzemských bank?

Metodika (§ 4) má jako hlavní výsledek čistý náklad: co zaplatili klienti,
minus to, co zůstalo jako příjem bank v Česku (to je přesun peněz uvnitř
země, ne ztráta). Úvěry (3.3) i vklady (§ 5) jsou zatím spočítané hrubě.
Údaj, kolik z úrokového rozdílu zůstává bankám v Česku, nemáme. Nejbližší,
co rešerše našla, je odhad Národní banky Slovenska z roku 2008: po přijetí
eura banky přijdou asi o 4,9 mld. Sk ročně (8,2 % hrubého příjmu za rok
2007). Ten se ale týká výměny měn a měnových derivátů, ne úroků, takže na
úrokové kanály přímo nesedí.

- **a)** Uvést zatím jen hrubý náklad a čistý doplnit, až najdeme zdroj
  pro Česko. *(doporučujeme)*
- **b)** Jinak, napiš jak (třeba konkrétní zdroj, který znáš).

**Odpověď:** a) zatím hrubě, ale symetricky: i u vkladů hrubě a čistě.

---

## D. Evropské fondy (kanál 3.6)

Kurzové rozdíly z evropských peněz se počítají uvnitř Národního fondu
ministerstva financí a nikde se veřejně nevykazují. Státní závěrečný účet
za rok 2019 (příloha H, kap. 312) jen říká, že kurzové ztráty pokryly dřívější
kurzové zisky. Odhad NERV z roku 2024 (70 mld. Kč za 2014–2020) neuvádí zdroj
ani metodu, takže ho nepoužijeme.

### 10. Co má kanál měřit?

- **a)** Skutečné kurzové zisky a ztráty Národního fondu při výměně
  evropských plateb. *(doporučujeme)*
- **b)** Kolik korun alokace v eurech ztratila nebo získala posilováním
  koruny. Tohle je z velké části zdánlivý jev: kdyby Česko mělo euro,
  stejný efekt by se projevil vyšší inflací. Jako náklad by to výsledek
  nadsadilo.

**Odpověď:** a) skutečné kurzové zisky a ztráty Národního fondu.

### 11. Požádat ministerstvo financí o data?

Data má jen ministerstvo financí. Dá se o ně požádat podle zákona
o svobodném přístupu k informacím (106/1999 Sb.): roční kurzové zisky
a ztráty Národního fondu za roky 2004–2025. Žádost musí podat člověk, ne
agent.

- **a)** Ano, podá ji Mikuláš nebo někdo z iniciativy (napiš kdo), text
  žádosti připravíme.
- **b)** Ne.

**Odpověď:** a) ano, podat oficiálně za spolek.

### 12. Když data nebudou

- **a)** Kanál výslovně vyřadit s odůvodněním (stejně jako 3.4) a uvést ho
  v metodice mezi otevřenými otázkami. *(doporučujeme)*
- **b)** Jinak, napiš jak.

**Odpověď:** a) kanál vyřadit s odůvodněním.

### 13. Hrubý odhad z plateb Evropské komise?

Dal by se spočítat přibližný odhad z plateb Komise a kurzu se zpožděním.
Museli bychom ale domýšlet, kdy přesně platby přišly, proto jsme ho nedělali.

- **a)** Nedělat. *(doporučujeme)*
- **b)** Spočítat a výslovně ho označit jako odhad.

**Odpověď:** a) nedělat.

---

## Co rozhodneme sami (jen pro informaci)

- archivní kopie zdrojů v archive.org (kde to jde, založíme je),
- jestli sazby ECB u zemí před přijetím eura opravdu patří k obchodům
  v jejich národní měně (ověříme u ECB, souvisí s otázkou 1),
- drobné volby popsané v [`skripty/README.md`](skripty/README.md).

Pokud chceš rozhodnout i některou z nich, napiš.
