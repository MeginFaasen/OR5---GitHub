from functies import setuptijd

def greedy_EDD(data: dict) -> list:
    """
    Verdeelt orders volgens Earliest Due Date (EDD).
    Iedere order wordt toegewezen aan de machine waarop
    deze het vroegst klaar zou zijn.
    Werkt voor ieder aantal machines.
    """
    n = data["n_machines"]

    # Maak voor iedere machine een lege orderlijst en eindtijd
    machines = [[] for _ in range(n)]
    eindtijden = [0] * n

    # Sorteer orders op deadline (Earliest Deadline First)
    dfo_sorted = data["dfo"].sort_values(by=["Deadline"], ascending=True)

    for i in dfo_sorted.index:
        newcol = dfo_sorted.loc[i, "Colour"]
        ord_nr = dfo_sorted.loc[i, "Order"]
        surface = dfo_sorted.loc[i, "Surface"]

        eindtijden_nieuw = []

        # Bereken de eindtijd voor iedere machine
        for nr, m in enumerate(machines):
            su = setuptijd(data, newcol, m)

            machine_naam = data["machines"][nr]

            ec = eindtijden[nr] + su + surface / data["speed"][machine_naam]

            eindtijden_nieuw.append(ec)

        # Kies de machine met de vroegste eindtijd
        beste = eindtijden_nieuw.index(min(eindtijden_nieuw))

        machines[beste].append(ord_nr)
        eindtijden[beste] = eindtijden_nieuw[beste]

    return machines

