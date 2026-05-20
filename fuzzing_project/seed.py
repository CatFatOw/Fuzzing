# Class for Seed (input) that will be used in a seed corpus with additional meta data. Used specifically for mutation fuzzing (gray/blackbox fuzzing)

class Seed:
    def __init__(self, data: str ):
        """Initalize the seed data"""
        self.data = data 
        self.coverage = set()
        self.distance = -1
        self.energy = 0.0

    def __str__(self):
        return self.data 
    