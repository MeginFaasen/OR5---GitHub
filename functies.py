import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

def laad_data(bestandsnaam: str) -> dict:
    """
    Leest de orders, machines en setup-tijden uit een Excel-bestand.

    Zet de gegevens om naar dictionaries, zodat gegevens tijdens
    het plannen snel en efficiënt opgezocht kunnen worden.

    Args:
        bestandsnaam: het Excel-bestand dat uitgelezen moet worden.

    Returns:
        dict: Dictionary met onder andere ordergegevens,
        machinegegevens, setup-tijden en het aantal machines.
    """
    dfo = pd.read_excel(bestandsnaam, 'Orders')
    dfm = pd.read_excel(bestandsnaam, 'Machines')
    dfs = pd.read_excel(bestandsnaam, 'Setups')

    return {
        "surface": dict(zip(dfo["Order"], dfo["Surface"])), #bijv. ORD23: 280
        "colour": dict(zip(dfo["Order"], dfo["Colour"])),
        "deadline": dict(zip(dfo["Order"], dfo["Deadline"])),
        "penalty": dict(zip(dfo["Order"], dfo["Penalty"])),
        "speed": dict(zip(dfm["Machine"], dfm["Speed"])),
        "setup": {(rij["From colour"], rij["To colour"]): rij["Setup time"] for _, rij in dfs.iterrows()}, #bijv. ("green", "red"): 6
        "n_machines": len(dfm),
        "machines": dfm["Machine"].tolist(),
        "dfo": dfo,
    }


def setuptijd(data: dict, newcol: str, machine: list[str]) -> float:
    """
    Berekent de setup tijd door de nieuwe kleur te vergelijken met de oude kleur in de machine,
    als de machine nog geen order heeft toegewezen gekregen dan is de setuptijd automatisch nul.

    Args:
        data: dictionary met de probleemdata (uit laad_data).
    
    Returns:
        float(su_tijd): de berekende setup tijd.
    """
    if not machine:
        su_tijd = 0
    else:
        oldcol = data["colour"][machine[-1]]
        if oldcol == newcol:
            su_tijd = 0
        else:
            su_tijd = data["setup"][oldcol, newcol]
    return float(su_tijd)

def pen_cost(data: dict, machines: list[list[str]]) -> float:
    """
    Berekent de totale penalty costs van een planning.

    Per machine worden de orders in de opgegeven volgorde verwerkt.
    Hierbij worden de procestijd en eventuele setup-tijd meegenomen.
    Per order wordt de tardiness berekend en vermenigvuldigd met
    de bijbehorende penaltyfactor.

    De totale penalty is de som van alle orderpenalties.

    Args:
        data: Dictionary met de probleemgegevens.
        machines: Lijst met per machine de toegewezen orders.

    Returns:
        float: Totale penalty costs van de planning.
    """
    total_pen = 0
    for nr, m in enumerate(machines):
        eindtijd = 0
        verwerkte_orders = []
        machine_naam = data["machines"][nr]
        speed = data["speed"][machine_naam]

        for o in m:
            surface = data["surface"][o]
            colour = data["colour"][o]
            su = setuptijd(data, colour, verwerkte_orders)

            eindtijd = eindtijd + su + surface / speed
            tard = max(0, eindtijd - data["deadline"][o])
            pen = tard * data["penalty"][o]
            total_pen += pen
            verwerkte_orders.append(o)
    return total_pen

def plot_SA(
    huidige_lijst: list[float],
    best_lijst: list[float],
    T_lijst: list[float],
    titel: str = ""
) -> None:
    """
    Visualiseert het verloop van Simulated Annealing.

    Toont de huidige penalty, de beste gevonden penalty
    en de temperatuur gedurende de iteraties, zodat resultaten en parameters
    bestudeerd kunnen worden.

    Args:
        huidige_lijst: Penalty van de huidige oplossing per iteratie.
        best_lijst: Beste penalty tot en met elke iteratie.
        T_lijst: Temperatuur per iteratie.
        titel: Titel van de grafiek.
    """
    fig, ax1 = plt.subplots(figsize=(10, 5))

    ax1.plot(huidige_lijst, color="tab:cyan", label="huidige oplossing", linewidth=0.8)
    ax1.plot(best_lijst, color="#A020F0", label="beste oplossing", linewidth=1.2)
    ax1.set_xlabel("Iteratie")
    ax1.set_ylabel("Penalty cost")

    ax2 = ax1.twinx()
    ax2.plot(T_lijst, color="tab:gray", label="temperatuur")
    ax2.set_ylabel("Temperatuur")

    lijnen1, labels1 = ax1.get_legend_handles_labels()
    lijnen2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lijnen1 + lijnen2, labels1 + labels2, loc="upper right")

    ax1.set_title(f'{titel}')
    plt.show()

def export_excel(data: dict, machines: list[list[str]], bestandsnaam: str) -> None:
    """
    Schrijft het schema in een Excel-bestand met werkblad 'Schedule',
    in het door de opdracht voorgeschreven 11-kolommenformaat.
    Werkt generiek voor elk aantal machines.

    Args:
        data: dictionary met de probleemdata (uit laad_data).
    """
    rijen = []

    for nr, m in enumerate(machines):
        machine_naam = data["machines"][nr]
        speed = data["speed"][machine_naam]
        eindtijd = 0
        verwerkt = []

        for seq, o in enumerate(m, start=1):
            su = setuptijd(data, data["colour"][o], verwerkt)
            start = eindtijd + su
            proces = data["surface"][o] / speed
            einde = start + proces
            tard = max(0, einde - data["deadline"][o])
            cost = tard * data["penalty"][o]

            rijen.append({
                "Order": o,
                "Machine": machine_naam,
                "SeqNo": seq,
                "Setup": su,
                "Start": start,
                "Process": proces,
                "End": einde,
                "Deadline": data["deadline"][o],
                "Tardiness": tard,
                "Penalty": data["penalty"][o],
                "Cost": cost,
            })

            eindtijd = einde
            verwerkt.append(o)

    schedule_df = pd.DataFrame(rijen)
    with pd.ExcelWriter(bestandsnaam, engine="openpyxl") as writer:
        schedule_df.to_excel(writer, sheet_name="Schedule", index=False)

    print(f'Schedule geëxporteerd naar {bestandsnaam} ({len(schedule_df)} rijen)')

#visualiseren
def bouw_gantt(data: dict, machines: list[list[str]]) -> list[dict]:
    """
    Bouwt voor elke order een setup-blok en een order-blok voor de Gantt-chart.

    Args:
        data: Dictionary met de probleemdata (uit laad_data).
        machines: Lijst met per machine de toegewezen orders.

    Returns:
        list[dict]: Lijst met dictionaries waarin per order de machine,
        start- en eindtijden van de setup en verwerking en het ordernummer staan.
    """
    gantt_rows = []
    for nr, m in enumerate(machines):
        machine_naam = data["machines"][nr]
        speed = data["speed"][machine_naam]
        eindtijd = 0
        verwerkte_orders = []

        for o in m:
            su = setuptijd(data, data["colour"][o], verwerkte_orders)
            begin = eindtijd
            eindtijd = begin + su + data["surface"][o] / speed

            gantt_rows.append({
                "Machine": machine_naam,
                "Start setup": begin,
                "Einde setup": begin + su,
                "Start order": begin + su,
                "Einde order": eindtijd,
                "Label": o,
            })
            verwerkte_orders.append(o)
    return gantt_rows



def plot_gantt(gantt_rows: list[dict], data: dict, titel: str = "") -> None:
    """
    Tekent de planning per machine.
    Setup is grijs en orders krijgen hun eigen kleur.
    
    Args:
        data: dictionary met de probleemdata (uit laad_data).
    """

    gantt_df = pd.DataFrame.from_dict(gantt_rows)

    machines_labels = data["machines"]

    fig, ax = plt.subplots(figsize=(12, 1 + len(machines_labels)))

    for _, r in gantt_df.iterrows():
        y = machines_labels.index(r["Machine"])

        # Setup in grijs
        if r["Einde setup"] > r["Start setup"]:
            ax.broken_barh(
                [(r["Start setup"], r["Einde setup"] - r["Start setup"])],
                (y - 0.4, 0.8),
                facecolors="lightgray",
                edgecolor="white"
            )

        # Order in de kleur van de order
        order_kleur = data["colour"][r["Label"]]

        ax.broken_barh(
            [(r["Start order"], r["Einde order"] - r["Start order"])],
            (y - 0.4, 0.8),
            facecolors=order_kleur,
            edgecolor="white"
        )

        # Ordernummer in het midden
        ax.text(
            (r["Start order"] + r["Einde order"]) / 2,
            y,
            r["Label"],
            ha="center",
            va="center",
            color="black",
            fontsize=7
        )

    ax.set_yticks(range(len(machines_labels)))
    ax.set_yticklabels(machines_labels)
    ax.set_xlabel("Tijd")
    ax.set_title(titel)

    ax.legend(handles=[
        Patch(facecolor="lightgray", label="Setup"),
    ])

    plt.show()
