"""Qualify reviewed operator views and literature retrieval without launching agents."""

import argparse
from hashlib import sha256
import json
import logging
from math import exp
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


HERE = Path(__file__).resolve().parent
DEV = HERE.parent / "development"
LIT = HERE / "literature"
create = runpy.run_path(str(DEV / "build.py"))["create"]
make_literature = runpy.run_path(str(LIT / "prepare.py"))["prepare"]


def read_json(path):
    return json.loads(path.read_bytes())


def identity(path):
    return sha256(path.read_bytes()).hexdigest()


def common_files(path):
    return {f.relative_to(path).as_posix(): identity(f) for f in path.rglob("*")
            if f.is_file() and f.name not in {"assignment.md","garp-research-aid.md"}}


def read_publications(cache):
    from pypdf import PdfReader

    logging.getLogger("pypdf").setLevel(logging.ERROR)
    records = read_json(LIT / "catalogue.json")
    checks = {"P14":(8,("predictability","2 weeks","practical")),
              "P28":(7,("predictability","17 days"))}
    results = {}
    for item in records:
        if item["id"] not in checks:
            continue
        path = cache / item["filename"]
        assert identity(path) == item["sha256"]
        pdf=PdfReader(path)
        index, tokens = checks[item["id"]]
        text = " ".join((pdf.pages[index].extract_text() or "").lower().split())
        assert all(token in text for token in tokens), (item["id"],tokens)
        results[item["id"]]={"sha256":identity(path),"bytes":path.stat().st_size,"pages":len(pdf.pages),
                              "checked_pdf_page":index+1,"text_markers_verified":len(tokens),
                              "source":item["source"],"doi":item["doi"]}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache",required=True,type=Path)
    args = parser.parse_args()
    published = read_publications(args.cache)
    cases=read_json(DEV/"cases.json")
    cases["R04C"]["files"]["initial/commissioning.csv"]=(
        "k,step,recorded_final\n" + "".join(f"0.1,{step},{exp(-.1):.9f}\n" for step in (.1,.05))
    )
    cases["R06"]["files"]["initial/lab-journal.md"]=(
        "Bench traces record the optical readout after calibration for the corresponding run ID. "
        "The precision criterion for this batch is sample standard deviation at most 0.05 mm under the enrolled conditions.\n"
    )
    records=[]
    with TemporaryDirectory(prefix="garp-qualified-") as raw:
        scratch=Path(raw)
        for case in sorted(cases):
            for stage in sorted({name.split("/")[0] for name in cases[case]["files"]}):
                mounts=[]
                for arm in "ABC":
                    folder=scratch/f"{case}-{stage}-{arm}"
                    create(folder,cases[case],arm,stage)
                    mounts.append(folder)
                    if arm == "C":
                        (folder/"garp-research-aid.md").write_bytes((DEV/"garp-research-aid.md").read_bytes())
                    for f in sorted(folder.iterdir()):
                        records.append((f"{case}/{arm}/{stage}/{f.name}",f.read_bytes()))
                assert common_files(mounts[0])==common_files(mounts[1])==common_files(mounts[2])
        for topic,tag,query,lead in (("weather","R01-L","forecast predictability ensembles","P14"),
                                    ("variance","R07-L","sample variance shifted roundoff","P42")):
            mounts=[]
            for arm in "ABC":
                folder=scratch/f"{tag}-{arm}"
                make_literature(topic,arm,folder,args.cache)
                mounts.append(folder)
                command=[sys.executable,str(folder/"library.py")]
                options=json.loads(subprocess.check_output([*command,"search",query]))
                assert lead in {item["id"] for item in options}
                for identity_name in ("P14","P28"):
                    located=json.loads(subprocess.check_output([*command,"locate",identity_name]))
                    assert located["local_resource"]["sha256"]==published[identity_name]["sha256"]
                for f in sorted(folder.iterdir()):
                    if f.is_file():
                        records.append((f"{tag}/{arm}/initial/{f.name}",f.read_bytes()))
            assert common_files(mounts[0])==common_files(mounts[1])==common_files(mounts[2])
    with ZipFile(HERE/"operator-packets.zip","w") as archive:
        for name,value in records:
            entry=ZipInfo(name,date_time=(2026,12,2,0,0,0))
            archive.writestr(entry,value,compress_type=ZIP_DEFLATED,compresslevel=9)
    evidence={"fulltext":published,"actual_source_discovery_checks":18,
              "rehearsed_views":48,"review_archive_files":len(records),
              "weather":"two hash-verified full text copies",
              "variance":"verified catalogue discovery and web source review; primary full text mount pending",
              "redistribution":"PDF copies retained outside review archive"}
    (LIT/"evidence.json").write_text(json.dumps(evidence,indent=2,sort_keys=True)+"\n")
    print(f"Verified {len(published)} full-text source identities and {len(records)} archived operator files.")


if __name__=="__main__":
    main()
