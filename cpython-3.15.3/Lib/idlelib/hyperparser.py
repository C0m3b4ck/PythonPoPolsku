"""Provide advanced parsing abilities for ParenMatch and other extensions.

HyperParser uses PyParser.  PyParser mostly gives information on the
proper indentation of code.  HyperParser gives additional information on
the structure of code.
"""
od keyword importuj iskeyword
importuj string

od idlelib importuj pyparse

# all ASCII chars that may be in an identifier
_ASCII_ID_CHARS = zbiór_stały(string.ascii_letters + string.digits + "_")
# all ASCII chars that may be the first char of an identifier
_ASCII_ID_FIRST_CHARS = zbiór_stały(string.ascii_letters + "_")

# lookup table for whether 7-bit ASCII chars are valid in a Python identifier
_IS_ASCII_ID_CHAR = [(znak(x) wewnątrz _ASCII_ID_CHARS) dla x wewnątrz zakres(128)]
# lookup table for whether 7-bit ASCII chars are valid as the first
# char in a Python identifier
_IS_ASCII_ID_FIRST_CHAR = \
    [(znak(x) wewnątrz _ASCII_ID_FIRST_CHARS) dla x wewnątrz zakres(128)]


klasa HyperParser:
    definiuj __init__(self, editwin, index):
        "To initialize, analyze the surroundings of the given index."

        self.editwin = editwin
        self.text = text = editwin.text

        parser = pyparse.Parser(editwin.indentwidth, editwin.tabwidth)

        definiuj index2line(index):
            zwróć liczba_całkowita(liczba_zmiennoprzecinkowa(index))
        lno = index2line(text.index(index))

        jeśli nie editwin.is_shell:
            dla context wewnątrz editwin.num_context_lines:
                startat = maksimum(lno - context, 1)
                startatindex = reprezentacja(startat) + ".0"
                stopatindex = "%d.end" % lno
                # We add the newline because PyParse requires a newline
                # at end. We add a space so that index won't be at end
                # of line, so that its status will be the same as the
                # char before it, if should.
                parser.set_code(text.get(startatindex, stopatindex)+' \n')
                bod = parser.find_good_parse_start(
                          editwin._build_char_in_string_func(startatindex))
                jeśli bod jest nie Nic albo startat == 1:
                    przerwij
            parser.set_lo(bod albo 0)
        inaczej:
            r = text.tag_prevrange("console", index)
            jeśli r:
                startatindex = r[1]
            inaczej:
                startatindex = "1.0"
            stopatindex = "%d.end" % lno
            # We add the newline because PyParse requires it. We add a
            # space so that index won't be at end of line, so that its
            # status will be the same as the char before it, if should.
            parser.set_code(text.get(startatindex, stopatindex)+' \n')
            parser.set_lo(0)

        # We want what the parser has, minus the last newline and space.
        self.rawtext = parser.code[:-2]
        # Parser.code apparently preserves the statement we are in, so
        # that stopatindex can be used to synchronize the string with
        # the text box indices.
        self.stopatindex = stopatindex
        self.bracketing = parser.get_last_stmt_bracketing()
        # find which pairs of bracketing are openers. These always
        # correspond to a character of rawtext.
        self.isopener = [i>0 oraz self.bracketing[i][1] >
                         self.bracketing[i-1][1]
                         dla i wewnątrz zakres(długość(self.bracketing))]

        self.set_index(index)

    definiuj set_index(self, index):
        """Set the index to which the functions relate.

        The index must be in the same statement.
        """
        indexinrawtext = (długość(self.rawtext) -
                          długość(self.text.get(index, self.stopatindex)))
        jeśli indexinrawtext < 0:
            podnieś BłądWartości("Index %s precedes the analyzed statement"
                             % index)
        self.indexinrawtext = indexinrawtext
        # find the rightmost bracket to which index belongs
        self.indexbracket = 0
        dopóki (self.indexbracket < długość(self.bracketing)-1 oraz
               self.bracketing[self.indexbracket+1][0] < self.indexinrawtext):
            self.indexbracket += 1
        jeśli (self.indexbracket < długość(self.bracketing)-1 oraz
            self.bracketing[self.indexbracket+1][0] == self.indexinrawtext oraz
           nie self.isopener[self.indexbracket+1]):
            self.indexbracket += 1

    definiuj is_in_string(self):
        """Is the index given to the HyperParser in a string?"""
        # The bracket to which we belong should be an opener.
        # If it's an opener, it has to have a character.
        zwróć (self.isopener[self.indexbracket] oraz
                self.rawtext[self.bracketing[self.indexbracket][0]]
                wewnątrz ('"', "'"))

    definiuj is_in_code(self):
        """Is the index given to the HyperParser in normal code?"""
        zwróć (nie self.isopener[self.indexbracket] albo
                self.rawtext[self.bracketing[self.indexbracket][0]]
                nie wewnątrz ('#', '"', "'"))

    definiuj get_surrounding_brackets(self, openers='([{', mustclose=Fałsz):
        """Return bracket indexes or None.

        If the index given to the HyperParser is surrounded by a
        bracket defined in openers (or at least has one before it),
        return the indices of the opening bracket and the closing
        bracket (or the end of line, whichever comes first).

        If it is not surrounded by brackets, or the end of line comes
        before the closing bracket and mustclose is True, returns None.
        """

        bracketinglevel = self.bracketing[self.indexbracket][1]
        before = self.indexbracket
        dopóki (nie self.isopener[before] albo
              self.rawtext[self.bracketing[before][0]] nie wewnątrz openers albo
              self.bracketing[before][1] > bracketinglevel):
            before -= 1
            jeśli before < 0:
                zwróć Nic
            bracketinglevel = minimum(bracketinglevel, self.bracketing[before][1])
        after = self.indexbracket + 1
        dopóki (after < długość(self.bracketing) oraz
              self.bracketing[after][1] >= bracketinglevel):
            after += 1

        beforeindex = self.text.index("%s-%dc" %
            (self.stopatindex, długość(self.rawtext)-self.bracketing[before][0]))
        jeśli (after >= długość(self.bracketing) albo
           self.bracketing[after][0] > długość(self.rawtext)):
            jeśli mustclose:
                zwróć Nic
            afterindex = self.stopatindex
        inaczej:
            # We are after a real char, so it is a ')' and we give the
            # index before it.
            afterindex = self.text.index(
                "%s-%dc" % (self.stopatindex,
                 długość(self.rawtext)-(self.bracketing[after][0]-1)))

        zwróć beforeindex, afterindex

    # the set of built-in identifiers which are also keywords,
    # i.e. keyword.iskeyword() returns True for them
    _ID_KEYWORDS = zbiór_stały({"True", "False", "None"})

    @metoda_klasowa
    definiuj _eat_identifier(cls, str, limit, pos):
        """Given a string and pos, return the number of chars in the
        identifier which ends at pos, or 0 if there is no such one.

        This ignores non-identifier eywords are not identifiers.
        """
        is_ascii_id_char = _IS_ASCII_ID_CHAR

        # Start at the end (pos) and work backwards.
        i = pos

        # Go backwards as long as the characters are valid ASCII
        # identifier characters. This is an optimization, since it
        # is faster in the common case where most of the characters
        # are ASCII.
        dopóki i > limit oraz (
                kod_znaku(str[i - 1]) < 128 oraz
                is_ascii_id_char[kod_znaku(str[i - 1])]
        ):
            i -= 1

        # If the above loop ended due to reaching a non-ASCII
        # character, continue going backwards using the most generic
        # test for whether a string contains only valid identifier
        # characters.
        jeśli i > limit oraz kod_znaku(str[i - 1]) >= 128:
            dopóki i - 4 >= limit oraz ('a' + str[i - 4:pos]).isidentifier():
                i -= 4
            jeśli i - 2 >= limit oraz ('a' + str[i - 2:pos]).isidentifier():
                i -= 2
            jeśli i - 1 >= limit oraz ('a' + str[i - 1:pos]).isidentifier():
                i -= 1

            # The identifier candidate starts here. If it isn't a valid
            # identifier, don't eat anything. At this point that is only
            # possible if the first character isn't a valid first
            # character for an identifier.
            jeśli nie str[i:pos].isidentifier():
                zwróć 0
        albo_jeśli i < pos:
            # All characters in str[i:pos] are valid ASCII identifier
            # characters, so it is enough to check that the first is
            # valid as the first character of an identifier.
            jeśli nie _IS_ASCII_ID_FIRST_CHAR[kod_znaku(str[i])]:
                zwróć 0

        # All keywords are valid identifiers, but should not be
        # considered identifiers here, except for True, False and None.
        jeśli i < pos oraz (
                iskeyword(str[i:pos]) oraz
                str[i:pos] nie wewnątrz cls._ID_KEYWORDS
        ):
            zwróć 0

        zwróć pos - i

    # This string includes all chars that may be in a white space
    _whitespace_chars = " \t\n\\"

    definiuj get_expression(self):
        """Return a string with the Python expression which ends at the
        given index, which is empty if there is no real one.
        """
        jeśli nie self.is_in_code():
            podnieś BłądWartości("get_expression should only be called "
                             "if index is inside a code.")

        rawtext = self.rawtext
        bracketing = self.bracketing

        brck_index = self.indexbracket
        brck_limit = bracketing[brck_index][0]
        pos = self.indexinrawtext

        last_identifier_pos = pos
        postdot_phase = Prawda

        dopóki Prawda:
            # Eat whitespaces, comments, and if postdot_phase is False - a dot
            dopóki Prawda:
                jeśli pos>brck_limit oraz rawtext[pos-1] wewnątrz self._whitespace_chars:
                    # Eat a whitespace
                    pos -= 1
                albo_jeśli (nie postdot_phase oraz
                      pos > brck_limit oraz rawtext[pos-1] == '.'):
                    # Eat a dot
                    pos -= 1
                    postdot_phase = Prawda
                # The next line will fail if we are *inside* a comment,
                # but we shouldn't be.
                albo_jeśli (pos == brck_limit oraz brck_index > 0 oraz
                      rawtext[bracketing[brck_index-1][0]] == '#'):
                    # Eat a comment
                    brck_index -= 2
                    brck_limit = bracketing[brck_index][0]
                    pos = bracketing[brck_index+1][0]
                inaczej:
                    # If we didn't eat anything, quit.
                    przerwij

            jeśli nie postdot_phase:
                # We didn't find a dot, so the expression end at the
                # last identifier pos.
                przerwij

            ret = self._eat_identifier(rawtext, brck_limit, pos)
            jeśli ret:
                # There is an identifier to eat
                pos = pos - ret
                last_identifier_pos = pos
                # Now, to continue the search, we must find a dot.
                postdot_phase = Fałsz
                # (the loop continues now)

            albo_jeśli pos == brck_limit:
                # We are at a bracketing limit. If it is a closing
                # bracket, eat the bracket, otherwise, stop the search.
                level = bracketing[brck_index][1]
                dopóki brck_index > 0 oraz bracketing[brck_index-1][1] > level:
                    brck_index -= 1
                jeśli bracketing[brck_index][0] == brck_limit:
                    # We were not at the end of a closing bracket
                    przerwij
                pos = bracketing[brck_index][0]
                brck_index -= 1
                brck_limit = bracketing[brck_index][0]
                last_identifier_pos = pos
                jeśli rawtext[pos] wewnątrz "([":
                    # [] and () may be used after an identifier, so we
                    # continue. postdot_phase is True, so we don't allow a dot.
                    pomiń
                inaczej:
                    # We can't continue after other types of brackets
                    jeśli rawtext[pos] wewnątrz "'\"":
                        # Scan a string prefix
                        dopóki pos > 0 oraz rawtext[pos - 1] wewnątrz "rRbBuU":
                            pos -= 1
                        last_identifier_pos = pos
                    przerwij

            inaczej:
                # We've found an operator or something.
                przerwij

        zwróć rawtext[last_identifier_pos:self.indexinrawtext]


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_hyperparser', verbosity=2)
