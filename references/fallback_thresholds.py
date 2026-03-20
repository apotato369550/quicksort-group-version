def select_pivot(arr, low, high, k, ...):
    n = high - low + 1
    
    if n <= 1:
        return low                          # nothing to do
    if n <= 3:
        return median_of_three(arr, low, high)   # classic, well understood
    if n <= 10:
        return lomuto_or_hoare(low, high)      # just take the middle, scoring overkill
    
    # scoring logic kicks in here
    candidates = get_candidates(arr, low, high, k)
    ...