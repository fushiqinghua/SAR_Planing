"""Validate the new H4 evidence reader using an existing seen H3 record."""
from pathlib import Path
import sys

from h4_protocol import H3, H3_GATED, REGISTRY, read, save
import run_eight_neighbor_h4 as run

study = read(H3_GATED / "results/local_r1/protocol.json")
record = read(H3_GATED / "results/local_r1/runs/s4601_r0_Gated/result.json")
case = study["reference"]["4601"]["case"]
s30 = study["reference"]["4601"]["S30"]
case_id = case["case"]["id"]
task = dict(instance=case_id, stage="ABL", method="FullGated", seconds=30, connectivity=8,
            particle_sha256=case["input_sha256"], manifest_sha256=case["manifest_sha256"])
p = dict(cases={case_id: case}, references={case_id: s30}, config=run.configuration(read(REGISTRY)))
payload = dict(record, raw=record["outer"], physical_replay=record["replay"], task=task,
               reference_sha256=run.legacy.object_digest(s30))
assert run.verify_delivery(payload, task, p, H3)
model, *_ = run.h3.load_h3_input(H3, case["case"], case["h3_evidence"], "heading_square")
inner = record["inner"]
replay, scalar = run.h3.dual_replay(model, record["replay"]["waypoints"], 8)
run.compare_scores(replay, record["replay"])
run.compare_scores(scalar, record["independent_replay"])
roots = run.audit_continuation(model, inner["diagnostics"]["gated"], inner)
save(Path(sys.argv[1]), dict(status="passed", source="archived_seen_h3_only", solver_calls=0, J=replay["J"],
                            Pd=replay["pd_final"], continuation_ancestors=roots))
print("Archived H3 wave telemetry and both route replays verified through the H4 evidence reader.", flush=True)
