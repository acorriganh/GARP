"""Reconcile independent decisions, frozen-code outputs and platform window control."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import platform
from zipfile import ZipFile

from verify import CORES, ROOT, primes, ratio_injective, ratio_table, require, witness_check


def check_fresh(schedule_path, result_path):
    scheduled = [line.split() for line in schedule_path.read_text().splitlines()]
    results = [line.split() for line in result_path.read_text().splitlines()]
    require(len(scheduled) == len(results) == 871, "fresh schedule length")
    totals = Counter()
    for (name, n, d, positive, count, *required), (id_, state, nodes, *values) in zip(scheduled, results):
        require((name, len(required)) == (id_, int(count)) and int(nodes) > 0, name)
        require(state == ("feasible" if int(positive) else "infeasible"), (name,state))
        if values:
            require(state == "feasible", name)
            witness_check(int(n),int(d),list(map(int,required)),list(map(int,values)))
        else:
            require(state == "infeasible", name)
        totals[state] += 1
        totals["binary_nodes"] += int(nodes)
    return dict(totals)


def frozen_replay(archive, replay):
    outputs = {}
    for run in ("run-001","run-002"):
        directory = ROOT + run + "/"
        match_files = {p.removeprefix(directory) for p in archive.namelist()
                       if p.startswith(directory + "certificates/")}
        require(match_files == {p.relative_to(replay/run).as_posix()
                                for p in (replay/run/"certificates").iterdir()}, run)
        manifest_artifact = directory+"decisions.jsonl"
        require(archive.read(manifest_artifact) == (replay/run/"decisions.jsonl").read_bytes(), run)
        require(archive.read(directory+"verification.json") == (replay/f"{run}-verify.json").read_bytes(), run)
        exact = 0
        for file in sorted(match_files):
            original = archive.read(directory+file)
            regenerated = (replay/run/file).read_bytes()
            require(gzip.decompress(original)==gzip.decompress(regenerated), file)
            exact += original == regenerated
        outputs[run] = {
            "decision_stream_equal": True, "verification_summary_equal": True,
            "proof_streams_equal":len(match_files), "gzip_bytes_equal":exact,
            "replay_resources":json.loads((replay/f"{run}-resources.json").read_text()),
        }
    for file, path in (("findings.json","research/imp-001/findings.json"),
                       ("structure.json",ROOT+"run-001/structure.json")):
        require(archive.read(path) == (replay/file).read_bytes(), path)
        outputs[file] = "byte-identical"
    return outputs


def check_platform_reduction():
    n = 126
    windows = [(25,28),(32,35),(55,58),(62,65),(74,77),(85,88),(93,96),
               (115,118),(121,124),(122,125)]
    table = ratio_table(n)
    required = frozenset(primes(n))
    nodes = 0

    def select(index, selected):
        nonlocal nodes
        nodes += 1
        if index == len(windows):
            return sorted(selected)
        a,b = windows[index]
        if index == skipped or any(x in selected for x in range(a,b+1)):
            return select(index+1,selected)
        for x in range(a,b+1):
            attempt = selected | {x}
            if ratio_injective(attempt, table):
                witness = select(index+1,attempt)
                if witness:
                    return witness
        return None

    skipped = -1
    require(select(0,required) is None, "platform window obstruction did not reproduce")
    full_nodes = nodes
    removal_witnesses = []
    for skipped, (a,b) in enumerate(windows):
        witness = select(0,required)
        require(witness and not any(a <= x <= b for x in witness), ("redundant window",a,b))
        removal_witnesses.append(sorted(set(witness)-required))
    return {"n":n,"windows":[list(w) for w in windows],"full_search_nodes":full_nodes,
            "all_windows_infeasible":True,"single_window_deletion_filler_witnesses":removal_witnesses}


def test_fail_closed(archive):
    from verify import verify_tree
    case = "core-035"
    path = ROOT+"run-001/certificates/"+case+".txt.gz"
    raw = gzip.decompress(archive.read(path))
    variants = [raw.rsplit(b"\n",2)[0] + b"\n", raw+b"2\n",
                b"1\n" + raw.split(b"\n",1)[1]]
    for v in variants:
        try:
            verify_tree(35,3,CORES[35],v)
        except ValueError:
            continue
        raise ValueError("Malformed proof accepted")
    return len(variants)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("native_replay_dir", type=Path)
    parser.add_argument("fresh_schedule", type=Path)
    parser.add_argument("fresh_result", type=Path)
    args = parser.parse_args()
    with ZipFile(args.archive) as archive:
        output = {"archive_sha256":sha256(args.archive.read_bytes()).hexdigest(),
                  "python":platform.python_version(),"host":platform.platform(),
                  "native_replay":frozen_replay(archive,args.native_replay_dir),
                  "independent_binary_solving":check_fresh(args.fresh_schedule,args.fresh_result),
                  "mutated_proofs_rejected":test_fail_closed(archive),
                  "unarchived_126_window_probe":check_platform_reduction()}
    print(json.dumps(output,indent=2))


if __name__ == "__main__":
    main()
