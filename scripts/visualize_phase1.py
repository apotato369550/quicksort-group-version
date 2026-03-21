# run this: python scripts/visualize_phase1.py

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from visualizations import plot_alpha_sensitivity, plot_v2v3_grid_sensitivity

plot_alpha_sensitivity("results/phase1.csv")
plot_v2v3_grid_sensitivity("results/phase1.csv")
