def score_v3(arr, low, high, range_min, range_max, α, β, γ):
    n = high - low + 1
    
    if n <= 1:
        return low
    if n <= 3:
        return median_of_three(arr, low, high)
    if n <= 10:
        return lomuto_or_hoare(arr, low, high)
    
    # score every element
    all_values = [arr[i] for i in range(low, high + 1)]
    
    best_index = low
    best_score = -1
    
    for i in range(low, high + 1):
        s = score_v2(i, low, high, arr[i], all_values, range_min, range_max, α, β, γ)
        if s > best_score:
            best_score = s
            best_index = i
    
    return best_index
