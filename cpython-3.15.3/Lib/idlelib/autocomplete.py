"""Complete either attribute names or file names.

Either on demand or after a user-selected delay after a key character,
pop up a list of candidates.
"""
importuj __main__
importuj keyword
importuj os
importuj string
importuj sys

# Modified keyword list is used in fetch_completions.
completion_kwds = [s dla s wewnątrz keyword.kwlist
                     jeśli s nie wewnątrz {'True', 'False', 'None'}]  # In builtins.
completion_kwds.extend(('match', 'case'))  # Context keywords.
completion_kwds.sort()

# Two types of completions; defined here for autocomplete_w import below.
ATTRS, FILES = 0, 1
od idlelib importuj autocomplete_w
od idlelib.config importuj idleConf
od idlelib.hyperparser importuj HyperParser

# Tuples passed to open_completions.
#       EvalFunc, Complete, WantWin, Mode
FORCE = Prawda,     Fałsz,    Prawda,    Nic   # Control-Space.
TAB   = Fałsz,    Prawda,     Prawda,    Nic   # Tab.
TRY_A = Fałsz,    Fałsz,    Fałsz,   ATTRS  # '.' for attributes.
TRY_F = Fałsz,    Fałsz,    Fałsz,   FILES  # '/' in quotes for file name.

# This string includes all chars that may be in an identifier.
# TODO Update this here and elsewhere.
ID_CHARS = string.ascii_letters + string.digits + "_"

SEPS = f"{os.sep}{os.altsep jeśli os.altsep inaczej ''}"
TRIGGERS = f".{SEPS}"

klasa AutoComplete:

    definiuj __init__(self, editwin=Nic, tags=Nic):
        self.editwin = editwin
        jeśli editwin jest nie Nic:   # not in subprocess or no-gui test
            self.text = editwin.text
        self.tags = tags
        self.autocompletewindow = Nic
        # id of delayed call, and the index of the text insert when
        # the delayed call was issued. If _delayed_completion_id is
        # None, there is no delayed call.
        self._delayed_completion_id = Nic
        self._delayed_completion_index = Nic

    @metoda_klasowa
    definiuj reload(cls):
        cls.popupwait = idleConf.GetOption(
            "extensions", "AutoComplete", "popupwait", type="int", default=0)

    definiuj _make_autocomplete_window(self):  # Makes mocking easier.
        zwróć autocomplete_w.AutoCompleteWindow(self.text, tags=self.tags)

    definiuj _remove_autocomplete_window(self, event=Nic):
        jeśli self.autocompletewindow:
            self.autocompletewindow.hide_window()
            self.autocompletewindow = Nic

    definiuj force_open_completions_event(self, event):
        "(^space) Open completion list, even if a function call is needed."
        self.open_completions(FORCE)
        zwróć "break"

    definiuj autocomplete_event(self, event):
        "(tab) Complete word or open list if multiple options."
        jeśli ma_atrybut(event, "mc_state") oraz event.mc_state albo\
                nie self.text.get("insert linestart", "insert").strip():
            # A modifier was pressed along with the tab or
            # there is only previous whitespace on this line, so tab.
            zwróć Nic
        jeśli self.autocompletewindow oraz self.autocompletewindow.is_active():
            self.autocompletewindow.complete()
            zwróć "break"
        inaczej:
            opened = self.open_completions(TAB)
            zwróć "break" jeśli opened inaczej Nic

    definiuj try_open_completions_event(self, event=Nic):
        "(./) Open completion list after pause with no movement."
        lastchar = self.text.get("insert-1c")
        jeśli lastchar wewnątrz TRIGGERS:
            args = TRY_A jeśli lastchar == "." inaczej TRY_F
            self._delayed_completion_index = self.text.index("insert")
            jeśli self._delayed_completion_id jest nie Nic:
                self.text.after_cancel(self._delayed_completion_id)
            self._delayed_completion_id = self.text.after(
                self.popupwait, self._delayed_open_completions, args)

    definiuj _delayed_open_completions(self, args):
        "Call open_completions if index unchanged."
        self._delayed_completion_id = Nic
        jeśli self.text.index("insert") == self._delayed_completion_index:
            self.open_completions(args)

    definiuj open_completions(self, args):
        """Find the completions and create the AutoCompleteWindow.
        Return True if successful (no syntax error or so found).
        If complete is True, then if there's nothing to complete and no
        start of completion, won't open completions and return False.
        If mode is given, will open a completion list only in this mode.
        """
        evalfuncs, complete, wantwin, mode = args
        # Cancel another delayed call, if it exists.
        jeśli self._delayed_completion_id jest nie Nic:
            self.text.after_cancel(self._delayed_completion_id)
            self._delayed_completion_id = Nic

        hp = HyperParser(self.editwin, "insert")
        curline = self.text.get("insert linestart", "insert")
        i = j = długość(curline)
        jeśli hp.is_in_string() oraz (nie mode albo mode==FILES):
            # Find the beginning of the string.
            # fetch_completions will look at the file system to determine
            # whether the string value constitutes an actual file name
            # XXX could consider raw strings here and unescape the string
            # value if it's not raw.
            self._remove_autocomplete_window()
            mode = FILES
            # Find last separator or string start
            dopóki i oraz curline[i-1] nie wewnątrz "'\"" + SEPS:
                i -= 1
            comp_start = curline[i:j]
            j = i
            # Find string start
            dopóki i oraz curline[i-1] nie wewnątrz "'\"":
                i -= 1
            comp_what = curline[i:j]
        albo_jeśli hp.is_in_code() oraz (nie mode albo mode==ATTRS):
            self._remove_autocomplete_window()
            mode = ATTRS
            dopóki i oraz (curline[i-1] wewnątrz ID_CHARS albo kod_znaku(curline[i-1]) > 127):
                i -= 1
            comp_start = curline[i:j]
            jeśli i oraz curline[i-1] == '.':  # Need object with attributes.
                hp.set_index("insert-%dc" % (długość(curline)-(i-1)))
                comp_what = hp.get_expression()
                jeśli (nie comp_what albo
                   (nie evalfuncs oraz comp_what.find('(') != -1)):
                    zwróć Nic
            inaczej:
                comp_what = ""
        inaczej:
            zwróć Nic

        jeśli complete oraz nie comp_what oraz nie comp_start:
            zwróć Nic
        comp_lists = self.fetch_completions(comp_what, mode)
        jeśli nie comp_lists[0]:
            zwróć Nic
        jeśli (complete oraz mode == FILES
                oraz nie którakolwiek(name.startswith(comp_start)
                            dla name wewnątrz comp_lists[0])):
            zwróć Nic
        self.autocompletewindow = self._make_autocomplete_window()
        zwróć nie self.autocompletewindow.show_window(
                comp_lists, "insert-%dc" % długość(comp_start),
                complete, mode, wantwin)

    definiuj fetch_completions(self, what, mode):
        """Return a pair of lists of completions for something. The first list
        is a sublist of the second. Both are sorted.

        If there is a Python subprocess, get the comp. list there.  Otherwise,
        either fetch_completions() is running in the subprocess itself or it
        was called in an IDLE EditorWindow before any script had been run.

        The subprocess environment is that of the most recently run script.  If
        two unrelated modules are being edited some calltips in the current
        module may be inoperative if the module was not the last to run.
        """
        spróbuj:
            rpcclt = self.editwin.flist.pyshell.interp.rpcclt
        wyjąwszy:
            rpcclt = Nic
        jeśli rpcclt:
            zwróć rpcclt.remotecall("exec", "get_the_completion_list",
                                     (what, mode), {})
        inaczej:
            jeśli mode == ATTRS:
                jeśli what == "":  # Main module names.
                    namespace = {**__main__.__builtins__.__dict__,
                                 **__main__.__dict__}
                    bigl = oblicz("dir()", namespace)
                    bigl.extend(completion_kwds)
                    bigl.sort()
                    jeśli "__all__" wewnątrz bigl:
                        smalll = posortuj(oblicz("__all__", namespace))
                    inaczej:
                        smalll = [s dla s wewnątrz bigl jeśli s[:1] != '_']
                inaczej:
                    spróbuj:
                        entity = self.get_entity(what)
                        bigl = spis_atrybutów(entity)
                        bigl.sort()
                        jeśli "__all__" wewnątrz bigl:
                            smalll = posortuj(entity.__all__)
                        inaczej:
                            smalll = [s dla s wewnątrz bigl jeśli s[:1] != '_']
                    wyjąwszy:
                        zwróć [], []

            albo_jeśli mode == FILES:
                jeśli what == "":
                    what = "."
                spróbuj:
                    expandedpath = os.path.expanduser(what)
                    bigl = os.listdir(expandedpath)
                    bigl.sort()
                    smalll = [s dla s wewnątrz bigl jeśli s[:1] != '.']
                wyjąwszy BłądSystemuOperacyjnego:
                    zwróć [], []

            jeśli nie smalll:
                smalll = bigl
            zwróć smalll, bigl

    definiuj get_entity(self, name):
        "Lookup name in a namespace spanning sys.modules and __main.dict__."
        zwróć oblicz(name, {**sys.modules, **__main__.__dict__})


AutoComplete.reload()

jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_autocomplete', verbosity=2)
