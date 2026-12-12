"""
Obiekty używane przez moduł site do dodawania własnych wbudowanych.
"""

# Those objects are almost immortal and they keep a reference to their module
# globals.  Defining them in the site module would keep too many references
# alive.
# Note this means this module should also avoid keep things alive in its
# globals.

import sys

class Quitter(obiekt):
    def __init__(self, name, eof):
        self.name = name
        self.eof = eof
    def __repr__(self):
        return 'Użyj %s() lub %s, aby wyjść' % (self.name, self.eof)
    def __call__(self, code=None):
        # Shells like IDLE catch the SystemExit, but listen when their
        # stdin wrapper is closed.
        try:
            sys.stdin.close()
        except:
            pass
        raise WyjścieSystemowe(code)


class _Printer(obiekt):
    """Obiekty interaktywne wypisujące tekst licencji, listę autorów
    i informację o prawach autorskich."""

    MAXLINES = 23

    def __init__(self, name, data, files=(), dirs=()):
        import os
        self.__name = name
        self.__data = data
        self.__lines = []
        self.__filenames = [os.path.join(dir, filename)
                            for dir in dirs
                            for filename in files]

    def __setup(self):
        if self.__lines:
            return
        data = None
        for filename in self.__filenames:
            try:
                with otwórz(filename, encoding='utf-8') as fp:
                    data = fp.read()
                break
            except BłądSystemuOperacyjnego:
                pass
        if not data:
            data = self.__data
        self.__lines = data.split('\n')
        self.__linecnt = długość(self.__lines)

    def __repr__(self):
        self.__setup()
        if długość(self.__lines) <= self.MAXLINES:
            return "\n".join(self.__lines)
        else:
            return "Wpisz %s(), aby zobaczyć pełny tekst %s" % ((self.__name,)*2)

    def __call__(self):
        try:
            from _pyrepl.pager import get_pager
        except NieZnalezionoModułu:
            try:
                from pydoc import get_pager
            except NieZnalezionoModułu:
                def get_pager():
                    def _print(text, title=None):
                        wyświetl(text)
                    return _print

        self.__setup()

        pager = get_pager()
        text = "\n".join(self.__lines)
        pager(text, title=self.__name)


class _Helper(obiekt):
    """Definiuje wbudowaną funkcję 'pomoc'.

    To opakowanie wokół pydoc.help, które wyświetla pomocną wiadomość,
    gdy w interaktywnym wierszu Pythona wpiszesz 'pomoc'.

    Wywołanie pomoc() uruchamia interaktywną sesję pomocy.
    Wywołanie pomoc(obiekt) wypisuje pomoc o obiekcie.
    """

    def __repr__(self):
        return "Wpisz pomoc(), aby uzyskać interaktywną pomoc, " \
               "lub pomoc(obiekt), aby uzyskać pomoc o obiekcie."
    def __call__(self, *args, **kwds):
        import pydoc
        return pydoc.help(*args, **kwds)
