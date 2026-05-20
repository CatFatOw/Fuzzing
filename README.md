# Fuzzing
Toy Fuzzing Code: currently random, mutation (power scheduler and seed corpus), and grammar-based fuzzing approaches

`examples.py`

* General debugging/executing code that runs most functions

# Example Code Coverage Result 

* Green is executed, Red is not executed, Grey is skipped
<img src="code_coverage_example.png" width="500">

# Example Grammar-based Fuzzing
* Inputs are fuzzed with a given BNF grammar rule hashmap
<img src="grammar_fuzz.png" height="500">

# Example Mutation-based Fuzzing
* Inputs are first fuzzed, then via the power schedule and weight (seed energy), further mutations are created via code coverage
<img src="mutation_fuzz.png" height="300">


