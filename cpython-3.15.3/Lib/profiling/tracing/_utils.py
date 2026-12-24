klasa _Utils:
    """Support class for utility functions which are shared by
    profile.py and cProfile.py modules.
    Not supposed to be used directly.
    """

    definiuj __init__(self, profiler):
        self.profiler = profiler

    definiuj run(self, statement, filename, sort):
        prof = self.profiler()
        spróbuj:
            prof.run(statement)
        wyjąwszy WyjścieSystemowe:
            pomiń
        w_końcu:
            self._show(prof, filename, sort)

    definiuj runctx(self, statement, globals, locals, filename, sort):
        prof = self.profiler()
        spróbuj:
            prof.runctx(statement, globals, locals)
        wyjąwszy WyjścieSystemowe:
            pomiń
        w_końcu:
            self._show(prof, filename, sort)

    definiuj _show(self, prof, filename, sort):
        jeśli filename jest nie Nic:
            prof.dump_stats(filename)
        inaczej:
            prof.print_stats(sort)
