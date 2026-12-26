"""Either-or constraints with a big M (unsorted/logical_operations.ipynb, section Big M).

x + 10 y <= 15 or 3 x - 8 y >= 9 must hold, with |x|, |y| <= 100. The notebook has no objective; the model is solved for
four directions of the objective, one record of the set k each.
"""

import gamspy as gp

DIRECTIONS = {"1,1": (1, 1), "-1,1": (-1, 1), "1,-1": (1, -1), "-1,-1": (-1, -1)}
M = 1200  # x + 10 y - 15 is at most 1085 and 9 - 3 x + 8 y at most 1109


def solve():
    m = gp.Container()
    k = gp.Set(m, "k", records=[f"d{n}" for n in range(len(DIRECTIONS))], description="directions")
    cx = gp.Parameter(m, "cx", domain=k, records=[(f"d{n}", c[0]) for n, c in enumerate(DIRECTIONS.values())])
    cy = gp.Parameter(m, "cy", domain=k, records=[(f"d{n}", c[1]) for n, c in enumerate(DIRECTIONS.values())])
    x = gp.Variable(m, "x", domain=k)
    y = gp.Variable(m, "y", domain=k)
    b = gp.Variable(m, "b", type="binary", domain=k, description="1 if the first constraint is imposed")
    for variable in (x, y):
        variable.lo[k], variable.up[k] = -100, 100

    first = gp.Equation(m, "first", domain=k)
    first[k] = x[k] + 10 * y[k] <= 15 + M * (1 - b[k])
    second = gp.Equation(m, "second", domain=k)
    second[k] = 3 * x[k] - 8 * y[k] >= 9 - M * b[k]

    model = gp.Model(
        m,
        "either_or",
        equations=[first, second],
        problem="MIP",
        sense="max",
        objective=gp.Sum(k, cx[k] * x[k] + cy[k] * y[k]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    xs, ys = x.toDict(), y.toDict()
    return {"best": {name: c[0] * xs[f"d{n}"] + c[1] * ys[f"d{n}"] for n, (name, c) in enumerate(DIRECTIONS.items())}}


if __name__ == "__main__":
    print(solve())
