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

def get_config():
    env = load_env()
    trials = int(env.get('TRIALS', 200))
    sizes = [int(x) for x in env.get('SIZES', '10,100,1000').split(',')]
    alphas = [float(x) for x in env.get('ALPHAS', '0.0,0.25,0.5,0.75,1.0').split(',')]
    best_v1_alpha = float(env.get('BEST_V1_ALPHA', 0.5))
    best_v2 = tuple(float(x) for x in env.get('BEST_V2', '0.33,0.33,0.34').split(','))
    best_v3 = tuple(float(x) for x in env.get('BEST_V3', '0.33,0.33,0.34').split(','))
    return trials, sizes, alphas, best_v1_alpha, best_v2, best_v3
