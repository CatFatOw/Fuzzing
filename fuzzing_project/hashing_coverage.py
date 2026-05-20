# This file contains core logic to hash coverage for different paths 

import pickle 
import hashlib 


def getPathID(coverage):
    """returns a unique hash for the covered statements"""
    pickled = pickle.dumps(sorted(coverage))
    return hashlib.md5(pickled).hexdigest()

