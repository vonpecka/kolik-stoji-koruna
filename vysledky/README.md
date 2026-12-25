# Předběžné výsledky (mezistav k 23. 12. 2026)

**Tohle není výsledek studie.** Je to mezistav čtyř nákladových kanálů
(3.1, 3.2, 3.3 a 3.5) a jedné výhody koruny (vklady, `METODIKA.md` § 5).
Kanály 3.4 a 3.6 ani zbytek § 5 ve výpočtech zatím nejsou. Vrstva 2
(převzaté odhady dopadu na HDP, § 8) je zvlášť v
[`vrstva_2_hdp.md`](vrstva_2_hdp.md) a s tímto mezistavem se nesčítá. Test robustnosti syntetickou kontrolou
(§ 6, návrh, `synteticka_kontrola_*.csv`) taky stojí zvlášť a nesčítá se. Čísla
jsou **hrubá** (§ 4): čistý náklad doplníme, až najdeme zdroj, kolik
z úrokového rozdílu a ze spreadů zůstává tuzemským bankám.

U úrokových kanálů (3.3, 3.5, vklady) jsou hodnoty ve variantě, kdy se se
srovnávací zemí srovnáváme jen za roky, ve kterých používala euro (sloupec
`jen_s_eurem` = 1, hlavní varianta podle § 6). Úvěry a vklady se počítají
ze stavů, státní dluh ze stavu korunových dluhopisů na domácím trhu
(soubory se `_stav_` a `kanal_5_vklady_*`). Kanály 3.1 a 3.2 srovnávací
země nepoužívají a jsou ve střední variantě parametrů; ty čekají na
posouzení v [`DOTAZNIK-3-1-3-2.md`](../DOTAZNIK-3-1-3-2.md). Jak se
počítá a co je otevřené, popisuje [`skripty/README.md`](../skripty/README.md).

## Hlavní varianta: scénář B (euro od 2009), srovnání se Slovenskem

| Položka | Nominálně | Dnešní hodnota (výnos 10letých dluhopisů) |
|---|---:|---:|
| 3.1 Konverze měn, firmy a domácnosti (náklad, střední varianta) | 196,6 | 242,5 |
| 3.2 Kurzové zajištění (náklad, střední varianta) | 21,0 | 25,8 |
| 3.3 Úroky z úvěrů firem a domácností (náklad) | 216,0 | 241,7 |
| 3.5 Úroky ze státního dluhu (náklad) | 162,9 | 176,5 |
| § 5 Vyšší úroky z korunových vkladů (výhoda, odečítá se) | 329,5 | 368,9 |
| **Saldo** | **267,0** | **317,5** |

Kladné saldo znamená náklad koruny. Kanály 3.1 a 3.2 zatím nemají rok 2025
(platební bilance podle partnera za něj ještě není), sčítají tedy 16 let,
ostatní 17.

**Na parametrech 3.1 a 3.2 saldo hodně záleží.** V nízké variantě dávají
oba kanály dohromady 85,6 mld. Kč, ve vysoké 474,7 mld. Kč (scénář B,
nominálně). Jednotkové náklady nemají časovou řadu a přirážka forwardu
u 3.2 nemá veřejný zdroj vůbec.

## Rozpětí přes scénáře a srovnávací země (saldo, nominálně, 3.1 a 3.2 ve střední variantě)

| Scénář (začátek) | Slovensko | Skupina zemí | Skupina bez Pobaltí |
|---|---:|---:|---:|
| A (2004) | 279,3 | 306,3 | 363,9 |
| B (2009) | 267,0 | 281,0 | 338,6 |
| C (2012) | 254,2 | 228,1 | 288,9 |
| D (2019) | 226,9 | 110,0 | 210,3 |

Scénáře A a B se u úrokových kanálů proti Slovensku shodují, protože se
srovnává jen za roky, kdy Slovensko mělo euro (od 2009); 3.1 a 3.2 ve
scénáři A počítají od 2004. Skupina zemí a srovnání bez Pobaltí jsou
citlivosti (§ 6). Výsledky po jednotlivých kanálech, letech a v dalších
variantách (včetně převodu inflací) jsou v CSV v tomto adresáři.

## Co v číslech zatím chybí

- **3.1:** eurové platby mezi tuzemskými firmami, převody domácností, nákupy
  v eurech z domova a DCC (chybí objem nebo podíl).
- **3.2:** typická marže bank na forwardech a zajištění dovozu.
- **3.4 Kurzové riziko nezajištěných firem:** návrh výpočtu podle metody NBS
  (2006) je v `kanal_3_4_kurzove_riziko_*.csv`, do mezistavu výše ho
  nezahrnujeme, dokud o metodě nerozhodne dotazník
  [`DOTAZNIK-3-4.md`](../DOTAZNIK-3-4.md).
- **3.6 Evropské fondy:** čeká na odpověď Ministerstva financí na žádost
  [`zdroje/zadost-mf-kurzove-rozdily.md`](../zdroje/zadost-mf-kurzove-rozdily.md).
- **Další výhody koruny (§ 5):** převzaté odhady ke kurzovému závazku ČNB
  2013–2017 a k měnové politice v krizích jsou v `zdroje/odhady.csv`
  (kanály `5-zavazek`, `5-mena-politika`), náklad intervencí ČNB
  v `vyhody_koruny_zavazek_*.csv`. Do mezistavu je nezahrnujeme, dokud
  o nich nerozhodne dotazník [`DOTAZNIK-5-vyhody.md`](../DOTAZNIK-5-vyhody.md).
- **Náklady eura (§ 5):** návrh výpočtu (vklad do ESM, náklady přechodu,
  efekt na ceny) je v `naklady_eura_*.csv`, do mezistavu výše ho
  nezahrnujeme, dokud o volbách nerozhodne dotazník
  [`DOTAZNIK-5-naklady-eura.md`](../DOTAZNIK-5-naklady-eura.md).
- **Čistý náklad (§ 4)** a **vrstva 2** (§ 8).
- U státního dluhu se stav násobí aktuálním rozdílem výnosů, ne sazbami
  jednotlivých emisí (viz „Stav přepočtu“ ve `skripty/README.md`).
