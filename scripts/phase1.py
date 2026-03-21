# run this: python scripts/phase1.py

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import csv
import multiprocessing
from env import get_config, simplex_grid, write_best_params

DISTRIBUTIONS = ['uniform', 'nearly_sorted', 'reverse_sorted', 'many_duplicates', 'skewed']


def _run_worker(args):
    sys.setrecursionlimit(10000)
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

    import datagen
    from variants import quicksort_v1, quicksort_v2, quicksort_v3, quicksort_v4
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
        total_cmp += c.comparisons
        total_swp += c.swaps
        total_depth += c.max_depth
        total_calls += c.call_count

    avg_cmp = round(total_cmp / trials)
    avg_swp = round(total_swp / trials)
    avg_depth = round(total_depth / trials)
    avg_calls = round(total_calls / trials)

    if variant in ('v1', 'v4'):
        alpha = params[0]
        return (variant, size, dist_name, alpha, '', '', avg_cmp, avg_swp, avg_depth, avg_calls)
    else:
        alpha, beta, gamma = params
        return (variant, size, dist_name, alpha, beta, gamma, avg_cmp, avg_swp, avg_depth, avg_calls)


if __name__ == '__main__':
    TRIALS, SIZES, ALPHAS, _, _, _, _, WORKERS, V2_GRID_STEP, V3_GRID_STEP = get_config()

    v2_grid = simplex_grid(V2_GRID_STEP)
    v3_grid = simplex_grid(V3_GRID_STEP)

    jobs = []
    for size in SIZES:
        for dist in DISTRIBUTIONS:
            for alpha in ALPHAS:
                jobs.append(('v1', size, dist, (alpha,), TRIALS))
            for combo in v2_grid:
                jobs.append(('v2', size, dist, combo, TRIALS))
            for combo in v3_grid:
                jobs.append(('v3', size, dist, combo, TRIALS))
            for alpha in ALPHAS:
                jobs.append(('v4', size, dist, (alpha,), TRIALS))

    with multiprocessing.Pool(processes=WORKERS) as pool:
        rows = pool.map(_run_worker, jobs)

    os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'results'), exist_ok=True)
    out_path = os.path.join(os.path.dirname(__file__), '..', 'results', 'phase1.csv')

    fieldnames = ['version', 'size', 'distribution', 'alpha', 'beta', 'gamma', 'comparisons', 'swaps', 'max_depth', 'call_count']
    with open(out_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(fieldnames)
        writer.writerows(rows)

    # Find best params per variant: minimum avg comparisons across ALL (size, dist) combos
    from collections import defaultdict

    # Accumulate total comparisons per (variant, params_key)
    v1_scores = defaultdict(int)
    v2_scores = defaultdict(int)
    v3_scores = defaultdict(int)
    v4_scores = defaultdict(int)

    for row in rows:
        variant, size, dist, alpha, beta, gamma, avg_cmp, avg_swp, *_ = row
        if variant == 'v1':
            v1_scores[alpha] += avg_cmp
        elif variant == 'v2':
            v2_scores[(alpha, beta, gamma)] += avg_cmp
        elif variant == 'v3':
            v3_scores[(alpha, beta, gamma)] += avg_cmp
        elif variant == 'v4':
            v4_scores[alpha] += avg_cmp

    best_v1_alpha = min(v1_scores, key=v1_scores.get)
    best_v2 = min(v2_scores, key=v2_scores.get)
    best_v3 = min(v3_scores, key=v3_scores.get)
    best_v4_alpha = min(v4_scores, key=v4_scores.get)

    write_best_params(best_v1_alpha, best_v2, best_v3, best_v4_alpha)

    print(f"Best v1 alpha: {best_v1_alpha} | Best v2: {best_v2} | Best v3: {best_v3} | Best v4 alpha: {best_v4_alpha}")
    print(f"Phase 1 done. Check results/phase1.csv")
