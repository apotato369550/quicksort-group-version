# Quicksort Variant Research

Benchmarking a weighted multi-metric pivot selection strategy against classical quicksort implementations. Four custom variants (v1, v2, v3, v4) are compared to Lomuto, Hoare, and median-of-three baselines across five data distributions and three array sizes.

## Quick Start

No dependencies—pure stdlib. Copy `.env.example` to `.env` to override defaults, then:

```bash
# Phase 1: optimize coefficients
python scripts/phase1.py
python scripts/visualize_phase1.py

# Phase 2: compare all variants with best parameters
python scripts/phase2.py
python scripts/visualize_phase2.py
python scripts/summarize_results.py

# Phase 3: distribution-agnostic free-for-all
python scripts/phase3.py
python scripts/visualize_phase3.py
```

Results are written to `results/`.

## Project Structure

- **src/variants.py** — All quicksort implementations: scoring functions, pivot selectors, drivers, and baselines
- **src/datagen.py** — Five test distributions: uniform, nearly_sorted, reverse_sorted, many_duplicates, skewed
- **src/metrics.py** — OperationCounter: tracks comparisons, swaps, maximum recursion depth (`max_depth`), and total recursive invocations (`call_count`)
- **src/env.py** — Config loader from .env with defaults
- **src/visualizations.py** — ASCII table rendering
- **scripts/phase1.py** — Grid search over alpha values for v1
- **scripts/phase2.py** — Variant comparison with fixed best parameters
- **scripts/visualize_phase1.py** / **phase2.py** — Terminal output
- **scripts/summarize_results.py** — Human-readable summary with winner tables; outputs `results/summary.txt`
- **scripts/phase3.py** — Distribution-agnostic free-for-all benchmark across all distributions
- **scripts/visualize_phase3.py** — Terminal visualization of phase 3 results

## Variants

**v1**: Position + value score, single coefficient (alpha), 9 sampled candidates
```
score = alpha * position_score + (1 - alpha) * value_score
```

**v2**: Position + value + range coverage, three coefficients (alpha, beta, gamma), 9 sampled candidates
```
score = alpha * position + beta * value + gamma * range_coverage
```

**v3**: Same as v2 but exhaustive—evaluates all candidates in the subarray instead of 9 sampled

**v4**: Same formula as v1 (2-metric, single alpha) but evaluates every element in the subarray exhaustively instead of 9 sampled candidates. True subarray median used as value_score reference.

**Baselines**: Lomuto, Hoare, median-of-three

### Design Matrix

| Candidates evaluated | 9 sampled | All (exhaustive) |
|----------------------|-----------|-----------------|
| 2-metric (α)         | v1        | v4              |
| 3-metric (α, β, γ)   | v2        | v3              |

All variants switch to Lomuto for subarrays ≤ 3 elements (v1, v4) or ≤ 9 elements (v2, v3).

## Configuration

Default `.env` values:

```
TRIALS=200
SIZES=10,100,1000
ALPHAS=0.0,0.25,0.5,0.75,1.0

BEST_V1_ALPHA=0.5
BEST_V2=0.33,0.33,0.34
BEST_V3=0.33,0.33,0.34
BEST_V4_ALPHA=0.5
```

## Benchmark Design

**Phase 1** narrows the coefficient space via grid search. Alpha is swept for v1 and v4 (2-metric variants); (alpha, beta, gamma) is grid-searched for v2 and v3 (3-metric variants).

**Phase 2** compares all seven variants (v1, v2, v3, v4, Lomuto, Hoare, median-of-three) with fixed best-found coefficients.

Primary metric: comparison count. Secondary: swap count.

## Findings

1. **Range coverage is the key metric.** v2 and v3 (3-metric) consistently outperform v1 and v4 (2-metric) at scale on uniform random data. At n=1000, v3 averages ~8,532 comparisons vs v1's ~10,016 and Lomuto's ~10,982. The exhaustive search in v3 vs v2's 9-sample barely differs (8,532 vs 8,567)—the third metric does the work, not the exhaustive scan.

2. **Structured distributions are where novel variants dominate.** On nearly_sorted and reverse_sorted at n=1000, v1 alone beats all baselines by ~2,600–2,700 comparisons (~20–25% fewer). The scoring function implicitly identifies partition-friendly pivots that Lomuto and Hoare miss.

3. **Many-duplicates is a hard failure mode.** All novel variants lose catastrophically on many_duplicates at n=1000 (+35,000–37,000 comparisons vs best baseline). The scoring functions optimize for "central" pivots by value and position, but high-cardinality repetition means centrality doesn't translate to balanced partitions.

4. **v4 hypothesis not confirmed.** Exhaustive 2-metric search (v4) performs no better than or worse than sampled 2-metric (v1) across all tested conditions, and worse than Lomuto at n=100 and n=1000 on random data. The overhead of scanning all candidates doesn't pay off without the range_coverage metric.

5. **Small arrays favor baselines.** At n=10, all novel variants lose to median_of_three. The scoring overhead outweighs any selection quality benefit below ~50 elements.
