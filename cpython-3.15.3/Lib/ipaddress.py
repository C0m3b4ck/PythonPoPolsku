# Copyright 2007 Google Inc.
#  Licensed to PSF under a Contributor Agreement.

"""A fast, lightweight IPv4/IPv6 manipulation library in Python.

This library is used to create/poke/manipulate IPv4 and IPv6 addresses
and networks.

"""

importuj functools

IPV4LENGTH = 32
IPV6LENGTH = 128


klasa AddressValueError(BłądWartości):
    """A Value Error related to the address."""


klasa NetmaskValueError(BłądWartości):
    """A Value Error related to the netmask."""


definiuj ip_address(address):
    """Take an IP string/int and return an object of the correct type.

    Args:
        address: A string or integer, the IP address.  Either IPv4 or
          IPv6 addresses may be supplied; integers less than 2**32 will
          be considered to be IPv4 by default.

    Returns:
        An IPv4Address or IPv6Address object.

    Raises:
        ValueError: if the *address* passed isn't either a v4 or a v6
          address

    """
    spróbuj:
        zwróć IPv4Address(address)
    wyjąwszy (AddressValueError, NetmaskValueError):
        pomiń

    spróbuj:
        zwróć IPv6Address(address)
    wyjąwszy (AddressValueError, NetmaskValueError):
        pomiń

    podnieś BłądWartości(f'{address!r} nie wygląda na adres IPv4 lub IPv6')


definiuj ip_network(address, strict=Prawda):
    """Take an IP string/int and return an object of the correct type.

    Args:
        address: A string or integer, the IP network.  Either IPv4 or
          IPv6 networks may be supplied; integers less than 2**32 will
          be considered to be IPv4 by default.

    Returns:
        An IPv4Network or IPv6Network object.

    Raises:
        ValueError: if the string passed isn't either a v4 or a v6
          address. Or if the network has host bits set.

    """
    spróbuj:
        zwróć IPv4Network(address, strict)
    wyjąwszy (AddressValueError, NetmaskValueError):
        pomiń

    spróbuj:
        zwróć IPv6Network(address, strict)
    wyjąwszy (AddressValueError, NetmaskValueError):
        pomiń

    podnieś BłądWartości(f'{address!r} nie wygląda na sieć IPv4 lub IPv6')


definiuj ip_interface(address):
    """Take an IP string/int and return an object of the correct type.

    Args:
        address: A string or integer, the IP address.  Either IPv4 or
          IPv6 addresses may be supplied; integers less than 2**32 will
          be considered to be IPv4 by default.

    Returns:
        An IPv4Interface or IPv6Interface object.

    Raises:
        ValueError: if the string passed isn't either a v4 or a v6
          address.

    Notes:
        The IPv?Interface classes describe an Address on a particular
        Network, so they're basically a combination of both the Address
        and Network classes.

    """
    spróbuj:
        zwróć IPv4Interface(address)
    wyjąwszy (AddressValueError, NetmaskValueError):
        pomiń

    spróbuj:
        zwróć IPv6Interface(address)
    wyjąwszy (AddressValueError, NetmaskValueError):
        pomiń

    podnieś BłądWartości(f'{address!r} nie wygląda na interfejs IPv4 lub IPv6')


definiuj v4_int_to_packed(address):
    """Represent an address as 4 packed bytes in network (big-endian) order.

    Args:
        address: An integer representation of an IPv4 IP address.

    Returns:
        The integer address packed as 4 bytes in network (big-endian) order.

    Raises:
        ValueError: If the integer is negative or too large to be an
          IPv4 IP address.

    """
    spróbuj:
        zwróć address.to_bytes(4)  # big endian
    wyjąwszy BłądPrzepełnienia:
        podnieś BłądWartości("Adres ujemny lub zbyt duży dla IPv4")


definiuj v6_int_to_packed(address):
    """Represent an address as 16 packed bytes in network (big-endian) order.

    Args:
        address: An integer representation of an IPv6 IP address.

    Returns:
        The integer address packed as 16 bytes in network (big-endian) order.

    """
    spróbuj:
        zwróć address.to_bytes(16)  # big endian
    wyjąwszy BłądPrzepełnienia:
        podnieś BłądWartości("Adres ujemny lub zbyt duży dla IPv6")


definiuj _split_optional_netmask(address):
    """Helper to split the netmask and raise AddressValueError if needed"""
    addr = tekst(address).split('/')
    jeśli długość(addr) > 2:
        podnieś AddressValueError(f"Dozwolony jest tylko jeden '/' w {address!r}")
    zwróć addr


definiuj _find_address_range(addresses):
    """Find a sequence of sorted deduplicated IPv#Address.

    Args:
        addresses: a list of IPv#Address objects.

    Yields:
        A tuple containing the first and last IP addresses in the sequence.

    """
    it = iterator(addresses)
    first = last = następny(it)
    dla ip wewnątrz it:
        jeśli ip._ip != last._ip + 1:
            wydaj first, last
            first = ip
        last = ip
    wydaj first, last


definiuj _count_righthand_zero_bits(number, bits):
    """Count the number of zero bits on the right hand side.

    Args:
        number: an integer.
        bits: maximum number of bits to count.

    Returns:
        The number of zero bits on the right hand side of the number.

    """
    jeśli number == 0:
        zwróć bits
    zwróć minimum(bits, (~number & (number-1)).bit_length())


definiuj summarize_address_range(first, last):
    """Summarize a network range given the first and last IP addresses.

    Example:
        >>> list(summarize_address_range(IPv4Address('192.0.2.0'),
        ...                              IPv4Address('192.0.2.130')))
        ...                                #doctest: +NORMALIZE_WHITESPACE
        [IPv4Network('192.0.2.0/25'), IPv4Network('192.0.2.128/31'),
         IPv4Network('192.0.2.130/32')]

    Args:
        first: the first IPv4Address or IPv6Address in the range.
        last: the last IPv4Address or IPv6Address in the range.

    Returns:
        An iterator of the summarized IPv(4|6) network objects.

    Raise:
        TypeError:
            If the first and last objects are not IP addresses.
            If the first and last objects are not the same version.
        ValueError:
            If the last object is not greater than the first.
            If the version of the first address is not 4 or 6.

    """
    jeśli (nie (jest_instancją(first, _BaseAddress) oraz
             jest_instancją(last, _BaseAddress))):
        podnieś BłądTypu('first i last muszą być adresami IP, a nie sieciami')
    jeśli first.version != last.version:
        podnieś BłądTypu("%s i %s nie są tej samej wersji" % (
                         first, last))
    jeśli first > last:
        podnieś BłądWartości('ostatni adres IP musi być większy niż pierwszy')

    jeśli first.version == 4:
        ip = IPv4Network
    albo_jeśli first.version == 6:
        ip = IPv6Network
    inaczej:
        podnieś BłądWartości('nieznana wersja IP')

    ip_bits = first.max_prefixlen
    first_int = first._ip
    last_int = last._ip
    dopóki first_int <= last_int:
        nbits = minimum(_count_righthand_zero_bits(first_int, ip_bits),
                    (last_int - first_int + 1).bit_length() - 1)
        net = ip((first_int, ip_bits - nbits))
        wydaj net
        first_int += 1 << nbits
        jeśli first_int - 1 == ip._ALL_ONES:
            przerwij


definiuj _collapse_addresses_internal(addresses):
    """Loops through the addresses, collapsing concurrent netblocks.

    Example:

        ip1 = IPv4Network('192.0.2.0/26')
        ip2 = IPv4Network('192.0.2.64/26')
        ip3 = IPv4Network('192.0.2.128/26')
        ip4 = IPv4Network('192.0.2.192/26')

        _collapse_addresses_internal([ip1, ip2, ip3, ip4]) ->
          [IPv4Network('192.0.2.0/24')]

        This shouldn't be called directly; it is called via
          collapse_addresses([]).

    Args:
        addresses: A list of IPv4Network's or IPv6Network's

    Returns:
        A list of IPv4Network's or IPv6Network's depending on what we were
        passed.

    """
    # First merge
    to_merge = lista(addresses)
    subnets = {}
    dopóki to_merge:
        net = to_merge.pop()
        supernet = net.supernet()
        existing = subnets.get(supernet)
        jeśli existing jest Nic:
            subnets[supernet] = net
        albo_jeśli existing != net:
            # Merge consecutive subnets
            usuń subnets[supernet]
            to_merge.append(supernet)
    # Then iterate over resulting networks, skipping subsumed subnets
    last = Nic
    dla net wewnątrz posortuj(subnets.values()):
        jeśli last jest nie Nic:
            # Since they are sorted, last.network_address <= net.network_address
            # is a given.
            jeśli last.broadcast_address >= net.broadcast_address:
                kontynuuj
        wydaj net
        last = net


definiuj collapse_addresses(addresses):
    """Collapse a list of IP objects.

    Example:
        collapse_addresses([IPv4Network('192.0.2.0/25'),
                            IPv4Network('192.0.2.128/25')]) ->
                           [IPv4Network('192.0.2.0/24')]

    Args:
        addresses: An iterable of IPv4Network or IPv6Network objects.

    Returns:
        An iterator of the collapsed IPv(4|6)Network objects.

    Raises:
        TypeError: If passed a list of mixed version objects.

    """
    addrs = []
    ips = []
    nets = []

    # split IP addresses and networks
    dla ip wewnątrz addresses:
        jeśli jest_instancją(ip, _BaseAddress):
            jeśli ips oraz ips[-1].version != ip.version:
                podnieś BłądTypu("%s i %s nie są tej samej wersji" % (
                                 ip, ips[-1]))
            ips.append(ip)
        albo_jeśli ip._prefixlen == ip.max_prefixlen:
            jeśli ips oraz ips[-1].version != ip.version:
                podnieś BłądTypu("%s i %s nie są tej samej wersji" % (
                                 ip, ips[-1]))
            spróbuj:
                ips.append(ip.ip)
            wyjąwszy BłądAtrybutu:
                ips.append(ip.network_address)
        inaczej:
            jeśli nets oraz nets[-1].version != ip.version:
                podnieś BłądTypu("%s i %s nie są tej samej wersji" % (
                                 ip, nets[-1]))
            nets.append(ip)

    # sort and dedup
    ips = posortuj(zbiór(ips))

    # find consecutive address ranges in the sorted sequence and summarize them
    jeśli ips:
        dla first, last wewnątrz _find_address_range(ips):
            addrs.extend(summarize_address_range(first, last))

    zwróć _collapse_addresses_internal(addrs + nets)


definiuj get_mixed_type_key(obj):
    """Return a key suitable for sorting between networks and addresses.

    Address and Network objects are not sortable by default; they're
    fundamentally different so the expression

        IPv4Address('192.0.2.0') <= IPv4Network('192.0.2.0/24')

    doesn't make any sense.  There are some times however, where you may wish
    to have ipaddress sort these for you anyway. If you need to do this, you
    can use this function as the key= argument to sorted().

    Args:
      obj: either a Network or Address object.
    Returns:
      appropriate key.

    """
    jeśli jest_instancją(obj, _BaseNetwork):
        zwróć obj._get_networks_key()
    albo_jeśli jest_instancją(obj, _BaseAddress):
        zwróć obj._get_address_key()
    zwróć Niezaimplementowane


klasa _IPAddressBase:

    """The mother class."""

    __slots__ = ()

    @właściwość
    definiuj exploded(self):
        """Return the longhand version of the IP address as a string."""
        zwróć self._explode_shorthand_ip_string()

    @właściwość
    definiuj compressed(self):
        """Return the shorthand version of the IP address as a string."""
        zwróć tekst(self)

    @właściwość
    definiuj reverse_pointer(self):
        """The name of the reverse DNS pointer for the IP address, e.g.:
            >>> ipaddress.ip_address("127.0.0.1").reverse_pointer
            '1.0.0.127.in-addr.arpa'
            >>> ipaddress.ip_address("2001:db8::1").reverse_pointer
            '1.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.8.b.d.0.1.0.0.2.ip6.arpa'

        """
        zwróć self._reverse_pointer()

    definiuj _check_int_address(self, address):
        jeśli address < 0:
            msg = "%d (< 0) jest niedozwolony jako adres IPv%d"
            podnieś AddressValueError(msg % (address, self.version))
        jeśli address > self._ALL_ONES:
            msg = "%d (>= 2**%d) jest niedozwolony jako adres IPv%d"
            podnieś AddressValueError(msg % (address, self.max_prefixlen,
                                           self.version))

    definiuj _check_packed_address(self, address, expected_len):
        address_len = długość(address)
        jeśli address_len != expected_len:
            msg = "%r (długość %d != %d) jest niedozwolony jako adres IPv%d"
            podnieś AddressValueError(msg % (address, address_len,
                                           expected_len, self.version))

    @metoda_klasowa
    definiuj _ip_int_from_prefix(cls, prefixlen):
        """Turn the prefix length into a bitwise netmask

        Args:
            prefixlen: An integer, the prefix length.

        Returns:
            An integer.

        """
        zwróć cls._ALL_ONES ^ (cls._ALL_ONES >> prefixlen)

    @metoda_klasowa
    definiuj _prefix_from_ip_int(cls, ip_int):
        """Return prefix length from the bitwise netmask.

        Args:
            ip_int: An integer, the netmask in expanded bitwise format

        Returns:
            An integer, the prefix length.

        Raises:
            ValueError: If the input intermingles zeroes & ones
        """
        trailing_zeroes = _count_righthand_zero_bits(ip_int,
                                                     cls.max_prefixlen)
        prefixlen = cls.max_prefixlen - trailing_zeroes
        leading_ones = ip_int >> trailing_zeroes
        all_ones = (1 << prefixlen) - 1
        jeśli leading_ones != all_ones:
            byteslen = cls.max_prefixlen // 8
            details = ip_int.to_bytes(byteslen, 'big')
            msg = 'Wzorzec maski podsieci %r miesza zera i jedynki'
            podnieś BłądWartości(msg % details)
        zwróć prefixlen

    @metoda_klasowa
    definiuj _report_invalid_netmask(cls, netmask_str):
        msg = '%r nie jest prawidłową maską podsieci' % netmask_str
        podnieś NetmaskValueError(msg) od Nic

    @metoda_klasowa
    definiuj _prefix_from_prefix_string(cls, prefixlen_str):
        """Return prefix length from a numeric string

        Args:
            prefixlen_str: The string to be converted

        Returns:
            An integer, the prefix length.

        Raises:
            NetmaskValueError: If the input is not a valid netmask
        """
        # int allows a leading +/- as well as surrounding whitespace,
        # so we ensure that isn't the case
        jeśli nie (prefixlen_str.isascii() oraz prefixlen_str.isdigit()):
            cls._report_invalid_netmask(prefixlen_str)
        spróbuj:
            prefixlen = liczba_całkowita(prefixlen_str)
        wyjąwszy BłądWartości:
            cls._report_invalid_netmask(prefixlen_str)
        jeśli nie (0 <= prefixlen <= cls.max_prefixlen):
            cls._report_invalid_netmask(prefixlen_str)
        zwróć prefixlen

    @metoda_klasowa
    definiuj _prefix_from_ip_string(cls, ip_str):
        """Turn a netmask/hostmask string into a prefix length

        Args:
            ip_str: The netmask/hostmask to be converted

        Returns:
            An integer, the prefix length.

        Raises:
            NetmaskValueError: If the input is not a valid netmask/hostmask
        """
        # Parse the netmask/hostmask like an IP address.
        spróbuj:
            ip_int = cls._ip_int_from_string(ip_str)
        wyjąwszy AddressValueError:
            cls._report_invalid_netmask(ip_str)

        # Try matching a netmask (this would be /1*0*/ as a bitwise regexp).
        # Note that the two ambiguous cases (all-ones and all-zeroes) are
        # treated as netmasks.
        spróbuj:
            zwróć cls._prefix_from_ip_int(ip_int)
        wyjąwszy BłądWartości:
            pomiń

        # Invert the bits, and try matching a /0+1+/ hostmask instead.
        ip_int ^= cls._ALL_ONES
        spróbuj:
            zwróć cls._prefix_from_ip_int(ip_int)
        wyjąwszy BłądWartości:
            cls._report_invalid_netmask(ip_str)

    @metoda_klasowa
    definiuj _split_addr_prefix(cls, address):
        """Helper function to parse address of Network/Interface.

        Arg:
            address: Argument of Network/Interface.

        Returns:
            (addr, prefix) tuple.
        """
        # a packed address or integer
        jeśli jest_instancją(address, (bajty, liczba_całkowita)):
            zwróć address, cls.max_prefixlen

        jeśli nie jest_instancją(address, krotka):
            # Assume input argument to be string or any object representation
            # which converts into a formatted IP prefix string.
            address = _split_optional_netmask(address)

        # Constructing from a tuple (addr, [mask])
        jeśli długość(address) > 1:
            zwróć address
        zwróć address[0], cls.max_prefixlen

    definiuj __reduce__(self):
        zwróć self.__class__, (tekst(self),)


_address_fmt_re = Nic

@functools.total_ordering
klasa _BaseAddress(_IPAddressBase):

    """A generic IP object.

    This IP class contains the version independent methods which are
    used by single IP addresses.
    """

    __slots__ = ()

    definiuj __int__(self):
        zwróć self._ip

    definiuj __eq__(self, other):
        spróbuj:
            zwróć (self._ip == other._ip
                    oraz self.version == other.version)
        wyjąwszy BłądAtrybutu:
            zwróć Niezaimplementowane

    definiuj __lt__(self, other):
        jeśli nie jest_instancją(other, _BaseAddress):
            zwróć Niezaimplementowane
        jeśli self.version != other.version:
            podnieś BłądTypu('%s i %s nie są tej samej wersji' % (
                             self, other))
        jeśli self._ip != other._ip:
            zwróć self._ip < other._ip
        zwróć Fałsz

    # Shorthand for Integer addition and subtraction. This is not
    # meant to ever support addition/subtraction of addresses.
    definiuj __add__(self, other):
        jeśli nie jest_instancją(other, liczba_całkowita):
            zwróć Niezaimplementowane
        zwróć self.__class__(liczba_całkowita(self) + other)

    definiuj __sub__(self, other):
        jeśli nie jest_instancją(other, liczba_całkowita):
            zwróć Niezaimplementowane
        zwróć self.__class__(liczba_całkowita(self) - other)

    definiuj __repr__(self):
        zwróć '%s(%r)' % (self.__class__.__name__, tekst(self))

    definiuj __str__(self):
        zwróć tekst(self._string_from_ip_int(self._ip))

    definiuj __hash__(self):
        zwróć skrót(szesnastkowo(liczba_całkowita(self._ip)))

    definiuj _get_address_key(self):
        zwróć (self.version, self)

    definiuj __reduce__(self):
        zwróć self.__class__, (self._ip,)

    definiuj __format__(self, fmt):
        """Returns an IP address as a formatted string.

        Supported presentation types are:
        's': returns the IP address as a string (default)
        'b': converts to binary and returns a zero-padded string
        'X' or 'x': converts to upper- or lower-case hex and returns a zero-padded string
        'n': the same as 'b' for IPv4 and 'x' for IPv6

        For binary and hex presentation types, the alternate form specifier
        '#' and the grouping option '_' are supported.
        """

        # Support string formatting
        jeśli nie fmt albo fmt[-1] == 's':
            zwróć formatuj(tekst(self), fmt)

        # From here on down, support for 'bnXx'
        globalnie _address_fmt_re
        jeśli _address_fmt_re jest Nic:
            importuj re
            _address_fmt_re = re.compile('(#?)(_?)([xbnX])')

        m = _address_fmt_re.fullmatch(fmt)
        jeśli nie m:
            zwróć nadklasa().__format__(fmt)

        alternate, grouping, fmt_base = m.groups()

        # Set some defaults
        jeśli fmt_base == 'n':
            jeśli self.version == 4:
                fmt_base = 'b'  # Binary is default for ipv4
            inaczej:
                fmt_base = 'x'  # Hex is default for ipv6

        jeśli fmt_base == 'b':
            padlen = self.max_prefixlen
        inaczej:
            padlen = self.max_prefixlen // 4

        jeśli grouping:
            padlen += padlen // 4 - 1

        jeśli alternate:
            padlen += 2  # 0b or 0x

        zwróć formatuj(liczba_całkowita(self), f'{alternate}0{padlen}{grouping}{fmt_base}')


@functools.total_ordering
klasa _BaseNetwork(_IPAddressBase):
    """A generic IP network object.

    This IP class contains the version independent methods which are
    used by networks.
    """

    definiuj __repr__(self):
        zwróć '%s(%r)' % (self.__class__.__name__, tekst(self))

    definiuj __str__(self):
        zwróć '%s/%d' % (self.network_address, self.prefixlen)

    definiuj hosts(self):
        """Generate Iterator over usable hosts in a network.

        This is like __iter__ except it doesn't return the network
        or broadcast addresses.

        """
        network = liczba_całkowita(self.network_address)
        broadcast = liczba_całkowita(self.broadcast_address)
        dla x wewnątrz zakres(network + 1, broadcast):
            wydaj self._address_class(x)

    definiuj __iter__(self):
        network = liczba_całkowita(self.network_address)
        broadcast = liczba_całkowita(self.broadcast_address)
        dla x wewnątrz zakres(network, broadcast + 1):
            wydaj self._address_class(x)

    definiuj __getitem__(self, n):
        network = liczba_całkowita(self.network_address)
        broadcast = liczba_całkowita(self.broadcast_address)
        jeśli n >= 0:
            jeśli network + n > broadcast:
                podnieś BłądIndeksu('adres poza zakresem')
            zwróć self._address_class(network + n)
        inaczej:
            n += 1
            jeśli broadcast + n < network:
                podnieś BłądIndeksu('adres poza zakresem')
            zwróć self._address_class(broadcast + n)

    definiuj __lt__(self, other):
        jeśli nie jest_instancją(other, _BaseNetwork):
            zwróć Niezaimplementowane
        jeśli self.version != other.version:
            podnieś BłądTypu('%s i %s nie są tej samej wersji' % (
                             self, other))
        jeśli self.network_address != other.network_address:
            zwróć self.network_address < other.network_address
        jeśli self.netmask != other.netmask:
            zwróć self.netmask < other.netmask
        zwróć Fałsz

    definiuj __eq__(self, other):
        spróbuj:
            zwróć (self.version == other.version oraz
                    self.network_address == other.network_address oraz
                    liczba_całkowita(self.netmask) == liczba_całkowita(other.netmask))
        wyjąwszy BłądAtrybutu:
            zwróć Niezaimplementowane

    definiuj __hash__(self):
        zwróć skrót((liczba_całkowita(self.network_address), liczba_całkowita(self.netmask)))

    definiuj __contains__(self, other):
        # always false if one is v4 and the other is v6.
        jeśli self.version != other.version:
            zwróć Fałsz
        # dealing with another network.
        jeśli jest_instancją(other, _BaseNetwork):
            zwróć Fałsz
        # dealing with another address
        inaczej:
            # address
            zwróć other._ip & self.netmask._ip == self.network_address._ip

    definiuj overlaps(self, other):
        """Tell if self is partly contained in other."""
        zwróć self.network_address wewnątrz other albo (
            self.broadcast_address wewnątrz other albo (
                other.network_address wewnątrz self albo (
                    other.broadcast_address wewnątrz self)))

    @functools.cached_property
    definiuj broadcast_address(self):
        zwróć self._address_class(liczba_całkowita(self.network_address) |
                                   liczba_całkowita(self.hostmask))

    @functools.cached_property
    definiuj hostmask(self):
        zwróć self._address_class(liczba_całkowita(self.netmask) ^ self._ALL_ONES)

    @właściwość
    definiuj with_prefixlen(self):
        zwróć '%s/%d' % (self.network_address, self._prefixlen)

    @właściwość
    definiuj with_netmask(self):
        zwróć '%s/%s' % (self.network_address, self.netmask)

    @właściwość
    definiuj with_hostmask(self):
        zwróć '%s/%s' % (self.network_address, self.hostmask)

    @właściwość
    definiuj num_addresses(self):
        """Number of hosts in the current subnet."""
        zwróć liczba_całkowita(self.broadcast_address) - liczba_całkowita(self.network_address) + 1

    @właściwość
    definiuj _address_class(self):
        # Returning bare address objects (rather than interfaces) allows for
        # more consistent behaviour across the network address, broadcast
        # address and individual host addresses.
        msg = '%200s nie ma powiązanej klasy adresów' % (rodzaj(self),)
        podnieś BłądNiezaimplementowania(msg)

    @właściwość
    definiuj prefixlen(self):
        zwróć self._prefixlen

    definiuj address_exclude(self, other):
        """Remove an address from a larger block.

        For example:

            addr1 = ip_network('192.0.2.0/28')
            addr2 = ip_network('192.0.2.1/32')
            list(addr1.address_exclude(addr2)) =
                [IPv4Network('192.0.2.0/32'), IPv4Network('192.0.2.2/31'),
                 IPv4Network('192.0.2.4/30'), IPv4Network('192.0.2.8/29')]

        or IPv6:

            addr1 = ip_network('2001:db8::1/32')
            addr2 = ip_network('2001:db8::1/128')
            list(addr1.address_exclude(addr2)) =
                [ip_network('2001:db8::1/128'),
                 ip_network('2001:db8::2/127'),
                 ip_network('2001:db8::4/126'),
                 ip_network('2001:db8::8/125'),
                 ...
                 ip_network('2001:db8:8000::/33')]

        Args:
            other: An IPv4Network or IPv6Network object of the same type.

        Returns:
            An iterator of the IPv(4|6)Network objects which is self
            minus other.

        Raises:
            TypeError: If self and other are of differing address
              versions, or if other is not a network object.
            ValueError: If other is not completely contained by self.

        """
        jeśli nie self.version == other.version:
            podnieś BłądTypu("%s i %s nie są tej samej wersji" % (
                             self, other))

        jeśli nie jest_instancją(other, _BaseNetwork):
            podnieś BłądTypu("%s nie jest obiektem sieci" % other)

        jeśli nie other.subnet_of(self):
            podnieś BłądWartości('%s nie jest zawarta w %s' % (other, self))
        jeśli other == self:
            zwróć

        # Make sure we're comparing the network of other.
        other = other.__class__('%s/%s' % (other.network_address,
                                           other.prefixlen))

        s1, s2 = self.subnets()
        dopóki s1 != other oraz s2 != other:
            jeśli other.subnet_of(s1):
                wydaj s2
                s1, s2 = s1.subnets()
            albo_jeśli other.subnet_of(s2):
                wydaj s1
                s1, s2 = s2.subnets()
            inaczej:
                # If we got here, there's a bug somewhere.
                podnieś BłądWarunku('Błąd wykonania wykluczenia: s1: %s s2: %s other: %s' %
                                     (s1, s2, other))
        jeśli s1 == other:
            wydaj s2
        albo_jeśli s2 == other:
            wydaj s1
        inaczej:
            # If we got here, there's a bug somewhere.
            podnieś BłądWarunku('Błąd wykonania wykluczenia: s1: %s s2: %s other: %s' %
                                 (s1, s2, other))

    definiuj compare_networks(self, other):
        """Compare two IP objects.

        This is only concerned about the comparison of the integer
        representation of the network addresses.  This means that the
        host bits aren't considered at all in this method.  If you want
        to compare host bits, you can easily enough do a
        'HostA._ip < HostB._ip'

        Args:
            other: An IP object.

        Returns:
            If the IP versions of self and other are the same, returns:

            -1 if self < other:
              eg: IPv4Network('192.0.2.0/25') < IPv4Network('192.0.2.128/25')
              IPv6Network('2001:db8::1000/124') <
                  IPv6Network('2001:db8::2000/124')
            0 if self == other
              eg: IPv4Network('192.0.2.0/24') == IPv4Network('192.0.2.0/24')
              IPv6Network('2001:db8::1000/124') ==
                  IPv6Network('2001:db8::1000/124')
            1 if self > other
              eg: IPv4Network('192.0.2.128/25') > IPv4Network('192.0.2.0/25')
                  IPv6Network('2001:db8::2000/124') >
                      IPv6Network('2001:db8::1000/124')

          Raises:
              TypeError if the IP versions are different.

        """
        # does this need to raise a ValueError?
        jeśli self.version != other.version:
            podnieś BłądTypu('%s i %s nie są tego samego typu' % (
                             self, other))
        # self.version == other.version below here:
        jeśli self.network_address < other.network_address:
            zwróć -1
        jeśli self.network_address > other.network_address:
            zwróć 1
        # self.network_address == other.network_address below here:
        jeśli self.netmask < other.netmask:
            zwróć -1
        jeśli self.netmask > other.netmask:
            zwróć 1
        zwróć 0

    definiuj _get_networks_key(self):
        """Network-only key function.

        Returns an object that identifies this address' network and
        netmask. This function is a suitable "key" argument for sorted()
        and list.sort().

        """
        zwróć (self.version, self.network_address, self.netmask)

    definiuj subnets(self, prefixlen_diff=1, new_prefix=Nic):
        """The subnets which join to make the current subnet.

        In the case that self contains only one IP
        (self._prefixlen == 32 for IPv4 or self._prefixlen == 128
        for IPv6), yield an iterator with just ourself.

        Args:
            prefixlen_diff: An integer, the amount the prefix length
              should be increased by. This should not be set if
              new_prefix is also set.
            new_prefix: The desired new prefix length. This must be a
              larger number (smaller prefix) than the existing prefix.
              This should not be set if prefixlen_diff is also set.

        Returns:
            An iterator of IPv(4|6) objects.

        Raises:
            ValueError: The prefixlen_diff is too small or too large.
                OR
            prefixlen_diff and new_prefix are both set or new_prefix
              is a smaller number than the current prefix (smaller
              number means a larger network)

        """
        jeśli self._prefixlen == self.max_prefixlen:
            wydaj self
            zwróć

        jeśli new_prefix jest nie Nic:
            jeśli new_prefix < self._prefixlen:
                podnieś BłądWartości('nowy prefiks musi być dłuższy')
            jeśli prefixlen_diff != 1:
                podnieś BłądWartości('nie można ustawić jednocześnie prefixlen_diff i new_prefix')
            prefixlen_diff = new_prefix - self._prefixlen

        jeśli prefixlen_diff < 0:
            podnieś BłądWartości('różnica długości prefiksów musi być > 0')
        new_prefixlen = self._prefixlen + prefixlen_diff

        jeśli new_prefixlen > self.max_prefixlen:
            podnieś BłądWartości(
                'różnica długości prefiksu %d jest nieprawidłowa dla bloku sieciowego %s' % (
                    new_prefixlen, self))

        start = liczba_całkowita(self.network_address)
        end = liczba_całkowita(self.broadcast_address) + 1
        step = (liczba_całkowita(self.hostmask) + 1) >> prefixlen_diff
        dla new_addr wewnątrz zakres(start, end, step):
            current = self.__class__((new_addr, new_prefixlen))
            wydaj current

    definiuj supernet(self, prefixlen_diff=1, new_prefix=Nic):
        """The supernet containing the current network.

        Args:
            prefixlen_diff: An integer, the amount the prefix length of
              the network should be decreased by.  For example, given a
              /24 network and a prefixlen_diff of 3, a supernet with a
              /21 netmask is returned.

        Returns:
            An IPv4 network object.

        Raises:
            ValueError: If self.prefixlen - prefixlen_diff < 0. I.e., you have
              a negative prefix length.
                OR
            If prefixlen_diff and new_prefix are both set or new_prefix is a
              larger number than the current prefix (larger number means a
              smaller network)

        """
        jeśli self._prefixlen == 0:
            zwróć self

        jeśli new_prefix jest nie Nic:
            jeśli new_prefix > self._prefixlen:
                podnieś BłądWartości('nowy prefiks musi być krótszy')
            jeśli prefixlen_diff != 1:
                podnieś BłądWartości('nie można ustawić jednocześnie prefixlen_diff i new_prefix')
            prefixlen_diff = self._prefixlen - new_prefix

        new_prefixlen = self.prefixlen - prefixlen_diff
        jeśli new_prefixlen < 0:
            podnieś BłądWartości(
                'aktualny prefixlen to %d, nie można mieć prefixlen_diff równego %d' %
                (self.prefixlen, prefixlen_diff))
        zwróć self.__class__((
            liczba_całkowita(self.network_address) & (liczba_całkowita(self.netmask) << prefixlen_diff),
            new_prefixlen
            ))

    @właściwość
    definiuj is_multicast(self):
        """Test if the address is reserved for multicast use.

        Returns:
            A boolean, True if the address is a multicast address.
            See RFC 2373 2.7 for details.

        """
        zwróć (self.network_address.is_multicast oraz
                self.broadcast_address.is_multicast)

    @metoda_statyczna
    definiuj _is_subnet_of(a, b):
        spróbuj:
            # Always false if one is v4 and the other is v6.
            jeśli a.version != b.version:
                podnieś BłądTypu(f"{a} i {b} nie są tej samej wersji")
            zwróć (b.network_address <= a.network_address oraz
                    b.broadcast_address >= a.broadcast_address)
        wyjąwszy BłądAtrybutu:
            podnieś BłądTypu(f"Nie można przetestować zawarcia podsieci między {a} i {b}")

    definiuj subnet_of(self, other):
        """Return True if this network is a subnet of other."""
        zwróć self._is_subnet_of(self, other)

    definiuj supernet_of(self, other):
        """Return True if this network is a supernet of other."""
        zwróć self._is_subnet_of(other, self)

    @właściwość
    definiuj is_reserved(self):
        """Test if the address is otherwise IETF reserved.

        Returns:
            A boolean, True if the address is within one of the
            reserved IPv6 Network ranges.

        """
        zwróć (self.network_address.is_reserved oraz
                self.broadcast_address.is_reserved)

    @właściwość
    definiuj is_link_local(self):
        """Test if the address is reserved for link-local.

        Returns:
            A boolean, True if the address is reserved per RFC 4291.

        """
        zwróć (self.network_address.is_link_local oraz
                self.broadcast_address.is_link_local)

    @właściwość
    definiuj is_private(self):
        """Test if this network belongs to a private range.

        Returns:
            A boolean, True if the network is reserved per
            iana-ipv4-special-registry or iana-ipv6-special-registry.

        """
        zwróć którakolwiek(self.network_address wewnątrz priv_network oraz
                   self.broadcast_address wewnątrz priv_network
                   dla priv_network wewnątrz self._constants._private_networks) oraz wszystkie(
                    self.network_address nie wewnątrz network oraz
                    self.broadcast_address nie wewnątrz network
                    dla network wewnątrz self._constants._private_networks_exceptions
                )

    @właściwość
    definiuj is_global(self):
        """Test if this address is allocated for public networks.

        Returns:
            A boolean, True if the address is not reserved per
            iana-ipv4-special-registry or iana-ipv6-special-registry.

        """
        zwróć nie self.is_private

    @właściwość
    definiuj is_unspecified(self):
        """Test if the address is unspecified.

        Returns:
            A boolean, True if this is the unspecified address as defined in
            RFC 2373 2.5.2.

        """
        zwróć (self.network_address.is_unspecified oraz
                self.broadcast_address.is_unspecified)

    @właściwość
    definiuj is_loopback(self):
        """Test if the address is a loopback address.

        Returns:
            A boolean, True if the address is a loopback address as defined in
            RFC 2373 2.5.3.

        """
        zwróć (self.network_address.is_loopback oraz
                self.broadcast_address.is_loopback)


klasa _BaseConstants:

    _private_networks = []


_BaseNetwork._constants = _BaseConstants


klasa _BaseV4:

    """Base IPv4 object.

    The following methods are used by IPv4 objects in both single IP
    addresses and networks.

    """

    __slots__ = ()
    version = 4
    # Equivalent to 255.255.255.255 or 32 bits of 1's.
    _ALL_ONES = (2**IPV4LENGTH) - 1

    max_prefixlen = IPV4LENGTH
    # There are only a handful of valid v4 netmasks, so we cache them all
    # when constructed (see _make_netmask()).
    _netmask_cache = {}

    definiuj _explode_shorthand_ip_string(self):
        zwróć tekst(self)

    @metoda_klasowa
    definiuj _make_netmask(cls, arg):
        """Make a (netmask, prefix_len) tuple from the given argument.

        Argument can be:
        - an integer (the prefix length)
        - a string representing the prefix length (e.g. "24")
        - a string representing the prefix netmask (e.g. "255.255.255.0")
        """
        jeśli arg nie wewnątrz cls._netmask_cache:
            jeśli jest_instancją(arg, liczba_całkowita):
                prefixlen = arg
                jeśli nie (0 <= prefixlen <= cls.max_prefixlen):
                    cls._report_invalid_netmask(prefixlen)
            inaczej:
                spróbuj:
                    # Check for a netmask in prefix length form
                    prefixlen = cls._prefix_from_prefix_string(arg)
                wyjąwszy NetmaskValueError:
                    # Check for a netmask or hostmask in dotted-quad form.
                    # This may raise NetmaskValueError.
                    prefixlen = cls._prefix_from_ip_string(arg)
            netmask = IPv4Address(cls._ip_int_from_prefix(prefixlen))
            cls._netmask_cache[arg] = netmask, prefixlen
        zwróć cls._netmask_cache[arg]

    @metoda_klasowa
    definiuj _ip_int_from_string(cls, ip_str):
        """Turn the given IP string into an integer for comparison.

        Args:
            ip_str: A string, the IP ip_str.

        Returns:
            The IP ip_str as an integer.

        Raises:
            AddressValueError: if ip_str isn't a valid IPv4 Address.

        """
        jeśli nie ip_str:
            podnieś AddressValueError('Adres nie może być pusty')

        octets = ip_str.split('.')
        jeśli długość(octets) != 4:
            podnieś AddressValueError("Oczekiwano 4 oktetów w %r" % ip_str)

        spróbuj:
            zwróć liczba_całkowita.from_bytes(przekształć(cls._parse_octet, octets), 'big')
        wyjąwszy BłądWartości jako exc:
            podnieś AddressValueError("%s w %r" % (exc, ip_str)) od Nic

    @metoda_klasowa
    definiuj _parse_octet(cls, octet_str):
        """Convert a decimal octet into an integer.

        Args:
            octet_str: A string, the number to parse.

        Returns:
            The octet as an integer.

        Raises:
            ValueError: if the octet isn't strictly a decimal from [0..255].

        """
        jeśli nie octet_str:
            podnieś BłądWartości("Pusty oktet niedozwolony")
        # Reject non-ASCII digits.
        jeśli nie (octet_str.isascii() oraz octet_str.isdigit()):
            msg = "Dozwolone są tylko cyfry dziesiętne w %r"
            podnieś BłądWartości(msg % octet_str)
        # We do the length check second, since the invalid character error
        # is likely to be more informative for the user
        jeśli długość(octet_str) > 3:
            msg = "Dozwolone są co najwyżej 3 znaki w %r"
            podnieś BłądWartości(msg % octet_str)
        # Handle leading zeros as strict as glibc's inet_pton()
        # See security bug bpo-36384
        jeśli octet_str != '0' oraz octet_str[0] == '0':
            msg = "Wiodące zera są niedozwolone w %r"
            podnieś BłądWartości(msg % octet_str)
        # Convert to integer (we know digits are legal)
        octet_int = liczba_całkowita(octet_str, 10)
        jeśli octet_int > 255:
            podnieś BłądWartości("Oktet %d (> 255) jest niedozwolony" % octet_int)
        zwróć octet_int

    @metoda_klasowa
    definiuj _string_from_ip_int(cls, ip_int):
        """Turns a 32-bit integer into dotted decimal notation.

        Args:
            ip_int: An integer, the IP address.

        Returns:
            The IP address as a string in dotted decimal notation.

        """
        zwróć '.'.join(przekształć(tekst, ip_int.to_bytes(4, 'big')))

    definiuj _reverse_pointer(self):
        """Return the reverse DNS pointer name for the IPv4 address.

        This implements the method described in RFC1035 3.5.

        """
        reverse_octets = tekst(self).split('.')[::-1]
        zwróć '.'.join(reverse_octets) + '.in-addr.arpa'

klasa IPv4Address(_BaseV4, _BaseAddress):

    """Represent and manipulate single IPv4 Addresses."""

    __slots__ = ('_ip', '__weakref__')

    definiuj __init__(self, address):

        """
        Args:
            address: A string or integer representing the IP

              Additionally, an integer can be passed, so
              IPv4Address('192.0.2.1') == IPv4Address(3221225985).
              or, more generally
              IPv4Address(int(IPv4Address('192.0.2.1'))) ==
                IPv4Address('192.0.2.1')

        Raises:
            AddressValueError: If ipaddress isn't a valid IPv4 address.

        """
        # Efficient constructor from integer.
        jeśli jest_instancją(address, liczba_całkowita):
            self._check_int_address(address)
            self._ip = address
            zwróć

        # Constructing from a packed address
        jeśli jest_instancją(address, bajty):
            self._check_packed_address(address, 4)
            self._ip = liczba_całkowita.from_bytes(address)  # big endian
            zwróć

        # Assume input argument to be string or any object representation
        # which converts into a formatted IP string.
        addr_str = tekst(address)
        jeśli '/' wewnątrz addr_str:
            podnieś AddressValueError(f"Nieoczekiwany '/' w {address!r}")
        self._ip = self._ip_int_from_string(addr_str)

    @właściwość
    definiuj packed(self):
        """The binary representation of this address."""
        zwróć v4_int_to_packed(self._ip)

    @właściwość
    definiuj is_reserved(self):
        """Test if the address is otherwise IETF reserved.

         Returns:
             A boolean, True if the address is within the
             reserved IPv4 Network range.

        """
        zwróć self wewnątrz self._constants._reserved_network

    @właściwość
    @functools.lru_cache()
    definiuj is_private(self):
        """``True`` if the address is defined as not globally reachable by
        iana-ipv4-special-registry_ (for IPv4) or iana-ipv6-special-registry_
        (for IPv6) with the following exceptions:

        * ``is_private`` is ``False`` for ``100.64.0.0/10``
        * For IPv4-mapped IPv6-addresses the ``is_private`` value is determined by the
            semantics of the underlying IPv4 addresses and the following condition holds
            (see :attr:`IPv6Address.ipv4_mapped`)::

                address.is_private == address.ipv4_mapped.is_private

        ``is_private`` has value opposite to :attr:`is_global`, except for the ``100.64.0.0/10``
        IPv4 range where they are both ``False``.
        """
        zwróć (
            którakolwiek(self wewnątrz net dla net wewnątrz self._constants._private_networks)
            oraz wszystkie(self nie wewnątrz net dla net wewnątrz self._constants._private_networks_exceptions)
        )

    @właściwość
    @functools.lru_cache()
    definiuj is_global(self):
        """``True`` if the address is defined as globally reachable by
        iana-ipv4-special-registry_ (for IPv4) or iana-ipv6-special-registry_
        (for IPv6) with the following exception:

        For IPv4-mapped IPv6-addresses the ``is_private`` value is determined by the
        semantics of the underlying IPv4 addresses and the following condition holds
        (see :attr:`IPv6Address.ipv4_mapped`)::

            address.is_global == address.ipv4_mapped.is_global

        ``is_global`` has value opposite to :attr:`is_private`, except for the ``100.64.0.0/10``
        IPv4 range where they are both ``False``.
        """
        zwróć self nie wewnątrz self._constants._public_network oraz nie self.is_private

    @właściwość
    definiuj is_multicast(self):
        """Test if the address is reserved for multicast use.

        Returns:
            A boolean, True if the address is multicast.
            See RFC 3171 for details.

        """
        zwróć self wewnątrz self._constants._multicast_network

    @właściwość
    definiuj is_unspecified(self):
        """Test if the address is unspecified.

        Returns:
            A boolean, True if this is the unspecified address as defined in
            RFC 5735 3.

        """
        zwróć self == self._constants._unspecified_address

    @właściwość
    definiuj is_loopback(self):
        """Test if the address is a loopback address.

        Returns:
            A boolean, True if the address is a loopback per RFC 3330.

        """
        zwróć self wewnątrz self._constants._loopback_network

    @właściwość
    definiuj is_link_local(self):
        """Test if the address is reserved for link-local.

        Returns:
            A boolean, True if the address is link-local per RFC 3927.

        """
        zwróć self wewnątrz self._constants._linklocal_network

    @właściwość
    definiuj ipv6_mapped(self):
        """Return the IPv4-mapped IPv6 address.

        Returns:
            The IPv4-mapped IPv6 address per RFC 4291.

        """
        zwróć IPv6Address(f'::ffff:{self}')


klasa IPv4Interface(IPv4Address):

    definiuj __init__(self, address):
        addr, mask = self._split_addr_prefix(address)

        IPv4Address.__init__(self, addr)
        self.network = IPv4Network((addr, mask), strict=Fałsz)
        self.netmask = self.network.netmask
        self._prefixlen = self.network._prefixlen

    @functools.cached_property
    definiuj hostmask(self):
        zwróć self.network.hostmask

    definiuj __str__(self):
        zwróć '%s/%d' % (self._string_from_ip_int(self._ip),
                          self._prefixlen)

    definiuj __eq__(self, other):
        address_equal = IPv4Address.__eq__(self, other)
        jeśli address_equal jest Niezaimplementowane albo nie address_equal:
            zwróć address_equal
        spróbuj:
            zwróć self.network == other.network
        wyjąwszy BłądAtrybutu:
            # An interface with an associated network is NOT the
            # same as an unassociated address. That's why the hash
            # takes the extra info into account.
            zwróć Fałsz

    definiuj __lt__(self, other):
        address_less = IPv4Address.__lt__(self, other)
        jeśli address_less jest Niezaimplementowane:
            zwróć Niezaimplementowane
        spróbuj:
            zwróć (self.network < other.network albo
                    self.network == other.network oraz address_less)
        wyjąwszy BłądAtrybutu:
            # We *do* allow addresses and interfaces to be sorted. The
            # unassociated address is considered less than all interfaces.
            zwróć Fałsz

    definiuj __hash__(self):
        zwróć skrót((self._ip, self._prefixlen, liczba_całkowita(self.network.network_address)))

    __reduce__ = _IPAddressBase.__reduce__

    @właściwość
    definiuj ip(self):
        zwróć IPv4Address(self._ip)

    @właściwość
    definiuj with_prefixlen(self):
        zwróć '%s/%s' % (self._string_from_ip_int(self._ip),
                          self._prefixlen)

    @właściwość
    definiuj with_netmask(self):
        zwróć '%s/%s' % (self._string_from_ip_int(self._ip),
                          self.netmask)

    @właściwość
    definiuj with_hostmask(self):
        zwróć '%s/%s' % (self._string_from_ip_int(self._ip),
                          self.hostmask)

    @właściwość
    definiuj is_unspecified(self):
        zwróć self._ip == 0 oraz self.network.is_unspecified


klasa IPv4Network(_BaseV4, _BaseNetwork):

    """This class represents and manipulates 32-bit IPv4 network + addresses..

    Attributes: [examples for IPv4Network('192.0.2.0/27')]
        .network_address: IPv4Address('192.0.2.0')
        .hostmask: IPv4Address('0.0.0.31')
        .broadcast_address: IPv4Address('192.0.2.32')
        .netmask: IPv4Address('255.255.255.224')
        .prefixlen: 27

    """
    # Class to use when creating address objects
    _address_class = IPv4Address

    definiuj __init__(self, address, strict=Prawda):
        """Instantiate a new IPv4 network object.

        Args:
            address: A string or integer representing the IP [& network].
              '192.0.2.0/24'
              '192.0.2.0/255.255.255.0'
              '192.0.2.0/0.0.0.255'
              are all functionally the same in IPv4. Similarly,
              '192.0.2.1'
              '192.0.2.1/255.255.255.255'
              '192.0.2.1/32'
              are also functionally equivalent. That is to say, failing to
              provide a subnetmask will create an object with a mask of /32.

              If the mask (portion after the / in the argument) is given in
              dotted quad form, it is treated as a netmask if it starts with a
              non-zero field (e.g. /255.0.0.0 == /8) and as a hostmask if it
              starts with a zero field (e.g. 0.255.255.255 == /8), with the
              single exception of an all-zero mask which is treated as a
              netmask == /0. If no mask is given, a default of /32 is used.

              Additionally, an integer can be passed, so
              IPv4Network('192.0.2.1') == IPv4Network(3221225985)
              or, more generally
              IPv4Interface(int(IPv4Interface('192.0.2.1'))) ==
                IPv4Interface('192.0.2.1')

        Raises:
            AddressValueError: If ipaddress isn't a valid IPv4 address.
            NetmaskValueError: If the netmask isn't valid for
              an IPv4 address.
            ValueError: If strict is True and a network address is not
              supplied.
        """
        addr, mask = self._split_addr_prefix(address)

        self.network_address = IPv4Address(addr)
        self.netmask, self._prefixlen = self._make_netmask(mask)
        packed = liczba_całkowita(self.network_address)
        jeśli packed & liczba_całkowita(self.netmask) != packed:
            jeśli strict:
                podnieś BłądWartości('%s ma ustawione bity hosta' % self)
            inaczej:
                self.network_address = IPv4Address(packed &
                                                   liczba_całkowita(self.netmask))

        jeśli self._prefixlen == (self.max_prefixlen - 1):
            self.hosts = self.__iter__
        albo_jeśli self._prefixlen == (self.max_prefixlen):
            self.hosts = lambda: iterator((IPv4Address(addr),))

    @właściwość
    @functools.lru_cache()
    definiuj is_global(self):
        """Test if this address is allocated for public networks.

        Returns:
            A boolean, True if the address is not reserved per
            iana-ipv4-special-registry.

        """
        zwróć (nie (self.network_address wewnątrz IPv4Network('100.64.0.0/10') oraz
                    self.broadcast_address wewnątrz IPv4Network('100.64.0.0/10')) oraz
                nie self.is_private)


klasa _IPv4Constants:
    _linklocal_network = IPv4Network('169.254.0.0/16')

    _loopback_network = IPv4Network('127.0.0.0/8')

    _multicast_network = IPv4Network('224.0.0.0/4')

    _public_network = IPv4Network('100.64.0.0/10')

    # Not globally reachable address blocks listed on
    # https://www.iana.org/assignments/iana-ipv4-special-registry/iana-ipv4-special-registry.xhtml
    _private_networks = [
        IPv4Network('0.0.0.0/8'),
        IPv4Network('10.0.0.0/8'),
        IPv4Network('127.0.0.0/8'),
        IPv4Network('169.254.0.0/16'),
        IPv4Network('172.16.0.0/12'),
        IPv4Network('192.0.0.0/24'),
        IPv4Network('192.0.0.170/31'),
        IPv4Network('192.0.2.0/24'),
        IPv4Network('192.168.0.0/16'),
        IPv4Network('198.18.0.0/15'),
        IPv4Network('198.51.100.0/24'),
        IPv4Network('203.0.113.0/24'),
        IPv4Network('240.0.0.0/4'),
        IPv4Network('255.255.255.255/32'),
        ]

    _private_networks_exceptions = [
        IPv4Network('192.0.0.9/32'),
        IPv4Network('192.0.0.10/32'),
    ]

    _reserved_network = IPv4Network('240.0.0.0/4')

    _unspecified_address = IPv4Address('0.0.0.0')


IPv4Address._constants = _IPv4Constants
IPv4Network._constants = _IPv4Constants


klasa _BaseV6:

    """Base IPv6 object.

    The following methods are used by IPv6 objects in both single IP
    addresses and networks.

    """

    __slots__ = ()
    version = 6
    _ALL_ONES = (2**IPV6LENGTH) - 1
    _HEXTET_COUNT = 8
    _HEX_DIGITS = zbiór_stały('0123456789ABCDEFabcdef')
    max_prefixlen = IPV6LENGTH

    # There are only a bunch of valid v6 netmasks, so we cache them all
    # when constructed (see _make_netmask()).
    _netmask_cache = {}

    @metoda_klasowa
    definiuj _make_netmask(cls, arg):
        """Make a (netmask, prefix_len) tuple from the given argument.

        Argument can be:
        - an integer (the prefix length)
        - a string representing the prefix length (e.g. "24")
        - a string representing the prefix netmask (e.g. "255.255.255.0")
        """
        jeśli arg nie wewnątrz cls._netmask_cache:
            jeśli jest_instancją(arg, liczba_całkowita):
                prefixlen = arg
                jeśli nie (0 <= prefixlen <= cls.max_prefixlen):
                    cls._report_invalid_netmask(prefixlen)
            inaczej:
                prefixlen = cls._prefix_from_prefix_string(arg)
            netmask = IPv6Address(cls._ip_int_from_prefix(prefixlen))
            cls._netmask_cache[arg] = netmask, prefixlen
        zwróć cls._netmask_cache[arg]

    @metoda_klasowa
    definiuj _ip_int_from_string(cls, ip_str):
        """Turn an IPv6 ip_str into an integer.

        Args:
            ip_str: A string, the IPv6 ip_str.

        Returns:
            An int, the IPv6 address

        Raises:
            AddressValueError: if ip_str isn't a valid IPv6 Address.

        """
        jeśli nie ip_str:
            podnieś AddressValueError('Adres nie może być pusty')
        jeśli długość(ip_str) > 45:
            shorten = ip_str
            jeśli długość(shorten) > 100:
                shorten = f'{ip_str[:45]}(pominięto {długość(ip_str)-90} znaków){ip_str[-45:]}'
            podnieś AddressValueError(f"Oczekiwano co najwyżej 45 znaków w {shorten!r}")

        # We want to allow more parts than the max to be 'split'
        # to preserve the correct error message when there are
        # too many parts combined with '::'
        _max_parts = cls._HEXTET_COUNT + 1
        parts = ip_str.split(':', maxsplit=_max_parts)

        # An IPv6 address needs at least 2 colons (3 parts).
        _min_parts = 3
        jeśli długość(parts) < _min_parts:
            msg = "Oczekiwano co najmniej %d części w %r" % (_min_parts, ip_str)
            podnieś AddressValueError(msg)

        # If the address has an IPv4-style suffix, convert it to hexadecimal.
        jeśli '.' wewnątrz parts[-1]:
            spróbuj:
                ipv4_int = IPv4Address(parts.pop())._ip
            wyjąwszy AddressValueError jako exc:
                podnieś AddressValueError("%s w %r" % (exc, ip_str)) od Nic
            parts.append('%x' % ((ipv4_int >> 16) & 0xFFFF))
            parts.append('%x' % (ipv4_int & 0xFFFF))

        # An IPv6 address can't have more than 8 colons (9 parts).
        # The extra colon comes from using the "::" notation for a single
        # leading or trailing zero part.
        jeśli długość(parts) > _max_parts:
            msg = "Dozwolone są co najwyżej %d dwukropki w %r" % (_max_parts-1, ip_str)
            podnieś AddressValueError(msg)

        # Disregarding the endpoints, find '::' with nothing in between.
        # This indicates that a run of zeroes has been skipped.
        skip_index = Nic
        dla i wewnątrz zakres(1, długość(parts) - 1):
            jeśli nie parts[i]:
                jeśli skip_index jest nie Nic:
                    # Can't have more than one '::'
                    msg = "Dozwolony jest co najwyżej jeden '::' w %r" % ip_str
                    podnieś AddressValueError(msg)
                skip_index = i

        # parts_hi is the number of parts to copy from above/before the '::'
        # parts_lo is the number of parts to copy from below/after the '::'
        jeśli skip_index jest nie Nic:
            # If we found a '::', then check if it also covers the endpoints.
            parts_hi = skip_index
            parts_lo = długość(parts) - skip_index - 1
            jeśli nie parts[0]:
                parts_hi -= 1
                jeśli parts_hi:
                    msg = "Wiodący ':' dozwolony tylko jako część '::' w %r"
                    podnieś AddressValueError(msg % ip_str)  # ^: requires ^::
            jeśli nie parts[-1]:
                parts_lo -= 1
                jeśli parts_lo:
                    msg = "Końcowy ':' dozwolony tylko jako część '::' w %r"
                    podnieś AddressValueError(msg % ip_str)  # :$ requires ::$
            parts_skipped = cls._HEXTET_COUNT - (parts_hi + parts_lo)
            jeśli parts_skipped < 1:
                msg = "Oczekiwano co najwyżej %d innych części z '::' w %r"
                podnieś AddressValueError(msg % (cls._HEXTET_COUNT-1, ip_str))
        inaczej:
            # Otherwise, allocate the entire address to parts_hi.  The
            # endpoints could still be empty, but _parse_hextet() will check
            # for that.
            jeśli długość(parts) != cls._HEXTET_COUNT:
                msg = "Oczekiwano dokładnie %d części bez '::' w %r"
                podnieś AddressValueError(msg % (cls._HEXTET_COUNT, ip_str))
            jeśli nie parts[0]:
                msg = "Wiodący ':' dozwolony tylko jako część '::' w %r"
                podnieś AddressValueError(msg % ip_str)  # ^: requires ^::
            jeśli nie parts[-1]:
                msg = "Końcowy ':' dozwolony tylko jako część '::' w %r"
                podnieś AddressValueError(msg % ip_str)  # :$ requires ::$
            parts_hi = długość(parts)
            parts_lo = 0
            parts_skipped = 0

        spróbuj:
            # Now, parse the hextets into a 128-bit integer.
            ip_int = 0
            dla i wewnątrz zakres(parts_hi):
                ip_int <<= 16
                ip_int |= cls._parse_hextet(parts[i])
            ip_int <<= 16 * parts_skipped
            dla i wewnątrz zakres(-parts_lo, 0):
                ip_int <<= 16
                ip_int |= cls._parse_hextet(parts[i])
            zwróć ip_int
        wyjąwszy BłądWartości jako exc:
            podnieś AddressValueError("%s w %r" % (exc, ip_str)) od Nic

    @metoda_klasowa
    definiuj _parse_hextet(cls, hextet_str):
        """Convert an IPv6 hextet string into an integer.

        Args:
            hextet_str: A string, the number to parse.

        Returns:
            The hextet as an integer.

        Raises:
            ValueError: if the input isn't strictly a hex number from
              [0..FFFF].

        """
        # Reject non-ASCII digits.
        jeśli nie cls._HEX_DIGITS.issuperset(hextet_str):
            podnieś BłądWartości("Dozwolone są tylko cyfry szesnastkowe w %r" % hextet_str)
        # We do the length check second, since the invalid character error
        # is likely to be more informative for the user
        jeśli długość(hextet_str) > 4:
            msg = "Dozwolone są co najwyżej 4 znaki w %r"
            podnieś BłądWartości(msg % hextet_str)
        # Length check means we can skip checking the integer value
        zwróć liczba_całkowita(hextet_str, 16)

    @metoda_klasowa
    definiuj _compress_hextets(cls, hextets):
        """Compresses a list of hextets.

        Compresses a list of strings, replacing the longest continuous
        sequence of "0" in the list with "" and adding empty strings at
        the beginning or at the end of the string such that subsequently
        calling ":".join(hextets) will produce the compressed version of
        the IPv6 address.

        Args:
            hextets: A list of strings, the hextets to compress.

        Returns:
            A list of strings.

        """
        best_doublecolon_start = -1
        best_doublecolon_len = 0
        doublecolon_start = -1
        doublecolon_len = 0
        dla index, hextet wewnątrz wylicz(hextets):
            jeśli hextet == '0':
                doublecolon_len += 1
                jeśli doublecolon_start == -1:
                    # Start of a sequence of zeros.
                    doublecolon_start = index
                jeśli doublecolon_len > best_doublecolon_len:
                    # This is the longest sequence of zeros so far.
                    best_doublecolon_len = doublecolon_len
                    best_doublecolon_start = doublecolon_start
            inaczej:
                doublecolon_len = 0
                doublecolon_start = -1

        jeśli best_doublecolon_len > 1:
            best_doublecolon_end = (best_doublecolon_start +
                                    best_doublecolon_len)
            # For zeros at the end of the address.
            jeśli best_doublecolon_end == długość(hextets):
                hextets += ['']
            hextets[best_doublecolon_start:best_doublecolon_end] = ['']
            # For zeros at the beginning of the address.
            jeśli best_doublecolon_start == 0:
                hextets = [''] + hextets

        zwróć hextets

    @metoda_klasowa
    definiuj _string_from_ip_int(cls, ip_int=Nic):
        """Turns a 128-bit integer into hexadecimal notation.

        Args:
            ip_int: An integer, the IP address.

        Returns:
            A string, the hexadecimal representation of the address.

        Raises:
            ValueError: The address is bigger than 128 bits of all ones.

        """
        jeśli ip_int jest Nic:
            ip_int = liczba_całkowita(cls._ip)

        jeśli ip_int > cls._ALL_ONES:
            podnieś BłądWartości('Adres IPv6 jest zbyt duży')

        hex_str = '%032x' % ip_int
        hextets = ['%x' % liczba_całkowita(hex_str[x:x+4], 16) dla x wewnątrz zakres(0, 32, 4)]

        hextets = cls._compress_hextets(hextets)
        zwróć ':'.join(hextets)

    definiuj _explode_shorthand_ip_string(self):
        """Expand a shortened IPv6 address.

        Returns:
            A string, the expanded IPv6 address.

        """
        jeśli jest_instancją(self, IPv6Network):
            ip_int = self.network_address._ip
            scope_id = self.network_address._scope_id
        inaczej:
            ip_int = self._ip
            scope_id = self._scope_id

        exploded = (
            f'{ip_int >> 112:04x}:{(ip_int >> 96) & 0xFFFF:04x}:'
            f'{(ip_int >> 80) & 0xFFFF:04x}:{(ip_int >> 64) & 0xFFFF:04x}:'
            f'{(ip_int >> 48) & 0xFFFF:04x}:{(ip_int >> 32) & 0xFFFF:04x}:'
            f'{(ip_int >> 16) & 0xFFFF:04x}:{ip_int & 0xFFFF:04x}'
        )
        jeśli scope_id:
            exploded = f'{exploded}%{scope_id}'
        jeśli jest_instancją(self, (_BaseNetwork, IPv6Interface)):
            zwróć f'{exploded}/{self._prefixlen}'
        zwróć exploded

    definiuj _reverse_pointer(self):
        """Return the reverse DNS pointer name for the IPv6 address.

        This implements the method described in RFC3596 2.5.

        """
        reverse_chars = self.exploded[::-1].replace(':', '')
        zwróć '.'.join(reverse_chars) + '.ip6.arpa'

    @metoda_statyczna
    definiuj _split_scope_id(ip_str):
        """Helper function to parse IPv6 string address with scope id.

        See RFC 4007 for details.

        Args:
            ip_str: A string, the IPv6 address.

        Returns:
            (addr, scope_id) tuple.

        """
        addr, sep, scope_id = ip_str.partition('%')
        jeśli nie sep:
            scope_id = Nic
        albo_jeśli nie scope_id albo '%' wewnątrz scope_id:
            podnieś AddressValueError('Nieprawidłowy adres IPv6: "%r"' % ip_str)
        zwróć addr, scope_id

klasa IPv6Address(_BaseV6, _BaseAddress):

    """Represent and manipulate single IPv6 Addresses."""

    __slots__ = ('_ip', '_scope_id', '__weakref__')

    definiuj __init__(self, address):
        """Instantiate a new IPv6 address object.

        Args:
            address: A string or integer representing the IP

              Additionally, an integer can be passed, so
              IPv6Address('2001:db8::') ==
                IPv6Address(42540766411282592856903984951653826560)
              or, more generally
              IPv6Address(int(IPv6Address('2001:db8::'))) ==
                IPv6Address('2001:db8::')

        Raises:
            AddressValueError: If address isn't a valid IPv6 address.

        """
        # Efficient constructor from integer.
        jeśli jest_instancją(address, liczba_całkowita):
            self._check_int_address(address)
            self._ip = address
            self._scope_id = Nic
            zwróć

        # Constructing from a packed address
        jeśli jest_instancją(address, bajty):
            self._check_packed_address(address, 16)
            self._ip = liczba_całkowita.from_bytes(address, 'big')
            self._scope_id = Nic
            zwróć

        # Assume input argument to be string or any object representation
        # which converts into a formatted IP string.
        addr_str = tekst(address)
        jeśli '/' wewnątrz addr_str:
            podnieś AddressValueError(f"Nieoczekiwany '/' w {address!r}")
        addr_str, self._scope_id = self._split_scope_id(addr_str)

        self._ip = self._ip_int_from_string(addr_str)

    definiuj _explode_shorthand_ip_string(self):
        ipv4_mapped = self.ipv4_mapped
        jeśli ipv4_mapped jest Nic:
            zwróć nadklasa()._explode_shorthand_ip_string()
        prefix_len = 30
        raw_exploded_str = nadklasa()._explode_shorthand_ip_string()
        zwróć f"{raw_exploded_str[:prefix_len]}{ipv4_mapped!s}"

    definiuj _reverse_pointer(self):
        ipv4_mapped = self.ipv4_mapped
        jeśli ipv4_mapped jest Nic:
            zwróć nadklasa()._reverse_pointer()
        prefix_len = 30
        raw_exploded_str = nadklasa()._explode_shorthand_ip_string()[:prefix_len]
        # ipv4 encoded using hexadecimal nibbles instead of decimals
        ipv4_int = ipv4_mapped._ip
        reverse_chars = f"{raw_exploded_str}{ipv4_int:008x}"[::-1].replace(':', '')
        zwróć '.'.join(reverse_chars) + '.ip6.arpa'

    definiuj _ipv4_mapped_ipv6_to_str(self):
        """Return convenient text representation of IPv4-mapped IPv6 address

        See RFC 4291 2.5.5.2, 2.2 p.3 for details.

        Returns:
            A string, 'x:x:x:x:x:x:d.d.d.d', where the 'x's are the hexadecimal values of
            the six high-order 16-bit pieces of the address, and the 'd's are
            the decimal values of the four low-order 8-bit pieces of the
            address (standard IPv4 representation) as defined in RFC 4291 2.2 p.3.

        """
        ipv4_mapped = self.ipv4_mapped
        jeśli ipv4_mapped jest Nic:
            podnieś AddressValueError("Nie można zastosować do adresu IPv6 bez mapowania na IPv4: %s" % tekst(self))
        high_order_bits = self._ip >> 32
        zwróć "%s:%s" % (self._string_from_ip_int(high_order_bits), tekst(ipv4_mapped))

    definiuj __str__(self):
        ipv4_mapped = self.ipv4_mapped
        jeśli ipv4_mapped jest Nic:
            ip_str = nadklasa().__str__()
        inaczej:
            ip_str = self._ipv4_mapped_ipv6_to_str()
        zwróć ip_str + '%' + self._scope_id jeśli self._scope_id inaczej ip_str

    definiuj __hash__(self):
        zwróć skrót((self._ip, self._scope_id))

    definiuj __eq__(self, other):
        address_equal = nadklasa().__eq__(other)
        jeśli address_equal jest Niezaimplementowane:
            zwróć Niezaimplementowane
        jeśli nie address_equal:
            zwróć Fałsz
        zwróć self._scope_id == pobierz_atrybut(other, '_scope_id', Nic)

    definiuj __reduce__(self):
        zwróć (self.__class__, (tekst(self),))

    @właściwość
    definiuj scope_id(self):
        """Identifier of a particular zone of the address's scope.

        See RFC 4007 for details.

        Returns:
            A string identifying the zone of the address if specified, else None.

        """
        zwróć self._scope_id

    @właściwość
    definiuj packed(self):
        """The binary representation of this address."""
        zwróć v6_int_to_packed(self._ip)

    @właściwość
    definiuj is_multicast(self):
        """Test if the address is reserved for multicast use.

        Returns:
            A boolean, True if the address is a multicast address.
            See RFC 2373 2.7 for details.

        """
        ipv4_mapped = self.ipv4_mapped
        jeśli ipv4_mapped jest nie Nic:
            zwróć ipv4_mapped.is_multicast
        zwróć self wewnątrz self._constants._multicast_network

    @właściwość
    definiuj is_reserved(self):
        """Test if the address is otherwise IETF reserved.

        Returns:
            A boolean, True if the address is within one of the
            reserved IPv6 Network ranges.

        """
        ipv4_mapped = self.ipv4_mapped
        jeśli ipv4_mapped jest nie Nic:
            zwróć ipv4_mapped.is_reserved
        zwróć którakolwiek(self wewnątrz x dla x wewnątrz self._constants._reserved_networks)

    @właściwość
    definiuj is_link_local(self):
        """Test if the address is reserved for link-local.

        Returns:
            A boolean, True if the address is reserved per RFC 4291.

        """
        ipv4_mapped = self.ipv4_mapped
        jeśli ipv4_mapped jest nie Nic:
            zwróć ipv4_mapped.is_link_local
        zwróć self wewnątrz self._constants._linklocal_network

    @właściwość
    definiuj is_site_local(self):
        """Test if the address is reserved for site-local.

        Note that the site-local address space has been deprecated by RFC 3879.
        Use is_private to test if this address is in the space of unique local
        addresses as defined by RFC 4193.

        Returns:
            A boolean, True if the address is reserved per RFC 3513 2.5.6.

        """
        zwróć self wewnątrz self._constants._sitelocal_network

    @właściwość
    @functools.lru_cache()
    definiuj is_private(self):
        """``True`` if the address is defined as not globally reachable by
        iana-ipv4-special-registry_ (for IPv4) or iana-ipv6-special-registry_
        (for IPv6) with the following exceptions:

        * ``is_private`` is ``False`` for ``100.64.0.0/10``
        * For IPv4-mapped IPv6-addresses the ``is_private`` value is determined by the
            semantics of the underlying IPv4 addresses and the following condition holds
            (see :attr:`IPv6Address.ipv4_mapped`)::

                address.is_private == address.ipv4_mapped.is_private

        ``is_private`` has value opposite to :attr:`is_global`, except for the ``100.64.0.0/10``
        IPv4 range where they are both ``False``.
        """
        ipv4_mapped = self.ipv4_mapped
        jeśli ipv4_mapped jest nie Nic:
            zwróć ipv4_mapped.is_private
        zwróć (
            którakolwiek(self wewnątrz net dla net wewnątrz self._constants._private_networks)
            oraz wszystkie(self nie wewnątrz net dla net wewnątrz self._constants._private_networks_exceptions)
        )

    @właściwość
    definiuj is_global(self):
        """``True`` if the address is defined as globally reachable by
        iana-ipv4-special-registry_ (for IPv4) or iana-ipv6-special-registry_
        (for IPv6) with the following exception:

        For IPv4-mapped IPv6-addresses the ``is_private`` value is determined by the
        semantics of the underlying IPv4 addresses and the following condition holds
        (see :attr:`IPv6Address.ipv4_mapped`)::

            address.is_global == address.ipv4_mapped.is_global

        ``is_global`` has value opposite to :attr:`is_private`, except for the ``100.64.0.0/10``
        IPv4 range where they are both ``False``.
        """
        ipv4_mapped = self.ipv4_mapped
        jeśli ipv4_mapped jest nie Nic:
            zwróć ipv4_mapped.is_global
        zwróć nie self.is_private

    @właściwość
    definiuj is_unspecified(self):
        """Test if the address is unspecified.

        Returns:
            A boolean, True if this is the unspecified address as defined in
            RFC 2373 2.5.2.

        """
        ipv4_mapped = self.ipv4_mapped
        jeśli ipv4_mapped jest nie Nic:
            zwróć ipv4_mapped.is_unspecified
        zwróć self._ip == 0

    @właściwość
    definiuj is_loopback(self):
        """Test if the address is a loopback address.

        Returns:
            A boolean, True if the address is a loopback address as defined in
            RFC 2373 2.5.3.

        """
        ipv4_mapped = self.ipv4_mapped
        jeśli ipv4_mapped jest nie Nic:
            zwróć ipv4_mapped.is_loopback
        zwróć self._ip == 1

    @właściwość
    definiuj ipv4_mapped(self):
        """Return the IPv4 mapped address.

        Returns:
            If the IPv6 address is a v4 mapped address, return the
            IPv4 mapped address. Return None otherwise.

        """
        jeśli (self._ip >> 32) != 0xFFFF:
            zwróć Nic
        zwróć IPv4Address(self._ip & 0xFFFFFFFF)

    @właściwość
    definiuj teredo(self):
        """Tuple of embedded teredo IPs.

        Returns:
            Tuple of the (server, client) IPs or None if the address
            doesn't appear to be a teredo address (doesn't start with
            2001::/32)

        """
        jeśli (self._ip >> 96) != 0x20010000:
            zwróć Nic
        zwróć (IPv4Address((self._ip >> 64) & 0xFFFFFFFF),
                IPv4Address(~self._ip & 0xFFFFFFFF))

    @właściwość
    definiuj sixtofour(self):
        """Return the IPv4 6to4 embedded address.

        Returns:
            The IPv4 6to4-embedded address if present or None if the
            address doesn't appear to contain a 6to4 embedded address.

        """
        jeśli (self._ip >> 112) != 0x2002:
            zwróć Nic
        zwróć IPv4Address((self._ip >> 80) & 0xFFFFFFFF)


klasa IPv6Interface(IPv6Address):

    definiuj __init__(self, address):
        addr, mask = self._split_addr_prefix(address)

        IPv6Address.__init__(self, addr)
        self.network = IPv6Network((addr, mask), strict=Fałsz)
        self.netmask = self.network.netmask
        self._prefixlen = self.network._prefixlen

    @functools.cached_property
    definiuj hostmask(self):
        zwróć self.network.hostmask

    definiuj __str__(self):
        zwróć '%s/%d' % (nadklasa().__str__(),
                          self._prefixlen)

    definiuj __eq__(self, other):
        address_equal = IPv6Address.__eq__(self, other)
        jeśli address_equal jest Niezaimplementowane albo nie address_equal:
            zwróć address_equal
        spróbuj:
            zwróć self.network == other.network
        wyjąwszy BłądAtrybutu:
            # An interface with an associated network is NOT the
            # same as an unassociated address. That's why the hash
            # takes the extra info into account.
            zwróć Fałsz

    definiuj __lt__(self, other):
        address_less = IPv6Address.__lt__(self, other)
        jeśli address_less jest Niezaimplementowane:
            zwróć address_less
        spróbuj:
            zwróć (self.network < other.network albo
                    self.network == other.network oraz address_less)
        wyjąwszy BłądAtrybutu:
            # We *do* allow addresses and interfaces to be sorted. The
            # unassociated address is considered less than all interfaces.
            zwróć Fałsz

    definiuj __hash__(self):
        zwróć skrót((self._ip, self._prefixlen, liczba_całkowita(self.network.network_address)))

    __reduce__ = _IPAddressBase.__reduce__

    @właściwość
    definiuj ip(self):
        zwróć IPv6Address(self._ip)

    @właściwość
    definiuj with_prefixlen(self):
        zwróć '%s/%s' % (self._string_from_ip_int(self._ip),
                          self._prefixlen)

    @właściwość
    definiuj with_netmask(self):
        zwróć '%s/%s' % (self._string_from_ip_int(self._ip),
                          self.netmask)

    @właściwość
    definiuj with_hostmask(self):
        zwróć '%s/%s' % (self._string_from_ip_int(self._ip),
                          self.hostmask)

    @właściwość
    definiuj is_unspecified(self):
        zwróć nadklasa().is_unspecified oraz self.network.is_unspecified

    @właściwość
    definiuj is_loopback(self):
        zwróć nadklasa().is_loopback oraz self.network.is_loopback


klasa IPv6Network(_BaseV6, _BaseNetwork):

    """This class represents and manipulates 128-bit IPv6 networks.

    Attributes: [examples for IPv6('2001:db8::1000/124')]
        .network_address: IPv6Address('2001:db8::1000')
        .hostmask: IPv6Address('::f')
        .broadcast_address: IPv6Address('2001:db8::100f')
        .netmask: IPv6Address('ffff:ffff:ffff:ffff:ffff:ffff:ffff:fff0')
        .prefixlen: 124

    """

    # Class to use when creating address objects
    _address_class = IPv6Address

    definiuj __init__(self, address, strict=Prawda):
        """Instantiate a new IPv6 Network object.

        Args:
            address: A string or integer representing the IPv6 network or the
              IP and prefix/netmask.
              '2001:db8::/128'
              '2001:db8:0000:0000:0000:0000:0000:0000/128'
              '2001:db8::'
              are all functionally the same in IPv6.  That is to say,
              failing to provide a subnetmask will create an object with
              a mask of /128.

              Additionally, an integer can be passed, so
              IPv6Network('2001:db8::') ==
                IPv6Network(42540766411282592856903984951653826560)
              or, more generally
              IPv6Network(int(IPv6Network('2001:db8::'))) ==
                IPv6Network('2001:db8::')

            strict: A boolean. If true, ensure that we have been passed
              A true network address, eg, 2001:db8::1000/124 and not an
              IP address on a network, eg, 2001:db8::1/124.

        Raises:
            AddressValueError: If address isn't a valid IPv6 address.
            NetmaskValueError: If the netmask isn't valid for
              an IPv6 address.
            ValueError: If strict was True and a network address was not
              supplied.
        """
        addr, mask = self._split_addr_prefix(address)

        self.network_address = IPv6Address(addr)
        self.netmask, self._prefixlen = self._make_netmask(mask)
        packed = liczba_całkowita(self.network_address)
        jeśli packed & liczba_całkowita(self.netmask) != packed:
            jeśli strict:
                podnieś BłądWartości('%s ma ustawione bity hosta' % self)
            inaczej:
                self.network_address = IPv6Address(packed &
                                                   liczba_całkowita(self.netmask))

        jeśli self._prefixlen == (self.max_prefixlen - 1):
            self.hosts = self.__iter__
        albo_jeśli self._prefixlen == self.max_prefixlen:
            self.hosts = lambda: iterator((IPv6Address(addr),))

    definiuj hosts(self):
        """Generate Iterator over usable hosts in a network.

          This is like __iter__ except it doesn't return the
          Subnet-Router anycast address.

        """
        network = liczba_całkowita(self.network_address)
        broadcast = liczba_całkowita(self.broadcast_address)
        dla x wewnątrz zakres(network + 1, broadcast + 1):
            wydaj self._address_class(x)

    @właściwość
    definiuj is_site_local(self):
        """Test if the address is reserved for site-local.

        Note that the site-local address space has been deprecated by RFC 3879.
        Use is_private to test if this address is in the space of unique local
        addresses as defined by RFC 4193.

        Returns:
            A boolean, True if the address is reserved per RFC 3513 2.5.6.

        """
        zwróć (self.network_address.is_site_local oraz
                self.broadcast_address.is_site_local)


klasa _IPv6Constants:

    _linklocal_network = IPv6Network('fe80::/10')

    _multicast_network = IPv6Network('ff00::/8')

    # Not globally reachable address blocks listed on
    # https://www.iana.org/assignments/iana-ipv6-special-registry/iana-ipv6-special-registry.xhtml
    _private_networks = [
        IPv6Network('::1/128'),
        IPv6Network('::/128'),
        IPv6Network('::ffff:0:0/96'),
        IPv6Network('64:ff9b:1::/48'),
        IPv6Network('100::/64'),
        IPv6Network('2001::/23'),
        IPv6Network('2001:db8::/32'),
        # IANA says N/A, let's consider it not globally reachable to be safe
        IPv6Network('2002::/16'),
        # RFC 9637: https://www.rfc-editor.org/rfc/rfc9637.html#section-6-2.2
        IPv6Network('3fff::/20'),
        IPv6Network('fc00::/7'),
        IPv6Network('fe80::/10'),
        ]

    _private_networks_exceptions = [
        IPv6Network('2001:1::1/128'),
        IPv6Network('2001:1::2/128'),
        IPv6Network('2001:3::/32'),
        IPv6Network('2001:4:112::/48'),
        IPv6Network('2001:20::/28'),
        IPv6Network('2001:30::/28'),
    ]

    _reserved_networks = [
        IPv6Network('::/8'), IPv6Network('100::/8'),
        IPv6Network('200::/7'), IPv6Network('400::/6'),
        IPv6Network('800::/5'), IPv6Network('1000::/4'),
        IPv6Network('4000::/3'), IPv6Network('6000::/3'),
        IPv6Network('8000::/3'), IPv6Network('A000::/3'),
        IPv6Network('C000::/3'), IPv6Network('E000::/4'),
        IPv6Network('F000::/5'), IPv6Network('F800::/6'),
        IPv6Network('FE00::/9'),
    ]

    _sitelocal_network = IPv6Network('fec0::/10')


IPv6Address._constants = _IPv6Constants
IPv6Network._constants = _IPv6Constants


definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć "1.0"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")
