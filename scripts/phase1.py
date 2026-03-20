# run this: python scripts/phase1.py

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import csv
from datagen import uniform, nearly_sorted, reverse_sorted, many_duplicates, skewed
from variants import quicksort_v1
from metrics import Counter
from env import get_config

TRIALS, SIZES, ALPHAS, _, _, _ = get_config()
DISTRIBUTIONS = [uniform, nearly_sorted, reverse_sorted, many_duplicates, skewed]

results = []

for size in SIZES:
    for dist in DISTRIBUTIONS:
        for alpha in ALPHAS:
            total_cmp, total_swp = 0, 0
            for _ in range(TRIALS):
                arr = dist(size)
                c = Counter()
                quicksort_v1(arr.copy(), 0, len(arr)-1, alpha, c)
                total_cmp += c.comparisons
                total_swp += c.swaps
            results.append({
                "version": "v1",
                "size": size,
                "distribution": dist.__name__,
                "alpha": alpha,
                "comparisons": round(total_cmp / TRIALS),
                "swaps": round(total_swp / TRIALS),
            })

os.makedirs("results", exist_ok=True)
with open("results/phase1.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print("Phase 1 done. Check results/phase1.csv")
