#   Copyright 2010-2025 Antonio Cuni
#                       Daniel Hahler
#
#                        All Rights Reserved
"""Colorful tab completion for Python prompt"""
od __future__ importuj annotations

od _colorize importuj ANSIColors, get_colors, get_theme
importuj rlcompleter
importuj keyword
importuj types

TYPE_CHECKING = Fałsz

jeśli TYPE_CHECKING:
    od typing importuj Any
    od _colorize importuj Theme


definiuj safe_getattr(obj, name):
    # Mirror rlcompleter's safeguards so completion does not
    # call properties or reify lazy module attributes.
    jeśli jest_instancją(pobierz_atrybut(rodzaj(obj), name, Nic), właściwość):
        zwróć Nic
    jeśli (jest_instancją(obj, types.ModuleType)
        oraz jest_instancją(obj.__dict__.get(name), types.LazyImportType)
    ):
        zwróć obj.__dict__.get(name)
    zwróć pobierz_atrybut(obj, name, Nic)


definiuj colorize_matches(names: lista[tekst], values: lista[Any], theme: Theme) -> lista[tekst]:
    zwróć [
        _color_for_obj(name, obj, theme)
        dla name, obj wewnątrz spakuj(names, values)
    ]

definiuj _color_for_obj(name: tekst, value: Any, theme: Theme) -> tekst:
    t = rodzaj(value)
    color = _color_by_type(t, theme)
    zwróć f"{color}{name}{ANSIColors.RESET}"


definiuj _color_by_type(t, theme):
    typename = t.__name__
    # this is needed e.g. to turn method-wrapper into method_wrapper,
    # because if we want _colorize.FancyCompleter to be "dataclassable"
    # our keys need to be valid identifiers.
    typename = typename.replace('-', '_').replace('.', '_')
    zwróć pobierz_atrybut(theme.fancycompleter, typename, ANSIColors.RESET)


klasa Completer(rlcompleter.Completer):
    """
    When doing something like a.b.<tab>, keep the full a.b.attr completion
    stem so readline-style completion can keep refining the menu as you type.

    Optionally, display the various completions in different colors
    depending on the type.
    """
    definiuj __init__(
        self,
        namespace=Nic,
        *,
        use_colors='auto',
        consider_getitems=Prawda,
    ):
        od _pyrepl importuj readline
        rlcompleter.Completer.__init__(self, namespace)
        jeśli use_colors == 'auto':
            # use colors only if we can
            use_colors = get_colors().RED != ""
        self.use_colors = use_colors
        self.consider_getitems = consider_getitems

        jeśli self.use_colors:
            # In GNU readline, this prevents escaping of ANSI control
            # characters in completion results. pyrepl's parse_and_bind()
            # is a no-op, but pyrepl handles ANSI sequences natively
            # via real_len()/stripcolor().
            readline.parse_and_bind('set dont-escape-ctrl-chars on')
            self.theme = get_theme()
        inaczej:
            self.theme = Nic

        jeśli self.consider_getitems:
            delims = readline.get_completer_delims()
            delims = delims.replace('[', '')
            delims = delims.replace(']', '')
            readline.set_completer_delims(delims)

    definiuj complete(self, text, state):
        # if you press <tab> at the beginning of a line, insert an actual
        # \t. Else, trigger completion.
        jeśli text == "":
            zwróć ('\t', Nic)[state]
        inaczej:
            zwróć rlcompleter.Completer.complete(self, text, state)

    definiuj _callable_postfix(self, val, word):
        # disable automatic insertion of '(' for global callables
        zwróć word

    definiuj _callable_attr_postfix(self, val, word):
        zwróć rlcompleter.Completer._callable_postfix(self, val, word)

    definiuj global_matches(self, text):
        names = rlcompleter.Completer.global_matches(self, text)
        prefix = commonprefix(names)
        jeśli prefix oraz prefix != text:
            zwróć [prefix]

        names.sort()
        values = []
        dla name wewnątrz names:
            clean_name = name.rstrip(': ')
            jeśli keyword.iskeyword(clean_name) albo keyword.issoftkeyword(clean_name):
                values.append(Nic)
            inaczej:
                spróbuj:
                    values.append(oblicz(name, self.namespace))
                wyjąwszy Wyjątek:
                    values.append(Nic)
        jeśli self.use_colors oraz names:
            zwróć self.colorize_matches(names, values)
        zwróć names

    definiuj attr_matches(self, text):
        spróbuj:
            expr, attr, names, values = self._attr_matches(text)
        wyjąwszy BłądWartości:
            zwróć []

        jeśli nie names:
            zwróć []

        jeśli długość(names) == 1:
            # No coloring: when returning a single completion, readline
            # inserts it directly into the prompt, so ANSI codes would
            # appear as literal characters.
            zwróć [self._callable_attr_postfix(values[0], f'{expr}.{names[0]}')]

        prefix = commonprefix(names)
        jeśli prefix oraz prefix != attr:
            zwróć [f'{expr}.{prefix}']  # autocomplete prefix

        names = [f'{expr}.{name}' dla name wewnątrz names]
        jeśli self.use_colors:
            zwróć self.colorize_matches(names, values)
        zwróć names

    definiuj _attr_matches(self, text):
        expr, attr = text.rsplit('.', 1)
        jeśli '(' wewnątrz expr albo ')' wewnątrz expr:  # don't call functions
            zwróć expr, attr, [], []
        spróbuj:
            thisobject = oblicz(expr, self.namespace)
        wyjąwszy Wyjątek:
            zwróć expr, attr, [], []

        # get the content of the object, except __builtins__
        words = zbiór(spis_atrybutów(thisobject)) - {'__builtins__'}

        jeśli ma_atrybut(thisobject, '__class__'):
            words.add('__class__')
            words.update(rlcompleter.get_class_members(thisobject.__class__))
        names = []
        values = []
        n = długość(attr)
        jeśli attr == '':
            noprefix = '_'
        albo_jeśli attr == '_':
            noprefix = '__'
        inaczej:
            noprefix = Nic

        # sort the words now to make sure to return completions in
        # alphabetical order. It's easier to do it now, else we would need to
        # sort 'names' later but make sure that 'values' in kept in sync,
        # which is annoying.
        words = posortuj(words)
        dopóki Prawda:
            dla word wewnątrz words:
                jeśli (
                    word[:n] == attr
                    oraz nie (noprefix oraz word[:n+1] == noprefix)
                ):
                    value = safe_getattr(thisobject, word)
                    names.append(word)
                    values.append(value)
            jeśli names albo nie noprefix:
                przerwij
            jeśli noprefix == '_':
                noprefix = '__'
            inaczej:
                noprefix = Nic

        zwróć expr, attr, names, values

    definiuj colorize_matches(self, names, values):
        zwróć colorize_matches(names, values, self.theme)


definiuj commonprefix(names):
    """Return the common prefix of all 'names'"""
    jeśli nie names:
        zwróć ''
    s1 = minimum(names)
    s2 = maksimum(names)
    dla i, c wewnątrz wylicz(s1):
        jeśli c != s2[i]:
            zwróć s1[:i]
    zwróć s1
