#!/usr/bin/env python3
"""AVFIX fleet live-report table — all RUNNING tiles with live progress + resume.

Usage (on the Newton login node, sh25 conda python):  python3 live_table.py <config.json>
  config = {"REANA": "/lustre/arm2arm/ipython/SH2025/reana",
            "waves": [{"head": 534434, "tasks": 154, "label": "hmemt big",
                       "list": "av940_hmemt_ids.txt"}, ...]}
Outputs: /tmp/live_table.json + stdout table (tile-sorted, resume shown).
Deploy base64-inline over ssh; pull the CSV back via the base64 relay pattern.
"""
import json, os, re, subprocess, glob, sys

CFG = json.load(open(sys.argv[1] if len(sys.argv) > 1 else
                     "avfix_live_table_config.json"))
REANA = CFG["REANA"]
LOGS = os.path.join(REANA, "logs")


def sacct_running(jids):
    """RUNNING tasks -> {(head, task): state}. Default output is pipe-delimited;
    the ArrayTaskId format column is EMPTY in this Slurm build, so the task
    index is parsed from the JobID suffix 'head_task'. Skip '.' substeps."""
    out = subprocess.run(["sacct", "-P", "-j", ",".join(jids), "--noheader"],
                         capture_output=True, text=True, timeout=120).stdout
    run = {}
    for ln in out.splitlines():
        f = [x.strip() for x in ln.split("|")]
        if len(f) < 6 or "." in f[0]:  # 534434.batch / 534434.extern substeps
            continue
        m = re.match(r"^(\d+)_(\d+)$", f[0])
        if m and f[5].upper() == "RUNNING":
            run[(int(m.group(1)), int(m.group(2)))] = f[5]
    return run


def parse_log(path):
    """Last progress line + resume line from a v4 live-report log."""
    try:
        tail = subprocess.run(["tail", "-n", "4000", path], capture_output=True,
                              text=True, timeout=60).stdout
    except Exception:
        return {}
    d = {}
    m = re.search(r"RESTART/RESUME: (\d+) stars already done.*?(\d+) remaining",
                  tail)
    if m:
        d["resumed"] = int(m.group(1))
    prog = []
    for m2 in re.finditer(
            r"\[(\d+)/(\d+)\][^|]*\|\s*(\d+) OK,\s*(\d+) Fail[^|]*\|[^|]*\|\s*([\d.]+)s/star[^|]*\|\s*ETA:\s*(\S+)",
            tail):
        prog.append((int(m2.group(1)), int(m2.group(2)), int(m2.group(3)),
                     int(m2.group(4)), m2.group(5), m2.group(6)))
    if prog:
        a = prog[-1]
        d.update(done=a[0], total=a[1], ok=a[2], fail=a[3],
                 avg_s=a[4], eta=a[5])
    return d


def main():
    run = sacct_running([str(w["head"]) for w in CFG["waves"]])
    rows = []
    for w in CFG["waves"]:
        head = w["head"]
        ids = [l.strip() for l in
               open(os.path.join(REANA, w["list"])) if l.strip()]
        for task in range(w.get("tasks", 1)):
            if (head, task) not in run:
                continue
            tile = ids[task] if task < len(ids) else "?"
            node = subprocess.run(
                ["squeue", "-j", f"{head}_{task}", "-h", "-o", "%N"],
                capture_output=True, text=True).stdout.strip()
            cands = sorted(glob.glob(os.path.join(
                LOGS, f"avfixv4_{tile}_*.log")), key=os.path.getmtime)
            d = parse_log(cands[-1]) if cands else {}
            rows.append(dict(tile=int(tile), wave=head, label=w["label"],
                             node=node, **d))
    rows.sort(key=lambda r: r["tile"])
    json.dump(rows, open("/tmp/live_table.json", "w"))
    for r in rows:
        print(f"{r['tile']:>6}  {str(r['wave']):>7}  {r['node']:<9}  "
              f"resumed {str(r.get('resumed', '—')):>8}  "
              f"{str(r.get('done', '—')).rjust(7)}/{str(r.get('total', '—')):<7} "
              f"OK {str(r.get('ok', '—')):>8}  {str(r.get('avg_s', '—')):>5} s/s  "
              f"ETA {r.get('eta', '—')}")
    print(f"# {len(rows)} tiles RUNNING")


if __name__ == "__main__":
    main()
