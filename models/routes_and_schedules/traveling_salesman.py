"""Asymmetric travelling salesman problem with MTZ constraints (05-routes-and-schedules/traveling_salesman.ipynb).

The notebook draws the distances at random without a seed; one instance is stored in data/traveling_salesman.json.
"""

import gamspy as gp
from _tours import build, optimize, routes


def solve():
    m, i, _, c, x, length = build("traveling_salesman.json", vehicles=1)
    d = gp.Alias(m, "d", alias_with=c)
    n = len(i)
    u = gp.Variable(m, "u", type="integer", domain=i, description="position in the tour")
    u.up[i] = n - 1
    order = gp.Equation(m, "order", domain=[i, i], description="no subtours")
    order[c, d].where[c.ord != d.ord] = u[c] - u[d] <= n * (1 - x[c, d]) - 1

    objective = optimize(m, length)
    return {"objective": objective, "tour": routes(x)[0]}


if __name__ == "__main__":
    print(solve())
