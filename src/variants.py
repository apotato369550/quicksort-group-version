def position_score(index, low, high):
    center = (low + high) / 2
    max_distance = (high - low) / 2
    if max_distance == 0:
        return 1.0
    distance = abs(index - center)
    return 1.0 - (distance / max_distance)

def value_score(candidate_value, all_candidate_values):
    sorted_vals = sorted(all_candidate_values)
    median_rank = (len(sorted_vals) - 1) / 2
    rank = sorted_vals.index(candidate_value)
    max_rank_distance = median_rank
    if max_rank_distance == 0:
        return 1.0
    distance = abs(rank - median_rank)
    return 1.0 - (distance / max_rank_distance)

def range_coverage_score(candidate_value, range_min, range_max):
    if range_max == range_min:
        return 1.0
    ideal = (range_min + range_max) / 2
    max_distance = (range_max - range_min) / 2
    distance = abs(candidate_value - ideal)
    return 1.0 - (distance / max_distance)

def score_v1(index, low, high, candidate_value, all_candidate_values, alpha):
    ps = position_score(index, low, high)
    vs = value_score(candidate_value, all_candidate_values)
    return alpha * ps + (1 - alpha) * vs

def score_v2(index, low, high, candidate_value, all_candidate_values, range_min, range_max, alpha, beta, gamma):
    ps = position_score(index, low, high)
    vs = value_score(candidate_value, all_candidate_values)
    rs = range_coverage_score(candidate_value, range_min, range_max)
    return alpha * ps + beta * vs + gamma * rs

def score_v4(index, low, high, candidate_value, all_candidate_values, alpha):
    ps = position_score(index, low, high)
    vs = value_score(candidate_value, all_candidate_values)
    return alpha * ps + (1 - alpha) * vs

def get_candidates(arr, low, high, k):
    n = high - low + 1
    c = min(2**k + 1, n)
    if c >= n:
        return list(range(low, high + 1))
    step = (high - low) / (c - 1)
    return [round(low + i * step) for i in range(c)]

def median_of_three_index(arr, low, high):
    mid = (low + high) // 2
    a, b, c = (low, arr[low]), (mid, arr[mid]), (high, arr[high])
    triple = sorted([a, b, c], key=lambda x: x[1])
    return triple[1][0]

def lomuto(arr, low, high, counter, depth=0):
    counter.record_call(depth)
    if low < high:
        pivot = arr[high]
        i = low - 1
        for j in range(low, high):
            counter.compare()
            if arr[j] <= pivot:
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
                counter.swap()
        arr[i+1], arr[high] = arr[high], arr[i+1]
        counter.swap()
        p = i + 1
        lomuto(arr, low, p - 1, counter, depth + 1)
        lomuto(arr, p + 1, high, counter, depth + 1)

def sort_lomuto(arr, counter):
    copy = arr.copy()
    lomuto(copy, 0, len(copy) - 1, counter)
    return copy

def hoare(arr, low, high, counter, depth=0):
    counter.record_call(depth)
    if low < high:
        pivot = arr[(low + high) // 2]
        i = low - 1
        j = high + 1
        while True:
            i += 1
            while arr[i] < pivot:
                counter.compare()
                i += 1
            counter.compare()
            j -= 1
            while arr[j] > pivot:
                counter.compare()
                j -= 1
            counter.compare()
            if i >= j:
                break
            arr[i], arr[j] = arr[j], arr[i]
            counter.swap()
        hoare(arr, low, j, counter, depth + 1)
        hoare(arr, j + 1, high, counter, depth + 1)

def sort_hoare(arr, counter):
    copy = arr.copy()
    hoare(copy, 0, len(copy) - 1, counter)
    return copy

def median_of_three_sort(arr, low, high, counter, depth=0):
    counter.record_call(depth)
    if low < high:
        pivot_idx = median_of_three_index(arr, low, high)
        arr[pivot_idx], arr[high] = arr[high], arr[pivot_idx]
        counter.swap()
        pivot = arr[high]
        i = low - 1
        for j in range(low, high):
            counter.compare()
            if arr[j] <= pivot:
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
                counter.swap()
        arr[i+1], arr[high] = arr[high], arr[i+1]
        counter.swap()
        p = i + 1
        median_of_three_sort(arr, low, p - 1, counter, depth + 1)
        median_of_three_sort(arr, p + 1, high, counter, depth + 1)

def sort_median_of_three(arr, counter):
    copy = arr.copy()
    median_of_three_sort(copy, 0, len(copy) - 1, counter)
    return copy

def select_pivot_v1(arr, low, high, alpha):
    n = high - low + 1
    if n <= 1:
        return low
    if n <= 3:
        return median_of_three_index(arr, low, high)
    candidates = get_candidates(arr, low, high, k=3)
    all_values = [arr[i] for i in candidates]
    best_idx = candidates[0]
    best_score = -1
    for i in candidates:
        s = score_v1(i, low, high, arr[i], all_values, alpha)
        if s > best_score:
            best_score = s
            best_idx = i
    return best_idx

def select_pivot_v2(arr, low, high, alpha, beta, gamma):
    n = high - low + 1
    if n <= 1:
        return low
    if n <= 3:
        return median_of_three_index(arr, low, high)
    candidates = get_candidates(arr, low, high, k=3)
    all_values = [arr[i] for i in candidates]
    range_min = min(arr[low:high+1])
    range_max = max(arr[low:high+1])
    best_idx = candidates[0]
    best_score = -1
    for i in candidates:
        s = score_v2(i, low, high, arr[i], all_values, range_min, range_max, alpha, beta, gamma)
        if s > best_score:
            best_score = s
            best_idx = i
    return best_idx

def select_pivot_v3(arr, low, high, alpha, beta, gamma):
    n = high - low + 1
    if n <= 1:
        return low
    if n <= 3:
        return median_of_three_index(arr, low, high)
    all_values = [arr[i] for i in range(low, high + 1)]
    range_min = min(all_values)
    range_max = max(all_values)
    best_idx = low
    best_score = -1
    for i in range(low, high + 1):
        s = score_v2(i, low, high, arr[i], all_values, range_min, range_max, alpha, beta, gamma)
        if s > best_score:
            best_score = s
            best_idx = i
    return best_idx

def select_pivot_v4(arr, low, high, alpha):
    n = high - low + 1
    if n <= 1:
        return low
    all_values = [arr[i] for i in range(low, high + 1)]
    best_idx = low
    best_score = -1
    for i in range(low, high + 1):
        s = score_v4(i, low, high, arr[i], all_values, alpha)
        if s > best_score:
            best_score = s
            best_idx = i
    return best_idx

def quicksort_v1(arr, low, high, alpha, counter, depth=0):
    counter.record_call(depth)
    if low < high:
        if high - low + 1 <= 3:
            lomuto(arr, low, high, counter, depth + 1)
            return
        pivot_idx = select_pivot_v1(arr, low, high, alpha)
        arr[pivot_idx], arr[high] = arr[high], arr[pivot_idx]
        counter.swap()
        pivot = arr[high]
        i = low - 1
        for j in range(low, high):
            counter.compare()
            if arr[j] <= pivot:
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
                counter.swap()
        arr[i+1], arr[high] = arr[high], arr[i+1]
        counter.swap()
        p = i + 1
        quicksort_v1(arr, low, p - 1, alpha, counter, depth + 1)
        quicksort_v1(arr, p + 1, high, alpha, counter, depth + 1)

def quicksort_v4(arr, low, high, alpha, counter, depth=0):
    counter.record_call(depth)
    if low < high:
        if high - low + 1 <= 3:
            lomuto(arr, low, high, counter, depth + 1)
            return
        pivot_idx = select_pivot_v4(arr, low, high, alpha)
        arr[pivot_idx], arr[high] = arr[high], arr[pivot_idx]
        counter.swap()
        pivot = arr[high]
        i = low - 1
        for j in range(low, high):
            counter.compare()
            if arr[j] <= pivot:
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
                counter.swap()
        arr[i+1], arr[high] = arr[high], arr[i+1]
        counter.swap()
        p = i + 1
        quicksort_v4(arr, low, p - 1, alpha, counter, depth + 1)
        quicksort_v4(arr, p + 1, high, alpha, counter, depth + 1)

def sort_v4(arr, counter, alpha):
    copy = arr.copy()
    quicksort_v4(copy, 0, len(copy) - 1, alpha, counter)
    return copy

def quicksort_v2(arr, low, high, alpha, beta, gamma, counter, depth=0):
    counter.record_call(depth)
    if low < high:
        if high - low + 1 <= 9:
            lomuto(arr, low, high, counter, depth + 1)
            return
        pivot_idx = select_pivot_v2(arr, low, high, alpha, beta, gamma)
        arr[pivot_idx], arr[high] = arr[high], arr[pivot_idx]
        counter.swap()
        pivot = arr[high]
        i = low - 1
        for j in range(low, high):
            counter.compare()
            if arr[j] <= pivot:
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
                counter.swap()
        arr[i+1], arr[high] = arr[high], arr[i+1]
        counter.swap()
        p = i + 1
        quicksort_v2(arr, low, p - 1, alpha, beta, gamma, counter, depth + 1)
        quicksort_v2(arr, p + 1, high, alpha, beta, gamma, counter, depth + 1)

def quicksort_v3(arr, low, high, alpha, beta, gamma, counter, depth=0):
    counter.record_call(depth)
    if low < high:
        if high - low + 1 <= 9:
            lomuto(arr, low, high, counter, depth + 1)
            return
        pivot_idx = select_pivot_v3(arr, low, high, alpha, beta, gamma)
        arr[pivot_idx], arr[high] = arr[high], arr[pivot_idx]
        counter.swap()
        pivot = arr[high]
        i = low - 1
        for j in range(low, high):
            counter.compare()
            if arr[j] <= pivot:
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
                counter.swap()
        arr[i+1], arr[high] = arr[high], arr[i+1]
        counter.swap()
        p = i + 1
        quicksort_v3(arr, low, p - 1, alpha, beta, gamma, counter, depth + 1)
        quicksort_v3(arr, p + 1, high, alpha, beta, gamma, counter, depth + 1)
