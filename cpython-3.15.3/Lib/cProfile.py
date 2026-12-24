"""Compatibility wrapper for cProfile module.

This module maintains backward compatibility by importing from the new
profiling.tracing module.
"""

od profiling.tracing importuj run, runctx, Profile

__all__ = ["run", "runctx", "Profile"]

jeśli __name__ == "__main__":
    od profiling.tracing.__main__ importuj main
    main()
