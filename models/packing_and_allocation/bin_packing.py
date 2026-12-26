"""One-dimensional bin packing (04-packing-and-allocation/bin_packing.ipynb).

The notebook draws the item sizes at random without a seed; one instance is stored in data/bin_packing.json.
"""

import json
from pathlib import Path

import gamspy as gp

DATA = json.loads((Path(__file__).parents[2] / "data" / "bin_packing.json").read_text())


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(DATA["sizes"]), description="items")
    b = gp.Set(m, "b", records=[f"bin_{n}" for n in range(len(DATA["sizes"]))], description="bins")
    size = gp.Parameter(m, "size", domain=i, records=list(DATA["sizes"].items()))

    x = gp.Variable(m, "x", type="binary", domain=[i, b], description="item is in the bin")
    y = gp.Variable(m, "y", type="binary", domain=b, description="bin is used")

    pack = gp.Equation(m, "pack", domain=i)
    pack[i] = gp.Sum(b, x[i, b]) == 1
    capacity = gp.Equation(m, "capacity", domain=b)
    capacity[b] = gp.Sum(i, size[i] * x[i, b]) <= DATA["bin_size"] * y[b]

    model = gp.Model(
        m, "bin_packing", equations=m.getEquations(), problem="MIP", sense="min", objective=gp.Sum(b, y[b])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    bins = {}
    for (item, name), level in x.toDict().items():
        if level > 0.5:
            bins.setdefault(name, []).append(item)
    return {"objective": model.objective_value, "bins": bins}


if __name__ == "__main__":
    print(solve())
