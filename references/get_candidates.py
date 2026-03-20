def get_candidates(arr, low, high, k):
    n = high - low + 1
    c = min(2**k + 1, n)  # can't have more candidates than elements
    if c >= n:
        return list(range(low, high + 1))  # just use everything
    step = (high - low) / (c - 1)
    return [round(low + i * step) for i in range(c)]