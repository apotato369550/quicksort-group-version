# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

A benchmark research project investigating whether weighted multi-metric pivot selection can outperform classical quicksort implementations. Four custom variants (v1, v2, v3, v4) are tested against Lomuto, Hoare, and median-of-three baselines across five data distributions and three array sizes.

## Running Things

```bash
# Phase 1: sweep alpha parameter space, outputs results/phase1.csv
python scripts/phase1.py

# Phase 2: compare all variants with best params, outputs results/phase2.csv
python scripts/phase2.py

# Inspect results
python scripts/visualize_phase1.py
python scripts/visualize_phase2.py
python scripts/summarize_results.py
```

No install step — stdlib + no third-party deps. Copy `.env.example` to `.env` to override defaults.

## Architecture

### Two-Phase Benchmark Pipeline

**Phase 1 → Phase 2 → Analysis**

- Phase 1 finds best coefficients for v1 via grid search over `ALPHAS`
- User updates `.env` with chosen values (`BEST_V1_ALPHA`, `BEST_V2`, `BEST_V3`)
- Phase 2 runs all 6 variants with those locked coefficients

### src/ — Core Logic

- **`variants.py`**: All implementations. Two scoring functions (`score_v1`, `score_v2`), three pivot selectors, three quicksort drivers, three baselines. All recursion bottoms out to Lomuto for subarrays ≤ 9 elements.
- **`datagen.py`**: Five distributions — uniform, nearly_sorted, reverse_sorted, many_duplicates, skewed.
- **`metrics.py`**: `OperationCounter` passed into sorts to count comparisons, swaps, maximum recursion depth (`max_depth`), and total recursive function invocations (`call_count`). Primary metric is comparisons. `record_call(depth)` tracks depth at each recursive call.
- **`env.py`**: Loads `.env` with fallback to hardcoded defaults. All scripts read config through here.
- **`visualizations.py`**: ASCII table rendering for terminal output.

### Scoring Logic

`score_v1`: `alpha * position_score + (1 - alpha) * value_score`
- `position_score`: How centered the candidate index is in [low, high]
- `value_score`: How close the candidate value is to the median of candidates

`score_v2`: `alpha * position_score + beta * value_score + gamma * range_coverage_score`
- Adds `range_coverage_score`: proximity to value midpoint of the full range

### Variant Complexity Ladder

| Variant | Candidates evaluated | Scoring params | Cutoff |
|---------|---------------------|----------------|--------|
| v1 | 9 sampled | 2 (alpha) | ≤3 |
| v2 | 9 sampled | 3 (alpha, beta, gamma) | ≤9 |
| v3 | All in subarray | 3 (alpha, beta, gamma) | ≤9 |
| v4 | All in subarray | 2 (alpha) | ≤3 |

### Design Matrix

|           | 9 sampled | exhaustive |
|-----------|-----------|------------|
| 2-metric  | v1        | v4         |
| 3-metric  | v2        | v3         |

v4 trades overhead for exhaustive candidate search while keeping the simpler 2-metric score (like v1). v3 uses all candidates with the more complex 3-metric score. All recursion bottoms out to Lomuto for small subarrays.

## Config Reference (`.env`)

```
TRIALS=1000
SIZES=10,100,1000
ALPHAS=0.0,0.25,0.5,0.75,1.0

BEST_V1_ALPHA=0.5
BEST_V2=0.33,0.33,0.34
BEST_V3=0.33,0.33,0.34
BEST_V4_ALPHA=0.5
```

## Known Gaps (from notes/)

- Phase 1 only sweeps alpha; beta/gamma for v2/v3 are not grid-searched
- Test distributions skew toward patterns that favor position-based selection
- Many-duplicates is a known failure mode for all novel variants at scale. At n=1000, all custom variants suffer catastrophic comparison counts (+35,000–37,000 vs best baseline) due to scoring functions optimizing for centrality by value and position, which fails under high-cardinality repetition.
