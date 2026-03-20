"""
ASCII-based terminal visualizations for quicksort research prototype.
Reads CSV data and prints formatted tables to stdout.

Functions:
  - plot_alpha_sensitivity(csv_path): Alpha parameter sensitivity analysis
  - plot_variant_comparison(csv_path): Variant performance comparison
  - plot_comparisons_vs_swaps(csv_path): Comparisons vs swaps tradeoff analysis
"""

import csv
from collections import defaultdict


def plot_alpha_sensitivity(csv_path):
    """
    Reads phase1.csv and prints alpha sensitivity by distribution.

    Displays: for each distribution, a table showing comparisons at each alpha value.
    Grouped by distribution, shows alpha vs comparisons.

    Args:
        csv_path: Path to phase1.csv
    """
    data = defaultdict(list)

    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            dist = row['distribution']
            alpha = float(row['alpha'])
            comparisons = int(row['comparisons'])
            data[dist].append((alpha, comparisons))

    print("\nAlpha Sensitivity by Distribution")
    print("=" * 60)

    for distribution in sorted(data.keys()):
        print(f"\n{distribution.upper()}")
        print("-" * 40)
        print(f"{'Alpha':<15} {'Comparisons':<15}")
        print("-" * 40)

        # Sort by alpha for readability
        sorted_data = sorted(data[distribution], key=lambda x: x[0])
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
