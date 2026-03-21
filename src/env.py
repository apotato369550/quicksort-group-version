import os

def load_env(path=None):
    if path is None:
        path = os.path.join(os.path.dirname(__file__), '..', '.env')
    env = {}
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    env[k.strip()] = v.strip()
    return env

def simplex_grid(step):
    """Generate all (a, b, c) tuples where a+b+c=1.0, values from {0, step, 2*step, ..., 1.0}."""
    # Use integer arithmetic to avoid float precision issues
    step_inv = int(round(1.0 / step))
    result = []
    for i in range(step_inv + 1):
        for j in range(step_inv + 1 - i):
            k = step_inv - i - j
            a = i / step_inv
            b = j / step_inv
            c = k / step_inv
            result.append((a, b, c))
    return sorted(result)

def write_best_params(v1_alpha, v2_tuple, v3_tuple, v4_alpha):
    """Write BEST_V1_ALPHA, BEST_V2, BEST_V3, BEST_V4_ALPHA to .env file."""
    path = os.path.join(os.path.dirname(__file__), '..', '.env')
    env = {}

    # Load existing .env if it exists
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    env[k.strip()] = v.strip()

    # Update parameters
    env['BEST_V1_ALPHA'] = str(v1_alpha)
    env['BEST_V2'] = ','.join(str(x) for x in v2_tuple)
    env['BEST_V3'] = ','.join(str(x) for x in v3_tuple)
    env['BEST_V4_ALPHA'] = str(round(v4_alpha, 4))

    # Write back to file
    with open(path, 'w') as f:
        for key, value in sorted(env.items()):
            f.write(f'{key}={value}\n')

def get_config():
    env = load_env()
    trials = int(env.get('TRIALS', 1000))
    sizes = [int(x) for x in env.get('SIZES', '10,100,1000').split(',')]
    alphas = [float(x) for x in env.get('ALPHAS', '0.0,0.25,0.5,0.75,1.0').split(',')]
    best_v1_alpha = float(env.get('BEST_V1_ALPHA', 0.5))
    best_v2 = tuple(float(x) for x in env.get('BEST_V2', '0.33,0.33,0.34').split(','))
    best_v3 = tuple(float(x) for x in env.get('BEST_V3', '0.33,0.33,0.34').split(','))
    best_v4_alpha = float(env.get('BEST_V4_ALPHA', 0.5))
    workers = int(env.get('WORKERS', os.cpu_count() or 4))
    v2_grid_step = float(env.get('V2_GRID_STEP', 0.25))
    v3_grid_step = float(env.get('V3_GRID_STEP', 0.25))
    return trials, sizes, alphas, best_v1_alpha, best_v2, best_v3, best_v4_alpha, workers, v2_grid_step, v3_grid_step
