# Class used to assign weights (energy) to the each seed in the seed corpus
# In the seed corpus, we can prioritize less common seeds with more energy (weight) 

from collections import defaultdict
import random

class PowerSchedule:
    """Class used to assign energy to the seeds in the seed corpus"""
    def __init__(self):
        self.path_frequency = defaultdict(int)

    def assign_energy(self,population, function=None):
        """Function assigns frequency to the population (seed corpous). 
        If Function is not specified, it will automatically assign equal weights to each seed 
        
        PARAMS:
            population(list): the seed corpous 
            function: function that determines weight for each seed (can be based on uniqueness, length, etc)
        """
        if not function:
            # If the function is not specificed we set energy weight to equal amount
            for seed in population:
                seed.energy = 1
        else:
            # Function is specified, set seed weight based on function
            for seed in population:
                seed.energy = function(seed, self.path_frequency)

    def energy2probability(self, population, function=None):
        """Function turns the assigned energy (resulted from assign_energy method) into normalized probabilities
        
        PARAMS:
            population(list): the seed corpous 
            function: function that determines weight for each seed (can be based on uniqueness, length, etc)
        """
        energy = list(map(lambda seed: seed.energy, population))
        total_energy = sum(energy)
        if total_energy != 0:
            # normalization step
            probability_energy = list(map(lambda seed: seed.energy / total_energy, population))
            return probability_energy
        
    def choose_seed(self, population, function=None):
        """Method randomly selects a seed from population (seed corpus) based on the weighted energy values
        
        PARAMS:
            population (list): the seed corpus
        """
        self.assign_energy(population, function)
        energy_arr = self.energy2probability(population, function)
        seed = random.choices(population, weights=energy_arr)[0]
        return seed





