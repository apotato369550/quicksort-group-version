# run this: python scripts/summarize_results.py

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import csv
from collections import defaultdict
from env import get_config

_, SIZES, ALPHAS, _, _, _ = get_config()

def load_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))

def sep(char="-", width=72):
    print(char * width)

def header(title):
    sep("=")
    print(title)
    sep("=")

def subheader(title):
    print()
    print(title)
    sep()

# ── Phase 1: best alpha per distribution ─────────────────────────────────────

header("PHASE 1 SUMMARY — Alpha Sensitivity (v1, avg 200 trials)")

p1 = load_csv("results/phase1.csv")

# group by (distribution, size) → {alpha: comparisons}
by_dist_size = defaultdict(dict)
for row in p1:
    key = (row["distribution"], int(row["size"]))
    by_dist_size[key][float(row["alpha"])] = int(row["comparisons"])

DISTS = ["uniform", "nearly_sorted", "reverse_sorted", "many_duplicates", "skewed"]

# print table: rows=dist, cols=alpha, faceted by size
for size in SIZES:
    subheader(f"n = {size}")
    col_w = 12
    header_row = f"{'distribution':<20}" + "".join(f"a={a:<{col_w-2}}" for a in ALPHAS) + "  best_alpha"
    print(header_row)
    sep()
    best_alphas = {}
    for dist in DISTS:
        row_data = by_dist_size.get((dist, size), {})
        best_a = min(row_data, key=row_data.get) if row_data else "?"
        best_alphas[dist] = best_a
        cells = "".join(f"{row_data.get(a, '?'):<{col_w}}" for a in ALPHAS)
        marker = f"  → {best_a}"
        print(f"{dist:<20}{cells}{marker}")

# phase 1 conclusion
subheader("Phase 1 Conclusions")
p1_conclusions = []

# find if best alpha is consistent across sizes for each dist
for dist in DISTS:
    bests = []
    for size in SIZES:
        row_data = by_dist_size.get((dist, size), {})
        if row_data:
            bests.append(min(row_data, key=row_data.get))
    if len(set(bests)) == 1:
        p1_conclusions.append(f"  {dist}: stable best alpha = {bests[0]} across all sizes")
    else:
        p1_conclusions.append(f"  {dist}: best alpha varies by size — {list(zip(SIZES, bests))}")

for c in p1_conclusions:
    print(c)

# ── Phase 2: variant comparison ───────────────────────────────────────────────

print()
header("PHASE 2 SUMMARY — Variant Comparison (avg 200 trials)")

p2 = load_csv("results/phase2.csv")

VARIANTS = ["v1", "v2", "v3", "lomuto", "hoare", "median_of_three"]

# group by (size, distribution) → {version: comparisons}
by_size_dist = defaultdict(dict)
for row in p2:
    key = (int(row["size"]), row["distribution"])
    by_size_dist[key][row["version"]] = int(row["comparisons"])

for size in SIZES:
    subheader(f"n = {size}  —  comparisons (lower is better)")
    col_w = 14
    print(f"{'distribution':<20}" + "".join(f"{v:<{col_w}}" for v in VARIANTS) + "  winner")
    sep()
    for dist in DISTS:
        data = by_size_dist.get((size, dist), {})
        winner = min(data, key=data.get) if data else "?"
        cells = "".join(f"{data.get(v, '?'):<{col_w}}" for v in VARIANTS)
        print(f"{dist:<20}{cells}  ← {winner}")

# ── Win/loss matrix ───────────────────────────────────────────────────────────

subheader("Win counts across all (distribution × size) combinations")
win_counts = defaultdict(int)
for size in SIZES:
    for dist in DISTS:
        data = by_size_dist.get((size, dist), {})
        if data:
            winner = min(data, key=data.get)
            win_counts[winner] += 1

for v in sorted(win_counts, key=win_counts.get, reverse=True):
    bar = "█" * win_counts[v]
    print(f"  {v:<20} {win_counts[v]:>2}x  {bar}")

# ── v1/v2/v3 vs best baseline ─────────────────────────────────────────────────

subheader("Novel vs best baseline: comparison delta (negative = novel wins)")
NOVEL = ["v1", "v2", "v3"]
BASELINES = ["lomuto", "hoare", "median_of_three"]

print(f"{'case':<32}" + "".join(f"{v:<10}" for v in NOVEL))
sep()
for size in SIZES:
    for dist in DISTS:
        data = by_size_dist.get((size, dist), {})
        if not data:
            continue
        best_baseline_cmp = min(data.get(b, float("inf")) for b in BASELINES)
        deltas = []
        for v in NOVEL:
            d = data.get(v, None)
            if d is None:
                deltas.append("?")
            else:
                delta = d - best_baseline_cmp
                sign = "+" if delta > 0 else ""
                deltas.append(f"{sign}{delta}")
        case = f"{dist[:18]} n={size}"
        print(f"  {case:<30}" + "".join(f"{d:<10}" for d in deltas))

# ── Overall conclusions ───────────────────────────────────────────────────────

print()
header("OVERALL CONCLUSIONS")

# compute per-distribution: does any novel beat best baseline?
novel_wins = defaultdict(list)
baseline_wins = defaultdict(list)

for size in SIZES:
    for dist in DISTS:
        data = by_size_dist.get((size, dist), {})
        if not data:
            continue
        best_novel = min((data[v] for v in NOVEL if v in data), default=None)
        best_base = min((data[b] for b in BASELINES if b in data), default=None)
        if best_novel is not None and best_base is not None:
            if best_novel < best_base:
                novel_wins[dist].append(size)
            else:
                baseline_wins[dist].append(size)

print()
for dist in DISTS:
    wins = novel_wins[dist]
    losses = baseline_wins[dist]
    if wins and not losses:
        print(f"  ✓ {dist}: novel variants WIN at all sizes tested ({wins})")
    elif wins and losses:
        print(f"  ~ {dist}: novel wins at n={wins}, loses at n={losses}")
    else:
        print(f"  ✗ {dist}: baselines hold the edge at all sizes tested")

print()
sep("=")
print("Run scripts/phase1.py then scripts/phase2.py to refresh results.")
sep("=")
