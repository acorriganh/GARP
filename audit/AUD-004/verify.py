"""Reconstruct BIO-002 from an extracted freeze using an independent implementation."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import md5, sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

import numpy as np
from openpyxl import load_workbook
from scipy.linalg import lstsq
from scipy.stats import rankdata

RUN = Path("evidence/yeast-residuals/bio-002-001")
ORF = re.compile(r"Y[A-P][LR][0-9]{3}[WC](?:-[A-Z])?")
PANEL = dict(yu=(4, 5, 6), yu_n=(7, 8, 9), yu_gln=(22, 23, 24))


def require(condition, label):
    if not condition:
        raise ValueError(label)


def tsv(path):
    with path.open() as file:
        return list(csv.DictReader(file, delimiter="\t"))


def finite(value):
    return type(value) in (float, int) and np.isfinite(value)


def positive(value):
    return finite(value) and value > 0


def is_orf(value):
    return isinstance(value, str) and ORF.fullmatch(value) is not None


def extract(path, sheet=0):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        table = book.worksheets[sheet] if isinstance(sheet, int) else book[sheet]
        return list(table.values)
    finally:
        book.close()


def grouped(rows, identifier):
    output = defaultdict(list)
    for row in rows:
        key = identifier(row)
        if key is not None:
            output[key].append(row)
    return output


def workbook_key(rows, col=0):
    return grouped(rows, lambda row: row[col] if is_orf(row[col]) else None)


def singular(index, gene):
    found = index.get(gene, ())
    return found[0] if len(found) == 1 else None


def annotations(inputs):
    names, lengths = {}, Counter()
    # The description column contains Unicode line separators. Split ASCII records only.
    for record in (inputs / "sgd.tab").read_bytes().split(b"\n"):
        if not record.strip():
            continue
        row = record.decode().split("\t")
        if row[1] == "ORF" and is_orf(row[3]) and row[2] != "Dubious":
            require(row[3] not in names, row[3])
            names[row[3]] = row[4]
        if row[1] == "CDS" and is_orf(row[6]):
            lengths[row[6]] += 1 + abs(int(row[9]) - int(row[10]))
    lengths = {g: bp // 3 - 1 for g, bp in lengths.items() if bp >= 6 and bp % 3 == 0}
    aliases = defaultdict(set)
    for gene, name in names.items():
        aliases[gene].add(gene)
        if name:
            aliases[name].add(gene)
    sequence = gzip.decompress((inputs / "ygob.rda").read_bytes())
    # Parse length-prefixed XDR strings, independently checking their record boundaries.
    labels = [m.group().decode() for m in re.finditer(rb"Y[A-P][LR][0-9]{3}[WC](?:-[A-Z])?", sequence)
              if int.from_bytes(sequence[m.start()-4:m.start()], "big") == len(m.group())]
    require(len(labels) == len(set(labels)) == 1102, "YGOB serialized labels")
    pairs = zip(labels[:551], labels[551:], strict=True)
    blocks = {gene: min(a, b) for a, b in pairs for gene in (a, b)}
    terms = defaultdict(set)
    for item in (inputs / "sgd-go-slim.tab").read_text().splitlines():
        p = item.split("\t")
        if len(p) > 5 and p[0] in names:
            terms[p[0], p[3]].add(p[4])
    return names, lengths, aliases, blocks, terms


def yu_records(inputs, aliases, lengths):
    meta_sheet = extract(inputs / "yu.xlsx", "Supplementary File 1a")
    meta = {r[0]: list(r[1:8]) for r in meta_sheet[2:] if type(r[0]) is int}
    regimes = dict(yu=("NH4", "C"), yu_n=("NH4", "N"), yu_gln=("Gln", "C"))
    for name, ids in PANEL.items():
        for i in ids:
            require((meta[i][0], meta[i][4]) == regimes[name] and meta[i][1] == 0.1, (name, i))
    _, header, *measurements = extract(inputs / "yu.xlsx", "Supplementary File 1b")
    mapping = Counter()
    indexed = defaultdict(list)
    for r in measurements:
        if not isinstance(r[1], str):
            mapping["no_gene_label"] += 1
            continue
        genes = aliases.get(r[1], set())
        if len(genes) != 1:
            mapping["unmapped_or_ambiguous"] += 1
            continue
        gene, = genes
        if not positive(r[2]) or gene not in lengths or abs(lengths[gene] - r[2]) > 3:
            mapping["length_disagreement_or_missing"] += 1
            continue
        mapping["unique_name_length_accepted"] += 1
        indexed[gene].append(r)
    result = {}
    for gene, entries in indexed.items():
        if len(entries) != 1:
            continue
        row, = entries
        out = dict(yu_accession=row[0], yu_gene_label=row[1])
        for name, sample in PANEL.items():
            rna, protein = [[row[header.index(f"{assay}.{i}")] for i in sample]
                            for assay in ("RNA", "prot")]
            if all(map(positive, rna + protein)):
                for assay, observations in (("rna", rna), ("protein", protein)):
                    out[f"{name}_{assay}"] = np.median(observations)
                    out[f"{name}_{assay}_sd"] = np.std(np.log2(observations), ddof=1)
        result[gene] = out
    return result, mapping, [g for g in sorted(indexed) if len(indexed[g]) > 1], meta


def reconstruct(run):
    inputs = run / "inputs"
    law = inputs / "lawless-original.xlsx"
    proteins = extract(law, "ProteinQuant")
    rnas = extract(law, "RNA")
    require(proteins[0][17:21] == ("Final Quant", "MAD", "rSD", "rCV") and
            rnas[0] == ("Transcript", "FPKM", "cpc"), "Lawless schema")
    require(len(proteins) == 1927 and len(rnas) == 6582, "full Lawless sheets")
    l2, l3, l5, l6, l11 = [extract(inputs / f"lahtvee-S{i}.xlsx") for i in (2, 3, 5, 6, 11)]
    require(l2[3][1] == "mRNA molecules in pgDW" and
            l3[3][1] == "Protein molecules in pgDW", "Lahtvee reference units")
    lp, lr, ar, ap, aq = (workbook_key(proteins[1:], 1), workbook_key(rnas[1:]),
                          workbook_key(l2[4:]), workbook_key(l3[4:]), workbook_key(l11[3:]))
    tr = workbook_key(l5[3:], 5)
    te = grouped(l6[3:], lambda r: r[0] or None)
    names, lengths, aliases, blocks, terms = annotations(inputs)
    yu, yu_mapping, yu_duplicates, yu_meta = yu_records(inputs, aliases, lengths)
    selection, output = [], {}
    lahtvee_exclusions = Counter()
    duplicate_exclusion_ids = []
    for line, row in enumerate(proteins[1:], 2):
        gene = row[1]
        l, r, p, q = (singular(index, gene) for index in (lr, ar, ap, aq))
        tests = [
            (bool(gene), "no_protein_id"),
            (is_orf(gene), "group_or_noncanonical"),
            (singular(lp, gene) is not None, "duplicate_lawless_protein"),
            (positive(row[17]) and row[3] in {"AA", "AB", "AC", "A-"} and
             finite(row[20]) and row[20] >= 0, "lawless_unquantified_or_unreliable"),
            (l is not None and positive(l[2]), "lawless_no_positive_rna"),
            (r is not None and positive(r[1]), "lahtvee_no_positive_rna"),
            (p is not None and positive(p[1]), "lahtvee_no_positive_protein"),
            (gene in names and gene in lengths, "no_eligible_sgd_coding_annotation"),
            (q is not None and all(map(finite, q[1:7])), "lahtvee_no_complete_three_replicate_quality"),
        ]
        reason = next((name for passed, name in tests if not passed), "eligible")
        selection.append(dict(original_excel_row=str(line), original_id=gene or "", decision=reason))
        if reason == "lahtvee_no_positive_protein":
            possibilities = ap.get(gene, ())
            if len(possibilities) > 1:
                lahtvee_exclusions["ambiguous"] += 1
                duplicate_exclusion_ids.append(gene)
            elif possibilities:
                lahtvee_exclusions["blank_or_nonpositive_reference"] += 1
            else:
                lahtvee_exclusions["absent_orf"] += 1
        if reason != "eligible":
            continue
        turnover = singular(tr, gene)
        efficiency = singular(te, turnover[0]) if turnover else None
        values = dict(gene=gene, name=names[gene], length=lengths[gene],
                      block=blocks.get(gene, gene), group=row[0],
                      ribosomal=int(row[0] == "Ribosomal" or bool(re.match(r"^RP[LS]\d", names[gene]))),
                      law_protein=row[17], law_rna=l[2], law_class=row[3], law_rcv=row[20],
                      lah_rna=r[1], lah_protein=p[1],
                      lah_rna_sd=np.std(q[1:4], ddof=1) * np.log2(10),
                      lah_protein_sd=np.std(q[4:7], ddof=1) * np.log2(10),
                      turnover=turnover[1] if turnover and positive(turnover[1]) else None,
                      turnover_p=turnover[2] if turnover and finite(turnover[2]) else None,
                      translation_efficiency=efficiency[1] if efficiency and positive(efficiency[1]) else None,
                      go_cell=";".join(sorted(terms[gene, "C"])),
                      go_process=";".join(sorted(terms[gene, "P"])))
        values.update({f"lah_log10_rep{i}": value for i, value in enumerate(q[1:7], 1)})
        values.update(yu.get(gene, {}))
        output[gene] = values
    require(selection == tsv(run / "eligibility.tsv"), "all sequential decisions by source row")
    saved = tsv(run / "eligible.tsv")
    rows = [output[gene] for gene in sorted(output)]
    require(len(saved) == len(rows) == 624, "eligible cohort")
    for record, original in zip(rows, saved, strict=True):
        for key, value in original.items():
            calculated = record.get(key)
            if isinstance(calculated, (float, int)):
                require(np.isclose(float(value), calculated, rtol=2e-13, atol=1e-14), (record["gene"], key))
            else:
                require(value == (calculated or ""), (record["gene"], key, value, calculated))
    counts = dict(Counter(row["decision"] for row in selection))
    return rows, dict(rows=len(selection), exclusions=counts,
                      lahtvee_protein_exclusion_detail=dict(lahtvee_exclusions),
                      lahtvee_protein_duplicate_exclusions=sorted(duplicate_exclusion_ids),
                      blocks=len({r["block"] for r in rows}),
                      classes=dict(Counter(r["law_class"] for r in rows)),
                      duplicates={name: sorted(g for g, v in index.items() if len(v) > 1)
                                  for name, index in zip(("law_protein", "law_rna", "lah_rna", "lah_protein",
                                                           "lah_quality"), (lp, lr, ar, ap, aq), strict=True)}
                      | {"yu": yu_duplicates},
                      yu_mapping=dict(yu_mapping), yu_metadata={str(i): yu_meta[i] for s in PANEL.values() for i in s},
                      yu_counts={k: sum(f"{k}_rna" in r for r in rows) for k in PANEL},
                      yu_common=sum(all(f"{k}_rna" in r for k in PANEL) for r in rows),
                      workbook_shapes=dict(lawless_protein=len(proteins), lawless_rna=len(rnas),
                                           S2=len(l2), S3=len(l3), S5=len(l5), S6=len(l6), S11=len(l11)),
                      lahtvee_header_rows={name: [list(row[:8]) for row in sheet[:4]]
                                            for name, sheet in {"S2": l2, "S3": l3, "S11": l11}.items()})


def percentile_interval(estimates):
    return np.percentile(estimates, [2.5, 97.5]).tolist()


def spearman(first, second):
    return float(np.corrcoef(rankdata(first), rankdata(second))[0, 1])


def number(rows, column):
    return np.array([np.nan if line.get(column) is None else line[column] for line in rows], dtype=float)


def models(rows):
    cds = np.log2(number(rows, "length"))
    result = {}
    for key in ["law", "lah", *PANEL]:
        if key == "law":
            quality = [np.log1p(number(rows, "law_rcv"))]
            quality.extend(np.array([r["law_class"] == choice for r in rows], dtype=float)
                           for choice in ("AA", "AB", "A-"))
        else:
            quality = [np.log1p(number(rows, f"{key}_{a}_sd")) for a in ("rna", "protein")]
        result[key] = (np.log2(number(rows, key + "_rna")), np.log2(number(rows, key + "_protein")),
                       cds, np.column_stack(quality))
    return result


def error(dataset, train, test, extra=None, quality=True):
    rna, protein, cds, measures = dataset
    knots = np.percentile(rna[train], [25, 50, 75])
    # Using max(x,k) as spline columns gives the same column space as hinges.
    matrix = np.column_stack((np.ones(len(rna)), rna, np.maximum(rna[:, None], knots), cds))
    if quality:
        matrix = np.column_stack((matrix, measures))
    if extra is not None:
        matrix = np.column_stack((matrix, extra))
    beta = lstsq(matrix[train], protein[train], lapack_driver="gelsy")[0]
    return protein[test] - matrix[test] @ beta


def crossfit(dataset, folds, sample, quality=True):
    predicted_errors = np.empty(len(sample))
    for fold in sorted(set(folds[sample])):
        is_test = folds[sample] == fold
        predicted_errors[is_test] = error(dataset, sample[~is_test], sample[is_test], quality=quality)
    return predicted_errors


def nested(datasets, folds, law_quality=True, lah_quality=True):
    baseline, augmented = np.empty((2, len(folds)))
    for outer in sorted(set(folds)):
        train, test = np.flatnonzero(folds != outer), np.flatnonzero(folds == outer)
        transfer = np.empty(len(folds))
        transfer[test] = error(datasets["law"], train, test, quality=law_quality)
        for inner in sorted(set(folds[train])):
            inner_train, inner_test = train[folds[train] != inner], train[folds[train] == inner]
            transfer[inner_test] = error(datasets["law"], inner_train, inner_test, quality=law_quality)
        baseline[test] = error(datasets["lah"], train, test, quality=lah_quality)
        augmented[test] = error(datasets["lah"], train, test, extra=transfer, quality=lah_quality)
    return baseline, augmented


def block_arrays(ids, sample):
    groups = defaultdict(list)
    for i in sample:
        groups[ids[i]].append(i)
    return [np.asarray(r) for r in groups.values()]


def block_samples(groups, count, seed):
    rng = np.random.default_rng(seed)
    for selection in rng.integers(len(groups), size=(count, len(groups))):
        yield np.concatenate([groups[i] for i in selection])


def permutation(errors, datasets, groups, rows):
    ranks = np.array([rankdata(v) for v in errors])
    ranks -= ranks.mean(axis=1, keepdims=True)
    ranks /= np.linalg.norm(ranks, axis=1, keepdims=True)
    observed = abs(ranks[0] @ ranks[1])
    joint = (rankdata(datasets["law"][0]) + rankdata(datasets["lah"][0])) / (2 * len(rows))
    group_rna = np.array([joint[g].mean() for g in groups])
    protein_sd = number(rows, "lah_protein_sd")
    group_sd = np.array([protein_sd[g].mean() for g in groups])
    cutoffs = np.quantile(group_rna, [1/3, 2/3])
    strata = defaultdict(list)
    for g, rna, sd in zip(groups, group_rna, group_sd, strict=True):
        strata[len(g), np.searchsorted(cutoffs, rna), sd > np.median(group_sd),
               all(rows[i]["law_class"] == "AA" for i in g)].append(g)
    matrices = [np.asarray(value) for value in strata.values() if len(value) > 1]
    rng = np.random.default_rng(20261205)
    statistics = []
    for _ in range(4999):
        indexes = np.arange(len(rows))
        for matrix in matrices:
            indexes[matrix] = rng.permutation(matrix)
        statistics.append(ranks[0] @ ranks[1, indexes])
    extreme = int(np.sum(np.abs(statistics) >= observed))
    return statistics, dict(p=(extreme + 1)/5000, extreme=extreme, strata=len(strata),
                            movable=sum(m.size for m in matrices), null_interval=percentile_interval(statistics))


def transfer_summary(errors, nested_errors, indexes):
    selection, target = errors[:, indexes]
    low, high = np.percentile(selection, [25, 75])
    delta = np.median(target[selection >= high]) - np.median(target[selection <= low])
    base, augmented = np.abs(nested_errors[:, indexes]).mean(axis=1)
    return [delta, 2**delta, base - augmented, 100*(1 - augmented/base)]


def compare_exploration(rows, fits, supplied):
    numeric_cols = ["turnover", "translation_efficiency", "turnover_adjusted_p_le_0.05"]
    universe = {c: number(rows, "turnover" if c.startswith("turnover") else c) for c in numeric_cols}
    universe[numeric_cols[2]][~(number(rows, "turnover_p") <= .05)] = np.nan
    for field in ("go_cell", "go_process", "group"):
        sets = [set((row[field] or "").split(";")) - {""} for row in rows]
        for term in sorted(set.union(*sets)):
            universe[f"{field}:{term}"] = np.array([term in s for s in sets])
    calculated = {}
    for study, values in fits.items():
        for variable, feature in universe.items():
            present = np.isfinite(values) & np.isfinite(feature)
            if present.sum() < 30:
                continue
            x, y = feature[present], values[present]
            if variable in numeric_cols:
                estimate, members = spearman(x, y), None
            else:
                members = int(x.sum())
                if min(members, len(x) - members) < 30:
                    continue
                estimate = float(np.median(y[x]) - np.median(y[~x]))
            calculated[study, variable] = (len(x), members, estimate)
    require(set(calculated) == {(r["dataset"], r["variable"]) for r in supplied}, "exploratory inventory")
    for row in supplied:
        size, members, estimate = calculated[row["dataset"], row["variable"]]
        require((size, members) == (row["n"], row["members"]) and
                np.isclose(estimate, row["estimate"], atol=1e-11), row)
    keys = ("turnover", "translation_efficiency", "go_process:small molecule metabolic process",
            "go_cell:cytoplasm", "go_cell:cytosol", "go_cell:nucleolus",
            "go_process:mitochondrial translation")
    return dict(count=len(calculated), by_study=dict(Counter(k[0] for k in calculated)),
                named=[r for r in supplied if r["variable"] in keys])


def statistics(run, rows):
    supplied = json.loads((run / "results.json").read_text())
    resampling = json.loads((run / "resampling.json").read_text())
    archive_transfer = json.loads((run / "transfer-intervals.json").read_text())
    ids = [r["block"] for r in rows]
    folds = np.array([int.from_bytes(sha256(("BIO-002:" + key).encode()).digest()[:4], "big") % 5 for key in ids])
    index = np.arange(len(rows))
    data = models(rows)
    groups = block_arrays(ids, index)
    require(len(groups) == 605 and dict(Counter(map(len, groups))) == {1: 586, 2: 19}, "block populations")
    errors = np.array([crossfit(data[k], folds, index) for k in ("law", "lah")])
    stats = spearman(*errors)
    boot = [spearman(*(crossfit(data[k], folds, sample) for k in ("law", "lah")))
            for sample in block_samples(groups, 2000, 20261204)]
    resampled_null, perm = permutation(errors, data, groups, rows)
    # The spline bases are algebraically equivalent but can break exact residual ties differently.
    require(np.max(np.abs(np.asarray(boot)-resampling["primary_block_bootstrap"])) < 2e-6,
            "primary bootstrap replicates")
    require(np.max(np.abs(np.asarray(resampled_null)-resampling["shuffle_null"])) < 2e-6,
            "permutation replicates")
    nested_errors = np.asarray(nested(data, folds))
    names = ("quartile_delta_log2", "quartile_fold_ratio", "mae_reduction_log2", "mae_percent_reduction")
    point = transfer_summary(errors, nested_errors, index)
    draws = [transfer_summary(errors, nested_errors, sample) for sample in block_samples(groups, 5000, 20261208)]
    results = {name: dict(estimate=float(center), interval=percentile_interval(samples))
               for name, center, samples in zip(names, point, np.asarray(draws).T, strict=True)}
    for name in names:
        reported = archive_transfer["contrasts"][name]
        require(np.isclose(results[name]["estimate"], reported["estimate"], atol=1e-10) and
                np.allclose(results[name]["interval"], reported["interval"], atol=1e-10), name)
    records = tsv(run / "residuals.tsv")
    require([(r["gene"], r["block"], str(fold)) for r, fold in zip(rows, folds, strict=True)] ==
            [(r["gene"], r["block"], r["fold"]) for r in records], "fold and gene assignments")
    columns = ["lawless_log2", "lahtvee_log2", "lahtvee_prediction_baseline_error",
               "lahtvee_prediction_transfer_error"]
    discrepancy = np.max(np.abs(np.vstack((errors, nested_errors)) -
                                np.asarray([[float(r[c]) for r in records] for c in columns])), axis=1)
    require(np.max(discrepancy) < 1e-11, "individual residuals and prediction errors")
    common = np.isfinite(np.stack([data[k][1] for k in PANEL])).all(axis=0)
    yu = {}
    explore = dict(zip(("law", "lah"), errors, strict=True))
    for label in supplied["yu_comparisons"]:
        is_common = label.endswith("_common")
        condition = label.removesuffix("_common")
        positions = np.flatnonzero(common if is_common else np.isfinite(data[condition][1]))
        local = {key: crossfit(data[key], folds, positions) for key in ("law", "lah", condition)}
        pairs = (("law", "lah"), ("law", condition), ("lah", condition))
        local_groups = block_arrays(ids, positions)
        yu_bootstrap = defaultdict(list)
        for sample in block_samples(local_groups, 500, 20261206):
            simulated = {key: crossfit(data[key], folds, sample) for key in local}
            for a, b in pairs:
                yu_bootstrap[f"{a}-{b}"].append(spearman(simulated[a], simulated[b]))
        estimates = {}
        for a, b in pairs:
            key = f"{a}-{b}"
            value = spearman(local[a], local[b])
            interval = percentile_interval(yu_bootstrap[key])
            reported = supplied["yu_comparisons"][label][key]
            require(abs(value - reported["estimate"]) < 1e-7 and
                    np.allclose(interval, reported["interval"], rtol=0, atol=1e-6), (label, key))
            estimates[key] = dict(rho=value, interval=interval)
        yu[label] = dict(n=len(positions), estimates=estimates)
        if label == "yu":
            explore["yu"] = np.full(len(rows), np.nan)
            explore["yu"][positions] = local[condition]

    # Audit sensitivity that removes assay-quality features derived from protein on the prediction target.
    # The Lawless feature remains available as observed external data for the target gene.
    plain_nested = np.asarray(nested(data, folds, lah_quality=False))
    primary_estimate = dict(rho=stats, interval=percentile_interval(boot), folds=np.bincount(folds).tolist(),
                            bootstrap_max_difference=float(np.max(np.abs(
                                np.asarray(boot)-resampling["primary_block_bootstrap"]))))
    require(abs(stats - supplied["primary"]["estimate"]) < 1e-10 and
            perm["p"] == supplied["permutation"]["p"] and perm["movable"] == supplied["permutation"]["movable"],
            "primary estimate and permutation diagnostic")
    return dict(primary=primary_estimate, permutation=perm, transfer=results,
                mean_absolute_errors=np.abs(nested_errors).mean(axis=1).tolist(),
                maximum_residual_error_by_column=dict(zip(columns, discrepancy.tolist(), strict=True)),
                yu=yu, exploration=compare_exploration(rows, explore, supplied["exploratory"]),
                audit_sensitivity_no_lahtvee_assay_quality=dict(
                    mean_absolute_errors=np.abs(plain_nested).mean(axis=1).tolist(),
                    percent_reduction=transfer_summary(errors, plain_nested, index)[3]))


def verify_custody(root, archive):
    original_bytes = archive.read_bytes()
    receipt = archive.with_suffix(".zip.sha256").read_text().split()[0]
    require(sha256(original_bytes).hexdigest() == receipt, "detached custody hash")
    with ZipFile(archive) as source:
        manifest = dict(line.split(None, 1)[::-1] for line in source.read("SHA256SUMS").decode().splitlines())
        require(len(source.namelist()) == len(set(source.namelist())) and
                set(source.namelist()) == {*manifest, "SHA256SUMS"} and source.testzip() is None, "ZIP inventory")
        for path, checksum in manifest.items():
            contents = source.read(path)
            require(sha256(contents).hexdigest() == checksum and contents == (root/path).read_bytes(), path)
    input_manifest = json.loads((root / RUN / "input-manifest.json").read_text())
    for item in input_manifest["inputs"]:
        contents = (root / RUN / item["path"]).read_bytes()
        require(len(contents) == item["bytes"] and sha256(contents).hexdigest() == item["sha256"], item["path"])
    for row in (root / RUN / "pre-analysis.sha256").read_text().splitlines():
        checksum, path = row.split()
        require(sha256((root / RUN / path).read_bytes()).hexdigest() == checksum, path)
    inputs = root / RUN / "inputs"
    metadata = json.loads((inputs/"lawless-original-metadata.json").read_text())
    published_md5, = [u.split("md5=")[1] for u in metadata["media_urls"] if ".xlsx?" in u]
    require(md5((inputs/"lawless-original.xlsx").read_bytes()).hexdigest() == published_md5, "PMC workbook MD5")
    return dict(sha256=receipt, zip_bytes=len(original_bytes), members=len(manifest),
                inputs=len(input_manifest["inputs"]), lawless_pmc_md5=published_md5)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("extracted", type=Path)
    cli.add_argument("archive", type=Path)
    options = cli.parse_args()
    custody = verify_custody(options.extracted, options.archive)
    data, eligibility = reconstruct(options.extracted / RUN)
    results = statistics(options.extracted / RUN, data)
    print(json.dumps(dict(custody=custody, eligibility=eligibility, statistics=results),
                     indent=2, allow_nan=False))
