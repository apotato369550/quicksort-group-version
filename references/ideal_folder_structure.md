**Pipeline structure:**
src/
├── datagen.py          # generates all test arrays
├── variants.py         # v1, v2, v3 quicksort + baselines (Lomuto, Hoare, Median-of-3)
├── metrics.py          # counts comparisons, swaps
├── visualizations.py          # creates graphs based on results
scripts/
    ├── phase1.py
    ├── phase2.py 
    ├── visualize_phase1.py 
    └── visualize_phase2.py