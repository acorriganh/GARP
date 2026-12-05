"""Offline capability adapter for the documented Aristotle project interface.

The capability check reads no source, credential, or prompt and has no transport.
"""

import argparse
import json

CAPABILITIES = {
    "checked_on": "2026-12-04",
    "documentation": "https://docs.harmonic.fun/faq",
    "official_client": "aristotlelib",
    "supported_source_languages": ["c", "rust", "verilog"],
    "lean_mathematics": "unsupported",
}


def preflight(language):
    language = language.casefold()
    if language not in CAPABILITIES["supported_source_languages"]:
        return {"language": language, "decision": "unsupported", "dispatch": False}
    return {"language": language, "decision": "separate_authorisation_required", "dispatch": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", default="lean", help="Source language of the proposed verification target")
    options = parser.parse_args()
    result = preflight(options.language)
    print(json.dumps({"capabilities": CAPABILITIES, "preflight": result}, indent=2))
    raise SystemExit(2 if result["decision"] == "unsupported" else 3)
