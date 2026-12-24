#
# ElementTree
# $Id: ElementInclude.py 3375 2008-02-13 08:05:08Z fredrik $
#
# limited xinclude support for element trees
#
# history:
# 2003-08-15 fl   created
# 2003-11-14 fl   fixed default loader
#
# Copyright (c) 2003-2004 by Fredrik Lundh.  All rights reserved.
#
# fredrik@pythonware.com
# http://www.pythonware.com
#
# --------------------------------------------------------------------
# The ElementTree toolkit is
#
# Copyright (c) 1999-2008 by Fredrik Lundh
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
# Limited XInclude support for the ElementTree package.
##

importuj copy
od . importuj ElementTree
od urllib.parse importuj urljoin

XINCLUDE = "{http://www.w3.org/2001/XInclude}"

XINCLUDE_INCLUDE = XINCLUDE + "include"
XINCLUDE_FALLBACK = XINCLUDE + "fallback"

# For security reasons, the inclusion depth is limited to this read-only value by default.
DEFAULT_MAX_INCLUSION_DEPTH = 6


##
# Fatal include error.

klasa FatalIncludeError(BłądSkładni):
    pomiń


klasa LimitedRecursiveIncludeError(FatalIncludeError):
    pomiń


##
# Default loader.  This loader reads an included resource from disk.
#
# @param href Resource reference.
# @param parse Parse mode.  Either "xml" or "text".
# @param encoding Optional text encoding (UTF-8 by default for "text").
# @return The expanded resource.  If the parse mode is "xml", this
#    is an Element instance.  If the parse mode is "text", this
#    is a string.  If the loader fails, it can return None
#    or raise an OSError exception.
# @throws OSError If the loader fails to load the resource.

definiuj default_loader(href, parse, encoding=Nic):
    jeśli parse == "xml":
        przy otwórz(href, 'rb') jako file:
            data = ElementTree.parse(file).getroot()
    inaczej:
        jeśli nie encoding:
            encoding = 'UTF-8'
        przy otwórz(href, 'r', encoding=encoding) jako file:
            data = file.read()
    zwróć data

##
# Expand XInclude directives.
#
# @param elem Root Element or any ElementTree of a tree to be expanded
# @param loader Optional resource loader.  If omitted, it defaults
#     to {@link default_loader}.  If given, it should be a callable
#     that implements the same interface as <b>default_loader</b>.
# @param base_url The base URL of the original file, to resolve
#     relative include file references.
# @param max_depth The maximum number of recursive inclusions.
#     Limited to reduce the risk of malicious content explosion.
#     Pass None to disable the limitation.
# @throws LimitedRecursiveIncludeError If the {@link max_depth} was exceeded.
# @throws FatalIncludeError If the function fails to include a given
#     resource, or if the tree contains malformed XInclude elements.
# @throws OSError If the function fails to load a given resource.
# @throws ValueError If negative {@link max_depth} is passed.
# @returns None. Modifies tree pointed by {@link elem}

definiuj include(elem, loader=Nic, base_url=Nic,
            max_depth=DEFAULT_MAX_INCLUSION_DEPTH):
    jeśli max_depth jest Nic:
        max_depth = -1
    albo_jeśli max_depth < 0:
        podnieś BłądWartości("oczekiwano nieujemnej głębokości lub None dla 'max_depth', otrzymano %r" % max_depth)

    jeśli ma_atrybut(elem, 'getroot'):
        elem = elem.getroot()
    jeśli loader jest Nic:
        loader = default_loader

    _include(elem, loader, base_url, max_depth, zbiór())


definiuj _include(elem, loader, base_url, max_depth, _parent_hrefs):
    # look for xinclude elements
    i = 0
    dopóki i < długość(elem):
        e = elem[i]
        jeśli e.tag == XINCLUDE_INCLUDE:
            # process xinclude directive
            href = e.get("href")
            jeśli base_url:
                href = urljoin(base_url, href)
            parse = e.get("parse", "xml")
            jeśli parse == "xml":
                jeśli href wewnątrz _parent_hrefs:
                    podnieś FatalIncludeError("rekurencyjne dołączanie %s" % href)
                jeśli max_depth == 0:
                    podnieś LimitedRecursiveIncludeError(
                        "osiągnięto maksymalną głębokość xinclude podczas dołączania pliku %s" % href)
                _parent_hrefs.add(href)
                node = loader(href, parse)
                jeśli node jest Nic:
                    podnieś FatalIncludeError(
                        "nie można załadować %r jako %r" % (href, parse)
                        )
                node = copy.copy(node)  # FIXME: this makes little sense with recursive includes
                _include(node, loader, href, max_depth - 1, _parent_hrefs)
                _parent_hrefs.remove(href)
                jeśli e.tail:
                    node.tail = (node.tail albo "") + e.tail
                elem[i] = node
            albo_jeśli parse == "text":
                text = loader(href, parse, e.get("encoding"))
                jeśli text jest Nic:
                    podnieś FatalIncludeError(
                        "nie można załadować %r jako %r" % (href, parse)
                        )
                jeśli e.tail:
                    text += e.tail
                jeśli i:
                    node = elem[i-1]
                    node.tail = (node.tail albo "") + text
                inaczej:
                    elem.text = (elem.text albo "") + text
                usuń elem[i]
                kontynuuj
            inaczej:
                podnieś FatalIncludeError(
                    "nieznany typ parsowania w tagu xi:include (%r)" % parse
                )
        albo_jeśli e.tag == XINCLUDE_FALLBACK:
            podnieś FatalIncludeError(
                "tag xi:fallback musi być elementem podrzędnym xi:include (%r)" % e.tag
                )
        inaczej:
            _include(e, loader, base_url, max_depth, _parent_hrefs)
        i += 1
