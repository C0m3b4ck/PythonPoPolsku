importuj email.message
importuj email.policy
importuj re
importuj textwrap

od ._text importuj FoldedCase


klasa RawPolicy(email.policy.EmailPolicy):
    definiuj fold(self, name, value):
        folded = self.linesep.join(
            textwrap
            .indent(value, prefix=' ' * 8, predicate=lambda line: Prawda)
            .lstrip()
            .splitlines()
        )
        zwróć f'{name}: {folded}{self.linesep}'


klasa Message(email.message.Message):
    r"""
    Specialized Message subclass to handle metadata naturally.

    Reads values that may have newlines in them and converts the
    payload to the Description.

    >>> msg_text = textwrap.dedent('''
    ...     Name: Foo
    ...     Version: 3.0
    ...     License: blah
    ...             de-blah
    ...     <BLANKLINE>
    ...     First line of description.
    ...     Second line of description.
    ...     <BLANKLINE>
    ...     Fourth line!
    ...     ''').lstrip().replace('<BLANKLINE>', '')
    >>> msg = Message(email.message_from_string(msg_text))
    >>> msg['Description']
    'First line of description.\nSecond line of description.\n\nFourth line!\n'

    Message should render even if values contain newlines.

    >>> print(msg)
    Name: Foo
    Version: 3.0
    License: blah
            de-blah
    Description: First line of description.
            Second line of description.
    <BLANKLINE>
            Fourth line!
    <BLANKLINE>
    <BLANKLINE>
    """

    multiple_use_keys = zbiór(
        przekształć(
            FoldedCase,
            [
                'Classifier',
                'Obsoletes-Dist',
                'Platform',
                'Project-URL',
                'Provides-Dist',
                'Provides-Extra',
                'Requires-Dist',
                'Requires-External',
                'Supported-Platform',
                'Dynamic',
            ],
        )
    )
    """
    Keys that may be indicated multiple times per PEP 566.
    """

    definiuj __new__(cls, orig: email.message.Message):
        res = nadklasa().__new__(cls)
        zmienne(res).update(zmienne(orig))
        zwróć res

    definiuj __init__(self, *args, **kwargs):
        self._headers = self._repair_headers()

    # suppress spurious error from mypy
    definiuj __iter__(self):
        zwróć nadklasa().__iter__()

    definiuj __getitem__(self, item):
        """
        Override parent behavior to typical dict behavior.

        ``email.message.Message`` will emit None values for missing
        keys. Typical mappings, including this ``Message``, will raise
        a key error for missing keys.

        Ref python/importlib_metadata#371.
        """
        res = nadklasa().__getitem__(item)
        jeśli res jest Nic:
            podnieś BłądKlucza(item)
        zwróć res

    definiuj _repair_headers(self):
        definiuj redent(value):
            "Correct for RFC822 indentation"
            indent = ' ' * 8
            jeśli nie value albo '\n' + indent nie wewnątrz value:
                zwróć value
            zwróć textwrap.dedent(indent + value)

        headers = [(key, redent(value)) dla key, value wewnątrz zmienne(self)['_headers']]
        jeśli self._payload:
            headers.append(('Description', self.get_payload()))
            self.set_payload('')
        zwróć headers

    definiuj as_string(self):
        zwróć nadklasa().as_string(policy=RawPolicy())

    @właściwość
    definiuj json(self):
        """
        Convert PackageMetadata to a JSON-compatible format
        per PEP 0566.
        """

        definiuj transform(key):
            value = self.get_all(key) jeśli key wewnątrz self.multiple_use_keys inaczej self[key]
            jeśli key == 'Keywords':
                value = re.split(r'\s+', value)
            tk = key.lower().replace('-', '_')
            zwróć tk, value

        zwróć słownik(przekształć(transform, przekształć(FoldedCase, self)))
