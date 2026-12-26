"""Four vehicles visiting three to six sites each (question 5 of traveling_salesman2_vehicle_routing.ipynb).

The notebook asks how to let every person visit between 3 and 6 sites and gives no solution. Here u is the number of
sites served so far, with the lifted ordering constraints of Kara and Bektas (2006):
the first site of a route has u = 1, the last one has u between 3 and 6.
"""

import gamspy as gp
from _tours import build, optimize, routes

K, SMALLEST, LARGEST = 4, 3, 6


def solve():
    m, i, _, c, x, length = build("vehicle_routing.json", vehicles=K)
    d = gp.Alias(m, "d", alias_with=c)
    u = gp.Variable(m, "u", type="positive", domain=i, description="position in the route")
    u.lo[c] = 1

    order = gp.Equation(m, "order", domain=[i, i], description="u increases by one along a route")
    order[c, d].where[c.ord != d.ord] = u[c] - u[d] + LARGEST * x[c, d] + (LARGEST - 2) * x[d, c] <= LARGEST - 1
    first = gp.Equation(m, "first", domain=i, description="u = 1 at the first site, at most 6 elsewhere")
    first[c] = u[c] + (LARGEST - 2) * x["org", c] - x[c, "org"] <= LARGEST - 1
    last = gp.Equation(m, "last", domain=i, description="u is at least 3 at the last site")
    last[c] = u[c] + x["org", c] + (2 - SMALLEST) * x[c, "org"] >= 2
    no_return = gp.Equation(m, "no_return", domain=i, description="no route with a single site")
    no_return[c] = x["org", c] + x[c, "org"] <= 1

    objective = optimize(m, length)
    return {"objective": objective, "routes": routes(x)}


if __name__ == "__main__":
    print(solve())
