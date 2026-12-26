"""0-1 knapsack problem (04-packing-and-allocation/knapsack_problem.ipynb).

The notebook draws weights and values at random without a seed; one instance is stored in data/knapsack.json.
"""

import json
from pathlib import Path

import gamspy as gp

DATA = json.loads((Path(__file__).parents[2] / "data" / "knapsack.json").read_text())


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(DATA["weights"]), description="items")
    weight = gp.Parameter(m, "weight", domain=i, records=list(DATA["weights"].items()))
    value = gp.Parameter(m, "value", domain=i, records=list(DATA["values"].items()))
    x = gp.Variable(m, "x", type="binary", domain=i, description="item is taken")

    capacity = gp.Equation(m, "capacity")
    capacity[...] = gp.Sum(i, weight[i] * x[i]) <= DATA["W"]

    model = gp.Model(
        m, "knapsack", equations=[capacity], problem="MIP", sense="max", objective=gp.Sum(i, value[i] * x[i])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "items": [k for k, level in x.toDict().items() if level > 0.5]}


if __name__ == "__main__":
    print(solve())
