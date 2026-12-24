# Dotazník k metodice: výhody koruny bez vlastního kanálu (§ 5)

Stav k 24. 12. 2026, větev `vyhody-koruny`. Metodika v § 5 říká, že od
vrstvy 1 odečteme výhody koruny. Úroky z vkladů a levnější státní dluh už
spočítané máme. Zbývají dvě výhody, u kterých metodika předepisuje převzaté
odhady:

- **kurzový závazek ČNB 2013–2017:** dopad podle analýz ČNB, náklad
  intervencí zvlášť,
- **vlastní měnová politika v krizích (2008–2009, 2020, 2022):** převzaté
  odhady, a kde chybí, popis.

Odhady jsme sebrali a ověřili u zdroje. Jak je do studie započítat,
metodika neříká. Než to zapíšeme do `METODIKA.md`, potřebujeme tvůj názor.

| Co | Kde |
|---|---|
| převzaté odhady | [`zdroje/odhady.csv`](zdroje/odhady.csv), kanály `5-zavazek` (`s1_o062` až `s1_o091`) a `5-mena-politika` (`s1_o092` až `s1_o103` a dřívější řádky) |
| zdroje | [`zdroje/manifest.csv`](zdroje/manifest.csv) |
| náklad intervencí ČNB po letech a za tři okna | [`skripty/vyhody_koruny.py`](skripty/vyhody_koruny.py), [`vysledky/vyhody_koruny_zavazek_*.csv`](vysledky/) |
| popis | [`skripty/README.md`](skripty/README.md), oddíl „§ 5: výhody koruny, které nejsou kanálem“ |

Odpovídá se jako minule: písmeno varianty, případně pár slov, sem nebo
zprávou. Kde máme doporučení, je u varianty napsané.

## Co jsme našli

### Kurzový závazek

Nejpodrobnější odhad dopadu je od ČNB (Brůha a Tonner, CNB WP 4/2017,
model g3, rozdíl proti simulaci bez závazku):

| | 2014 | 2015 |
|---|---:|---:|
| inflace CPI, p. b. | +1,2 | +1,8 |
| růst reálného HDP, p. b. | +1,2 | +0,6 |
| růst reálné spotřeby domácností, p. b. | +1,4 | +0,9 |
| míra nezaměstnanosti, p. b. (alternativní model) | −0,3 | −1,2 |

Podle obou modelů ČNB by inflace bez závazku byla v letech 2014 a 2015
záporná. Empirické metody (syntetická kontrola) dávají u inflace podobný
směr, u HDP a nezaměstnanosti slabé nebo nevýznamné výsledky. Jiní autoři
dostali u inflace 0 až 1 p. b. a u HDP od nevýznamného efektu po
významný efekt v roce 2015 (přehled ve WP 4/2017).

Náklad intervencí podle Ročních zpráv o výsledku hospodaření ČNB, mil. Kč:

| | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 |
|---|---:|---:|---:|---:|---:|---:|
| saldo kurzových rozdílů | 46 626 | 42 815 | −17 480 | 22 864 | −270 981 | 42 262 |
| hospodářský výsledek ČNB | 73 116 | 56 560 | −549 | 46 469 | −243 243 | 1 790 |

ČNB nakoupila během závazku přibližně 75 mld. EUR. Ztrátu z roku 2017
označuje za účetní a nerealizovanou, bez přímého dopadu na veřejné finance.

### Měnová politika v krizích

Kontrafakt „Česko v eurozóně s měnovou politikou ECB“ pro žádnou ze tří
krizí nikdo nespočítal. Máme:

- **2008–2009:** jen popis (ČNB 2009: úrokový diferenciál vůči eurozóně
  se otevřel v polovině 2008). Pro Slovensko syntetická kontrola: odklad eura
  o rok by mu v recesi 2009 přinesl asi 2 % HDP (`s2_o21`).
- **2020:** jen popis (ČNB 2021: oslabení koruny zafungovalo jako
  automatický stabilizátor; koruna na 27 CZK/EUR).
- **2022:** simulace ČNB „ČNB nezvyšuje sazby“: inflace by v 3. čtvrtletí
  2022 byla o víc než 7 p. b. vyšší, s neukotvenými očekáváními o 13 p. b.
  Není to kontrafakt eurozóny, ECB ale do července 2022 sazby nezvedala.
  Proti tomu: ceny v ČR rostly od 7/2021 do 10/2022 asi o 2 p. b. víc než
  na Slovensku a ČNB v roce 2022 prodala 25,5 mld. EUR proti oslabení koruny.
- Obecné odhady z dřívější rešerše: MMF (produkční mezera kolísá o 1,7 %
  s vlastní politikou a o 1,9 % se společnou, `s1_o008`), ČNB 2019 (inflace
  by kolísala víc, `s1_o019`), NBS 2006 pro Slovensko (ztráta vlastní měnové
  politiky 0,041 % HDP ročně, `s1_o049`).

## Otázky

### 1. Dopad kurzového závazku: započítat v korunách, nebo popsat?

Závazek šel udělat jen s vlastní měnou. Simulace ČNB ale srovnává „ČNB se
závazkem“ s „ČNB bez závazku“, ne s eurozónou. V eurozóně by v téže době
působila měnová politika ECB (záporné sazby, nákupy aktiv od 2015).

- **a)** Popsat v textu s rozsahem odhadů, v korunách nepřevádět.
  *(doporučujeme: kontrafakt odhadů neodpovídá srovnání s eurem)*
- **b)** Převést přírůstek HDP z modelu g3 (1,2 a 0,6 p. b. růstu) na
  koruny a odečíst ve vrstvě 1 jako výhodu koruny.
- **c)** Převést jako citlivost, hlavní varianta podle a.

### 2. Náklad intervencí ČNB: jak ho uvést?

Metodika říká „náklad intervencí uvádíme zvlášť“. Kurzová ztráta ČNB je
účetní. ČNB ji podle svých slov ponechá v bilanci a uhradí z budoucích
zisků; v roce se ztrátou neodvádí nic do státního rozpočtu (Roční zpráva
2015).

- **a)** Uvést v textu vedle výhody, do součtu nezapočítávat.
  *(doporučujeme: metodika ho drží zvlášť a jde o účetní, nerealizovanou
  ztrátu)*
- **b)** Saldo kurzových rozdílů za okno z otázky 3 odečíst od výhody
  závazku.
- **c)** Jako b, ale hospodářský výsledek ČNB místo salda kurzových rozdílů
  (zahrnuje i výnosy z rezerv a náklady na sterilizaci).

### 3. Za jaké období náklad intervencí sčítat?

Saldo kurzových rozdílů zahrnuje všechny měny rezerv a v roce 2013 i měsíce
před závazkem. Pozdější kurzové ztráty (např. 2021, 2022) vznikají i na
rezervách nakoupených za závazku, oddělit je ale nejde.

- **a)** 2013–2017, roky platnosti závazku: saldo −176 156 mil. Kč,
  hospodářský výsledek −67 647 mil. Kč. *(doporučujeme)*
- **b)** Jen 2017, ztráta po ukončení: −270 981 mil. Kč, resp.
  −243 243 mil. Kč.
- **c)** 2013–2018: −133 894 mil. Kč, resp. −65 857 mil. Kč.
- **d)** Jinak, napiš jak.

### 4. Měnová politika v krizích: jak?

- **a)** Popisně s převzatými čísly po krizích, bez převodu na koruny.
  *(doporučujeme: kontrafakt eurozóny pro Česko nikdo nespočítal)*
- **b)** Jako a, a navíc odhad NBS 0,041 % HDP ročně (rozsah 0,024 až
  0,058) × HDP Česka po letech jako citlivost. Odhad je ex ante pro
  Slovensko, ne pro Česko.
- **c)** Použít simulaci ČNB pro rok 2022 jako horní mez, přestože
  srovnává s nečinností ČNB, ne s ECB.

### 5. Rok 2022 jako protiargument

Vyšší růst cen v ČR než na Slovensku a intervence proti oslabení koruny
mluví proti tomu, že koruna v roce 2022 pomohla. ČNB rozdíl proti
Slovensku vysvětluje poptávkou, ne měnovým režimem.

- **a)** Uvést v diskusi vedle výhod, s výhradou o kauzalitě.
  *(doporučujeme)*
- **b)** Neuvádět, kauzalita není doložená.
