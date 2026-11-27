"""Hoofdstuk 6: vergelijking van de greedy-regel 'vroegste eindtijd' (hoofdstuk 2)
met de greedy-regel 'minimale setuptijd' (experiment.py), op beide datasets,
zonder en met Discrete Improving Search (DIS).
 
Plaats dit bestand in dezelfde map als main.py en de Excel-datasets en start het direct.
"""
import copy
import time
 
import matplotlib.pyplot as plt
import pandas as pd
 
from functies import laad_data, pen_cost, setuptijd
from GreedyHeuristic import greedy_EDD
from ImprovedSearch import improving_search
from experiment import experiment_su
 
DATASETS = {
    "September": "PaintShop - September 2026.xlsx",
    "November": "PaintShop - November 2026.xlsx",
}
 
METHODES = {
    "Vroegste eindtijd (H2)": greedy_EDD,
    "Minimale setuptijd (H6)": experiment_su,
}
 
 
def totale_setuptijd(data: dict, schema: list) -> float:
    """Som van alle setuptijden in een schema (lijst met per machine een lijst orders)."""
    totaal = 0.0
    for machine in schema:
        verwerkt = []
        for o in machine:
            totaal += setuptijd(data, data["colour"][o], verwerkt)
            verwerkt.append(o)
    return totaal
 
 
def meet(data: dict, functie) -> dict:
    """Bouw een schema, verbeter het met DIS en leg alle prestatiematen vast."""
    t0 = time.perf_counter()
    schema = functie(data)
    t_constructie = time.perf_counter() - t0
 
    # Waarden vóór DIS vastleggen; DIS krijgt een kopie zodat het origineel intact blijft
    pen_voor = pen_cost(data, schema)
    su_voor = totale_setuptijd(data, schema)
 
    t0 = time.perf_counter()
    verbeterd = improving_search(data, copy.deepcopy(schema))
    t_dis = time.perf_counter() - t0
 
    return {
        "Penalty zonder DIS": pen_voor,
        "Penalty met DIS": pen_cost(data, verbeterd),
        "Setuptijd zonder DIS": su_voor,
        "Setuptijd met DIS": totale_setuptijd(data, verbeterd),
        "Tijd constructie (s)": t_constructie,
        "Tijd DIS (s)": t_dis,
        "Orders per machine (zonder DIS)": [len(m) for m in schema],
    }
 
 
def plot_per_algoritme(df: pd.DataFrame):
    """Maakt per greedy-regel één figuur: penalty cost (cyaan, linkeras) en totale setuptijd
    (paars, rechteras) als twee bars direct naast elkaar, per dataset zonder en met DIS."""
    groepen = [(d, dis) for d in DATASETS for dis in ("zonder DIS", "met DIS")]
    pen_max = df[["Penalty zonder DIS", "Penalty met DIS"]].to_numpy().max() * 1.35
    su_max = df[["Setuptijd zonder DIS", "Setuptijd met DIS"]].to_numpy().max() * 1.35
 
    for methode in METHODES:
        rijen = {d: df[(df["Dataset"] == d) & (df["Greedy-regel"] == methode)].iloc[0] for d in DATASETS}
        pen = [rijen[d][f"Penalty {dis}"] for d, dis in groepen]
        su = [rijen[d][f"Setuptijd {dis}"] for d, dis in groepen]
        x = range(len(groepen))
        breedte = 0.38
 
        fig, ax1 = plt.subplots(figsize=(8, 4.8))
        ax2 = ax1.twinx()
        b1 = ax1.bar([i - breedte / 2 for i in x], pen, breedte, color="tab:cyan",
                     edgecolor="white", label="Penalty cost (linkeras)")
        b2 = ax2.bar([i + breedte / 2 for i in x], su, breedte, color="tab:purple",
                     edgecolor="white", label="Totale setuptijd (rechteras)")
        ax1.bar_label(b1, fmt="%.0f", fontsize=8, padding=2)
        ax2.bar_label(b2, fmt="%.0f", fontsize=8, padding=2)
 
        ax1.set_ylim(0, pen_max)
        ax2.set_ylim(0, su_max)
        ax1.set_xticks(list(x))
        ax1.set_xticklabels([f"{d}\n{dis}" for d, dis in groepen])
        ax1.set_ylabel("Penalty cost")
        ax2.set_ylabel("Totale setuptijd")
        ax1.set_title(f"Greedy-regel: {methode}")
        ax1.legend(handles=[b1, b2], loc="upper center", ncol=2, fontsize=9)
        plt.tight_layout()
        bestand = "H6_figuur_" + ("eindtijd" if "eindtijd" in methode else "setuptijd") + ".png"
        plt.savefig(bestand, dpi=200)
        plt.show()
 
 
def main():
    rijen = []
    for dataset, bestand in DATASETS.items():
        data = laad_data(bestand)
        for methode, functie in METHODES.items():
            rijen.append({"Dataset": dataset, "Greedy-regel": methode, **meet(data, functie)})
 
    df = pd.DataFrame(rijen)
 
    # Verschil van de variant t.o.v. de oorspronkelijke greedy, per dataset
    kolommen = ["Penalty zonder DIS", "Penalty met DIS", "Setuptijd zonder DIS", "Setuptijd met DIS"]
    verschillen = []
    for dataset in DATASETS:
        orig = df[(df["Dataset"] == dataset) & (df["Greedy-regel"] == "Vroegste eindtijd (H2)")].iloc[0]
        var = df[(df["Dataset"] == dataset) & (df["Greedy-regel"] == "Minimale setuptijd (H6)")].iloc[0]
        rij = {"Dataset": dataset}
        for k in kolommen:
            rij[f"{k}: verschil"] = var[k] - orig[k]
            rij[f"{k}: verschil %"] = (var[k] - orig[k]) / orig[k] * 100 if orig[k] else float("nan")
        verschillen.append(rij)
    df_verschil = pd.DataFrame(verschillen)
 
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", None)
    print("\n=== Resultaten (tabel 6.1) ===")
    print(df[["Dataset", "Greedy-regel"] + kolommen].round(2).to_string(index=False))
    print("\n=== Verschil variant t.o.v. oorspronkelijke greedy (negatief = variant beter) ===")
    print(df_verschil.round(2).to_string(index=False))
    print("\n=== Rekentijd en orderverdeling ===")
    print(df[["Dataset", "Greedy-regel", "Tijd constructie (s)", "Tijd DIS (s)",
              "Orders per machine (zonder DIS)"]].round(4).to_string(index=False))
 
    with pd.ExcelWriter("H6_resultaten.xlsx", engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Resultaten", index=False)
        df_verschil.to_excel(writer, sheet_name="Verschillen", index=False)
 
    # Eén figuur per algoritme, met dezelfde schaal zodat de figuren onderling vergelijkbaar zijn
    plot_per_algoritme(df)
    print("\nOpgeslagen: H6_resultaten.xlsx en H6_figuur_*.png")
 
 
if __name__ == "__main__":
    main()
 
