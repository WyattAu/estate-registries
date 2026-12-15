# estate-registries — agent rules

1. Generated files (`incidents/aggregate.json`, `ontology/terms.json`,
   `ontology/terms.md`, `graph/estate.meta.graph.json`,
   `lint/candidates.json`) are build products. Edit the generators in
   `tools/`, never the outputs.
2. `./build.sh --check` is the oracle. If it fails: run `./build.sh`,
   inspect the diff, fix the generator — do not hand-patch outputs.
3. Policy changes (EP-*) require an ADR in this repo. Heuristic numbers
   in EP-3 are axioms: cite lint or incident data in the ADR.
4. New incidents go through `tools/mk_incidents.py` data + evidence
   `file:line` that exists at validation time. No prose lessons in
   AGENTS.md files (EP-5).
5. This dev tree flaps (btrfs): verify writes immediately after writing,
   and commit + push without parking.
6. Concurrent sessions (the norm, observed 2026-12-15): `git pull
   --rebase --autostash` before every push; append new `INCIDENTS`
   entries at the END of the list (the generator sorts by id, so order
   is irrelevant and rebases stay trivial); on conflict in generated
   files, never hand-resolve — rerun `./build.sh`, the regeneration IS
   the resolution.
