import random

def uniform(n):
    return [random.randint(0, 1000) for _ in range(n)]

def nearly_sorted(n, swaps=5):
    arr = list(range(n))
    for _ in range(swaps):
        i, j = random.randint(0, n-1), random.randint(0, n-1)
        arr[i], arr[j] = arr[j], arr[i]
    return arr

def reverse_sorted(n):
    return list(range(n, 0, -1))

def many_duplicates(n):
    return [random.randint(0, 10) for _ in range(n)]

def skewed(n):
    # most values clustered low, few outliers high
    return sorted([random.randint(0, 50) for _ in range(n - 5)] + 
                  [random.randint(500, 1000) for _ in range(5)])