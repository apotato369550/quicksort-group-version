# run this: python scripts/phase1.py

import csv
from datagen import uniform, nearly_sorted, reverse_sorted, many_duplicates, skewed
from variants import quicksort_v1, quicksort_v2, quicksort_v3
from metrics import Counter

SIZES = [10, 100, 1000]
DISTRIBUTIONS = [uniform, nearly_sorted, reverse_sorted, many_duplicates, skewed]
ALPHAS = [0.0, 0.25, 0.5, 0.75, 1.0]  # v1 only needs alpha

results = []

for size in SIZES:
    for dist in DISTRIBUTIONS:
        arr = dist(size)
        for alpha in ALPHAS:
            c = Counter()
            quicksort_v1(arr.copy(), 0, len(arr)-1, alpha, c)
            results.append({
                "version": "v1",
                "size": size,
                "distribution": dist.__name__,
                "alpha": alpha,
                "comparisons": c.comparisons,
                "swaps": c.swaps
            })

# dump to csv so you can inspect in excel/sheets
with open("results/phase1.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print("Phase 1 done. Check results/phase1.csv")