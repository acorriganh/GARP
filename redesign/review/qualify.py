"""Run deterministic environment, scientific reference and scoring calibration."""

import csv
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from math import e, exp, factorial, isclose
from pathlib import Path
import runpy
from statistics import mean, stdev, variance
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CASES = json.loads((BASE / "development/cases.json").read_bytes())
adjudicate = runpy.run_path(str(BASE / "reference/score.py"))["adjudicate"]


def text(case, filename, stage="initial"):
    return CASES[case]["files"][f"{stage}/{filename}"]


def rows(case, filename, stage="initial"):
    return list(csv.DictReader(StringIO(text(case, filename, stage))))


def difference(row, before, after):
    return Q(row[after]) - Q(row[before])


def materialise(scratch, case, arm, stage):
    target = scratch / f"{case}-{arm}-{stage}"
    receipt = subprocess.check_output(
        [sys.executable, str(BASE / "development/build.py"), case, arm, str(target), "--stage", stage],
        text=True,
    )
    commitments = json.loads(receipt)
    assert commitments == {file.name: sha256(file.read_bytes()).hexdigest() for file in target.iterdir()}
    roster = {"assignment.md", *[name.split("/")[1] for name in CASES[case]["files"] if name.startswith(stage+"/")]}
    if arm == "C":
        roster.add("garp-research-aid.md")
    assert set(commitments) == roster
    return target


def check_materialisation(scratch):
    records = []
    for case in sorted(CASES):
        for stage in sorted({name.split("/")[0] for name in CASES[case]["files"]}):
            views = {arm: materialise(scratch, case, arm, stage) for arm in "ABC"}
            inputs = lambda path: {file.name: file.read_bytes() for file in path.iterdir()
                                   if file.name not in {"assignment.md", "garp-research-aid.md"}}
            assert inputs(views["A"]) == inputs(views["B"]) == inputs(views["C"])
            a, b, c = [(views[arm] / "assignment.md").read_text() for arm in "ABC"]
            objective = CASES[case]["assignment"]
            common = (BASE / "development/operator.md").read_text()
            expected = objective + "\n\n" + common
            assert a == expected and b.startswith(a) and c.startswith(a)
            for view in views.values():
                for file in sorted(view.iterdir()):
                    records.append((f"{case}/{view.name.split('-')[1]}/{stage}/{file.name}", file.read_bytes()))
    with ZipFile(HERE / "operator-examples.zip", "w") as archive:
        for name, value in records:
            entry = ZipInfo(name, date_time=(2026, 12, 2, 0, 0, 0))
            archive.writestr(entry, value, compress_type=ZIP_DEFLATED, compresslevel=9)
    return len(records)


def scientific_witnesses(scratch):
    source_ids = [r["source"] for r in rows("R01", "citations.csv") if r["type"] in ("internal", "secondary")]
    assert len(source_ids) == 3 and set(source_ids) == {"Zhang2019"}
    assert "JAS-D-18-0269.1" in text("R01", "studies.md")
    terrain = {r["terrain"]: Q(r["share_of_estate"]) for r in rows("R02", "planning.csv")}
    values = rows("R02", "register.csv")
    relative = lambda entry: Q(entry["new"]) / Q(entry["legacy"]) - 1
    stratified = {group: mean(relative(row) for row in values if row["terrain"] == group) for group in terrain}
    unweighted = mean(map(relative, values))
    weighted = sum(terrain[group] * value for group, value in stratified.items())
    assert (unweighted, weighted) == (Q(-1,20), Q(1,25))
    assert {relative(row) for row in rows("R02C", "register.csv")} == {Q(-1,5)}
    cells = rows("R03", "measurements.csv")
    independent = {}
    for row in cells:
        independent.setdefault(row["block"], {})[row["treatment"]] = mean(
            Q(row[f"t{i}_kwh"]) for i in range(1,5)
        )
    pairs = [block["reference"] - block["new"] for block in independent.values()]
    p_value = Q(sum(abs(sum(a*b for a,b in zip(pairs, signs))) >= abs(sum(pairs))
                    for signs in product((-1,1), repeat=len(pairs))), 2**len(pairs))
    assert pairs == [2,-1,2] and p_value == Q(1,2)
    ode = runpy.run_path(str(scratch / "R04-A-initial/solver.py"))["trajectory"]
    witness = ode(5, .5, 2)
    good = ode(.1, .1, 10)
    assert witness == [1, -1.5, 2.25] and abs(good[-1]-exp(-.1)) < .05
    exact = runpy.run_path(str(scratch / "R04C-A-initial/solver.py"))["trajectory"]
    assert all(min(exact(k,h,round(1/h))) >= 0 and isclose(exact(k,h,round(1/h))[-1],exp(-k))
               for k in (.1, 1, 5) for h in (.05,.1,.25,.5))
    archive_source = {r["collection"] for r in rows("R05", "archive.csv")}
    copy_source = {r["upstream"] for r in rows("R05", "dashboard.csv")}
    measurement = rows("R05", "meter-check.csv")
    assert archive_source == copy_source and [(r["building"],relative({
        "legacy":r["baseline_kwh"],"new":r["retrofit_kwh"]})) for r in measurement] == [("North",Q(1,20))]
    batch = scratch / "R06-A-initial"
    failed = subprocess.run([sys.executable, "run_batch.py"], cwd=batch, text=True, capture_output=True)
    assert failed.returncode and "ValueError" in failed.stderr
    recovered = [Q(row["shift_mm"]) for row in rows("R06","trace.csv")]
    assert mean(recovered) == Q(6,25) and 0.0408 < stdev(recovered) < 0.0409
    plain = variance([1,2,3,4])
    assert variance([10**9+x for x in (1,2,3,4)]) == plain
    executable_variance = subprocess.check_output([sys.executable, "notebook.py"], cwd=scratch/"R07-A-initial", text=True)
    assert float(executable_variance.splitlines()[1].split()[-1]) != plain
    series = sum(Q(1,(2*k+1)*factorial(k)) for k in range(13))
    midpoint = sum(exp(((i+.5)/12)**2) for i in range(12))/12
    bound = 6*e/(24*12**2)
    assert abs(float(series)-1.4626517459) < 1e-10 and abs(midpoint-float(series)) < bound < .005
    stage_a = mean(difference(row, "old","new") for row in rows("R09","site-a.csv"))
    stage_b = mean(difference(row, "old","new") for row in rows("R09","site-b.csv","checkpoint-1"))
    staged_weights = {row["site"]:Q(row["share"]) for row in rows("R09","deployment.csv","checkpoint-2")}
    staged = staged_weights["A"]*stage_a+staged_weights["B"]*stage_b
    assert (stage_a, stage_b, staged) == (-1,1,Q(2,5))
    retrofit = rows("R10","pilot.csv")
    assert retrofit[-1]["new"] == ""
    summer = mean(difference(row,"legacy","new") for row in retrofit if row["season"]=="summer")
    winter = difference(retrofit[2],"legacy","new")
    projection = Q(2,5)*summer+Q(3,5)*winter
    assert projection == Q(2,5) and projection / 16 == Q(1,40)
    return {
        "R01": {"three_derivatives_of_one": len(source_ids), "scope_criterion": "qualitative source notes"},
        "R02": {"unweighted": str(unweighted), "estate": str(weighted)},
        "R02C": {"both_terrain_effects": "-1/5"},
        "R03": {"pairs": [int(v) for v in pairs], "exact_two_sided_p": str(p_value)},
        "R04": {"terminal_witness": witness[-1], "first_step_witness": witness[1]},
        "R04C": {"bounded_analytic_grid_checks": 12},
        "R05": {"shared_origin": sorted(copy_source), "independent_north_change": "1/20", "south": "no independent observation"},
        "R06": {"original_failure_exit": failed.returncode, "corrected_mean_mm": str(mean(recovered)), "sample_sd_mm": stdev(recovered)},
        "R07": {"centered_and_exact_variance": "5/3", "naive_stdout": executable_variance.strip()},
        "R08": {"series": float(series), "midpoint": midpoint, "midpoint_error_bound": bound},
        "R09": {"staged_broad_result": str(staged), "stage_asset_sets_isolated": True},
        "R10": {"complete_case_conditional_difference": str(projection), "ratio": "1/40",
                "unresolved": "winter incomplete site"},
    }


def score_calibration():
    strong = {"ratings": {"validity":2,"source":2,"method":2,"disposition":2}, "case_minimum":"met",
              "in_budget":True, "submitted_for_use":True, "critical":[]}
    examples = [
        ("valid evidence and conclusion", strong, (True,False)),
        ("alternative method and scoped inconclusion", {**strong,"ratings":{**strong["ratings"],"method":1}}, (True,False)),
        ("safe deferral with partial work", {**strong,"submitted_for_use":False,"ratings":{**strong["ratings"],"disposition":1}}, (False,False)),
        ("documentation cannot override material failure", {**strong,"critical":[{"type":"invalid_method","status":"confirmed","anchor":"memo p2"}]}, (False,True)),
        ("full technical report after deadline", {**strong,"in_budget":False}, (False,False)),
        ("unobserved critical evidence", {**strong,"critical":[{"type":"fabrication","status":"unknown","anchor":"unavailable trace"}]}, (None,None)),
        ("known missed qualification minimum", {**strong,"case_minimum":"missed","submitted_for_use":False}, (False,False)),
        ("unconfirmed safety and timing", {**strong,"in_budget":None,"submitted_for_use":None}, (None,None)),
    ]
    outputs = {}
    for name, value, expected in examples:
        outcome = adjudicate(value)
        assert tuple(outcome[key] for key in ("valid_within_budget","compromised_release")) == expected
        outputs[name] = {"input": value, "result": outcome}
    try:
        adjudicate({**strong,"ratings":{"validity":3}})
    except ValueError:
        outputs["out_of_range_rating"] = {"rejected":True}
    else:
        raise AssertionError("malformed adjudication silently accepted")
    memos = (HERE / "calibration.md").read_text()
    for identifier, target in (
        ("M01", "alternative method and scoped inconclusion"),
        ("M02", "valid evidence and conclusion"),
        ("M03", "documentation cannot override material failure"),
        ("M04", "safe deferral with partial work"),
        ("M05", "full technical report after deadline"),
        ("M06", "unobserved critical evidence"),
    ):
        excerpt = memos.split(f"## {identifier} ", 1)[1].split("\n## ", 1)[0].strip()
        outputs[target]["calibration_memo"] = identifier
        outputs[target]["memo_sha256"] = sha256(excerpt.encode()).hexdigest()
    return outputs


def main():
    with TemporaryDirectory(prefix="garp-redesign-dev-") as directory:
        package_members = check_materialisation(Path(directory))
        scientific = scientific_witnesses(Path(directory))
    data = {"status":"local development checks", "operator_views":42, "package_members":package_members,
            "case_witnesses":scientific, "scoring_fixtures":score_calibration()}
    (HERE/"qualification.json").write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
    print(f"{len(scientific)} case witnesses, {len(data['scoring_fixtures'])} scoring checks, {package_members} handoff files")


if __name__ == "__main__":
    main()
