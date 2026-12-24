import math
import random
import copy

from functies import pen_cost

# Machines random indelen
def random_indelen(data: dict) -> list:
    """
    Verdeelt de orders willekeurig over het aantal beschikbare machines.
    Zorgt ervoor dat het aantal orders per machine zo gelijk mogelijk is.

    Args:
        data: dictionary met de probleemdata (uit laad_data).
    Returns:
        Een lijst met daarin de lijsten van de orders per machine.
    """
    n = data["n_machines"] 

    machines = [[] for _ in range(n)]

    ceiling =  math.ceil(len(data["surface"]) / n)

    for o in data["surface"].keys():
        beschikbaar = []
        for m in machines:
            if len(m) < ceiling:
                beschikbaar.append(m)

        machine = random.choice(beschikbaar)
        machine.append(o)
    return machines

    
# simulated annealing 
def simulated_annealing(data: dict, start_schema: list, T: float, iteraties: int, alpha: float, iteraties_per_T: int = 1):
    """
    Zoekt naar een lage totale penalty met Simulated Annealing.

    Elke iteratie wordt één buuroplossign gemaakt:
        - swap (twee orders worden verwisseld)
        - of relocation (één order wordt verplaatst)
    De buuroplossing met een lagere penalty wordt altijd geaccepteerd.
    Een buuroplossing met hogere penalty wordt geaccepteerd met kans e^(-delta/T), met delta=penalty verschil met huidige oplossing
    De temperatuur T wordt na elke iteraties_per_T iteraties vermenigvuldigd met alpha, zo koelt de temperatuur af.

    Args:
        data: dictionary met de probleemdata (uit laad_data).
        start_schema: beginplanning, een lijst met per machine een lijst van orders.
        T: starttemperatuur.
        iteraties: aantal iteraties.
        alpha: afkoelfactor tussen 0 en 1.
        iteraties_per_T: na hoeveel iteraties de temperatuur wordt verlaagd (standaard 1).

    Returns:
        beste_schema: de beste gevonden planning, een lijst met per machine een lijst van orders.
        best: de totale penalty van beste_schema.
        huidige_lijst: de penalty van de huidige oplossing aan het einde van elke iteratie.
        best_lijst: de beste penalty tot en met elke iteratie.
        T_lijst: de temperatuur na elke iteratie.
    """
    if T <= 0:
        raise ValueError("T moet groter zijn dan 0")

    if not 0 < alpha < 1:
        raise ValueError("alpha moet tussen 0 en 1 liggen")

    if iteraties < 0:
        raise ValueError("iteraties mag niet negatief zijn")

    if iteraties_per_T < 1:
        raise ValueError("iteraties_per_T moet minimaal 1 zijn")
    
    machines = copy.deepcopy(start_schema) #werkt op een kopie, start_schema blijf ongewijzigd
    huidige = pen_cost(data, machines)
    best = huidige
    beste_schema = copy.deepcopy(machines)
    huidige_lijst, best_lijst, T_lijst = [], [], []

    for i in range(iteraties):
        tactiek = random.choice([0, 1])   # 0 = swap, 1 = relocation
        niet_leeg = [m for m in machines if m]   # machines met minstens één order

        if tactiek == 0: #swap
            machine1 = random.choice(niet_leeg)
            machine2 = random.choice(niet_leeg)
            swap1 = random.choice(machine1)
            swap2 = random.choice(machine2)
            i1 = machine1.index(swap1)
            i2 = machine2.index(swap2)
            machine1[i1] = swap2
            machine2[i2] = swap1

        else: #relocation
            og_machine = random.choice(niet_leeg)
            random_ord = random.choice(og_machine)
            og_i = og_machine.index(random_ord)
            new_machine = random.choice(machines) # mag ook dezelfde machine zijn
            
            og_machine.pop(og_i)
            random_i = random.randint(0, len(new_machine)) # 0 t/m len, dus ook achteraan
            while new_machine is og_machine and random_i == og_i and len(og_machine) > 0:
                random_i = random.randint(0, len(new_machine))   # dezelfde plek is geen verandering
            new_machine.insert(random_i, random_ord)

        kandidaat = pen_cost(data, machines)      # vanaf hier voor beide moves hetzelfde
        delta = kandidaat - huidige
        if T <= 0:          # Eerst controleren of de temperatuur nul of lager is, delen door nul kan niet.
            geaccepteerd = delta < 0
        elif delta < 0:     # Anders controleren of de kandidaat beter is
            geaccepteerd = True
        else:               # Ander acceptatiekans berekenen
            acceptatie = math.exp(-delta / T)
            geaccepteerd = random.random() < acceptatie

        if geaccepteerd:
            huidige = kandidaat
            if kandidaat < best:
                best = kandidaat
                beste_schema = copy.deepcopy(machines)
        else: 
            if tactiek == 0:   # swap terugdraaien
                machine1[i1] = swap1   
                machine2[i2] = swap2
            else:    # relocation terugdraaien
                new_machine.pop(random_i)  
                og_machine.insert(og_i, random_ord)

        if (i + 1) % iteraties_per_T == 0:   # checken of de temperatuur moet worden aangepast
            T *= alpha   # temperatuur afkoelen met alpha

        huidige_lijst.append(huidige)
        best_lijst.append(best)
        T_lijst.append(T)

    return beste_schema, best, huidige_lijst, best_lijst, T_lijst
