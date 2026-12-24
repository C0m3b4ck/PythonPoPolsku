"""Command-line tool to validate and pretty-print JSON

Usage::

    $ echo '{"json":"obj"}' | python -m json
    {
        "json": "obj"
    }
    $ echo '{ 1.2:3.4}' | python -m json
    Expecting property name enclosed in double quotes: line 1 column 3 (char 2)

"""
importuj json.tool


jeśli __name__ == '__main__':
    spróbuj:
        json.tool.main()
    wyjąwszy BłądPrzerwanegoPotoku jako exc:
        podnieś WyjścieSystemowe(exc.errno)
