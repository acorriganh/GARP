"""Search and open pinned sources in one operator's mounted literature workspace."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent


def words(value):
    return set(re.findall("[a-z0-9]+", value.casefold()))


def search(records, query):
    tokens = words(query)
    if not tokens:
        raise ValueError("enter a nonempty search query")
    matches = []
    for item in records:
        title = words(item["title"])
        metadata = words(f"{item['authors']} {item['topic']} {item.get('doi', '')}")
        score = 2*len(title & tokens) + len(metadata & tokens)
        if score:
            matches.append((-score, item["id"], item))
    return [item for _, _, item in sorted(matches)]


def lookup(records, identifier):
    return next((item for item in records if item["id"] == identifier or item.get("doi") == identifier), None)


def resource(item, cache):
    filename = item.get("filename")
    if not filename:
        return None
    path = cache / filename
    if not path.is_file():
        return None
    checksum = sha256(path.read_bytes()).hexdigest()
    if checksum != item["sha256"]:
        raise ValueError("mounted source identity mismatch")
    return {"mounted_path": str(path), "sha256": checksum, "bytes": path.stat().st_size}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("search", "metadata", "locate"))
    parser.add_argument("query")
    args = parser.parse_args()
    records = json.loads((HERE / "catalogue.json").read_bytes())
    if args.action == "search":
        result = search(records, args.query)
    else:
        record = lookup(records, args.query)
        if record is None:
            parser.error("unrecognized publication identity")
        result = record
        if args.action == "locate":
            result = {**record, "local_resource": resource(record, HERE / "fulltext")}
            if result["local_resource"] is None:
                result["availability"] = "catalogue and source locator only"
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
