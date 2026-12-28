"""Recompute the tables from the spike's raw integer nanosecond observations."""

import csv
import gzip
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

root = Path(__file__).resolve().parent
median = statistics.median


def source(name):
    p = root / (name + ".jsonl")
    stream = open(p) if p.exists() else gzip.open(str(p) + ".gz", "rt")
    with stream:
        for line in stream:
            yield json.loads(line)


def write(name, fields, rows):
    with (root / (name + ".csv")).open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(fields.split())
        out.writerows(rows)


def ms(x):
    return round(x / 1e6, 3)


def distribution(v):
    return [ms(median(v)), ms(sorted(v)[math.ceil(len(v) * 0.95) - 1]), ms(max(v))]


def stats(pairs):
    assert set(pairs) == set(range(80))
    cal = [pairs[i] for i in range(60)]
    check = [pairs[i] for i in range(60, 80)]
    upper = sorted(cal)[57]
    return [
        *distribution(cal),
        ms(upper),
        ms(median(check)),
        sum(t > upper for t in check),
        ms(max(check)),
    ]


fields = (
    "median_ms p95_ms max_ms review_ms check_median_ms check_above_of_20 check_max_ms"
)


def family(cmd):
    if cmd == "check-ref-format":
        return "name validation"
    if cmd in ("rev-parse ref", "symbolic-ref", "show-ref", "symbolic-ref HEAD"):
        return "live refs"
    if cmd in ("rev-parse tree", "cat-file -t"):
        return "commit and tree identity"
    if cmd == "merge-base":
        return "ancestry"
    if cmd in ("ls-tree", "cat-file --batch"):
        return "paths and contents"
    assert cmd.startswith("rev-parse --"), cmd
    return "repository and worktree"


def reads():
    times = defaultdict(dict)
    shape = {}
    commands = defaultdict(list)
    trace = defaultdict(list)
    hashes = defaultdict(set)
    counts = Counter()
    for i, route, build, mode, total, digest, calls in source("reads"):
        hashes[route].add(digest)
        key = (route, build)
        counts[key, mode] += 1
        if mode == "bare":
            assert not calls
            trace[key + ("bare_cli",)].append(total)
            continue
        signature = [c[:4] + [c[5]] for c in calls]
        assert shape.setdefault(key, signature) == signature
        wall = sum(c[6] for c in calls)
        assert 0 < wall < total
        if mode == "trace":
            internal = sum(c[7] for c in calls)
            for what, t in [
                ("trace_git", wall),
                ("trace_internal", internal),
                ("trace_outside", wall - internal),
            ]:
                trace[key + (what,)].append(t)
            for cmd, stage, rc, ib, ob, n, ns, inside in calls:
                commands[cmd, "trace"].append((ns, inside))
            continue
        if mode == "warm":
            continue
        assert mode in ("calibration", "holdout")
        index = i if mode == "calibration" else i + 60
        for kind, t in [
            ("cli", total),
            ("direct Git", wall),
            ("outside Git", total - wall),
        ]:
            times[key + ("route", kind, len(calls) if kind != "outside Git" else 0)][
                index
            ] = t
        for group, selector in [
            ("subsystem", lambda c: family(c[0])),
            ("phase", lambda c: c[1]),
            ("command", lambda c: c[0]),
        ]:
            buckets = defaultdict(list)
            for c in calls:
                buckets[selector(c)].append(c[6])
            assert sum(map(sum, buckets.values())) == wall
            for name, part in buckets.items():
                times[key + (group, name, len(part))][index] = sum(part)
        if mode == "calibration":
            for c in calls:
                commands[c[0], "calibration"].append(c[6])
    assert len(shape) == 8 and all(len(s) == 1 for s in hashes.values())
    for key in shape:
        for mode, n in [
            ("warm", 1),
            ("calibration", 60),
            ("holdout", 20),
            ("trace", 10),
            ("bare", 5),
        ]:
            assert counts[key, mode] == n
    write(
        "reads",
        "fixture build group name calls " + fields,
        [(*k, *stats(v)) for k, v in sorted(times.items())],
    )
    write(
        "diagnostics",
        "fixture build series samples median_ms p95_ms max_ms",
        [(*k, len(v), *distribution(v)) for k, v in sorted(trace.items())],
    )
    table = []
    for cmd in sorted({k[0] for k in commands}):
        cal = commands[cmd, "calibration"]
        rows = commands[cmd, "trace"]
        table.append(
            [
                cmd,
                family(cmd),
                len(cal),
                *distribution(cal),
                len(rows),
                ms(median(a for a, b in rows)),
                ms(median(b for a, b in rows)),
                ms(median(a - b for a, b in rows)),
            ]
        )
    write(
        "commands",
        "command subsystem direct_samples median_ms p95_ms max_ms traced_samples traced_wall_ms traced_internal_ms traced_outside_ms",
        table,
    )
    print(
        "Read signatures verified. Calibration direct launches",
        sum(len(v) for k, v in commands.items() if k[1] == "calibration"),
    )
    print(
        "Scored CLI count",
        sum(v for k, v in counts.items() if k[1] in ("calibration", "holdout")),
    )


mapping = {
    "test_git_read_adapter_returns_pinned_binary_bytes_and_missing_paths": "G01",
    "test_git_ref_transaction_preserves_linked_checkout_index_and_dirty_file": "G02",
    "test_native_remote_observes_exact_ref_without_local_writes": "G03",
    "test_native_remote_fetch_keeps_candidate_private": "G03",
    "test_git_patch_adapter_preserves_exact_bytes_and_foreign_checkout": "G04",
    "test_native_pinned_git_reads_exact_bytes": "G05",
    "test_native_receipt_git_leased_file_push": "G06",
    "test_native_tia_git_adapter_reads_one_seeded_endpoint": "G07",
    "test_selected_runtime_reads_exact_path_mode_and_bytes": "G08",
    "test_trusted_git_reads_exact_bytes_and_ignores_ambient_runtime": "G09",
    "test_native_remote_publishes_with_exact_lease": "G11",
    "test_native_remote_rejects_stale_lease_and_reads_exact_winner": "G11",
    "test_hook_chain": "R02",
}


def adapters():
    counters = Counter()
    times = defaultdict(dict)
    diag = defaultdict(list)
    tests = defaultdict(set)
    seq = {}
    internal_calls = defaultdict(list)
    group_tests = defaultdict(set)
    for n, group, data in source("adapters"):
        assert data["status"] == 0
        counters[n, group] += 1
        grouped = defaultdict(list)
        for node, when, status, duration in data["tests"]:
            assert status == "passed"
            if when == "call":
                tests[n].add(node)
                group_tests[group].add(node)
        for entry in data["calls"]:
            node, phase, cmd, exe, ns, code, *more = entry
            w = mapping[node]
            grouped[w].append(entry)
            assert cmd != "other"
        for w, entries in grouped.items():
            signature = [c[:4] + [c[5]] for c in entries]
            assert seq.setdefault(w, signature) == signature, (w, seq[w], signature)
            total = sum(c[4] for c in entries)
            if n < -1:
                if all(len(c) == 8 and c[6] is not None for c in entries):
                    for i, c in enumerate(entries):
                        internal_calls[w, i + 1, c[2]].append(c[6])
                    diag[w].append(
                        (total, sum(c[6] for c in entries), sum(c[7] for c in entries))
                    )
                continue
            if n == -1:
                continue
            times[w, "all", "total", len(entries)][n] = total
            for i, (node, phase, cmd, exe, ns, code) in enumerate(entries):
                times[w, phase, f"{i + 1} {cmd} [{code}]", 1][n] = ns
            for phase in set(e[1] for e in entries):
                spans = [c[4] for c in entries if c[1] == phase]
                times[w, phase, "subtotal", len(spans)][n] = sum(spans)
    assert set(seq) == set(mapping.values())
    for n in range(-11, 80):
        assert all(counters[n, g] == 1 for g in ("core", "usage", "tools"))
        assert tests[n] == tests[0] and set(mapping) <= tests[n]
    print(
        "Tests per adapter round:",
        len(tests[0]),
        "direct launches:",
        sum(map(len, seq.values())),
    )
    write(
        "adapters",
        "witness phase operation calls " + fields,
        [(*key, *stats(samples)) for key, samples in sorted(times.items())],
    )
    assert set(diag) == set(seq) and all(len(v) == 10 for v in diag.values())
    write(
        "adapter-internal",
        "witness position command samples internal_median_ms internal_p95_ms internal_max_ms",
        [(*key, len(v), *distribution(v)) for key, v in sorted(internal_calls.items())],
    )
    write(
        "adapter-trace",
        "witness matched_rounds median_wall_ms median_internal_ms median_outside_ms min_events max_events",
        [
            [
                w,
                len(v),
                ms(median(a for a, b, c in v)),
                ms(median(b for a, b, c in v)),
                ms(median(a - b for a, b, c in v)),
                min(c for a, b, c in v),
                max(c for a, b, c in v),
            ]
            for w, v in sorted(diag.items())
        ],
    )
    write(
        "sequence",
        "witness position node phase command executable exit",
        [
            (w, i + 1, *item)
            for w, rows in sorted(seq.items())
            for i, item in enumerate(rows)
        ],
    )

    validation = []
    for series in ("adapters", "repeat"):
        counts = Counter()
        repeats = defaultdict(dict)
        for i, group, data in source(series):
            if series == "adapters" and i < 60:
                continue
            assert data["status"] == 0 and all(
                status == "passed" for _, _, status, _ in data["tests"]
            )
            assert {
                node for node, phase, _, _ in data["tests"] if phase == "call"
            } == group_tests[group]
            counts[i, group] += 1
            grouped = defaultdict(list)
            for entry in data["calls"]:
                grouped[mapping[entry[0]]].append(entry)
            for w, entries in grouped.items():
                assert [c[:4] + [c[5]] for c in entries] == seq[w]
                assert i not in repeats[w]
                repeats[w][i] = sum(e[4] for e in entries)
        expected = range(60, 80) if series == "adapters" else range(-1, 20)
        assert counts == Counter(
            (i, g) for i in expected for g in ("core", "usage", "tools")
        )
        assert set(repeats) == set(seq)
        for w in sorted(repeats):
            assert set(repeats[w]) == set(expected)
            original = times[w, "all", "total", len(seq[w])]
            limit = sorted(original[i] for i in range(60))[57]
            values = {i: t for i, t in repeats[w].items() if i >= 0}
            above = [i for i, t in values.items() if t > limit]
            validation.append(
                [
                    w,
                    series,
                    ms(limit),
                    *distribution(list(values.values())),
                    len(above),
                    " ".join(map(str, above)),
                ]
            )
    write(
        "validation",
        "witness series original_limit_ms median_ms p95_ms max_ms above_of_20 rounds_above",
        sorted(validation),
    )


def scale():
    times = defaultdict(dict)
    diag = defaultdict(list)
    for n, size, total, calls in source("scale"):
        assert len(calls) == size + 6
        assert [row[0] for row in calls] == ["read-tree"] + ["hash-object"] * size + [
            "update-index",
            "write-tree",
            "diff-tree",
            "cat-file",
            "commit-tree",
        ]
        direct = sum(c[3] for c in calls)
        assert direct <= total
        if n < -1:
            diag[size].append(sum(c[4] for c in calls))
            continue
        if n == -1:
            continue
        times[size, "total", len(calls)][n] = direct
        times[size, "method", len(calls)][n] = total
        for command in set(c[0] for c in calls):
            group = [c[3] for c in calls if c[0] == command]
            times[size, command, len(group)][n] = sum(group)
    assert sorted(diag) == [1, 5, 9, 10, 14, 15, 20] and all(
        len(v) == 10 for v in diag.values()
    )
    write(
        "scale",
        "files command calls " + fields + " trace_internal_total_ms",
        [
            (
                *key,
                *stats(values),
                ms(median(diag[key[0]])) if key[1] == "total" else "",
            )
            for key, values in sorted(times.items())
        ],
    )


def launch():
    times = defaultdict(dict)
    diag = defaultdict(list)
    for i, path, version, wall, inside in source("launch"):
        if i >= 0:
            times[path, version][i] = wall
        elif inside is not None:
            diag[path].append(inside)
    write(
        "launch",
        "path version " + fields + " trace_internal_ms",
        [
            (*key, *stats(v), ms(median(diag[key[0]])) if diag[key[0]] else "")
            for key, v in sorted(times.items())
        ],
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    for name, digest in json.loads((root / "environment.json").read_text())[
        "raw_sha256"
    ].items():
        assert not (root / name).exists()
        assert (
            hashlib.sha256(
                gzip.decompress((root / (name + ".gz")).read_bytes())
            ).hexdigest()
            == digest
        ), name
    reads()
    adapters()
    scale()
    launch()
