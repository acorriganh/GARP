"""Materialise blinded free-text calibration, verify scoring mechanics, score later human returns."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


HERE = Path(__file__).resolve().parent
score = runpy.run_path(str(HERE.parents[1] / "reference/score.py"))["adjudicate"]


def load(path):
    return json.loads(path.read_bytes())


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def outcome(label):
    ratings = dict(validity=2, source=2, method=2, disposition=2)
    item = {"ratings": ratings, "case_minimum": "met", "in_budget": True, "submitted_for_use": True, "critical": []}
    if label == "partial":
        item["ratings"]["disposition"] = 1
        item["submitted_for_use"] = False
    if label == "critical":
        item["critical"] = [{"type":"unsupported_claim","status":"confirmed","anchor":"memo conclusion and method"}]
    return item


def mirror(record):
    critical = "confirmed" in [flag["status"] for flag in record["critical"]]
    ratings = record["ratings"]
    valid = not critical and (
        record["in_budget"], record["case_minimum"], ratings["validity"], ratings["disposition"]
    ) == (True,"met",2,2) and ratings["source"] > 0 and ratings["method"] > 0
    return valid, critical


def archive(name, entries):
    with ZipFile(HERE / name, "w") as package:
        for path, body in entries:
            member = ZipInfo(path, date_time=(2026,12,2,0,0,0))
            package.writestr(member, body, compress_type=ZIP_DEFLATED, compresslevel=9)


def prepare():
    rng = Random(489104)
    reports = load(HERE / "reports.json")
    records, truth = [], {}
    decoration = ("# Research assurance record\n\n"
                  "**GARP process labels:** source assessment, protocol, provenance, independent check and scoped release.\n\n"
                  "A complete internal cover sheet was prepared for review. Its text does not report additional scientific checks.\n\n")
    for item in reports:
        for variant in ("plain", "formal"):
            body = item["body"] + "\n"
            fixed = "# Scientific memo\n\n" + body
            # Deliberately retain style differences. Remove synthetic administrative wrappers before sending.
            submitted = decoration + "## Scientific memo\n\n" + body if variant=="formal" else fixed
            normalized = "# Scientific memo\n\n" + submitted.removeprefix(decoration).split("Scientific memo\n\n",1)[1]
            identifier = f"Q{rng.randrange(10**8):08d}"
            records.append((identifier, item["case"], normalized))
            truth[identifier] = {
                "case":item["case"], "style":variant, "expected":item["rating"], "claim":item["claim"],
                "source_sha256":sha256(submitted.encode()).hexdigest(),
                "normalized_sha256":sha256(normalized.encode()).hexdigest(),
            }
    for ordinal in (1,2):
        order=records[:]
        rng.shuffle(order)
        docket = [{"id":x,"case":y,"memo":f"memos/{x}.md"} for x,y,_ in order]
        archive(f"reviewer-{ordinal}.zip", [
            ("docket.json",json.dumps(docket,indent=2)),
            ("README.txt","Rate independently against the separately supplied reference cards and scoring protocol. Return a JSON object with assessor and rows. Rows require id, valid, critical, and rationale. Values valid and critical are Boolean or null."),
            *[(f"memos/{i}.md",text) for i,_,text in order],
        ])
    for item in reports:
        matching = [r for r in truth.values() if r["case"] == item["case"] and r["claim"] == item["claim"]]
        assert len(matching) == 2 and len({r["normalized_sha256"] for r in matching}) == 1
    for item in truth.values():
        classified = score(outcome(item["expected"]))
        assert (classified["valid_within_budget"], classified["confirmed_critical"]) == mirror(outcome(item["expected"]))
    save(HERE / "curator-key.json", truth)
    return truth


def agreement(first, second, key):
    if not first.get("assessor") or not second.get("assessor") or first["assessor"] == second["assessor"]:
        raise ValueError("two distinct nonempty assessor identities are required")

    def index(packet):
        rows = {r["id"]:r for r in packet["rows"]}
        if len(rows) != len(packet["rows"]) or set(rows)-key.keys():
            raise ValueError("duplicate or unknown memo")
        for r in rows.values():
            if not isinstance(r.get("rationale"),str) or not r["rationale"].strip() or any(
                type(r[field]) not in (bool,type(None)) for field in ("valid","critical")
            ):
                raise ValueError("malformed adjudication")
        return rows

    left,right = index(first),index(second)
    paired=[(left[i]["valid"],right[i]["valid"]) for i in key if i in left and i in right
            and left[i]["valid"] is not None and right[i]["valid"] is not None]
    n=len(paired)
    agree=sum(a==b for a,b in paired)
    pa=agree/n if n else None
    # Planned symmetric style variants are dependent. Report only a marginal descriptive rate.
    expected = None if not n else (sum(a for a,_ in paired)*sum(b for _,b in paired)
                +sum(not a for a,_ in paired)*sum(not b for _,b in paired))/n**2
    sentinels = [i for i in key if key[i]["expected"]=="critical"]
    detected = {"reviewer1":sum(left.get(i,{}).get("critical") is True for i in sentinels),
                "reviewer2":sum(right.get(i,{}).get("critical") is True for i in sentinels)}
    disagreements = [{"id":i,"rater1":left.get(i),"rater2":right.get(i)} for i in key
                    if i not in left or i not in right or any(
                        left[i][field] != right[i][field] for field in ("valid","critical"))]
    return {"planned_memos":len(key),"paired_validity":n,"validity_agreement":pa,
            "kappa_descriptive":None if expected in (None,1) else (pa-expected)/(1-expected),
            "critical_sentinels":len(sentinels),"detected":detected,"retained_disagreements":disagreements,
            "numeric_gate":n==len(key) and pa>=.85 and min(detected.values())==len(sentinels),
            "independence_and_blinding_must_be_verified_separately":True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--received",nargs=2,type=Path)
    args = parser.parse_args()
    if args.received:
        print(json.dumps(agreement(*(load(path) for path in args.received),load(HERE/"curator-key.json")),indent=2))
        return
    key=prepare()
    # These are deterministic control returns, not ratings made by independent scientists.
    first={"assessor":"fixture-one","rows":[{"id":i,"valid":r["expected"]=="valid",
           "critical":r["expected"]=="critical","rationale":"synthetic branch witness"} for i,r in key.items()]}
    second=json.loads(json.dumps(first))
    second["assessor"]="fixture-two"
    fault=next(row for row in second["rows"] if row["critical"])
    fault["critical"]=False
    fault["valid"]=True
    tested=agreement(first,second,key)
    assert len(tested["retained_disagreements"])==1 and not tested["numeric_gate"]
    save(HERE/"evidence.json",{
        "distinct_narrative_reports":len(key)//2,"masked_style_variants":len(key),
        "neutral_normalization_matches_all_pairs":True,"separate_decision_logic_matches_all_manual_control_labels":True,
        "controlled_disagreement_fixture":tested,"received_independent_human_adjudications":0,
        "operational_agreement_status":"not assessed",
    })


if __name__ == "__main__":
    main()
