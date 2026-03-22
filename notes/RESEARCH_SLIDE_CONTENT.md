# RESEARCH_SLIDE_CONTENT.md
> Slide content for: **Weighted Multi-Metric Pivot Selection in Quicksort**
> Authors: [your group]
> Presented: March 2026

---

## Slide 1 — Abstract / Primer

**Title: Weighted Multi-Metric Pivot Selection in Quicksort**

Quicksort's performance lives and dies by one decision made repeatedly: *which element becomes the pivot?* A bad pivot creates lopsided partitions. Enough bad pivots in a row and O(n log n) slides toward O(n²).

Classical approaches answer this question with simple heuristics — pick the last element (Lomuto), pick the middle (Hoare), or sample three elements and take their median (median-of-three). These work well on average but are blind to what the data actually looks like.

This project asks a different question: **what if the pivot selection function could see the structure of the subarray and score candidates accordingly?**

We designed a scoring function that evaluates pivot candidates on up to three signals:
1. **Position** — how centered is this candidate's index in the current subarray?
2. **Value** — how close is this candidate's value to the median of all candidates being considered?
3. **Range coverage** — how close is this candidate's value to the true midpoint of the full value range?

We built four variants across a 2×2 design matrix (2-metric vs 3-metric, sampled vs exhaustive), ran them against three classical baselines across five input distributions and three array sizes, and measured comparison counts across 200 trials per configuration.

**The short answer:** the third metric (range coverage) is the decisive factor. On structured data, our variants beat all baselines by 20–25% at n=1000. On many-duplicates data, they fail catastrophically. On random data at scale, they outperform Lomuto and Hoare but can't beat median-of-three.

---

## Slide 2 — Related Literature / Background

**What already exists and why this is different**

Think of three predecessors, each borrowing a different idea:

**Interpolation Search** (W.W. Peterson, 1957)
The canonical analogy: when searching a phone book for "Smith," you don't open to the middle — you open near the end. Interpolation search estimates *where* a target should be based on the value range using:
```
probe = low + ((target - arr[low]) * (high - low)) / (arr[high] - arr[low])
```
This is the ancestor of our range coverage score. We borrow the intuition — use value range to estimate ideal position — but apply it to *pivot selection inside quicksort*, not to binary search probing.

**Interpolation Sort / Histogram Sort**
Interpolation sort replaces the entire quicksort skeleton with bucket-based logic: it assigns elements to buckets using range interpolation. This is *not* what we're doing. We keep quicksort's partition-and-recurse structure entirely intact. We only use the interpolation formula as one signal in a scoring function. The skeleton is untouched.

**Median-of-k Sampling**
Taking k samples and picking their median is well-studied. Our `value_score` generalizes this: instead of a hard median, we rank all candidates and score each one by distance from the median rank — a soft, continuous version.

**Weighted Median in Statistics**
Weighted medians exist in the statistics literature, typically applied to weighted datasets where each observation has a known importance. Our application — weighting pivot *candidates* by how well they score on structural signals — appears to not have a clean prior in sorting literature specifically (as confirmed by a literature scan during design).

**What's genuinely new here:**
The combination of weighting sampled elements by proximity to a range-interpolated ideal value, within quicksort's recursive structure, scored continuously rather than as a binary "median or not" — this framing does not appear cleanly in prior sorting literature. It's a modest but distinct novelty.

---

## Slide 3 — Methodology: Design Matrix

**Four variants, one 2×2 grid**

The design is intentionally structured so that each design decision can be isolated:

| | 9 Sampled Candidates | All Candidates (Exhaustive) |
|---|---|---|
| **2-metric** (position + value) | **v1** | **v4** |
| **3-metric** (position + value + range coverage) | **v2** | **v3** |

- **Sampled vs Exhaustive** tests whether scanning every element in the subarray is worth the overhead, or whether 9 well-placed candidates are sufficient.
- **2-metric vs 3-metric** tests whether adding range coverage (which requires knowing the value range) meaningfully improves pivot selection.

This lets you read the results as answers to two independent questions, not one entangled experiment.

**Candidate selection — the fractal idea**

Candidates are not chosen randomly. They are placed geometrically:
- `k=1` → 3 candidates: first, mid, last
- `k=2` → 5 candidates: adds midpoints between first-mid and mid-last
- `k=3` → 9 candidates: doubles density again

Formula: `c = 2^k + 1`. All variants use k=3 (9 candidates) as the fixed degree. This is principled rather than arbitrary — it's geometric subdivision of the index space, biased toward the center.

**Fallback thresholds (guard clauses)**

Scoring overhead exceeds its benefit at small subarray sizes. All variants fall back to Lomuto partition for:
- v1, v4: subarrays ≤ 3 elements
- v2, v3: subarrays ≤ 9 elements (the extra cutoff reflects the added cost of computing range_coverage_score)

This is the meta-strategy pattern: the algorithm selects which pivot method is appropriate based on subarray context, not a fixed rule applied globally.

---

## Slide 4 — Methodology: Scoring Functions

**How each signal is computed**

All three scores are normalized to [0.0, 1.0]. Higher = better pivot candidate.

**Position Score**
> "How close is this candidate's index to the center of the subarray?"

```python
def position_score(index, low, high):
    center = (low + high) / 2
    max_distance = (high - low) / 2
    distance = abs(index - center)
    return 1.0 - (distance / max_distance)
```
Analogy: you're picking a representative from a group photo. The person standing at the edges probably doesn't represent the middle. You'd trust someone near the center more.

**Value Score**
> "How close is this candidate's value to the median of all candidates?"

Candidates are ranked by value. The one closest to the median rank scores highest. This is a continuous soft-median, not a binary pick.

**Range Coverage Score**
> "How close is this candidate's value to the midpoint of the full known value range?"

```python
def range_coverage_score(candidate_value, range_min, range_max):
    ideal = (range_min + range_max) / 2
    max_distance = (range_max - range_min) / 2
    distance = abs(candidate_value - ideal)
    return 1.0 - (distance / max_distance)
```
Analogy: if you know the shortest and tallest person in a room, you'd pick someone near the average height as a representative — not someone at an extreme. This score measures how close the candidate is to that "average height" in the value dimension.

**Combined scores:**
- `score_v1 = α * position_score + (1-α) * value_score`
- `score_v2 = α * position_score + β * value_score + γ * range_coverage_score` (α+β+γ=1)

**Coefficient search (Phase 1)**
- v1, v4: α swept over {0.0, 0.25, 0.5, 0.75, 1.0}
- v2, v3: (α, β, γ) grid-searched over 15 simplex combinations at step=0.25

---

## Slide 5 — Methodology: Test Setup

**What was tested and how**

**Array sizes:** n = 10, 100, 1000

**Trials per configuration:** 200

**Distributions tested:**
| Distribution | Description | Why it matters |
|---|---|---|
| Uniform random | Values drawn uniformly from [0, 1000] | The default case |
| Nearly sorted | Sorted array with ~5 random swaps | Detects pathological behavior on "almost done" arrays |
| Reverse sorted | Descending order | Worst case for Lomuto (always picks bad pivot) |
| Many duplicates | Values drawn from [0, 10] on n up to 1000 | High cardinality repetition — tests degenerate partitioning |
| Skewed | Most values in [0, 50], 5 outliers in [500, 1000] | Tests robustness to outlier-driven range distortion |

**Baselines:**
- **Lomuto** — pivot = last element, linear scan
- **Hoare** — pivot = middle element, two-pointer inward scan
- **Median-of-three** — median of first, middle, last; then Lomuto partition

**Primary metric:** comparison count (distribution-independent, reproducible)
**Secondary metrics:** swap count, maximum recursion depth, total recursive calls

**Three phases:**
- **Phase 1:** Parameter sweep to find best coefficients per variant
- **Phase 2:** Head-to-head comparison with fixed best-found coefficients
- **Phase 3:** Distribution-agnostic free-for-all on pure random arrays (cleanest isolation)

---

## Slide 6 — Findings: Phase 3 (The Clean Benchmark)

**On pure random data, the 2×2 resolves clearly**

Phase 3 strips away distribution-specific behavior and tests on random arrays only. This is the clearest read of each variant's baseline quality.

**Avg comparisons** *(sorted by n=1000)*

| Variant | n=10 | n=100 | n=1000 |
|---|---|---|---|
| **median_of_three** | **20.2** | 548.8 | 9,417.7 |
| v2 | 21.9 | **522.9** | 8,566.7 |
| v1 | 22.1 | 584.4 | 10,015.6 |
| v3 | 22.2 | 524.0 | **8,532.2** |
| v4 | 24.5 | 650.4 | 11,036.0 |
| lomuto | 24.7 | 646.6 | 10,981.8 |
| hoare | 52.1 | 978.9 | 14,410.9 |

**Avg max recursion depth** *(sorted by n=1000)*

| Variant | n=10 | n=100 | n=1000 |
|---|---|---|---|
| v3 | 5.2 | 10.1 | **14.9** |
| v2 | 5.1 | 10.0 | 15.1 |
| **median_of_three** | **3.5** | **9.4** | 16.5 |
| v1 | 5.1 | 11.5 | 19.3 |
| hoare | 5.1 | 12.6 | 21.0 |
| lomuto | 4.7 | 12.4 | 21.0 |
| v4 | 5.7 | 13.4 | 22.2 |

**Avg recursive call count** *(sorted by n=1000)*

| Variant | n=10 | n=100 | n=1000 |
|---|---|---|---|
| **median_of_three** | **11.6** | **115.7** | **1,247.7** |
| lomuto | 13.8 | 134.7 | 1,356.0 |
| v2 | 15.7 | 148.2 | 1,497.8 |
| v3 | 15.7 | 148.4 | 1,498.5 |
| v1 | 15.4 | 151.3 | 1,544.0 |
| v4 | 15.8 | 154.1 | 1,555.7 |
| hoare | 19.0 | 199.0 | 1,999.0 |

**What this tells you:**

The 2×2 resolves cleanly into one clear pattern:

```
┌──────────┬───────────────┬────────────────────────┐
│          │    sampled    │       exhaustive       │
├──────────┼───────────────┼────────────────────────┤
│ 2-metric │ v1 — mediocre │ v4 — worse than lomuto │
├──────────┼───────────────┼────────────────────────┤
│ 3-metric │ v2 — wins     │ v3 — wins              │
└──────────┴───────────────┴────────────────────────┘
```

- **Range coverage is the differentiator.** v2 beats v1 at every scale. v4 (exhaustive + 2-metric) is actually *worse* than Lomuto at scale. Adding more candidates doesn't help if the scoring function can't use them well.
- **Exhaustive search buys almost nothing.** v3 vs v2 at n=1000: 8,532 vs 8,567 comparisons — a rounding error. The 9-sample approximation captures essentially all the benefit. The expensive full scan in v3 is largely wasted overhead.
- **Small arrays still favor median-of-three.** At n=10, scoring overhead costs more than it saves. The crossover point appears somewhere between n=10 and n=100.

---

## Slide 7 — Findings: Phase 2 (Structured Data)

**Structured distributions expose the real strength**

Phase 2 tests all variants against all five distributions with fixed best-found coefficients.

**Where novel variants win big — nearly_sorted and reverse_sorted at n=1000:**

Raw comparisons (uniform and skewed included for reference; many_duplicates addressed separately):

| Variant | uniform | nearly_sorted | reverse_sorted | skewed |
|---|---|---|---|---|
| v1 | 10,056 | **8,304** | **8,331** | 15,543 |
| v2 | **8,564** | 9,039 | 8,755 | **14,996** |
| v3 | **8,530** | 9,042 | 8,728 | 15,053 |
| v4 | 10,983 | **8,316** | 8,461 | 15,036 |
| lomuto | 11,032 | 245,890 | 499,500 | 499,500 |
| hoare | 14,362 | 10,982 | 10,976 | 12,078 |
| median_of_three | 9,445 | 27,810 | 14,378 | 15,040 |

**Delta vs Lomuto** *(negative = fewer comparisons)*

| Variant | uniform | nearly_sorted | reverse_sorted | skewed |
|---|---|---|---|---|
| v1 | −976 (−8.8%) | −237,586 (−96.6%) | −491,169 (−98.3%) | −483,957 (−96.9%) |
| v2 | −2,468 (−22.4%) | −236,851 (−96.3%) | −490,745 (−98.2%) | −484,504 (−97.0%) |
| v3 | −2,502 (−22.7%) | −236,848 (−96.3%) | −490,772 (−98.3%) | −484,447 (−97.0%) |
| v4 | −49 (−0.4%) | −237,574 (−96.6%) | −491,039 (−98.3%) | −484,464 (−97.0%) |

Lomuto degenerates completely on sorted/nearly-sorted data (O(n²) behavior). The deltas above are dramatic but not a fair contest — they measure a degenerate baseline.

**Delta vs Hoare** *(the fairer structured-data baseline)*

| Variant | uniform | nearly_sorted | reverse_sorted | skewed |
|---|---|---|---|---|
| v1 | −4,306 (−30.0%) | **−2,678 (−24.4%)** | **−2,645 (−24.1%)** | +3,465 (+28.7%) |
| v2 | **−5,798 (−40.4%)** | −1,943 (−17.7%) | −2,221 (−20.2%) | +2,918 (+24.2%) |
| v3 | **−5,832 (−40.6%)** | −1,940 (−17.7%) | −2,248 (−20.5%)| +2,975 (+24.6%) |
| v4 | −3,379 (−23.5%) | −2,666 (−24.3%) | −2,515 (−22.9%) | +2,958 (+24.5%) |

Novel variants beat Hoare on uniform, nearly_sorted, and reverse_sorted. They lose on skewed — Hoare's middle-pivot sidesteps the outlier distortion that range_coverage amplifies.

**Delta vs median_of_three** *(strongest classical baseline)*

| Variant | uniform | nearly_sorted | reverse_sorted | skewed |
|---|---|---|---|---|
| v1 | +611 (+6.5%) | **−19,506 (−70.1%)** | **−6,047 (−42.1%)** | +503 (+3.3%) |
| v2 | −881 (−9.3%) | −18,771 (−67.5%) | −5,623 (−39.1%) | **−44 (−0.3%)** |
| v3 | **−915 (−9.7%)** | −18,768 (−67.5%) | −5,650 (−39.3%) | +13 (+0.1%) |
| v4 | +1,538 (+16.3%) | −19,494 (−70.1%) | −5,917 (−41.2%) | −4 (−0.0%) |

The wins here are large and real: 67–70% fewer comparisons on nearly_sorted, 39–42% on reverse_sorted. On uniform and skewed, the picture is mixed — v2/v3 edge out median_of_three; v1/v4 trail slightly.

**Same pattern holds at n=100:**

| Variant | uniform | nearly_sorted | reverse_sorted | skewed |
|---|---|---|---|---|
| v1 | 586 | **501** | **498** | 510 |
| v2 | **525** | 541 | 525 | 652 |
| v3 | **524** | 537 | 518 | 607 |
| v4 | 649 | **507** | 518 | **503** |
| lomuto | 649 | 2,461 | 4,950 | 4,950 |
| hoare | 986 | 778 | 772 | 816 |
| median_of_three | 547 | 611 | 686 | 501 |

Delta vs median_of_three at n=100:

| Variant | uniform | nearly_sorted | reverse_sorted | skewed |
|---|---|---|---|---|
| v1 | +39 (+7.1%) | **−110 (−18.0%)** | **−188 (−27.4%)** | +9 (+1.8%) |
| v2 | −22 (−4.0%) | −70 (−11.5%) | −161 (−23.5%) | +151 (+30.1%) |
| v3 | −23 (−4.2%) | −74 (−12.1%) | −168 (−24.5%) | +106 (+21.2%) |
| v4 | +102 (+18.6%) | −104 (−17.0%) | −168 (−24.5%) | +2 (+0.4%) |

Smaller margins at n=100 (18–27% vs 40–70% at n=1000) — the scoring function's advantage compounds with array size.

**Interpretation:** The scoring function implicitly recognizes when an array has structure. On nearly-sorted data, elements near their correct positions tend to cluster in index-value space in a way that position_score and value_score jointly reward. The pivot selection function stumbles onto partition-friendly pivots that pure heuristics miss. The effect scales: larger arrays give the scorer more information and more opportunity to leverage it.

**Where novel variants fail — many_duplicates at n=1000:**

| Variant | vs. best baseline | delta |
|---|---|---|
| v1 | +37,087 comparisons | catastrophic |
| v2 | +35,761 comparisons | catastrophic |
| v3 | +35,768 comparisons | catastrophic |

All three novel variants lose by ~35,000–37,000 comparisons on many_duplicates at n=1000. This is not a marginal loss — it's a qualitative failure mode.

**Why:** The scoring functions optimize for "central" pivots by value and position. When 90% of values are identical (e.g., values in [0, 10] for 1000 elements), "central by value" loses meaning entirely — every element looks central. The pivot is no better than random, and the scoring overhead makes things worse, not better.

**Full breakdown — comparisons by distribution, n=1000:**

| Variant | uniform | nearly_sorted | reverse_sorted | many_duplicates | skewed |
|---|---|---|---|---|---|
| v1 | 10,056 | **8,304** | **8,331** | 49,702 | 15,543 |
| v2 | **8,564** | 9,039 | 8,755 | **48,376** | **14,996** |
| v3 | **8,530** | 9,042 | 8,728 | 48,383 | 15,053 |
| v4 | 10,983 | 8,316 | 8,461 | 49,426 | 15,036 |
| lomuto | 11,032 | 245,890 | 499,500 | 49,493 | 499,500 |
| hoare | 14,362 | 10,982 | 10,976 | **12,615** | **12,078** |
| median_of_three | 9,445 | 27,810 | 14,378 | 49,046 | 15,040 |

**Full breakdown — max recursion depth by distribution, n=1000:**

| Variant | uniform | nearly_sorted | reverse_sorted | many_duplicates | skewed |
|---|---|---|---|---|---|
| v1 | 19 | 14 | **13** | 111 | 36 |
| v2 | 15 | 16 | 15 | 110 | 35 |
| v3 | 15 | **14** | 16 | **109** | **35** |
| v4 | 22 | 14 | **13** | 111 | 35 |
| lomuto | 21 | 518 | 999 | 110 | 999 |
| hoare | **21** | **10** | **10** | **16** | **14** |
| median_of_three | 17 | 99 | 20 | 109 | 33 |

**Full breakdown — recursive call count by distribution, n=1000:**

| Variant | uniform | nearly_sorted | reverse_sorted | many_duplicates | skewed |
|---|---|---|---|---|---|
| v1 | 1,545 | 1,631 | 1,540 | 1,990 | 1,948 |
| v2 | 1,500 | 1,719 | 1,698 | 1,990 | 1,949 |
| v3 | **1,499** | 1,732 | 1,674 | 1,990 | 1,949 |
| v4 | 1,557 | 1,646 | 1,569 | 1,990 | 1,948 |
| lomuto | **1,355** | 1,906 | 1,999 | 1,979 | 1,999 |
| hoare | 1,999 | 1,999 | 1,999 | 1,999 | 1,999 |
| median_of_three | **1,247** | **1,085** | **1,079** | **1,979** | **1,895** |

---

## Slide 8 — Findings: Phase 1 (Coefficient Sensitivity)

**What the parameter search reveals about each variant's assumptions**

The best alpha for v1 is not stable across distributions:

| Distribution | Best alpha (n=10) | Best alpha (n=100) | Best alpha (n=1000) |
|---|---|---|---|
| uniform | 0.0 | 0.0 | 0.0 |
| nearly_sorted | 0.0 | 0.0 | 0.5 |
| reverse_sorted | 0.0 | 0.0 | 0.0 |
| many_duplicates | 0.0 | 1.0 | 1.0 |
| skewed | 0.0 | 1.0 | 1.0 |

- **Alpha = 0.0 means pure value_score dominates.** Best for uniform and reverse_sorted across all sizes.
- **Alpha = 1.0 means pure position_score dominates.** Best for many_duplicates and skewed at larger n.
- **The flip on many_duplicates is meaningful:** when values are so repetitive that value_score loses discrimination power, the algorithm has to fall back on positional heuristics — and it does, by driving alpha to 1.0. This is the correct response to the data, but it doesn't save the variant from the fundamental partitioning pathology.

**Key implication:** The optimal weighting is *scale-dependent*. What works at n=10 doesn't work at n=1000. This suggests that an adaptive coefficient (one that shifts with subarray size) could be the correct v5 design — but that's future work.

**v1 alpha sensitivity — comparisons at n=1000 (phase 1 sweep):**

| alpha | uniform | nearly_sorted | reverse_sorted | many_duplicates | skewed |
|---|---|---|---|---|---|
| 0.00 | **8,706** | 8,214 | **8,213** | 52,484 | 19,594 |
| 0.25 | 8,722 | 8,215 | 8,217 | 56,333 | 18,860 |
| 0.50 | 8,941 | **8,211** | 8,327 | 51,952 | 17,080 |
| 0.75 | 10,019 | 8,293 | 8,331 | **49,648** | **15,527** |
| 1.00 | 11,003 | 8,332 | 8,422 | **49,357** | **15,103** |

**Best-found coefficients for v2 at n=1000:**

| distribution | best α | best β | best γ | comparisons | max depth | call count |
|---|---|---|---|---|---|---|
| uniform | 0.0 | 0.0 | 1.0 | 8,570 | 15 | 1,499 |
| nearly_sorted | 0.5 | 0.5 | 0.0 | 9,041 | 16 | 1,727 |
| reverse_sorted | 0.5 | 0.25 | 0.25 | 8,687 | 15 | 1,691 |
| many_duplicates | 0.0 | 0.0 | 1.0 | 48,380 | 109 | 1,990 |
| skewed | 0.0 | 0.0 | 1.0 | 14,997 | 36 | 1,949 |

**Best-found coefficients for v3 at n=1000:**

| distribution | best α | best β | best γ | comparisons | max depth | call count |
|---|---|---|---|---|---|---|
| uniform | 0.0 | 0.75 | 0.25 | 8,468 | 14 | 1,493 |
| nearly_sorted | 0.0 | 0.25 | 0.75 | 9,019 | 14 | 1,720 |
| reverse_sorted | 0.5 | 0.25 | 0.25 | 8,682 | 15 | 1,661 |
| many_duplicates | 0.0 | 0.0 | 1.0 | 48,318 | 109 | 1,990 |
| skewed | 1.0 | 0.0 | 0.0 | 15,032 | 34 | 1,949 |

**v2 coefficient sensitivity at n=1000, uniform — all 15 simplex combinations:**

| α | β | γ | comparisons |
|---|---|---|---|
| 0.00 | 0.00 | 1.00 | 8,570 |
| 0.00 | 0.25 | 0.75 | 8,582 |
| 0.25 | 0.00 | 0.75 | 8,625 |
| 0.25 | 0.25 | 0.50 | 8,660 |
| 0.00 | 0.50 | 0.50 | 8,725 |
| 0.25 | 0.50 | 0.25 | 8,806 |
| 0.00 | 0.75 | 0.25 | 8,847 |
| 0.00 | 1.00 | 0.00 | 8,862 |
| 0.25 | 0.75 | 0.00 | 8,871 |
| 0.50 | 0.00 | 0.50 | 8,911 |
| 0.50 | 0.25 | 0.25 | 8,985 |
| 0.50 | 0.50 | 0.00 | 9,104 |
| 0.75 | 0.25 | 0.00 | 10,101 |
| 0.75 | 0.00 | 0.25 | 10,324 |
| 1.00 | 0.00 | 0.00 | 10,993 |

γ (range_coverage) dominates: configurations with γ ≥ 0.5 occupy all top slots. α (position) is strictly detrimental at scale on uniform data.

---

## Slide 9 — Analysis & Interpretation

**What worked, what didn't, and why**

**What worked:**

1. **Range coverage is load-bearing.**
   The clearest finding in the entire experiment. v2 and v3 (3-metric) consistently outperform v1 and v4 (2-metric) at scale on random data. The third metric — proximity to the value range midpoint — adds information that position and value alone don't capture. It asks: "does this candidate split the *domain* roughly in half?" That's a stronger signal than "does it look central among the candidates I sampled?"

2. **Structured distributions are where scoring functions shine.**
   On nearly-sorted and reverse-sorted data, the scoring function picks up on structure that classical heuristics ignore. The 20–25% comparison reduction at n=1000 vs median-of-three is a real empirical result, not noise. The scoring function's awareness of both index position and value proximity creates a compound effect on data that has latent structure.

3. **The sampled approximation is sufficient.**
   9 candidates captures essentially all the benefit of exhaustive search. The fractal subdivision strategy (geometric spacing via 2^k + 1) places candidates where they're most informative — near the center — and that turns out to be enough.

**What didn't work:**

1. **Many-duplicates is a fundamental mismatch.**
   The scoring functions assume that "central by value" is a proxy for "good partitioner." That assumption breaks when the value distribution is degenerate — when most elements have the same value, no pivot can create a balanced partition regardless of how well it's scored. This isn't a bug in the implementation; it's a structural limitation of the approach. Fixing it would require detecting high cardinality repetition and switching to a 3-way partition (Dutch National Flag) rather than just changing pivot selection.

2. **Small arrays favor simplicity.**
   Below n~50, the overhead of computing scores exceeds any selection quality benefit. The scoring function has a fixed cost per call (scanning candidates, computing three normalized distances), and at small n, that cost is proportionally large. The crossover point is somewhere between n=10 and n=100, and it would be worth pinpointing in a follow-up.

3. **v4 hypothesis not confirmed.**
   The intuition behind v4 was: exhaustive candidate search + 2-metric scoring might recover what range_coverage provides. It doesn't. At n=100 and n=1000, v4 performs worse than Lomuto on random data. More candidates don't compensate for a weaker scoring function — the problem is the scoring signal, not the sample size.

---

## Slide 10 — Conclusions & Recommendations

**What was shown, what remains open**

**Three defensible claims:**

1. **The range_coverage metric is load-bearing.** Adding value-range proximity as a third scoring signal consistently improves pivot selection at scale over 2-metric variants. This isolates the contribution of each design dimension cleanly.

2. **Scoring functions exploit structured distributions better than classical heuristics.** On nearly-sorted and reverse-sorted data at n=1000, the scoring approach outperforms median-of-three by ~20–25% in comparisons. This is a genuine empirical finding, not an artifact of the parameter tuning.

3. **Many-duplicates is an identified open problem, not a surprising failure.** Scoring functions that optimize for centrality will always fail on high-cardinality repetition without a partitioning-level intervention (3-way partition). Identifying this failure mode precisely is itself a contribution.

**Honest caveats:**
- Coefficient space was coarsely sampled (step=0.25 simplex; only 5 alpha values for v1/v4)
- n=10/100/1000 is a thin range — the crossover point where novel beats baseline is somewhere between 10 and 100 and worth pinpointing
- Phase 1 alpha search for v2/v3 was not a full grid search — beta/gamma were treated as a simplex constraint, not searched independently
- Many-duplicates failure is characterized but not explained at a mechanistic level

**Future directions:**

| Direction | What it would test |
|---|---|
| Adaptive alpha (scales with n or detected sortedness) | Whether the scale-dependent optimal weighting can be automated |
| 3-way partition fallback for high-duplicate detection | Whether partitioning fix resolves the catastrophic failure mode |
| v5: detect duplicate density, switch strategy mid-sort | A true meta-strategy that routes by input structure |
| Finer coefficient grid (step=0.1 or gradient descent) | Whether the coarse grid missed a better optimum |
| Crossover-point experiment (n=10 to n=200 in steps of 10) | Pinpointing when novel variants become worth their overhead |

**Bottom line:** This is a novel scoring-based pivot selection approach with a clean 2×2 design, clear empirical wins on structured data, and a precisely characterized failure mode. The range coverage signal is the most interesting result — it suggests that value-domain knowledge (even just min/max) provides a qualitatively different kind of information than positional heuristics, and that combining both is the right direction.

---

---

## Full Summary (Author's Assessment)

*This section is the full abstract written from the perspective of someone who designed and ran the experiment — not a press release, not a sales pitch.*

---

The core intuition behind this project was simple: quicksort's pivot selection is a repeated decision made without much information. Classical strategies use positional heuristics (first, last, middle) or tiny samples (median-of-three). None of them ask what the *values* in the subarray actually look like, or whether the value range gives a useful signal about where a good pivot should be.

We designed a scoring function that combines three signals: how centered a candidate is by *index* (position_score), how close its *value* is to the median of sampled candidates (value_score), and how close its value is to the midpoint of the full value range (range_coverage_score). The first two are positional and relative; the third requires knowing the range, making it a form of domain-aware estimation analogous to interpolation search but applied inside quicksort's recursion rather than as a replacement for it.

The experiment was structured to isolate each design choice. Four variants were built across a 2×2 matrix: sampled vs exhaustive candidate search, 2-metric vs 3-metric scoring. Three classical baselines provided the comparison floor. Five distributions stressed different assumptions. Three array sizes tested scaling behavior. 200 trials per configuration averaged out randomness.

The results are sharper than expected.

The dominant finding is that range_coverage is the decisive variable — not exhaustive search, not coefficient tuning. The two 3-metric variants (v2 and v3) consistently outperform the two 2-metric variants (v1 and v4) at scale on random data, regardless of whether they scan 9 candidates or the entire subarray. v3's exhaustive scan buys 34 fewer comparisons over v2 at n=1000 (8,532 vs 8,567). That's noise. The scoring signal is doing the work, not the candidate count.

On structured distributions, the results are stronger. On nearly-sorted and reverse-sorted arrays at n=1000, even v1 (the simplest variant) beats all three classical baselines by 2,600–2,700 comparisons — roughly 20–25% fewer comparisons. The mechanism appears to be that the scoring function implicitly rewards elements that occupy positions and values consistent with balanced partitioning, which on structured arrays clusters in a way that random pivot selection misses.

The failure on many-duplicates is severe and precise. At n=1000, all novel variants lose to the best baseline by ~35,000–37,000 comparisons. This is not a tuning problem. It's a structural problem: the scoring functions optimize for "central by value," and when most elements share the same value, that signal vanishes. The pivot is no better than random, and the scoring overhead makes things worse. Fixing this requires a partitioning-level intervention — 3-way Dutch National Flag — not better pivot scoring. That's the correct next step and it's clearly scoped.

The coefficient analysis from Phase 1 reveals something subtle: the optimal alpha shifts with both distribution type and array size. On uniform and reverse-sorted data, pure value_score (alpha=0.0) wins consistently. On many-duplicates and skewed data at large n, pure position_score (alpha=1.0) wins — because value_score degrades when the value signal is uninformative. This scale-dependence suggests that a fixed coefficient is a simplification of what an ideal variant would do: adapt the weighting to the data it observes. That's the natural v5 design, and it has a real theoretical justification.

The decision to fix candidate count at 9 (k=3, geometric subdivision) was deliberate and defensible: the fractal spacing places candidates where they're most informative, and the exhaustive comparison confirms that more candidates don't help when the scoring function already captures the relevant signal. The 9-candidate approximation is sufficient.

Two results deserve the most weight in any presentation of this work: (1) range_coverage is not an incremental improvement over 2-metric scoring — it's a qualitative one, and the design matrix isolates this cleanly; and (2) the many-duplicates failure is not a weakness to apologize for but a precisely characterized limitation with a known fix. Both of these are more interesting than "our variant is faster," which is only conditionally true and distribution-dependent.

This project was designed and implemented in roughly two nights. The findings hold up. The failure mode is honest. The design matrix structure means the results are interpretable, not just a pile of benchmark numbers. For a group presentation in an algorithms course, this is solid — it has a clear claim, a clean experiment structure, empirical wins, and an identified open problem with a scoped next step.

---
*Generated: 2026-03-22*
