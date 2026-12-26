"""Cheapest multivitamin formula with logical side conditions (01-introduction/vitamin-problem.ipynb).

The notebook draws the ingredient costs with seed 42; they are stored in data/vitamin_costs.json. The ingredient file
lists magnesium twice, so the notebook counts its share twice in every sum; here it is one ingredient. The optimal
formula contains no magnesium, so the result is the same. Vitamin K and thiamin cost the same, so the formula is not
unique.
"""

import json
from pathlib import Path

import gamspy as gp

COSTS = json.loads((Path(__file__).parents[2] / "data" / "vitamin_costs.json").read_text())


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=list(COSTS), description="ingredients")
    minerals = gp.Set(m, "minerals", domain=v, records=["Iron", "Zinc", "Magnesium"])
    acd = gp.Set(m, "acd", domain=v, records=["Vitamin A", "Vitamin C", "Vitamin D"])
    cost = gp.Parameter(m, "cost", domain=v, records=list(COSTS.items()))

    u = gp.Variable(m, "u", type="positive", domain=v, description="share of the formula")
    b = gp.Variable(m, "b", type="binary", domain=v, description="ingredient is used")
    u.up[v] = 0.2

    mineral_share = gp.Equation(m, "mineral_share")
    mineral_share[...] = gp.Sum(minerals, u[minerals]) >= 0.1
    acd_share = gp.Equation(m, "acd_share")
    acd_share[...] = gp.Sum(acd, u[acd]) >= 0.2
    used = gp.Equation(m, "used", domain=v)
    used[v] = u[v] <= b[v]
    smallest_share = gp.Equation(m, "smallest_share", domain=v)
    smallest_share[v] = u[v] >= 0.05 - 100 * (1 - b[v])
    at_least = gp.Equation(m, "at_least")
    at_least[...] = gp.Sum(v, b[v]) >= 5
    at_most = gp.Equation(m, "at_most")
    at_most[...] = gp.Sum(v, b[v]) <= 10
    magnesium = gp.Equation(m, "magnesium", description="magnesium needs calcium and zinc")
    magnesium[...] = 2 * b["Magnesium"] <= b["Calcium"] + b["Zinc"]
    b_vitamin = gp.Equation(m, "b_vitamin", description="exactly one of B6 and B12")
    b_vitamin[...] = b["Vitamin B12"] + b["Vitamin B6"] == 1
    complete = gp.Equation(m, "complete")
    complete[...] = gp.Sum(v, u[v]) == 1

    model = gp.Model(
        m,
        "vitamin",
        equations=m.getEquations(),
        problem="MIP",
        sense="min",
        objective=gp.Sum(v, cost[v] * u[v]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "percent": {k: q for k, q in u.toDict().items() if q > 1e-9}}


if __name__ == "__main__":
    print(solve())
