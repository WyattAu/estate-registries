#!/usr/bin/env python3
"""Kind-schema generator (fleet track E): publishes a JSON Schema per
estate.data kind in schemas/kinds/<kind>.schema.json so non-Rust
consumers can validate envelopes. Regenerated every build — the files
are derived state; edit KINDS here, never the outputs.
"""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = [
    "estate.registries.incidents",
    "estate.registries.ontology",
    "estate.registries.meta-graph",
    "estate.registries.lint-candidates",
    "estate.registries.dod",
    "estate.registries.lifecycle",
    "estate.registries.claims",
    "estate.registries.cost",
    "estate.registries.ideas",
    "estate.registries.velocity",
    "estate.registries.debt-worklist",
    "estate.registries.need-worklist",
    "estate.registries.kinds",
    "estate.docs.index",
    "estate.registries.task-queue",
]

ENVELOPE_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["fmt", "ver", "kind", "updated_at", "data"],
    "additionalProperties": False,
    "properties": {
        "fmt": {"const": "estate.data"},
        "ver": {"const": 1},
        "kind": {"type": "string"},
        "updated_at": {"type": "string",
                       "pattern": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$"},
        "data": {"type": "object"},
    },
}


def schema_for(kind):
    s = json.loads(json.dumps(ENVELOPE_SCHEMA))
    s["title"] = kind
    s["properties"]["kind"] = {"const": kind}
    return s


def main():
    out_dir = os.path.join(REPO, "schemas", "kinds")
    os.makedirs(out_dir, exist_ok=True)
    for kind in KINDS:
        doc = schema_for(kind)
        path = os.path.join(out_dir, kind + ".schema.json")
        tmp = path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(doc, f, indent=1, sort_keys=True)
            f.write("\n")
        os.replace(tmp, path)
    print("schemas: %d kinds published in schemas/kinds/" % len(KINDS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
