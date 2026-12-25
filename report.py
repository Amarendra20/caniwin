"""Summarise run files. Counts evidence separately from the answer."""
import json, sys
from collections import Counter

for path in sys.argv[1:]:
    rows = [json.loads(l) for l in open(path)]
    n = len(rows)
    right = sum(r["correct"] for r in rows)
    read = sum("rules" in r["pages"] for r in rows)
    lucky = sum(r["correct"] and "rules" not in r["pages"] for r in rows)
    none = sum(r["answer"] is None for r in rows)
    fy = sum(r["answer"] is True and r["expected"] is False for r in rows)
    fn = sum(r["answer"] is False and r["expected"] is True for r in rows)
    secs = sorted(r["secs"] for r in rows)
    print(f"\n{path}: {n} runs")
    print(f"  correct {right}/{n} ({right/n:.0%})   rules page read {read}/{n}   correct without reading rules {lucky}")
    print(f"  no verdict {none}   wrong yes {fy}   wrong no {fn}")
    print(f"  median {secs[n//2]} s   max {secs[-1]} s   calls/run {sum(r['calls'] for r in rows)/n:.1f}")
    print(f"  tokens/run in {sum(r['in'] for r in rows)/n:.0f} out {sum(r['out'] for r in rows)/n:.0f}")
    print("  tool errors", dict(Counter(e for r in rows for e in r["tool_errors"])))
    print("  by repeat", {k: f"{sum(r['correct'] for r in rows if r['rep']==k)}/{sum(r['rep']==k for r in rows)}" for k in sorted({r['rep'] for r in rows})})
    bad = Counter((r["contest"], r["person"]) for r in rows if not r["correct"])
    print("  misses", dict((f"{a}/{b}", c) for (a, b), c in bad.most_common()))
