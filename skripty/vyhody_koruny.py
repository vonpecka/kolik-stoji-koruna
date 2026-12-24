"""§ 5: kurzový závazek ČNB 2013–2017, náklad intervencí (přehled, ne kanál).

Metodika (§ 5) říká, že dopad kurzového závazku bereme z analýz ČNB a náklad
intervencí uvádíme zvlášť. Skript nic nepočítá z modelů, jen sčítá účetní
údaje ČNB převzaté do zdroje/odhady.csv (kanál 5-zavazek): saldo kurzových
rozdílů a hospodářský výsledek ČNB po letech, podle Ročních zpráv o výsledku
hospodaření ČNB. Okna součtu jsou varianty k rozhodnutí (DOTAZNIK-5-vyhody.md):

- exit: jen rok 2017 (ztráta po ukončení závazku),
- zavazek: 2013–2017 (roky, kdy závazek platil),
- zavazek_a_2018: 2013–2018 (i první celý rok po ukončení).

Znaménko: kladné číslo je zisk ČNB, záporné ztráta. Náklad intervencí NENÍ
výhoda koruny; do vrstvy 1 se zatím nezapočítává (čeká na odpověď
v dotazníku). Saldo kurzových rozdílů zahrnuje všechny měny devizových rezerv
a v roce 2013 i měsíce před závazkem.
"""
import csv

import spolecne as s

ODHADY = s.KOREN / "zdroje" / "odhady.csv"
KANAL = "5-zavazek"
POLOZKY = {
    "mil. Kč (saldo kurzových rozdílů ČNB)": "kurzove_rozdily",
    "mil. Kč (hospodářský výsledek ČNB)": "hospodarsky_vysledek",
}
OKNA = {"exit": (2017, 2017), "zavazek": (2013, 2017), "zavazek_a_2018": (2013, 2018)}


def cislo(text):
    """'−243 243' → -243243.0 (desetinná čárka, mezery a typografické minus)."""
    t = text.replace("−", "-").replace(" ", "").replace(" ", "").replace(",", ".")
    return float(t)


def nacti(cesta=ODHADY):
    """Vrátí {položka: {rok: (hodnota v mil. Kč, id údaje)}}."""
    data = {p: {} for p in POLOZKY.values()}
    with open(cesta, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["kanal"] != KANAL or r["jednotka"] not in POLOZKY:
                continue
            polozka = POLOZKY[r["jednotka"]]
            rok = int(r["obdobi"])
            if rok in data[polozka]:
                raise ValueError(f"dvakrát {polozka} {rok}")
            data[polozka][rok] = (cislo(r["hodnota"]), r["id"])
    return data


def souhrn(data):
    radky = []
    for okno, (od, do) in OKNA.items():
        radek = {"okno": okno, "od": od, "do": do}
        for polozka, roky in data.items():
            chybi = [r for r in range(od, do + 1) if r not in roky]
            if chybi:
                raise ValueError(f"{polozka}: chybí roky {chybi}")
            radek[f"{polozka}_mil_kc"] = round(sum(roky[r][0] for r in range(od, do + 1)))
        radky.append(radek)
    return radky


def main():
    data = nacti()
    po_letech = [
        {"rok": rok,
         "kurzove_rozdily_mil_kc": round(data["kurzove_rozdily"][rok][0]),
         "hospodarsky_vysledek_mil_kc": round(data["hospodarsky_vysledek"][rok][0]),
         "zdroj_kurzove_rozdily": data["kurzove_rozdily"][rok][1],
         "zdroj_hospodarsky_vysledek": data["hospodarsky_vysledek"][rok][1]}
        for rok in sorted(data["kurzove_rozdily"])
    ]
    s.zapis_csv("vyhody_koruny_zavazek_po_letech.csv", po_letech, list(po_letech[0]))
    radky = souhrn(data)
    s.zapis_csv("vyhody_koruny_zavazek_okna.csv", radky, list(radky[0]))
    for r in radky:
        print(r)


if __name__ == "__main__":
    main()
