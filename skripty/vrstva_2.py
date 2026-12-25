"""§ 8: vrstva 2, převzaté odhady dopadu eura na HDP (přehled, ne výpočet).

Metodika (§ 8) říká, že publikované odhady dopadu eura na úroveň HDP Česka
převezmeme, nepřepočítáváme je a uvádíme rozsah a zdroj. Skript jen třídí
řádky kanálu 8 ze zdroje/odhady.csv do skupin a vypíše je jako Markdown
s odkazem na zdroj z manifestu. Jediné, co počítá, je nejmenší a největší
číselná hodnota ve skupině „Česko, úroveň HDP“ (rozsah publikovaných čísel).

Každý řádek kanálu 8 musí patřit do právě jedné skupiny; nový řádek bez
zařazení skript zastaví. Zařazení je redakční volba, otevřené otázky k němu
jsou v DOTAZNIK-8-vrstva-2.md.
"""
import csv

import spolecne as s

ODHADY = s.KOREN / "zdroje" / "odhady.csv"
MANIFEST = s.KOREN / "zdroje" / "manifest.csv"
VYSTUP = s.KOREN / "vysledky" / "vrstva_2_hdp.md"
KANAL = "8"

SKUPINY = [
    ("cz_uroven", "Česko: úroveň HDP (% proti situaci bez eura)",
     ["s1_o009", "s1_o010", "s1_o042", "s2_o02", "s2_o03", "s2_o04", "s2_o05",
      "s2_o06", "s2_o07", "s2_o08", "s2_o09", "s1_o105"]),
    ("cz_koruny", "Česko: přepočet do korun (Úřad vlády 2014)",
     ["s1_o011", "s1_o012", "s1_o013", "s1_o014", "s1_o015"]),
    ("jine_uroven", "Srovnatelné země a eurozóna: úroveň HDP",
     ["s1_o050", "s1_o116", "s1_o117", "s1_o119", "s1_o113", "s3_o29", "s3_o30",
      "s2_o11", "s2_o36"]),
    ("rust", "Růst HDP (p. b. ročně), ne úroveň",
     ["s1_o018", "s1_o110", "s1_o111", "s1_o118", "s1_o114", "s3_o31"]),
    ("obchod", "Předpoklady o dopadu eura na obchod",
     ["s1_o005", "s1_o006", "s1_o020", "s1_o104", "s1_o106", "s2_o37", "s2_o38"]),
    ("kontext", "Kontext a místa, kde odhad není",
     ["s1_o112", "s1_o115", "s1_o107", "s1_o108", "s1_o109", "s2_o12"]),
]
ROZSAH_SKUPINA = "cz_uroven"


def nacti(cesta):
    with open(cesta, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def cislo(hodnota):
    """Číselná hodnota, nebo None u rozpětí a slovních údajů."""
    try:
        return float(hodnota.replace(",", ".").replace("−", "-"))
    except ValueError:
        return None


def zatrid(radky):
    """Vrátí {skupina: [řádky v pořadí SKUPINY]}; chybu, když řádek nemá skupinu."""
    podle_id = {r["id"]: r for r in radky if r["kanal"] == KANAL}
    zarazene = [i for _, _, ids in SKUPINY for i in ids]
    duplicitni = {i for i in zarazene if zarazene.count(i) > 1}
    if duplicitni:
        raise ValueError(f"řádek ve více skupinách: {sorted(duplicitni)}")
    chybi = sorted(set(podle_id) - set(zarazene))
    if chybi:
        raise ValueError(f"řádky kanálu 8 bez skupiny: {chybi}")
    navic = sorted(set(zarazene) - set(podle_id))
    if navic:
        raise ValueError(f"ve skupinách jsou řádky, které nejsou v kanálu 8: {navic}")
    return {klic: [podle_id[i] for i in ids] for klic, _, ids in SKUPINY}


def rozsah(radky):
    hodnoty = [h for h in (cislo(r["hodnota"]) for r in radky) if h is not None]
    return (min(hodnoty), max(hodnoty), len(hodnoty)) if hodnoty else None


def bunka(text):
    return text.replace("|", "\\|").replace("\n", " ").strip()


def fmt(x):
    return f"{x:.1f}".replace(".", ",")


def markdown(skupiny, manifest):
    zdroje = {m["id"]: m for m in manifest}
    r = rozsah(skupiny[ROZSAH_SKUPINA])
    out = [
        "# Vrstva 2: převzaté odhady dopadu eura na HDP",
        "",
        "Vygenerováno skriptem `skripty/vrstva_2.py` ze `zdroje/odhady.csv`"
        " (kanál `8`). **Tohle není výsledek studie**, je to přehled"
        " publikovaných odhadů podle `METODIKA.md` § 8. Odhady nepřepočítáváme"
        " a s vrstvou 1 je nesčítáme (§ 1). Otevřené otázky jsou"
        " v [`DOTAZNIK-8-vrstva-2.md`](../DOTAZNIK-8-vrstva-2.md).",
        "",
    ]
    if r:
        out += [
            f"**Rozsah publikovaných číselných odhadů pro Česko:** {fmt(r[0])} až"
            f" {fmt(r[1])} % úrovně HDP ({r[2]} číselných údajů ve skupině"
            " „Česko: úroveň HDP“; rozpětí a slovní údaje se do rozsahu"
            " nepočítají). Odhady se liší metodou, horizontem i rokem"
            " přijetí eura, rozsah proto není interval spolehlivosti.",
            "",
        ]
    for klic, nadpis, _ in SKUPINY:
        out += [f"## {nadpis}", "",
                "| ID | Země | Období | Hodnota | Jednotka | Metoda | Zdroj | Strana |",
                "|---|---|---|---|---|---|---|---|"]
        for x in skupiny[klic]:
            z = zdroje.get(x["zdroj_id"], {})
            zdroj = f"{z.get('vydavatel', '')} ({z.get('rok', '')}), `{x['zdroj_id']}`"
            out.append("| " + " | ".join(bunka(v) for v in [
                x["id"], x["zeme"], x["obdobi"], x["hodnota"], x["jednotka"],
                x["metodika"], zdroj, x["stranka"]]) + " |")
        out.append("")
    out += ["Výhrady a citace k jednotlivým řádkům jsou ve sloupcích"
            " `poznamka` a `citace` v `zdroje/odhady.csv`.", ""]
    return "\n".join(out)


def main():
    skupiny = zatrid(nacti(ODHADY))
    VYSTUP.write_text(markdown(skupiny, nacti(MANIFEST)), encoding="utf-8")
    print(f"vrstva 2: {sum(len(v) for v in skupiny.values())} odhadů -> {VYSTUP.name}")


if __name__ == "__main__":
    main()
