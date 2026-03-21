# run this: python scripts/phase3.py

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import csv
import multiprocessing
from env import get_config

VERSIONS = ['v1', 'v2', 'v3', 'v4', 'lomuto', 'hoare', 'median_of_three']


def _run_worker(args):
    sys.setrecursionlimit(10000)
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

    import datagen
    from variants import quicksort_v1, quicksort_v2, quicksort_v3, quicksort_v4, sort_lomuto, sort_hoare, sort_median_of_three
    from metrics import Counter

    variant, size, trial_index, params = args

    arr = datagen.uniform(size)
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

    alpha, beta, gamma = params if len(params) == 3 else (params[0], '', '')
    return (variant, size, trial_index, alpha, beta, gamma, c.comparisons, c.swaps, c.max_depth, c.call_count)


if __name__ == '__main__':
    TRIALS, SIZES, _, BEST_V1_ALPHA, BEST_V2, BEST_V3, BEST_V4_ALPHA, WORKERS, _, _ = get_config()

    version_params = {
        'v1':              (BEST_V1_ALPHA,),
        'v2':              BEST_V2,
        'v3':              BEST_V3,
        'v4':              (BEST_V4_ALPHA,),
        'lomuto':          ('', '', ''),
        'hoare':           ('', '', ''),
        'median_of_three': ('', '', ''),
    }

    jobs = []
    for variant in VERSIONS:
        for size in SIZES:
            for trial_index in range(TRIALS):
                jobs.append((variant, size, trial_index, version_params[variant]))

    with multiprocessing.Pool(processes=WORKERS) as pool:
        rows = pool.map(_run_worker, jobs)

    os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'results'), exist_ok=True)
    out_path = os.path.join(os.path.dirname(__file__), '..', 'results', 'phase3.csv')

    fieldnames = ['version', 'size', 'trial', 'alpha', 'beta', 'gamma', 'comparisons', 'swaps', 'max_depth', 'call_count']
    with open(out_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(fieldnames)
        writer.writerows(rows)

    print("Phase 3 done. Check results/phase3.csv")
