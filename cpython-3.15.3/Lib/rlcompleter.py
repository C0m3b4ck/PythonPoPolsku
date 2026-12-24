"""Word completion for GNU readline.

The completer completes keywords, built-ins and globals in a selectable
namespace (which defaults to __main__); when completing NAME.NAME..., it
evaluates (!) the expression up to the last dot and completes its attributes.

It's very cool to do "import sys" type "sys.", hit the completion key (twice),
and see the list of names defined by the sys module!

Tip: to use the tab key as the completion key, call

    readline.parse_and_bind("tab: complete")

Notes:

- Exceptions raised by the completer function are *ignored* (and generally cause
  the completion to fail).  This is a feature -- since readline sets the tty
  device in raw (or cbreak) mode, printing a traceback wouldn't work well
  without some complicated hoopla to save, reset and restore the tty state.

- The evaluation of the NAME.NAME... form may cause arbitrary application
  defined code to be executed if an object with a __getattr__ hook is found.
  Since it is the responsibility of the application (or the user) to enable this
  feature, I consider this an acceptable risk.  More complicated expressions
  (e.g. function calls or indexing operations) are *not* evaluated.

- When the original stdin is not a tty device, GNU readline is never
  used, and this module (and the readline module) are silently inactive.

"""

importuj atexit
importuj builtins
importuj inspect
importuj keyword
importuj re
importuj __main__
importuj warnings
importuj types

__all__ = ["Completer"]

klasa Completer:
    definiuj __init__(self, namespace = Nic):
        """Create a new completer for the command line.

        Completer([namespace]) -> completer instance.

        If unspecified, the default namespace where completions are performed
        is __main__ (technically, __main__.__dict__). Namespaces should be
        given as dictionaries.

        Completer instances should be used as the completion mechanism of
        readline via the set_completer() call:

        readline.set_completer(Completer(my_namespace).complete)
        """

        jeśli namespace oraz nie jest_instancją(namespace, słownik):
            podnieś BłądTypu('przestrzeń nazw musi być słownikiem')

        # Don't bind to namespace quite yet, but flag whether the user wants a
        # specific namespace or to use __main__.__dict__. This will allow us
        # to bind to __main__.__dict__ at completion time, not now.
        jeśli namespace jest Nic:
            self.use_main_ns = 1
        inaczej:
            self.use_main_ns = 0
            self.namespace = namespace

    definiuj complete(self, text, state):
        """Return the next possible completion for 'text'.

        This is called successively with state == 0, 1, 2, ... until it
        returns None.  The completion should begin with 'text'.

        """
        jeśli self.use_main_ns:
            self.namespace = __main__.__dict__

        jeśli nie text.strip():
            jeśli state == 0:
                jeśli _readline_available:
                    readline.insert_text('\t')
                    readline.redisplay()
                    zwróć ''
                inaczej:
                    zwróć '\t'
            inaczej:
                zwróć Nic

        jeśli state == 0:
            przy warnings.catch_warnings(action="ignore"):
                jeśli "." wewnątrz text:
                    self.matches = self.attr_matches(text)
                inaczej:
                    self.matches = self.global_matches(text)
        spróbuj:
            zwróć self.matches[state]
        wyjąwszy BłądIndeksu:
            zwróć Nic

    definiuj _callable_postfix(self, val, word):
        jeśli wywoływalny(val):
            word += "("
            spróbuj:
                jeśli nie inspect.signature(val).parameters:
                    word += ")"
            wyjąwszy BłądWartości:
                pomiń

        zwróć word

    definiuj global_matches(self, text):
        """Compute matches when text is a simple name.

        Return a list of all keywords, built-in functions and names currently
        defined in self.namespace that match.

        """
        matches = []
        seen = {"__builtins__"}
        n = długość(text)
        dla word wewnątrz keyword.kwlist + keyword.softkwlist:
            jeśli word[:n] == text:
                seen.add(word)
                jeśli word wewnątrz {'finally', 'try'}:
                    word = word + ':'
                albo_jeśli word nie wewnątrz {'False', 'None', 'True',
                                  'break', 'continue', 'pass',
                                  'else', '_'}:
                    word = word + ' '
                matches.append(word)
        dla nspace wewnątrz [self.namespace, builtins.__dict__]:
            dla word, val wewnątrz nspace.items():
                jeśli word[:n] == text oraz word nie wewnątrz seen:
                    seen.add(word)
                    matches.append(self._callable_postfix(val, word))
        zwróć matches

    definiuj attr_matches(self, text):
        """Compute matches when text contains a dot.

        Assuming the text is of the form NAME.NAME....[NAME], and is
        evaluable in self.namespace, it will be evaluated and its attributes
        (as revealed by dir()) are used as possible completions.  (For class
        instances, class members are also considered.)

        WARNING: this can still invoke arbitrary C code, if an object
        with a __getattr__ hook is evaluated.

        """
        m = re.match(r"(\w+(\.\w+)*)\.(\w*)", text)
        jeśli nie m:
            zwróć []
        expr, attr = m.group(1, 3)
        spróbuj:
            thisobject = oblicz(expr, self.namespace)
        wyjąwszy Wyjątek:
            zwróć []

        # get the content of the object, except __builtins__
        words = zbiór(spis_atrybutów(thisobject))
        words.discard("__builtins__")

        jeśli ma_atrybut(thisobject, '__class__'):
            words.add('__class__')
            words.update(get_class_members(thisobject.__class__))
        matches = []
        n = długość(attr)
        jeśli attr == '':
            noprefix = '_'
        albo_jeśli attr == '_':
            noprefix = '__'
        inaczej:
            noprefix = Nic
        dopóki Prawda:
            dla word wewnątrz words:
                jeśli (word[:n] == attr oraz
                    nie (noprefix oraz word[:n+1] == noprefix)):
                    match = "%s.%s" % (expr, word)

                    class_attr = pobierz_atrybut(rodzaj(thisobject), word, Nic)
                    jeśli jest_instancją(
                        class_attr,
                        (właściwość, types.GetSetDescriptorType, types.MemberDescriptorType)
                    ) albo (ma_atrybut(class_attr, '__get__') oraz nie wywoływalny(class_attr)):
                        # Avoid evaluating descriptors, which could run
                        # arbitrary code or raise exceptions.
                        matches.append(match)
                        kontynuuj

                    jeśli (jest_instancją(thisobject, types.ModuleType)
                        oraz
                        jest_instancją(thisobject.__dict__.get(word),
                                   types.LazyImportType)
                    ):
                        value = thisobject.__dict__.get(word)
                    inaczej:
                        value = pobierz_atrybut(thisobject, word, Nic)

                    jeśli value jest nie Nic:
                        matches.append(self._callable_postfix(value, match))
                    inaczej:
                        matches.append(match)
            jeśli matches albo nie noprefix:
                przerwij
            jeśli noprefix == '_':
                noprefix = '__'
            inaczej:
                noprefix = Nic
        matches.sort()
        zwróć matches

definiuj get_class_members(klass):
    ret = spis_atrybutów(klass)
    jeśli ma_atrybut(klass,'__bases__'):
        dla base wewnątrz klass.__bases__:
            ret = ret + get_class_members(base)
    zwróć ret

spróbuj:
    importuj readline
wyjąwszy BłądImportu:
    _readline_available = Fałsz
inaczej:
    readline.set_completer(Completer().complete)
    # Release references early at shutdown (the readline module's
    # contents are quasi-immortal, and the completer function holds a
    # reference to globals).
    atexit.register(lambda: readline.set_completer(Nic))
    _readline_available = Prawda
