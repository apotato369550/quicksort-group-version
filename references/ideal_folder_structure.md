**Pipeline structure:**
```
project/
│
├── datagen.py          # generates all test arrays
├── variants.py         # v1, v2, v3 quicksort + baselines (Lomuto, Hoare, Median-of-3)
├── metrics.py          # counts comparisons, swaps
├── visualizations.py          # creates graphs based on results
│
└── scripts/
    ├── phase1.py       # coefficient search
    └── phase2.py       # comparison vs baselines