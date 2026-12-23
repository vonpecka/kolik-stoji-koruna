# Dotazník k metodice: kanály 3.1 a 3.2

Stav k 23. 12. 2026, větev `kanal-3-1-3-2`. Kanály 3.1 (konverze měn)
a 3.2 (kurzové zajištění) mají první výpočet. Na rozdíl od úrokových kanálů
nestojí na rozdílu sazeb proti srovnávací zemi, ale na jednotkových
nákladech (spread, marže), pro které veřejná časová řada neexistuje.
Výsledek proto hodně závisí na tom, jaké parametry zvolíme. Než je
zapíšeme do `METODIKA.md` jako verzi 4, potřebujeme tvůj názor.

| Co | Kde |
|---|---|
| výpočet 3.1 | [`skripty/kanal_3_1_konverze.py`](skripty/kanal_3_1_konverze.py) |
| výpočet 3.2 | [`skripty/kanal_3_2_zajisteni.py`](skripty/kanal_3_2_zajisteni.py) |
| vzorce, parametry, zdroje, ověření | [`skripty/README.md`](skripty/README.md), oddíl „Kanály 3.1 a 3.2“ |
| výsledky po letech a po scénářích | [`vysledky/kanal_3_1_konverze_*.csv`](vysledky/), [`vysledky/kanal_3_2_zajisteni_*.csv`](vysledky/) |
| zdroje parametrů | [`zdroje/odhady.csv`](zdroje/odhady.csv) (identifikátory v závorkách níž) |

Odpovídá se jako minule: písmeno varianty, případně pár slov, sem nebo
zprávou. Kde máme doporučení, je u varianty napsané.

## Co zatím vychází

Scénář B (euro od 2009), roky 2009–2024 (2025 zatím chybí, viz otázka 9),
nominálně v mld. Kč, hrubě:

| Kanál | Nízká | Střední | Vysoká |
|---|---:|---:|---:|
| 3.1 konverze, firmy (obchod s eurozónou) | 68,1 | 170,3 | 340,6 |
| 3.1 konverze, domácnosti (cesty) | 11,7 | 26,3 | 46,8 |
| 3.2 zajištění (přirážka forwardu) | 5,8 | 21,0 | 87,3 |

Střední varianta 3.1 dává 0,19–0,24 % HDP ročně. Úřad vlády odhadl
0,22 % HDP (2013, `s1_o001`), NBS ex post pro Slovensko 0,3 % HDP
(`s3_o36`). Rozpětí mezi variantami je přitom větší než kterýkoli
z úrokových kanálů, takže na volbě parametrů záleží víc než na čemkoli
dalším v těchto dvou kanálech.

---

## A. Kanál 3.1: konverze měn

### 1. Co je expozice firem?

Teď násobíme spreadem celý obrat zboží a služeb s eurozónou (vývoz + dovoz),
stejně jako Úřad vlády 2014. Část obratu se ale nekonvertuje vůbec: firma
s eurovými tržbami i eurovými náklady (dovoz, eurový úvěr, 49 % úvěrů
podniků je v eurech, `s1_o022`) eura jen přeposílá. Naopak eurové platby
mezi tuzemskými firmami (kolem 20 % plateb, `s4_o20`) v obratu nejsou.

- **a)** Celý obrat s eurozónou, jako teď. Jednoduché a srovnatelné
  s Úřadem vlády; přirozené zajištění a tuzemské eurové platby se zhruba
  vyruší, kvantifikovat to neumíme. *(doporučujeme)*
- **b)** Jen čistá pozice (vývoz − dovoz s eurozónou). Spodní mez, nejspíš
  příliš nízká: každá firma konvertuje svou pozici, ne pozici ekonomiky.
- **c)** Obrat bank s nefinančními klienty ze šetření BIS (spot CZK/EUR
  3,7 mld. USD denně v dubnu 2025, `s1_o060`). Měří skutečné konverze, ale
  hrubě, i s obchody nadnárodních skupin; za rok vychází řádově
  několikanásobek obratu s eurozónou. Horní mez.

**Odpověď:**

### 2. Spread pro firmy

Varianty 0,10 / 0,25 / 0,50 % z převedené částky. Střední je odhad Úřadu
vlády (25 b. b.), vysoká odpovídá obchodnímu kurzu ČNB pro její klienty
(deviza −0,42 / +0,58 % od středu, `s4_o27`), nízká je předpoklad pro velké
firmy s individuální kotací. Studie o spreadech pro firmy na EUR/CZK jsme
nenašli (`s4_n05`).

- **a)** Ponechat tři varianty, hlavní střední. *(doporučujeme)*
- **b)** Jiné hodnoty, napiš jaké, případně odkud (zkušenost, dotaz na
  banky, SP ČR).

**Odpověď:**

### 3. Má spread v čase klesat?

Teď je konstantní 2004–2025. Konkurence (platební instituce, online
konverze od zhruba 2016) a nařízení EU o poplatcích za konverzi (2019/518)
ho spíš snižovaly, data o vývoji ale nemáme.

- **a)** Konstantní, výhrada v textu. *(doporučujeme, dokud nemáme data)*
- **b)** Lineárně klesající, napiš z kolika na kolik.

**Odpověď:**

### 4. Domácnosti

Výdaje rezidentů na cesty do eurozóny (platební bilance, od 2008) × 1,0 /
2,25 / 4,0 %. Nízká je platba kartou s nízkým poplatkem (`s4_o29`), střední
lístek bank (`s4_o28`), vysoká horní hrana lístku a hotovost (`s4_o25`,
`s4_o26`). Chybí převody domácností a nákupy v eurech z domova (e-shopy),
objem jsme nenašli. Podíl DCC také ne (`s4_n03`).

- **a)** Ponechat, chybějící položky uvést jako mezeru. *(doporučujeme)*
- **b)** Doplnit odhad e-shopů a převodů, i bez přímých dat (napiš jak).

**Odpověď:**

---

## B. Kanál 3.2: kurzové zajištění

### 5. Přirážka forwardu: chybí zdroj

Náklad zajištění počítáme jako **přirážku forwardu nad spotový spread**:
zajištěný vývoz se převádí forwardem místo spotu, spotový spread za něj
už nese kanál 3.1. Typickou marži bank na forwardech EUR/CZK jsme nenašli,
ceníky uvádějí jen horní mez 2,5–4,5 % nominálu (`s4_o23`, `s4_o24`,
`s4_n01`). Varianty 0,05 / 0,15 / 0,50 % jsou čistý předpoklad.

- **a)** Ponechat předpoklad a výslovně ho tak označit.
- **b)** Zjistit typickou marži jinak: dotaz na SP ČR nebo ČBA, rozhovor
  s treasury velké firmy. *(doporučujeme, napiš, jestli někoho znáš)*
- **c)** Kanál uvést jen popisně bez čísla.

**Odpověď:**

### 6. Podíl zajištěného vývozu před 2017

Šetření ČNB a SP ČR dává čísla od 2017 (30–45 %). Pro 2005–2009 máme jen
vzorek velkých exportérů s 88 % (`s1_o059`), který celý vývoz nepokrývá.

- **a)** Konstantní 30 / 36 / 45 % po celé období. *(doporučujeme)*
- **b)** Před 2017 vyšší, napiš kolik.

**Odpověď:**

### 7. Jen vývoz, nebo i dovoz?

Šetření se ptá jen na vývoz. Dovozci se zajišťují taky, jak moc, nevíme.

- **a)** Jen vývoz, dovoz jako mezera. *(doporučujeme)*
- **b)** Dovoz se stejným podílem jako vývoz.

**Odpověď:**

### 8. FX swapy

Swapy CZK/EUR s nefinančními klienty jsou podle BIS větší než forwardy
(5,8 proti 2,0 mld. USD denně, duben 2025, `s1_o061`). Většinou jde o přesun
likvidity, ne o zajištění vývozu, proto je nepočítáme.

- **a)** Nepočítat. *(doporučujeme)*
- **b)** Počítat jejich část, napiš jakou.

**Odpověď:**

---

## C. Obecné

### 9. Rok 2025

Platební bilance podle partnera za 2025 zatím není, ostatní kanály 2025
mají. Ve scénáři B tak 3.1 a 3.2 sčítají 16 let, úrokové kanály 17.

- **a)** Doplnit 2025 odhadem: podíl eurozóny na obchodu 2024 × celkový
  obchod 2025. *(doporučujeme)*
- **b)** Počkat na data a do té doby rok vynechat.

**Odpověď:**
