#
# ElementTree
# $Id: ElementPath.py 3375 2008-02-13 08:05:08Z fredrik $
#
# limited xpath support for element trees
#
# history:
# 2003-05-23 fl   created
# 2003-05-28 fl   added support for // etc
# 2003-08-27 fl   fixed parsing of periods in element names
# 2007-09-10 fl   new selection engine
# 2007-09-12 fl   fixed parent selector
# 2007-09-13 fl   added iterfind; changed findall to return a list
# 2007-11-30 fl   added namespaces support
# 2009-10-30 fl   added child element value filter
#
# Copyright (c) 2003-2009 by Fredrik Lundh.  All rights reserved.
#
# fredrik@pythonware.com
# http://www.pythonware.com
#
# --------------------------------------------------------------------
# The ElementTree toolkit is
#
# Copyright (c) 1999-2009 by Fredrik Lundh
#
# By obtaining, using, and/or copying this software and/or its
# associated documentation, you agree that you have read, understood,
# and will comply with the following terms and conditions:
#
# Permission to use, copy, modify, and distribute this software and
# its associated documentation for any purpose and without fee is
# hereby granted, provided that the above copyright notice appears in
# all copies, and that both that copyright notice and this permission
# notice appear in supporting documentation, and that the name of
# Secret Labs AB or the author not be used in advertising or publicity
# pertaining to distribution of the software without specific, written
# prior permission.
#
# SECRET LABS AB AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH REGARD
# TO THIS SOFTWARE, INCLUDING ALL IMPLIED WARRANTIES OF MERCHANT-
# ABILITY AND FITNESS.  IN NO EVENT SHALL SECRET LABS AB OR THE AUTHOR
# BE LIABLE FOR ANY SPECIAL, INDIRECT OR CONSEQUENTIAL DAMAGES OR ANY
# DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS,
# WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS
# ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE
# OF THIS SOFTWARE.
# --------------------------------------------------------------------

# Licensed to PSF under a Contributor Agreement.
# See https://www.python.org/psf/license for licensing details.

##
# Implementation module for XPath support.  There's usually no reason
# to import this module directly; the <b>ElementTree</b> does this for
# you, if needed.
##

importuj re

xpath_tokenizer_re = re.compile(
    r"("
    r"'[^']*'|\"[^\"]*\"|"
    r"::|"
    r"//?|"
    r"\.\.|"
    r"\(\)|"
    r"!=|"
    r"[/.*:\[\]\(\)@=])|"
    r"((?:\{[^}]+\})?[^/\[\]\(\)@!=\s]+)|"
    r"\s+"
    )

definiuj xpath_tokenizer(pattern, namespaces=Nic):
    default_namespace = namespaces.get('') jeśli namespaces inaczej Nic
    parsing_attribute = Fałsz
    dla token wewnątrz xpath_tokenizer_re.findall(pattern):
        ttype, tag = token
        jeśli tag oraz tag[0] != "{":
            jeśli ":" wewnątrz tag:
                prefix, uri = tag.split(":", 1)
                spróbuj:
                    jeśli nie namespaces:
                        podnieś BłądKlucza
                    wydaj ttype, "{%s}%s" % (namespaces[prefix], uri)
                wyjąwszy BłądKlucza:
                    podnieś BłądSkładni("nie znaleziono prefiksu %r w mapie prefiksów" % prefix) od Nic
            albo_jeśli default_namespace oraz nie parsing_attribute:
                wydaj ttype, "{%s}%s" % (default_namespace, tag)
            inaczej:
                wydaj token
            parsing_attribute = Fałsz
        inaczej:
            wydaj token
            parsing_attribute = ttype == '@'


definiuj get_parent_map(context):
    parent_map = context.parent_map
    jeśli parent_map jest Nic:
        context.parent_map = parent_map = {}
        dla p wewnątrz context.root.iter():
            dla e wewnątrz p:
                parent_map[e] = p
    zwróć parent_map


definiuj _is_wildcard_tag(tag):
    zwróć tag[:3] == '{*}' albo tag[-2:] == '}*'


definiuj _prepare_tag(tag):
    _isinstance, _str = jest_instancją, tekst
    jeśli tag == '{*}*':
        # Same as '*', but no comments or processing instructions.
        # It can be a surprise that '*' includes those, but there is no
        # justification for '{*}*' doing the same.
        definiuj select(context, result):
            dla elem wewnątrz result:
                jeśli _isinstance(elem.tag, _str):
                    wydaj elem
    albo_jeśli tag == '{}*':
        # Any tag that is not in a namespace.
        definiuj select(context, result):
            dla elem wewnątrz result:
                el_tag = elem.tag
                jeśli _isinstance(el_tag, _str) oraz el_tag[0] != '{':
                    wydaj elem
    albo_jeśli tag[:3] == '{*}':
        # The tag in any (or no) namespace.
        suffix = tag[2:]  # '}name'
        no_ns = wycinek(-długość(suffix), Nic)
        tag = tag[3:]
        definiuj select(context, result):
            dla elem wewnątrz result:
                el_tag = elem.tag
                jeśli el_tag == tag albo _isinstance(el_tag, _str) oraz el_tag[no_ns] == suffix:
                    wydaj elem
    albo_jeśli tag[-2:] == '}*':
        # Any tag in the given namespace.
        ns = tag[:-1]
        ns_only = wycinek(Nic, długość(ns))
        definiuj select(context, result):
            dla elem wewnątrz result:
                el_tag = elem.tag
                jeśli _isinstance(el_tag, _str) oraz el_tag[ns_only] == ns:
                    wydaj elem
    inaczej:
        podnieś BłądWykonania(f"wewnętrzny błąd parsera, otrzymano {tag}")
    zwróć select


definiuj prepare_child(next, token):
    tag = token[1]
    jeśli _is_wildcard_tag(tag):
        select_tag = _prepare_tag(tag)
        definiuj select(context, result):
            definiuj select_child(result):
                dla elem wewnątrz result:
                    wydaj od elem
            zwróć select_tag(context, select_child(result))
    inaczej:
        jeśli tag[:2] == '{}':
            tag = tag[2:]  # '{}tag' == 'tag'
        definiuj select(context, result):
            dla elem wewnątrz result:
                dla e wewnątrz elem:
                    jeśli e.tag == tag:
                        wydaj e
    zwróć select

definiuj prepare_star(next, token):
    definiuj select(context, result):
        dla elem wewnątrz result:
            wydaj od elem
    zwróć select

definiuj prepare_self(next, token):
    definiuj select(context, result):
        wydaj od result
    zwróć select

definiuj prepare_descendant(next, token):
    spróbuj:
        token = next()
    wyjąwszy ZatrzymanieIteracji:
        zwróć
    jeśli token[0] == "*":
        tag = "*"
    albo_jeśli nie token[0]:
        tag = token[1]
    inaczej:
        podnieś BłądSkładni("nieprawidłowy descendant")

    jeśli _is_wildcard_tag(tag):
        select_tag = _prepare_tag(tag)
        definiuj select(context, result):
            definiuj select_child(result):
                dla elem wewnątrz result:
                    dla e wewnątrz elem.iter():
                        jeśli e jest nie elem:
                            wydaj e
            zwróć select_tag(context, select_child(result))
    inaczej:
        jeśli tag[:2] == '{}':
            tag = tag[2:]  # '{}tag' == 'tag'
        definiuj select(context, result):
            dla elem wewnątrz result:
                dla e wewnątrz elem.iter(tag):
                    jeśli e jest nie elem:
                        wydaj e
    zwróć select

definiuj prepare_parent(next, token):
    definiuj select(context, result):
        # FIXME: raise error if .. is applied at toplevel?
        parent_map = get_parent_map(context)
        result_map = {}
        dla elem wewnątrz result:
            jeśli elem wewnątrz parent_map:
                parent = parent_map[elem]
                jeśli parent nie wewnątrz result_map:
                    result_map[parent] = Nic
                    wydaj parent
    zwróć select

definiuj prepare_predicate(next, token):
    # FIXME: replace with real parser!!! refs:
    # http://javascript.crockford.com/tdop/tdop.html
    signature = []
    predicate = []
    dopóki 1:
        spróbuj:
            token = next()
        wyjąwszy ZatrzymanieIteracji:
            zwróć
        jeśli token[0] == "]":
            przerwij
        jeśli token == ('', ''):
            # ignore whitespace
            kontynuuj
        jeśli token[0] oraz token[0][:1] wewnątrz "'\"":
            token = "'", token[0][1:-1]
        signature.append(token[0] albo "-")
        predicate.append(token[1])
    signature = "".join(signature)
    # use signature to determine predicate type
    jeśli signature == "@-":
        # [@attribute] predicate
        key = predicate[1]
        definiuj select(context, result):
            dla elem wewnątrz result:
                jeśli elem.get(key) jest nie Nic:
                    wydaj elem
        zwróć select
    jeśli signature == "@-='" albo signature == "@-!='":
        # [@attribute='value'] or [@attribute!='value']
        key = predicate[1]
        value = predicate[-1]
        definiuj select(context, result):
            dla elem wewnątrz result:
                jeśli elem.get(key) == value:
                    wydaj elem
        definiuj select_negated(context, result):
            dla elem wewnątrz result:
                jeśli (attr_value := elem.get(key)) jest nie Nic oraz attr_value != value:
                    wydaj elem
        zwróć select_negated jeśli '!=' wewnątrz signature inaczej select
    jeśli signature == "-" oraz nie re.match(r"\-?\d+$", predicate[0]):
        # [tag]
        tag = predicate[0]
        definiuj select(context, result):
            dla elem wewnątrz result:
                jeśli elem.find(tag) jest nie Nic:
                    wydaj elem
        zwróć select
    jeśli signature == ".='" albo signature == ".!='" albo (
            (signature == "-='" albo signature == "-!='")
            oraz nie re.match(r"\-?\d+$", predicate[0])):
        # [.='value'] or [tag='value'] or [.!='value'] or [tag!='value']
        tag = predicate[0]
        value = predicate[-1]
        jeśli tag:
            definiuj select(context, result):
                dla elem wewnątrz result:
                    dla e wewnątrz elem.findall(tag):
                        jeśli "".join(e.itertext()) == value:
                            wydaj elem
                            przerwij
            definiuj select_negated(context, result):
                dla elem wewnątrz result:
                    dla e wewnątrz elem.iterfind(tag):
                        jeśli "".join(e.itertext()) != value:
                            wydaj elem
                            przerwij
        inaczej:
            definiuj select(context, result):
                dla elem wewnątrz result:
                    jeśli "".join(elem.itertext()) == value:
                        wydaj elem
            definiuj select_negated(context, result):
                dla elem wewnątrz result:
                    jeśli "".join(elem.itertext()) != value:
                        wydaj elem
        zwróć select_negated jeśli '!=' wewnątrz signature inaczej select
    jeśli signature == "-" albo signature == "-()" albo signature == "-()-":
        # [index] or [last()] or [last()-index]
        jeśli signature == "-":
            # [index]
            index = liczba_całkowita(predicate[0]) - 1
            jeśli index < 0:
                podnieś BłądSkładni("oczekiwano pozycji XPath >= 1")
        inaczej:
            jeśli predicate[0] != "last":
                podnieś BłądSkładni("nieobsługiwana funkcja")
            jeśli signature == "-()-":
                spróbuj:
                    index = liczba_całkowita(predicate[2]) - 1
                wyjąwszy BłądWartości:
                    podnieś BłądSkładni("nieobsługiwane wyrażenie")
                jeśli index > -2:
                    podnieś BłądSkładni("przesunięcie XPath od last() musi być ujemne")
            inaczej:
                index = -1
        definiuj select(context, result):
            parent_map = get_parent_map(context)
            cache = {}
            dla elem wewnątrz result:
                spróbuj:
                    parent = parent_map[elem]
                wyjąwszy BłądKlucza:
                    kontynuuj
                key = (parent, elem.tag)
                jeśli key nie wewnątrz cache:
                    # FIXME: what if the selector is "*" ?
                    elems = parent.findall(elem.tag)
                    spróbuj:
                        cache[key] = elems[index]
                    wyjąwszy BłądIndeksu:
                        cache[key] = Nic
                jeśli cache[key] jest elem:
                    wydaj elem
        zwróć select
    podnieś BłądSkładni("nieprawidłowy predykat")

ops = {
    "": prepare_child,
    "*": prepare_star,
    ".": prepare_self,
    "..": prepare_parent,
    "//": prepare_descendant,
    "[": prepare_predicate,
    }

_cache = {}

klasa _SelectorContext:
    parent_map = Nic
    definiuj __init__(self, root):
        self.root = root

# --------------------------------------------------------------------

##
# Generate all matching objects.

definiuj iterfind(elem, path, namespaces=Nic):
    # compile selector pattern
    jeśli path[-1:] == "/":
        path = path + "*" # implicit all (FIXME: keep this?)

    cache_key = (path,)
    jeśli namespaces:
        cache_key += krotka(posortuj(namespaces.items()))

    spróbuj:
        selector = _cache[cache_key]
    wyjąwszy BłądKlucza:
        jeśli długość(_cache) > 100:
            _cache.clear()
        jeśli path[:1] == "/":
            podnieś BłądSkładni("nie można użyć ścieżki bezwzględnej na elemencie")
        next = iterator(xpath_tokenizer(path, namespaces)).__next__
        spróbuj:
            token = next()
        wyjąwszy ZatrzymanieIteracji:
            zwróć
        selector = []
        dopóki 1:
            spróbuj:
                selector.append(ops[token[0]](next, token))
            wyjąwszy ZatrzymanieIteracji:
                podnieś BłądSkładni("nieprawidłowa ścieżka") od Nic
            spróbuj:
                token = next()
                jeśli token[0] == "/":
                    token = next()
            wyjąwszy ZatrzymanieIteracji:
                przerwij
        _cache[cache_key] = selector
    # execute selector pattern
    result = [elem]
    context = _SelectorContext(elem)
    dla select wewnątrz selector:
        result = select(context, result)
    zwróć result

##
# Find first matching object.

definiuj find(elem, path, namespaces=Nic):
    zwróć następny(iterfind(elem, path, namespaces), Nic)

##
# Find all matching objects.

definiuj findall(elem, path, namespaces=Nic):
    zwróć lista(iterfind(elem, path, namespaces))

##
# Find text for first matching object.

definiuj findtext(elem, path, default=Nic, namespaces=Nic):
    spróbuj:
        elem = następny(iterfind(elem, path, namespaces))
        jeśli elem.text jest Nic:
            zwróć ""
        zwróć elem.text
    wyjąwszy ZatrzymanieIteracji:
        zwróć default
