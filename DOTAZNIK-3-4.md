# Dotazník k metodice: kanál 3.4 (kurzové riziko nezajištěných firem)

Stav k 24. 12. 2026, větev `kanal-3-4`. Metodika (§ 3.4, otevřená otázka 2)
říká, že kanál započítáme, jen když pro něj najdeme spolehlivá data a metodu,
jinak ho vyřadíme s odůvodněním. Přímý odhad pro Česko jsme nenašli. Metodu
ale má Národná banka Slovenska ve studii o dopadech eura (Šuster a kol. 2006,
PDF s. 20–21) a dá se spočítat po letech z veřejných dat. Výpočet je hotový
jako **návrh**. Než ho zapíšeme do `METODIKA.md`, potřebujeme tvůj názor.

| Co | Kde |
|---|---|
| výpočet | [`skripty/kanal_3_4_kurzove_riziko.py`](skripty/kanal_3_4_kurzove_riziko.py) |
| vzorec, parametry, zdroje, ověření | [`skripty/README.md`](skripty/README.md), oddíl „Kanál 3.4“ |
| výsledky po letech a po scénářích | [`vysledky/kanal_3_4_kurzove_riziko_*.csv`](vysledky/) |
| odhad NBS pro Slovensko | [`zdroje/odhady.csv`](zdroje/odhady.csv), `s1_o047` (manifest `s1_nbs2006_suster`) |

Odpovídá se jako minule: písmeno varianty, případně pár slov, sem nebo
zprávou. Kde máme doporučení, je u varianty napsané.

## Jak se to počítá

Kurzové riziko oceňujeme tím, kolik by stálo se proti němu pojistit. Náklad
v roce t:

**čisté saldo s eurozónou × (1 − podíl zajištěný deriváty) × ½ × cena opce**

- **Čisté saldo s eurozónou:** součet absolutních sald zboží, služeb,
  náhrad zaměstnancům a druhotných důchodů v platební bilanci. Kdo má příjmy
  i výdaje v eurech, je přirozeně zajištěný; riziko nese jen rozdíl.
- **Podíl zajištěný deriváty** se odečte, protože jeho cenu už počítá
  kanál 3.2. Používáme stejné hodnoty jako tam (30, 36, 45 %).
- **Cena opce:** kolik stojí opce, která firmu ochrání před pohybem kurzu
  na dobu obchodu (Garman–Kohlhagen). Závisí na tom, jak moc kurz v daném
  roce kolísal, a na délce zajištění.
- **½:** NBS předpokládá, že za úplné zajištění firmy nejsou ochotné
  platit plnou teoretickou cenu.

## Co zatím vychází

Scénář B (euro od 2009), roky 2009–2024, nominálně v mld. Kč:

| Varianta | Doba zajištění | Podíl zajištěný deriváty | Součet | Ročně v % HDP |
|---|---|---|---:|---|
| nízká | 90 dní | 45 % | 24,8 | 0,004–0,052 |
| střední | 180 dní | 36 % | 40,8 | 0,007–0,086 (průměr 0,048) |
| vysoká | 365 dní | 30 % | 63,5 | 0,011–0,134 |

Pro srovnání: NBS pro Slovensko odhadla 0,02 % HDP ročně (rozsah
0,01–0,08). Náklad je nejnižší v letech kurzového závazku ČNB (2014–2016,
kdy kurz skoro nekolísal) a nejvyšší v letech 2008–2009, 2020 a 2022. Proti
ostatním kanálům je malý: kanál 3.1 vychází u firem ve střední variantě
170 mld. Kč.

## Otázky

### 1. Započítat kanál 3.4?

- **a)** Ano, metodou NBS, jak je výše. *(doporučujeme: metoda je
  publikovaná centrální bankou, data jsou veřejná a výpočet se dá
  zopakovat)*
- **b)** Ne, vyřadit s odůvodněním. Cena opce měří, kolik by stálo se
  pojistit, ne kolik firmy skutečně prodělaly, a kurz se může pohnout
  i v jejich prospěch.
- **c)** Neodvozovat vlastní řadu, jen převzít odhad NBS 0,02 % HDP jako
  převzatý údaj (jako vrstvu 2).

### 2. Co je expozice?

- **a)** Součet absolutních sald po položkách běžného účtu (metoda NBS).
  *(doporučujeme)*
- **b)** Absolutní saldo všech položek dohromady (přebytek zboží se
  započte proti schodku služeb). Vychází asi o 6 % méně.
- **c)** Hrubé toky (vývoz i dovoz). Vyšlo by to řádově víc, ale přirozené
  zajištění by se tím ignorovalo. NBS to výslovně nedělá.

### 3. Investiční důchody

NBS započítává i výnosy z investic (dividendy, úroky). Debet investičních
důchodů vůči eurozóně ale Eurostat za Česko nezveřejňuje, takže v naší
expozici chybí a výsledek je proti NBS spíš nižší.

- **a)** Nechat bez nich a uvést to jako omezení. *(doporučujeme)*
- **b)** Dopočítat z investičních důchodů vůči celému světu a podílu
  eurozóny. Šlo by o náš odhad.

### 4. Eurové úvěry firem s tržbami v korunách

Metoda NBS bere jen běžné toky, ne rozvahu. Firma s korunovými tržbami
a eurovým úvěrem nese riziko celé jistiny, a to v expozici není. Podle ČNB
jdou eurové úvěry hlavně firmám, které mají příjmy v eurech, takže jsou
přirozeně zajištěné. Kolik je nezajištěných, veřejně nikdo nevykazuje.

- **a)** Nezapočítat, uvést jako omezení. *(doporučujeme)*
- **b)** Jinak, napiš jak.

### 5. Doba zajištění

Na délce zajištění cena opce závisí s odmocninou: rok je asi 1,4× dražší
než 180 dní.

- **a)** 180 dní jako hlavní (NBS: příprava, uskutečnění a vyrovnání
  běžného obchodu), 90 a 365 dní jako rozpětí. *(doporučujeme)*
- **b)** 365 dní jako hlavní, protože šetření ČNB a SP ČR se ptá na
  zajištění na rok.
- **c)** Jinak.

### 6. Polovina ceny opce

- **a)** Ponechat ½ podle NBS. *(doporučujeme)*
- **b)** Plná cena, náklad se zdvojnásobí.
- **c)** Jinak.

### 7. Odečíst část, kterou firmy zajišťují deriváty?

- **a)** Ano, stejným podílem jako v kanálu 3.2, aby se zajištění
  nepočítalo dvakrát. *(doporučujeme)*
- **b)** Ne. Kanál 3.2 počítá marži banky, kanál 3.4 cenu rizika, nepřekrývají
  se.

### 8. Rok 2025

Platební bilance podle partnera za rok 2025 ještě nevyšla, rok chybí jako
u kanálů 3.1 a 3.2. Odpověď z otázky 9 dotazníku ke kanálům 3.1 a 3.2
použijeme i tady.

- **a)** Ano, platí totéž.
- **b)** Jinak.
