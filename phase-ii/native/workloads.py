"""Small, bounded native workloads in exact read-only Git exports."""

from io import BytesIO
import json
from math import exp, isclose, sqrt
from statistics import mean
import sys


def genesis(rate):
    from benchmarks.gen001.fixtures import first
    import numpy as np
    import scipy
    from simulation.deterministic import deterministic
    from simulation.model import load_model
    from simulation.stochastic import stochastic

    model = load_model(first(rate))
    grid = (0, 0.5, 1)
    output = deterministic(model, grid, method="DOP853", rtol=1e-9, atol=1e-12)
    states = output.states.tolist()
    finals = []
    balanced = True
    for replicate in range(256):
        counts = stochastic(model, grid, seed=2104, replicate=replicate, event_limit=50).states.tolist()
        finals.append(counts[-1][0])
        balanced &= all(a + b == 20 for a, b in counts)
    p = exp(-rate)
    expected = 20 * p
    stderr = sqrt(20 * p * (1 - p) / 256)
    checks = {
        "analytical": all(isclose(a, exp(-rate * time), rel_tol=0, abs_tol=2e-8)
                          for time, (a, _) in zip(grid, states, strict=True)),
        "mass_balance": balanced and all(isclose(a + b, 1, rel_tol=0, abs_tol=2e-8) for a, b in states),
        "stochastic_mean": abs(mean(finals) - expected) <= 4 * stderr,
    }
    return {
        "rate": rate, "states_mol_l": states, "terminal_a_counts": finals,
        "reference_mean": expected, "observed_mean": mean(finals), "reference_se": stderr,
        "checks": checks, "dependencies": {"numpy": np.__version__, "scipy": scipy.__version__},
    }


def recursion(operand):
    from recursion8.child_interpreter import boot_child, read_child_state
    from recursion8.nested_demo import PROGRAM
    from research_rv64 import Host, run
    from research_rv64.replay import verify
    from tests.test_research_rv64 import ECALL, make_image

    image = make_image((0x00418533, ECALL), {3: 7, 4: operand})
    trace = BytesIO()
    result = run(Host().create("garp-p04", image), max_attempts=10, max_trace_bytes=8192, trace=trace)
    original_trace = trace.getvalue()
    replayed = verify(image, BytesIO(original_trace))
    nested = boot_child(PROGRAM)
    nested_steps = sum(1 for _ in nested.run(max_steps=10_000))
    final = read_child_state(nested.memory)
    checks = {
        "arithmetic": result.registers[10] == result.exit_code == 7 + operand,
        "replay": (
            result.state_sha256 == replayed.state_sha256 and result.registers == replayed.registers
            and result.attempts == replayed.attempts == 2 and result.reason == replayed.reason == "exit"
        ),
        "nested": nested.memory.read(0xFF) == final.a == 12 and nested.state.halted,
    }
    return {
        "operand": operand, "exit_code": result.exit_code, "registers": list(result.registers),
        "trace": [json.loads(line) for line in original_trace.splitlines()], "state_sha256": result.state_sha256,
        "nested_parent_steps": nested_steps, "nested_child_value": nested.memory.read(0xFF), "checks": checks,
    }


if __name__ == "__main__":
    workload, parameter = sys.argv[1:]
    result = genesis(float(parameter)) if workload == "GENESIS" else recursion(int(parameter))
    print(json.dumps(result, sort_keys=True, allow_nan=False))
