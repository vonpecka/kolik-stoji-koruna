# Předběžné výsledky (mezistav k 23. 12. 2026)

**Tohle není výsledek studie.** Je to mezistav dvou nákladových kanálů
(3.3 a 3.5) a jedné výhody koruny (vklady, `METODIKA.md` § 5). Kanály 3.1,
3.2, 3.4 a 3.6 ani zbytek § 5 a vrstva 2 ve výpočtech zatím nejsou. Čísla
jsou **hrubá** (§ 4): čistý náklad doplníme, až najdeme zdroj, kolik
z úrokového rozdílu zůstává tuzemským bankám.

Všechny hodnoty jsou v mld. Kč, ve variantě, kdy se se srovnávací zemí
srovnáváme jen za roky, ve kterých používala euro (sloupec `jen_s_eurem` = 1,
hlavní varianta podle § 6). Úvěry a vklady se počítají ze stavů, státní dluh ze
stavu korunových dluhopisů na domácím trhu (soubory se `_stav_` a
`kanal_5_vklady_*`). Jak se počítá a co je otevřené, popisuje
[`skripty/README.md`](../skripty/README.md).

## Hlavní varianta: scénář B (euro od 2009), srovnání se Slovenskem

| Položka | Nominálně | Dnešní hodnota (výnos 10letých dluhopisů) |
|---|---:|---:|
| 3.3 Úroky z úvěrů firem a domácností (náklad) | 216,0 | 241,7 |
| 3.5 Úroky ze státního dluhu (náklad) | 162,9 | 176,5 |
| § 5 Vyšší úroky z korunových vkladů (výhoda, odečítá se) | 329,5 | 368,9 |
| **Saldo 3.3 + 3.5 − vklady** | **49,4** | **49,2** |

Kladné saldo znamená náklad koruny.

## Rozpětí přes scénáře a srovnávací země (saldo, nominálně)

| Scénář (začátek) | Slovensko | Skupina zemí | Skupina bez Pobaltí |
|---|---:|---:|---:|
| A (2004) | 49,4 | 76,4 | 134,0 |
| B (2009) | 49,4 | 63,4 | 121,1 |
| C (2012) | 64,9 | 38,8 | 99,6 |
| D (2019) | 129,1 | 12,1 | 112,5 |

Scénáře A a B se proti Slovensku shodují, protože se srovnává jen za roky,
kdy Slovensko mělo euro (od 2009). Skupina zemí a srovnání bez Pobaltí
jsou citlivosti (§ 6). Výsledky po jednotlivých kanálech, letech a v dalších
variantách (včetně převodu inflací) jsou v CSV v tomto adresáři.

## Co v číslech zatím chybí

- **3.1 Konverze měn a 3.2 kurzové zajištění:** zatím nespočítané.
- **3.4 Kurzové riziko nezajištěných firem:** započítáme jen se spolehlivými
  daty a metodou (otevřená otázka 2), jinak kanál vyřadíme s odůvodněním.
- **3.6 Evropské fondy:** čeká na odpověď Ministerstva financí na žádost
  [`zdroje/zadost-mf-kurzove-rozdily.md`](../zdroje/zadost-mf-kurzove-rozdily.md).
- **Další výhody koruny a náklady eura (§ 5):** kurzový závazek ČNB
  2013–2017, měnová politika v krizích, náklady přechodu, vklad do ESM.
- **Čistý náklad (§ 4)** a **vrstva 2** (§ 8).
- U státního dluhu se stav násobí aktuálním rozdílem výnosů, ne sazbami
  jednotlivých emisí (viz „Stav přepočtu“ ve `skripty/README.md`).
