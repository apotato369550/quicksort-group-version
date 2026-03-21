# run this: python scripts/visualize_phase3.py

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from visualizations import plot_phase3_comparison

plot_phase3_comparison("results/phase3.csv")
