class Counter:
    def __init__(self):
        self.comparisons = 0
        self.swaps = 0
        self.max_depth = 0
        self.call_count = 0

    def compare(self):
        self.comparisons += 1

    def swap(self):
        self.swaps += 1

    def record_call(self, depth):
        self.call_count += 1
        if depth > self.max_depth:
            self.max_depth = depth
