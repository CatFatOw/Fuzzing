# This file contains the fuzzer code (lexical random, mutator)
from runners import Runner
import random
from typing import List
from seed import Seed
from collections import defaultdict
from hashing_coverage import getPathID
import re 

class Fuzzer:
    """Serves as the base class for fuzzer"""
    def __init__(self):
        pass

    def fuzz(self):
        return "" 
    
    def run(self, runner: Runner):
        """Run runner with the fuzz input"""
        return runner.run(self.fuzz())
    
    def runs(self, runner: Runner, trials=10):
        """Runs the runner `trial` times"""
        result = []
        for _ in range(trials):
            result.append(self.run(runner))
        return result


class RandomFuzzer(Fuzzer):
    def __init__(self, min_length=0, max_length=15, char_start=32, char_range=32):
        """Initalizes the random lexical fuzzer"""
        self.min_length = min_length 
        self.max_length = max_length 
        self.char_start =char_start 
        self.char_range =char_range 

    def fuzz(self):
        """Generates a random lexical string to be used for fuzzing"""
        out = "" 
        random_length = random.randint(self.min_length, self.max_length)
        for _ in range(random_length):
            out += chr(random.randint(self.char_start, self.char_range + self.char_start))
        return out 
    

class MutationFuzzer(Fuzzer):
    """Class funds as a mutation for a seed input"""
    def __init__(self, seeds:List, power_scheduler, min_mutations=2, max_mutations=10):
        """Constructor"""
        self.seeds = seeds
        self.min_mutations = min_mutations
        self.max_mutations = max_mutations
        self.power_scheduler = power_scheduler

        self.reset()
    
    def reset(self):
        """Resets the population to the inital seed corpous (with inital seed_indx)"""
        self.population = self.seeds
        self.seed_index = 0

    def insert_random_character(self, s):
        """method inserts a random character to the input string
        
        PARAM:
            s (str): the input string to be modified
        """
        pos = random.randint(0, len(s))
        random_char = chr(random.randint(32, 127))
        return s[:pos] + random_char + s[pos:]
    
    def delete_random_character(self, s):
        """method deletes a random character to the input string
        
        PARAM:
            s (str): the input string to be modified
        """
        if len(s) == 0:
            return ""
        pos = random.randint(0, len(s)-1)
        return s[:pos] + s[pos+1:]
    
    def flip_random_character(self, s):
        """method flips a random character in the string 
        
        PARAMS:
            s (str): the input string to be modified
        """
        if len(s) == 0:
            return ""
        pos = random.randint(0, len(s)-1)
        c = s[pos]
        bit = 1 << random.randint(0,6)
        new_c = chr(ord(c) ^ bit)
        return s[:pos] + new_c + s[pos+1:]
    
    def mutate(self, inp):
        """Method combines and randomly uses a a mutation function"""
        self.mutators = [self.delete_random_character, self.flip_random_character, self.insert_random_character]
        mutation = random.choice(self.mutators)
        return mutation(inp)
    

    def create_candidate(self, function=None):
        seed = self.power_scheduler.choose_seed(self.population, function)
        candidate = seed.data

        trials = random.randint(self.min_mutations, self.max_mutations)
        for _ in range(trials):
            candidate = self.mutate(candidate)

        return candidate

    def fuzz(self, function=None):
        if self.seed_index < len(self.seeds):
            self.inp = self.seeds[self.seed_index].data
            self.seed_index += 1
        else:
            self.inp = self.create_candidate(function)

        return self.inp
    
    def run(self, runner, function=None):
        return runner.run(self.fuzz(function))
    

class Coverage_Guided_Mutation_Fuzzer(MutationFuzzer):
    def reset(self):
        super().reset()
        self.coverages_seen = set()
        self.population = list(self.seeds) # Population isfilled during graybox fuzzing 

    def run(self, runner, function=None):
        """Runs functino(inp) while tracking coverage, if we reach new coverage, we add inp to the popuation and its coverage to 
        population coverage"""
        result = super().run(runner, function)
        new_coverage = frozenset(runner.coverage())
        if new_coverage not in self.coverages_seen:
            # We have new coverage 
            seed = Seed(self.inp)
            seed.coverage = runner.coverage()
            self.coverages_seen.add(new_coverage)
            self.population.append(seed)
        return result
    
class Boosted_Greybox_Fuzzer(Coverage_Guided_Mutation_Fuzzer):
    def reset(self):
        super().reset()
        self.schedule_path_frequency = defaultdict(int)
    
    def run(self, runner, function=None):
        result = super().run(runner, function)
        path_id = getPathID(runner.coverage())
        self.schedule_path_frequency[path_id] += 1
        return result
    

class GrammarFuzzer(Fuzzer):
    """Fuzzer that creates syntax valid seed values. Usually used with Mutation Fuzzer"""
    def __init__(self, grammar, start_symbol = "<start>", max_nonterminals = 10, max_expansion_trials = 100, log=False):
        self.grammar = grammar 
        self.start_symbol = start_symbol 
        self.max_nonterminals = max_nonterminals 
        self.max_expansion_trials = max_expansion_trials
        self.log = log

    def nonterminals(self, expansion):
        """Function splits a expression into the non terminal parts"""
        RE_NONTERMINAL = re.compile(r'(<[^<> ]*>)')
        return RE_NONTERMINAL.findall(expansion)
    
    def is_nonterminal(self, s):
        RE_NONTERMINAL = re.compile(r'(<[^<> ]*>)')
        return RE_NONTERMINAL.match(s)
    

    def fuzz(self):
        term = self.start_symbol
        expansion_trials = 0

        while len(self.nonterminals(term)) > 0:
            symbol_to_expand = random.choice(self.nonterminals(term))
            expansions = self.grammar[symbol_to_expand]
            expansion = random.choice(expansions)

            new_term = term.replace(symbol_to_expand, expansion, 1)

            if len(self.nonterminals(new_term)) < self.max_nonterminals:
                term = new_term
                if self.log:
                    print("%-40s" % (symbol_to_expand + " -> " + expansion), term)
                expansion_trials =0
            else:
                expansion_trials  += 1
                if expansion_trials >= self.max_expansion_trials:
                    raise Exception("Cannot expand " + repr(term))
        return term

                











    



        
