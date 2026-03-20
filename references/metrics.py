class Counter:
    def __init__(self):
        self.comparisons = 0
        self.swaps = 0
    
    def compare(self):
        self.comparisons += 1
    
    def swap(self):
        self.swaps += 1