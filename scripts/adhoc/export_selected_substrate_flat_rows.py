"""Project a verified addition of defined chemical owners into historic MIM flat tables (#1653).

Inputs are immutable native MIM revisions and matching owner readbacks. A fresh output
directory receives only the affected tables. Historical row payloads are preserved.
"""

import argparse
import bisect
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
REGISTRY = "data/ids/mim_id_registry.tsv"
EXPORTER_REVISION = "104eccc1518277a005736b16909e078937cb1872"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def git(*args):
    return subprocess.check_output(["git", "-C", str(REPO), *args])


def blob(revision, path):
    return git("show", f"{revision}:{path}")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def maintained_exporters(directory):
    """Materialize the Git-pinned Python code before importing its entry points."""
    modules = ("scripts/export_lists.py", "scripts/browser_export.py", "src/mediaingredientmech")
    raw = git("archive", "--format=tar", EXPORTER_REVISION, "--", *modules)
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as tar:
        for item in tar:
            if item.isfile() and item.name.endswith(".py"):
                path = directory / item.name
                require(path.resolve().is_relative_to(directory), "Unexpected source archive path")
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(tar.extractfile(item).read())
    require(
        not any(
            m in {"browser_export", "export_lists", "mediaingredientmech"}
            or m.startswith("mediaingredientmech.")
            for m in sys.modules
        ),
        "Exporter modules were previously loaded",
    )
    sys.path[:0] = [str(directory / "src"), str(directory / "scripts")]
    import browser_export
    import export_lists

    from mediaingredientmech.curate.adoption_filesystem import _rename_exclusive

    return export_lists, browser_export, _rename_exclusive


def parsed(data, delimiter=","):
    return list(csv.DictReader(io.StringIO(data.decode(), newline=""), delimiter=delimiter))


def unique(rows, field):
    values = [r[field] for r in rows]
    require(len(values) == len(set(values)), f"Duplicate {field}")
    return set(values)


def new_owners(args):
    for rev in (args.base, args.revision, args.flat_base):
        require(re.fullmatch("[0-9a-f]{40}", rev), "Select full Git commit IDs")
    git("merge-base", "--is-ancestor", args.base, args.revision)
    previous = blob(args.base, REGISTRY)
    ledger = blob(args.revision, REGISTRY)
    require(
        blob(args.flat_base, REGISTRY) in (previous, ledger),
        "The flat source has an unrelated registry",
    )
    require(
        ledger.startswith(previous) and previous.endswith(b"\n"),
        "Mint ledger did not extend the selected baseline",
    )
    appended = parsed(ledger[: ledger.index(b"\n") + 1] + ledger[len(previous) :], "\t")
    expected = unique(appended, "mim_id")
    require(
        expected and all(r["status"] == "active" for r in appended), "Expected active new mints"
    )
    receipts = {}
    for p in args.native_readback:
        batch = json.loads(p.read_bytes())["owners"]
        require(batch and receipts.keys().isdisjoint(batch), "Empty or duplicate readback")
        receipts.update(batch)
    require(receipts.keys() == expected, "Readbacks disagree with the complete minted scope")
    if args.only:
        require(args.only in expected, "Canary not in the minted scope")
    result = []
    for mint in appended:
        owner = mint["mim_id"]
        if args.only and owner != args.only:
            continue
        proof = receipts[owner]
        member = proof["owner_path"]
        require(
            re.fullmatch(r"data/ingredients/mapped/[^/.][^/]*\.yaml", member),
            "Unrecognized mapped owner path",
        )
        raw = blob(args.revision, member)
        require(sha(raw) == proof["owner_sha256"], "Native owner checksum differs")
        rec = yaml.safe_load(raw)
        require(
            rec["mim_id"] == owner
            and rec["preferred_term"] == proof["label"] == mint["label_at_minting"]
            and rec["identifier"] == proof["chebi"] == rec["ontology_mapping"]["ontology_id"]
            and re.fullmatch(r"CHEBI:[1-9][0-9]*", rec["identifier"])
            and rec["ontology_mapping"]["mapping_quality"] == "EXACT_MATCH"
            and rec["mapping_status"] == "MAPPED"
            and rec["ingredient_type"] == "SINGLE_INGREDIENT"
            and not rec.get("occurrence_statistics")
            and not rec.get("components"),
            "Unqualified native owner projection",
        )
        result.append((rec, member.removeprefix("data/ingredients/")))
    return result


def native_rows(owners, directory, export_lists, browser_export):
    records = [r for r, _ in owners]
    export_lists.export_to_csv(records, directory / "native.csv")
    export_lists.export_to_json(records, directory / "native.json")
    export_lists.export_label_index(records, directory / "labels.csv")
    export_lists.export_to_markdown(records, directory / "native.md", "Selected Ingredients")
    browser = [browser_export.extract_ingredient_for_browser(rec, member) for rec, member in owners]
    indexes = json.loads((directory / "native.json").read_bytes())
    for row in [*indexes, *browser]:
        require(
            row["occurrence_statistics_state"] == "MISSING"
            and row["total_occurrences"] is None
            and row["media_count"] is None,
            "Scope requires unavailable occurrence counts",
        )
    return (
        (directory / "native.csv").read_bytes(),
        indexes,
        (directory / "labels.csv").read_bytes(),
        (directory / "native.md").read_bytes(),
        browser,
    )


def csv_payload(before, native):
    header = before.splitlines(keepends=True)[0]
    old_fields = next(csv.reader([header.decode()]))
    reader = csv.DictReader(io.StringIO(native.decode(), newline=""))
    new_fields = reader.fieldnames
    require(
        new_fields[: len(old_fields)] == old_fields
        and set(new_fields) - set(old_fields)
        <= {
            "occurrence_statistics_state",
            "occurrence_statistics_reason",
            "occurrence_statistics_provenance",
        },
        "Unexpected historical CSV columns",
    )
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=old_fields, lineterminator="\n")
    for r in reader:
        require(
            r["total_occurrences"] == r["media_count"] == ""
            and r["occurrence_statistics_state"] == "MISSING",
            "Unexpected row counts",
        )
        writer.writerow({k: r[k] for k in old_fields})
    return out.getvalue().encode()


def label_export(before, native):
    require(before.splitlines()[0] == native.splitlines()[0], "Label index header changed")

    # Read actual CSV row extents. Quoted cells may contain a newline.
    def chunks(data):
        lines = data.decode().splitlines(keepends=True)
        reader = csv.DictReader(lines)
        header = reader.fieldnames
        previous = reader.line_num
        out = []
        for row in reader:
            out.append((row["label"].lower(), "".join(lines[previous : reader.line_num])))
            previous = reader.line_num
        return header, out

    _, old = chunks(before)
    _, added = chunks(native)
    old_names = [r[0] for r in old]
    require(old_names == sorted(old_names), "Historical label precedence is not sorted")
    require(
        set(old_names).isdisjoint(n for n, _ in added),
        "Existing label requires a scoped precedence review",
    )
    slots = defaultdict(list)
    for name, line in added:
        slots[bisect.bisect_left(old_names, name)].append(line)
    assembled = [before.splitlines(keepends=True)[0].decode()]
    for i, (_, line) in enumerate(old):
        assembled.extend(slots[i])
        assembled.append(line)
    assembled.extend(slots[len(old)])
    data = "".join(assembled).encode()
    require(len(parsed(data)) == len(old) + len(added), "Label rows lost")
    return data


def json_blob(data, existing):
    for ascii_only in (True, False):
        for ending in (b"", b"\n"):
            if (
                json.dumps(json.loads(existing), indent=2, ensure_ascii=ascii_only).encode()
                + ending
                == existing
            ):
                return json.dumps(data, indent=2, ensure_ascii=ascii_only).encode() + ending
    raise ValueError("Unrecognized historical JSON encoding")


def markdown(before, native, selected, before_count):
    lines = before.decode().splitlines()
    new_lines = [line for line in native.decode().splitlines() if line.startswith("| CHEBI:")]
    require(
        len(lines) > 7
        and lines[3] == f"Total: {before_count} ingredients"
        and len(new_lines) == len(selected),
        "Markdown row count or header differs",
    )
    row_indices = [i for i, line in enumerate(lines) if line.startswith("| ") and i > 6]
    require(len(row_indices) == before_count, "Unexpected historical Markdown table")
    return lines, new_lines, row_indices


def assemble(args, lists, browser):
    owners = new_owners(args)
    selected = {r["mim_id"] for r, _ in owners}
    with tempfile.TemporaryDirectory() as tmp:
        n_csv, n_json, n_labels, n_md, n_browser = native_rows(owners, Path(tmp), lists, browser)
    names = [
        f"{scope}_ingredients.{fmt}" for scope in ("all", "mapped") for fmt in ("csv", "json", "md")
    ]
    names += ["label_index.csv", "ingredients.json"]
    old = {name: blob(args.flat_base, "docs/data/" + name) for name in names}
    out = {}
    mapped = json.loads(old["mapped_ingredients.json"])
    all_rows = json.loads(old["all_ingredients.json"])
    require(
        all_rows[: len(mapped)] == mapped and unique(all_rows, "mim_id").isdisjoint(selected),
        "Known flat source membership changed or owner already present",
    )
    new_terms = unique(n_json, "ontology_id")
    old_terms = {
        row[field] for row in all_rows for field in ("identifier", "ontology_id") if row.get(field)
    }
    require(
        new_terms.isdisjoint(old_terms),
        "An earlier flat record already identifies the selected chemical",
    )
    stamp = git("show", "-s", "--format=%cI", args.revision).decode().strip()
    for scope, prior in (("mapped", mapped), ("all", all_rows)):
        name = f"{scope}_ingredients.json"
        combined = prior[: len(mapped)] + n_json + prior[len(mapped) :]
        out[name] = json_blob(combined, old[name])
        name = f"{scope}_ingredients.csv"
        raw = old[name]
        require(
            [r["mim_id"] for r in parsed(raw)] == [r["mim_id"] for r in prior],
            "CSV/JSON membership differs",
        )
        boundary = old["mapped_ingredients.csv"]
        require(
            raw.startswith(boundary) and boundary.endswith(b"\n"),
            "CSV mapped collection is not an exact prefix",
        )
        out[name] = boundary + csv_payload(raw, n_csv) + raw[len(boundary) :]
        require(
            [r["mim_id"] for r in parsed(out[name])] == [r["mim_id"] for r in combined],
            "CSV readback differs",
        )
        name = f"{scope}_ingredients.md"
        lines, extra, indices = markdown(old[name], n_md, selected, len(prior))
        lines[2] = "Generated: " + stamp
        lines[3] = f"Total: {len(combined)} ingredients"
        mark = indices[len(mapped) - 1] + 1
        lines[mark:mark] = extra
        out[name] = ("\n".join(lines) + ("\n" if old[name].endswith(b"\n") else "")).encode()
    out["label_index.csv"] = label_export(old["label_index.csv"], n_labels)
    browser = json.loads(old["ingredients.json"])
    existing = browser["ingredients"]
    require(
        unique(existing, "record_id") == {r["mim_id"] for r in all_rows},
        "Browser membership differs",
    )
    counts = Counter(r["mapping_status"] for r in existing)
    meta = browser["metadata"]
    require(
        meta["status_counts"] == counts
        and meta["total_ingredients"] == len(existing)
        and meta["mapped_count"] == counts["MAPPED"]
        and meta["unmapped_count"] == counts["UNMAPPED"],
        "Browser counters are inconsistent",
    )
    names = [r["source_file"] for r in existing]
    require(names == sorted(names), "Unexpected browser ordering")
    combined = sorted(existing + n_browser, key=lambda r: r["source_file"])
    require(
        [r for r in combined if r["record_id"] not in selected] == existing,
        "Existing browser rows changed",
    )
    browser["ingredients"] = combined
    meta["generated"] = stamp
    meta["total_ingredients"] += len(owners)
    meta["mapped_count"] += len(owners)
    meta["status_counts"]["MAPPED"] += len(owners)
    if "occurrence_count_coverage" in meta:
        meta["occurrence_count_coverage"]["MISSING"] += len(owners)
    out["ingredients.json"] = json_blob(browser, old["ingredients.json"])
    return out, selected


def publish(outputs, target, rename):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temporary:
        stage = Path(temporary)
        for name, data in outputs.items():
            path = stage / name
            path.write_bytes(data)
            require(path.read_bytes() == data, "Flat file readback failed")
        fd = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            rename(fd, stage.name, fd, target.name)
        finally:
            os.close(fd)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "revision", "flat-base"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--native-readback", type=Path, nargs="+", required=True)
    p.add_argument("--only", help="Produce one real owner for a canary")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    require(not args.out.exists(), "Use a fresh staging destination")
    with tempfile.TemporaryDirectory() as snapshot:
        lists, browser, rename = maintained_exporters(Path(snapshot).resolve())
        outputs, owners = assemble(args, lists, browser)
        publish(outputs, args.out, rename)
    print(
        json.dumps(
            {
                "owners": len(owners),
                "exporter_revision": EXPORTER_REVISION,
                "products": {name: sha(raw) for name, raw in outputs.items()},
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    if not sys.flags.isolated:
        sys.exit(subprocess.call([sys.executable, "-I", "-B", __file__, *sys.argv[1:]]))
    main()
