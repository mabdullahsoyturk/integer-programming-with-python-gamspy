"""Logical operations and products with binary variables (unsorted/logical_operations.ipynb, first part).

The notebook only lists the constraints. They are checked here on every input: each case is one record of a set and
all cases are solved in one model. The notebook gives x + y <= 1 for XOR, which is NOT AND; the exclusive or below
combines its OR and AND constraints.
"""

import gamspy as gp

CASES = ["00", "01", "10", "11"]
VALUES = [-3.0, -1.5, 0.0, 2.0, 5.0]
LOW, HIGH = min(VALUES), max(VALUES)


def solve():
    m = gp.Container()
    c = gp.Set(m, "c", records=CASES, description="values of the pair (x, y)")
    x = gp.Parameter(m, "x", domain=c, records=[(k, int(k[0])) for k in CASES])
    y = gp.Parameter(m, "y", domain=c, records=[(k, int(k[1])) for k in CASES])

    z_not = gp.Variable(m, "z_not", type="binary", domain=c)
    z_or = gp.Variable(m, "z_or", type="binary", domain=c)
    z_and = gp.Variable(m, "z_and", type="binary", domain=c)
    z_xor = gp.Variable(m, "z_xor", type="binary", domain=c)
    not_both = gp.Variable(m, "not_both", type="binary", domain=c, description="1 if x + y <= 1 holds")
    implies = gp.Variable(m, "implies", type="binary", domain=c, description="1 if y >= x holds")

    equations = {
        "not_1": z_not[c] == 1 - x[c],
        "or_1": z_or[c] >= x[c],
        "or_2": z_or[c] >= y[c],
        "or_3": z_or[c] <= x[c] + y[c],
        "and_1": z_and[c] <= x[c],
        "and_2": z_and[c] <= y[c],
        "and_3": z_and[c] >= x[c] + y[c] - 1,
        "xor_1": z_xor[c] == z_or[c] - z_and[c],
        # The last two are conditions on x and y, not new variables; the big-M term shows whether they hold.
        "not_both_1": x[c] + y[c] <= 1 + (1 - not_both[c]),
        "implies_1": y[c] >= x[c] - (1 - implies[c]),
    }

    b = gp.Set(m, "b", records=[0, 1], description="value of the binary factor")
    v = gp.Set(m, "v", records=VALUES, description="value of the continuous factor")
    factor = gp.Parameter(m, "factor", domain=b, records=[(0, 0), (1, 1)])
    value = gp.Parameter(m, "value", domain=v, records=[(q, q) for q in VALUES])
    product = gp.Variable(m, "product", domain=[b, v])
    products = {
        "product_1": product[b, v] >= factor[b] * LOW,
        "product_2": product[b, v] <= factor[b] * HIGH,
        "product_3": value[v] - product[b, v] >= (1 - factor[b]) * LOW,
        "product_4": value[v] - product[b, v] <= (1 - factor[b]) * HIGH,
    }

    for name, definition in equations.items():
        gp.Equation(m, name, domain=c, definition=definition)
    for name, definition in products.items():
        gp.Equation(m, name, domain=[b, v], definition=definition)

    model = gp.Model(
        m,
        "logical_operations",
        equations=m.getEquations(),
        problem="MIP",
        sense="max",
        objective=gp.Sum(c, not_both[c] + implies[c]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal

    results = {"not": z_not, "or": z_or, "and": z_and, "xor": z_xor, "not_both": not_both, "implies": implies}
    out = {name: {k: round(level) for k, level in z.toDict().items()} for name, z in results.items()}
    out["product"] = {f"{i}*{float(q)}": level for (i, q), level in product.toDict().items()}
    return out


if __name__ == "__main__":
    print(solve())
