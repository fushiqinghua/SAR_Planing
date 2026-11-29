"""Run the frozen four-arm H4 follow-up in single-threaded serial child workers."""
from __future__ import annotations

import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter, sleep
import traceback
from unittest.mock import patch
from xml.etree import ElementTree

import psutil

import check_fixed
import stall_solver as stall
import study_protocol as study
from h4_protocol import checked_file, digest, read, save, task_id

h4 = study.h4

TESTS = (
    "outputs/h4_stagnation_30s/test_stall.py",
    "outputs/p2_h3_gated_30s/test_gated_solver.py",
    "tests/test_physical_model.py", "tests/test_physical_search.py",
    "tests/test_physical_refinement.py", "tests/test_physical_rolling.py",
    "tests/test_h4_execution.py",
)


def validate(out):
    destination = out / "validation"
    destination.mkdir(parents=True, exist_ok=False)
    before, environment = study.sources(), h4.legacy.environment()
    argv = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
            "--junitxml", str(destination/"pytest.xml"), *TESTS]
    scratch = os.environ.get("ASAR_STALL_PYTEST_PARENT")
    if scratch:
        argv.extend(["--basetemp",str(Path(scratch).resolve(strict=True)/"toy")])
    save(destination/"command.json",dict(argv=argv,cwd=str(study.ROOT)))
    with ((destination/"stdout.log").open("xb") as stdout,
          (destination/"stderr.log").open("xb") as stderr):
        run = subprocess.run(argv,cwd=study.ROOT,env=h4.worker_env(),stdout=stdout,stderr=stderr)
    path=destination/"pytest.xml"
    cases=ElementTree.parse(path).findall(".//testcase") if path.exists() else []
    bad=sum(any(row.find(tag) is not None for tag in ("failure","error","skipped")) for row in cases)
    valid=bool(cases) and not bad and run.returncode==0 and study.sources()==before
    files={f.name:digest(f) for f in destination.iterdir() if f.is_file()}
    save(destination/"validation.json",dict(
        status="passed" if valid else "blocked", test_count=len(cases), bad=bad, returncode=run.returncode,
        sources=before,environment=environment,files=files,
    ))
    print((destination/"stdout.log").read_text(encoding="utf-8"),end="",flush=True)
    if not valid:
        raise ValueError("Toy and Oracle gate blocked; preserve validation logs")


def check_stall(task, result):
    phase,=result["raw"]["phases"]
    inner=phase["inner"]
    diagnostics=inner["diagnostics"]
    detail=diagnostics.get("stagnation")
    if task["method"]!="Stall":
        if detail is not None:
            raise ValueError("Frozen control saw Stall instrumentation")
        return
    if not detail or detail["configuration"]!=stall.settings() or detail["mode"]!="single_global":
        raise ValueError("Stall used an unregistered policy or changed the native queue")
    if (len(detail["checks"])>2 or len(detail["attempts"])>2
            or inner["peak_open"]>100000):
        raise ValueError("Stall exceeded the registered checkpoint or OPEN limit")
    earlier=set()
    by_time={row["checkpoint_s"]:row for row in detail["checks"]}
    for attempt in detail["attempts"]:
        matched=by_time[attempt["checkpoint_s"]]
        trigger=stall.trigger_reason(first_terminal=matched["first_native_terminal_s"],
                                     current_open=matched["open_count"],previous_open=matched["previous_open"],
                                     elapsed=matched["elapsed_s"],last_strict=matched["last_strict_s"])
        if (trigger is None or trigger!=matched["trigger"] or trigger!=attempt["trigger"]
                or len(attempt["shortlist"])>stall.ROOT_LIMIT):
            raise ValueError("Side work used a changed trigger or root limit")
        if trigger=="stalled_after_native_terminal":
            observations=len(inner["initial_score"]["survival"])-1
            if any(4*root["tick"]>=3*observations or tuple(root["path"]) in earlier
                   for root in attempt["shortlist"]):
                raise ValueError("Post-terminal shortlist used a tail or a previously tried prefix")
        earlier.update(tuple(row["path"]) for row in attempt["shortlist"])


def verify_result(result, task, original):
    valid=h4.verify_delivery(result,task,original,study.SOURCE)
    check_stall(task,result)
    return valid


def run_worker(out, identity):
    p,tasks,original=study.lock(out)
    study.fixed_gate(out)
    task,=(t for t in tasks if task_id(t)==identity)
    folder=out/"runs"/identity
    if (read(folder/"task.json")!=task or os.environ.get("ASAR_OFFLINE")!="1"
            or os.environ.get("PYTHONHASHSEED")!="0"
            or any(os.environ.get(k)!=v for k,v in p["config"]["threads"].items())):
        raise ValueError("The registered isolated child worker is required")
    result=dict(task=task,formal_optimality_certificate=False)
    try:
        started=perf_counter()
        problem,_,_,info=h4.load_h4_input(study.SOURCE,original["cases"][task["instance"]],"heading_square")
        ref=h4.reference_for(study.SOURCE,task,original)
        if problem.q!=.78 or problem.speed_m_s!=20:
            raise ValueError("Frozen original sensing or motion changed")
        result.update(inputs=info,input_load_s=perf_counter()-started,reference_sha256=study.object_digest(ref))
        h4.legacy.assert_local_project_modules()
        with patch.dict(h4.SOLVERS,Stall=stall.solve_stall):
            raw,wall,cpu=h4.solve_e30(problem,task,ref,p["config"])
        result.update(raw=raw,algorithm_wall_s=wall,algorithm_cpu_s=cpu)
        audit_started=perf_counter()
        phase,=raw["phases"]
        inner=phase["inner"]
        if raw["status"]!="completed" or raw["error"] is not None or inner is None or inner["error"] is not None:
            raise ValueError(f"Frozen solver failed: {raw['error']}")
        diagnostics=inner["diagnostics"]
        gate=diagnostics.get("stagnation") if task["method"]=="Stall" else diagnostics.get("gated")
        result["continuation_ancestors"]=h4.audit_continuation(problem,gate,inner)
        result["execution_audit"]=h4.legacy.audit_execution(problem,raw,ref,h4.TOL)
        core_source=gate["selected_source"] if gate else "core_solver"
        route=raw["waypoints"]
        result["delivery"]=dict(
            accepted=phase["accepted"],disposition=phase["reason"],acceptance_s=phase["acceptance_compute_s"],
            inner_return_s=phase["inner_return_compute_s"],fallback_s30=route==ref["waypoints"],
            inner_source=core_source,delivered_source=core_source if phase["accepted"] else "S30",
        )
        replay,scalar=h4.h3.dual_replay(problem,route,8)
        elapsed=max(wall,raw["wall_s"])
        result.update(physical_replay=replay,independent_replay=scalar,
                      status="valid" if elapsed<=task["seconds"] else "overbudget",
                      deadline_overshoot_s=max(0.,elapsed-task["seconds"]),audit_wall_s=perf_counter()-audit_started)
        verify_result(result,task,original)
        save(folder/"result.json",h4.legacy.failure_safe(result))
    except BaseException as exc:
        save(folder/"rejected_result.json",h4.legacy.failure_safe(dict(
            result=result,error=str(exc),error_type=type(exc).__name__,traceback=traceback.format_exc())))
        raise


def evidence(out):
    return {name:digest(out/name) for name in ("protocol.json","tasks.json","fixed_work.json")}


def saved_run(out, task, original):
    folder=out/"runs"/task_id(task)
    record=read(folder/"record.json")
    if (record["task"]!=task or record["frozen_evidence"]!=evidence(out)
            or read(folder/"task.json")!=task):
        raise ValueError(f"Saved trial identity or evidence differs: {folder}")
    for name,sha in record["files"].items():
        checked_file(folder,name,sha)
    if record["status"] in {"valid","overbudget"}:
        result=read(folder/"result.json")
        if record["returncode"]!=0 or record["watchdog"] is not None or record["peak_rss_bytes"]<=0:
            raise ValueError("Unsuccessful process supplied a recognized outcome")
        if verify_result(result,task,original)!=(record["status"]=="valid"):
            raise ValueError("Outer-budget validity label changed")
        return record,result
    if record["status"]!="failed":
        raise ValueError("Unknown trial status")
    return record,None


def launch(out,task,p,original):
    identity=task_id(task)
    folder=out/"runs"/identity
    if (folder/"record.json").exists():
        return saved_run(out,task,original)[0]
    if folder.exists():
        raise ValueError(f"Preserve interrupted trial without retry: {folder}")
    folder.mkdir(parents=True,exist_ok=False)
    save(folder/"task.json",task)
    args=[sys.executable,str(Path(__file__).resolve()),"_worker","--out",str(out),"--run-id",identity]
    baseline=evidence(out)
    watch=p["config"]["execution"]
    started=perf_counter()
    status,peak,reason,rc,error,interrupted="failed",0,None,None,None,False
    try:
        with ((folder/"stdout.log").open("xb") as stdout,(folder/"stderr.log").open("xb") as stderr,
              (folder/"rss.csv").open("x",newline="",encoding="ascii") as rss):
            samples=csv.writer(rss)
            samples.writerow(["elapsed_s","rss_bytes"])
            flags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0
            with subprocess.Popen(args,cwd=study.ROOT,env=h4.worker_env(),stdout=stdout,stderr=stderr,
                                  creationflags=flags) as child:
                proc=psutil.Process(child.pid)
                try:
                    while child.poll() is None:
                        elapsed=perf_counter()-started
                        try:
                            value=proc.memory_info().rss
                        except psutil.NoSuchProcess:
                            break
                        peak=max(peak,value)
                        samples.writerow((elapsed,value))
                        if peak>watch["rss_watchdog_bytes"]:
                            reason="rss_limit"
                        elif elapsed>task["seconds"]+watch["process_grace_seconds"]:
                            reason="process_watchdog"
                        if reason:
                            break
                        sleep(p["config"]["sample_interval_s"])
                finally:
                    if child.poll() is None:
                        child.kill()
                    rc=child.wait()
        if rc or reason or not peak or baseline!=evidence(out):
            rejection=folder/"rejected_result.json"
            raise ValueError(read(rejection)["error"] if rejection.is_file() else "Worker failed or evidence changed")
        result=read(folder/"result.json")
        status="valid" if verify_result(result,task,original) else "overbudget"
    except BaseException as exc:
        interrupted=isinstance(exc,KeyboardInterrupt)
        error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
    payload=dict(status=status,watchdog=reason,error=error,returncode=rc,peak_rss_bytes=peak,task=task,
                 command=args,process_wall_s=perf_counter()-started,frozen_evidence=baseline,
                 files={path.name:digest(path) for path in sorted(folder.iterdir()) if path.is_file()})
    save(folder/"record.json",payload)
    if interrupted:
        raise KeyboardInterrupt
    return payload


def run(out):
    with h4.legacy.exclusive_run(out):
        p,tasks,original=study.lock(out,full=True)
        study.fixed_gate(out)
        bad=0
        for index,task in enumerate(tasks,start=1):
            record=launch(out,task,p,original)
            bad+=record["status"]!="valid"
            print(f"{index}/{len(tasks)} {task_id(task)} {record['status']}",flush=True)
        study.lock(out,full=True)
        study.fixed_gate(out)
        if bad:
            raise ValueError(f"{bad} invalid attempts preserved")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=("validate","freeze","fixed","run","_worker"))
    parser.add_argument("--out",type=Path,default=study.DEFAULT_OUT)
    parser.add_argument("--run-id")
    args=parser.parse_args()
    out=args.out.resolve()
    if args.command=="_worker":
        run_worker(out,args.run_id)
    else:
        {"validate":validate,"freeze":study.freeze,"fixed":check_fixed.run,"run":run}[args.command](out)


if __name__=="__main__":
    main()
