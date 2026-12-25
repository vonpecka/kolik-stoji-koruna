# Dotazník k metodice: vrstva 2, převzaté odhady dopadu eura na HDP (§ 8)

Stav k 25. 12. 2026, větev `vrstva-2-hdp`. Metodika v § 8 říká, že převezmeme
publikované odhady dopadu eura na úroveň HDP Česka, hlavně od Úřadu vlády
a ČNB, nepřepočítáme je a uvedeme rozsah a zdroj. Odhady jsme sebrali
a každé číslo ověřili v PDF zdroje. Metodika ale neříká, které z nich tvoří
„rozsah“ a jak naložit s odhady pro jiné země. Než to zapíšeme do
`METODIKA.md`, potřebujeme tvůj názor.

| Co | Kde |
|---|---|
| převzaté odhady | [`zdroje/odhady.csv`](zdroje/odhady.csv), kanál `8` (nové řádky `s1_o104` až `s1_o119`) |
| zdroje | [`zdroje/manifest.csv`](zdroje/manifest.csv) |
| přehledová tabulka po skupinách | [`vysledky/vrstva_2_hdp.md`](vysledky/vrstva_2_hdp.md), generuje ji [`skripty/vrstva_2.py`](skripty/vrstva_2.py) |

Odpovídá se jako minule: písmeno varianty, případně pár slov, sem nebo
zprávou. Kde máme doporučení, je u varianty napsané.

## Co jsme našli

**Úřad vlády a ČNB vlastní číslo pro úroveň HDP skoro nemají.** Vládní
Vyhodnocení plnění maastrichtských kritérií (ročníky 2005–2025, kde byly
k dispozici) i Strategie přistoupení k eurozóně (2003, 2007) uvádějí přínosy
jen slovně (`s1_o107`, `s1_o109`). Jediný číselný odhad úřadu je rozpětí
0,7–2 % HDP v analýze Úřadu vlády z roku 2014 (`s1_o009`, `s1_o010`), které
samo jen shrnuje cizí studie. Z Analýz sladěnosti ČNB (2005–2025) má
modelovou simulaci jen ročník 2019 (box Brůha a Tonner). Ukazuje „mírně
kladný“ vliv na úroveň HDP, číslo neuvádí a výsledek dává jen jako průměrný
růst (`s1_o018`). Podkladová studie CNB WP 19/2018 předpokládá zvýšení
vývozu o 8,6 % a úroveň HDP ukazuje jen v grafech růstu (`s1_o104`,
`s1_o105`).

**Číslo NERV „1–1,5 % HDP“ jsme u zdroje nenašli.** NERV (2024) ho připisuje
Analýze sladěnosti 2019. Tam ani v podkladové studii ČNB není, prošli jsme
text i grafy (`s1_o042`, `s1_o105`).

**Číselné odhady pro Česko** jsou od Semeráka a Švejnara (2011): 0,9–3,2 %
úrovně HDP tři roky po přijetí eura, podle roku vstupu a scénáře úroků
(`s2_o02` až `s2_o09`).

**Srovnatelné země:**

- Maďarsko, MNB 2002: +0,6–0,9 p. b. růstu ročně po 20 let (`s1_o110`, `s1_o111`).
- Polsko, NBP 2009: +1,5–2,5 % až +7,5 % úrovně HDP dlouhodobě (`s1_o116`, `s1_o117`).
- MMF 2004: „až 20–25 %“ HDP za 20 let pro většinu středoevropských zemí, Česko výslovně nejmenuje (`s1_o119`).
- Slovensko: ex ante NBS 2006 7–20 % (`s1_o050`). Ex post NBS 2018 jen +0,17 p. b. růstu HDP na obyvatele ročně (`s1_o114`) a „asi o polovinu méně, než se čekalo“ (`s1_o115`).

**Nezískali jsme:**

- tabulku po zemích z MMF Occasional Paper 234 (2005),
- zprávu NBP z roku 2004,
- studii Lietuvos bankas,
- odhad DG ECFIN pro nové členské státy.

U prvních tří server odmítl stažení nebo archiv neměl plný text. Odhad DG
ECFIN jsme nenašli.

## Otázky

### 1. Co bude „rozsah“ pro Česko

Tabulka teď uvádí 0,7–3,2 % úrovně HDP, tedy nejmenší a největší číslo ze
skupiny „Česko: úroveň HDP“ (Úřad vlády 2014, NERV 2024, Semerák a Švejnar
2011). Rozpětí Úřadu vlády přitom samo obsahuje Semeráka a Švejnara, takže se
čísla překrývají.

- **A** (doporučujeme): rozsah ze všech publikovaných čísel pro Česko
  (0,7–3,2 %), s výslovnou poznámkou o překryvu a o tom, že nejde o interval
  spolehlivosti.
- **B**: jen úřední zdroje (Úřad vlády 2014: 0,7–2 %); Semerák a Švejnar
  jako citlivost.
- **C**: jen primární modelové odhady (Semerák a Švejnar: 0,9–3,2 %); Úřad
  vlády a NERV jako sekundární citace.

### 2. Číslo NERV 1–1,5 %

- **A** (doporučujeme): ponechat v tabulce s výhradou, že v citovaném zdroji
  není, a do rozsahu ho nepočítat.
- **B**: vyřadit z tabulky, zmínit jen v poznámce.
- **C**: ponechat beze změny.

### 3. Odhady pro jiné země

- **A** (doporučujeme): samostatná tabulka „srovnatelné země“, na Česko je
  nepřevádíme. U Slovenska uvedeme vedle sebe ex ante a ex post, aby bylo
  vidět, jak se očekávání naplnila.
- **B**: slovenský ex post odhad (NBS 2018) použít jako kotvu, která
  koriguje české ex ante odhady.

### 4. Odhady v p. b. růstu ročně (MNB, NBP, NBS 2018, ČNB AS 2019)

Metodika mluví o úrovni HDP, tyto zdroje uvádějí růst.

- **A** (doporučujeme): uvádět je zvlášť jako růst, na úroveň je
  nepřepočítávat (§ 8: nepřepočítáváme).
- **B**: přepočítat na úroveň HDP za stanovený horizont. To by byl vlastní
  výpočet, ne převzatý odhad.

### 5. Přepočet do korun (Úřad vlády 2014: 25–60 mld. Kč ročně, 260–560 mld. Kč kumulativně)

- **A** (doporučujeme): uvést jako převzatý údaj s rokem 2013, bez
  aktualizace na dnešní HDP.
- **B**: uvádět vrstvu 2 jen v % HDP, korunové částky vynechat. Čtenář by je
  jinak mohl sčítat s vrstvou 1.

### 6. Nerecenzované a záporné odhady

Aytug (2026) je nerecenzovaný preprint s průměrem −6,5 % úrovně HDP za
20 let pro země eurozóny (`s2_o36`).

- **A** (doporučujeme): ponechat v tabulce srovnatelných zemí s označením
  „preprint“.
- **B**: vyřadit všechny nerecenzované práce.

### 7. Mezery

- **A** (doporučujeme): stačí to, co máme. Mezery uvedeme v textu.
- **B**: dohledat MMF OP 234 a NBP 2004 jinou cestou. Víš o přístupné
  kopii?
