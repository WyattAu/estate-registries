# tools/metrics

Phase 0 pilot of the estate metrics registry (design:
`docs/estate-metrics/`, decision: `adr/0003-estate-metrics-registry.md`).

## Usage

Collect one repo (network, gh and cargo audit required):

```
python3 collect_all.py --repo ~/dev/src/github.com/WyattAu/fetch-kit \
    --slug WyattAu/fetch-kit -o .estate/metrics/snapshot.json
```

Render the managed README block:

```
python3 gen_readme.py README.md --snapshot .estate/metrics/snapshot.json
python3 gen_readme.py README.md --snapshot .estate/metrics/snapshot.json --check
```

## Files

| File | Purpose |
|---|---|
| `estate_metrics.py` | Envelope helpers (estate.data v1), metric records, atomic write |
| `collect_cargo.py` | crates.io version/downloads, workspace crate count |
| `collect_ci.py` | CI pass rate over a window, last failure |
| `collect_security.py` | Open advisories via cargo audit |
| `collect_all.py` | Merge families into one snapshot envelope |
| `gen_readme.py` | Managed-block renderer with --check and publication policy |
| `tests/` | Fixture tests (no network): recorded input, exact envelope out |

## Rules

- Collectors degrade loudly: upstream failure is `status: "error"`, never a zero.
- Every metric carries an honesty label and a source.
- Fixture tests run in `./build.sh --check`; keep them deterministic
  (inject `--now`, replay recorded upstream responses).
