"""
Obiekty używane przez moduł site do dodawania własnych wbudowanych.
"""

# Those objects are almost immortal and they keep a reference to their module
# globals.  Defining them in the site module would keep too many references
# alive.
# Note this means this module should also avoid keep things alive in its
# globals.

importuj sys

klasa Quitter(obiekt):
    definiuj __init__(self, name, eof):
        self.name = name
        self.eof = eof
    definiuj __repr__(self):
        zwróć 'Użyj %s() lub %s, aby wyjść' % (self.name, self.eof)
    definiuj __call__(self, code=Nic):
        # Shells like IDLE catch the SystemExit, but listen when their
        # stdin wrapper is closed.
        spróbuj:
            sys.stdin.close()
        wyjąwszy:
            pomiń
        podnieś WyjścieSystemowe(code)


klasa _Printer(obiekt):
    """Obiekty interaktywne wypisujące tekst licencji, listę autorów
    i informację o prawach autorskich."""

    MAXLINES = 23

    definiuj __init__(self, name, data, files=(), dirs=()):
        importuj os
        self.__name = name
        self.__data = data
        self.__lines = []
        self.__filenames = [os.path.join(dir, filename)
                            dla dir wewnątrz dirs
                            dla filename wewnątrz files]

    definiuj __setup(self):
        jeśli self.__lines:
            zwróć
        data = Nic
        dla filename wewnątrz self.__filenames:
            spróbuj:
                przy otwórz(filename, encoding='utf-8') jako fp:
                    data = fp.read()
                przerwij
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
        jeśli nie data:
            data = self.__data
        self.__lines = data.split('\n')
        self.__linecnt = długość(self.__lines)

    definiuj __repr__(self):
        self.__setup()
        jeśli długość(self.__lines) <= self.MAXLINES:
            zwróć "\n".join(self.__lines)
        inaczej:
            zwróć "Wpisz %s(), aby zobaczyć pełny tekst %s" % ((self.__name,)*2)

    definiuj __call__(self):
        spróbuj:
            od _pyrepl.pager importuj get_pager
        wyjąwszy NieZnalezionoModułu:
            spróbuj:
                od pydoc importuj get_pager
            wyjąwszy NieZnalezionoModułu:
                definiuj get_pager():
                    definiuj _print(text, title=Nic):
                        wyświetl(text)
                    zwróć _print

        self.__setup()

        pager = get_pager()
        text = "\n".join(self.__lines)
        pager(text, title=self.__name)


klasa _Helper(obiekt):
    """Definiuje wbudowaną funkcję 'pomoc'.

    To opakowanie wokół pydoc.help, które wyświetla pomocną wiadomość,
    gdy w interaktywnym wierszu Pythona wpiszesz 'pomoc'.

    Wywołanie pomoc() uruchamia interaktywną sesję pomocy.
    Wywołanie pomoc(obiekt) wypisuje pomoc o obiekcie.
    """

    definiuj __repr__(self):
        zwróć "Wpisz pomoc(), aby uzyskać interaktywną pomoc, " \
               "lub pomoc(obiekt), aby uzyskać pomoc o obiekcie."
    definiuj __call__(self, *args, **kwds):
        importuj pydoc
        zwróć pydoc.help(*args, **kwds)
