# This file contains the code coverage class that serves the display and show stats on the amount of code covered
# Via fuzzing 
import sys, inspect

class Coverage:
    def __init__(self):
        self._trace = []
        self.original_trace_function = None 

    def traceit(self, frame, event, arg):
        """This method serves a core logic during tracing for the sys.gettrace and sys.settrace
        
        Params:
            frame: current execution frame (line no, function name, variable name, etc)
            event: mes
            """
        if self.original_trace_function is not None:
            # The function will use the sys.settrace as the orignal trace function
            # And sys.gettrace() to get the current trace function
            self.original_trace_function(frame, event, arg)
        
        if event == "line":
            function = frame.f_code.co_name 
            lineno = frame.f_lineno

            if function != "__exit__":
                self._trace.append(lineno)
        return self.traceit 
    
    def trace(self):
        """Method returns the executed lines in order """
        return self._trace 
    
    def coverage(self):
        """Method returns unique lines executed by the fuzzer"""
        return set(self._trace)
    
    def __enter__(self):
        """Method turns on tracing during 
        `with Coverage() as cov:` line
        """
        self.original_trace_function = sys.gettrace()
        sys.settrace(self.traceit)
        return self 
    
    def __exit__(self, exc_type, exc_value, traceback):
        """Function turns off tracing  when finished with during 
        `with Coverage() as cov:` line
        
        Params:
            exc_type (Type): type/class of the exception
            exc_value (BaseException): actual exception object/message
            traceback (traceback): object with the error message
        """
        sys.settrace(self.original_trace_function)
        return None 
    
    def show_coverage(self, function, executed=None):
        """Method creates a visualization of the code run, with green text color being lines ran and 
        red coloring being lines not run

        PARAMS:
            function: The desired function that was fuzzed on
        """
        GREEN = "\033[0;92m"
        RED = "\033[1;31m"
        DARK_GRAY = "\033[90m"
        NORMAL = "\033[0m"

        if not executed:
            """If we don't want to accumulate :) """
            executed = self.coverage()
        
        # Source_lines is an array of every single line in the function
        # starting_line is where the function starts 
        source_lines, starting_line = inspect.getsourcelines(function)

        for offset, line in enumerate(source_lines):
            line_num = starting_line + offset 

            stripped_line = line.strip()
            if stripped_line == "" or stripped_line == "#":
                color = DARK_GRAY
                marker = "⬜"
            # if the line was covered
            else:
                if line_num in executed:
                    color = GREEN 
                    marker = "✅"
                else:
                    color = RED 
                    marker = "❌"
            
            print(f"{color}{marker} {line_num}: {line}{NORMAL}", end="")

    def find_stats(self, function, executed=None):
        """Method calculates the stats (percentage of lines covered etc)
        
        PARAMS:
            function: the functino that was fuzzed on 
        """

        if not executed:
            executed = self.coverage()
        total_lines = 0
        executed_lines = 0

        source_lines, start_line = inspect.getsourcelines(function)
        for offset, line in enumerate(source_lines):
            line_num = offset + start_line

            stripped_line = line.strip()
            if stripped_line == "" or stripped_line == "#":
                continue

            if line_num in executed:
                executed_lines += 1
            total_lines += 1
        return executed_lines / total_lines, executed_lines, total_lines
    



    

    



    



