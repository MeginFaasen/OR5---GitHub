import copy
from functies import pen_cost

# Improved search
def improving_search(data: dict, schema: list) -> list:
    """
    Zoekt naar een lage penalty kosten met Discrete Improving Search.

    Gaat elke buuroplossing af door middel van:
        - swap (twee orders worden verwisseld)
        - of relocation (één order wordt verplaatst)
    Stopt wanneer een volledige ronde langs alle swaps en relocations geen verbetering oplevert. 
    Per ronde wordt de hele buurruimte doorgerekend en alleen de beste buuroplossing uitgevoerd (best improvement).
    Het resultaat is dan lokaal optimaal ten opzichte van die buurruimte.

    Args:
        data: dictionary met de probleemdata (uit laad_data).
        schema: een al bestaand schema als lijst met per machine een lijst van orders

    Returns:
        machines: de uiteindelijke lijst met per machine een lijst van orders
    """
    
    machines = copy.deepcopy(schema)
    huidige = pen_cost(data, machines)

    verbeterd = True
    while verbeterd: #Zolang er een verbeterde oplossing is gevonden
        verbeterd = False

        # Beste oplossing van deze volledige ronde
        beste_penalty = huidige
        beste_machines = None

        # Alle mogelijke swaps in paren
        for m1 in range(len(machines)):
            for p1 in range(len(machines[m1])):
                for m2 in range(m1, len(machines)):
                    start = p1 + 1 if m2 == m1 else 0

                    for p2 in range(start, len(machines[m2])):
                        machine1 = machines[m1]
                        machine2 = machines[m2]

                        swap1 = machine1[p1]
                        swap2 = machine2[p2]

                        machine1[p1] = swap2
                        machine2[p2] = swap1

                        kandidaat = pen_cost(data, machines)

                        if kandidaat < beste_penalty:
                            beste_penalty = kandidaat
                            beste_machines = copy.deepcopy(machines)

                        # Swap ongedaan maken
                        machine1[p1] = swap1
                        machine2[p2] = swap2

        # Alle mogelijke relocations
        alle_orders = [o for m in machines for o in m]

        for verplaats_ord in alle_orders:
            og_machine = [m for m in machines if verplaats_ord in m][0]
            og_i = og_machine.index(verplaats_ord)

            og_machine.pop(og_i)

            for new_machine in machines:
                for new_i in range(len(new_machine) + 1):
                    if new_machine is og_machine and new_i == og_i: # De oorspronkelijke positie overslaan
                        continue

                    new_machine.insert(new_i, verplaats_ord)

                    kandidaat = pen_cost(data, machines)
                    if kandidaat < beste_penalty:
                        beste_penalty = kandidaat
                        beste_machines = copy.deepcopy(machines)

                    new_machine.pop(new_i) # Relocation ongedaan maken
            # Order terugzetten op oorspronkelijke positie
            og_machine.insert(og_i, verplaats_ord)

        # Beste gevonden oplossing accepteren
        if beste_machines is not None:
            machines = beste_machines
            huidige = beste_penalty
            verbeterd = True

    return machines

