def range_coverage_score(candidate_value, range_min, range_max):
    if range_max == range_min:
        return 1.0
    ideal = (range_min + range_max) / 2
    max_distance = (range_max - range_min) / 2
    distance = abs(candidate_value - ideal)
    return 1.0 - (distance / max_distance)