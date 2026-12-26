"""First linear program with three variables (01-introduction/Linear Programming.ipynb)."""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x", type="positive")
    y = gp.Variable(m, "y", type="positive")
    z = gp.Variable(m, "z", type="positive")
    x.up = y.up = z.up = 10

    total = gp.Equation(m, "total")
    total[...] = x + y + z >= 20

    model = gp.Model(m, "hello", equations=[total], problem="LP", sense="min", objective=5 * x + 10 * y + 6 * z)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": x.toValue(), "y": y.toValue(), "z": z.toValue()}


if __name__ == "__main__":
    print(solve())
