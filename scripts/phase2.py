# run this: python scripts/phase2.py

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import csv
import multiprocessing
from env import get_config

DISTRIBUTIONS = ['uniform', 'nearly_sorted', 'reverse_sorted', 'many_duplicates', 'skewed']

VERSIONS = ['v1', 'v2', 'v3', 'v4', 'lomuto', 'hoare', 'median_of_three']


def _run_worker(args):
    sys.setrecursionlimit(10000)
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

    import datagen
    from variants import quicksort_v1, quicksort_v2, quicksort_v3, quicksort_v4, sort_lomuto, sort_hoare, sort_median_of_three
    from metrics import Counter

    variant, size, dist_name, params, trials = args

    dist_fn = getattr(datagen, dist_name)
    total_cmp, total_swp = 0, 0
    total_depth = 0
    total_calls = 0

    for _ in range(trials):
        arr = dist_fn(size)
        c = Counter()
        if variant == 'v1':
            alpha = params[0]
            quicksort_v1(arr, 0, len(arr) - 1, alpha, c)
        elif variant == 'v2':
            alpha, beta, gamma = params
            quicksort_v2(arr, 0, len(arr) - 1, alpha, beta, gamma, c)
        elif variant == 'v3':
            alpha, beta, gamma = params
            quicksort_v3(arr, 0, len(arr) - 1, alpha, beta, gamma, c)
        elif variant == 'v4':
            alpha = params[0]
            quicksort_v4(arr, 0, len(arr) - 1, alpha, c)
        elif variant == 'lomuto':
            sort_lomuto(arr, c)
        elif variant == 'hoare':
            sort_hoare(arr, c)
        elif variant == 'median_of_three':
            sort_median_of_three(arr, c)
        total_cmp += c.comparisons
        total_swp += c.swaps
        total_depth += c.max_depth
        total_calls += c.call_count

    avg_cmp = round(total_cmp / trials)
    avg_swp = round(total_swp / trials)
    avg_depth = round(total_depth / trials)
    avg_calls = round(total_calls / trials)

    alpha, beta, gamma = params if len(params) == 3 else (params[0], '', '')
    return (variant, size, dist_name, alpha, beta, gamma, avg_cmp, avg_swp, avg_depth, avg_calls)


if __name__ == '__main__':
    TRIALS, SIZES, _, BEST_V1_ALPHA, BEST_V2, BEST_V3, BEST_V4_ALPHA, WORKERS, _, _ = get_config()

    version_params = {
        'v1':              (BEST_V1_ALPHA,),
        'v2':              BEST_V2,
        'v3':              BEST_V3,
        'v4':              (BEST_V4_ALPHA, '', ''),
        'lomuto':          ('', '', ''),
        'hoare':           ('', '', ''),
        'median_of_three': ('', '', ''),
    }

    jobs = []
    for size in SIZES:
        for dist in DISTRIBUTIONS:
            for variant in VERSIONS:
                jobs.append((variant, size, dist, version_params[variant], TRIALS))

    with multiprocessing.Pool(processes=WORKERS) as pool:
        rows = pool.map(_run_worker, jobs)

    os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'results'), exist_ok=True)
    out_path = os.path.join(os.path.dirname(__file__), '..', 'results', 'phase2.csv')

    fieldnames = ['version', 'size', 'distribution', 'alpha', 'beta', 'gamma', 'comparisons', 'swaps', 'max_depth', 'call_count']
    with open(out_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(fieldnames)
        writer.writerows(rows)

    print("Phase 2 done. Check results/phase2.csv")
