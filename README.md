# Integer Programming with Python in GAMSPy

GAMSPy translations of the models in the notebooks of
[Integer Programming with Python](https://github.com/cochoa0x1/integer-programming-with-python): a first LP, a
multivitamin blend, factory routing, bin packing, knapsack, travelling salesman and vehicle routing, and the
modelling techniques the notebooks describe (piecewise functions, fixed costs, logical conditions, big M, disjunctions).

Translated from `cochoa0x1/integer-programming-with-python` at commit `4eb8efa863bb2c5ca2a23980c87816719023e9a9`.
This is an independent adaptation, not affiliated with the author of the notebooks.

## Usage

```sh
uv sync
uv run python models/introduction/vitamin_problem.py   # run one model
uv run pytest -n auto                                  # compare every model with its reference value
```

All models run with the solvers bundled with GAMSPy (CPLEX). `bin_packing` has 2550 binary variables and needs a full
or academic GAMSPy license.

## How the translations are checked

Each model defines `solve()`, which returns its results. The test suite compares them with `oracle/expected.json`.
For the notebooks that solve a model, the reference was recorded by running the notebook itself:

```sh
uv run --group oracle python oracle/run_reference.py <checkout of cochoa0x1/integer-programming-with-python>
```

The notebooks use the PuLP 2 interface, so they are run with PuLP 2.9 and its bundled CBC. Four notebooks draw random
data without a seed; one instance of each was drawn with the original code and seed 0 and stored in `data/`. Where a
model has several optimal solutions, only the objective is compared.

Two notebooks (`non_linear_functions`, `logical_operations`) contain formulations without data or code. Those models
are checked against direct evaluation, enumeration or a separate PuLP model (kind "derived").

## Models

| Model | Description | Translated from | Reference value |
|---|---|---|---|
| [advanced_methods/factory_routing_fixed_costs](models/advanced_methods/factory_routing_fixed_costs.py) | Factory routing with a cost per vehicle, by truck or by rail (06-advanced-methods/non_linear_functions.ipynb). | `06-advanced-methods/non_linear_functions.ipynb` | derived |
| [advanced_methods/piecewise_function](models/advanced_methods/piecewise_function.py) | Piecewise linear function modelled with binary variables (06-advanced-methods/non_linear_functions.ipynb). | `06-advanced-methods/non_linear_functions.ipynb` | derived |
| [introduction/linear_programming](models/introduction/linear_programming.py) | First linear program with three variables (01-introduction/Linear Programming.ipynb). | `01-introduction/Linear Programming.ipynb` | executed |
| [introduction/vitamin_problem](models/introduction/vitamin_problem.py) | Cheapest multivitamin formula with logical side conditions (01-introduction/vitamin-problem.ipynb). | `01-introduction/vitamin-problem.ipynb` | executed |
| [network_flows/factory_routing_problem](models/network_flows/factory_routing_problem.py) | Shipping from factories to warehouses over capacitated lanes (03.5-network-flows/factory_routing_problem.ipynb). | `03.5-network-flows/factory_routing_problem.ipynb` | executed |
| [packing_and_allocation/bin_packing](models/packing_and_allocation/bin_packing.py) | One-dimensional bin packing (04-packing-and-allocation/bin_packing.ipynb). | `04-packing-and-allocation/bin_packing.ipynb` | executed |
| [packing_and_allocation/knapsack_problem](models/packing_and_allocation/knapsack_problem.py) | 0-1 knapsack problem (04-packing-and-allocation/knapsack_problem.ipynb). | `04-packing-and-allocation/knapsack_problem.ipynb` | executed |
| [routes_and_schedules/traveling_salesman](models/routes_and_schedules/traveling_salesman.py) | Asymmetric travelling salesman problem with MTZ constraints (05-routes-and-schedules/traveling_salesman.ipynb). | `05-routes-and-schedules/traveling_salesman.ipynb` | executed |
| [routes_and_schedules/vehicle_routing](models/routes_and_schedules/vehicle_routing.py) | Multiple travelling salesmen, four sites each (05-routes-and-schedules/traveling_salesman2_vehicle_routing.ipynb). | `05-routes-and-schedules/traveling_salesman2_vehicle_routing.ipynb` | executed |
| [routes_and_schedules/vehicle_routing_flexible](models/routes_and_schedules/vehicle_routing_flexible.py) | Four vehicles visiting three to six sites each (question 5 of traveling_salesman2_vehicle_routing.ipynb). | `05-routes-and-schedules/traveling_salesman2_vehicle_routing.ipynb` | derived |
| [unsorted/big_m_either_or](models/unsorted/big_m_either_or.py) | Either-or constraints with a big M (unsorted/logical_operations.ipynb, section Big M). | `unsorted/logical_operations.ipynb` | derived |
| [unsorted/disjunction](models/unsorted/disjunction.py) | A variable restricted to one of two intervals (unsorted/logical_operations.ipynb, section Disjunctions). | `unsorted/logical_operations.ipynb` | derived |
| [unsorted/logical_operations](models/unsorted/logical_operations.py) | Logical operations and products with binary variables (unsorted/logical_operations.ipynb, first part). | `unsorted/logical_operations.ipynb` | derived |

## Not translated

- `01-introduction/forward.ipynb` and `history.ipynb`: text and a word cloud, no model.
- `05-routes-and-schedules/traveling_salesman2_vehicle_routing.ipynb`, questions 1 to 4 (different start and end
  points, distance limits, priorities, ordering): open questions without data or a solution. Question 5 is translated.

## Remarks on the notebooks

- `non_linear_functions.ipynb` writes the linearised function as `10 x1 - 2 x2 + 8 b2`; the sign of the second term
  should be plus.
- `logical_operations.ipynb` gives `x + y <= 1` for XOR. That is NOT AND: it also accepts `x = y = 0`.
- `vitamins.txt` lists magnesium twice, so the notebook counts its share twice. The optimum does not use magnesium.

## License

MIT, as the original. The copyright notice is kept in [LICENSE](LICENSE).
The models were rewritten for GAMSPy; data and problem statements come from the notebooks.
