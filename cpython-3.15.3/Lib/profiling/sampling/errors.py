"""Custom exceptions for the sampling profiler."""

klasa SamplingProfilerError(Wyjątek):
    """Base exception for sampling profiler errors."""

klasa SamplingUnknownProcessError(SamplingProfilerError):
    definiuj __init__(self, pid):
        self.pid = pid
        nadklasa().__init__(f"Process with PID '{pid}' does not exist.")

klasa SamplingScriptNotFoundError(SamplingProfilerError):
    definiuj __init__(self, script_path):
        self.script_path = script_path
        nadklasa().__init__(f"Script '{script_path}' not found.")

klasa SamplingModuleNotFoundError(SamplingProfilerError):
    definiuj __init__(self, module_name):
        self.module_name = module_name
        nadklasa().__init__(f"Module '{module_name}' not found.")
