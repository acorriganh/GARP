"""Exact independent-pair planning and illustrative sample/budget sensitivity."""

from math import ceil, comb
import json


def power(n, a_only, c_only, alpha=.05):
    discordance = a_only + c_only
    p = c_only / discordance
    value = 0.0
    for d in range(1, n + 1):
        for c in range(d + 1):
            bound = min(c, d-c)
            null_probability = min(1., 2 * sum(comb(d, j) for j in range(bound+1)) / 2**d)
            if null_probability <= alpha:
                value += (
                    comb(n, d) * discordance**d * (1-discordance)**(n-d)
                    * comb(d, c) * p**c * (1-p)**(d-c)
                )
    return value


def report():
    n_values = (60, 120, 160, 200, 240)
    assumptions = (
        ("moderate_12pp", .10, .22),
        ("larger_16pp", .08, .24),
        ("small_8pp", .12, .20),
    )
    return {
        "test": "two-sided exact conditional McNemar at 0.05, unconditional power under iid matched task assumption",
        "scenarios": [{"name": name, "a_only": a, "c_only": c,
                       "power": {n: round(power(n, a, c), 4) for n in n_values}}
                      for name, a, c in assumptions],
        "zero_event_one_sided_95_upper": {n: round(1 - .05 ** (1/n), 5) for n in (12, 60, 120)},
        "illustrative_enrolment_moderate": ceil(200 * (1 + 3 * .10) / .95),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
