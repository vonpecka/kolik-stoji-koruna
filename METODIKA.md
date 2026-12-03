# Metodika: Kolik stojí koruna

Verze 3

Tento dokument popisuje, co a jak počítáme, dřív než vzniknou výsledky.
Každá pozdější změna metodiky projde v tomto repozitáři samostatnou větví
a bude zapsaná v tabulce verzí na konci, s důvodem.

## 1. Otázka

Kolik Česko stálo a stojí, že nepoužívá euro, ve srovnání se situací, kdy by
ho používalo?

Odpověď dáváme ve dvou oddělených vrstvách:

- **Vrstva 1: přímý náklad, který jde doložit z dat.** Čistý, po odečtení
  výhod koruny. Uvádíme ho v mld. Kč ročně a kumulativně v dnešní hodnotě.
- **Vrstva 2: makroekonomický kontext.** Převzaté odhady dopadu eura na
  úroveň HDP z odborné literatury. Jde o trvale vyšší úroveň HDP, ne
  o rychlejší růst v každém roce.

Vrstvy se nesčítají. Vrstva 2 zahrnuje i efekty, které vrstva 1 počítá
zvlášť, takže by součet počítal totéž dvakrát.

## 2. Srovnávací situace

Počítáme čtyři scénáře, které se liší rokem, od kterého by Česko používalo
euro:

| Scénář | Začátek |
|---|---|
| A | 1. 1. 2004 |
| B | 1. 1. 2009 |
| C | 1. 1. 2012 |
| D | 1. 1. 2019 |

Rok 2004 je vstup ČR do EU, rok 2009 přijetí eura na Slovensku, rok 2012
začátek po stabilizaci eurozóny po dluhové krizi, rok 2019 poslední celý rok
před pandemií covidu-19. Žádný z těchto roků není jediný
správný. Scénáře slouží k tomu, aby bylo
vidět, jak moc výsledek závisí na zvoleném začátku. Pokud vyjdou podobně, je
závěr robustní. Pokud ne, uvádíme všechny a rozdíl vysvětlujeme.

Scénář A je stylizovaný: v roce 2004 nemohlo Česko euro přijmout, protože
pravidla EU vyžadují nejméně dva roky v mechanismu ERM II. Počítáme ho jako
horní mez časového rozsahu.

Konec období je poslední rok, za který jsou k dispozici úplná data.

### Konverzní kurz

V každém scénáři potřebujeme kurz, kterým by se koruna převedla na euro.
Počítáme dvě citlivostní varianty:

| Varianta | Kurz CZK/EUR |
|---|---|
| K1 | kurz ČNB k poslednímu pracovnímu dni roku před začátkem scénáře |
| K2 | průměr denních kurzů ČNB za dva kalendářní roky před začátkem scénáře |

Například pro scénář B (začátek 1. 1. 2009) je K1 kurz k 31. 12. 2008
a K2 průměr kurzů za roky 2007 a 2008. Zdrojem jsou kurzy devizového trhu
ČNB. Výsledky uvádíme pro obě varianty.

## 3. Vrstva 1: kanály

U každého kanálu počítáme po letech **expozici × jednotkový náklad**, zvlášť
hrubě a čistě (§ 4).

### 3.1 Konverze měn (spready a poplatky)

Jednotkový náklad se mezi skupinami plátců liší o řád, proto se počítá zvlášť:

| Skupina | Expozice | Jednotkový náklad |
|---|---|---|
| firmy, obchod s eurozónou | obrat zahraničního obchodu s eurozónou | kurzový spread pro firemní klienty |
| firmy, eurové obchody mezi tuzemskými firmami | objem tuzemských plateb v eurech | kurzový spread pro firemní klienty |
| domácnosti, hotovost a převody | výdaje při cestách do eurozóny, převody | spread a poplatky pro drobné klienty |
| platební karty | transakce v eurech | poplatek za konverzi |
| dynamická konverze měny (DCC) | podíl transakcí s DCC | přirážka DCC |

Výsledek porovnáme s dřívějšími odhady transakčních nákladů z literatury.

### 3.2 Kurzové zajištění

Náklad zajištění je marže banky na forwardu (spread a poplatky) × objem
zajištěných obchodů.

Forwardové body nejsou náklad. Odrážejí jen úrokový rozdíl mezi korunou
a eurem: kdo si zajistí eura, drží do splatnosti korunu s vyšším úrokem
a ten rozdíl se vyrovná. Započítat forwardové body by náklad nadsadilo
a překrylo by se s kanálem 3.3.

### 3.3 Úroky z úvěrů firem a domácností

Rozdíl sazeb při **stejné době fixace** (nebo splatnosti) v Česku
a ve srovnávacích zemích (§ 6) × objem korunových úvěrů. Počítáme dvě
varianty:

- **Hlavní: ze stavu úvěrů.** Rozdíl sazeb ze stavů × stav korunových
  úvěrů (kolik dluhu je v daném okamžiku nesplaceno). Odpovídá úroku, který
  dlužníci za rok skutečně zaplatí, stejně jako u vkladů (§ 5).
- **Citlivost: z nových úvěrů.** Rozdíl sazeb na nových úvěrech × objem
  nových korunových úvěrů, jeden rok úroku z každého nového úvěru. Krátké
  podnikové úvěry se během roku několikrát obnoví a každé obnovení je nový
  úvěr, takže tahle varianta krátké úvěry nadsazuje a dlouhé podhodnocuje.

Podnikové úvěry nad 30 mil. Kč s fixací delší než jeden rok ve výpočtu
chybí, protože ČNB pro ně sazbu nezveřejňuje. Kolik objemu tím vypadne,
uvádíme u výsledků; dopočet z rozdílu od celku neděláme, přidal by odhad.

**Jedna expozice se nezapočítá dvakrát.** Úvěr v korunách nese úrokový
rozdíl (3.3). Úvěr v eurech u firmy s tržbami v korunách nese zajištění
(3.2) nebo kurzové riziko (3.4), nikdy obojí.

### 3.4 Kurzové riziko nezajištěných firem

Firmy s tržbami v korunách a závazky v eurech nesou kurzové riziko samy.
Kanál započítáme, jen pokud pro něj najdeme spolehlivá data a metodu
(otevřená otázka 2). Jinak ho výslovně vyřadíme s odůvodněním.

### 3.5 Úroky ze státního dluhu

Rozdíl výnosů státních dluhopisů ČR a srovnávacích zemí × korunový státní
dluh, po letech. **Počítá se se znaménkem:** v letech, kdy si Česko půjčovalo
levněji než srovnávací země, jde o výhodu koruny a od výsledku se odečítá.

- **Jen korunové dluhopisy.** Dluhopisy vydané na zahraničních trzích
  (v letech 2008–2012 asi 222 mld. Kč) byly v eurech a úrokový rozdíl
  koruny se na ně nevztahuje, proto je nezapočítáváme. Pro roky 2004–2007
  tabulky Ministerstva financí domácí a zahraniční emise nerozlišují; tyto
  roky obsahují všechny emise a ve studii to uvádíme.
- **Úrok po celou dobu splatnosti.** Z každé emise se úrokový rozdíl
  počítá za každý rok, kdy je dluhopis nesplacený, ne jen za rok vydání.
  Dokud nemáme emise rozdělené podle splatnosti, počítáme ze stavu
  korunového státního dluhu v jednotlivých letech. Krátkodobé nástroje
  peněžního trhu a spořicí dluhopisy zahrnuté nejsou.

### 3.6 Evropské fondy

Skutečné kurzové zisky a ztráty Národního fondu Ministerstva financí při
výměně evropských plateb, se znaménkem. Pohyb kurzu mohl vyjít i ve
prospěch Česka.

Neměříme, kolik korun alokace v eurech ztratila nebo získala posilováním
koruny. To je z velké části zdánlivý jev: kdyby Česko mělo euro, stejný
efekt by se projevil vyšší inflací, a jako náklad by výsledek nadsadil.

Kurzové rozdíly Národního fondu se veřejně nevykazují. O data za roky
2004–2025 požádáme Ministerstvo financí podle zákona o svobodném přístupu
k informacím. Když je nedostaneme, kanál výslovně vyřadíme s odůvodněním
a uvedeme ho mezi otevřenými otázkami (§ 10). Hrubý odhad z plateb
Evropské komise a zpožděného kurzu nepočítáme, museli bychom domýšlet,
kdy platby přišly.

## 4. Hrubý a čistý náklad

- **Hrubý náklad** je to, co zaplatili klienti.
- **Čistý náklad pro společnost** je hrubý náklad minus ta část, která
  zůstala jako příjem tuzemských bank. Ta je přesunem peněz uvnitř
  ekonomiky, ne ztrátou.

Uvádíme obojí. Hlavním výsledkem je čistý náklad.

Zdroj, kolik z úrokového rozdílu zůstává tuzemským bankám, pro Česko zatím
nemáme. Do té doby uvádíme u úrokových kanálů (3.3 a § 5) jen hrubý
náklad a čistý doplníme, až zdroj najdeme. Postup je **symetrický**: co
odečteme jako příjem bank u úvěrů, odečteme jako náklad bank i u vkladů.

## 5. Výhody koruny a náklady eura

Od vrstvy 1 se odečítají výhody koruny:

| Výhoda | Jak ji započítáme |
|---|---|
| levnější státní dluh v části období | v kanálu 3.5, se znaménkem |
| vyšší úroky z korunových vkladů domácností a firem | rozdíl sazeb ze stavů vkladů v Česku a ve srovnávacích zemích (§ 6) podle druhu vkladu × stav korunových vkladů, po letech |
| kurzový závazek ČNB 2013-2017 | dopad podle analýz ČNB; náklad intervencí uvádíme zvlášť |
| vlastní měnová politika v krizích (2008-2009, 2020, 2022) | převzaté odhady; kde kvantifikace neexistuje, popisně |

Od vrstvy 1 se odečítají i náklady, které by přineslo euro:

| Náklad eura | Jak ho započítáme |
|---|---|
| jednorázové náklady přechodu (úpravy systémů, výměna hotovosti) | převzaté odhady Úřadu vlády ČR a ČNB |
| vklad do Evropského mechanismu stability (ESM) | splacený kapitál podle příspěvkového klíče |
| jednorázový efekt přechodu na ceny | převzaté odhady pro nové členy eurozóny |

Zkušenosti nových členů eurozóny s růstem cen při přechodu na euro (Slovensko,
Chorvatsko) uvádíme v diskusi s daty.

## 6. Srovnávací země a robustnost

- **Hlavní srovnání:** Slovensko. Skupina srovnávacích zemí je citlivost.
  Kde dávají opačný výsledek (u úvěrů vychází proti Slovensku náklad,
  proti skupině výhoda kvůli vysokým sazbám v Pobaltí), rozdíl ve studii
  vysvětlujeme.
- **Roky před přijetím eura:** srovnávací zemi započítáme až od roku, kdy
  používala euro. Varianta se všemi roky (kdy se zčásti srovnáváme s jinou
  vlastní měnou) je citlivost.
- **Porovnatelný rok:** rok počítáme do scénáře, jen když srovnávací data
  pokryjí aspoň 95 % objemu českých obchodů.
- **Skupina srovnávacích zemí:** Slovensko, Slovinsko, Estonsko, Lotyšsko,
  Litva, Chorvatsko. Všechny vstoupily do EU v roce 2004 nebo později
  a euro přijaly až po vstupu.
- **Rozdílná výchozí pozice Pobaltí:** Estonsko a Litva měly před přijetím
  eura měnový výbor (currency board) a Lotyšsko pevný kurz k euru. Vlastní
  měnovou politiku tak euro nenahrazovalo jako v Česku. Výsledky se skupinou
  srovnávacích zemí proto uvádíme i bez pobaltských států.
- **Test robustnosti:** metoda syntetické kontroly. Srovnávanou proměnnou je
  reálný HDP na obyvatele v paritě kupní síly.
- **Citlivostní analýza:** začátek (scénáře A-D), konverzní kurz (§ 2), převod na
  dnešní hodnotu inflací místo výnosu dluhopisů (§ 7), volba srovnávacích zemí a podíl zajištěných
  obchodů.

## 7. Převod na dnešní hodnotu

Náklady z minulých let převádíme na hodnotu ke konci posledního roku s daty
výnosem desetiletých státních dluhopisů ČR. Převod inflací je citlivostní
varianta (§ 6). Vedle toho uvádíme nominální a reálný součet.

## 8. Vrstva 2: makroekonomický kontext

Převezmeme publikované odhady dopadu eura na úroveň HDP Česka, zejména od Úřadu
vlády ČR a ČNB. Nepřepočítáváme je, uvádíme rozsah a zdroj.

## 9. Data a reprodukovatelnost

- Každé číslo ve studii vzniká skriptem z dat v tomto repozitáři. Text čísla
  jen cituje.
- Zdroje dat: ČNB, ECB, Eurostat, ČSÚ, Ministerstvo financí. Každý zdroj má
  v manifestu adresu, archivní kopii a otisk SHA-256 staženého souboru.

## 10. Otevřené otázky

1. **Konverzní kurz:** vyřešeno ve verzi 2, viz § 2.
2. **Kurzové riziko nezajištěných firem:** zdroj dat a metoda.
3. **Evropské fondy (3.6):** data o kurzových rozdílech Národního fondu,
   o která žádáme Ministerstvo financí.
4. **Čistý náklad u úrokových kanálů (§ 4):** zdroj pro podíl úrokového
   rozdílu, který zůstává tuzemským bankám.

## 11. Využití umělé inteligence

Na přípravě textu a rešerši se podílely nástroje umělé inteligence (Claude,
Anthropic). Všechna čísla počítají deterministické skripty v tomto
repozitáři. Kdokoli je může spustit a výsledek ověřit.

## Verze metodiky

| Verze | Změna | Důvod |
|---|---|---|
| 1 | první verze, zapracované připomínky z odborné kontroly návrhu | |
| 2 | konverzní kurz: dvě citlivostní varianty, kurz z konce roku před začátkem scénáře a průměr posledních dvou let (§ 2) | otevřená otázka 1 z verze 1; kurz se uplatní u veličin přepočítávaných mezi korunou a eurem (kanály 3.3, 3.5 a vklady v § 5 násobí rozdíl sazeb objemem v korunách, takže v nich nevstupuje); volba jednoho kurzu by výsledek svázala s jediným datem |
| 3 | srovnávací země započítané až od přijetí eura, všechny roky jako citlivost; Slovensko hlavní, skupina citlivost; hranice pokrytí 95 % (§ 6) · státní dluh jen korunové dluhopisy, úrok po celou dobu splatnosti, do rozdělení emisí podle splatnosti ze stavu dluhu (§ 3.5) · úvěry: hlavní varianta ze stavu úvěrů, nové úvěry jako citlivost; velké podnikové úvěry s fixací nad 1 rok mimo výpočet (§ 3.3) · vklady ze stavu (§ 5) · u úrokových kanálů zatím jen hrubý náklad, symetricky u úvěrů i vkladů (§ 4) · evropské fondy: skutečné kurzové rozdíly Národního fondu, data žádostí na MF, bez dat kanál vyřadit, bez hrubého odhadu z plateb Komise (§ 3.6) | odpovědi na dotazník k metodice (`DOTAZNIK.md`, otázky 1–13); jeden rok úroku z nové emise nebo nového úvěru výsledek zkresloval (dluhopis se splácí léta, krátký úvěr se obnovuje několikrát do roka), úrokový rozdíl koruny se nevztahuje na dluh v eurech a srovnání se zemí, která euro ještě neměla, nesrovnává s eurem |
