"""Test robustnosti metodou syntetické kontroly (METODIKA.md § 6), NÁVRH.

Metodika určuje metodu a srovnávanou proměnnou (reálný HDP na obyvatele
v paritě kupní síly). Ostatní volby jsou otevřené v
DOTAZNIK-6-synteticka-kontrola.md; skript počítá navrženou hlavní
specifikaci a citlivosti.

Česko euro nepřijalo, nemá tedy rok „léčby“. Skript proto odhaduje účinek
skutečného přijetí eura u zemí ze skupiny srovnávacích zemí (§ 6): pro
každou z nich sestaví syntetickou kontrolu jako vážený průměr zemí, které
euro nepřijaly (Česko mezi nimi), a měří mezeru mezi skutečným
a syntetickým HDP na obyvatele. Tak postupují Žúdel a Melioris (2016) pro
Slovensko a Muchová a Šuláková (2022) pro Pobaltí (odhady.csv, kanál 6-synt).
Výsledek je test robustnosti, ne vrstva 1 ani 2: neříká, kolik by euro
přineslo Česku, ale zda přijetí eura u podobných zemí zanechalo v HDP na
obyvatele stopu, kterou nelze vysvětlit vývojem zemí bez eura.

Proměnná: HDP na obyvatele ve stálých PPS zvoleného roku (výchozí 2015),
tj. úroveň v PPS (nama_10_pc, CP_PPS_EU27_2020_HAB) v základním roce
× objemový index na obyvatele (CLV_I15_HAB) / 100. Úroveň v PPS je
srovnatelná mezi zeměmi, objemový index v čase; jejich součin je obojí.
Citlivost: běžné PPS bez převodu na stálé ceny.

Váhy: nezáporné, součet 1, minimalizují součet čtverců rozdílů v HDP na
obyvatele za všechny roky předperiody (prediktory jsou jen hodnoty
výsledné proměnné, matice V jednotková). Úloha je kvadratická na
simplexu; řeší ji zrychlený projektovaný gradient (FISTA) se zastavením na
mezeře duality Frank-Wolfe, bez numpy.

Inference: placebo v prostoru (Abadie, Diamond, Hainmueller 2010). Každého
dárce postupně „léčíme“ se zbylými dárci jako poolem; p-hodnota je pořadí
poměru RMSPE po a před léčbou léčené země mezi všemi.
"""
import math
import sys

import spolecne as s

EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"

# Přijetí eura (rok) a vstup do ERM II (datum, ECB). Bulharsko euro přijalo
# 1. 1. 2026 (ECB, přehled členů eurozóny), Dánsko je v ERM II od 1999.
EURO_OD = dict(s.EURO_OD, BG=2026)
ERM2_VSTUP = {
    "SI": "2004-06-28", "EE": "2004-06-28", "LT": "2004-06-28",
    "LV": "2005-05-02", "SK": "2005-11-28", "BG": "2020-07-10", "HR": "2020-07-10",
    "DK": "1999-01-01",
}
LECENE = ["SK", "SI", "EE", "LV", "LT", "HR"]
POOLY = {
    # Země EU bez eura ve střední a východní Evropě.
    "vychodni": ["BG", "CZ", "HR", "HU", "PL", "RO"],
    # Navíc evropské země bez eura mimo ERM II s daty v PPS (Švýcarsko je
    # v nama_10_pc nemá, Dánsko je v ERM II).
    "siroky": ["BG", "CZ", "HR", "HU", "PL", "RO", "SE", "NO", "IS"],
}
ZACATEK = 1995      # první rok řad nama_10_pc v PPS
KONEC_HLAVNI = 2019  # poslední rok před pandemií (jako scénář D)


def prvni_cely_rok_erm2(zeme):
    """První kalendářní rok, který země celý strávila v ERM II."""
    rok, mesic, den = (int(x) for x in ERM2_VSTUP[zeme].split("-"))
    return rok if (mesic, den) == (1, 1) else rok + 1


def zasazena(zeme, konec):
    """Byla země do roku `konec` (včetně) v ERM II nebo v eurozóně?"""
    if zeme in EURO_OD and EURO_OD[zeme] <= konec:
        return True
    return zeme in ERM2_VSTUP and int(ERM2_VSTUP[zeme][:4]) <= konec


def zdroj_hdp(stahnout):
    zeme = sorted(set(LECENE) | set(POOLY["siroky"]))
    return s.zdroj(
        "eurostat_nama_10_pc_pps_clv",
        "HDP na obyvatele: běžné ceny v PPS (EU27 2020) a objemové indexy na obyvatele "
        "(2015 = 100, 2020 = 100), srovnávací a kontrolní země",
        "Eurostat",
        f"{EUROSTAT}/nama_10_pc?format=JSON&lang=en&na_item=B1GQ"
        "&unit=CP_PPS_EU27_2020_HAB&unit=CLV_I15_HAB&unit=CLV_I20_HAB"
        + "".join(f"&geo={z}" for z in zeme) + f"&sinceTimePeriod={ZACATEK}",
        "eurostat_nama_10_pc_pps_clv.json", stahnout, zacatek=b"{")


def rady_hdp(cesta, zeme, zakladni_rok=2015):
    """{země: {rok: HDP na obyvatele}} ve stálých PPS roku `zakladni_rok`.

    zakladni_rok=None vrátí běžné PPS (citlivost).
    """
    vysledek = {}
    for z in zeme:
        pps = s.eurostat_rada(cesta, z, unit="CP_PPS_EU27_2020_HAB")
        if zakladni_rok is None:
            vysledek[z] = pps
            continue
        index = s.eurostat_rada(cesta, z, unit=f"CLV_I{zakladni_rok % 100}_HAB")
        uroven = pps[zakladni_rok]
        vysledek[z] = {r: uroven * v / 100 for r, v in index.items() if r in pps}
    return vysledek


def projekce_na_simplex(v):
    """Euklidovská projekce vektoru na {w >= 0, sum w = 1} (Duchi a kol. 2008)."""
    u = sorted(v, reverse=True)
    soucet, theta = 0.0, 0.0
    for i, x in enumerate(u, 1):
        soucet += x
        t = (soucet - 1) / i
        if x - t > 0:
            theta = t
    return [max(x - theta, 0.0) for x in v]


def vahy(cil, darci, max_iter=200000, tol=1e-10):
    """Váhy na simplexu minimalizující ||cil - sum_j w_j darci[j]||^2.

    `cil` je seznam T hodnot, `darci` seznam J seznamů po T hodnotách.
    Vrátí (váhy, mezera duality). Mezera duality Frank-Wolfe (grad·w - min grad)
    shora omezuje odstup od optima, takže zastavení na ní je důkaz optimality.
    """
    J = len(darci)
    meritko = sum(cil) / len(cil)
    a = [x / meritko for x in cil]
    B = [[x / meritko for x in d] for d in darci]
    G = [[sum(p * q for p, q in zip(B[j], B[k])) for k in range(J)] for j in range(J)]
    c = [sum(p * q for p, q in zip(B[j], a)) for j in range(J)]
    L = 2 * max(sum(abs(x) for x in radek) for radek in G)  # Geršgorinova horní mez

    def gradient(w):
        return [2 * (sum(G[j][k] * w[k] for k in range(J)) - c[j]) for j in range(J)]

    w = [1 / J] * J
    y, t = w[:], 1.0
    mezera = math.inf
    for _ in range(max_iter):
        g = gradient(w)
        mezera = sum(gi * wi for gi, wi in zip(g, w)) - min(g)
        if mezera < tol:
            break
        gy = gradient(y)
        w_novy = projekce_na_simplex([yi - gi / L for yi, gi in zip(y, gy)])
        t_novy = (1 + math.sqrt(1 + 4 * t * t)) / 2
        y = [wn + (t - 1) / t_novy * (wn - wo) for wn, wo in zip(w_novy, w)]
        w, t = w_novy, t_novy
    return w, mezera


def rmspe(rozdily):
    return math.sqrt(sum(x * x for x in rozdily) / len(rozdily)) if rozdily else math.nan


def synteticka_kontrola(rady, lecena, darci, t0, konec, zacatek=ZACATEK):
    """Syntetická kontrola jedné země. Vrátí slovník s vahami a mezerami."""
    roky = list(range(zacatek, konec + 1))
    for z in [lecena] + darci:
        chybi = [r for r in roky if r not in rady[z]]
        if chybi:
            raise ValueError(f"{z}: chybí roky {chybi}")
    pred = [r for r in roky if r < t0]
    po = [r for r in roky if r >= t0]
    if len(pred) < 2 or not po:
        raise ValueError(f"{lecena}: předperioda {len(pred)} let, perioda po {len(po)} let")
    w, mezera_duality = vahy([rady[lecena][r] for r in pred], [[rady[d][r] for r in pred] for d in darci])
    synt = {r: sum(wj * rady[d][r] for wj, d in zip(w, darci)) for r in roky}
    mezera_pct = {r: 100 * (rady[lecena][r] / synt[r] - 1) for r in roky}
    pred_rmspe = rmspe([mezera_pct[r] for r in pred])
    po_rmspe = rmspe([mezera_pct[r] for r in po])
    return {
        "lecena": lecena, "darci": darci, "vahy": w, "t0": t0, "konec": konec,
        "pred": pred, "po": po, "synt": synt, "mezera_pct": mezera_pct,
        "rmspe_pred_pct": pred_rmspe, "rmspe_po_pct": po_rmspe,
        "pomer_rmspe": po_rmspe / pred_rmspe if pred_rmspe > 0 else math.inf,
        "prumer_mezery_po_pct": sum(mezera_pct[r] for r in po) / len(po),
        "mezera_konec_pct": mezera_pct[konec],
        "mezera_duality": mezera_duality,
    }


def placebo(rady, vysledek):
    """Placebo v prostoru: pořadí poměru RMSPE léčené země mezi dárci.

    Vrátí (p-hodnota, poměry placeb). p = (1 + počet placeb s poměrem >=
    poměr léčené země) / (1 + počet placeb).
    """
    pomery = {}
    for d in vysledek["darci"]:
        ostatni = [x for x in vysledek["darci"] if x != d]
        r = synteticka_kontrola(rady, d, ostatni, vysledek["t0"], vysledek["konec"],
                                vysledek["pred"][0])
        pomery[d] = r["pomer_rmspe"]
    vetsi = sum(1 for p in pomery.values() if p >= vysledek["pomer_rmspe"])
    return (1 + vetsi) / (1 + len(pomery)), pomery


def specifikace():
    """Hlavní specifikace a citlivosti: (název, popis, základní rok, pool, léčba, konec)."""
    return [
        ("hlavni", "léčba přijetím eura, pool střední a východní Evropa, konec 2019, stálé PPS 2015",
         2015, "vychodni", "euro", KONEC_HLAVNI),
        ("erm2", "léčba prvním celým rokem v ERM II (anticipace)", 2015, "vychodni", "erm2", KONEC_HLAVNI),
        ("konec_posledni", "konec v posledním roce dat (pool bez zemí, které mezitím vstoupily do ERM II)",
         2015, "vychodni", "euro", None),
        ("siroky_pool", "pool rozšířený o SE, NO, IS", 2015, "siroky", "euro", KONEC_HLAVNI),
        ("zaklad_2020", "stálé PPS 2020", 2020, "vychodni", "euro", KONEC_HLAVNI),
        ("bezne_pps", "běžné PPS bez převodu na stálé ceny", None, "vychodni", "euro", KONEC_HLAVNI),
    ]


def spocitej(cesta):
    """Vrátí (souhrn, po_letech) pro všechny specifikace a léčené země."""
    zeme = sorted(set(LECENE) | set(POOLY["siroky"]))
    souhrn, po_letech = [], []
    rady_cache = {}
    for nazev, popis, zaklad, pool, lecba, konec_spec in specifikace():
        if zaklad not in rady_cache:
            rady_cache[zaklad] = rady_hdp(cesta, zeme, zaklad)
        rady = rady_cache[zaklad]
        posledni = min(max(r) for r in rady.values())
        for lecena in LECENE:
            t0 = EURO_OD[lecena] if lecba == "euro" else prvni_cely_rok_erm2(lecena)
            konec = konec_spec or posledni
            if t0 > konec:  # Chorvatsko (2023) se před pandemií posoudit nedá
                konec = posledni
            if t0 > konec:
                continue
            darci = [d for d in POOLY[pool] if d != lecena and not zasazena(d, konec)]
            v = synteticka_kontrola(rady, lecena, darci, t0, konec)
            p, _ = placebo(rady, v)
            souhrn.append({
                "specifikace": nazev, "popis": popis, "zeme": lecena, "t0": t0,
                "predperioda": f"{v['pred'][0]}–{v['pred'][-1]}", "konec": konec,
                "darci": " ".join(darci),
                "vahy": " ".join(f"{d}:{w:.3f}" for d, w in zip(darci, v["vahy"]) if w >= 0.0005),
                "rmspe_pred_pct": round(v["rmspe_pred_pct"], 2),
                "prumer_mezery_po_pct": round(v["prumer_mezery_po_pct"], 2),
                "mezera_konec_pct": round(v["mezera_konec_pct"], 2),
                "pomer_rmspe": round(v["pomer_rmspe"], 2),
                "p_hodnota": round(p, 3), "pocet_placeb": len(darci),
            })
            for r in v["pred"] + v["po"]:
                po_letech.append({
                    "specifikace": nazev, "zeme": lecena, "rok": r,
                    "obdobi": "po" if r >= t0 else "pred",
                    "skutecnost": round(rady[lecena][r], 1),
                    "synteticka": round(v["synt"][r], 1),
                    "mezera_pct": round(v["mezera_pct"][r], 2),
                })
    return souhrn, po_letech


def main():
    stahnout = "--stahnout" in sys.argv
    cesta = zdroj_hdp(stahnout)
    souhrn, po_letech = spocitej(cesta)
    s.zapis_csv("synteticka_kontrola_souhrn.csv", souhrn, list(souhrn[0]))
    s.zapis_csv("synteticka_kontrola_po_letech.csv", po_letech, list(po_letech[0]))
    for r in souhrn:
        if r["specifikace"] == "hlavni":
            print(f"{r['zeme']} od {r['t0']} do {r['konec']}: mezera {r['prumer_mezery_po_pct']:+.1f} % "
                  f"(RMSPE před {r['rmspe_pred_pct']:.1f} %, p = {r['p_hodnota']:.2f}), váhy {r['vahy']}")


if __name__ == "__main__":
    main()
