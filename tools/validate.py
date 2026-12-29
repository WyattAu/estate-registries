#!/usr/bin/env python3
"""Registry validator — the build oracle (build.sh --check runs this).

Fails (exit 1) on: malformed estate.data envelopes, unknown classes/
statuses, missing evidence paths, unresolvable ontology homes, stale
aggregates (source newer than output), unresolvable EP references,
hash drift between repo skill and deployed fleet copy.
Warns only on: fleet-side artifacts not yet deployed (instructions
pointer, rendered skill copy) so build.sh works pre-sync.
"""
import hashlib
import json
import os
import re
import sys
from datetime import datetime

CI = "--ci" in sys.argv
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = ("estate.registries.incidents", "estate.registries.ontology",
         "estate.registries.kinds",
         "estate.registries.meta-graph", "estate.registries.lint-candidates",
         "estate.registries.dod", "estate.registries.lifecycle",
         "estate.registries.claims", "estate.registries.cost",
         "estate.registries.velocity", "estate.registries.debt-worklist",
         "estate.registries.ideas",
         "estate.registries.task-queue",
         "estate.docs.index")
CLASSES = ("config-single-source", "tooling-reality", "fleet-sync", "target-hygiene",
           "state-envelope", "security", "gate-integrity")
STATUSES = ("ok", "ambiguous")
ENVELOPES = ("incidents/aggregate.json", "ontology/terms.json",
             "graph/estate.meta.graph.json", "lint/candidates.json",
             "kinds/registry.json")
SOURCES = {"incidents/aggregate.json": "tools/mk_incidents.py",
           "ontology/terms.json": "tools/mk_ontology.py",
           "kinds/registry.json": "tools/mk_kinds.py",
           "dod/registry.json": "tools/mk_dod.py",
           "lifecycle/registry.json": "tools/mk_lifecycle.py",
           "claims/registry.json": "tools/mk_claims.py",
           "cost/cost-model.json": "tools/mk_cost.py",
           "velocity/report.json": "tools/mk_velocity.py",
           "worklists/coverage-debt.json": "tools/mk_debt.py",
           "ideas/registry.json": "tools/mk_ideas.py",
           "worklists/task-queue.json": "tools/mk_taskqueue.py",
           "worklists/task-queue.json": "tools/mk_taskqueue.py",
           "docs/index.json": "tools/mk_docs.py"}
MT = os.path.getmtime
fails, warns = [], []


def fail(msg):
    fails.append(msg)


def warn(msg):
    warns.append(msg)


def check_envelope(rel):
    path = os.path.join(REPO, rel)
    if not os.path.isfile(path):
        if rel.endswith("lint-candidates") or "candidates" in rel:
            warn("candidates queue not generated yet: %s" % rel)
            return None
        fail("missing envelope: %s" % rel)
        return None
    with open(path) as f:
        try:
            agg = json.load(f)
        except json.JSONDecodeError as e:
            fail("%s: not JSON (%s)" % (rel, e))
            return None
    if agg.get("fmt") != "estate.data":
        fail("%s: fmt != estate.data" % rel)
    if agg.get("ver") != 1:
        fail("%s: ver != 1" % rel)
    if agg.get("kind") not in KINDS:
        fail("%s: unknown kind %r" % (rel, agg.get("kind")))
    ts = agg.get("updated_at", "")
    try:
        datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        fail("%s: bad updated_at %r" % (rel, ts))
    return agg


def check_incidents(agg):
    if agg is None:
        return
    for rec in agg["data"]["records"]:
        if rec["klass"] not in CLASSES:
            fail("incident %s: unknown class %s" % (rec["id"], rec["klass"]))
        if not rec["invariant"].startswith("inv-"):
            fail("incident %s: invariant not inv-* (%s)" % (rec["id"], rec["invariant"]))
        for ev in rec["evidence"]:
            if CI:
                continue  # evidence lives on the workstation, not on CI
            path, _, line = ev.partition(":")
            path = os.path.expanduser(path)
            if not os.path.isfile(path):
                fail("incident %s: evidence missing: %s" % (rec["id"], ev))
            elif line and not line.isdigit():
                fail("incident %s: evidence line not numeric: %s" % (rec["id"], ev))
            elif line:
                with open(path, errors="replace") as f:
                    if sum(1 for _ in f) < int(line):
                        fail("incident %s: evidence line beyond EOF: %s" % (rec["id"], ev))


def check_ontology(agg):
    if agg is None:
        return
    for term in agg["data"]["terms"]:
        if not CI:
            home = os.path.expanduser(term["home"])
            if not os.path.isfile(home):
                fail("term %r: home missing: %s" % (term["term"], term["home"]))
        if term["status"] not in STATUSES:
            fail("term %r: unknown status %s" % (term["term"], term["status"]))


def check_invariants(agg):
    """EP-4: every incident invariant must be registered in the policy."""
    if agg is None:
        return
    with open(os.path.join(REPO, "policy", "EXTRACTION-POLICY.md")) as f:
        policy = f.read()
    registered = set(re.findall(r"^\| `(inv-[a-z-]+)` \|", policy, re.M))
    for rec in agg["data"]["records"]:
        if rec["invariant"] not in registered:
            fail("incident %s: unregistered invariant %s (EP-4)"
                 % (rec["id"], rec["invariant"]))


def check_lifecycle(agg):
    if agg is None:
        return
    for entry in agg["data"]["entries"]:
        if CI:
            continue  # lifecycle evidence lives on the workstation
        for ev in entry["evidence"]:
            path, _, _line = ev.partition(":")
            if not os.path.isfile(os.path.expanduser(path)):
                fail("lifecycle %s: evidence missing: %s" % (entry["id"], ev))


def check_staleness():
    if CI:
        return  # fresh checkout mtimes are meaningless; staleness is a local gate
    for out, src in SOURCES.items():
        po, ps = os.path.join(REPO, out), os.path.join(REPO, src)
        if os.path.isfile(po) and os.path.isfile(ps) and MT(po) < MT(ps):
            fail("%s is stale (source %s newer) — run ./build.sh" % (out, src))


def check_ep_refs():
    with open(os.path.join(REPO, "policy", "EXTRACTION-POLICY.md")) as f:
        policy = f.read()
    defined = set(re.findall(r"^## (EP-\d+)", policy, re.M))
    for root, _, files in os.walk(os.path.join(REPO, "lint")):
        for name in files:
            with open(os.path.join(root, name), errors="replace") as f:
                for ref in set(re.findall(r"EP-\d+", f.read())):
                    if ref not in defined:
                        fail("%s cites undefined %s" % (name, ref))


def check_skill_copy():
    src = os.path.join(REPO, "skills", "estate-registries", "SKILL.md")
    rendered = os.path.expanduser("~/.agents/skills/estate-registries/SKILL.md")
    dot_agents = os.path.expanduser("~/.local/share/chezmoi/dot_agents/skills/estate-registries/SKILL.md")
    if not os.path.isfile(rendered):
        warn("fleet skill copy not deployed yet (~/.agents/skills/estate-registries)")
    elif os.path.isfile(dot_agents):
        h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h(src) != h(dot_agents):
            fail("SKILL.md hash drift: repo vs chezmoi dot_agents copy — sync the copy")
        if h(rendered) != h(dot_agents):
            warn("rendered ~/.agents skill copy stale vs chezmoi source — run chezmoi apply")


def check_pointer():
    p = os.path.expanduser("~/.config/opencode/instructions/estate-registries.md")
    if not os.path.isfile(p):
        warn("L0 pointer not deployed yet (~/.config/opencode/instructions/estate-registries.md)")


def main():
    check_ep_refs()
    check_incidents(check_envelope("incidents/aggregate.json"))
    check_invariants(check_envelope("incidents/aggregate.json"))
    check_ontology(check_envelope("ontology/terms.json"))
    check_envelope("graph/estate.meta.graph.json")
    check_envelope("docs/index.json")
    check_envelope("lint/candidates.json")
    check_lifecycle(check_envelope("lifecycle/registry.json"))
    check_envelope("dod/registry.json")
    check_staleness()
    if not CI:
        check_skill_copy()
        check_pointer()
    for w in warns:
        print("warn: %s" % w)
    if fails:
        for f_ in fails:
            print("FAIL: %s" % f_)
        return 1
    print("registries: ok (%d incidents, %d terms, envelopes valid)" % (
        json.load(open(os.path.join(REPO, "incidents/aggregate.json")))["data"]["count"],
        json.load(open(os.path.join(REPO, "ontology/terms.json")))["data"]["count"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
