r"""plistlib.py -- a tool to generate and parse MacOSX .plist files.

The property list (.plist) file format is a simple XML pickle supporting
basic object types, like dictionaries, lists, numbers and strings.
Usually the top level object is a dictionary or a frozen dictionary.

To write out a plist file, use the dump(value, file)
function. 'value' is the top level object, 'file' is
a (writable) file object.

To parse a plist from a file, use the load(file) function,
with a (readable) file object as the only argument. It
returns the top level object (again, usually a dictionary).

To work with plist data in bytes objects, you can use loads()
and dumps().

Values can be strings, integers, floats, booleans, tuples, lists,
dictionaries (but only with string keys), Data, bytes, bytearray, or
datetime.datetime objects.

Generate Plist example:

    import datetime as dt
    import plistlib

    pl = dict(
        aString = "Doodah",
        aList = ["A", "B", 12, 32.1, [1, 2, 3]],
        aFloat = 0.1,
        anInt = 728,
        aDict = dict(
            anotherString = "<hello & hi there!>",
            aThirdString = "M\xe4ssig, Ma\xdf",
            aTrueValue = True,
            aFalseValue = False,
        ),
        someData = b"<binary gunk>",
        someMoreData = b"<lots of binary gunk>" * 10,
        aDate = dt.datetime.now()
    )
    print(plistlib.dumps(pl).decode())

Parse Plist example:

    import plistlib

    plist = b'''<plist version="1.0">
    <dict>
        <key>foo</key>
        <string>bar</string>
    </dict>
    </plist>'''
    pl = plistlib.loads(plist)
    print(pl["foo"])
"""
__all__ = [
    "InvalidFileException", "FMT_XML", "FMT_BINARY", "load", "dump", "loads", "dumps", "UID"
]

importuj binascii
importuj codecs
importuj datetime
importuj enum
od io importuj BytesIO
importuj itertools
importuj os
importuj re
importuj struct
od xml.parsers.expat importuj ParserCreate


PlistFormat = enum.Enum('PlistFormat', 'FMT_XML FMT_BINARY', module=__name__)
zmienne_globalne().update(PlistFormat.__members__)

# Data larger than this will be read in chunks, to prevent extreme
# overallocation.
_MIN_READ_BUF_SIZE = 1 << 20

klasa UID:
    definiuj __init__(self, data):
        jeśli nie jest_instancją(data, liczba_całkowita):
            podnieś BłądTypu("data musi być typu int")
        jeśli data >= 1 << 64:
            podnieś BłądWartości("UIDs nie mogą być >= 2**64")
        jeśli data < 0:
            podnieś BłądWartości("UIDs muszą być dodatnie")
        self.data = data

    definiuj __index__(self):
        zwróć self.data

    definiuj __repr__(self):
        zwróć "%s(%s)" % (self.__class__.__name__, reprezentacja(self.data))

    definiuj __reduce__(self):
        zwróć self.__class__, (self.data,)

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, UID):
            zwróć Niezaimplementowane
        zwróć self.data == other.data

    definiuj __hash__(self):
        zwróć skrót(self.data)

#
# XML support
#


# XML 'header'
PLISTHEADER = b"""\
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
"""


# Regex to find any control chars, except for \t \n and \r
_controlCharPat = re.compile(
    r"[\x00\x01\x02\x03\x04\x05\x06\x07\x08\x0b\x0c\x0e\x0f"
    r"\x10\x11\x12\x13\x14\x15\x16\x17\x18\x19\x1a\x1b\x1c\x1d\x1e\x1f]")

definiuj _encode_base64(s, maxlinelength=76):
    zwróć binascii.b2a_base64(s, wrapcol=maxlinelength, newline=Fałsz)

definiuj _decode_base64(s):
    jeśli jest_instancją(s, tekst):
        zwróć binascii.a2b_base64(s.encode("utf-8"))

    inaczej:
        zwróć binascii.a2b_base64(s)

# Contents should conform to a subset of ISO 8601
# (in particular, YYYY '-' MM '-' DD 'T' HH ':' MM ':' SS 'Z'.  Smaller units
# may be omitted with #  a loss of precision)
_dateParser = re.compile(r"(?P<year>\d\d\d\d)(?:-(?P<month>\d\d)(?:-(?P<day>\d\d)(?:T(?P<hour>\d\d)(?::(?P<minute>\d\d)(?::(?P<second>\d\d))?)?)?)?)?Z", re.ASCII)


definiuj _date_from_string(s, aware_datetime):
    order = ('year', 'month', 'day', 'hour', 'minute', 'second')
    gd = _dateParser.match(s).groupdict()
    lst = []
    dla key wewnątrz order:
        val = gd[key]
        jeśli val jest Nic:
            przerwij
        lst.append(liczba_całkowita(val))
    jeśli aware_datetime:
        zwróć datetime.datetime(*lst, tzinfo=datetime.UTC)
    zwróć datetime.datetime(*lst)


definiuj _date_to_string(d, aware_datetime):
    jeśli aware_datetime:
        d = d.astimezone(datetime.UTC)
    zwróć '%04d-%02d-%02dT%02d:%02d:%02dZ' % (
        d.year, d.month, d.day,
        d.hour, d.minute, d.second
    )

definiuj _dict_items(d, sort_keys, skipkeys):
    """Return the (key, value) pairs of a dict, sorted if needed.

    Sorting fails for keys of different types, so non-string keys are
    removed or reported before sorting.
    """
    items = d.items()
    jeśli sort_keys:
        jeśli skipkeys:
            items = [item dla item wewnątrz items jeśli jest_instancją(item[0], tekst)]
            items.sort()
        inaczej:
            dla key wewnątrz d:
                jeśli nie jest_instancją(key, tekst):
                    podnieś BłądTypu("klucze muszą być tekstami")
            items = posortuj(items)
    zwróć items


definiuj _escape(text):
    m = _controlCharPat.search(text)
    jeśli m jest nie Nic:
        podnieś BłądWartości("teksty nie mogą zawierać znaków sterujących; użyj zamiast tego bytes")
    text = text.replace("\r\n", "\n")       # convert DOS line endings
    text = text.replace("\r", "\n")         # convert Mac line endings
    text = text.replace("&", "&amp;")       # escape '&'
    text = text.replace("<", "&lt;")        # escape '<'
    text = text.replace(">", "&gt;")        # escape '>'
    zwróć text

klasa _PlistParser:
    definiuj __init__(self, dict_type, aware_datetime=Fałsz):
        self.stack = []
        self.current_key = Nic
        self.root = Nic
        self._dict_type = dict_type
        self._aware_datetime = aware_datetime

    definiuj parse(self, fileobj):
        self.parser = ParserCreate()
        self.parser.StartElementHandler = self.handle_begin_element
        self.parser.EndElementHandler = self.handle_end_element
        self.parser.CharacterDataHandler = self.handle_data
        self.parser.EntityDeclHandler = self.handle_entity_decl
        self.parser.ParseFile(fileobj)
        zwróć self.root

    definiuj handle_entity_decl(self, entity_name, is_parameter_entity, value, base, system_id, public_id, notation_name):
        # Reject plist files with entity declarations to avoid XML vulnerabilities in expat.
        # Regular plist files don't contain those declarations, and Apple's plutil tool does not
        # accept them either.
        podnieś InvalidFileException("Deklaracje encji XML nie są obsługiwane w plikach plist")

    definiuj handle_begin_element(self, element, attrs):
        self.data = []
        handler = pobierz_atrybut(self, "begin_" + element, Nic)
        jeśli handler jest nie Nic:
            handler(attrs)

    definiuj handle_end_element(self, element):
        handler = pobierz_atrybut(self, "end_" + element, Nic)
        jeśli handler jest nie Nic:
            handler()

    definiuj handle_data(self, data):
        self.data.append(data)

    definiuj add_object(self, value):
        jeśli self.current_key jest nie Nic:
            jeśli nie jest_instancją(self.stack[-1], słownik):
                podnieś BłądWartości("nieoczekiwany element w wierszu %d" %
                                 self.parser.CurrentLineNumber)
            self.stack[-1][self.current_key] = value
            self.current_key = Nic
        albo_jeśli nie self.stack:
            # this is the root object
            self.root = value
        inaczej:
            jeśli nie jest_instancją(self.stack[-1], lista):
                podnieś BłądWartości("nieoczekiwany element w wierszu %d" %
                                 self.parser.CurrentLineNumber)
            self.stack[-1].append(value)

    definiuj get_data(self):
        data = ''.join(self.data)
        self.data = []
        zwróć data

    # element handlers

    definiuj begin_dict(self, attrs):
        d = self._dict_type()
        self.add_object(d)
        self.stack.append(d)

    definiuj end_dict(self):
        jeśli self.current_key:
            podnieś BłądWartości("brak wartości dla klucza '%s' w wierszu %d" %
                             (self.current_key,self.parser.CurrentLineNumber))
        self.stack.pop()

    definiuj end_key(self):
        jeśli self.current_key albo nie jest_instancją(self.stack[-1], słownik):
            podnieś BłądWartości("nieoczekiwany klucz w wierszu %d" %
                             self.parser.CurrentLineNumber)
        self.current_key = self.get_data()

    definiuj begin_array(self, attrs):
        a = []
        self.add_object(a)
        self.stack.append(a)

    definiuj end_array(self):
        self.stack.pop()

    definiuj end_true(self):
        self.add_object(Prawda)

    definiuj end_false(self):
        self.add_object(Fałsz)

    definiuj end_integer(self):
        raw = self.get_data()
        jeśli raw.startswith('0x') albo raw.startswith('0X'):
            self.add_object(liczba_całkowita(raw, 16))
        inaczej:
            self.add_object(liczba_całkowita(raw))

    definiuj end_real(self):
        self.add_object(liczba_zmiennoprzecinkowa(self.get_data()))

    definiuj end_string(self):
        self.add_object(self.get_data())

    definiuj end_data(self):
        self.add_object(_decode_base64(self.get_data()))

    definiuj end_date(self):
        self.add_object(_date_from_string(self.get_data(),
                                          aware_datetime=self._aware_datetime))


klasa _DumbXMLWriter:
    definiuj __init__(self, file, indent_level=0, indent="\t"):
        self.file = file
        self.stack = []
        self._indent_level = indent_level
        self.indent = indent

    definiuj begin_element(self, element):
        self.stack.append(element)
        self.writeln("<%s>" % element)
        self._indent_level += 1

    definiuj end_element(self, element):
        zapewnij self._indent_level > 0
        zapewnij self.stack.pop() == element
        self._indent_level -= 1
        self.writeln("</%s>" % element)

    definiuj simple_element(self, element, value=Nic):
        jeśli value jest nie Nic:
            value = _escape(value)
            self.writeln("<%s>%s</%s>" % (element, value, element))

        inaczej:
            self.writeln("<%s/>" % element)

    definiuj writeln(self, line):
        jeśli line:
            # plist has fixed encoding of utf-8

            # XXX: is this test needed?
            jeśli jest_instancją(line, tekst):
                line = line.encode('utf-8')
            self.file.write(self._indent_level * self.indent)
            self.file.write(line)
        self.file.write(b'\n')


klasa _PlistWriter(_DumbXMLWriter):
    definiuj __init__(
            self, file, indent_level=0, indent=b"\t", writeHeader=1,
            sort_keys=Prawda, skipkeys=Fałsz, aware_datetime=Fałsz):

        jeśli writeHeader:
            file.write(PLISTHEADER)
        _DumbXMLWriter.__init__(self, file, indent_level, indent)
        self._sort_keys = sort_keys
        self._skipkeys = skipkeys
        self._aware_datetime = aware_datetime

    definiuj write(self, value):
        self.writeln("<plist version=\"1.0\">")
        self.write_value(value)
        self.writeln("</plist>")

    definiuj write_value(self, value):
        jeśli jest_instancją(value, tekst):
            self.simple_element("string", value)

        albo_jeśli value jest Prawda:
            self.simple_element("true")

        albo_jeśli value jest Fałsz:
            self.simple_element("false")

        albo_jeśli jest_instancją(value, liczba_całkowita):
            jeśli -1 << 63 <= value < 1 << 64:
                self.simple_element("integer", "%d" % value)
            inaczej:
                podnieś BłądPrzepełnienia(value)

        albo_jeśli jest_instancją(value, liczba_zmiennoprzecinkowa):
            self.simple_element("real", reprezentacja(value))

        albo_jeśli jest_instancją(value, (słownik, słownik_stały)):
            self.write_dict(value)

        albo_jeśli jest_instancją(value, (bajty, tablica_bajtów)):
            self.write_bytes(value)

        albo_jeśli jest_instancją(value, datetime.datetime):
            self.simple_element("date",
                                _date_to_string(value, self._aware_datetime))

        albo_jeśli jest_instancją(value, (krotka, lista)):
            self.write_array(value)

        inaczej:
            podnieś BłądTypu("nieobsługiwany typ: %s" % rodzaj(value))

    definiuj write_bytes(self, data):
        self.begin_element("data")
        self._indent_level -= 1
        wrapcol = 76 - długość((self.indent * self._indent_level).expandtabs())
        wrapcol = maksimum(16, wrapcol)
        encoded = binascii.b2a_base64(data, wrapcol=wrapcol, newline=Fałsz)
        dla line wewnątrz encoded.split(b"\n"):
            jeśli line:
                self.writeln(line)
        self._indent_level += 1
        self.end_element("data")

    definiuj write_dict(self, d):
        jeśli d:
            self.begin_element("dict")
            items = _dict_items(d, self._sort_keys, self._skipkeys)
            dla key, value wewnątrz items:
                jeśli nie jest_instancją(key, tekst):
                    jeśli self._skipkeys:
                        kontynuuj
                    podnieś BłądTypu("klucze muszą być tekstami")
                self.simple_element("key", key)
                self.write_value(value)
            self.end_element("dict")

        inaczej:
            self.simple_element("dict")

    definiuj write_array(self, array):
        jeśli array:
            self.begin_element("array")
            dla value wewnątrz array:
                self.write_value(value)
            self.end_element("array")

        inaczej:
            self.simple_element("array")


definiuj _is_fmt_xml(header):
    prefixes = (b'<?xml', b'<plist')

    dla pfx wewnątrz prefixes:
        jeśli header.startswith(pfx):
            zwróć Prawda

    # Also check for alternative XML encodings, this is slightly
    # overkill because the Apple tools (and plistlib) will not
    # generate files with these encodings.
    dla bom, encoding wewnątrz (
                (codecs.BOM_UTF8, "utf-8"),
                (codecs.BOM_UTF16_BE, "utf-16-be"),
                (codecs.BOM_UTF16_LE, "utf-16-le"),
                # expat does not support utf-32
                #(codecs.BOM_UTF32_BE, "utf-32-be"),
                #(codecs.BOM_UTF32_LE, "utf-32-le"),
            ):
        jeśli nie header.startswith(bom):
            kontynuuj

        dla start wewnątrz prefixes:
            prefix = bom + start.decode('ascii').encode(encoding)
            jeśli header[:długość(prefix)] == prefix:
                zwróć Prawda

    zwróć Fałsz

#
# Binary Plist
#


klasa InvalidFileException (BłądWartości):
    definiuj __init__(self, message="Invalid file"):
        BłądWartości.__init__(self, message)

_BINARY_FORMAT = słownik_stały({1: 'B', 2: 'H', 4: 'L', 8: 'Q'})

_undefined = obiekt()

klasa _BinaryPlistParser:
    """
    Read or write a binary plist file, following the description of the binary
    format.  Raise InvalidFileException in case of error, otherwise return the
    root object.

    see also: http://opensource.apple.com/source/CF/CF-744.18/CFBinaryPList.c
    """
    definiuj __init__(self, dict_type, aware_datetime=Fałsz):
        self._dict_type = dict_type
        self._aware_datime = aware_datetime

    definiuj parse(self, fp):
        spróbuj:
            # The basic file format:
            # HEADER
            # object...
            # refid->offset...
            # TRAILER
            self._fp = fp
            self._fp.seek(-32, os.SEEK_END)
            trailer = self._fp.read(32)
            jeśli długość(trailer) != 32:
                podnieś InvalidFileException()
            (
                offset_size, self._ref_size, num_objects, top_object,
                offset_table_offset
            ) = struct.unpack('>6xBBQQQ', trailer)
            self._fp.seek(offset_table_offset)
            self._object_offsets = self._read_ints(num_objects, offset_size)
            self._objects = [_undefined] * num_objects
            zwróć self._read_object(top_object)

        wyjąwszy (BłądSystemuOperacyjnego, BłądIndeksu, struct.error, BłądPrzepełnienia,
                BłądWartości):
            podnieś InvalidFileException()

    definiuj _get_size(self, tokenL):
        """ return the size of the next object."""
        jeśli tokenL == 0xF:
            m = self._fp.read(1)[0] & 0x3
            s = 1 << m
            f = '>' + _BINARY_FORMAT[s]
            zwróć struct.unpack(f, self._fp.read(s))[0]

        zwróć tokenL

    definiuj _read(self, size):
        cursize = minimum(size, _MIN_READ_BUF_SIZE)
        data = self._fp.read(cursize)
        dopóki Prawda:
            jeśli długość(data) != cursize:
                podnieś InvalidFileException
            jeśli cursize == size:
                zwróć data
            delta = minimum(cursize, size - cursize)
            data += self._fp.read(delta)
            cursize += delta

    definiuj _read_ints(self, n, size):
        data = self._read(size * n)
        jeśli size wewnątrz _BINARY_FORMAT:
            zwróć struct.unpack(f'>{n}{_BINARY_FORMAT[size]}', data)
        inaczej:
            jeśli nie size:
                podnieś InvalidFileException()
            zwróć krotka(liczba_całkowita.from_bytes(data[i: i + size], 'big')
                         dla i wewnątrz zakres(0, size * n, size))

    definiuj _read_refs(self, n):
        zwróć self._read_ints(n, self._ref_size)

    definiuj _read_object(self, ref):
        """
        read the object by reference.

        May recursively read sub-objects (content of an array/dict/set)
        """
        result = self._objects[ref]
        jeśli result jest nie _undefined:
            zwróć result

        offset = self._object_offsets[ref]
        self._fp.seek(offset)
        token = self._fp.read(1)[0]
        tokenH, tokenL = token & 0xF0, token & 0x0F

        jeśli token == 0x00:
            result = Nic

        albo_jeśli token == 0x08:
            result = Fałsz

        albo_jeśli token == 0x09:
            result = Prawda

        # The referenced source code also mentions URL (0x0c, 0x0d) and
        # UUID (0x0e), but neither can be generated using the Cocoa libraries.

        albo_jeśli token == 0x0f:
            result = b''

        albo_jeśli tokenH == 0x10:  # int
            result = liczba_całkowita.from_bytes(self._fp.read(1 << tokenL),
                                    'big', signed=tokenL >= 3)

        albo_jeśli token == 0x22: # real
            result = struct.unpack('>f', self._fp.read(4))[0]

        albo_jeśli token == 0x23: # real
            result = struct.unpack('>d', self._fp.read(8))[0]

        albo_jeśli token == 0x33:  # date
            f = struct.unpack('>d', self._fp.read(8))[0]
            # timestamp 0 of binary plists corresponds to 1/1/2001
            # (year of Mac OS X 10.0), instead of 1/1/1970.
            jeśli self._aware_datime:
                epoch = datetime.datetime(2001, 1, 1, tzinfo=datetime.UTC)
            inaczej:
                epoch = datetime.datetime(2001, 1, 1)
            result = epoch + datetime.timedelta(seconds=f)

        albo_jeśli tokenH == 0x40:  # data
            s = self._get_size(tokenL)
            result = self._read(s)

        albo_jeśli tokenH == 0x50:  # ascii string
            s = self._get_size(tokenL)
            data = self._read(s)
            result = data.decode('ascii')

        albo_jeśli tokenH == 0x60:  # unicode string
            s = self._get_size(tokenL) * 2
            data = self._read(s)
            result = data.decode('utf-16be')

        albo_jeśli tokenH == 0x80:  # UID
            # used by Key-Archiver plist files
            result = UID(liczba_całkowita.from_bytes(self._fp.read(1 + tokenL), 'big'))

        albo_jeśli tokenH == 0xA0:  # array
            s = self._get_size(tokenL)
            obj_refs = self._read_refs(s)
            result = []
            self._objects[ref] = result
            dla x wewnątrz obj_refs:
                result.append(self._read_object(x))

        # tokenH == 0xB0 is documented as 'ordset', but is not actually
        # implemented in the Apple reference code.

        # tokenH == 0xC0 is documented as 'set', but sets cannot be used in
        # plists.

        albo_jeśli tokenH == 0xD0:  # dict
            s = self._get_size(tokenL)
            key_refs = self._read_refs(s)
            obj_refs = self._read_refs(s)
            result = self._dict_type()
            self._objects[ref] = result
            spróbuj:
                dla k, o wewnątrz spakuj(key_refs, obj_refs):
                    result[self._read_object(k)] = self._read_object(o)
            wyjąwszy BłądTypu:
                podnieś InvalidFileException()
        inaczej:
            podnieś InvalidFileException()

        self._objects[ref] = result
        zwróć result

definiuj _count_to_size(count):
    jeśli count < 1 << 8:
        zwróć 1

    albo_jeśli count < 1 << 16:
        zwróć 2

    albo_jeśli count < 1 << 32:
        zwróć 4

    inaczej:
        zwróć 8

_scalars = (tekst, liczba_całkowita, liczba_zmiennoprzecinkowa, datetime.datetime, bajty)

klasa _BinaryPlistWriter (obiekt):
    definiuj __init__(self, fp, sort_keys, skipkeys, aware_datetime=Fałsz):
        self._fp = fp
        self._sort_keys = sort_keys
        self._skipkeys = skipkeys
        self._aware_datetime = aware_datetime

    definiuj write(self, value):

        # Flattened object list:
        self._objlist = []

        # Mappings from object->objectid
        # First dict has (type(object), object) as the key,
        # second dict is used when object is not hashable and
        # has id(object) as the key.
        self._objtable = {}
        self._objidtable = {}

        # Create list of all objects in the plist
        self._flatten(value)

        # Size of object references in serialized containers
        # depends on the number of objects in the plist.
        num_objects = długość(self._objlist)
        self._object_offsets = [0]*num_objects
        self._ref_size = _count_to_size(num_objects)

        self._ref_format = _BINARY_FORMAT[self._ref_size]

        # Write file header
        self._fp.write(b'bplist00')

        # Write object list
        dla obj wewnątrz self._objlist:
            self._write_object(obj)

        # Write refnum->object offset table
        top_object = self._getrefnum(value)
        offset_table_offset = self._fp.tell()
        offset_size = _count_to_size(offset_table_offset)
        offset_format = f'>{num_objects}{_BINARY_FORMAT[offset_size]}'
        self._fp.write(struct.pack(offset_format, *self._object_offsets))

        # Write trailer
        sort_version = 0
        trailer = (
            sort_version, offset_size, self._ref_size, num_objects,
            top_object, offset_table_offset
        )
        self._fp.write(struct.pack('>5xBBBQQQ', *trailer))

    definiuj _flatten(self, value):
        # First check if the object is in the object table, not used for
        # containers to ensure that two subcontainers with the same contents
        # will be serialized as distinct values.
        jeśli jest_instancją(value, _scalars):
            jeśli (rodzaj(value), value) wewnątrz self._objtable:
                zwróć

        albo_jeśli identyfikator(value) wewnątrz self._objidtable:
            zwróć

        # Add to objectreference map
        refnum = długość(self._objlist)
        self._objlist.append(value)
        jeśli jest_instancją(value, _scalars):
            self._objtable[(rodzaj(value), value)] = refnum
        inaczej:
            self._objidtable[identyfikator(value)] = refnum

        # And finally recurse into containers
        jeśli jest_instancją(value, (słownik, słownik_stały)):
            keys = []
            values = []
            items = _dict_items(value, self._sort_keys, self._skipkeys)
            dla k, v wewnątrz items:
                jeśli nie jest_instancją(k, tekst):
                    jeśli self._skipkeys:
                        kontynuuj
                    podnieś BłądTypu("klucze muszą być tekstami")
                keys.append(k)
                values.append(v)

            dla o wewnątrz itertools.chain(keys, values):
                self._flatten(o)

        albo_jeśli jest_instancją(value, (lista, krotka)):
            dla o wewnątrz value:
                self._flatten(o)

    definiuj _getrefnum(self, value):
        jeśli jest_instancją(value, _scalars):
            zwróć self._objtable[(rodzaj(value), value)]
        inaczej:
            zwróć self._objidtable[identyfikator(value)]

    definiuj _write_size(self, token, size):
        jeśli size < 15:
            self._fp.write(struct.pack('>B', token | size))

        albo_jeśli size < 1 << 8:
            self._fp.write(struct.pack('>BBB', token | 0xF, 0x10, size))

        albo_jeśli size < 1 << 16:
            self._fp.write(struct.pack('>BBH', token | 0xF, 0x11, size))

        albo_jeśli size < 1 << 32:
            self._fp.write(struct.pack('>BBL', token | 0xF, 0x12, size))

        inaczej:
            self._fp.write(struct.pack('>BBQ', token | 0xF, 0x13, size))

    definiuj _write_object(self, value):
        ref = self._getrefnum(value)
        self._object_offsets[ref] = self._fp.tell()
        jeśli value jest Nic:
            self._fp.write(b'\x00')

        albo_jeśli value jest Fałsz:
            self._fp.write(b'\x08')

        albo_jeśli value jest Prawda:
            self._fp.write(b'\x09')

        albo_jeśli jest_instancją(value, liczba_całkowita):
            jeśli value < 0:
                spróbuj:
                    self._fp.write(struct.pack('>Bq', 0x13, value))
                wyjąwszy struct.error:
                    podnieś BłądPrzepełnienia(value) od Nic
            albo_jeśli value < 1 << 8:
                self._fp.write(struct.pack('>BB', 0x10, value))
            albo_jeśli value < 1 << 16:
                self._fp.write(struct.pack('>BH', 0x11, value))
            albo_jeśli value < 1 << 32:
                self._fp.write(struct.pack('>BL', 0x12, value))
            albo_jeśli value < 1 << 63:
                self._fp.write(struct.pack('>BQ', 0x13, value))
            albo_jeśli value < 1 << 64:
                self._fp.write(b'\x14' + value.to_bytes(16, 'big', signed=Prawda))
            inaczej:
                podnieś BłądPrzepełnienia(value)

        albo_jeśli jest_instancją(value, liczba_zmiennoprzecinkowa):
            self._fp.write(struct.pack('>Bd', 0x23, value))

        albo_jeśli jest_instancją(value, datetime.datetime):
            jeśli self._aware_datetime:
                dt = value.astimezone(datetime.UTC)
                offset = dt - datetime.datetime(2001, 1, 1, tzinfo=datetime.UTC)
                f = offset.total_seconds()
            inaczej:
                f = (value - datetime.datetime(2001, 1, 1)).total_seconds()
            self._fp.write(struct.pack('>Bd', 0x33, f))

        albo_jeśli jest_instancją(value, (bajty, tablica_bajtów)):
            self._write_size(0x40, długość(value))
            self._fp.write(value)

        albo_jeśli jest_instancją(value, tekst):
            spróbuj:
                t = value.encode('ascii')
                self._write_size(0x50, długość(value))
            wyjąwszy BłądKodowaniaUnicode:
                t = value.encode('utf-16be')
                self._write_size(0x60, długość(t) // 2)

            self._fp.write(t)

        albo_jeśli jest_instancją(value, UID):
            jeśli value.data < 0:
                podnieś BłądWartości("UIDs muszą być dodatnie")
            albo_jeśli value.data < 1 << 8:
                self._fp.write(struct.pack('>BB', 0x80, value))
            albo_jeśli value.data < 1 << 16:
                self._fp.write(struct.pack('>BH', 0x81, value))
            albo_jeśli value.data < 1 << 32:
                self._fp.write(struct.pack('>BL', 0x83, value))
            albo_jeśli value.data < 1 << 64:
                self._fp.write(struct.pack('>BQ', 0x87, value))
            inaczej:
                podnieś BłądPrzepełnienia(value)

        albo_jeśli jest_instancją(value, (lista, krotka)):
            refs = [self._getrefnum(o) dla o wewnątrz value]
            s = długość(refs)
            self._write_size(0xA0, s)
            self._fp.write(struct.pack(f'>{s}{self._ref_format}', *refs))

        albo_jeśli jest_instancją(value, (słownik, słownik_stały)):
            keyRefs, valRefs = [], []

            rootItems = _dict_items(value, self._sort_keys, self._skipkeys)
            dla k, v wewnątrz rootItems:
                jeśli nie jest_instancją(k, tekst):
                    jeśli self._skipkeys:
                        kontynuuj
                    podnieś BłądTypu("klucze muszą być tekstami")
                keyRefs.append(self._getrefnum(k))
                valRefs.append(self._getrefnum(v))

            s = długość(keyRefs)
            self._write_size(0xD0, s)
            self._fp.write(struct.pack(f'>{s}{self._ref_format}', *keyRefs))
            self._fp.write(struct.pack(f'>{s}{self._ref_format}', *valRefs))

        inaczej:
            podnieś BłądTypu(value)


definiuj _is_fmt_binary(header):
    zwróć header[:8] == b'bplist00'


#
# Generic bits
#

_FORMATS=słownik_stały({
    FMT_XML: słownik_stały(
        detect=_is_fmt_xml,
        parser=_PlistParser,
        writer=_PlistWriter,
    ),
    FMT_BINARY: słownik_stały(
        detect=_is_fmt_binary,
        parser=_BinaryPlistParser,
        writer=_BinaryPlistWriter,
    )
})


definiuj load(fp, *, fmt=Nic, dict_type=słownik, aware_datetime=Fałsz):
    """Read a .plist file. 'fp' should be a readable and binary file object.
    Return the unpacked root object (which usually is a dictionary).
    """
    jeśli fmt jest Nic:
        header = fp.read(32)
        fp.seek(0)
        dla info wewnątrz _FORMATS.values():
            jeśli info['detect'](header):
                P = info['parser']
                przerwij

        inaczej:
            podnieś InvalidFileException()

    inaczej:
        P = _FORMATS[fmt]['parser']

    p = P(dict_type=dict_type, aware_datetime=aware_datetime)
    zwróć p.parse(fp)


definiuj loads(value, *, fmt=Nic, dict_type=słownik, aware_datetime=Fałsz):
    """Read a .plist file from a bytes object.
    Return the unpacked root object (which usually is a dictionary).
    """
    jeśli jest_instancją(value, tekst):
        jeśli fmt == FMT_BINARY:
            podnieś BłądTypu("value musi być obiektem przypominającym bajty, gdy fmt to FMT_BINARY")
        value = value.encode()
    fp = BytesIO(value)
    zwróć load(fp, fmt=fmt, dict_type=dict_type, aware_datetime=aware_datetime)


definiuj dump(value, fp, *, fmt=FMT_XML, sort_keys=Prawda, skipkeys=Fałsz,
         aware_datetime=Fałsz):
    """Write 'value' to a .plist file. 'fp' should be a writable,
    binary file object.
    """
    jeśli fmt nie wewnątrz _FORMATS:
        podnieś BłądWartości("nieobsługiwany format: %r"%(fmt,))

    writer = _FORMATS[fmt]["writer"](fp, sort_keys=sort_keys, skipkeys=skipkeys,
                                     aware_datetime=aware_datetime)
    writer.write(value)


definiuj dumps(value, *, fmt=FMT_XML, skipkeys=Fałsz, sort_keys=Prawda,
          aware_datetime=Fałsz):
    """Return a bytes object with the contents for a .plist file.
    """
    fp = BytesIO()
    dump(value, fp, fmt=fmt, skipkeys=skipkeys, sort_keys=sort_keys,
         aware_datetime=aware_datetime)
    zwróć fp.getvalue()
