# run this: python scripts/summarize_results.py

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import csv
from collections import defaultdict
from env import get_config, simplex_grid

TRIALS, SIZES, ALPHAS, _, _, _, _, _, V2_GRID_STEP, V3_GRID_STEP = get_config()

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
    if row["version"] == "v1":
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

# ── v4 alpha search results ───────────────────────────────────────────────────────

subheader("Phase 1 — v4 Alpha Search (best alpha per distribution)")

by_dist_size_v4 = defaultdict(dict)
for row in p1:
    if row["version"] == "v4":
        key = (row["distribution"], int(row["size"]))
        by_dist_size_v4[key][float(row["alpha"])] = int(row["comparisons"])

for size in SIZES:
    subheader(f"n = {size}")
    col_w = 12
    header_row = f"{'distribution':<20}" + "".join(f"a={a:<{col_w-2}}" for a in ALPHAS) + "  best_alpha"
    print(header_row)
    sep()
    for dist in DISTS:
        row_data = by_dist_size_v4.get((dist, size), {})
        best_a = min(row_data, key=row_data.get) if row_data else "?"
        cells = "".join(f"{row_data.get(a, '?'):<{col_w}}" for a in ALPHAS)
        marker = f"  → {best_a}"
        print(f"{dist:<20}{cells}{marker}")

# ── v2 grid search results ───────────────────────────────────────────────────────

subheader("Phase 1 — v2 Grid Search (best combo per distribution)")

v2_by_dist_size = defaultdict(dict)
for row in p1:
    if row["version"] == "v2" and row["beta"] and row["gamma"]:
        key = (row["distribution"], int(row["size"]))
        combo = (float(row["alpha"]), float(row["beta"]), float(row["gamma"]))
        v2_by_dist_size[key][combo] = int(row["comparisons"])

for size in SIZES:
    print(f"\nn = {size}")
    sep()
    for dist in DISTS:
        row_data = v2_by_dist_size.get((dist, size), {})
        if row_data:
            best_combo = min(row_data, key=row_data.get)
            best_cmp = row_data[best_combo]
            print(f"  {dist:<20} (a={best_combo[0]:.3f}, b={best_combo[1]:.3f}, g={best_combo[2]:.3f}) → {best_cmp} cmp")
        else:
            print(f"  {dist:<20} (no data)")

# ── v3 grid search results ───────────────────────────────────────────────────────

subheader("Phase 1 — v3 Grid Search (best combo per distribution)")

v3_by_dist_size = defaultdict(dict)
for row in p1:
    if row["version"] == "v3" and row["beta"] and row["gamma"]:
        key = (row["distribution"], int(row["size"]))
        combo = (float(row["alpha"]), float(row["beta"]), float(row["gamma"]))
        v3_by_dist_size[key][combo] = int(row["comparisons"])

for size in SIZES:
    print(f"\nn = {size}")
    sep()
    for dist in DISTS:
        row_data = v3_by_dist_size.get((dist, size), {})
        if row_data:
            best_combo = min(row_data, key=row_data.get)
            best_cmp = row_data[best_combo]
            print(f"  {dist:<20} (a={best_combo[0]:.3f}, b={best_combo[1]:.3f}, g={best_combo[2]:.3f}) → {best_cmp} cmp")
        else:
            print(f"  {dist:<20} (no data)")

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

VARIANTS = ["v1", "v2", "v3", "v4", "lomuto", "hoare", "median_of_three"]

# group by (size, distribution) → {version: comparisons}
by_size_dist = defaultdict(dict)
# group by (size, distribution) → {version: (max_depth, call_count)}
depth_calls_by_size_dist = defaultdict(dict)
for row in p2:
    key = (int(row["size"]), row["distribution"])
    by_size_dist[key][row["version"]] = int(row["comparisons"])
    depth_calls_by_size_dist[key][row["version"]] = (int(row["max_depth"]), int(row["call_count"]))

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

    # Recursion stats sub-table
    print()
    print(f"{'Recursion stats':<20} avg max_depth / avg call_count")
    sep("-", 72)
    for dist in DISTS:
        dc_data = depth_calls_by_size_dist.get((size, dist), {})
        if dc_data:
            stats = []
            for v in VARIANTS:
                if v in dc_data:
                    depth, calls = dc_data[v]
                    stats.append(f"{v}: d={depth} c={calls}")
            if stats:
                print(f"{dist:<20} " + " | ".join(stats))
        else:
            print(f"{dist:<20} (no data)")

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
NOVEL = ["v1", "v2", "v3", "v4"]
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

# ── Concrete wins: novel beats baseline on all three metrics ─────────────────────

header("CONCRETE WINS — Novel variants beating baselines on all three metrics")

for baseline in BASELINES:
    subheader(f"Against {baseline} (comparisons, max_depth, call_count all lower)")
    found_any = False
    for size in SIZES:
        for dist in DISTS:
            for novel in NOVEL:
                # Get novel's metrics
                novel_key = (size, dist)
                if novel_key not in by_size_dist or novel not in by_size_dist[novel_key]:
                    continue
                if novel_key not in depth_calls_by_size_dist or novel not in depth_calls_by_size_dist[novel_key]:
                    continue

                novel_cmp = by_size_dist[novel_key][novel]
                novel_depth, novel_calls = depth_calls_by_size_dist[novel_key][novel]

                # Get baseline's metrics
                if baseline not in by_size_dist[novel_key] or baseline not in depth_calls_by_size_dist[novel_key]:
                    continue

                base_cmp = by_size_dist[novel_key][baseline]
                base_depth, base_calls = depth_calls_by_size_dist[novel_key][baseline]

                # Check if novel beats baseline on all three
                if novel_cmp < base_cmp and novel_depth < base_depth and novel_calls < base_calls:
                    delta_cmp = novel_cmp - base_cmp
                    delta_depth = novel_depth - base_depth
                    delta_calls = novel_calls - base_calls
                    print(f"  {novel:<6} n={size:<5} {dist:<18} cmp: {delta_cmp:>6} depth: {delta_depth:>3} calls: {delta_calls:>6}")
                    found_any = True

    if not found_any:
        print(f"  (no clean sweep wins against {baseline})")

# ── Phase 3: variant comparison across trials ────────────────────────────────────

print()
header("PHASE 3 SUMMARY — Variant Comparison (multiple trials per config)")

try:
    p3 = load_csv("results/phase3.csv")

    # group by (version, size) → list of comparisons
    by_version_size = defaultdict(list)
    # group by (version, size) → list of max_depth values
    depth_by_version_size = defaultdict(list)
    # group by (version, size) → list of call_count values
    calls_by_version_size = defaultdict(list)
    for row in p3:
        key = (row["version"], int(row["size"]))
        by_version_size[key].append(int(row["comparisons"]))
        depth_by_version_size[key].append(int(row["max_depth"]))
        calls_by_version_size[key].append(int(row["call_count"]))

    # compute averages
    avg_by_version_size = {k: sum(v) / len(v) for k, v in by_version_size.items()}
    avg_depth_by_version_size = {k: sum(v) / len(v) for k, v in depth_by_version_size.items()}
    avg_calls_by_version_size = {k: sum(v) / len(v) for k, v in calls_by_version_size.items()}

    for size in SIZES:
        subheader(f"n = {size}  —  avg comparisons across trials (lower is better)")

        # get variants present for this size, sorted by avg
        variants_at_size = sorted(
            (v for v in VARIANTS if (v, size) in avg_by_version_size),
            key=lambda v: avg_by_version_size[(v, size)]
        )

        if not variants_at_size:
            print(f"  (no data for size {size})")
            continue

        # reference: lomuto at this size
        lomuto_avg = avg_by_version_size.get(("lomuto", size), None)

        for v in variants_at_size:
            avg_cmp = avg_by_version_size[(v, size)]
            if lomuto_avg is not None and v != "lomuto":
                delta = avg_cmp - lomuto_avg
                sign = "+" if delta > 0 else ""
                vs_str = f"  (vs lomuto: {sign}{delta:.0f})"
            else:
                vs_str = ""
            print(f"  {v:<20} {avg_cmp:>10.1f}{vs_str}")

        # Recursion stats for this size
        print()
        print(f"  {'variant':<20} {'avg_depth':<12} {'avg_calls':<12}")
        sep("-", 72)
        for v in variants_at_size:
            avg_depth = avg_depth_by_version_size.get((v, size), None)
            avg_calls = avg_calls_by_version_size.get((v, size), None)
            if avg_depth is not None and avg_calls is not None:
                print(f"  {v:<20} {avg_depth:>10.1f}  {avg_calls:>10.1f}")

    print()
    print("(Phase 3 tests multiple trials to validate variant stability.)")

except FileNotFoundError:
    print("  phase3.csv not found — skipping phase 3 summary")

print()
sep("=")
print("Run scripts/phase1.py then scripts/phase2.py to refresh results.")
sep("=")

# ── Write summary file ────────────────────────────────────────────────────────

VARIANT_DESCRIPTIONS = {
    "v1": (
        "Selects a pivot from 9 sampled candidates scored on two metrics: "
        "position_score (how centered the candidate index is in [low, high]) and "
        "value_score (how close the candidate value is to the median of candidates). "
        "Final score = alpha * position_score + (1 - alpha) * value_score. "
        "Alpha is tuned in Phase 1."
    ),
    "v2": (
        "Same 9-candidate selection as v1 but adds a third metric: "
        "range_coverage_score (proximity of candidate value to the midpoint of the "
        "full value range). Final score = alpha * position_score + beta * value_score "
        "+ gamma * range_coverage_score. All three weights tuned via simplex grid search in Phase 1."
    ),
    "v3": (
        "Identical scoring to v2 (three-metric weighted score) but evaluates every "
        "index in [low, high] as a candidate instead of 9 sampled points. "
        "Exhaustive search trades overhead for potentially better pivot selection. "
        "Weights tuned via simplex grid search in Phase 1."
    ),
}

lines = []
lines.append("QUICKSORT BENCHMARK SUMMARY")
lines.append("=" * 72)

lines.append("\n--- VARIANT DESCRIPTIONS ---\n")
for v, desc in VARIANT_DESCRIPTIONS.items():
    lines.append(f"{v.upper()}")
    lines.append(f"  {desc}")
    lines.append("")

baselines = [
    ("lomuto",          "Standard Lomuto partition. Pivot = last element, linear scan from low."),
    ("hoare",           "Hoare partition. Pivot = middle element, two-pointer scan inward."),
    ("median_of_three", "Median of arr[low], arr[mid], arr[high] as pivot, then Lomuto partition."),
]
lines.append("BASELINES")
for name, desc in baselines:
    lines.append(f"  {name:<20} {desc}")
lines.append("")

lines.append("\n--- TESTS RUN ---\n")
lines.append(f"Array sizes:       {SIZES}")
lines.append(f"Trials per config: {TRIALS}")
lines.append("")
lines.append("Phase 1  — Parameter sweep")
lines.append(f"  v1: alpha in {ALPHAS} × 5 distributions × {len(SIZES)} sizes")
v2_grid = simplex_grid(V2_GRID_STEP)
v3_grid = simplex_grid(V3_GRID_STEP)
lines.append(f"  v2: {len(v2_grid)} simplex combos (step={V2_GRID_STEP}) × 5 distributions × {len(SIZES)} sizes")
lines.append(f"  v3: {len(v3_grid)} simplex combos (step={V3_GRID_STEP}) × 5 distributions × {len(SIZES)} sizes")
lines.append("  Distributions: uniform, nearly_sorted, reverse_sorted, many_duplicates, skewed")
lines.append("")
lines.append("Phase 2  — Variant comparison with best-found coefficients")
lines.append("  All 6 variants (v1, v2, v3, lomuto, hoare, median_of_three)")
lines.append("  × 5 distributions × 3 sizes")
lines.append("")
lines.append("Phase 3  — Distribution-agnostic free-for-all")
lines.append("  All 6 variants × 3 sizes × N random trials (uniform distribution)")
lines.append("")

lines.append("\n--- CONCLUSIONS ---\n")

lines.append("Phase 1 — Best alpha for v1:")
for dist in DISTS:
    bests = []
    for size in SIZES:
        row_data = by_dist_size.get((dist, size), {})
        if row_data:
            bests.append(min(row_data, key=row_data.get))
    if bests:
        if len(set(bests)) == 1:
            lines.append(f"  {dist:<22} stable best alpha = {bests[0]} across all sizes")
        else:
            lines.append(f"  {dist:<22} best alpha varies — {list(zip(SIZES, bests))}")

lines.append("")
lines.append("Phase 2 — Win counts (comparisons, lower is better):")
for v in sorted(win_counts, key=win_counts.get, reverse=True):
    lines.append(f"  {v:<22} {win_counts[v]}x wins")

lines.append("")
lines.append("Phase 2 — Novel vs best baseline (negative delta = novel wins):")
for size in SIZES:
    for dist in DISTS:
        data = by_size_dist.get((size, dist), {})
        if not data:
            continue
        best_base = min(data.get(b, float("inf")) for b in ["lomuto", "hoare", "median_of_three"])
        for v in ["v1", "v2", "v3"]:
            d = data.get(v)
            if d is not None:
                delta = d - best_base
                sign = "+" if delta > 0 else ""
                lines.append(f"  {v} vs baseline  {dist[:18]:<20} n={size:<6} delta={sign}{delta}")

lines.append("")
lines.append("Phase 2 — Overall:")
for dist in DISTS:
    wins = novel_wins[dist]
    losses = baseline_wins[dist]
    if wins and not losses:
        lines.append(f"  ✓ {dist}: novel variants win at all sizes tested {wins}")
    elif wins and losses:
        lines.append(f"  ~ {dist}: novel wins at n={wins}, loses at n={losses}")
    else:
        lines.append(f"  ✗ {dist}: baselines hold the edge at all sizes tested")

lines.append("")
lines.append("Phase 2 — Concrete wins (novel beats baseline on all three metrics):")
for baseline in BASELINES:
    lines.append(f"  Against {baseline}:")
    found_any = False
    for size in SIZES:
        for dist in DISTS:
            for novel in NOVEL:
                novel_key = (size, dist)
                if novel_key not in by_size_dist or novel not in by_size_dist[novel_key]:
                    continue
                if novel_key not in depth_calls_by_size_dist or novel not in depth_calls_by_size_dist[novel_key]:
                    continue

                novel_cmp = by_size_dist[novel_key][novel]
                novel_depth, novel_calls = depth_calls_by_size_dist[novel_key][novel]

                if baseline not in by_size_dist[novel_key] or baseline not in depth_calls_by_size_dist[novel_key]:
                    continue

                base_cmp = by_size_dist[novel_key][baseline]
                base_depth, base_calls = depth_calls_by_size_dist[novel_key][baseline]

                if novel_cmp < base_cmp and novel_depth < base_depth and novel_calls < base_calls:
                    delta_cmp = novel_cmp - base_cmp
                    delta_depth = novel_depth - base_depth
                    delta_calls = novel_calls - base_calls
                    lines.append(f"    {novel:<6} n={size:<5} {dist:<18} cmp: {delta_cmp:>6} depth: {delta_depth:>3} calls: {delta_calls:>6}")
                    found_any = True

    if not found_any:
        lines.append(f"    (no clean sweep wins against {baseline})")
    lines.append("")

lines.append("Phase 3 — Avg comparisons by variant (random arrays):")
try:
    p3_check = load_csv("results/phase3.csv")
    p3_by = defaultdict(list)
    for row in p3_check:
        p3_by[(row["version"], int(row["size"]))].append(int(row["comparisons"]))
    for size in SIZES:
        lines.append(f"  n = {size}")
        present = [(v, sum(p3_by[(v, size)]) / len(p3_by[(v, size)])) for v in VARIANTS if (v, size) in p3_by]
        for v, avg in sorted(present, key=lambda x: x[1]):
            lines.append(f"    {v:<22} avg {avg:.1f} comparisons")
except FileNotFoundError:
    lines.append("  (phase3.csv not found)")

lines.append("")
lines.append("=" * 72)

summary_path = os.path.join(os.path.dirname(__file__), '..', 'results', 'summary.txt')
with open(summary_path, 'w') as f:
    f.write("\n".join(lines) + "\n")

print(f"\nSummary written to results/summary.txt")
