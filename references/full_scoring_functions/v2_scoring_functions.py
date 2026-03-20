def score_v2(index, low, high, candidate_value, all_candidate_values, range_min, range_max, α, β, γ):
    ps = position_score(index, low, high)
    vs = value_score(candidate_value, all_candidate_values)
    rs = range_coverage_score(candidate_value, range_min, range_max)
    return α * ps + β * vs + γ * rs