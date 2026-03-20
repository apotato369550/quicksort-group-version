def position_score(index, low, high):
    center = (low + high) / 2
    max_distance = (high - low) / 2
    if max_distance == 0:
        return 1.0
    distance = abs(index - center)
    return 1.0 - (distance / max_distance)