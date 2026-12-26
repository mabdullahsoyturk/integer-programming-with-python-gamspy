"""Piecewise linear function modelled with binary variables (06-advanced-methods/non_linear_functions.ipynb).

f(x) = 10 x on [0, 1] and 2 x + 8 on [1, 2]. The notebook gives the formulation without solving it. Here it is evaluated
on a grid of x values and then used to maximise f. The notebook writes f = 10 x1 - 2 x2 + 8 b2; the sign of the second
term is a misprint (+2 x2 matches its own definition of f).
"""

import gamspy as gp

SEGMENTS = [("1", 0, 1, 10, 0), ("2", 1, 2, 2, 8)]  # name, from, to, slope, intercept
GRID = [round(0.1 * k, 1) for k in range(21)]


def solve():
    m = gp.Container()
    p = gp.Set(m, "p", records=GRID, description="points at which f is evaluated")
    s = gp.Set(m, "s", records=[row[0] for row in SEGMENTS], description="segments")
    lower, upper, slope, intercept = (
        gp.Parameter(m, name, domain=s, records=[(row[0], row[k]) for row in SEGMENTS])
        for k, name in enumerate(["lower", "upper", "slope", "intercept"], start=1)
    )
    at = gp.Parameter(m, "at", domain=p, records=[(x, x) for x in GRID])

    x = gp.Variable(m, "x", domain=p)
    part = gp.Variable(m, "part", type="positive", domain=[p, s], description="x if it lies in the segment, else 0")
    b = gp.Variable(m, "b", type="binary", domain=[p, s], description="x lies in the segment")

    from_lower = gp.Equation(m, "from_lower", domain=[p, s])
    from_lower[p, s] = part[p, s] >= lower[s] * b[p, s]
    to_upper = gp.Equation(m, "to_upper", domain=[p, s])
    to_upper[p, s] = part[p, s] <= upper[s] * b[p, s]
    one_segment = gp.Equation(m, "one_segment", domain=p)
    one_segment[p] = gp.Sum(s, b[p, s]) == 1
    split = gp.Equation(m, "split", domain=p)
    split[p] = x[p] == gp.Sum(s, part[p, s])

    f = gp.Variable(m, "f", domain=p)
    define_f = gp.Equation(m, "define_f", domain=p)
    define_f[p] = f[p] == gp.Sum(s, slope[s] * part[p, s] + intercept[s] * b[p, s])

    model = gp.Model(m, "piecewise", equations=m.getEquations(), problem="MIP", sense="max", objective=gp.Sum(p, f[p]))
    x.fx[p] = at[p]
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    values = {k: f.toDict().get(k, 0.0) for k in map(str, GRID)}

    x.lo[p], x.up[p] = 0, 2
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"f": values, "maximum": model.objective_value / len(GRID)}


if __name__ == "__main__":
    print(solve())
