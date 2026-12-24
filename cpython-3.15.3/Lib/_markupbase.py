"""Shared support for scanning document type declarations in HTML and XHTML.

This module is used as a foundation for the html.parser module.  It has no
documented public API and should not be used directly.

"""

importuj re

_declname_match = re.compile(r'[a-zA-Z][-_.a-zA-Z0-9]*\s*').match
_declstringlit_match = re.compile(r'(\'[^\']*\'|"[^"]*")\s*').match
_commentclose = re.compile(r'--\s*>')
_markedsectionclose = re.compile(r']\s*]\s*>')

# An analysis of the MS-Word extensions is available at
# http://web.archive.org/web/20060321153828/http://www.planetpublish.com/xmlarena/xap/Thursday/WordtoXML.pdf

_msmarkedsectionclose = re.compile(r']\s*>')

usuń re


klasa ParserBase:
    """Parser base class which provides some common support methods used
    by the SGML/HTML and XHTML parsers."""

    definiuj __init__(self):
        jeśli self.__class__ jest ParserBase:
            podnieś BłądWykonania(
                "_markupbase.ParserBase musi być dziedziczony")

    definiuj reset(self):
        self.lineno = 1
        self.offset = 0

    definiuj getpos(self):
        """Return current line number and offset."""
        zwróć self.lineno, self.offset

    # Internal -- update line number and offset.  This should be
    # called for each piece of data exactly once, in order -- in other
    # words the concatenation of all the input strings to this
    # function should be exactly the entire input.
    definiuj updatepos(self, i, j):
        jeśli i >= j:
            zwróć j
        rawdata = self.rawdata
        nlines = rawdata.count("\n", i, j)
        jeśli nlines:
            self.lineno = self.lineno + nlines
            pos = rawdata.rindex("\n", i, j) # Should not fail
            self.offset = j-(pos+1)
        inaczej:
            self.offset = self.offset + j-i
        zwróć j

    _decl_otherchars = ''

    # Internal -- parse declaration (for use by subclasses).
    definiuj parse_declaration(self, i):
        # This is some sort of declaration; in "HTML as
        # deployed," this should only be the document type
        # declaration ("<!DOCTYPE html...>").
        # ISO 8879:1986, however, has more complex
        # declaration syntax for elements in <!...>, including:
        # --comment--
        # [marked section]
        # name in the following list: ENTITY, DOCTYPE, ELEMENT,
        # ATTLIST, NOTATION, SHORTREF, USEMAP,
        # LINKTYPE, LINK, IDLINK, USELINK, SYSTEM
        rawdata = self.rawdata
        j = i + 2
        zapewnij rawdata[i:j] == "<!", "unexpected call to parse_declaration"
        jeśli rawdata[j:j+1] == ">":
            # the empty comment <!>
            zwróć j + 1
        jeśli rawdata[j:j+1] wewnątrz ("-", ""):
            # Start of comment followed by buffer boundary,
            # or just a buffer boundary.
            zwróć -1
        # A simple, practical version could look like: ((name|stringlit) S*) + '>'
        n = długość(rawdata)
        jeśli rawdata[j:j+2] == '--': #comment
            # Locate --.*-- as the body of the comment
            zwróć self.parse_comment(i)
        albo_jeśli rawdata[j] == '[': #marked section
            # Locate [statusWord [...arbitrary SGML...]] as the body of the marked section
            # Where statusWord is one of TEMP, CDATA, IGNORE, INCLUDE, RCDATA
            # Note that this is extended by Microsoft Office "Save as Web" function
            # to include [if...] and [endif].
            zwróć self.parse_marked_section(i)
        inaczej: #all other declaration elements
            decltype, j = self._scan_name(j, i)
        jeśli j < 0:
            zwróć j
        jeśli decltype == "doctype":
            self._decl_otherchars = ''
        dopóki j < n:
            c = rawdata[j]
            jeśli c == ">":
                # end of declaration syntax
                data = rawdata[i+2:j]
                jeśli decltype == "doctype":
                    self.handle_decl(data)
                inaczej:
                    # According to the HTML5 specs sections "8.2.4.44 Bogus
                    # comment state" and "8.2.4.45 Markup declaration open
                    # state", a comment token should be emitted.
                    # Calling unknown_decl provides more flexibility though.
                    self.unknown_decl(data)
                zwróć j + 1
            jeśli c wewnątrz "\"'":
                m = _declstringlit_match(rawdata, j)
                jeśli nie m:
                    zwróć -1 # incomplete
                j = m.end()
            albo_jeśli c wewnątrz "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ":
                name, j = self._scan_name(j, i)
            albo_jeśli c wewnątrz self._decl_otherchars:
                j = j + 1
            albo_jeśli c == "[":
                # this could be handled in a separate doctype parser
                jeśli decltype == "doctype":
                    j = self._parse_doctype_subset(j + 1, i)
                albo_jeśli decltype wewnątrz {"attlist", "linktype", "link", "element"}:
                    # must tolerate []'d groups in a content model in an element declaration
                    # also in data attribute specifications of attlist declaration
                    # also link type declaration subsets in linktype declarations
                    # also link attribute specification lists in link declarations
                    podnieś BłądWarunku("nieobsługiwany znak '[' w deklaracji %s" % decltype)
                inaczej:
                    podnieś BłądWarunku("nieoczekiwany znak '[' w deklaracji")
            inaczej:
                podnieś BłądWarunku("nieoczekiwany znak %r w deklaracji" % rawdata[j])
            jeśli j < 0:
                zwróć j
        zwróć -1 # incomplete

    # Internal -- parse a marked section
    # Override this to handle MS-word extension syntax <![if word]>content<![endif]>
    definiuj parse_marked_section(self, i, report=1):
        rawdata= self.rawdata
        zapewnij rawdata[i:i+3] == '<![', "unexpected call to parse_marked_section()"
        sectName, j = self._scan_name( i+3, i )
        jeśli j < 0:
            zwróć j
        jeśli sectName wewnątrz {"temp", "cdata", "ignore", "include", "rcdata"}:
            # look for standard ]]> ending
            match= _markedsectionclose.search(rawdata, i+3)
        albo_jeśli sectName wewnątrz {"if", "else", "endif"}:
            # look for MS Office ]> ending
            match= _msmarkedsectionclose.search(rawdata, i+3)
        inaczej:
            podnieś BłądWarunku(
                'nieznane słowo kluczowe statusu %r w sekcji oznaczonej' % rawdata[i+3:j]
            )
        jeśli nie match:
            zwróć -1
        jeśli report:
            j = match.start(0)
            self.unknown_decl(rawdata[i+3: j])
        zwróć match.end(0)

    # Internal -- parse comment, return length or -1 if not terminated
    definiuj parse_comment(self, i, report=1):
        rawdata = self.rawdata
        jeśli rawdata[i:i+4] != '<!--':
            podnieś BłądWarunku('nieoczekiwane wywołanie parse_comment()')
        match = _commentclose.search(rawdata, i+4)
        jeśli nie match:
            zwróć -1
        jeśli report:
            j = match.start(0)
            self.handle_comment(rawdata[i+4: j])
        zwróć match.end(0)

    # Internal -- scan past the internal subset in a <!DOCTYPE declaration,
    # returning the index just past any whitespace following the trailing ']'.
    definiuj _parse_doctype_subset(self, i, declstartpos):
        rawdata = self.rawdata
        n = długość(rawdata)
        j = i
        dopóki j < n:
            c = rawdata[j]
            jeśli c == "<":
                s = rawdata[j:j+2]
                jeśli s == "<":
                    # end of buffer; incomplete
                    zwróć -1
                jeśli s != "<!":
                    self.updatepos(declstartpos, j + 1)
                    podnieś BłądWarunku(
                        "nieoczekiwany znak w wewnętrznym podzbiorze (w %r)" % s
                    )
                jeśli (j + 2) == n:
                    # end of buffer; incomplete
                    zwróć -1
                jeśli (j + 4) > n:
                    # end of buffer; incomplete
                    zwróć -1
                jeśli rawdata[j:j+4] == "<!--":
                    j = self.parse_comment(j, report=0)
                    jeśli j < 0:
                        zwróć j
                    kontynuuj
                name, j = self._scan_name(j + 2, declstartpos)
                jeśli j == -1:
                    zwróć -1
                jeśli name nie wewnątrz {"attlist", "element", "entity", "notation"}:
                    self.updatepos(declstartpos, j + 2)
                    podnieś BłądWarunku(
                        "nieznana deklaracja %r w wewnętrznym podzbiorze" % name
                    )
                # handle the individual names
                meth = pobierz_atrybut(self, "_parse_doctype_" + name)
                j = meth(j, declstartpos)
                jeśli j < 0:
                    zwróć j
            albo_jeśli c == "%":
                # parameter entity reference
                jeśli (j + 1) == n:
                    # end of buffer; incomplete
                    zwróć -1
                s, j = self._scan_name(j + 1, declstartpos)
                jeśli j < 0:
                    zwróć j
                jeśli rawdata[j] == ";":
                    j = j + 1
            albo_jeśli c == "]":
                j = j + 1
                dopóki j < n oraz rawdata[j].isspace():
                    j = j + 1
                jeśli j < n:
                    jeśli rawdata[j] == ">":
                        zwróć j
                    self.updatepos(declstartpos, j)
                    podnieś BłądWarunku("nieoczekiwany znak po wewnętrznym podzbiorze")
                inaczej:
                    zwróć -1
            albo_jeśli c.isspace():
                j = j + 1
            inaczej:
                self.updatepos(declstartpos, j)
                podnieś BłądWarunku("nieoczekiwany znak %r w wewnętrznym podzbiorze" % c)
        # end of buffer reached
        zwróć -1

    # Internal -- scan past <!ELEMENT declarations
    definiuj _parse_doctype_element(self, i, declstartpos):
        name, j = self._scan_name(i, declstartpos)
        jeśli j == -1:
            zwróć -1
        # style content model; just skip until '>'
        rawdata = self.rawdata
        jeśli '>' wewnątrz rawdata[j:]:
            zwróć rawdata.find(">", j) + 1
        zwróć -1

    # Internal -- scan past <!ATTLIST declarations
    definiuj _parse_doctype_attlist(self, i, declstartpos):
        rawdata = self.rawdata
        name, j = self._scan_name(i, declstartpos)
        c = rawdata[j:j+1]
        jeśli c == "":
            zwróć -1
        jeśli c == ">":
            zwróć j + 1
        dopóki 1:
            # scan a series of attribute descriptions; simplified:
            #   name type [value] [#constraint]
            name, j = self._scan_name(j, declstartpos)
            jeśli j < 0:
                zwróć j
            c = rawdata[j:j+1]
            jeśli c == "":
                zwróć -1
            jeśli c == "(":
                # an enumerated type; look for ')'
                jeśli ")" wewnątrz rawdata[j:]:
                    j = rawdata.find(")", j) + 1
                inaczej:
                    zwróć -1
                dopóki rawdata[j:j+1].isspace():
                    j = j + 1
                jeśli nie rawdata[j:]:
                    # end of buffer, incomplete
                    zwróć -1
            inaczej:
                name, j = self._scan_name(j, declstartpos)
            c = rawdata[j:j+1]
            jeśli nie c:
                zwróć -1
            jeśli c wewnątrz "'\"":
                m = _declstringlit_match(rawdata, j)
                jeśli m:
                    j = m.end()
                inaczej:
                    zwróć -1
                c = rawdata[j:j+1]
                jeśli nie c:
                    zwróć -1
            jeśli c == "#":
                jeśli rawdata[j:] == "#":
                    # end of buffer
                    zwróć -1
                name, j = self._scan_name(j + 1, declstartpos)
                jeśli j < 0:
                    zwróć j
                c = rawdata[j:j+1]
                jeśli nie c:
                    zwróć -1
            jeśli c == '>':
                # all done
                zwróć j + 1

    # Internal -- scan past <!NOTATION declarations
    definiuj _parse_doctype_notation(self, i, declstartpos):
        name, j = self._scan_name(i, declstartpos)
        jeśli j < 0:
            zwróć j
        rawdata = self.rawdata
        dopóki 1:
            c = rawdata[j:j+1]
            jeśli nie c:
                # end of buffer; incomplete
                zwróć -1
            jeśli c == '>':
                zwróć j + 1
            jeśli c wewnątrz "'\"":
                m = _declstringlit_match(rawdata, j)
                jeśli nie m:
                    zwróć -1
                j = m.end()
            inaczej:
                name, j = self._scan_name(j, declstartpos)
                jeśli j < 0:
                    zwróć j

    # Internal -- scan past <!ENTITY declarations
    definiuj _parse_doctype_entity(self, i, declstartpos):
        rawdata = self.rawdata
        jeśli rawdata[i:i+1] == "%":
            j = i + 1
            dopóki 1:
                c = rawdata[j:j+1]
                jeśli nie c:
                    zwróć -1
                jeśli c.isspace():
                    j = j + 1
                inaczej:
                    przerwij
        inaczej:
            j = i
        name, j = self._scan_name(j, declstartpos)
        jeśli j < 0:
            zwróć j
        dopóki 1:
            c = self.rawdata[j:j+1]
            jeśli nie c:
                zwróć -1
            jeśli c wewnątrz "'\"":
                m = _declstringlit_match(rawdata, j)
                jeśli m:
                    j = m.end()
                inaczej:
                    zwróć -1    # incomplete
            albo_jeśli c == ">":
                zwróć j + 1
            inaczej:
                name, j = self._scan_name(j, declstartpos)
                jeśli j < 0:
                    zwróć j

    # Internal -- scan a name token and the new position and the token, or
    # return -1 if we've reached the end of the buffer.
    definiuj _scan_name(self, i, declstartpos):
        rawdata = self.rawdata
        n = długość(rawdata)
        jeśli i == n:
            zwróć Nic, -1
        m = _declname_match(rawdata, i)
        jeśli m:
            s = m.group()
            name = s.strip()
            jeśli (i + długość(s)) == n:
                zwróć Nic, -1  # end of buffer
            zwróć name.lower(), m.end()
        inaczej:
            self.updatepos(declstartpos, i)
            podnieś BłądWarunku(
                "oczekiwano tokena nazwy przy %r" % rawdata[declstartpos:declstartpos+20]
            )

    # To be overridden -- handlers for unknown objects
    definiuj unknown_decl(self, data):
        pomiń
