You are helping implement a research prototype for a novel quicksort pivot selection strategy.

All reference snippets are in /references. Read them all before writing any code. They contain the scoring functions, candidate selection logic, pipeline structure, and metric counting approach. Treat them as the source of truth for implementation details — do not deviate from the patterns established there.

## What to build

**datagen.py** — data generation utilities. Five distributions. Details in references.

**metrics.py** — a Counter class that tracks comparisons and swaps. Injected into sorting functions. Details in references.

**variants.py** — contains:
- The three scoring functions (position, value, range coverage)
- score_v1 and score_v2 combined scoring functions
- get_candidates using degree k
- select_pivot for v1, v2, v3 with fallback thresholds
- Quicksort implementations for v1, v2, v3
- Baseline implementations: median of three, Hoare, Lomuto
- All quicksort variants must accept a Counter instance and call it on every comparison and swap

**scripts/phase1.py** — CLI script. Sweeps coefficients across all distributions and sizes. Dumps results to results/phase1.csv.

**scripts/phase2.py** — CLI script. Takes best coefficients as constants at the top of the file (placeholders for now). Runs all variants including baselines. Dumps to results/phase2.csv.

## Constraints

- Standard library only. No numpy, no pandas, no external dependencies.
- Every sorting function must work on a copy of the input — do not mutate the original.
- results/ directory should be created automatically if it doesn't exist.
- All scripts must be runnable as: python scripts/phase1.py and python scripts/phase2.py from the project root.
- Do not over-engineer. No classes for the sorters, no config files, no argparse unless trivially simple. Keep it flat and readable.

## What NOT to do

- Do not invent implementation details not present in the references.
- Do not add logging frameworks, type hints, or docstrings beyond a single line per function.
- Do not optimize prematurely. Correctness first.

When in doubt, refer to /references. Ask for clarification before assuming.