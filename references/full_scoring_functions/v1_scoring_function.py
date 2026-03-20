def score_v1(index, low, high, candidate_value, all_candidate_values, α):
    ps = position_score(index, low, high)
    vs = value_score(candidate_value, all_candidate_values)
    return α * ps + (1 - α) * vs