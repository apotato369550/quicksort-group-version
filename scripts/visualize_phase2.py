# run this: python scripts/visualize_phase2.py

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from visualizations import plot_variant_comparison, plot_comparisons_vs_swaps

plot_variant_comparison("results/phase2.csv")
plot_comparisons_vs_swaps("results/phase2.csv")
