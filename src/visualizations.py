"""
ASCII-based terminal visualizations for quicksort research prototype.
Reads CSV data and prints formatted tables to stdout.

Functions:
  - plot_alpha_sensitivity(csv_path): Alpha parameter sensitivity analysis (v1, v4)
  - plot_variant_comparison(csv_path): Variant performance comparison
  - plot_comparisons_vs_swaps(csv_path): Comparisons vs swaps tradeoff analysis
  - plot_v2v3_grid_sensitivity(csv_path): Best (alpha, beta, gamma) per v2/v3 case
  - plot_phase3_comparison(csv_path): Phase 3 free-for-all average comparison analysis
"""

import csv
from collections import defaultdict


def plot_alpha_sensitivity(csv_path):
    """
    Reads phase1.csv and prints alpha sensitivity by version and distribution.

    Displays: for each version (v1, v4), for each distribution, a table showing
    comparisons at each alpha value. Grouped by (version, distribution).

    Args:
        csv_path: Path to phase1.csv
    """
    data = defaultdict(list)

    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            version = row['version']
            dist = row['distribution']
            alpha = float(row['alpha'])
            comparisons = int(row['comparisons'])
            data[(version, dist)].append((alpha, comparisons))

    print("\nAlpha Sensitivity by Version and Distribution")
    print("=" * 60)

    for version in sorted(set(k[0] for k in data.keys())):
        print(f"\n{version.upper()}")
        print("=" * 60)

        for distribution in sorted(set(k[1] for k in data.keys() if k[0] == version)):
            print(f"\n{distribution.upper()}")
            print("-" * 40)
            print(f"{'Alpha':<15} {'Comparisons':<15}")
            print("-" * 40)

            # Sort by alpha for readability
            sorted_data = sorted(data[(version, distribution)], key=lambda x: x[0])
            for alpha, comparisons in sorted_data:
                print(f"{alpha:<15.2f} {comparisons:<15,}")
            print()


def plot_variant_comparison(csv_path):
    """
    Reads phase2.csv and prints variant comparison by distribution.

    Displays: rows = variants, columns = distributions, cells = comparisons count
    Includes normalized display: raw count + ratio relative to lomuto baseline.

    Args:
        csv_path: Path to phase2.csv
    """
    data = defaultdict(lambda: defaultdict(list))

    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            version = row['version']
            distribution = row['distribution']
            comparisons = int(row['comparisons'])
            data[distribution][version].append(comparisons)

    # Compute averages for each version-distribution combo
    avg_data = defaultdict(lambda: defaultdict(float))
    for dist in data:
        for version in data[dist]:
            avg_data[dist][version] = sum(data[dist][version]) / len(data[dist][version])

    # Get all versions and distributions
    all_versions = sorted(set(v for dist in avg_data for v in avg_data[dist].keys()))
    all_distributions = sorted(avg_data.keys())

    # Compute lomuto baseline for each distribution
    lomuto_baseline = {}
    for dist in all_distributions:
        if 'lomuto' in avg_data[dist]:
            lomuto_baseline[dist] = avg_data[dist]['lomuto']
        else:
            lomuto_baseline[dist] = 1.0  # Avoid division by zero

    print("\nVariant Comparison by Distribution (comparisons)")
    print("=" * 100)

    # Build header
    header = f"{'Variant':<20}"
    for dist in all_distributions:
        header += f" | {dist.upper():<30}"
    print(header)
    print("-" * 100)

    # Print rows for each version
    for version in all_versions:
        row_str = f"{version:<20}"
        for dist in all_distributions:
            if version in avg_data[dist]:
                comparisons = avg_data[dist][version]
                baseline = lomuto_baseline[dist]
                ratio = comparisons / baseline if baseline > 0 else 1.0
                cell = f"{comparisons:,.0f} ({ratio:.2f}x)"
            else:
                cell = "N/A"
            row_str += f" | {cell:<30}"
        print(row_str)
    print()


def plot_comparisons_vs_swaps(csv_path):
    """
    Reads phase2.csv and prints comparisons vs swaps summary.

    Displays: version | distribution | size | comparisons | swaps
    Sorted by comparisons ascending.

    Args:
        csv_path: Path to phase2.csv
    """
    rows = []

    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({
                'version': row['version'],
                'distribution': row['distribution'],
                'size': int(row['size']),
                'comparisons': int(row['comparisons']),
                'swaps': int(row['swaps'])
            })

    # Sort by comparisons ascending
    rows.sort(key=lambda x: x['comparisons'])

    print("\nComparisons vs Swaps by Variant")
    print("=" * 100)
    print(f"{'Version':<20} | {'Distribution':<20} | {'Size':<10} | {'Comparisons':<15} | {'Swaps':<15}")
    print("-" * 100)

    for row in rows:
        print(f"{row['version']:<20} | {row['distribution']:<20} | {row['size']:<10} | {row['comparisons']:<15,} | {row['swaps']:<15,}")
    print()


def plot_v2v3_grid_sensitivity(csv_path):
    """
    Reads phase1.csv and prints best (alpha, beta, gamma) combo per v2/v3 case.

    Filters rows where version is "v2" or "v3". Groups by (version, size, distribution).
    For each group, finds the (alpha, beta, gamma) combo with minimum comparisons.
    Prints tables: for each size, for each variant (v2, v3), rows=distributions,
    columns=best_combo and its comparison count.

    Args:
        csv_path: Path to phase1.csv
    """
    data = defaultdict(list)

    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            version = row['version']
            if version not in ('v2', 'v3'):
                continue
            size = int(row['size'])
            distribution = row['distribution']
            alpha = float(row['alpha'])
            beta = float(row['beta']) if row['beta'] else None
            gamma = float(row['gamma']) if row['gamma'] else None
            comparisons = int(row['comparisons'])

            key = (version, size, distribution)
            data[key].append((alpha, beta, gamma, comparisons))

    # Extract all sizes and versions
    all_sizes = sorted(set(k[1] for k in data.keys()))
    all_versions = sorted(set(k[0] for k in data.keys()))

    print("\nV2/V3 Grid Sensitivity — Best (alpha, beta, gamma) per case")
    print("=" * 70)

    for size in all_sizes:
        for version in all_versions:
            print(f"\nn = {size}  |  {version}")
            print("-" * 70)
            print(f"{'distribution':<25} {'best_combo':<25} {'comparisons':<15}")
            print("-" * 70)

            distributions = sorted(set(k[2] for k in data.keys() if k[0] == version and k[1] == size))
            for distribution in distributions:
                key = (version, size, distribution)
                if key in data:
                    # Find best combo (minimum comparisons)
                    best_combo = min(data[key], key=lambda x: x[3])
                    alpha, beta, gamma, comparisons = best_combo
                    combo_str = f"({alpha:.2f}, {beta:.2f}, {gamma:.2f})"
                    print(f"{distribution:<25} {combo_str:<25} {comparisons:<15,}")
    print()


def plot_phase3_comparison(csv_path):
    """
    Reads phase3.csv and prints free-for-all average comparison analysis.

    Groups by (version, size). Computes average comparisons and average swaps
    across all trials. For each size, prints a table: rows=variants,
    columns=avg_comparisons, avg_swaps, ratio vs lomuto baseline.
    Marks the winner (lowest avg comparisons) per size.

    Args:
        csv_path: Path to phase3.csv
    """
    data = defaultdict(list)
    swaps_data = defaultdict(list)

    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            version = row['version']
            size = int(row['size'])
            comparisons = int(row['comparisons'])
            swaps = int(row['swaps'])

            data[(version, size)].append(comparisons)
            swaps_data[(version, size)].append(swaps)

    # Compute averages
    avg_comparisons = {}
    avg_swaps = {}
    for key in data:
        avg_comparisons[key] = sum(data[key]) / len(data[key])
        avg_swaps[key] = sum(swaps_data[key]) / len(swaps_data[key])

    # Extract all sizes and versions
    all_sizes = sorted(set(k[1] for k in data.keys()))
    all_versions = sorted(set(k[0] for k in data.keys()))

    # Compute lomuto baseline for each size
    lomuto_baseline = {}
    for size in all_sizes:
        if ('lomuto', size) in avg_comparisons:
            lomuto_baseline[size] = avg_comparisons[('lomuto', size)]
        else:
            lomuto_baseline[size] = 1.0  # Avoid division by zero

    print("\nPhase 3 — Free-for-all (random arrays, avg across all trials)")
    print("=" * 85)

    for size in all_sizes:
        print(f"\nn = {size}")
        print("-" * 85)
        print(f"{'variant':<25} {'avg_comparisons':<18} {'avg_swaps':<18} {'vs_lomuto':<15}")
        print("-" * 85)

        # Find winner (lowest avg comparisons for this size)
        winner = None
        min_comparisons = float('inf')
        for version in all_versions:
            key = (version, size)
            if key in avg_comparisons:
                if avg_comparisons[key] < min_comparisons:
                    min_comparisons = avg_comparisons[key]
                    winner = version

        for version in all_versions:
            key = (version, size)
            if key in avg_comparisons:
                comp = avg_comparisons[key]
                swap = avg_swaps[key]
                baseline = lomuto_baseline[size]
                ratio = comp / baseline if baseline > 0 else 1.0
                winner_mark = "  ← winner" if version == winner else ""
                print(f"{version:<25} {comp:<18,.0f} {swap:<18,.0f} {ratio:.2f}x{winner_mark}")
    print()
