"""Check the frozen BIO-004 source files, accession joins and row locators."""
from collections import Counter, defaultdict
from datetime import datetime
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import resource
import sys
from zipfile import ZipFile

from openpyxl import load_workbook


run = Path(sys.argv[1])
inputs = run / "inputs"


def read_tsv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def read_json(path):
    return json.loads(path.read_text())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fasta_record(lines, identifier):
    blocks = []
    reading = False
    for line in lines:
        if line.startswith(b">"):
            if reading:
                break
            reading = line.split()[0][1:] == identifier.encode()
        elif reading:
            blocks.append(line.strip().upper())
    assert blocks, identifier
    return b"".join(blocks)


def key(value):
    return str(value).strip().casefold()


manifest = read_json(run / "input-manifest.json")["inputs"]
assert len(manifest) == len({row["path"] for row in manifest})
for row in manifest:
    path = run / row["path"]
    assert path.stat().st_size == row["size"] and digest(path) == row["sha256"]
source_verification = read_json(run / "source-verification.json")
assert source_verification["input_files_verified"] == len(manifest)
for category in ("historical_outcome_sources", "catalogue_sources"):
    for row in source_verification[category]:
        path = run / row["path"]
        assert path.stat().st_size == row["bytes"] and digest(path) == row["sha256"]
freeze = (run / "pre-outcome.sha256").read_text().splitlines()
for line in freeze:
    expected, relative = line.split(maxsplit=1)
    assert digest(run / relative) == expected
correction = (run / "implementation-correction.sha256").read_text().split()
assert digest(run.parents[2] / correction[1]) == correction[0]

historical_html = (inputs / "accession1135.html").read_text()
release_blob = re.search(r'data-url="/json/1135_accessions_table.json[^"]*">(.*?)</script>', historical_html)[1]
release = json.loads(json.loads(release_blob)["body"])
hist_by_name = defaultdict(list)
for row in release:
    hist_by_name[key(row["Accession_Name"])].append(row)
assemblies = read_json(inputs / "assembly-report.json")["reports"]
by_ecotype = {key(row["organism"]["infraspecific_names"]["ecotype"]): row for row in assemblies}
study_runs = read_tsv(inputs / "ena.tsv")
by_alias = defaultdict(list)
for row in study_runs:
    assert row["study_accession"] == "PRJEB62038"
    by_alias[key(row["sample_alias"])].append(row)
reference_file_index = (inputs / "ref-calls-index.html").read_text()
workbook = load_workbook(inputs / "lian-tables.xlsx", read_only=True, data_only=True)
sequencing = list(workbook["Supplementary Table 1"].values)
quality = {key(row[0]): (number, row) for number, row in enumerate(workbook["Supplementary Table 4"].values, 1)
           if number >= 4 and row[0]}
igolkina_book = load_workbook(inputs / "igolkina-table.xlsx", read_only=True, data_only=True)
igolkina_rows = {key(row[2]): (number, row) for number, row in enumerate(igolkina_book["Current Selection"].values, 1)
                if number >= 3 and isinstance(row[0], (float, int)) and row[2]}
frozen_rows = read_tsv(run / "cohort.tsv")
decisions = Counter()
eligible = []
excluded = defaultdict(list)
for frozen in frozen_rows:
    number = int(frozen["row"])
    accession, stock, country, latitude, longitude, technology = sequencing[number - 1][:6]
    assert [accession, str(stock), country, str(latitude), str(longitude), technology] == [
        frozen[column] for column in ("accession", "lian_stock", "lian_country", "lian_lat", "lian_lon", "technology")]
    name = key(accession)
    matches = hist_by_name[name]
    assembly = by_ecotype.get(name)
    scores = quality.get(name)
    long_reads = [row for row in by_alias[name] if row["instrument_platform"] in {"PACBIO_SMRT", "OXFORD_NANOPORE"}]
    assert frozen["long_read_runs"] == ";".join(row["run_accession"] for row in long_reads)
    if assembly:
        assert frozen["genome"] == assembly["accession"]
        assert frozen["genome_biosample"] == assembly["assembly_info"]["biosample"]["accession"]
    if scores:
        assert float(frozen["chr_qv"]) == scores[1][5] and float(frozen["busco"]) == scores[1][7]
    observed_igolkina = igolkina_rows.get(name)
    assert frozen["igolkina_id"] == (str(int(observed_igolkina[1][0])) if observed_igolkina else "")
    if len(matches) != 1:
        assert frozen["decision"] == "missing_or_ambiguous_historical_exact_name"
        outcome = "no_exact_name" if not matches else "ambiguous_exact_name"
    else:
        hist = matches[0]
        sid = str(hist["Accession_ID"])
        assert (frozen["historical_id"], frozen["historical_stock"]) == (sid, hist["CS_Number"])
        try:
            lat_difference = abs(float(latitude) - float(hist["Latitude"]))
            lon_difference = abs(float(longitude) - float(hist["Longitude"]))
        except (TypeError, ValueError):
            lat_difference = lon_difference = None
        if lat_difference is None or max(lat_difference, lon_difference) > 0.1:
            assert frozen["decision"] == "geography_disagrees_or_missing"
            outcome = "missing_geography" if lat_difference is None else "geography_outside_threshold"
        elif not assembly:
            assert frozen["decision"] == "missing_exact_name_in_ncbi_assembly"
            outcome = "no_exact_assembly_ecotype"
        elif "hifi" not in technology.casefold() or not long_reads:
            assert frozen["decision"] == "not_ena_confirmed_hifi"
            outcome = "workbook_non_hifi" if "hifi" not in technology.casefold() else "long_read_alias_not_found"
        else:
            assert assembly["assembly_info"]["assembly_level"] == "Chromosome"
            assert assembly["assembly_info"]["bioproject_accession"] == "PRJNA1033522"
            assert scores and scores[1][5] >= 40 and scores[1][7] >= 0.98
            assert name != "col-0"
            assert f'{sid}_snp_short_indel_with_quality_reference.vcf.gz' in reference_file_index
            assert frozen["decision"] == "eligible"
            outcome = "eligible"
            eligible.append((scores[1][5], int(sid), frozen, scores[0], long_reads))
    decisions[outcome] += 1
    if outcome != "eligible":
        excluded[outcome].append(accession)
assert len(release) == 1135 and len(assemblies) == 69 and len(frozen_rows) == 72
assert set(int(row["row"]) for row in frozen_rows) == set(range(4, 76))

alignment = (read_json(run / "alignment-receipt.json")["commands"] +
             read_json(run / "alignment-reserve-receipt.json")["commands"])
alignment = {row["label"]: row for row in alignment}
selected = []
assembly_bases = {}
for rank, (_, sid, row, quality_row, long_reads) in enumerate(sorted(eligible, key=lambda a: (-a[0], a[1])), 1):
    assert rank == int(row["quality_rank"])
    if rank > 10:
        continue
    seq_report = inputs / f"{sid}-seq.json"
    if seq_report.exists():
        records = read_json(seq_report)["reports"]
        chromosome, = [r for r in records if r["chr_name"] == "1" and r["role"] == "assembled-molecule"]
        assert chromosome["assembly_accession"] == row["genome"]
        chromosome_id, length = chromosome["genbank_accession"], int(chromosome["length"])
    else:
        records = (inputs / f"{sid}-ftp-report.txt").read_text()
        assert row["genome"] in records and row["accession"] in records
        chromosome, = [line.split("\t") for line in records.splitlines() if line.startswith("1\tassembled-molecule")]
        chromosome_id, length = chromosome[4], int(chromosome[8])
    for direction in ("fwd", "rev"):
        command = alignment[f"{sid}-{direction}"]
        assert (command["chr1"], command["chr1_length"]) == (chromosome_id, length)
        assert command["command"][1:9] == ["-t", "2", "-x", "asm5", "-c", "--cs=short", "-N", "8"]
        mapper_log = (run / f"{sid}-{direction}.stderr").read_text()
        assert "Version: 2.30" in mapper_log and "Peak RSS:" in mapper_log
    assembly = by_ecotype[key(row["accession"])]["assembly_info"]
    compressed_full = inputs / f"{sid}.fa.gz"
    if compressed_full.exists():
        with gzip.open(compressed_full, "rb") as file:
            primary = fasta_record(file, chromosome_id)
    else:
        with ZipFile(inputs / f"{sid}.zip") as archive:
            genome, = [name for name in archive.namelist() if name.endswith("_genomic.fna")]
            assert row["genome"] in genome
            with archive.open(genome) as file:
                primary = fasta_record(file, chromosome_id)
    with gzip.open(run / f"{sid}-chr1.fa.gz", "rb") as file:
        derivative = fasta_record(file, chromosome_id)
    assert primary == derivative and len(primary) == length
    assembly_bases[str(sid)] = primary
    selected.append({
        "quality_rank": rank, "assembly_metadata": row, "quality_sheet_row": quality_row,
        "chr1_accession": chromosome_id, "chr1_length": length,
        "ena_read_samples": [r["sample_accession"] for r in long_reads],
        "ena_read_platforms": [r["instrument_platform"] for r in long_reads],
        "ncbi_assembly_warnings": assembly.get("atypical", {}).get("warnings", []),
    })
cohort_json = read_json(run / "cohort.json")
assert [str(row["historical_id"]) for row in cohort_json["selected"] + cohort_json["reserve"]] == [
    row["assembly_metadata"]["historical_id"] for row in selected]
qar = igolkina_rows["qar-8a"]
assert (int(qar[1][0]), qar[1][1]) == (9764, "CS76581")

with (inputs / "reference-chr1.fa").open("rb") as file:
    reference = fasta_record(file, "ENA|CP002684|CP002684.1")
with gzip.open(inputs / "reference-genome.fa.gz", "rb") as file:
    assert fasta_record(file, "1") == reference
assert len(reference) == 30_427_671
with gzip.open(inputs / "tair10.gff3.gz", "rt") as file:
    header = [next(file) for _ in range(14)]
assert any("GCA_000001735.1" in line for line in header)
assert any("Alias=Chr1,CP002684.1,NC_003070.9" in line for line in header)

batches = read_tsv(run / "query-plan.tsv")
vcf_lines = {}
exact_sites = {}
off_position = Counter()
server_dates = []
all_sites = set()
for batch in batches:
    filename = batch["name"]
    sid = batch["accession"]
    sites = {int(value) for value in batch["sites"].split(",")}
    urls = [f"Chr1:{site}..{site}" for site in sorted(sites)]
    assert batch["url"] == f"https://tools.1001genomes.org/api/v1/vcfsubset/strains/{sid}/regions/{','.join(urls)}/type/fullgenome/format/vcf"
    vcf_lines[filename] = (run / "historical" / filename).read_text().splitlines()
    attempt, = (run / "acquisition" / "historical").glob(f"{filename}.*")
    assert (attempt / "stdout").read_text().splitlines() == [batch["url"], "exit=0"]
    assert not (attempt / "stderr").read_text().strip()
    headers = (attempt / "headers").read_text().splitlines()
    assert "200 OK" in headers[0]
    server_dates.append(datetime.strptime(next(line[6:] for line in headers if line.startswith("Date: ")),
                                          "%a, %d %b %Y %H:%M:%S GMT"))
    sample_headers = [line.split("\t")[9:] for line in vcf_lines[filename] if line.startswith("#CHROM")]
    assert sample_headers == [[sid]]
    for number, line in enumerate(vcf_lines[filename], 1):
        if line.startswith("#"):
            continue
        fields = line.split("\t")
        assert len(fields) == 10 and fields[0] == "1"
        position = int(fields[1])
        if position not in sites:
            assert any(position < target < position + len(fields[3]) for target in sites)
            off_position[filename] += 1
    for site in sites:
        assert (sid, site) not in all_sites
        all_sites.add((sid, site))
        exact_sites[sid, site] = filename

assert all(sid not in {"88", "108"} and not 33000 <= site <= 34000 for sid, site in all_sites)
classified = read_tsv(run / "classified-pairs.tsv")
locators = Counter()
observations = set()
paf_data = {}
for sid in assembly_bases:
    for side in ("fwd", "rev"):
        paf_data[sid, side] = (run / f"{sid}-{side}.paf").read_text().splitlines()
for row in classified:
    sid = row["accession"]
    for arm in ("near", "far"):
        position = int(row[f"{arm}_pos"])
        assembly_pos = int(row[f"{arm}_query_pos"])
        assert reference[position - 1:position].decode() == row[f"{arm}_ref"]
        assert assembly_bases[sid][assembly_pos - 1:assembly_pos].decode() == row[f"{arm}_alt"]
        for direction, paf_positions in (("fwd", (assembly_pos, position)), ("rev", (position, assembly_pos))):
            line = int(row[f"{arm}_forward_paf_line" if direction == "fwd" else f"{arm}_reverse_paf_line"])
            fields = paf_data[sid, direction][line - 1].split("\t")
            assert fields[4] == "+" and "tp:A:P" in fields[12:]
            assert int(fields[2]) < paf_positions[0] <= int(fields[3])
            assert int(fields[7]) < paf_positions[1] <= int(fields[8])
        assert (sid, position) not in observations
        observations.add((sid, position))
        filename = row[f"{arm}_source_file"]
        source_line = row[f"{arm}_source_line"]
        assert filename == exact_sites[sid, position]
        raw = [vcf_lines[filename][int(number) - 1].split("\t") for number in source_line.split(";")]
        assert all(int(vcf[1]) == position for vcf in raw)
        if len(raw) == 1:
            vcf, = raw
            metrics = dict(zip(vcf[8].split(":"), vcf[9].split(":")))
            assert metrics["GT"] == row[f"{arm}_gt"] and metrics["DP"] == row[f"{arm}_dp"]
            locators["single_vcf_line"] += 1
        else:
            assert row[f"{arm}_state"] == "ambiguous_multiple_rows"
            actual = [line.split("\t") for line in vcf_lines[filename] if line.startswith(f"1\t{position}\t")]
            assert actual == raw
            locators["multiple_vcf_lines"] += 1
assert observations == all_sites
assert dict(off_position) == {key: value for key, value in read_json(run / "results.json")[
    "off_position_spanning_records"].items() if value}

candidates = {int(row["tair10_pos"]): row for row in read_tsv(run / "candidate-discrepancies.tsv")
              if row["accession"] == "9764" and row["independent_snp_pos"]}
catalogue = []
for query in read_tsv(run / "catalogue-query-plan.tsv"):
    position = int(query["position"])
    response = read_json(run / "catalogue" / f"{position}.json")["data"]
    assert all(int(row[0]) == 1 and int(row[1]) == position for row in response)
    expected_allele = [query["ref"], query["alt"]]
    accessions = sorted({int(row[2]) for row in response if row[3:5] == expected_allele})
    if query["test"] == "positive_control":
        assert 9764 in accessions
        continue
    candidate = candidates[position]
    assert candidate["tair10_ref"] == query["ref"] and candidate["assembly_alt"] == query["alt"]
    vcf = vcf_lines[candidate["vcf_file"]][int(candidate["vcf_line"]) - 1].split("\t")
    assert int(vcf[1]) == position and vcf[3] == query["ref"]
    metrics = dict(zip(vcf[8].split(":"), vcf[9].split(":")))
    assert metrics["GT"] == "./."
    catalogue.append(dict(position=position, fullgenome_alt=vcf[4], fullgenome_sample_dp=metrics["DP"],
                          annotated_exact_accessions=accessions,
                          annotated_alternates=sorted({row[4] for row in response})))
assert len(catalogue) == len(candidates) == 17

edmond = read_json(inputs / "lian-edmond.json")["data"]["latestVersion"]
deposited_archives = {row["label"]: {key: row["dataFile"][key] for key in ("id", "filesize", "checksum")}
                      for row in edmond["files"] if row["label"] in ("upload_genome.tar.gz", "upload_vcf.tar.gz")}

print(json.dumps({
    "checksums": {"input_manifest": len(manifest), "pre_outcome": len(freeze),
                  "implementation_correction": correction[0],
                  "historical_vcfs": len(source_verification["historical_outcome_sources"]),
                  "catalogue_responses": len(source_verification["catalogue_sources"])},
    "independent_cohort_decisions": decisions, "excluded_accessions": dict(excluded),
    "selected": selected, "qar_second_assembly_workbook_row": qar[0],
    "qar_second_assembly_stock_and_id": list(qar[1][:3]),
    "reference_chr1_length": len(reference), "reference_chr1_sequence_sha256": hashlib.sha256(reference).hexdigest(),
    "historical_site_locators": locators, "unique_historical_accession_site_keys": len(all_sites),
    "vcf_response_server_time_utc": [min(server_dates).isoformat(), max(server_dates).isoformat()],
    "off_position_spanning_records": dict(off_position),
    "catalogue_candidate_provenance": catalogue,
    "edmond": {"version": f'{edmond["versionNumber"]}.{edmond["versionMinorNumber"]}',
               "version_state": edmond["versionState"], "released_utc": edmond["releaseTime"],
               "license": edmond["license"]["rightsIdentifier"], "archive_metadata": deposited_archives},
    "trace_process_peak_rss_bytes_macos": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
}, indent=2))
