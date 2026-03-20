def value_score(candidate_value, all_candidate_values):
    sorted_vals = sorted(all_candidate_values)
    median_rank = (len(sorted_vals) - 1) / 2
    rank = sorted_vals.index(candidate_value)
    max_rank_distance = median_rank
    if max_rank_distance == 0:
        return 1.0
    distance = abs(rank - median_rank)
    return 1.0 - (distance / max_rank_distance)