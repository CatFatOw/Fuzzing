# This file probides the functions used for boosted greybox fuzzing 

from collections import defaultdict
from hashing_coverage import getPathID
def exponential(seed, path_frequency, alpha=3):
    """function prioritizes less common inputs
    
    PARAMS:
        seed: the input
        path_frequency: a dictionary of the frequency
        alpha: what you wanna raise the denominator to
    """
    path_id = getPathID(seed.coverage)
    freq = path_frequency.get(path_id, 1)
    return 1 / (freq ** alpha)
    

def length(seed, path_frequency):
    """Function priozites least long """
    return 1 / (len(seed.data) + 1)

