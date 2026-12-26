"""Run the original notebooks and record their results in oracle/expected.json.

    python oracle/run_reference.py <checkout of cochoa0x1/integer-programming-with-python>

The code cells are executed in order, unmodified except that IPython magics are dropped, plots are stubbed out and
the renamed pandas argument `sheetname` is updated. They use the PuLP 2 interface; PuLP 2.9 solves them with its
bundled CBC. Notebooks that draw random data without a seed are run after np.random.seed(0); the drawn instance is
written to data/, where the GAMSPy models read it.

Formulations that the notebooks only describe in text are checked in derived() by enumeration or a separate PuLP model.
"""

import json
import os
import sys
import tempfile
from itertools import combinations, product
from pathlib import Path
from unittest import mock

import networkx as nx
import numpy as np
import pulp

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = Path(sys.argv[1]).resolve()
DATA = ROOT / "data"

original_solve = pulp.LpProblem.solve
pulp.LpProblem.solve = lambda self, solver=None: original_solve(self, pulp.PULP_CBC_CMD(msg=False, gapRel=0, threads=4))
for name in ("matplotlib", "matplotlib.pyplot", "seaborn"):
    sys.modules[name] = mock.MagicMock()
nx.draw = nx.draw_networkx_labels = mock.MagicMock()


def run(notebook, stop=None):
    """Execute the code cells of a notebook and return its namespace."""
    np.random.seed(0)  # noqa: NPY002
    space = {"__name__": "notebook"}
    cells = [c for c in json.loads((UPSTREAM / notebook).read_text())["cells"] if c["cell_type"] == "code"]
    for cell in cells[:stop]:
        lines = "".join(cell["source"]).replace("sheetname=", "sheet_name=").replace("%time ", "").splitlines()
        exec("\n".join(line for line in lines if not line.startswith("%")), space)
    return space


def save(name, data):
    (DATA / name).write_text(json.dumps(data, indent=1, default=lambda v: v.item()) + "\n")


def objective(space):
    assert space["prob"].status == pulp.LpStatusOptimal
    return pulp.value(space["prob"].objective)


def pairs(table):
    return [[a, b, value] for (a, b), value in table.items()]


# Not in the notebooks: vehicle size, cost per vehicle and cost per unit relative to the lane cost.
MODES = {
    "truck": {"size": 20, "initial_cost": 15, "unit_factor": 1.0},
    "rail": {"size": 90, "initial_cost": 50, "unit_factor": 0.8},
}
expected = {}


def record(model, source, kind, values, note=None, **tolerances):
    case = {"source": source, "kind": kind}
    if note:
        case["note"] = note
    expected[f"models/{model}.py"] = case | tolerances | {"expected": values}


def main():
    source = "01-introduction/Linear Programming.ipynb"
    space = run(source)
    record(
        "introduction/linear_programming",
        source,
        "executed",
        {"objective": objective(space)} | {v: space[v].varValue for v in "xyz"},
    )

    source = "01-introduction/vitamin-problem.ipynb"
    scratch = Path(tempfile.mkdtemp())  # the notebook writes a csv file next to the vitamin list
    (scratch / "vitamins.txt").write_text((UPSTREAM / "01-introduction/vitamins.txt").read_text())
    os.chdir(scratch)
    with mock.patch.dict(sys.modules, {"IPython": mock.MagicMock(), "IPython.display": mock.MagicMock()}):
        space = run(source)
    save("vitamin_costs.json", space["vitamin_cost"])
    record(
        "introduction/vitamin_problem",
        source,
        "executed",
        {"objective": objective(space)},
    )

    source = "03.5-network-flows/factory_routing_problem.ipynb"
    os.chdir(UPSTREAM / "03.5-network-flows")
    space = run(source, stop=-6)  # the last cells only re-check the solution in pandas
    frames = {k: space[k] for k in ("factories", "warehouses", "lanes")}
    save(
        "factory_to_warehouse.json",
        {
            "supply": dict(zip(frames["factories"].Factory, frames["factories"].Supply)),
            "demand": dict(zip(frames["warehouses"].Warehouse, frames["warehouses"].Demand)),
            "lanes": frames["lanes"][["origin", "destination", "cost", "capacity"]].values.tolist(),
        },
    )
    save(
        "factory_routing_fixed_costs.json",
        {
            "supply": dict(zip(frames["factories"].Factory, frames["factories"].Supply)),
            "demand": dict(zip(frames["warehouses"].Warehouse, frames["warehouses"].Demand)),
            "lanes": frames["lanes"][["origin", "destination", "cost"]].values.tolist(),
            "modes": MODES,
        },
    )
    record("network_flows/factory_routing_problem", source, "executed", {"objective": objective(space)})

    source = "04-packing-and-allocation/bin_packing.ipynb"
    space = run(source)
    save("bin_packing.json", {"bin_size": space["bin_size"], "sizes": space["item_sizes"]})
    record("packing_and_allocation/bin_packing", source, "executed", {"objective": objective(space)})

    source = "04-packing-and-allocation/knapsack_problem.ipynb"
    space = run(source)
    save(
        "knapsack.json", {k: space[n] for k, n in (("W", "W"), ("weights", "item_weights"), ("values", "item_values"))}
    )
    record("packing_and_allocation/knapsack_problem", source, "executed", {"objective": objective(space)})

    source = "05-routes-and-schedules/traveling_salesman.ipynb"
    space = run(source)
    save("traveling_salesman.json", {"sites": space["sites"], "distances": pairs(space["distances"])})
    record("routes_and_schedules/traveling_salesman", source, "executed", {"objective": objective(space)})

    source = "05-routes-and-schedules/traveling_salesman2_vehicle_routing.ipynb"
    space = run(source, stop=11)  # up to the solve
    save("vehicle_routing.json", {"K": space["K"], "sites": space["sites"], "distances": pairs(space["distances"])})
    record("routes_and_schedules/vehicle_routing", source, "executed", {"objective": objective(space)})


def fixed_cost_routing(modes):
    data = json.loads((DATA / "factory_routing_fixed_costs.json").read_text())
    lanes = {(o, d, m): c * data["modes"][m]["unit_factor"] for o, d, c in data["lanes"] for m in modes}
    prob = pulp.LpProblem("fixed_costs", pulp.LpMinimize)
    qty = pulp.LpVariable.dicts("qty", lanes, lowBound=0)
    n = pulp.LpVariable.dicts("n", lanes, lowBound=0, cat="Integer")
    prob += pulp.lpSum(lanes[k] * qty[k] + data["modes"][k[2]]["initial_cost"] * n[k] for k in lanes)
    for o, supply in data["supply"].items():
        prob += pulp.lpSum(qty[k] for k in lanes if k[0] == o) <= supply
    for d, demand in data["demand"].items():
        prob += pulp.lpSum(qty[k] for k in lanes if k[1] == d) == demand
    for k in lanes:
        prob += qty[k] <= data["modes"][k[2]]["size"] * n[k]
    prob.solve()
    assert prob.status == pulp.LpStatusOptimal
    return pulp.value(prob.objective)


def best_routes(data, smallest, largest):
    """Cheapest way to split the sites over K routes of smallest..largest sites (dynamic programming over subsets)."""
    sites = [s for s in data["sites"] if s != "org"]
    dist = {(a, b): d for a, b, d in data["distances"]}
    path = {(1 << i, i): dist["org", s] for i, s in enumerate(sites)}  # cheapest path org -> subset, ending in i
    closed = {}
    for size in range(1, largest + 1):
        for members in combinations(range(len(sites)), size):
            mask = sum(1 << i for i in members)
            for i in members if size > 1 else ():
                rest = mask ^ (1 << i)
                path[mask, i] = min(path[rest, j] + dist[sites[j], sites[i]] for j in members if j != i)
            if size >= smallest:
                closed[mask] = min(path[mask, i] + dist[sites[i], "org"] for i in members)
    masks, costs = np.array(list(closed)), np.array(list(closed.values()))
    best = {0: 0.0}
    for _ in range(data["K"]):
        table = np.full(1 << len(sites), np.inf)
        for mask, cost in best.items():
            free = (masks & mask) == 0
            union = masks[free] | mask
            table[union] = np.minimum(table[union], costs[free] + cost)
        # routes can be numbered so that the first site belongs to the first one
        best = {int(m): float(table[m]) for m in np.flatnonzero(np.isfinite(table)) if m & 1}
    return best[(1 << len(sites)) - 1]


def derived():
    source = "06-advanced-methods/non_linear_functions.ipynb"
    grid = [round(0.1 * i, 1) for i in range(21)]
    record(
        "advanced_methods/piecewise_function",
        source,
        "derived",
        {"f": {str(x): 10 * x if x <= 1 else 2 * x + 8 for x in grid}, "maximum": 12.0},
        "The function itself, evaluated directly. The notebook writes -2 x2 in the linearised f; the plot, the "
        "definition of f and this model use +2 x2.",
    )
    record(
        "advanced_methods/factory_routing_fixed_costs",
        source,
        "derived",
        {"trucks_only": fixed_cost_routing(["truck"]), "trucks_and_rail": fixed_cost_routing(["truck", "rail"])},
        "The notebook gives the formulation without numbers. Reference: separate PuLP model solved with CBC.",
    )

    source = "unsorted/logical_operations.ipynb"
    bits = list(product((0, 1), repeat=2))
    table = {
        "not": {f"{x}{y}": 1 - x for x, y in bits},
        "or": {f"{x}{y}": x | y for x, y in bits},
        "and": {f"{x}{y}": x & y for x, y in bits},
        "xor": {f"{x}{y}": x ^ y for x, y in bits},
        "not_both": {f"{x}{y}": 1 - (x & y) for x, y in bits},
        "implies": {f"{x}{y}": int(not x or y) for x, y in bits},
    }
    values = (-3.0, -1.5, 0.0, 2.0, 5.0)
    record(
        "unsorted/logical_operations",
        source,
        "derived",
        table | {"product": {f"{b}*{v}": b * v for b in (0, 1) for v in values}},
        "Truth tables. The notebook models XOR as x + y <= 1, which also accepts x = y = 0 and is therefore NOT AND; "
        "both are included.",
    )
    big_m = {}
    for cx, cy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        best = []
        for constraint in (lambda x, y: x + 10 * y <= 15, lambda x, y: 3 * x - 8 * y >= 9):
            prob = pulp.LpProblem("one_side", pulp.LpMaximize)
            x, y = pulp.LpVariable("x", -100, 100), pulp.LpVariable("y", -100, 100)
            prob += cx * x + cy * y
            prob += constraint(x, y)
            prob.solve()
            best.append(pulp.value(prob.objective))
        big_m[f"{cx},{cy}"] = max(best)
    record(
        "unsorted/big_m_either_or",
        source,
        "derived",
        {"best": big_m},
        "Better of the two LPs in which one of the constraints is imposed.",
    )
    nearest = {
        str(t): min(max(lo - t, t - hi, 0) for lo, hi in ((0, 10), (25, 40))) for t in (-5, 4, 12, 17, 18, 24, 33, 50)
    }
    record("unsorted/disjunction", source, "derived", {"distance": nearest}, "Distance to the closer interval.")

    source = "05-routes-and-schedules/traveling_salesman2_vehicle_routing.ipynb"
    data = json.loads((DATA / "vehicle_routing.json").read_text())
    assert (
        abs(
            best_routes(data, 4, 4)
            - expected["models/routes_and_schedules/vehicle_routing.py"]["expected"]["objective"]
        )
        < 1e-6
    )
    record(
        "routes_and_schedules/vehicle_routing_flexible",
        source,
        "derived",
        {"objective": best_routes(data, 3, 6)},
        "Question 5 of the notebook (no solution there). Reference: dynamic programming over subsets of sites.",
    )


if __name__ == "__main__":
    main()
    derived()
    (ROOT / "oracle" / "expected.json").write_text(json.dumps(expected, indent=1) + "\n")
