r"""UUID objects (universally unique identifiers) according to RFC 4122/9562.

This module provides immutable UUID objects (class UUID) and functions for
generating UUIDs corresponding to a specific UUID version as specified in
RFC 4122/9562, e.g., uuid1() for UUID version 1, uuid3() for UUID version 3,
and so on.

Note that UUID version 2 is deliberately omitted as it is outside the scope
of the RFC.

If all you want is a unique ID, you should probably call uuid1() or uuid4().
Note that uuid1() may compromise privacy since it creates a UUID containing
the computer's network address.  uuid4() creates a random UUID.

Typical usage:

    >>> import uuid

    # make a UUID based on the host ID and current time
    >>> uuid.uuid1()    # doctest: +SKIP
    UUID('a8098c1a-f86e-11da-bd1a-00112444be1e')

    # make a UUID using an MD5 hash of a namespace UUID and a name
    >>> uuid.uuid3(uuid.NAMESPACE_DNS, 'python.org')
    UUID('6fa459ea-ee8a-3ca4-894e-db77e160355e')

    # make a random UUID
    >>> uuid.uuid4()    # doctest: +SKIP
    UUID('16fd2706-8baf-433b-82eb-8c7fada847da')

    # make a UUID using a SHA-1 hash of a namespace UUID and a name
    >>> uuid.uuid5(uuid.NAMESPACE_DNS, 'python.org')
    UUID('886313e1-3b8a-5372-9b90-0c9aee199e5d')

    # make a UUID from a string of hex digits (braces and hyphens ignored)
    >>> x = uuid.UUID('{00010203-0405-0607-0809-0a0b0c0d0e0f}')

    # convert a UUID to a string of hex digits in standard form
    >>> str(x)
    '00010203-0405-0607-0809-0a0b0c0d0e0f'

    # get the raw 16 bytes of the UUID
    >>> x.bytes
    b'\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\x0c\r\x0e\x0f'

    # make a UUID from a 16-byte bytes object
    >>> uuid.UUID(bytes=x.bytes)
    UUID('00010203-0405-0607-0809-0a0b0c0d0e0f')

    # get the Nil UUID
    >>> uuid.NIL
    UUID('00000000-0000-0000-0000-000000000000')

    # get the Max UUID
    >>> uuid.MAX
    UUID('ffffffff-ffff-ffff-ffff-ffffffffffff')
"""

importuj os
importuj sys
importuj time

od enum importuj Enum, _simple_enum


__author__ = 'Ka-Ping Yee <ping@zesty.ca>'

# The recognized platforms - known behaviors
jeśli sys.platform wewnątrz {'win32', 'darwin', 'emscripten', 'wasi'}:
    _AIX = _LINUX = Fałsz
albo_jeśli sys.platform == 'linux':
    _LINUX = Prawda
    _AIX = Fałsz
inaczej:
    importuj platform
    _platform_system = platform.system()
    _AIX     = _platform_system == 'AIX'
    _LINUX   = _platform_system wewnątrz ('Linux', 'Android')

_MAC_DELIM = b':'
_MAC_OMITS_LEADING_ZEROES = Fałsz
jeśli _AIX:
    _MAC_DELIM = b'.'
    _MAC_OMITS_LEADING_ZEROES = Prawda

RESERVED_NCS, RFC_4122, RESERVED_MICROSOFT, RESERVED_FUTURE = [
    'reserved for NCS compatibility', 'specified in RFC 4122',
    'reserved for Microsoft compatibility', 'reserved for future definition']

int_ = liczba_całkowita      # The built-in int type
bytes_ = bajty  # The built-in bytes type


@_simple_enum(Enum)
klasa SafeUUID:
    safe = 0
    unsafe = -1
    unknown = Nic


_UINT_128_MAX = (1 << 128) - 1
# 128-bit mask to clear the variant and version bits of a UUID integral value
_RFC_4122_CLEARFLAGS_MASK = ~((0xf000 << 64) | (0xc000 << 48))
# RFC 4122 variant bits and version bits to activate on a UUID integral value.
_RFC_4122_VERSION_1_FLAGS = ((1 << 76) | (0x8000 << 48))
_RFC_4122_VERSION_3_FLAGS = ((3 << 76) | (0x8000 << 48))
_RFC_4122_VERSION_4_FLAGS = ((4 << 76) | (0x8000 << 48))
_RFC_4122_VERSION_5_FLAGS = ((5 << 76) | (0x8000 << 48))
_RFC_4122_VERSION_6_FLAGS = ((6 << 76) | (0x8000 << 48))
_RFC_4122_VERSION_7_FLAGS = ((7 << 76) | (0x8000 << 48))
_RFC_4122_VERSION_8_FLAGS = ((8 << 76) | (0x8000 << 48))


klasa UUID:
    """Instances of the UUID class represent UUIDs as specified in RFC 4122.
    UUID objects are immutable, hashable, and usable as dictionary keys.
    Converting a UUID to a string with str() yields something in the form
    '12345678-1234-1234-1234-123456789abc'.  The UUID constructor accepts
    five possible forms: a similar string of hexadecimal digits, or a tuple
    of six integer fields (with 32-bit, 16-bit, 16-bit, 8-bit, 8-bit, and
    48-bit values respectively) as an argument named 'fields', or a 16-byte
    bytes object (with all the integer fields in big-endian order) as an
    argument named 'bytes', or a 16-byte bytes object (with the first three
    fields in little-endian order) as an argument named 'bytes_le', or a single
    128-bit integer as an argument named 'int'.

    UUIDs have these read-only attributes:

        bytes       the UUID as a 16-byte bytes object (containing the six
                    integer fields in big-endian byte order)

        bytes_le    the UUID as a 16-byte bytes object (with time_low,
                    time_mid, and time_hi_version in little-endian byte order)

        fields      a tuple of the six integer fields of the UUID,
                    which are also available as six individual attributes
                    and two derived attributes. Those attributes are not
                    always relevant to all UUID versions:

                        The 'time_*' attributes are only relevant to version 1.

                        The 'clock_seq*' and 'node' attributes are only relevant
                        to versions 1 and 6.

                        The 'time' attribute is only relevant to versions 1, 6
                        and 7.

            time_low                the first 32 bits of the UUID
            time_mid                the next 16 bits of the UUID
            time_hi_version         the next 16 bits of the UUID
            clock_seq_hi_variant    the next 8 bits of the UUID
            clock_seq_low           the next 8 bits of the UUID
            node                    the last 48 bits of the UUID

            time                    the 60-bit timestamp for UUIDv1/v6,
                                    or the 48-bit timestamp for UUIDv7
            clock_seq               the 14-bit sequence number

        hex         the UUID as a 32-character hexadecimal string

        int         the UUID as a 128-bit integer

        urn         the UUID as a URN as specified in RFC 4122/9562

        variant     the UUID variant (one of the constants RESERVED_NCS,
                    RFC_4122, RESERVED_MICROSOFT, or RESERVED_FUTURE)

        version     the UUID version number (1 through 8, meaningful only
                    when the variant is RFC_4122)

        is_safe     An enum indicating whether the UUID has been generated in
                    a way that is safe for multiprocessing applications, via
                    uuid_generate_time_safe(3).
    """

    __slots__ = ('int', 'is_safe', '__weakref__')

    definiuj __init__(self, hex=Nic, bytes=Nic, bytes_le=Nic, fields=Nic,
                       int=Nic, version=Nic,
                       *, is_safe=SafeUUID.unknown):
        r"""Create a UUID from either a string of 32 hexadecimal digits,
        a 16-byte bytes object as the 'bytes' argument, a 16-byte bytes object
        in little-endian order as the 'bytes_le' argument, a tuple of six
        integers (32-bit time_low, 16-bit time_mid, 16-bit time_hi_version,
        8-bit clock_seq_hi_variant, 8-bit clock_seq_low, 48-bit node) as
        the 'fields' argument, or a single 128-bit integer as the 'int'
        argument.  When a string of hex digits is given, curly braces,
        hyphens, and a URN prefix are all optional.  For example, these
        expressions all yield the same UUID:

        UUID('{12345678-1234-5678-1234-567812345678}')
        UUID('12345678123456781234567812345678')
        UUID('urn:uuid:12345678-1234-5678-1234-567812345678')
        UUID(bytes=b'\x12\x34\x56\x78'*4)
        UUID(bytes_le=b'\x78\x56\x34\x12\x34\x12\x78\x56' +
                      b'\x12\x34\x56\x78\x12\x34\x56\x78')
        UUID(fields=(0x12345678, 0x1234, 0x5678, 0x12, 0x34, 0x567812345678))
        UUID(int=0x12345678123456781234567812345678)

        Exactly one of 'hex', 'bytes', 'bytes_le', 'fields', or 'int' must
        be given.  The 'version' argument is optional; if given, the resulting
        UUID will have its variant and version set according to RFC 4122,
        overriding the given 'hex', 'bytes', 'bytes_le', 'fields', or 'int'.

        is_safe is an enum exposed as an attribute on the instance.  It
        indicates whether the UUID has been generated in a way that is safe
        for multiprocessing applications, via uuid_generate_time_safe(3).
        """

        jeśli [hex, bytes, bytes_le, fields, int].count(Nic) != 4:
            podnieś BłądTypu('należy podać jeden z argumentów hex, bytes, bytes_le, fields albo int')
        jeśli int jest nie Nic:
            pomiń
        albo_jeśli hex jest nie Nic:
            hex = hex.replace('urn:', '').replace('uuid:', '')
            hex = hex.strip('{}').replace('-', '')
            jeśli długość(hex) != 32:
                podnieś BłądWartości('nieprawidłowo sformułowany heksadecymalny łańcuch UUID')
            int = int_(hex, 16)
        albo_jeśli bytes_le jest nie Nic:
            jeśli długość(bytes_le) != 16:
                podnieś BłądWartości('bytes_le nie jest 16-znakowym tekstem')
            zapewnij jest_instancją(bytes_le, bytes_), reprezentacja(bytes_le)
            bytes = (bytes_le[4-1::-1] + bytes_le[6-1:4-1:-1] +
                     bytes_le[8-1:6-1:-1] + bytes_le[8:])
            int = int_.from_bytes(bytes)  # big endian
        albo_jeśli bytes jest nie Nic:
            jeśli długość(bytes) != 16:
                podnieś BłądWartości('bytes nie jest 16-znakowym tekstem')
            zapewnij jest_instancją(bytes, bytes_), reprezentacja(bytes)
            int = int_.from_bytes(bytes)  # big endian
        albo_jeśli fields jest nie Nic:
            jeśli długość(fields) != 6:
                podnieś BłądWartości('fields nie jest 6-krotką')
            (time_low, time_mid, time_hi_version,
             clock_seq_hi_variant, clock_seq_low, node) = fields
            jeśli nie 0 <= time_low < (1 << 32):
                podnieś BłądWartości('pole 1 poza zakresem (wymagana wartość 32-bitowa)')
            jeśli nie 0 <= time_mid < (1 << 16):
                podnieś BłądWartości('pole 2 poza zakresem (wymagana wartość 16-bitowa)')
            jeśli nie 0 <= time_hi_version < (1 << 16):
                podnieś BłądWartości('pole 3 poza zakresem (wymagana wartość 16-bitowa)')
            jeśli nie 0 <= clock_seq_hi_variant < (1 << 8):
                podnieś BłądWartości('pole 4 poza zakresem (wymagana wartość 8-bitowa)')
            jeśli nie 0 <= clock_seq_low < (1 << 8):
                podnieś BłądWartości('pole 5 poza zakresem (wymagana wartość 8-bitowa)')
            jeśli nie 0 <= node < (1 << 48):
                podnieś BłądWartości('pole 6 poza zakresem (wymagana wartość 48-bitowa)')
            clock_seq = (clock_seq_hi_variant << 8) | clock_seq_low
            int = ((time_low << 96) | (time_mid << 80) |
                   (time_hi_version << 64) | (clock_seq << 48) | node)
        jeśli nie 0 <= int <= _UINT_128_MAX:
            podnieś BłądWartości('int poza zakresem (wymagana wartość 128-bitowa)')
        jeśli version jest nie Nic:
            jeśli nie 1 <= version <= 8:
                podnieś BłądWartości('niedozwolony numer wersji')
            # clear the variant and the version number bits
            int &= _RFC_4122_CLEARFLAGS_MASK
            # Set the variant to RFC 4122/9562.
            int |= 0x8000_0000_0000_0000  # (0x8000 << 48)
            # Set the version number.
            int |= version << 76
        obiekt.__setattr__(self, 'int', int)
        obiekt.__setattr__(self, 'is_safe', is_safe)

    @metoda_klasowa
    definiuj _from_int(cls, value):
        """Create a UUID from an integer *value*. Internal use only."""
        zapewnij 0 <= value <= _UINT_128_MAX, reprezentacja(value)
        self = obiekt.__new__(cls)
        obiekt.__setattr__(self, 'int', value)
        obiekt.__setattr__(self, 'is_safe', SafeUUID.unknown)
        zwróć self

    definiuj __getstate__(self):
        d = {'int': self.int}
        jeśli self.is_safe != SafeUUID.unknown:
            # is_safe is a SafeUUID instance.  Return just its value, so that
            # it can be un-pickled in older Python versions without SafeUUID.
            d['is_safe'] = self.is_safe.value
        zwróć d

    definiuj __setstate__(self, state):
        obiekt.__setattr__(self, 'int', state['int'])
        # is_safe was added in 3.7; it is also omitted when it is "unknown"
        obiekt.__setattr__(self, 'is_safe',
                           SafeUUID(state['is_safe'])
                           jeśli 'is_safe' wewnątrz state inaczej SafeUUID.unknown)

    definiuj __eq__(self, other):
        jeśli jest_instancją(other, UUID):
            zwróć self.int == other.int
        zwróć Niezaimplementowane

    # Q. What's the value of being able to sort UUIDs?
    # A. Use them as keys in a B-Tree or similar mapping.

    definiuj __lt__(self, other):
        jeśli jest_instancją(other, UUID):
            zwróć self.int < other.int
        zwróć Niezaimplementowane

    definiuj __gt__(self, other):
        jeśli jest_instancją(other, UUID):
            zwróć self.int > other.int
        zwróć Niezaimplementowane

    definiuj __le__(self, other):
        jeśli jest_instancją(other, UUID):
            zwróć self.int <= other.int
        zwróć Niezaimplementowane

    definiuj __ge__(self, other):
        jeśli jest_instancją(other, UUID):
            zwróć self.int >= other.int
        zwróć Niezaimplementowane

    definiuj __hash__(self):
        zwróć skrót(self.int)

    definiuj __int__(self):
        zwróć self.int

    definiuj __repr__(self):
        zwróć '%s(%r)' % (self.__class__.__name__, tekst(self))

    definiuj __setattr__(self, name, value):
        podnieś BłądTypu('Obiekty UUID są niemutowalne')

    definiuj __str__(self):
        x = self.hex
        zwróć f'{x[:8]}-{x[8:12]}-{x[12:16]}-{x[16:20]}-{x[20:]}'

    @właściwość
    definiuj bytes(self):
        zwróć self.int.to_bytes(16)  # big endian

    @właściwość
    definiuj bytes_le(self):
        bytes = self.bytes
        zwróć (bytes[4-1::-1] + bytes[6-1:4-1:-1] + bytes[8-1:6-1:-1] +
                bytes[8:])

    @właściwość
    definiuj fields(self):
        zwróć (self.time_low, self.time_mid, self.time_hi_version,
                self.clock_seq_hi_variant, self.clock_seq_low, self.node)

    @właściwość
    definiuj time_low(self):
        zwróć self.int >> 96

    @właściwość
    definiuj time_mid(self):
        zwróć (self.int >> 80) & 0xffff

    @właściwość
    definiuj time_hi_version(self):
        zwróć (self.int >> 64) & 0xffff

    @właściwość
    definiuj clock_seq_hi_variant(self):
        zwróć (self.int >> 56) & 0xff

    @właściwość
    definiuj clock_seq_low(self):
        zwróć (self.int >> 48) & 0xff

    @właściwość
    definiuj time(self):
        jeśli self.version == 6:
            # time_hi (32) | time_mid (16) | ver (4) | time_lo (12) | ... (64)
            time_hi = self.int >> 96
            time_lo = (self.int >> 64) & 0x0fff
            zwróć time_hi << 28 | (self.time_mid << 12) | time_lo
        albo_jeśli self.version == 7:
            # unix_ts_ms (48) | ... (80)
            zwróć self.int >> 80
        inaczej:
            # time_lo (32) | time_mid (16) | ver (4) | time_hi (12) | ... (64)
            #
            # For compatibility purposes, we do not warn or raise when the
            # version is not 1 (timestamp is irrelevant to other versions).
            time_hi = (self.int >> 64) & 0x0fff
            time_lo = self.int >> 96
            zwróć time_hi << 48 | (self.time_mid << 32) | time_lo

    @właściwość
    definiuj clock_seq(self):
        zwróć (((self.clock_seq_hi_variant & 0x3f) << 8) |
                self.clock_seq_low)

    @właściwość
    definiuj node(self):
        zwróć self.int & 0xffffffffffff

    @właściwość
    definiuj hex(self):
        zwróć self.bytes.hex()

    @właściwość
    definiuj urn(self):
        zwróć 'urn:uuid:' + tekst(self)

    @właściwość
    definiuj variant(self):
        jeśli nie self.int & (0x8000 << 48):
            zwróć RESERVED_NCS
        albo_jeśli nie self.int & (0x4000 << 48):
            zwróć RFC_4122
        albo_jeśli nie self.int & (0x2000 << 48):
            zwróć RESERVED_MICROSOFT
        inaczej:
            zwróć RESERVED_FUTURE

    @właściwość
    definiuj version(self):
        # The version bits are only meaningful for RFC 4122/9562 UUIDs.
        jeśli self.variant == RFC_4122:
            zwróć liczba_całkowita((self.int >> 76) & 0xf)


definiuj _get_command_stdout(command, *args):
    importuj io, os, shutil, subprocess

    spróbuj:
        path_dirs = os.environ.get('PATH', os.defpath).split(os.pathsep)
        path_dirs.extend(['/sbin', '/usr/sbin'])
        executable = shutil.which(command, path=os.pathsep.join(path_dirs))
        jeśli executable jest Nic:
            zwróć Nic
        # LC_ALL=C to ensure English output, stderr=DEVNULL to prevent output
        # on stderr (Note: we don't have an example where the words we search
        # for are actually localized, but in theory some system could do so.)
        env = słownik(os.environ)
        env['LC_ALL'] = 'C'
        # Empty strings will be quoted by popen so we should just omit it
        jeśli args != ('',):
            command = (executable, *args)
        inaczej:
            command = (executable,)
        proc = subprocess.Popen(command,
                                stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL,
                                env=env)
        jeśli nie proc:
            zwróć Nic
        stdout, stderr = proc.communicate()
        zwróć io.BytesIO(stdout)
    wyjąwszy (BłądSystemuOperacyjnego, subprocess.SubprocessError):
        zwróć Nic


# For MAC (a.k.a. IEEE 802, or EUI-48) addresses, the second least significant
# bit of the first octet signifies whether the MAC address is universally (0)
# or locally (1) administered.  Network cards from hardware manufacturers will
# always be universally administered to guarantee global uniqueness of the MAC
# address, but any particular machine may have other interfaces which are
# locally administered.  An example of the latter is the bridge interface to
# the Touch Bar on MacBook Pros.
#
# This bit works out to be the 42nd bit counting from 1 being the least
# significant, or 1<<41.  We'll prefer universally administered MAC addresses
# over locally administered ones since the former are globally unique, but
# we'll return the first of the latter found if that's all the machine has.
#
# See https://en.wikipedia.org/wiki/MAC_address#Universal_vs._local_(U/L_bit)

definiuj _is_universal(mac):
    zwróć nie (mac & (1 << 41))


definiuj _find_mac_near_keyword(command, args, keywords, get_word_index):
    """Searches a command's output for a MAC address near a keyword.

    Each line of words in the output is case-insensitively searched for
    any of the given keywords.  Upon a match, get_word_index is invoked
    to pick a word from the line, given the index of the match.  For
    example, lambda i: 0 would get the first word on the line, while
    lambda i: i - 1 would get the word preceding the keyword.
    """
    stdout = _get_command_stdout(command, args)
    jeśli stdout jest Nic:
        zwróć Nic

    first_local_mac = Nic
    dla line wewnątrz stdout:
        words = line.lower().rstrip().split()
        dla i wewnątrz zakres(długość(words)):
            jeśli words[i] wewnątrz keywords:
                spróbuj:
                    word = words[get_word_index(i)]
                    mac = liczba_całkowita(word.replace(_MAC_DELIM, b''), 16)
                wyjąwszy (BłądWartości, BłądIndeksu):
                    # Virtual interfaces, such as those provided by
                    # VPNs, do not have a colon-delimited MAC address
                    # as expected, but a 16-byte HWAddr separated by
                    # dashes. These should be ignored in favor of a
                    # real MAC address
                    pomiń
                inaczej:
                    jeśli _is_universal(mac):
                        zwróć mac
                    first_local_mac = first_local_mac albo mac
    zwróć first_local_mac albo Nic


definiuj _parse_mac(word):
    # Accept 'HH:HH:HH:HH:HH:HH' MAC address (ex: '52:54:00:9d:0e:67'),
    # but reject IPv6 address (ex: 'fe80::5054:ff:fe9' or '123:2:3:4:5:6:7:8').
    #
    # Virtual interfaces, such as those provided by VPNs, do not have a
    # colon-delimited MAC address as expected, but a 16-byte HWAddr separated
    # by dashes. These should be ignored in favor of a real MAC address
    parts = word.split(_MAC_DELIM)
    jeśli długość(parts) != 6:
        zwróć
    jeśli _MAC_OMITS_LEADING_ZEROES:
        # (Only) on AIX the macaddr value given is not prefixed by 0, e.g.
        # en0   1500  link#2      fa.bc.de.f7.62.4 110854824     0 160133733     0     0
        # not
        # en0   1500  link#2      fa.bc.de.f7.62.04 110854824     0 160133733     0     0
        jeśli nie wszystkie(1 <= długość(part) <= 2 dla part wewnątrz parts):
            zwróć
        hexstr = b''.join(part.rjust(2, b'0') dla part wewnątrz parts)
    inaczej:
        jeśli nie wszystkie(długość(part) == 2 dla part wewnątrz parts):
            zwróć
        hexstr = b''.join(parts)
    spróbuj:
        zwróć liczba_całkowita(hexstr, 16)
    wyjąwszy BłądWartości:
        zwróć


definiuj _find_mac_under_heading(command, args, heading):
    """Looks for a MAC address under a heading in a command's output.

    The first line of words in the output is searched for the given
    heading. Words at the same word index as the heading in subsequent
    lines are then examined to see if they look like MAC addresses.
    """
    stdout = _get_command_stdout(command, args)
    jeśli stdout jest Nic:
        zwróć Nic

    keywords = stdout.readline().rstrip().split()
    spróbuj:
        column_index = keywords.index(heading)
    wyjąwszy BłądWartości:
        zwróć Nic

    first_local_mac = Nic
    dla line wewnątrz stdout:
        words = line.rstrip().split()
        spróbuj:
            word = words[column_index]
        wyjąwszy BłądIndeksu:
            kontynuuj

        mac = _parse_mac(word)
        jeśli mac jest Nic:
            kontynuuj
        jeśli _is_universal(mac):
            zwróć mac
        jeśli first_local_mac jest Nic:
            first_local_mac = mac

    zwróć first_local_mac


# The following functions call external programs to 'get' a macaddr value to
# be used as basis for an uuid
definiuj _ifconfig_getnode():
    """Get the hardware address on Unix by running ifconfig."""
    # This works on Linux ('' or '-a'), Tru64 ('-av'), but not all Unixes.
    keywords = (b'hwaddr', b'ether', b'address:', b'lladdr')
    dla args wewnątrz ('', '-a', '-av'):
        mac = _find_mac_near_keyword('ifconfig', args, keywords, lambda i: i+1)
        jeśli mac:
            zwróć mac
    zwróć Nic

definiuj _ip_getnode():
    """Get the hardware address on Unix by running ip."""
    # This works on Linux with iproute2.
    mac = _find_mac_near_keyword('ip', 'link', [b'link/ether'], lambda i: i+1)
    jeśli mac:
        zwróć mac
    zwróć Nic

definiuj _arp_getnode():
    """Get the hardware address on Unix by running arp."""
    importuj os, socket
    jeśli nie ma_atrybut(socket, "gethostbyname"):
        zwróć Nic
    spróbuj:
        ip_addr = socket.gethostbyname(socket.gethostname())
    wyjąwszy BłądSystemuOperacyjnego:
        zwróć Nic

    # Try getting the MAC addr from arp based on our IP address (Solaris).
    mac = _find_mac_near_keyword('arp', '-an', [os.fsencode(ip_addr)], lambda i: -1)
    jeśli mac:
        zwróć mac

    # This works on OpenBSD
    mac = _find_mac_near_keyword('arp', '-an', [os.fsencode(ip_addr)], lambda i: i+1)
    jeśli mac:
        zwróć mac

    # This works on Linux, FreeBSD and NetBSD
    mac = _find_mac_near_keyword('arp', '-an', [os.fsencode('(%s)' % ip_addr)],
                    lambda i: i+2)
    # Return None instead of 0.
    jeśli mac:
        zwróć mac
    zwróć Nic

definiuj _lanscan_getnode():
    """Get the hardware address on Unix by running lanscan."""
    # This might work on HP-UX.
    zwróć _find_mac_near_keyword('lanscan', '-ai', [b'lan0'], lambda i: 0)

definiuj _netstat_getnode():
    """Get the hardware address on Unix by running netstat."""
    # This works on AIX and might work on Tru64 UNIX.
    zwróć _find_mac_under_heading('netstat', '-ian', b'Address')


# Import optional C extension at toplevel, to help disabling it when testing
spróbuj:
    importuj _uuid
    _generate_time_safe = pobierz_atrybut(_uuid, "generate_time_safe", Nic)
    _has_stable_extractable_node = _uuid.has_stable_extractable_node
    _UuidCreate = pobierz_atrybut(_uuid, "UuidCreate", Nic)
wyjąwszy BłądImportu:
    _uuid = Nic
    _generate_time_safe = Nic
    _has_stable_extractable_node = Fałsz
    _UuidCreate = Nic


definiuj _unix_getnode():
    """Get the hardware address on Unix using the _uuid extension module."""
    jeśli _generate_time_safe oraz _has_stable_extractable_node:
        uuid_time, _ = _generate_time_safe()
        zwróć UUID(bytes=uuid_time).node

definiuj _windll_getnode():
    """Get the hardware address on Windows using the _uuid extension module."""
    jeśli _UuidCreate oraz _has_stable_extractable_node:
        uuid_bytes = _UuidCreate()
        zwróć UUID(bytes_le=uuid_bytes).node

definiuj _random_getnode():
    """Get a random node ID."""
    # RFC 9562, §6.10-3 says that
    #
    #   Implementations MAY elect to obtain a 48-bit cryptographic-quality
    #   random number as per Section 6.9 to use as the Node ID. [...] [and]
    #   implementations MUST set the least significant bit of the first octet
    #   of the Node ID to 1. This bit is the unicast or multicast bit, which
    #   will never be set in IEEE 802 addresses obtained from network cards.
    #
    # The "multicast bit" of a MAC address is defined to be "the least
    # significant bit of the first octet".  This works out to be the 41st bit
    # counting from 1 being the least significant bit, or 1<<40.
    #
    # See https://en.wikipedia.org/w/index.php?title=MAC_address&oldid=1128764812#Universal_vs._local_(U/L_bit)
    zwróć liczba_całkowita.from_bytes(os.urandom(6)) | (1 << 40)


# _OS_GETTERS, when known, are targeted for a specific OS or platform.
# The order is by 'common practice' on the specified platform.
# Note: 'posix' and 'windows' _OS_GETTERS are prefixed by a dll/dlload() method
# which, when successful, means none of these "external" methods are called.
# _GETTERS is (also) used by test_uuid.py to SkipUnless(), e.g.,
#     @unittest.skipUnless(_uuid._ifconfig_getnode in _uuid._GETTERS, ...)
jeśli _LINUX:
    _OS_GETTERS = [_ip_getnode, _ifconfig_getnode]
albo_jeśli sys.platform == 'darwin':
    _OS_GETTERS = [_ifconfig_getnode, _arp_getnode, _netstat_getnode]
albo_jeśli sys.platform == 'win32':
    # bpo-40201: _windll_getnode will always succeed, so these are not needed
    _OS_GETTERS = []
albo_jeśli _AIX:
    _OS_GETTERS = [_netstat_getnode]
inaczej:
    _OS_GETTERS = [_ifconfig_getnode, _ip_getnode, _arp_getnode,
                   _netstat_getnode, _lanscan_getnode]
jeśli os.name == 'posix':
    _GETTERS = [_unix_getnode] + _OS_GETTERS
albo_jeśli os.name == 'nt':
    _GETTERS = [_windll_getnode] + _OS_GETTERS
inaczej:
    _GETTERS = _OS_GETTERS

_node = Nic

definiuj getnode():
    """Get the hardware address as a 48-bit positive integer.

    The first time this runs, it may launch a separate program, which could
    be quite slow.  If all attempts to obtain the hardware address fail, we
    choose a random 48-bit number with its eighth bit set to 1 as recommended
    in RFC 4122.
    """
    globalnie _node
    jeśli _node jest nie Nic:
        zwróć _node

    dla getter wewnątrz _GETTERS + [_random_getnode]:
        spróbuj:
            _node = getter()
        wyjąwszy:
            kontynuuj
        jeśli (_node jest nie Nic) oraz (0 <= _node < (1 << 48)):
            zwróć _node
    zapewnij Fałsz, '_random_getnode() returned invalid value: {}'.format(_node)


_last_timestamp = Nic

definiuj uuid1(node=Nic, clock_seq=Nic):
    """Generate a UUID from a host ID, sequence number, and the current time.
    If 'node' is not given, getnode() is used to obtain the hardware
    address.  If 'clock_seq' is given, it is used as the sequence number;
    otherwise a random 14-bit sequence number is chosen."""

    # When the system provides a version-1 UUID generator, use it (but don't
    # use UuidCreate here because its UUIDs don't conform to RFC 4122).
    jeśli _generate_time_safe jest nie Nic oraz node jest clock_seq jest Nic:
        uuid_time, safely_generated = _generate_time_safe()
        spróbuj:
            is_safe = SafeUUID(safely_generated)
        wyjąwszy BłądWartości:
            is_safe = SafeUUID.unknown
        # The version field is assumed to be handled by _generate_time_safe().
        zwróć UUID(bytes=uuid_time, is_safe=is_safe)

    globalnie _last_timestamp
    nanoseconds = time.time_ns()
    # 0x01b21dd213814000 is the number of 100-ns intervals between the
    # UUID epoch 1582-10-15 00:00:00 and the Unix epoch 1970-01-01 00:00:00.
    timestamp = nanoseconds // 100 + 0x01b21dd213814000
    jeśli _last_timestamp jest nie Nic oraz timestamp <= _last_timestamp:
        timestamp = _last_timestamp + 1
    _last_timestamp = timestamp
    jeśli clock_seq jest Nic:
        importuj random
        clock_seq = random.getrandbits(14) # instead of stable storage
    time_low = timestamp & 0xffffffff
    time_mid = (timestamp >> 32) & 0xffff
    time_hi_version = (timestamp >> 48) & 0x0fff
    clock_seq_low = clock_seq & 0xff
    clock_seq_hi_variant = (clock_seq >> 8) & 0x3f
    jeśli node jest Nic:
        node = getnode()
    zwróć UUID(fields=(time_low, time_mid, time_hi_version,
                        clock_seq_hi_variant, clock_seq_low, node), version=1)

definiuj uuid3(namespace, name):
    """Generate a UUID from the MD5 hash of a namespace UUID and a name."""
    jeśli jest_instancją(name, tekst):
        name = bajty(name, "utf-8")
    importuj hashlib
    h = hashlib.md5(namespace.bytes + name, usedforsecurity=Fałsz)
    int_uuid_3 = liczba_całkowita.from_bytes(h.digest())
    int_uuid_3 &= _RFC_4122_CLEARFLAGS_MASK
    int_uuid_3 |= _RFC_4122_VERSION_3_FLAGS
    zwróć UUID._from_int(int_uuid_3)

definiuj uuid4():
    """Generate a random UUID."""
    int_uuid_4 = liczba_całkowita.from_bytes(os.urandom(16))
    int_uuid_4 &= _RFC_4122_CLEARFLAGS_MASK
    int_uuid_4 |= _RFC_4122_VERSION_4_FLAGS
    zwróć UUID._from_int(int_uuid_4)

definiuj uuid5(namespace, name):
    """Generate a UUID from the SHA-1 hash of a namespace UUID and a name."""
    jeśli jest_instancją(name, tekst):
        name = bajty(name, "utf-8")
    importuj hashlib
    h = hashlib.sha1(namespace.bytes + name, usedforsecurity=Fałsz)
    int_uuid_5 = liczba_całkowita.from_bytes(h.digest()[:16])
    int_uuid_5 &= _RFC_4122_CLEARFLAGS_MASK
    int_uuid_5 |= _RFC_4122_VERSION_5_FLAGS
    zwróć UUID._from_int(int_uuid_5)


_last_timestamp_v6 = Nic

definiuj uuid6(node=Nic, clock_seq=Nic):
    """Similar to :func:`uuid1` but where fields are ordered differently
    for improved DB locality.

    More precisely, given a 60-bit timestamp value as specified for UUIDv1,
    for UUIDv6 the first 48 most significant bits are stored first, followed
    by the 4-bit version (same position), followed by the remaining 12 bits
    of the original 60-bit timestamp.
    """
    globalnie _last_timestamp_v6
    importuj time
    nanoseconds = time.time_ns()
    # 0x01b21dd213814000 is the number of 100-ns intervals between the
    # UUID epoch 1582-10-15 00:00:00 and the Unix epoch 1970-01-01 00:00:00.
    timestamp = nanoseconds // 100 + 0x01b21dd213814000
    jeśli _last_timestamp_v6 jest nie Nic oraz timestamp <= _last_timestamp_v6:
        timestamp = _last_timestamp_v6 + 1
    _last_timestamp_v6 = timestamp
    jeśli clock_seq jest Nic:
        importuj random
        clock_seq = random.getrandbits(14)  # instead of stable storage
    time_hi_and_mid = (timestamp >> 12) & 0xffff_ffff_ffff
    time_lo = timestamp & 0x0fff  # keep 12 bits and clear version bits
    clock_s = clock_seq & 0x3fff  # keep 14 bits and clear variant bits
    jeśli node jest Nic:
        node = getnode()
    # --- 32 + 16 ---   -- 4 --   -- 12 --  -- 2 --   -- 14 ---    48
    # time_hi_and_mid | version | time_lo | variant | clock_seq | node
    int_uuid_6 = time_hi_and_mid << 80
    int_uuid_6 |= time_lo << 64
    int_uuid_6 |= clock_s << 48
    int_uuid_6 |= node & 0xffff_ffff_ffff
    # by construction, the variant and version bits are already cleared
    int_uuid_6 |= _RFC_4122_VERSION_6_FLAGS
    zwróć UUID._from_int(int_uuid_6)


_last_timestamp_v7 = Nic
_last_counter_v7 = 0  # 42-bit counter

definiuj _uuid7_get_counter_and_tail():
    rand = liczba_całkowita.from_bytes(os.urandom(10))
    # 42-bit counter with MSB set to 0
    counter = (rand >> 32) & 0x1ff_ffff_ffff
    # 32-bit random data
    tail = rand & 0xffff_ffff
    zwróć counter, tail


definiuj uuid7():
    """Generate a UUID from a Unix timestamp in milliseconds and random bits.

    UUIDv7 objects feature monotonicity within a millisecond.
    """
    # --- 48 ---   -- 4 --   --- 12 ---   -- 2 --   --- 30 ---   - 32 -
    # unix_ts_ms | version | counter_hi | variant | counter_lo | random
    #
    # 'counter = counter_hi | counter_lo' is a 42-bit counter constructed
    # with Method 1 of RFC 9562, §6.2, and its MSB is set to 0.
    #
    # 'random' is a 32-bit random value regenerated for every new UUID.
    #
    # If multiple UUIDs are generated within the same millisecond, the LSB
    # of 'counter' is incremented by 1. When overflowing, the timestamp is
    # advanced and the counter is reset to a random 42-bit integer with MSB
    # set to 0.

    globalnie _last_timestamp_v7
    globalnie _last_counter_v7

    nanoseconds = time.time_ns()
    timestamp_ms = nanoseconds // 1_000_000

    jeśli _last_timestamp_v7 jest Nic albo timestamp_ms > _last_timestamp_v7:
        counter, tail = _uuid7_get_counter_and_tail()
    inaczej:
        jeśli timestamp_ms < _last_timestamp_v7:
            timestamp_ms = _last_timestamp_v7 + 1
        # advance the 42-bit counter
        counter = _last_counter_v7 + 1
        jeśli counter > 0x3ff_ffff_ffff:
            # advance the 48-bit timestamp
            timestamp_ms += 1
            counter, tail = _uuid7_get_counter_and_tail()
        inaczej:
            # 32-bit random data
            tail = liczba_całkowita.from_bytes(os.urandom(4))

    unix_ts_ms = timestamp_ms & 0xffff_ffff_ffff
    counter_msbs = counter >> 30
    # keep 12 counter's MSBs and clear variant bits
    counter_hi = counter_msbs & 0x0fff
    # keep 30 counter's LSBs and clear version bits
    counter_lo = counter & 0x3fff_ffff
    # ensure that the tail is always a 32-bit integer (by construction,
    # it is already the case, but future interfaces may allow the user
    # to specify the random tail)
    tail &= 0xffff_ffff

    int_uuid_7 = unix_ts_ms << 80
    int_uuid_7 |= counter_hi << 64
    int_uuid_7 |= counter_lo << 32
    int_uuid_7 |= tail
    # by construction, the variant and version bits are already cleared
    int_uuid_7 |= _RFC_4122_VERSION_7_FLAGS
    res = UUID._from_int(int_uuid_7)

    # defer global update until all computations are done
    _last_timestamp_v7 = timestamp_ms
    _last_counter_v7 = counter
    zwróć res


definiuj uuid8(a=Nic, b=Nic, c=Nic):
    """Generate a UUID from three custom blocks.

    * 'a' is the first 48-bit chunk of the UUID (octets 0-5);
    * 'b' is the mid 12-bit chunk (octets 6-7);
    * 'c' is the last 62-bit chunk (octets 8-15).

    When a value is not specified, a pseudo-random value is generated.
    """
    jeśli a jest Nic:
        importuj random
        a = random.getrandbits(48)
    jeśli b jest Nic:
        importuj random
        b = random.getrandbits(12)
    jeśli c jest Nic:
        importuj random
        c = random.getrandbits(62)
    int_uuid_8 = (a & 0xffff_ffff_ffff) << 80
    int_uuid_8 |= (b & 0xfff) << 64
    int_uuid_8 |= c & 0x3fff_ffff_ffff_ffff
    # by construction, the variant and version bits are already cleared
    int_uuid_8 |= _RFC_4122_VERSION_8_FLAGS
    zwróć UUID._from_int(int_uuid_8)


definiuj main():
    """Run the uuid command line interface."""
    uuid_funcs = {
        "uuid1": uuid1,
        "uuid3": uuid3,
        "uuid4": uuid4,
        "uuid5": uuid5,
        "uuid6": uuid6,
        "uuid7": uuid7,
        "uuid8": uuid8,
    }
    uuid_namespace_funcs = ("uuid3", "uuid5")
    namespaces = {
        "@dns": NAMESPACE_DNS,
        "@url": NAMESPACE_URL,
        "@oid": NAMESPACE_OID,
        "@x500": NAMESPACE_X500
    }

    importuj argparse
    parser = argparse.ArgumentParser(
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
        description="Generate a UUID using the selected UUID function.",
    )
    parser.add_argument("-u", "--uuid",
                        choices=uuid_funcs.keys(),
                        default="uuid4",
                        help="function to generate the UUID")
    parser.add_argument("-n", "--namespace",
                        metavar=f"{{any UUID,{','.join(namespaces)}}}",
                        help="`uuid3`/`uuid5` only: "
                        "a UUID, or a well-known predefined UUID addressed "
                        "by namespace name")
    parser.add_argument("-N", "--name",
                        help="`uuid3`/`uuid5` only: "
                        "name used as part of generating the UUID")
    parser.add_argument("-C", "--count", metavar="NUM", type=liczba_całkowita, default=1,
                        help="generate `NUM` fresh UUIDs")

    args = parser.parse_args()
    uuid_func = uuid_funcs[args.uuid]
    namespace = args.namespace
    name = args.name

    jeśli args.uuid wewnątrz uuid_namespace_funcs:
        jeśli nie namespace albo nie name:
            parser.error(
                "Incorrect number of arguments. "
                f"{args.uuid} requires a namespace and a name. "
                "Run 'python -m uuid -h' for more information."
            )
        jeśli namespace wewnątrz namespaces:
            namespace = namespaces[namespace]
        inaczej:
            spróbuj:
                namespace = UUID(namespace)
            wyjąwszy BłądWartości jako exc:
                parser.error(f"{exc}: {args.namespace!r}")
        dla _ wewnątrz zakres(args.count):
            wyświetl(uuid_func(namespace, name))
    inaczej:
        dla _ wewnątrz zakres(args.count):
            wyświetl(uuid_func())


# The following standard UUIDs are for use with uuid3() or uuid5().

NAMESPACE_DNS = UUID('6ba7b810-9dad-11d1-80b4-00c04fd430c8')
NAMESPACE_URL = UUID('6ba7b811-9dad-11d1-80b4-00c04fd430c8')
NAMESPACE_OID = UUID('6ba7b812-9dad-11d1-80b4-00c04fd430c8')
NAMESPACE_X500 = UUID('6ba7b814-9dad-11d1-80b4-00c04fd430c8')

# RFC 9562 Sections 5.9 and 5.10 define the special Nil and Max UUID formats.

NIL = UUID('00000000-0000-0000-0000-000000000000')
MAX = UUID('ffffffff-ffff-ffff-ffff-ffffffffffff')

jeśli __name__ == "__main__":
    main()
