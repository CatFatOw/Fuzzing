# This file serves as a general debugging/test
from runners import Runner, CoverageRunner
from fuzzer import RandomFuzzer, MutationFuzzer, Coverage_Guided_Mutation_Fuzzer, Boosted_Greybox_Fuzzer, GrammarFuzzer
from code_coverage import Coverage
from seed import Seed
from power_schedule import PowerSchedule
from hashing_coverage import getPathID
from boosted_scheduler_functions import exponential, length
from collections import defaultdict
import matplotlib.pyplot as plt 
from grammars import SNACK_GRAMMAR


#----------------TEST FUNCTIONS_-----------------
def alien_console(inp: str):

    if inp == "":
        return "idle"

    if len(inp) > 9:
        raise ValueError("transmission overflow")

    if "A" in inp:
        return "signal A"

    if "B7" in inp:
        return "signal B7"

    if "XYZ" in inp:
        return "coordinates detected"

    if inp.startswith("!!!"):
        return "warning"

    if inp.endswith("???"):
        return "confused transmission"

    if "LASER" in inp:
        return "weapon online"

    if "1337" in inp:
        raise RuntimeError("elite hacker detected")

    if inp.count("$") >= 3:
        raise RuntimeError("currency corruption")

    return "noise"

def tesla_mini_parser(inp: str):

    if inp == "":
        return "idle"

    inp = inp.strip().lower()

    parts = inp.split(":")

    if len(parts) < 2:
        return "malformed"

    system = parts[0]
    action = parts[1]

    if system == "car":
        if action == "unlock":
            return "doors unlocked"

        if action == "lock":
            return "doors locked"

        if action == "drive":
            if len(parts) < 3:
                return "missing speed"

            speed = parts[2]

            if not speed.isdigit():
                return "bad speed"

            speed = int(speed)

            if speed < 10:
                return "slow roll"

            if speed > 90:
                raise RuntimeError("unsafe speed crash")

            return "driving"

        return "unknown car action"

    if system == "battery":
        if action == "charge":
            if len(parts) < 3:
                return "missing charge"

            charge = parts[2]

            if not charge.isdigit():
                return "bad charge"

            charge = int(charge)

            if charge < 20:
                return "low battery"

            if charge > 100:
                raise RuntimeError("battery overcharge crash")

            return "charging"

        return "unknown battery action"

    if system == "nav":
        if action == "route":
            if len(parts) < 3:
                return "missing route"

            route = parts[2]

            if "rice" in route:
                return "route to rice"

            if "mars" in route:
                raise RuntimeError("navigation left earth")

            return "route accepted"

        return "unknown nav action"

    return "unknown system"


# Function for testing grammar based fuzzing
def snack_machine(command: str):
    """
    Beginner grammar + mutation fuzzing target.

    Grammar-generated examples:
        BUY CHIPS 2;
        BUY SODA 1;
        REFUND 5;
        COUPON SAVE10;

    Mutation should be able to reach:
        BUY CHIPS 13;
        BUY SODA 99;
        COUPON FREE;
        ADMIN RESET;
    """

    if not isinstance(command, str):
        raise TypeError("command must be a string")

    command = command.strip().upper()

    if command == "":
        return "EMPTY"

    if command.endswith(";"):
        command = command[:-1]

    parts = command.split()

    if len(parts) < 2:
        raise ValueError("too few tokens")

    action = parts[0]

    if action == "BUY":
        if len(parts) != 3:
            raise ValueError("BUY needs ITEM AMOUNT")

        item = parts[1]
        amount = int(parts[2])

        if item not in ["CHIPS", "SODA", "CANDY"]:
            raise ValueError("unknown item")

        if amount <= 0:
            raise ValueError("amount must be positive")

        if amount > 20:
            raise RuntimeError("too many snacks crash")

        if item == "CHIPS" and amount == 13:
            raise RuntimeError("unlucky chips crash")

        if item == "SODA" and amount == 99:
            raise RuntimeError("soda overflow crash")

        return f"BOUGHT {amount} {item}"

    elif action == "REFUND":
        if len(parts) != 2:
            raise ValueError("REFUND needs AMOUNT")

        amount = int(parts[1])

        if amount < 0:
            raise RuntimeError("negative refund crash")

        if amount == 777:
            raise RuntimeError("jackpot refund crash")

        return f"REFUNDED {amount}"

    elif action == "COUPON":
        if len(parts) != 2:
            raise ValueError("COUPON needs CODE")

        code = parts[1]

        if code == "SAVE10":
            return "10% OFF"

        if code == "SAVE50":
            return "50% OFF"

        if code == "FREE":
            raise RuntimeError("free coupon crash")

        return "INVALID COUPON"

    elif action == "ADMIN":
        if len(parts) != 2:
            raise ValueError("ADMIN needs COMMAND")

        admin_cmd = parts[1]

        if admin_cmd == "STATUS":
            return "ADMIN OK"

        if admin_cmd == "RESET":
            raise RuntimeError("admin reset crash")

        return "UNKNOWN ADMIN COMMAND"

    else:
        raise ValueError("unknown action")


# _---------------END OF TESTING FUNCTIONS-----------------


# Pure lexicalgraphical random fuzzing
fuzzer = RandomFuzzer()
runner = Runner(alien_console)
print(fuzzer.fuzz())
print(fuzzer.runs(runner))


# Try some coverage for random fuzzing w/ 100 trials
overall_coverage = set()
for _ in range(100):
    inp = fuzzer.fuzz()
    
    with Coverage() as cov:
        print(inp)
        runner.run(inp)
        trial_coverage = cov.coverage()
        # The trial coverage
        print(trial_coverage)
        # We union this to find the total run coverage
        overall_coverage = overall_coverage.union(trial_coverage)
# DISPLAY SOME INTERESTING STUFF!        
print("Total run coverage!\n We ran lines: ")
print(overall_coverage)
print(cov.show_coverage(alien_console))
print("OVERALL COVERAGE")
print(cov.show_coverage(alien_console, overall_coverage))

print(cov.find_stats(alien_console, overall_coverage))


#-----------------------END OF RANDOM LEXICAL FUZZING-----------------------------

# Start of Mutation fuzzing 

seed = Seed("Tesla")
print(seed, seed.energy, seed.coverage)

# Power schedule 
population = [Seed("tesla Model 3"), Seed("Tesla Model y"), Seed("Tesla Model x")]
power_scheduler = PowerSchedule()
power_scheduler.assign_energy(population)
print("ENERGY seed list")
print(power_scheduler.energy2probability(population))

# Randomly choose a seed from the seed corpous 
hits = defaultdict(int)
for _ in range(1000):
    choice =  power_scheduler.choose_seed(population)
    hits[choice.data] += 1
print(dict(hits))

# -------------------------- END OF SEED and POWER SCHEDULER --------------------------------

# Mutation Fuzzing (Coverage Guidance)

coverage_runner = CoverageRunner(alien_console)
inp = RandomFuzzer().fuzz()

result = coverage_runner.run(inp)
cov = coverage_runner.coverage()

print(result)
print(cov)

# Mutation Fuzzing
print()
mutation_fuzzer = MutationFuzzer([Seed("Tesla Model 3")], power_scheduler = PowerSchedule())
print(mutation_fuzzer.insert_random_character("Tesla Model 3"))
print(mutation_fuzzer.delete_random_character("Tesla Model 3"))
print(mutation_fuzzer.flip_random_character("Tesla Model 3"))
print(mutation_fuzzer.create_candidate())
print("-------------------------")

# MUTATION BASED FUZZING (BLACK BOX / NON-COVERAGE GUIDED)
seeds = [Seed("car:unlock"), Seed("car:Drive:35"), Seed("nav:route:rice"), Seed("nav:route:mars"), Seed("battery:charge:20")]
coverage_runner = CoverageRunner(tesla_mini_parser)
power_scheduler = PowerSchedule()
black_box_mutation_fuzzer = MutationFuzzer(seeds, power_scheduler)

overall_coverage = set()
for _ in range(200):
    inp = black_box_mutation_fuzzer.fuzz()
    with Coverage() as cov:
        result = coverage_runner.run(inp)
        run_coverage = coverage_runner.coverage()
        overall_coverage = overall_coverage.union(run_coverage)

# Print the total
print("BLACK BOX")
print(overall_coverage)
print(cov.show_coverage(tesla_mini_parser, overall_coverage))
print(cov.find_stats(tesla_mini_parser, overall_coverage))

print()
# DO GREY BOX/COVERAGE GUIDED FUZZING

grey_box_fuzzing = Coverage_Guided_Mutation_Fuzzer(seeds, power_scheduler)
overall_coverage = set()
seeds = [Seed("car:unlock"), Seed("car:Drive:35"), Seed("nav:route:rice"), Seed("nav:route:mars"), Seed("battery:charge:20")]

for _ in range(200):
    grey_box_fuzzing.run(coverage_runner)
    overall_coverage = overall_coverage.union(coverage_runner.coverage())

print(f"POPULATION size: {len(grey_box_fuzzing.population)}")

for seed in grey_box_fuzzing.population[:20]:
    print(seed.data, seed.coverage)

print("GREY BOX")
cov = Coverage()
grey_coverage = cov.coverage()
print(cov.show_coverage(tesla_mini_parser, overall_coverage))
print(cov.find_stats(tesla_mini_parser, overall_coverage))

print()

# BOOSTED GRAY BOX FUZZING
# BOOSTED GRAY BOX FUZZING
seeds = [
    Seed("car:unlock"),
    Seed("car:Drive:35"),
    Seed("nav:route:rice"),
    Seed("nav:route:mars"),
    Seed("charge:20")
]

coverage_runner = CoverageRunner(tesla_mini_parser)
exp_scheduler = PowerSchedule()


boosted_grey_fuzzer = Boosted_Greybox_Fuzzer(
    seeds,
    exp_scheduler
)

overall_coverage = set()

for _ in range(200):
    boosted_grey_fuzzer.run(coverage_runner, exponential)
    overall_coverage |= coverage_runner.coverage()

print(f"POPULATION size: {len(boosted_grey_fuzzer.population)}")

for seed in boosted_grey_fuzzer.population[:20]:
    print(seed.data, seed.coverage)

print("BOOSTED GREY BOX")

cov = Coverage()
cov.show_coverage(tesla_mini_parser, overall_coverage)
print(cov.find_stats(tesla_mini_parser, overall_coverage))

# ---------------------------------END OF GRAY BOX FUZZING-----------------------------------

# Grammar based fuzzing + Mutation Fuzzing

# FIRST PURE GRAMMAR FUZZING 
print()
print()



grammar_runner = Runner(snack_machine)

overall_grammar_coverage = set()
for _ in range(100):
    with Coverage() as cov:
        fuzzer = GrammarFuzzer(SNACK_GRAMMAR, log=False)
        inp = fuzzer.fuzz()
        grammar_runner.run(inp)

        coverage = cov.coverage()
        overall_coverage = overall_coverage.union(coverage)

print(cov.show_coverage(snack_machine, overall_coverage))
print(cov.find_stats(snack_machine, overall_coverage))

print("#-----------------------------------------------")

# GRAMMAR FUZZING + MUTATION FUZZER :()



inp_seeds = list()

for _ in range(20):
    fuzzer = GrammarFuzzer(SNACK_GRAMMAR, log=False)
    inp_seeds.append(Seed(fuzzer.fuzz()))
print(inp_seeds)

power_scheduler = PowerSchedule()
mutation_fuzzer = MutationFuzzer(inp_seeds, power_scheduler)
runner = CoverageRunner(snack_machine)

overall_coverage = set()
for _ in range(200):
    mutation_fuzzer.run(runner)
    coverage = runner.coverage()
    overall_coverage = overall_coverage.union(coverage)


cov = Coverage()
print(cov.show_coverage(snack_machine, overall_coverage))
print(cov.find_stats(snack_machine, overall_coverage))

