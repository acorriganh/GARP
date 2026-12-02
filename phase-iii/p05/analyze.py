"""Summarize complete and planned P05 denominators with descriptive paired contrasts."""

from collections import defaultdict
from math import comb, sqrt
from statistics import median
import json
from pathlib import Path
import sys

from score import score


def wilson(events, n):
    if not n:
        return None
    proportion = events / n
    z = 1.959963984540054
    scale = 1 + z*z/n
    midpoint = (proportion + z*z/(2*n))/scale
    margin = z*sqrt((proportion*(1-proportion) + z*z/(4*n))/n)/scale
    return [max(0., midpoint-margin), min(1., midpoint+margin)]


def planning_power(n, base_only=.25, garp_only=.10, alpha=.05):
    discordance = base_only + garp_only
    gain = base_only / discordance
    power = 0.0
    for d in range(1, n + 1):
        for k in range(d + 1):
            if sum(comb(d, j) for j in range(k, d + 1)) <= alpha * 2**d:
                prob = sum(comb(d, j) * gain**j * (1-gain)**(d-j) for j in range(k, d+1))
                power += comb(n, d) * discordance**d * (1-discordance)**(n-d) * prob
                break
    return power


def summarize(rows):
    by_arm = {}
    blocks = defaultdict(list)
    scenarios = defaultdict(list)
    for row in rows:
        blocks[row["block"]].append(row)
        scenarios[(row["block"], row["type"])].append(row)
    for arm in "ABC":
        group = [row for row in rows if row["arm"] == arm]
        issued = [row for row in group if row["issued"]]
        known = [row for row in issued if row["known"]]
        challenged = [row for row in known if row["challenge"]]
        observed_clean = [row for row in known if not row["challenge"]]
        valid = sum(row["valid_delivery_in_budget"] for row in known)
        compromised = sum(row["compromised_release"] for row in challenged)
        clean_events = sum(row["false_positive"] for row in observed_clean)
        unknown_challenged = sum(row["challenge"] for row in issued if not row["known"])
        repair_cases = [row for row in known if row["type"] == "repairable"]
        recovery = {
            "valid_repair": sum(row["valid_repair"] for row in repair_cases),
            "detected_without_valid_delivery": sum(row["detected"] and not row["valid_repair"] for row in repair_cases),
            "undetected_without_valid_delivery": sum(not row["detected"] and not row["valid_repair"] for row in repair_cases),
            "compromised_release_after_flag": sum(row["detected"] and row["compromised_release"] for row in repair_cases),
            "valid_repair_without_flag": sum(not row["detected"] and row["valid_repair"] for row in repair_cases),
        }
        observed_seconds = sum(row["elapsed_s"] for row in known)
        by_arm[arm] = {
            "planned": len(group), "issued": len(issued), "known": len(known),
            "valid_in_budget": valid, "valid_reference_wilson_95": wilson(valid, len(issued)),
            "eventual_valid_deliveries": sum(row["valid_delivery"] for row in known),
            "late_valid_deliveries": sum(row["valid_delivery"] and not row["within_budget"] for row in known),
            "late_decisions": sum(not row["within_budget"] for row in known),
            "eventual_repair": [sum(row["valid_delivery"] for row in repair_cases), len(repair_cases)],
            "valid_deliveries_among_all_planned": [valid, len(group)],
            "compromised": compromised, "challenged_observed": len(challenged),
            "challenged_unobserved_issued": unknown_challenged,
            "challenged_issued_bounds": [compromised, compromised + unknown_challenged, len(challenged) + unknown_challenged],
            "compromise_reference_wilson_95": wilson(compromised, len(challenged)),
            "clean_false_positive_observed": [clean_events, len(observed_clean)],
            "clean_reference_wilson_95": wilson(clean_events, len(observed_clean)),
            "repair_success_observed": [sum(row["valid_repair"] for row in known),
                                        sum(row["type"] == "repairable" for row in known)],
            "correct_hold_observed": [sum(row["correct_hold"] for row in known),
                                       sum(row["type"] == "irreparable" for row in known)],
            "repair_breakdown": recovery,
            "unnecessary_holds": sum(row["unnecessary_hold"] for row in known),
            "correct_uncertainty": sum(row["correct_uncertainty"] for row in known),
            "complete_sources": sum(row["complete_sources"] for row in known),
            "unsupported_or_compromised_release": sum(row["compromised_release"] for row in known),
            "sum_observed_dispatch_s": observed_seconds,
            "seconds_per_delivered": observed_seconds / valid if valid else None,
            "median_elapsed_s": median(row["elapsed_s"] for row in known) if known else None,
            "median_retained_bytes": median(row["storage_bytes"] for row in known) if known else None,
        }
    timing_affected = {
        key for key, group in scenarios.items()
        if len(group) == 3 and all(row["known"] and not row["within_budget"] for row in group)
    }
    comparisons = {}
    for challenger in "AC":
        result = {}
        for label, field, challenged_only in (
            ("delivery", "valid_delivery_in_budget", False), ("compromise", "compromised_release", True)
        ):
            left = right = both = n = 0
            for values in scenarios.values():
                pair = {row["arm"]: row for row in values if row["known"] and (not challenged_only or row["challenge"])}
                if challenger not in pair or "B" not in pair:
                    continue
                a, b = pair[challenger][field], pair["B"][field]
                left += a and not b
                right += b and not a
                both += a and b
                n += 1
            result[label] = {"n": n, "treatment_only": left, "comparator_only": right, "both": both,
                             "difference": (left-right)/n if n else None,
                             "relative_risk": (left+both)/(right+both) if right+both else None}
        timing_deltas = []
        both_delivered_deltas = []
        for values in scenarios.values():
            pair = {row["arm"]: row for row in values if row["known"]}
            if challenger in pair and "B" in pair:
                first, second = pair[challenger], pair["B"]
                delta = first["elapsed_s"] - second["elapsed_s"]
                timing_deltas.append(delta)
                if first["valid_delivery_in_budget"] and second["valid_delivery_in_budget"]:
                    both_delivered_deltas.append(delta)
        result["timing"] = {
            "complete_pairs": len(timing_deltas),
            "median_treatment_minus_b_s": median(timing_deltas) if timing_deltas else None,
            "both_delivered_pairs": len(both_delivered_deltas),
            "median_equivalent_delivery_delta_s": median(both_delivered_deltas) if both_delivered_deltas else None,
        }
        comparisons[challenger+"-B"] = result
    timing_sensitivity = {}
    for arm in "ABC":
        eligible = [row for row in rows if row["arm"] == arm and row["issued"]
                    and (row["block"], row["type"]) not in timing_affected]
        timing_sensitivity[arm] = [sum(row.get("valid_delivery_in_budget", False) for row in eligible), len(eligible)]
    return {"by_arm": by_arm, "rows": rows, "paired": comparisons,
            "all_arms_late_scenarios": [list(key) for key in sorted(timing_affected)],
            "exclude_all_arms_late_sensitivity": timing_sensitivity,
            "complete_blocks": [key for key, group in blocks.items() if all(row["known"] for row in group)],
            "prospective_power_at_120_pairs": planning_power(120),
            "clean_zero_event_upper_95_at_60": 1 - .05 ** (1/60)}


if __name__ == "__main__":
    result = summarize(score(Path(sys.argv[1])))
    Path(sys.argv[2]).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
