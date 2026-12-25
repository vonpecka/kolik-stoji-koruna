# Dotazník k metodice: test robustnosti syntetickou kontrolou (§ 6)

Stav k 25. 12. 2026, větev `synteticka-kontrola`. Metodika v § 6 říká jen
tolik: „Test robustnosti: metoda syntetické kontroly. Srovnávanou proměnnou
je reálný HDP na obyvatele v paritě kupní síly.“ Výpočet jsme navrhli
a spočítali. Výsledek je test robustnosti, ne vrstva 1 ani vrstva 2,
a s ničím se nesčítá. Metodika ale neurčuje, kterou zemi testujeme, s jakými
srovnávacími zeměmi, za jaké období ani s jakými prediktory. Než to zapíšeme
do `METODIKA.md`, potřebujeme tvůj názor.

| Co | Kde |
|---|---|
| skript | [`skripty/synteticka_kontrola.py`](skripty/synteticka_kontrola.py) |
| souhrn po zemích a specifikacích | [`vysledky/synteticka_kontrola_souhrn.csv`](vysledky/synteticka_kontrola_souhrn.csv) |
| skutečná a syntetická řada po letech | [`vysledky/synteticka_kontrola_po_letech.csv`](vysledky/synteticka_kontrola_po_letech.csv) |
| data | Eurostat `nama_10_pc`, v [`zdroje/manifest.csv`](zdroje/manifest.csv) pod `eurostat_nama_10_pc_pps_clv` |
| literatura | [`zdroje/odhady.csv`](zdroje/odhady.csv), kanál `6-synt` (`s2_o13` až `s2_o41`) |

Odpovídá se jako minule: písmeno varianty, případně pár slov, sem nebo
zprávou. Kde máme doporučení, je u varianty napsané.

## Co jsme spočítali

**Způsob.** Česko euro nepřijalo, takže nemá rok, od kterého by se dal měřit
účinek. Skript proto pro každou zemi ze skupiny srovnávacích zemí (§ 6)
odhaduje účinek jejího skutečného přijetí eura. Syntetická kontrola je
vážený průměr zemí bez eura, Česko mezi nimi. Mezera mezi skutečným
a syntetickým HDP na obyvatele po přijetí eura je odhad účinku. Tak to
dělají Žúdel a Melioris (2016) pro Slovensko (`s2_o20`) a Muchová a Šuláková
(2022) pro Pobaltí (`s2_o34`).

**Hlavní specifikace (návrh):**

- **Proměnná:** HDP na obyvatele ve stálých PPS roku 2015. Úroveň v PPS
  v roce 2015 (`CP_PPS_EU27_2020_HAB`) krát objemový index na obyvatele
  (`CLV_I15_HAB`). Úroveň v PPS jde srovnávat mezi zeměmi, objemový index
  v čase a jejich součin obojí. Běžné PPS vyjadřují úroveň vůči průměru EU
  v daném roce, takže růst v nich není reálný.
- **Léčené země a rok:** SK 2009, SI 2007, EE 2011, LV 2014, LT 2015, HR 2023
  (rok přijetí eura).
- **Pool:** země EU ve střední a východní Evropě bez eura: BG, CZ, HR, HU,
  PL, RO. Vyřazujeme ty, které do konce období vstoupily do ERM II nebo
  přijaly euro.
- **Období:** 1995 (první rok řad v PPS) až rok před přijetím eura;
  po přijetí do roku 2019, Chorvatsko 2023–2025.
- **Prediktory:** jen HDP na obyvatele ve všech letech předperiody (váhy
  minimalizují součet čtverců rozdílů, matice V je jednotková).
- **Inference:** placebo v prostoru. Každého dárce postupně „léčíme“
  a p-hodnota je pořadí poměru RMSPE po a před léčbou.

**Výsledek hlavní specifikace:**

| Země | Období po | Mezera, průměr | RMSPE před | p | Váhy |
|---|---|---|---|---|---|
| SK | 2009–2019 | +12,3 % | 3,2 % | 0,29 | CZ 0,29, HR 0,29, RO 0,42 |
| SI | 2007–2019 | −4,0 % | 4,1 % | 0,71 | CZ 0,98, HU 0,02 |
| EE | 2011–2019 | +19,0 % | 10,5 % | 0,43 | CZ 0,07, HR 0,93 |
| LV | 2014–2019 | +6,4 % | 13,2 % | 1,00 | HR 0,22, RO 0,78 |
| LT | 2015–2019 | +10,3 % | 11,5 % | 0,86 | CZ 0,04, PL 0,78, RO 0,18 |
| HR | 2023–2025 | +3,1 % | 5,3 % | 0,60 | HU 0,73, RO 0,27 |

Co z toho plyne:

- **Slovensko vychází podobně jako u Žúdela a Melioris.** U nich +10 % HDP na
  obyvatele do roku 2011, dvě třetiny už v roce 2008. U nás je mezera v roce
  2008 +5,2 % a v roce 2011 +13,2 %. Ve variantě s léčbou od vstupu do ERM II
  vychází +9,4 % v roce 2008 a +11,4 % v roce 2011. Do roku 2019 se mezera
  zmenšuje na +7,9 %.
- **Žádný výsledek není statisticky významný.** S pěti až šesti dárci je
  nejmenší možná p-hodnota 1/7 = 0,14. Test proto může říct „mezera je velká
  vzhledem k placebům“, ne „je významná na 5 %“.
- **Pobaltí sedí špatně.** RMSPE před přijetím eura je 10–13 %, protože
  boom a propad kolem roku 2009 žádná kombinace dárců nenapodobí. Mezery
  pobaltských zemí proto o účinku eura mnoho neříkají.
- **Výsledek Slovenska závisí na základním roce PPS.** Se stálými PPS 2020
  je průměrná mezera +4,2 %, s běžnými PPS +8,2 % (souhrn, specifikace
  `zaklad_2020` a `bezne_pps`). Váhy se se základním rokem mění, protože se
  mění relativní úrovně zemí.

Citlivosti jsou v souhrnu ve sloupci `specifikace`: `erm2` (léčba od
prvního celého roku v ERM II), `konec_posledni` (konec v roce 2025),
`siroky_pool` (pool rozšířený o SE, NO a IS), `zaklad_2020` a `bezne_pps`.

**Ověření.** Váhy Slovenska jsme přepočítali nezávisle. Řady jsme vzali
vlastním čtením souboru z Eurostatu a váhy výčtem všech podmnožin dárců
místo optimalizace ve skriptu. Váhy se shodují na čtyři desetinná místa
a průměrná mezera na tři (test `test_nezavisly_prepocet_slovenska`).

## Otázky

### 1. Kterou zemi testujeme

- **A** (doporučujeme): účinek skutečného přijetí eura u srovnávacích
  zemí (SK, SI, EE, LV, LT, HR), s Českem mezi dárci. Hlavní je Slovensko,
  stejně jako jinde v § 6. Odpovídá to literatuře pro naše země (Žúdel
  a Melioris 2016, Muchová a Šuláková 2022). Výsledek neříká, kolik by euro
  přineslo Česku. Říká, jestli u podobných zemí přijetí eura zanechalo
  v HDP stopu, kterou nevysvětlí vývoj zemí bez eura, Česka mezi nimi.
- **B**: Česko proti syntetické eurozóně. Syntetické Česko by se sestavilo
  ze zemí eurozóny a mezera by byla náklad koruny. Nedoporučujeme:
  všichni dárci by byli „léčení“, každý od jiného roku, a metoda
  předpokládá dárce bez léčby. Řady v PPS navíc začínají rokem 1995, takže
  pro zakládající členy eurozóny by předperioda měla jen čtyři roky.
  Fernández a García-Perea (2015, `s2_o13`) a Gabriel a Pessoa (2024,
  `s2_o23`) postupují obráceně: léčí země eurozóny a dárci jsou vyspělé
  země bez eura.
- **C**: A jako hlavní a B jako doplněk s výslovnou výhradou.

### 2. Rok léčby

Slovensko vstoupilo do ERM II 28. 11. 2005, Slovinsko, Estonsko a Litva
28. 6. 2004, Lotyšsko 2. 5. 2005, Chorvatsko 10. 7. 2020 (ECB).

- **A** (doporučujeme): rok přijetí eura jako hlavní, první celý rok v ERM II
  jako citlivost (anticipace, kterou u Slovenska popisují Žúdel a Melioris).
- **B**: první celý rok v ERM II jako hlavní.

### 3. Pool dárců

- **A** (doporučujeme): BG, CZ, HR, HU, PL, RO. Ze sledovaného období
  vyřazujeme země, které vstoupily do ERM II nebo přijaly euro (proto
  konec 2019: BG a HR vstoupily do ERM II v roce 2020).
- **B**: A rozšířené o evropské země bez eura mimo ERM II (SE, NO, IS;
  Švýcarsko nemá v `nama_10_pc` údaje v PPS, Dánsko je v ERM II). Pomůže
  Slovinsku, které je od roku 1999 nad úrovní všech východních dárců, a dárců je víc
  pro placebo (nejmenší p = 0,10). Bohaté země ale ostatním zemím
  dostávají jen malé váhy.
- **C**: širší pool i mimo Evropu (země OECD), jako Fernández a García-Perea.
  Potřebovali bychom jiný zdroj dat než Eurostat.

### 4. Předperioda

- **A** (doporučujeme): od roku 1995, protože dřív Eurostat řady v PPS
  nemá. U Slovinska, Estonska a Litvy ve variantě s ERM II to je jen
  devět let.
- **B**: od roku 1990 z Penn World Table nebo Světové banky. Byl by to nový
  zdroj a začátek by spadal do transformační recese.

### 5. Prediktory

- **A** (doporučujeme): jen HDP na obyvatele ve všech letech předperiody.
  Je to nejjednodušší specifikace a nemá žádné volné parametry.
- **B**: přidat strukturální prediktory jako Abadie a kol.: podíl investic,
  otevřenost, vzdělání, podíl průmyslu, růst populace. Vyžaduje to
  vnořenou optimalizaci matice V. Ve standardní knihovně jde napsat, ale je
  pomalá. Navrhli bychom pro ni výjimku: numpy a scipy jen v tomto skriptu.

### 6. Konec období

- **A** (doporučujeme): rok 2019 jako hlavní, poslední rok dat (2025) jako
  citlivost. Pandemie zasáhla země různě (cestovní ruch v Chorvatsku)
  a v roce 2020 vstoupily BG a HR do ERM II, takže pool se zmenší na CZ, HU,
  PL a RO.
- **B**: poslední rok dat jako hlavní.

### 7. Řada HDP na obyvatele

- **A** (doporučujeme): stálé PPS 2015 jako hlavní, stálé PPS 2020 a běžné
  PPS jako citlivost. Rok 2015 je před pandemií.
- **B**: stálé PPS 2020.
- **C**: běžné PPS. Srovnání mezi zeměmi je v nich přesné v každém roce,
  růst v čase v nich ale není reálný.

### 8. Co uvádět ve studii

- **A** (doporučujeme): jen země s RMSPE před léčbou do 5 % (dnes SK, SI,
  HR). Pobaltí uvést v poznámce jako nevyhodnotitelné. P-hodnoty uvádět
  s výhradou, že s tak malým poolem nemůžou klesnout pod 0,14.
- **B**: všechny země bez prahu.
- **C**: jen Slovensko.

### 9. Vztah k vrstvě 2

- **A** (doporučujeme): samostatná tabulka v části o robustnosti
  a v textu srovnání se slovenskými odhady z vrstvy 2 (NBS 2006 ex ante,
  NBS 2018 ex post) a s literaturou v kanálu `6-synt`. Nic se nesčítá ani
  nepřevádí na Česko.
- **B**: použít slovenskou mezeru jako horní mez rozsahu vrstvy 2 pro
  Česko. Nedoporučujeme, byl by to vlastní odhad pro Česko, a ten § 8
  nepřipouští.
