"""Multiple travelling salesmen, four sites each (05-routes-and-schedules/traveling_salesman2_vehicle_routing.ipynb).

The notebook draws the site positions at random without a seed; the distances of one instance are stored in
data/vehicle_routing.json. The big-M in the ordering constraints is N/K = 17/4, which limits a route to four sites.
"""

import gamspy as gp
from _tours import build, optimize, routes

K = 4


def solve():
    m, i, _, c, x, length = build("vehicle_routing.json", vehicles=K)
    d = gp.Alias(m, "d", alias_with=c)
    n = len(i) / K
    u = gp.Variable(m, "u", type="integer", domain=i, description="position in the route")
    u.up[i] = len(i) - 1
    order = gp.Equation(m, "order", domain=[i, i], description="no subtours")
    order[c, d].where[c.ord != d.ord] = u[c] - u[d] <= n * (1 - x[c, d]) - 1

    objective = optimize(m, length)
    return {"objective": objective, "routes": routes(x)}


if __name__ == "__main__":
    print(solve())
