"""Shared pieces of the routing models: data, degree constraints and reading the routes from a solution."""

import json
from pathlib import Path

import gamspy as gp


def build(file, vehicles):
    """Container with sites, arcs, distances and the constraints that `vehicles` arcs leave and enter the origin."""
    data = json.loads((Path(__file__).parents[2] / "data" / file).read_text())
    m = gp.Container()
    i = gp.Set(m, "i", records=data["sites"], description="sites")
    j = gp.Alias(m, "j", alias_with=i)
    c = gp.Set(m, "c", domain=i, records=data["sites"][1:], description="sites other than the origin")
    visits = gp.Parameter(m, "visits", domain=i, records=[(s, vehicles if s == "org" else 1) for s in data["sites"]])
    distance = gp.Parameter(m, "distance", domain=[i, j], records=data["distances"])

    x = gp.Variable(m, "x", type="binary", domain=[i, j], description="j follows directly on i")
    x.fx[i, i] = 0
    inbound = gp.Equation(m, "inbound", domain=j)
    inbound[j] = gp.Sum(i.where[i.ord != j.ord], x[i, j]) == visits[j]
    outbound = gp.Equation(m, "outbound", domain=i)
    outbound[i] = gp.Sum(j.where[i.ord != j.ord], x[i, j]) == visits[i]
    return m, i, j, c, x, gp.Sum([i, j], distance[i, j] * x[i, j])


def optimize(m, objective):
    model = gp.Model(m, "routing", equations=m.getEquations(), problem="MIP", sense="min", objective=objective)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def routes(x):
    arcs = [arc for arc, level in x.toDict().items() if level > 0.5]
    follow = {a: b for a, b in arcs if a != "org"}
    out = []
    for start in (b for a, b in arcs if a == "org"):
        route = ["org", start]
        while route[-1] != "org":
            route.append(follow[route[-1]])
        out.append(route)
    return out
