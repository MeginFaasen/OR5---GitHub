import math
import random
import copy

from functies import pen_cost

# Machines random indelen
def random_indelen(data: dict) -> list:
    """
    Verdeelt de orders willekeurig over het aantal beschikbare machines.
    Zorgt ervoor dat het aantal orders per machine zo gelijk mogelijk is.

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
    Swapt of relocate orders om een buurruimte te onderzoeken, dit gegeven iteraties keer. Per gevonden gevonden buurruimte wordt de penalty kosten uitgerekend
    en door de gegeven T temperatuur wordt de acceptatie waarde berekent. Vervolgens een random getal, zodat af en toe een verslechtering wordt geaccepteerd.
    De temperatuur zal na iteraties_per_T alpha keer afkoelen.

    Returns:
        Een lijst van de lijsten met orders per machine van het best gevonden schema, 
        De beste penalty kosten,
        huidige_lijst, 
        best_lijst, 
        T_lijst
    """
    machines = copy.deepcopy(start_schema) #werkt op een kopie, start_schema blijf ongewijzigd
    huidige = pen_cost(data, machines)
    best = huidige
    beste_schema = copy.deepcopy(machines)
    huidige_lijst, best_lijst, T_lijst = [], [], []

    for i in range(iteraties):
        tactiek = random.choice([0, 1]) #  0 = swap, 1 = relocation

        if tactiek == 0: #swap
            machine1 = random.choice(machines)
            machine2 = random.choice(machines)
            swap1 = random.choice(machine1)
            swap2 = random.choice(machine2)
            i1 = machine1.index(swap1)
            i2 = machine2.index(swap2)
            machine1[i1] = swap2
            machine2[i2] = swap1

        else: #relocation
            og_machine = random.choice(machines)
            random_ord = random.choice(og_machine)
            og_i = og_machine.index(random_ord)
            new_machine = random.choice(machines) # mag ook dezelfde machine zijn
            
            og_machine.pop(og_i)
            random_i = random.randint(0, len(new_machine)) # 0 t/m len, dus ook achteraan
            while new_machine is og_machine and random_i == og_i:
                random_i = random.randint(0, len(new_machine))   # dezelfde plek is geen verandering
            new_machine.insert(random_i, random_ord)

        kandidaat = pen_cost(data, machines)      # vanaf hier voor beide moves hetzelfde
        delta = kandidaat - huidige
        if delta < 0:
            geaccepteerd = True
        else:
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

        if (i + 1) % iteraties_per_T == 0:   
            T *= alpha

        huidige_lijst.append(huidige)
        best_lijst.append(best)
        T_lijst.append(T)

    return beste_schema, best, huidige_lijst, best_lijst, T_lijst
