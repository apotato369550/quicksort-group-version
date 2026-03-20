# run this: python scripts/phase2.py

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.setrecursionlimit(10000)

import csv
from datagen import uniform, nearly_sorted, reverse_sorted, many_duplicates, skewed
from variants import quicksort_v1, quicksort_v2, quicksort_v3, sort_lomuto, sort_hoare, sort_median_of_three
from metrics import Counter
from env import get_config

TRIALS, SIZES, _, BEST_V1_ALPHA, BEST_V2, BEST_V3 = get_config()
DISTRIBUTIONS = [uniform, nearly_sorted, reverse_sorted, many_duplicates, skewed]

VERSIONS = [
    ("v1",             lambda arr, c: quicksort_v1(arr, 0, len(arr)-1, BEST_V1_ALPHA, c),  (BEST_V1_ALPHA, "", "")),
    ("v2",             lambda arr, c: quicksort_v2(arr, 0, len(arr)-1, *BEST_V2, c),        BEST_V2),
    ("v3",             lambda arr, c: quicksort_v3(arr, 0, len(arr)-1, *BEST_V3, c),        BEST_V3),
    ("lomuto",         lambda arr, c: sort_lomuto(arr, c),                                  ("", "", "")),
    ("hoare",          lambda arr, c: sort_hoare(arr, c),                                   ("", "", "")),
    ("median_of_three",lambda arr, c: sort_median_of_three(arr, c),                         ("", "", "")),
]

results = []

for size in SIZES:
    for dist in DISTRIBUTIONS:
        for version_name, sort_func, params in VERSIONS:
            alpha, beta, gamma = params
            total_cmp, total_swp = 0, 0
            for _ in range(TRIALS):
                arr = dist(size)
                c = Counter()
                sort_func(arr.copy(), c)
                total_cmp += c.comparisons
                total_swp += c.swaps
            results.append({
                "version": version_name,
                "size": size,
                "distribution": dist.__name__,
                "alpha": alpha,
                "beta": beta,
                "gamma": gamma,
                "comparisons": round(total_cmp / TRIALS),
                "swaps": round(total_swp / TRIALS),
            })

os.makedirs("results", exist_ok=True)
with open("results/phase2.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print("Phase 2 done. Check results/phase2.csv")
