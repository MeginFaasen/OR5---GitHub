import copy
from functies import pen_cost

# Improved search
def improving_search(data: dict, beste_schema: list):
    machines = copy.deepcopy(beste_schema)   
    huidige = pen_cost(data, machines)
    
    verbeterd = True
    while verbeterd: #blijft doorgaan zolang de vorige ronde een verbetering vond
        verbeterd = False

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
                        if kandidaat < huidige:   # geaccepteerd
                            huidige = kandidaat
                            verbeterd = True
                        else:                     # niet geaccepteerd
                            machine1[p1] = swap1
                            machine2[p2] = swap2

        # Alle mogelijke relocations
        alle_orders = [o for m in machines for o in m]   # vaste lijst, de plekken veranderen wel
        for verplaats_ord in alle_orders:
            og_machine = [m for m in machines if verplaats_ord in m][0]   # machine waar de order nu staat
            og_i = og_machine.index(verplaats_ord)
            og_machine.pop(og_i)                      # order even weghalen

            gevonden = False
            for new_machine in machines:              # elke machine, ook de eigen
                for new_i in range(len(new_machine) + 1):   # elke plek, ook achteraan
                    if new_machine is og_machine and new_i == og_i:
                        continue                      # dezelfde plek is geen verandering
                    new_machine.insert(new_i, verplaats_ord)

                    kandidaat = pen_cost(data, machines)
                    if kandidaat < huidige:           # geaccepteerd
                        huidige = kandidaat
                        verbeterd = True
                        gevonden = True
                        break
                    else:                             # niet geaccepteerd
                        new_machine.pop(new_i)
                if gevonden:
                    break

            if not gevonden:
                og_machine.insert(og_i, verplaats_ord)   # geen betere plek: terug naar de oude plek

    return machines


