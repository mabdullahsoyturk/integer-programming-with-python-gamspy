"""Shipping from factories to warehouses over capacitated lanes (03.5-network-flows/factory_routing_problem.ipynb)."""

import json
from pathlib import Path

import gamspy as gp

DATA = json.loads((Path(__file__).parents[2] / "data" / "factory_to_warehouse.json").read_text())


def solve():
    m = gp.Container()
    f = gp.Set(m, "f", records=list(DATA["supply"]), description="factories")
    w = gp.Set(m, "w", records=list(DATA["demand"]), description="warehouses")
    supply = gp.Parameter(m, "supply", domain=f, records=list(DATA["supply"].items()))
    demand = gp.Parameter(m, "demand", domain=w, records=list(DATA["demand"].items()))
    cost = gp.Parameter(m, "cost", domain=[f, w], records=[(o, d, c) for o, d, c, _ in DATA["lanes"]])
    capacity = gp.Parameter(m, "capacity", domain=[f, w], records=[(o, d, q) for o, d, _, q in DATA["lanes"]])

    # Every factory has a lane to every warehouse, so the lanes are the full product of the two sets.
    qty = gp.Variable(m, "qty", type="positive", domain=[f, w], description="quantity shipped")
    qty.up[f, w] = capacity[f, w]

    meet_demand = gp.Equation(m, "meet_demand", domain=w)
    meet_demand[w] = gp.Sum(f, qty[f, w]) == demand[w]
    respect_supply = gp.Equation(m, "respect_supply", domain=f)
    respect_supply[f] = gp.Sum(w, qty[f, w]) <= supply[f]

    model = gp.Model(
        m,
        "warehouse_routing",
        equations=m.getEquations(),
        problem="LP",
        sense="min",
        objective=gp.Sum([f, w], cost[f, w] * qty[f, w]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "qty": qty.toDict()}


if __name__ == "__main__":
    print(solve())
