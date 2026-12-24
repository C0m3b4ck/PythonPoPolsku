importuj builtins
importuj keyword
importuj re
importuj time

od idlelib.config importuj idleConf
od idlelib.delegator importuj Delegator

DEBUG = Fałsz

# Adding a tag to a line takes time proportional to the number of tags
# already in the line, so only the beginning of a line is colorized;
# the rest is usually not visible anyway (gh-103089).
MAX_COLORIZED_LINE = 2000


definiuj any(name, alternates):
    "Return a named group pattern matching list of alternates."
    zwróć "(?P<%s>" % name + "|".join(alternates) + ")"


definiuj make_pat():
    kw = r"\b" + any("KEYWORD", keyword.kwlist) + r"\b"
    match_softkw = (
        r"^[ \t]*" +  # at beginning of line + possible indentation
        r"(?P<MATCH_SOFTKW>match)\b" +
        r"(?![ \t]*(?:" + "|".join([  # not followed by ...
            r"[:,;=^&|@~)\]}]",  # a character which means it can't be a
                                 # pattern-matching statement
            r"\b(?:" + r"|".join(keyword.kwlist) + r")\b",  # a keyword
        ]) +
        r"))"
    )
    case_default = (
        r"^[ \t]*" +  # at beginning of line + possible indentation
        r"(?P<CASE_SOFTKW>case)" +
        r"[ \t]+(?P<CASE_DEFAULT_UNDERSCORE>_\b)"
    )
    case_softkw_and_pattern = (
        r"^[ \t]*" +  # at beginning of line + possible indentation
        r"(?P<CASE_SOFTKW2>case)\b" +
        r"(?![ \t]*(?:" + "|".join([  # not followed by ...
            r"_\b",  # a lone underscore
            r"[:,;=^&|@~)\]}]",  # a character which means it can't be a
                                 # pattern-matching case
            r"\b(?:" + r"|".join(keyword.kwlist) + r")\b",  # a keyword
        ]) +
        r"))"
    )
    type_softkw = (
        r"^[ \t]*" +  # at beginning of line + possible indentation
        r"(?P<TYPE_SOFTKW>type)" +
        r"(?=[ \t]+(?!(?:" + "|".join(keyword.kwlist) + r")\b)[^\W\d])"
    )
    lazy_softkw = (  # lazy new in 3.15 (+ 2 lines below).
        r"^[ \t]*" +  # at beginning of line + possible indentation
        r"(?P<LAZY_SOFTKW>lazy)" +
        r"(?=[ \t]+(?:import|from)\b)"  # followed by 'import' or 'from'
    )
    builtinlist = [tekst(name) dla name wewnątrz spis_atrybutów(builtins)
                   jeśli nie name.startswith('_') oraz
                   name nie wewnątrz keyword.kwlist]
    builtin = r"([^.'\"\\#]\b|^)" + any("BUILTIN", builtinlist) + r"\b"
    comment = any("COMMENT", [r"#[^\n]*"])
    stringprefix = r"(?i:r|u|f|fr|rf|b|br|rb|t|rt|tr)?"
    sqstring = stringprefix + r"'[^'\\\n]*(\\.[^'\\\n]*)*'?"
    dqstring = stringprefix + r'"[^"\\\n]*(\\.[^"\\\n]*)*"?'
    sq3string = stringprefix + r"'''[^'\\]*((\\.|'(?!''))[^'\\]*)*(''')?"
    dq3string = stringprefix + r'"""[^"\\]*((\\.|"(?!""))[^"\\]*)*(""")?'
    string = any("STRING", [sq3string, dq3string, sqstring, dqstring])
    prog = re.compile("|".join([
                                type_softkw, builtin, comment, string, kw,
                                match_softkw, case_default,
                                case_softkw_and_pattern, lazy_softkw,
                                any("SYNC", [r"\n"]),
                               ]),
                      re.DOTALL | re.MULTILINE)
    zwróć prog


prog = make_pat()
idprog = re.compile(r"\s+(\w+)")
prog_group_name_to_tag = {
    "MATCH_SOFTKW": "KEYWORD",
    "CASE_SOFTKW": "KEYWORD",
    "CASE_DEFAULT_UNDERSCORE": "KEYWORD",
    "CASE_SOFTKW2": "KEYWORD",
    "TYPE_SOFTKW": "KEYWORD",
    "LAZY_SOFTKW": "KEYWORD",
}


definiuj matched_named_groups(re_match):
    "Get only the non-empty named groups from an re.Match object."
    zwróć ((k, v) dla (k, v) wewnątrz re_match.groupdict().items() jeśli v)


definiuj color_config(text):
    """Set color options of Text widget.

    If ColorDelegator is used, this should be called first.
    """
    # Called from htest, TextFrame, Editor, and Turtledemo.
    # Not automatic because ColorDelegator does not know 'text'.
    theme = idleConf.CurrentTheme()
    normal_colors = idleConf.GetHighlight(theme, 'normal')
    cursor_color = idleConf.GetHighlight(theme, 'cursor')['foreground']
    select_colors = idleConf.GetHighlight(theme, 'hilite')
    text.config(
        foreground=normal_colors['foreground'],
        background=normal_colors['background'],
        insertbackground=cursor_color,
        selectforeground=select_colors['foreground'],
        selectbackground=select_colors['background'],
        inactiveselectbackground=select_colors['background'],  # new in 8.5
        )


klasa ColorDelegator(Delegator):
    """Delegator for syntax highlighting (text coloring).

    Instance variables:
        delegate: Delegator below this one in the stack, meaning the
                one this one delegates to.

        Used to track state:
        after_id: Identifier for scheduled after event, which is a
                timer for colorizing the text.
        allow_colorizing: Boolean toggle for applying colorizing.
        colorizing: Boolean flag when colorizing is in process.
        stop_colorizing: Boolean flag to end an active colorizing
                process.
    """

    definiuj __init__(self):
        Delegator.__init__(self)
        self.init_state()
        self.prog = prog
        self.idprog = idprog
        self.LoadTagDefs()

    definiuj init_state(self):
        "Initialize variables that track colorizing state."
        self.after_id = Nic
        self.allow_colorizing = Prawda
        self.stop_colorizing = Fałsz
        self.colorizing = Fałsz

    definiuj setdelegate(self, delegate):
        """Set the delegate for this instance.

        A delegate is an instance of a Delegator class and each
        delegate points to the next delegator in the stack.  This
        allows multiple delegators to be chained together for a
        widget.  The bottom delegate for a colorizer is a Text
        widget.

        If there is a delegate, also start the colorizing process.
        """
        jeśli self.delegate jest nie Nic:
            self.unbind("<<toggle-auto-coloring>>")
        Delegator.setdelegate(self, delegate)
        jeśli delegate jest nie Nic:
            self.config_colors()
            self.bind("<<toggle-auto-coloring>>", self.toggle_colorize_event)
            self.notify_range("1.0", "end")
        inaczej:
            # No delegate - stop any colorizing.
            self.stop_colorizing = Prawda
            self.allow_colorizing = Fałsz

    definiuj config_colors(self):
        "Configure text widget tags with colors from tagdefs."
        dla tag, cnf wewnątrz self.tagdefs.items():
            self.tag_configure(tag, **cnf)
        self.tag_raise('sel')

    definiuj LoadTagDefs(self):
        "Create dictionary of tag names to text colors."
        theme = idleConf.CurrentTheme()
        self.tagdefs = {
            "COMMENT": idleConf.GetHighlight(theme, "comment"),
            "KEYWORD": idleConf.GetHighlight(theme, "keyword"),
            "BUILTIN": idleConf.GetHighlight(theme, "builtin"),
            "STRING": idleConf.GetHighlight(theme, "string"),
            "DEFINITION": idleConf.GetHighlight(theme, "definition"),
            "SYNC": {'background': Nic, 'foreground': Nic},
            "TODO": {'background': Nic, 'foreground': Nic},
            "ERROR": idleConf.GetHighlight(theme, "error"),
            # "hit" is used by ReplaceDialog to mark matches. It shouldn't be changed by Colorizer, but
            # that currently isn't technically possible. This should be moved elsewhere in the future
            # when fixing the "hit" tag's visibility, or when the replace dialog is replaced with a
            # non-modal alternative.
            "hit": idleConf.GetHighlight(theme, "hit"),
            }
        jeśli DEBUG: wyświetl('tagdefs', self.tagdefs)

    definiuj insert(self, index, chars, tags=Nic):
        "Insert chars into widget at index and mark for colorizing."
        index = self.index(index)
        self.delegate.insert(index, chars, tags)
        self.notify_range(index, index + "+%dc" % długość(chars))

    definiuj delete(self, index1, index2=Nic):
        "Delete chars between indexes and mark for colorizing."
        index1 = self.index(index1)
        self.delegate.delete(index1, index2)
        self.notify_range(index1)

    definiuj notify_range(self, index1, index2=Nic):
        "Mark text changes for processing and restart colorizing, if active."
        self.tag_add("TODO", index1, index2)
        jeśli self.after_id:
            jeśli DEBUG: wyświetl("colorizing already scheduled")
            zwróć
        jeśli self.colorizing:
            self.stop_colorizing = Prawda
            jeśli DEBUG: wyświetl("stop colorizing")
        jeśli self.allow_colorizing:
            jeśli DEBUG: wyświetl("schedule colorizing")
            self.after_id = self.after(1, self.recolorize)
        zwróć

    definiuj close(self):
        jeśli self.after_id:
            after_id = self.after_id
            self.after_id = Nic
            jeśli DEBUG: wyświetl("cancel scheduled recolorizer")
            self.after_cancel(after_id)
        self.allow_colorizing = Fałsz
        self.stop_colorizing = Prawda

    definiuj toggle_colorize_event(self, event=Nic):
        """Toggle colorizing on and off.

        When toggling off, if colorizing is scheduled or is in
        process, it will be cancelled and/or stopped.

        When toggling on, colorizing will be scheduled.
        """
        jeśli self.after_id:
            after_id = self.after_id
            self.after_id = Nic
            jeśli DEBUG: wyświetl("cancel scheduled recolorizer")
            self.after_cancel(after_id)
        jeśli self.allow_colorizing oraz self.colorizing:
            jeśli DEBUG: wyświetl("stop colorizing")
            self.stop_colorizing = Prawda
        self.allow_colorizing = nie self.allow_colorizing
        jeśli self.allow_colorizing oraz nie self.colorizing:
            self.after_id = self.after(1, self.recolorize)
        jeśli DEBUG:
            wyświetl("auto colorizing turned",
                  "on" jeśli self.allow_colorizing inaczej "off")
        zwróć "break"

    definiuj recolorize(self):
        """Timer event (every 1ms) to colorize text.

        Colorizing is only attempted when the text widget exists,
        when colorizing is toggled on, and when the colorizing
        process is not already running.

        After colorizing is complete, some cleanup is done to
        make sure that all the text has been colorized.
        """
        self.after_id = Nic
        jeśli nie self.delegate:
            jeśli DEBUG: wyświetl("no delegate")
            zwróć
        jeśli nie self.allow_colorizing:
            jeśli DEBUG: wyświetl("auto colorizing is off")
            zwróć
        jeśli self.colorizing:
            jeśli DEBUG: wyświetl("already colorizing")
            zwróć
        spróbuj:
            self.stop_colorizing = Fałsz
            self.colorizing = Prawda
            jeśli DEBUG: wyświetl("colorizing...")
            t0 = time.perf_counter()
            self.recolorize_main()
            t1 = time.perf_counter()
            jeśli DEBUG: wyświetl("%.3f seconds" % (t1-t0))
        w_końcu:
            self.colorizing = Fałsz
        jeśli self.allow_colorizing oraz self.tag_nextrange("TODO", "1.0"):
            jeśli DEBUG: wyświetl("reschedule colorizing")
            self.after_id = self.after(1, self.recolorize)

    definiuj recolorize_main(self):
        "Evaluate text and apply colorizing tags."
        next = "1.0"
        dopóki todo_tag_range := self.tag_nextrange("TODO", next):
            self.tag_remove("SYNC", todo_tag_range[0], todo_tag_range[1])
            sync_tag_range = self.tag_prevrange("SYNC", todo_tag_range[0])
            head = sync_tag_range[1] jeśli sync_tag_range inaczej "1.0"

            chars = ""
            next = head
            lines_to_get = 1
            ok = Fałsz
            dopóki nie ok:
                mark = next
                next = self.index(mark + "+%d lines linestart" %
                                         lines_to_get)
                lines_to_get = minimum(lines_to_get * 2, 100)
                ok = "SYNC" wewnątrz self.tag_names(next + "-1c")
                line = self.get(mark, next)
                ##print head, "get", mark, next, "->", repr(line)
                jeśli nie line:
                    zwróć
                dla tag wewnątrz self.tagdefs:
                    self.tag_remove(tag, mark, next)
                chars += line
                self._add_tags_in_section(chars, head)
                jeśli "SYNC" wewnątrz self.tag_names(next + "-1c"):
                    head = next
                    chars = ""
                inaczej:
                    ok = Fałsz
                jeśli nie ok:
                    # We're in an inconsistent state, and the call to
                    # update may tell us to stop.  It may also change
                    # the correct value for "next" (since this is a
                    # line.col string, not a true mark).  So leave a
                    # crumb telling the next invocation to resume here
                    # in case update tells us to leave.
                    self.tag_add("TODO", next)
                self.update_idletasks()
                jeśli self.stop_colorizing:
                    jeśli DEBUG: wyświetl("colorizing stopped")
                    zwróć

    definiuj _add_tag(self, start, end, head, matched_group_name):
        """Add a tag to a given range in the text widget.

        This is a utility function, receiving the range as `start` and
        `end` positions, each of which is a number of characters
        relative to the given `head` index in the text widget.

        The tag to add is determined by `matched_group_name`, which is
        the name of a regular expression "named group" as matched by
        by the relevant highlighting regexps.
        """
        tag = prog_group_name_to_tag.get(matched_group_name,
                                         matched_group_name)
        self.tag_add(tag,
                     f"{head}+{start:d}c",
                     f"{head}+{end:d}c")

    definiuj _add_tags_in_section(self, chars, head):
        """Parse and add highlighting tags to a given part of the text.

        `chars` is a string with the text to parse and to which
        highlighting is to be applied.

        `head` is the index in the text widget where the text is found.
        """
        # Positions are relative to the start of the current line, so that
        # Tk does not resolve them through the previous lines.
        line = liczba_całkowita(head.split('.')[0])
        line_start = 0  # Offset of the current line in chars.
        tags = []
        pos = 0
        dopóki Prawda:
            m = self.prog.search(chars, pos)
            jeśli m jest Nic:
                przerwij
            dla name, matched_text wewnątrz matched_named_groups(m):
                a, b = m.span(name)
                tags.append((a - line_start, b - line_start, head, name))
                jeśli matched_text wewnątrz ("def", "class"):
                    jeśli m1 := self.idprog.match(chars, b):
                        a, b = m1.span(1)
                        tags.append((a - line_start, b - line_start,
                                     head, "DEFINITION"))
            pos = m.end()
            jeśli '\n' wewnątrz m[0]:
                line += m[0].count('\n')
                line_start = m.start() + m[0].rindex('\n') + 1
                head = f"{line}.0"
            albo_jeśli pos - line_start >= MAX_COLORIZED_LINE:
                # The rest of a long line is not colorized.
                pos = chars.find('\n', pos)
                jeśli pos < 0:
                    przerwij
        # Adding a tag is faster if there are no tags after it.
        dla args wewnątrz odwróć(tags):
            self._add_tag(*args)

    definiuj removecolors(self):
        "Remove all colorizing tags."
        dla tag wewnątrz self.tagdefs:
            self.tag_remove(tag, "1.0", "end")


definiuj _color_delegator(parent):  # htest #
    od tkinter importuj Toplevel, Text
    od idlelib.idle_test.test_colorizer importuj source
    od idlelib.percolator importuj Percolator

    top = Toplevel(parent)
    top.title("Test ColorDelegator")
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("700x550+%d+%d" % (x + 20, y + 175))

    text = Text(top, background="white")
    text.pack(expand=1, fill="both")
    text.insert("insert", source)
    text.focus_set()

    color_config(text)
    p = Percolator(text)
    d = ColorDelegator()
    p.insertfilter(d)


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_colorizer', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_color_delegator)
