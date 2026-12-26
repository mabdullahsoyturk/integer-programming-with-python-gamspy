"""Factory routing with a cost per vehicle, by truck or by rail (06-advanced-methods/non_linear_functions.ipynb).

The notebook extends the factory routing problem: a lane costs initial_cost * n + unit_cost * qty, where n counts the
vehicles sent, and a second copy of the lanes models rail. It gives no numbers for the vehicle size and the initial
cost; those in data/factory_routing_fixed_costs.json were chosen for this repository.
"""

import json
from pathlib import Path

import gamspy as gp

DATA = json.loads((Path(__file__).parents[2] / "data" / "factory_routing_fixed_costs.json").read_text())


def solve():
    m = gp.Container()
    f = gp.Set(m, "f", records=list(DATA["supply"]), description="factories")
    w = gp.Set(m, "w", records=list(DATA["demand"]), description="warehouses")
    t = gp.Set(m, "t", records=list(DATA["modes"]), description="modes of transport")
    allowed = gp.Set(m, "allowed", domain=t, records=["truck"], description="modes that may be used")
    supply = gp.Parameter(m, "supply", domain=f, records=list(DATA["supply"].items()))
    demand = gp.Parameter(m, "demand", domain=w, records=list(DATA["demand"].items()))
    cost = gp.Parameter(m, "cost", domain=[f, w], records=DATA["lanes"], description="cost per unit by truck")
    size, initial_cost, unit_factor = (
        gp.Parameter(m, name, domain=t, records=[(k, mode[name]) for k, mode in DATA["modes"].items()])
        for name in ("size", "initial_cost", "unit_factor")
    )

    qty = gp.Variable(m, "qty", type="positive", domain=[f, w, t], description="quantity shipped")
    n = gp.Variable(m, "n", type="integer", domain=[f, w, t], description="vehicles sent")
    n.up[f, w, t] = gp.math.ceil(demand[w] / size[t])

    meet_demand = gp.Equation(m, "meet_demand", domain=w)
    meet_demand[w] = gp.Sum([f, allowed], qty[f, w, allowed]) == demand[w]
    respect_supply = gp.Equation(m, "respect_supply", domain=f)
    respect_supply[f] = gp.Sum([w, allowed], qty[f, w, allowed]) <= supply[f]
    fill = gp.Equation(m, "fill", domain=[f, w, t])
    fill[f, w, allowed] = qty[f, w, allowed] <= size[allowed] * n[f, w, allowed]
    # Redundant at an optimum of a problem with integer quantities: only the last vehicle is partly loaded.
    nearly_full = gp.Equation(m, "nearly_full", domain=[f, w, t])
    nearly_full[f, w, allowed] = qty[f, w, allowed] >= size[allowed] * (n[f, w, allowed] - 1) + 1

    model = gp.Model(
        m,
        "fixed_costs",
        equations=m.getEquations(),
        problem="MIP",
        sense="min",
        objective=gp.Sum(
            [f, w, allowed],
            unit_factor[allowed] * cost[f, w] * qty[f, w, allowed] + initial_cost[allowed] * n[f, w, allowed],
        ),
    )
    results = {}
    for name, modes in (("trucks_only", ["truck"]), ("trucks_and_rail", ["truck", "rail"])):
        allowed.setRecords(modes)
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        results[name] = model.objective_value
    return results


if __name__ == "__main__":
    print(solve())
