"""Shared helpers for estate metrics collectors.

Every collector emits an estate.data v1 envelope (see the estate data
standard). Determinism rules: payload keys are sorted, JSON is written
with sorted keys and a trailing newline, and every timestamp comes from
an injectable clock (--now) so fixture tests compare exactly.
"""

from __future__ import annotations

import datetime
import json
import os
import tempfile

FMT = "estate.data"
VER = 1
KIND_PREFIX = "estate.metrics"


def now_iso(fixed: str | None = None) -> str:
    """RFC3339 UTC timestamp, or the injected value (tests pass --now)."""
    if fixed:
        return fixed
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def envelope(family: str, data: dict, at: str | None = None) -> dict:
    return {
        "fmt": FMT,
        "ver": VER,
        "kind": f"{KIND_PREFIX}.{family}",
        "updated_at": now_iso(at),
        "data": data,
    }


def metric(
    name: str, value, unit: str, label: str, source: str
) -> dict:
    """One metric row. label is the honesty label: measured, sampled,
    build-only or estimated. A metric without a source is rejected."""
    if label not in {"measured", "sampled", "build-only", "estimated"}:
        raise ValueError(f"invalid honesty label: {label!r}")
    if not source:
        raise ValueError(f"metric {name!r} has no source")
    return {"name": name, "value": value, "unit": unit, "label": label, "source": source}


def dumps(env: dict) -> str:
    return json.dumps(env, indent=2, sort_keys=True) + "\n"


def write(path: str, env: dict) -> None:
    """Atomic write (tmp + rename), per the estate data standard."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path) or ".", prefix=".metrics-")
    try:
        with os.fdopen(fd, "w") as fh:
            fh.write(dumps(env))
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def read(path: str) -> dict:
    with open(path) as fh:
        env = json.load(fh)
    if env.get("fmt") != FMT or env.get("ver") != VER:
        raise ValueError(f"{path}: not an estate.data v1 envelope")
    return env
