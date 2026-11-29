"""Check the archived H4/ablation records and print matched mechanism metrics."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import subprocess
import sys
from statistics import median

import h4_protocol as p

formal = p.DEFAULT_OUT
ablation = p.ABLATION_OUT
result = {}
raw_counts = {}
for out, expected in ((formal, 120), (ablation, 75)):
    protocol = p.read(out / "protocol.json")
    p.verify_files(p.ROOT, protocol["sources"])
    report_dir = sorted((out / "reports").glob("*/summary.json"))[-1].parent
    summary = p.read(report_dir / "summary.json")
    assert summary["protocol_sha256"] == p.digest(out / "protocol.json")
    p.verify_files(report_dir, summary["report_files"])
    tasks = p.read(p.checked_file(out, "tasks.json", protocol["tasks_sha256"]))
    run_ids = {p.task_id(row) for stage in tasks.values() for row in stage}
    seen = {path.name for path in (out / "runs").iterdir() if path.is_dir()}
    assert run_ids == seen and len(seen) == expected
    counts = Counter()
    for name in seen:
        folder = out / "runs" / name
        record = p.read(folder / "record.json")
        assert p.task_id(record["task"]) == name
        p.verify_files(folder, record["files"])
        counts[record["status"]] += 1
    with (report_dir / "runs.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == expected and {row["run_id"] for row in rows} == seen
    assert all(row["eligible"] == "True" and row["replay"] == "fresh_original_and_independent_agree" for row in rows)
    assert counts == {"valid": expected}
    key = "ablation" if out == ablation else "formal"
    result[key] = dict(raw_verified=dict(counts), decision=summary["decision"],
                       report=str(report_dir), protocol_sha256=summary["protocol_sha256"],
                       report_sha256=p.digest(report_dir / "REPORT.md"),
                       max_algorithm_wall_s=max(float(row["algorithm_wall_s"]) for row in rows),
                       replay_verified_from_reloaded_model=len(rows))
    if out != ablation:
        selected = [row for row in rows if row.get("delivered_source") == "bounded_completion"]
        result[key]["rescue_delivery_runs"] = [
            {k: row[k] for k in ("seed", "method", "repetition", "J", "Pd", "route_sha256", "acceptance_s")}
            for row in selected
        ]
    else:
        by = defaultdict(list)
        for row in rows:
            by[row["seed"], row["method"]].append(row)
        mechanisms = {}
        for (seed, arm), group in sorted(by.items()):
            paired = sorted(group, key=lambda row: (float(row["J"]), int(row["repetition"])))[1]
            vals = dict(J=float(paired["J"]), Pd=float(paired["Pd"]),
                        RSS_MiB=median(int(row["peak_rss_bytes"]) for row in group) / 2**20,
                        peak_OPEN=median(int(row["peak_open"]) for row in group),
                        outer_s=median(float(row["algorithm_wall_s"]) for row in group),
                        waves=[int(row["gate_waves"]) for row in group],
                        delivered_sources=dict(Counter(row["delivered_source"] for row in group)),
                        route_sha256s=sorted({row["route_sha256"] for row in group}))
            mechanisms.setdefault(seed, {})[arm] = vals
        result[key]["mechanisms"] = mechanisms
        for seed, methods in mechanisms.items():
            for arm, values in methods.items():
                print(seed, arm, f"J={values['J']:.9f}", f"Pd={values['Pd']:.8%}",
                      f"RSS={values['RSS_MiB']:.2f}", "OPEN=" + str(values["peak_OPEN"]),
                      values["delivered_sources"])

historical = p.historical_source_inventory()
result["historical_h3_sources_verified"] = len(historical)
result["recorded_git_head"] = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=p.ROOT, text=True).strip()
result["tracked_changes"] = subprocess.check_output(["git", "diff", "--name-only", "HEAD"], cwd=p.ROOT, text=True).splitlines()
assert not result["tracked_changes"], result["tracked_changes"]
result["original_methods"] = p.read(p.REGISTRY)["protected_git_blobs"]
p.save(Path(sys.argv[1]), result)
print(f"Archive integrity passed: 120 H4, 75 ablation, {len(historical)} frozen historical source files.", flush=True)
