"""Repeat tactical comparisons and export raw and aggregate measures. No GUI required."""
import argparse
import csv
import platform
import statistics as stat
import tracemalloc
from pathlib import Path
from engine import METHODS, decide
from fixtures import CASES, fixture


def save(path, rows):
    """Write a CSV with stable header order."""
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def run(out, repeats, sizes, depth):
    """Time uninstrumented decisions; profile memory separately with identical settings."""
    out.mkdir(parents=True, exist_ok=True)
    raw, summary = [], []
    for size in sizes:
        for name in list(CASES)[1:]:
            state, expected = fixture(name, size)
            for method in METHODS:
                group = []
                for repeat in range(1, repeats+1):
                    r = decide(state, method, depth)
                    tracemalloc.start()
                    try:
                        profile = decide(state, method, depth)
                        peak = tracemalloc.get_traced_memory()[1]/1048576
                    finally:
                        tracemalloc.stop()
                    move = r.pop("move")
                    row = dict(size=size, case=name, repeat=repeat, **r, row=move[0]+1 if move else None,
                               column=move[1]+1 if move else None,
                               peak_MiB=round(peak,5) if profile["status"]=="complete" else None,
                               correct=int(move in expected), profile_status=profile["status"])
                    group.append(row)
                raw.extend(group)
                times = [r["ms"] for r in group if r["status"]=="complete"]
                mem = [r["peak_MiB"] for r in group if r["peak_MiB"] is not None]
                summary.append(dict(size=size, case=name, method=method, runs=repeats,
                    completed=len(times), mean_ms=stat.mean(times) if times else None,
                    median_ms=stat.median(times) if times else None,
                    sd_ms=stat.stdev(times) if len(times)>1 else None,
                    min_ms=min(times,default=None), max_ms=max(times,default=None),
                    mean_peak_MiB=stat.mean(mem) if mem else None,
                    tactical_success_pct=100*sum(r["correct"] for r in group)/repeats,
                    mean_nodes=stat.mean(r["nodes"] for r in group)))
        save(out/"raw.csv", raw)
        save(out/"summary.csv", summary)
    (out/"environment.txt").write_text(f"{platform.platform()}\nPython {platform.python_version()}\n"
        f"Processor: {platform.processor()}\nDepth {depth}; repeats {repeats}\n"
        "Times use complete runs. Timeout counts as tactical failure. Memory is traced Python allocations.\n",
        encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("results"))
    parser.add_argument("--repeats", type=int, default=10)
    parser.add_argument("--sizes", type=int, nargs="+", choices=[7,9,11,19], default=[7,9,11])
    parser.add_argument("--depth", type=int, choices=[1,2,3], default=1)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("Repeat count must be positive.")
    run(args.out,args.repeats,args.sizes,args.depth)

