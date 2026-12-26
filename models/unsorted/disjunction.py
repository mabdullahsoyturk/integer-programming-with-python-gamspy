"""A variable restricted to one of two intervals (unsorted/logical_operations.ipynb, section Disjunctions).

The notebook gives A + (C - A) b <= x <= B + (D - B) b without numbers. Here x lies in [0, 10] or [25, 40] and the model
finds the admissible value closest to several targets.
"""

import gamspy as gp

A, B, C, D = 0, 10, 25, 40
TARGETS = [-5, 4, 12, 17, 18, 24, 33, 50]


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=TARGETS, description="targets")
    target = gp.Parameter(m, "target", domain=t, records=[(q, q) for q in TARGETS])
    x = gp.Variable(m, "x", domain=t)
    distance = gp.Variable(m, "distance", type="positive", domain=t)
    b = gp.Variable(m, "b", type="binary", domain=t, description="x lies in the second interval")

    lower = gp.Equation(m, "lower", domain=t)
    lower[t] = x[t] >= A + (C - A) * b[t]
    upper = gp.Equation(m, "upper", domain=t)
    upper[t] = x[t] <= B + (D - B) * b[t]
    above = gp.Equation(m, "above", domain=t)
    above[t] = distance[t] >= x[t] - target[t]
    below = gp.Equation(m, "below", domain=t)
    below[t] = distance[t] >= target[t] - x[t]

    model = gp.Model(
        m,
        "disjunction",
        equations=m.getEquations(),
        problem="MIP",
        sense="min",
        objective=gp.Sum(t, distance[t]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"x": x.toDict(), "distance": distance.toDict()}


if __name__ == "__main__":
    print(solve())
