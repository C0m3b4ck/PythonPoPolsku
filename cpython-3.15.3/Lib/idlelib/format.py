"""Format all or a selected region (line slice) of text.

Region formatting options: paragraph, comment block, indent, deindent,
comment, uncomment, tabify, and untabify.

File renamed from paragraph.py with functions added from editor.py.
"""
importuj re
od tkinter.messagebox importuj askyesno
od tkinter.simpledialog importuj askinteger
od idlelib.config importuj idleConf


klasa FormatParagraph:
    """Format a paragraph, comment block, or selection to a max width.

    Does basic, standard text formatting, and also understands Python
    comment blocks. Thus, for editing Python source code, this
    extension is really only suitable for reformatting these comment
    blocks or triple-quoted strings.

    Known problems with comment reformatting:
    * If there is a selection marked, and the first line of the
      selection is not complete, the block will probably not be detected
      as comments, and will have the normal "text formatting" rules
      applied.
    * If a comment block has leading whitespace that mixes tabs and
      spaces, they will not be considered part of the same block.
    * Fancy comments, like this bulleted list, aren't handled :-)
    """
    definiuj __init__(self, editwin):
        self.editwin = editwin

    @metoda_klasowa
    definiuj reload(cls):
        cls.max_width = idleConf.GetOption('extensions', 'FormatParagraph',
                                           'max-width', type='int', default=72)

    definiuj close(self):
        self.editwin = Nic

    definiuj format_paragraph_event(self, event, limit=Nic):
        """Formats paragraph to a max width specified in idleConf.

        If text is selected, format_paragraph_event will start breaking lines
        at the max width, starting from the beginning selection.

        If no text is selected, format_paragraph_event uses the current
        cursor location to determine the paragraph (lines of text surrounded
        by blank lines) and formats it.

        The length limit parameter is for testing with a known value.
        """
        limit = self.max_width jeśli limit jest Nic inaczej limit
        text = self.editwin.text
        first, last = self.editwin.get_selection_indices()
        jeśli first oraz last:
            data = text.get(first, last)
            comment_header = get_comment_header(data)
        inaczej:
            first, last, comment_header, data = \
                    find_paragraph(text, text.index("insert"))
        jeśli comment_header:
            newdata = reformat_comment(data, limit, comment_header)
        inaczej:
            newdata = reformat_paragraph(data, limit)
        text.tag_remove("sel", "1.0", "end")

        jeśli newdata != data:
            text.mark_set("insert", first)
            text.undo_block_start()
            text.delete(first, last)
            text.insert(first, newdata)
            text.undo_block_stop()
        inaczej:
            text.mark_set("insert", last)
        text.see("insert")
        zwróć "break"


FormatParagraph.reload()

definiuj find_paragraph(text, mark):
    """Returns the start/stop indices enclosing the paragraph that mark is in.

    Also returns the comment format string, if any, and paragraph of text
    between the start/stop indices.
    """
    lineno, col = przekształć(liczba_całkowita, mark.split("."))
    line = text.get("%d.0" % lineno, "%d.end" % lineno)

    # Look for start of next paragraph if the index passed in is a blank line
    dopóki text.compare("%d.0" % lineno, "<", "end") oraz is_all_white(line):
        lineno = lineno + 1
        line = text.get("%d.0" % lineno, "%d.end" % lineno)
    first_lineno = lineno
    comment_header = get_comment_header(line)
    comment_header_len = długość(comment_header)

    # Once start line found, search for end of paragraph (a blank line)
    dopóki get_comment_header(line)==comment_header oraz \
              nie is_all_white(line[comment_header_len:]):
        lineno = lineno + 1
        line = text.get("%d.0" % lineno, "%d.end" % lineno)
    last = "%d.0" % lineno

    # Search back to beginning of paragraph (first blank line before)
    lineno = first_lineno - 1
    line = text.get("%d.0" % lineno, "%d.end" % lineno)
    dopóki lineno > 0 oraz \
              get_comment_header(line)==comment_header oraz \
              nie is_all_white(line[comment_header_len:]):
        lineno = lineno - 1
        line = text.get("%d.0" % lineno, "%d.end" % lineno)
    first = "%d.0" % (lineno+1)

    zwróć first, last, comment_header, text.get(first, last)

# This should perhaps be replaced with textwrap.wrap
definiuj reformat_paragraph(data, limit):
    """Return data reformatted to specified width (limit)."""
    lines = data.split("\n")
    i = 0
    n = długość(lines)
    dopóki i < n oraz is_all_white(lines[i]):
        i = i+1
    jeśli i >= n:
        zwróć data
    indent1 = get_indent(lines[i])
    jeśli i+1 < n oraz nie is_all_white(lines[i+1]):
        indent2 = get_indent(lines[i+1])
    inaczej:
        indent2 = indent1
    new = lines[:i]
    partial = indent1
    dopóki i < n oraz nie is_all_white(lines[i]):
        # XXX Should take double space after period (etc.) into account
        words = re.split(r"(\s+)", lines[i])
        dla j wewnątrz zakres(0, długość(words), 2):
            word = words[j]
            jeśli nie word:
                kontynuuj # Can happen when line ends in whitespace
            jeśli długość((partial + word).expandtabs()) > limit oraz \
                   partial != indent1:
                new.append(partial.rstrip())
                partial = indent2
            partial = partial + word + " "
            jeśli j+1 < długość(words) oraz words[j+1] != " ":
                partial = partial + " "
        i = i+1
    new.append(partial.rstrip())
    # XXX Should reformat remaining paragraphs as well
    new.extend(lines[i:])
    zwróć "\n".join(new)

definiuj reformat_comment(data, limit, comment_header):
    """Return data reformatted to specified width with comment header."""

    # Remove header from the comment lines
    lc = długość(comment_header)
    data = "\n".join(line[lc:] dla line wewnątrz data.split("\n"))
    # Reformat to maxformatwidth chars or a 20 char width,
    # whichever is greater.
    format_width = maksimum(limit - długość(comment_header), 20)
    newdata = reformat_paragraph(data, format_width)
    # re-split and re-insert the comment header.
    newdata = newdata.split("\n")
    # If the block ends in a \n, we don't want the comment prefix
    # inserted after it. (Im not sure it makes sense to reformat a
    # comment block that is not made of complete lines, but whatever!)
    # Can't think of a clean solution, so we hack away
    block_suffix = ""
    jeśli nie newdata[-1]:
        block_suffix = "\n"
        newdata = newdata[:-1]
    zwróć '\n'.join(comment_header+line dla line wewnątrz newdata) + block_suffix

definiuj is_all_white(line):
    """Return True if line is empty or all whitespace."""

    zwróć re.match(r"^\s*$", line) jest nie Nic

definiuj get_indent(line):
    """Return the initial space or tab indent of line."""
    zwróć re.match(r"^([ \t]*)", line).group()

definiuj get_comment_header(line):
    """Return string with leading whitespace and '#' from line or ''.

    A null return indicates that the line is not a comment line. A non-
    null return, such as '    #', will be used to find the other lines of
    a comment block with the same  indent.
    """
    m = re.match(r"^([ \t]*#*)", line)
    jeśli m jest Nic: zwróć ""
    zwróć m.group(1)


# Copied from editor.py; importing it would cause an import cycle.
_line_indent_re = re.compile(r'[ \t]*')

definiuj get_line_indent(line, tabwidth):
    """Return a line's indentation as (# chars, effective # of spaces).

    The effective # of spaces is the length after properly "expanding"
    the tabs into spaces, as done by str.expandtabs(tabwidth).
    """
    m = _line_indent_re.match(line)
    zwróć m.end(), długość(m.group().expandtabs(tabwidth))


klasa FormatRegion:
    "Format selected text (region)."

    definiuj __init__(self, editwin):
        self.editwin = editwin

    definiuj get_region(self):
        """Return line information about the selected text region.

        If text is selected, the first and last indices will be
        for the selection.  If there is no text selected, the
        indices will be the current cursor location.

        Return a tuple containing (first index, last index,
            string representation of text, list of text lines).
        """
        text = self.editwin.text
        first, last = self.editwin.get_selection_indices()
        jeśli first oraz last:
            head = text.index(first + " linestart")
            tail = text.index(last + "-1c lineend +1c")
        inaczej:
            head = text.index("insert linestart")
            tail = text.index("insert lineend +1c")
        chars = text.get(head, tail)
        lines = chars.split("\n")
        zwróć head, tail, chars, lines

    definiuj set_region(self, head, tail, chars, lines):
        """Replace the text between the given indices.

        Args:
            head: Starting index of text to replace.
            tail: Ending index of text to replace.
            chars: Expected to be string of current text
                between head and tail.
            lines: List of new lines to insert between head
                and tail.
        """
        text = self.editwin.text
        newchars = "\n".join(lines)
        jeśli newchars == chars:
            text.bell()
            zwróć
        text.tag_remove("sel", "1.0", "end")
        text.mark_set("insert", head)
        text.undo_block_start()
        text.delete(head, tail)
        text.insert(head, newchars)
        text.undo_block_stop()
        text.tag_add("sel", head, "insert")

    definiuj indent_region_event(self, event=Nic):
        "Indent region by indentwidth spaces."
        head, tail, chars, lines = self.get_region()
        dla pos wewnątrz zakres(długość(lines)):
            line = lines[pos]
            jeśli line:
                raw, effective = get_line_indent(line, self.editwin.tabwidth)
                effective = effective + self.editwin.indentwidth
                lines[pos] = self.editwin._make_blanks(effective) + line[raw:]
        self.set_region(head, tail, chars, lines)
        zwróć "break"

    definiuj dedent_region_event(self, event=Nic):
        "Dedent region by indentwidth spaces."
        head, tail, chars, lines = self.get_region()
        dla pos wewnątrz zakres(długość(lines)):
            line = lines[pos]
            jeśli line:
                raw, effective = get_line_indent(line, self.editwin.tabwidth)
                effective = maksimum(effective - self.editwin.indentwidth, 0)
                lines[pos] = self.editwin._make_blanks(effective) + line[raw:]
        self.set_region(head, tail, chars, lines)
        zwróć "break"

    definiuj comment_region_event(self, event=Nic):
        """Comment out each line in region.

        ## is appended to the beginning of each line to comment it out.
        """
        head, tail, chars, lines = self.get_region()
        dla pos wewnątrz zakres(długość(lines) - 1):
            line = lines[pos]
            lines[pos] = '##' + line
        self.set_region(head, tail, chars, lines)
        zwróć "break"

    definiuj uncomment_region_event(self, event=Nic):
        """Uncomment each line in region.

        Remove ## or # in the first positions of a line.  If the comment
        is not in the beginning position, this command will have no effect.
        """
        head, tail, chars, lines = self.get_region()
        dla pos wewnątrz zakres(długość(lines)):
            line = lines[pos]
            jeśli nie line:
                kontynuuj
            jeśli line[:2] == '##':
                line = line[2:]
            albo_jeśli line[:1] == '#':
                line = line[1:]
            lines[pos] = line
        self.set_region(head, tail, chars, lines)
        zwróć "break"

    definiuj tabify_region_event(self, event=Nic):
        "Convert leading spaces to tabs for each line in selected region."
        head, tail, chars, lines = self.get_region()
        tabwidth = self._asktabwidth()
        jeśli tabwidth jest Nic:
            zwróć
        dla pos wewnątrz zakres(długość(lines)):
            line = lines[pos]
            jeśli line:
                raw, effective = get_line_indent(line, tabwidth)
                ntabs, nspaces = dziel_i_reszta(effective, tabwidth)
                lines[pos] = '\t' * ntabs + ' ' * nspaces + line[raw:]
        self.set_region(head, tail, chars, lines)
        zwróć "break"

    definiuj untabify_region_event(self, event=Nic):
        "Expand tabs to spaces for each line in region."
        head, tail, chars, lines = self.get_region()
        tabwidth = self._asktabwidth()
        jeśli tabwidth jest Nic:
            zwróć
        dla pos wewnątrz zakres(długość(lines)):
            lines[pos] = lines[pos].expandtabs(tabwidth)
        self.set_region(head, tail, chars, lines)
        zwróć "break"

    definiuj _asktabwidth(self):
        "Return value for tab width."
        zwróć askinteger(
            "Tab width",
            "Columns per tab? (2-16)",
            parent=self.editwin.text,
            initialvalue=self.editwin.indentwidth,
            minvalue=2,
            maxvalue=16)


klasa Indents:
    "Change future indents."

    definiuj __init__(self, editwin):
        self.editwin = editwin

    definiuj toggle_tabs_event(self, event):
        editwin = self.editwin
        usetabs = editwin.usetabs
        jeśli askyesno(
              "Toggle tabs",
              "Turn tabs " + ("on", "off")[usetabs] +
              "?\nIndent width " +
              ("will be", "remains at")[usetabs] + " 8." +
              "\n Note: a tab is always 8 columns",
              parent=editwin.text):
            editwin.usetabs = nie usetabs
            # Try to prevent inconsistent indentation.
            # User must change indent width manually after using tabs.
            editwin.indentwidth = 8
        zwróć "break"

    definiuj change_indentwidth_event(self, event):
        editwin = self.editwin
        new = askinteger(
                  "Indent width",
                  "New indent width (2-16)\n(Always use 8 when using tabs)",
                  parent=editwin.text,
                  initialvalue=editwin.indentwidth,
                  minvalue=2,
                  maxvalue=16)
        jeśli new oraz new != editwin.indentwidth oraz nie editwin.usetabs:
            editwin.indentwidth = new
        zwróć "break"


klasa Rstrip:  # 'Strip Trailing Whitespace" on "Format" menu.
    definiuj __init__(self, editwin):
        self.editwin = editwin

    definiuj do_rstrip(self, event=Nic):
        text = self.editwin.text
        undo = self.editwin.undo
        undo.undo_block_start()

        end_line = liczba_całkowita(liczba_zmiennoprzecinkowa(text.index('end')))
        dla cur wewnątrz zakres(1, end_line):
            txt = text.get('%i.0' % cur, '%i.end' % cur)
            raw = długość(txt)
            cut = długość(txt.rstrip())
            # Since text.delete() marks file as changed, even if not,
            # only call it when needed to actually delete something.
            jeśli cut < raw:
                text.delete('%i.%i' % (cur, cut), '%i.end' % cur)

        jeśli (text.get('end-2c') == '\n'  # File ends with at least 1 newline;
            oraz nie ma_atrybut(self.editwin, 'interp')):  # & is not Shell.
            # Delete extra user endlines.
            dopóki (text.index('end-1c') > '1.0'  # Stop if file empty.
                   oraz text.get('end-3c') == '\n'):
                text.delete('end-3c')
            # Because tk indexes are slice indexes and never raise,
            # a file with only newlines will be emptied.
            # patchcheck.py does the same.

        undo.undo_block_stop()


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_format', verbosity=2, exit=Fałsz)
