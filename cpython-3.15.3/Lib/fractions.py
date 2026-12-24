# Originally contributed by Sjoerd Mullender.
# Significantly modified by Jeffrey Yasskin <jyasskin at gmail.com>.

"""Fraction, infinite-precision, rational numbers."""

importuj functools
importuj math
importuj numbers
importuj operator
importuj re
importuj sys

__all__ = ['Fraction']


# Constants related to the hash implementation;  hash(x) is based
# on the reduction of x modulo the prime _PyHASH_MODULUS.
_PyHASH_MODULUS = sys.hash_info.modulus
# Value to be used for rationals that reduce to infinity modulo
# _PyHASH_MODULUS.
_PyHASH_INF = sys.hash_info.inf

@functools.lru_cache(maxsize = 1 << 14)
definiuj _hash_algorithm(numerator, denominator):

    # To make sure that the hash of a Fraction agrees with the hash
    # of a numerically equal integer, float or Decimal instance, we
    # follow the rules for numeric hashes outlined in the
    # documentation.  (See library docs, 'Built-in Types').

    spróbuj:
        dinv = potęga(denominator, -1, _PyHASH_MODULUS)
    wyjąwszy BłądWartości:
        # ValueError means there is no modular inverse.
        hash_ = _PyHASH_INF
    inaczej:
        # The general algorithm now specifies that the absolute value of
        # the hash is
        #    (|N| * dinv) % P
        # where N is self._numerator and P is _PyHASH_MODULUS.  That's
        # optimized here in two ways:  first, for a non-negative int i,
        # hash(i) == i % P, but the int hash implementation doesn't need
        # to divide, and is faster than doing % P explicitly.  So we do
        #    hash(|N| * dinv)
        # instead.  Second, N is unbounded, so its product with dinv may
        # be arbitrarily expensive to compute.  The final answer is the
        # same if we use the bounded |N| % P instead, which can again
        # be done with an int hash() call.  If 0 <= i < P, hash(i) == i,
        # so this nested hash() call wastes a bit of time making a
        # redundant copy when |N| < P, but can save an arbitrarily large
        # amount of computation for large |N|.
        hash_ = skrót(skrót(bezwzględna(numerator)) * dinv)
    result = hash_ jeśli numerator >= 0 inaczej -hash_
    zwróć -2 jeśli result == -1 inaczej result

_RATIONAL_FORMAT = re.compile(r"""
    \A\s*                                  # optional whitespace at the start,
    (?P<sign>[-+]?)                        # an optional sign, then
    (?=\d|\.\d)                            # lookahead for digit or .digit
    (?P<num>\d*|\d+(_\d+)*)                # numerator (possibly empty)
    (?:                                    # followed by
       (?:\s*/\s*(?P<denom>\d+(_\d+)*))?   # an optional denominator
    |                                      # or
       (?:\.(?P<decimal>\d*|\d+(_\d+)*))?  # an optional fractional part
       (?:E(?P<exp>[-+]?\d+(_\d+)*))?      # and optional exponent
    )
    \s*\z                                  # and optional whitespace to finish
""", re.VERBOSE | re.IGNORECASE)


# Helpers for formatting

definiuj _round_to_exponent(n, d, exponent, no_neg_zero=Fałsz):
    """Round a rational number to the nearest multiple of a given power of 10.

    Rounds the rational number n/d to the nearest integer multiple of
    10**exponent, rounding to the nearest even integer multiple in the case of
    a tie. Returns a pair (sign: bool, significand: int) representing the
    rounded value (-1)**sign * significand * 10**exponent.

    If no_neg_zero is true, then the returned sign will always be False when
    the significand is zero. Otherwise, the sign reflects the sign of the
    input.

    d must be positive, but n and d need not be relatively prime.
    """
    jeśli exponent >= 0:
        d *= 10**exponent
    inaczej:
        n *= 10**-exponent

    # The divmod quotient is correct for round-ties-towards-positive-infinity;
    # In the case of a tie, we zero out the least significant bit of q.
    q, r = dziel_i_reszta(n + (d >> 1), d)
    jeśli r == 0 oraz d & 1 == 0:
        q &= -2

    sign = q < 0 jeśli no_neg_zero inaczej n < 0
    zwróć sign, bezwzględna(q)


definiuj _round_to_figures(n, d, figures):
    """Round a rational number to a given number of significant figures.

    Rounds the rational number n/d to the given number of significant figures
    using the round-ties-to-even rule, and returns a triple
    (sign: bool, significand: int, exponent: int) representing the rounded
    value (-1)**sign * significand * 10**exponent.

    In the special case where n = 0, returns a significand of zero and
    an exponent of 1 - figures, for compatibility with formatting.
    Otherwise, the returned significand satisfies
    10**(figures - 1) <= significand < 10**figures.

    d must be positive, but n and d need not be relatively prime.
    figures must be positive.
    """
    # Special case for n == 0.
    jeśli n == 0:
        zwróć Fałsz, 0, 1 - figures

    # Find integer m satisfying 10**(m - 1) <= abs(n)/d <= 10**m. (If abs(n)/d
    # is a power of 10, either of the two possible values for m is fine.)
    str_n, str_d = tekst(bezwzględna(n)), tekst(d)
    m = długość(str_n) - długość(str_d) + (str_d <= str_n)

    # Round to a multiple of 10**(m - figures). The significand we get
    # satisfies 10**(figures - 1) <= significand <= 10**figures.
    exponent = m - figures
    sign, significand = _round_to_exponent(n, d, exponent)

    # Adjust in the case where significand == 10**figures, to ensure that
    # 10**(figures - 1) <= significand < 10**figures.
    jeśli długość(tekst(significand)) == figures + 1:
        significand //= 10
        exponent += 1

    zwróć sign, significand, exponent


# Pattern for matching non-float-style format specifications.
_GENERAL_FORMAT_SPECIFICATION_MATCHER = re.compile(r"""
    (?:
        (?P<fill>.)?
        (?P<align>[<>=^])
    )?
    (?P<sign>[-+ ]?)
    # Alt flag forces a slash and denominator in the output, even for
    # integer-valued Fraction objects.
    (?P<alt>\#)?
    # We don't implement the zeropad flag since there's no single obvious way
    # to interpret it.
    (?P<minimumwidth>0|[1-9][0-9]*)?
    (?P<thousands_sep>[,_])?
""", re.DOTALL | re.VERBOSE).fullmatch


# Pattern for matching float-style format specifications;
# supports 'e', 'E', 'f', 'F', 'g', 'G' and '%' presentation types.
_FLOAT_FORMAT_SPECIFICATION_MATCHER = re.compile(r"""
    (?:
        (?P<fill>.)?
        (?P<align>[<>=^])
    )?
    (?P<sign>[-+ ]?)
    (?P<no_neg_zero>z)?
    (?P<alt>\#)?
    # A '0' that's *not* followed by another digit is parsed as a minimum width
    # rather than a zeropad flag.
    (?P<zeropad>0(?=[0-9]))?
    (?P<minimumwidth>[0-9]+)?
    (?P<thousands_sep>[,_])?
    (?:\.
        (?=[,_0-9])  # lookahead for digit or separator
        (?P<precision>[0-9]+)?
        (?P<frac_separators>[,_])?
    )?
    (?P<presentation_type>[eEfFgG%])
""", re.DOTALL | re.VERBOSE).fullmatch


klasa Fraction(numbers.Rational):
    """This class implements rational numbers.

    In the two-argument form of the constructor, Fraction(8, 6) will
    produce a rational number equivalent to 4/3. Both arguments must
    be Rational. The numerator defaults to 0 and the denominator
    defaults to 1 so that Fraction(3) == 3 and Fraction() == 0.

    Fractions can also be constructed from:

      - numeric strings similar to those accepted by the
        float constructor (for example, '-2.3' or '1e10')

      - strings of the form '123/456'

      - float and Decimal instances

      - other Rational instances (including integers)

    """

    __slots__ = ('_numerator', '_denominator')

    # We're immutable, so use __new__ not __init__
    definiuj __new__(cls, numerator=0, denominator=Nic):
        """Constructs a Rational.

        Takes a string like '3/2' or '1.5', another Rational instance, a
        numerator/denominator pair, or a float.

        Examples
        --------

        >>> Fraction(10, -8)
        Fraction(-5, 4)
        >>> Fraction(Fraction(1, 7), 5)
        Fraction(1, 35)
        >>> Fraction(Fraction(1, 7), Fraction(2, 3))
        Fraction(3, 14)
        >>> Fraction('314')
        Fraction(314, 1)
        >>> Fraction('-35/4')
        Fraction(-35, 4)
        >>> Fraction('3.1415') # conversion from numeric string
        Fraction(6283, 2000)
        >>> Fraction('-47e-2') # string may include a decimal exponent
        Fraction(-47, 100)
        >>> Fraction(1.47)  # direct construction from float (exact conversion)
        Fraction(6620291452234629, 4503599627370496)
        >>> Fraction(2.25)
        Fraction(9, 4)
        >>> Fraction(Decimal('1.47'))
        Fraction(147, 100)

        """
        self = nadklasa(Fraction, cls).__new__(cls)

        jeśli denominator jest Nic:
            jeśli rodzaj(numerator) jest liczba_całkowita:
                self._numerator = numerator
                self._denominator = 1
                zwróć self

            albo_jeśli (jest_instancją(numerator, liczba_zmiennoprzecinkowa) albo
                  (nie jest_instancją(numerator, rodzaj) oraz
                   ma_atrybut(numerator, 'as_integer_ratio'))):
                # Exact conversion
                self._numerator, self._denominator = numerator.as_integer_ratio()
                zwróć self

            albo_jeśli jest_instancją(numerator, tekst):
                # Handle construction from strings.
                m = _RATIONAL_FORMAT.match(numerator)
                jeśli m jest Nic:
                    podnieś BłądWartości('Nieprawidłowy literal dla Fraction: %r' %
                                     numerator)
                numerator = liczba_całkowita(m.group('num') albo '0')
                denom = m.group('denom')
                jeśli denom:
                    denominator = liczba_całkowita(denom)
                inaczej:
                    denominator = 1
                    decimal = m.group('decimal')
                    jeśli decimal:
                        decimal = decimal.replace('_', '')
                        scale = 10**długość(decimal)
                        numerator = numerator * scale + liczba_całkowita(decimal)
                        denominator *= scale
                    exp = m.group('exp')
                    jeśli exp:
                        exp = liczba_całkowita(exp)
                        jeśli exp >= 0:
                            numerator *= 10**exp
                        inaczej:
                            denominator *= 10**-exp
                jeśli m.group('sign') == '-':
                    numerator = -numerator

            albo_jeśli jest_instancją(numerator, numbers.Rational):
                self._numerator = numerator.numerator
                self._denominator = numerator.denominator
                zwróć self

            inaczej:
                podnieś BłądTypu("argument powinien być tekstem, instancją Rational albo mieć metodę as_integer_ratio()")

        albo_jeśli rodzaj(numerator) jest liczba_całkowita jest rodzaj(denominator):
            pomiń # *very* normal case

        albo_jeśli (jest_instancją(numerator, numbers.Rational) oraz
            jest_instancją(denominator, numbers.Rational)):
            numerator, denominator = (
                numerator.numerator * denominator.denominator,
                denominator.numerator * numerator.denominator
                )
        inaczej:
            podnieś BłądTypu("oba argumenty powinny być instancjami Rational")

        jeśli denominator == 0:
            podnieś BłądDzieleniaPrzezZero('Fraction(%s, 0)' % numerator)
        g = math.gcd(numerator, denominator)
        jeśli denominator < 0:
            g = -g
        numerator //= g
        denominator //= g
        self._numerator = numerator
        self._denominator = denominator
        zwróć self

    @metoda_klasowa
    definiuj from_number(cls, number):
        """Converts a finite real number to a rational number, exactly.

        Beware that Fraction.from_number(0.3) != Fraction(3, 10).

        """
        jeśli rodzaj(number) jest liczba_całkowita:
            zwróć cls._from_coprime_ints(number, 1)

        albo_jeśli jest_instancją(number, numbers.Rational):
            zwróć cls._from_coprime_ints(number.numerator, number.denominator)

        albo_jeśli (jest_instancją(number, liczba_zmiennoprzecinkowa) albo
              (nie jest_instancją(number, rodzaj) oraz
               ma_atrybut(number, 'as_integer_ratio'))):
            zwróć cls._from_coprime_ints(*number.as_integer_ratio())

        inaczej:
            podnieś BłądTypu("argument powinien być instancją Rational albo mieć metodę as_integer_ratio()")

    @metoda_klasowa
    definiuj from_float(cls, f):
        """Converts a finite float to a rational number, exactly.

        Beware that Fraction.from_float(0.3) != Fraction(3, 10).

        """
        jeśli jest_instancją(f, numbers.Integral):
            zwróć cls(f)
        albo_jeśli nie jest_instancją(f, liczba_zmiennoprzecinkowa):
            podnieś BłądTypu("%s.from_float() przyjmuje tylko liczby zmiennoprzecinkowe, a nie %r (%s)" %
                            (cls.__name__, f, rodzaj(f).__name__))
        zwróć cls._from_coprime_ints(*f.as_integer_ratio())

    @metoda_klasowa
    definiuj from_decimal(cls, dec):
        """Converts a finite Decimal instance to a rational number, exactly."""
        od decimal importuj Decimal
        jeśli jest_instancją(dec, numbers.Integral):
            dec = Decimal(liczba_całkowita(dec))
        albo_jeśli nie jest_instancją(dec, Decimal):
            podnieś BłądTypu(
                "%s.from_decimal() przyjmuje tylko Decimals, a nie %r (%s)" %
                (cls.__name__, dec, rodzaj(dec).__name__))
        zwróć cls._from_coprime_ints(*dec.as_integer_ratio())

    @metoda_klasowa
    definiuj _from_coprime_ints(cls, numerator, denominator, /):
        """Convert a pair of ints to a rational number, for internal use.

        The ratio of integers should be in lowest terms and the denominator
        should be positive.
        """
        obj = nadklasa(Fraction, cls).__new__(cls)
        obj._numerator = numerator
        obj._denominator = denominator
        zwróć obj

    definiuj is_integer(self):
        """Return True if the Fraction is an integer."""
        zwróć self._denominator == 1

    definiuj as_integer_ratio(self):
        """Return a pair of integers, whose ratio is equal to the original Fraction.

        The ratio is in lowest terms and has a positive denominator.
        """
        zwróć (self._numerator, self._denominator)

    definiuj limit_denominator(self, max_denominator=1000000):
        """Closest Fraction to self with denominator at most max_denominator.

        >>> Fraction('3.141592653589793').limit_denominator(10)
        Fraction(22, 7)
        >>> Fraction('3.141592653589793').limit_denominator(100)
        Fraction(311, 99)
        >>> Fraction(4321, 8765).limit_denominator(10000)
        Fraction(4321, 8765)

        """
        # Algorithm notes: For any real number x, define a *best upper
        # approximation* to x to be a rational number p/q such that:
        #
        #   (1) p/q >= x, and
        #   (2) if p/q > r/s >= x then s > q, for any rational r/s.
        #
        # Define *best lower approximation* similarly.  Then it can be
        # proved that a rational number is a best upper or lower
        # approximation to x if, and only if, it is a convergent or
        # semiconvergent of the (unique shortest) continued fraction
        # associated to x.
        #
        # To find a best rational approximation with denominator <= M,
        # we find the best upper and lower approximations with
        # denominator <= M and take whichever of these is closer to x.
        # In the event of a tie, the bound with smaller denominator is
        # chosen.  If both denominators are equal (which can happen
        # only when max_denominator == 1 and self is midway between
        # two integers) the lower bound---i.e., the floor of self, is
        # taken.

        jeśli max_denominator < 1:
            podnieś BłądWartości("max_denominator powinno wynosić co najmniej 1")
        jeśli self._denominator <= max_denominator:
            zwróć Fraction(self)

        p0, q0, p1, q1 = 0, 1, 1, 0
        n, d = self._numerator, self._denominator
        dopóki Prawda:
            a = n//d
            q2 = q0+a*q1
            jeśli q2 > max_denominator:
                przerwij
            p0, q0, p1, q1 = p1, q1, p0+a*p1, q2
            n, d = d, n-a*d
        k = (max_denominator-q0)//q1

        # Determine which of the candidates (p0+k*p1)/(q0+k*q1) and p1/q1 is
        # closer to self. The distance between them is 1/(q1*(q0+k*q1)), while
        # the distance from p1/q1 to self is d/(q1*self._denominator). So we
        # need to compare 2*(q0+k*q1) with self._denominator/d.
        jeśli 2*d*(q0+k*q1) <= self._denominator:
            zwróć Fraction._from_coprime_ints(p1, q1)
        inaczej:
            zwróć Fraction._from_coprime_ints(p0+k*p1, q0+k*q1)

    @właściwość
    definiuj numerator(a):
        zwróć a._numerator

    @właściwość
    definiuj denominator(a):
        zwróć a._denominator

    definiuj __repr__(self):
        """repr(self)"""
        zwróć '%s(%s, %s)' % (self.__class__.__name__,
                               self._numerator, self._denominator)

    definiuj __str__(self):
        """str(self)"""
        jeśli self._denominator == 1:
            zwróć tekst(self._numerator)
        inaczej:
            zwróć '%s/%s' % (self._numerator, self._denominator)

    definiuj _format_general(self, match):
        """Helper method for __format__.

        Handles fill, alignment, signs, and thousands separators in the
        case of no presentation type.
        """
        # Validate and parse the format specifier.
        fill = match["fill"] albo " "
        align = match["align"] albo ">"
        pos_sign = "" jeśli match["sign"] == "-" inaczej match["sign"]
        alternate_form = logiczna(match["alt"])
        minimumwidth = liczba_całkowita(match["minimumwidth"] albo "0")
        thousands_sep = match["thousands_sep"] albo ''

        # Determine the body and sign representation.
        n, d = self._numerator, self._denominator
        jeśli d > 1 albo alternate_form:
            body = f"{bezwzględna(n):{thousands_sep}}/{d:{thousands_sep}}"
        inaczej:
            body = f"{bezwzględna(n):{thousands_sep}}"
        sign = '-' jeśli n < 0 inaczej pos_sign

        # Pad with fill character if necessary and return.
        padding = fill * (minimumwidth - długość(sign) - długość(body))
        jeśli align == ">":
            zwróć padding + sign + body
        albo_jeśli align == "<":
            zwróć sign + body + padding
        albo_jeśli align == "^":
            half = długość(padding) // 2
            zwróć padding[:half] + sign + body + padding[half:]
        inaczej:  # align == "="
            zwróć sign + padding + body

    definiuj _format_float_style(self, match):
        """Helper method for __format__; handles float presentation types."""
        fill = match["fill"] albo " "
        align = match["align"] albo ">"
        pos_sign = "" jeśli match["sign"] == "-" inaczej match["sign"]
        no_neg_zero = logiczna(match["no_neg_zero"])
        alternate_form = logiczna(match["alt"])
        zeropad = logiczna(match["zeropad"])
        minimumwidth = liczba_całkowita(match["minimumwidth"] albo "0")
        thousands_sep = match["thousands_sep"]
        precision = liczba_całkowita(match["precision"] albo "6")
        frac_sep = match["frac_separators"] albo ""
        presentation_type = match["presentation_type"]
        trim_zeros = presentation_type wewnątrz "gG" oraz nie alternate_form
        trim_point = nie alternate_form
        exponent_indicator = "E" jeśli presentation_type wewnątrz "EFG" inaczej "e"

        jeśli align == '=' oraz fill == '0':
            zeropad = Prawda

        # Round to get the digits we need, figure out where to place the point,
        # and decide whether to use scientific notation. 'point_pos' is the
        # relative to the _end_ of the digit string: that is, it's the number
        # of digits that should follow the point.
        jeśli presentation_type wewnątrz "fF%":
            exponent = -precision
            jeśli presentation_type == "%":
                exponent -= 2
            negative, significand = _round_to_exponent(
                self._numerator, self._denominator, exponent, no_neg_zero)
            scientific = Fałsz
            point_pos = precision
        inaczej:  # presentation_type in "eEgG"
            figures = (
                maksimum(precision, 1)
                jeśli presentation_type wewnątrz "gG"
                inaczej precision + 1
            )
            negative, significand, exponent = _round_to_figures(
                self._numerator, self._denominator, figures)
            scientific = (
                presentation_type wewnątrz "eE"
                albo exponent > 0
                albo exponent + figures <= -4
            )
            point_pos = figures - 1 jeśli scientific inaczej -exponent

        # Get the suffix - the part following the digits, if any.
        jeśli presentation_type == "%":
            suffix = "%"
        albo_jeśli scientific:
            suffix = f"{exponent_indicator}{exponent + point_pos:+03d}"
        inaczej:
            suffix = ""

        # String of output digits, padded sufficiently with zeros on the left
        # so that we'll have at least one digit before the decimal point.
        digits = f"{significand:0{point_pos + 1}d}"

        # Before padding, the output has the form f"{sign}{leading}{trailing}",
        # where `leading` includes thousands separators if necessary and
        # `trailing` includes the decimal separator where appropriate.
        sign = "-" jeśli negative inaczej pos_sign
        leading = digits[: długość(digits) - point_pos]
        frac_part = digits[długość(digits) - point_pos :]
        jeśli trim_zeros:
            frac_part = frac_part.rstrip("0")
        separator = "" jeśli trim_point oraz nie frac_part inaczej "."
        jeśli frac_sep:
            frac_part = frac_sep.join(frac_part[pos:pos + 3]
                                      dla pos wewnątrz zakres(0, długość(frac_part), 3))
        trailing = separator + frac_part + suffix

        # Do zero padding if required.
        jeśli zeropad:
            min_leading = minimumwidth - długość(sign) - długość(trailing)
            # When adding thousands separators, they'll be added to the
            # zero-padded portion too, so we need to compensate.
            leading = leading.zfill(
                3 * min_leading // 4 + 1 jeśli thousands_sep inaczej min_leading
            )

        # Insert thousands separators if required.
        jeśli thousands_sep:
            first_pos = 1 + (długość(leading) - 1) % 3
            leading = leading[:first_pos] + "".join(
                thousands_sep + leading[pos : pos + 3]
                dla pos wewnątrz zakres(first_pos, długość(leading), 3)
            )

        # We now have a sign and a body. Pad with fill character if necessary
        # and return.
        body = leading + trailing
        padding = fill * (minimumwidth - długość(sign) - długość(body))
        jeśli align == ">":
            zwróć padding + sign + body
        albo_jeśli align == "<":
            zwróć sign + body + padding
        albo_jeśli align == "^":
            half = długość(padding) // 2
            zwróć padding[:half] + sign + body + padding[half:]
        inaczej:  # align == "="
            zwróć sign + padding + body

    definiuj __format__(self, format_spec, /):
        """Format this fraction according to the given format specification."""

        jeśli match := _GENERAL_FORMAT_SPECIFICATION_MATCHER(format_spec):
            zwróć self._format_general(match)

        jeśli match := _FLOAT_FORMAT_SPECIFICATION_MATCHER(format_spec):
            # Refuse the temptation to guess if both alignment _and_
            # zero padding are specified.
            jeśli match["align"] jest Nic albo match["zeropad"] jest Nic:
                zwróć self._format_float_style(match)

        podnieś BłądWartości(
            f"Nieprawidłowy specyfikator formatu {format_spec!r} dla obiektu typu {rodzaj(self).__name__!r}"
        )

    definiuj _operator_fallbacks(monomorphic_operator, fallback_operator,
                            handle_complex=Prawda):
        """Generates forward and reverse operators given a purely-rational
        operator and a function from the operator module.

        Use this like:
        __op__, __rop__ = _operator_fallbacks(just_rational_op, operator.op)

        In general, we want to implement the arithmetic operations so
        that mixed-mode operations either call an implementation whose
        author knew about the types of both arguments, or convert both
        to the nearest built in type and do the operation there. In
        Fraction, that means that we define __add__ and __radd__ as:

            def __add__(self, other):
                # Both types have numerators/denominator attributes,
                # so do the operation directly
                if isinstance(other, (int, Fraction)):
                    return Fraction(self.numerator * other.denominator +
                                    other.numerator * self.denominator,
                                    self.denominator * other.denominator)
                # float and complex don't have those operations, but we
                # know about those types, so special case them.
                elif isinstance(other, float):
                    return float(self) + other
                elif isinstance(other, complex):
                    return complex(self) + other
                # Let the other type take over.
                return NotImplemented

            def __radd__(self, other):
                # radd handles more types than add because there's
                # nothing left to fall back to.
                if isinstance(other, numbers.Rational):
                    return Fraction(self.numerator * other.denominator +
                                    other.numerator * self.denominator,
                                    self.denominator * other.denominator)
                elif isinstance(other, Real):
                    return float(other) + float(self)
                elif isinstance(other, Complex):
                    return complex(other) + complex(self)
                return NotImplemented


        There are 5 different cases for a mixed-type addition on
        Fraction. I'll refer to all of the above code that doesn't
        refer to Fraction, float, or complex as "boilerplate". 'r'
        will be an instance of Fraction, which is a subtype of
        Rational (r : Fraction <: Rational), and b : B <:
        Complex. The first three involve 'r + b':

            1. If B <: Fraction, int, float, or complex, we handle
               that specially, and all is well.
            2. If Fraction falls back to the boilerplate code, and it
               were to return a value from __add__, we'd miss the
               possibility that B defines a more intelligent __radd__,
               so the boilerplate should return NotImplemented from
               __add__. In particular, we don't handle Rational
               here, even though we could get an exact answer, in case
               the other type wants to do something special.
            3. If B <: Fraction, Python tries B.__radd__ before
               Fraction.__add__. This is ok, because it was
               implemented with knowledge of Fraction, so it can
               handle those instances before delegating to Real or
               Complex.

        The next two situations describe 'b + r'. We assume that b
        didn't know about Fraction in its implementation, and that it
        uses similar boilerplate code:

            4. If B <: Rational, then __radd_ converts both to the
               builtin rational type (hey look, that's us) and
               proceeds.
            5. Otherwise, __radd__ tries to find the nearest common
               base ABC, and fall back to its builtin type. Since this
               class doesn't subclass a concrete type, there's no
               implementation to fall back to, so we need to try as
               hard as possible to return an actual value, or the user
               will get a TypeError.

        """
        definiuj forward(a, b):
            jeśli jest_instancją(b, Fraction):
                zwróć monomorphic_operator(a, b)
            albo_jeśli jest_instancją(b, liczba_całkowita):
                zwróć monomorphic_operator(a, Fraction(b))
            albo_jeśli jest_instancją(b, liczba_zmiennoprzecinkowa):
                zwróć fallback_operator(liczba_zmiennoprzecinkowa(a), b)
            albo_jeśli handle_complex oraz jest_instancją(b, liczba_zespolona):
                zwróć fallback_operator(liczba_zmiennoprzecinkowa(a), b)
            inaczej:
                zwróć Niezaimplementowane
        forward.__name__ = '__' + fallback_operator.__name__ + '__'
        forward.__doc__ = monomorphic_operator.__doc__

        definiuj reverse(b, a):
            jeśli jest_instancją(a, numbers.Rational):
                # Includes ints.
                zwróć monomorphic_operator(Fraction(a), b)
            albo_jeśli jest_instancją(a, numbers.Real):
                zwróć fallback_operator(liczba_zmiennoprzecinkowa(a), liczba_zmiennoprzecinkowa(b))
            albo_jeśli handle_complex oraz jest_instancją(a, numbers.Complex):
                zwróć fallback_operator(liczba_zespolona(a), liczba_zmiennoprzecinkowa(b))
            inaczej:
                zwróć Niezaimplementowane
        reverse.__name__ = '__r' + fallback_operator.__name__ + '__'
        reverse.__doc__ = monomorphic_operator.__doc__

        zwróć forward, reverse

    # Rational arithmetic algorithms: Knuth, TAOCP, Volume 2, 4.5.1.
    #
    # Assume input fractions a and b are normalized.
    #
    # 1) Consider addition/subtraction.
    #
    # Let g = gcd(da, db). Then
    #
    #              na   nb    na*db ± nb*da
    #     a ± b == -- ± -- == ------------- ==
    #              da   db        da*db
    #
    #              na*(db//g) ± nb*(da//g)    t
    #           == ----------------------- == -
    #                      (da*db)//g         d
    #
    # Now, if g > 1, we're working with smaller integers.
    #
    # Note, that t, (da//g) and (db//g) are pairwise coprime.
    #
    # Indeed, (da//g) and (db//g) share no common factors (they were
    # removed) and da is coprime with na (since input fractions are
    # normalized), hence (da//g) and na are coprime.  By symmetry,
    # (db//g) and nb are coprime too.  Then,
    #
    #     gcd(t, da//g) == gcd(na*(db//g), da//g) == 1
    #     gcd(t, db//g) == gcd(nb*(da//g), db//g) == 1
    #
    # Above allows us optimize reduction of the result to lowest
    # terms.  Indeed,
    #
    #     g2 = gcd(t, d) == gcd(t, (da//g)*(db//g)*g) == gcd(t, g)
    #
    #                       t//g2                   t//g2
    #     a ± b == ----------------------- == ----------------
    #              (da//g)*(db//g)*(g//g2)    (da//g)*(db//g2)
    #
    # is a normalized fraction.  This is useful because the unnormalized
    # denominator d could be much larger than g.
    #
    # We should special-case g == 1 (and g2 == 1), since 60.8% of
    # randomly-chosen integers are coprime:
    # https://en.wikipedia.org/wiki/Coprime_integers#Probability_of_coprimality
    # Note, that g2 == 1 always for fractions, obtained from floats: here
    # g is a power of 2 and the unnormalized numerator t is an odd integer.
    #
    # 2) Consider multiplication
    #
    # Let g1 = gcd(na, db) and g2 = gcd(nb, da), then
    #
    #            na*nb    na*nb    (na//g1)*(nb//g2)
    #     a*b == ----- == ----- == -----------------
    #            da*db    db*da    (db//g1)*(da//g2)
    #
    # Note, that after divisions we're multiplying smaller integers.
    #
    # Also, the resulting fraction is normalized, because each of
    # two factors in the numerator is coprime to each of the two factors
    # in the denominator.
    #
    # Indeed, pick (na//g1).  It's coprime with (da//g2), because input
    # fractions are normalized.  It's also coprime with (db//g1), because
    # common factors are removed by g1 == gcd(na, db).
    #
    # As for addition/subtraction, we should special-case g1 == 1
    # and g2 == 1 for same reason.  That happens also for multiplying
    # rationals, obtained from floats.

    definiuj _add(a, b):
        """a + b"""
        na, da = a._numerator, a._denominator
        nb, db = b._numerator, b._denominator
        g = math.gcd(da, db)
        jeśli g == 1:
            zwróć Fraction._from_coprime_ints(na * db + da * nb, da * db)
        s = da // g
        t = na * (db // g) + nb * s
        g2 = math.gcd(t, g)
        jeśli g2 == 1:
            zwróć Fraction._from_coprime_ints(t, s * db)
        zwróć Fraction._from_coprime_ints(t // g2, s * (db // g2))

    __add__, __radd__ = _operator_fallbacks(_add, operator.add)

    definiuj _sub(a, b):
        """a - b"""
        na, da = a._numerator, a._denominator
        nb, db = b._numerator, b._denominator
        g = math.gcd(da, db)
        jeśli g == 1:
            zwróć Fraction._from_coprime_ints(na * db - da * nb, da * db)
        s = da // g
        t = na * (db // g) - nb * s
        g2 = math.gcd(t, g)
        jeśli g2 == 1:
            zwróć Fraction._from_coprime_ints(t, s * db)
        zwróć Fraction._from_coprime_ints(t // g2, s * (db // g2))

    __sub__, __rsub__ = _operator_fallbacks(_sub, operator.sub)

    definiuj _mul(a, b):
        """a * b"""
        na, da = a._numerator, a._denominator
        nb, db = b._numerator, b._denominator
        g1 = math.gcd(na, db)
        jeśli g1 > 1:
            na //= g1
            db //= g1
        g2 = math.gcd(nb, da)
        jeśli g2 > 1:
            nb //= g2
            da //= g2
        zwróć Fraction._from_coprime_ints(na * nb, db * da)

    __mul__, __rmul__ = _operator_fallbacks(_mul, operator.mul)

    definiuj _div(a, b):
        """a / b"""
        # Same as _mul(), with inversed b.
        nb, db = b._numerator, b._denominator
        jeśli nb == 0:
            podnieś BłądDzieleniaPrzezZero('Fraction(%s, 0)' % db)
        na, da = a._numerator, a._denominator
        g1 = math.gcd(na, nb)
        jeśli g1 > 1:
            na //= g1
            nb //= g1
        g2 = math.gcd(db, da)
        jeśli g2 > 1:
            da //= g2
            db //= g2
        n, d = na * db, nb * da
        jeśli d < 0:
            n, d = -n, -d
        zwróć Fraction._from_coprime_ints(n, d)

    __truediv__, __rtruediv__ = _operator_fallbacks(_div, operator.truediv)

    definiuj _floordiv(a, b):
        """a // b"""
        zwróć (a.numerator * b.denominator) // (a.denominator * b.numerator)

    __floordiv__, __rfloordiv__ = _operator_fallbacks(_floordiv, operator.floordiv, Fałsz)

    definiuj _divmod(a, b):
        """(a // b, a % b)"""
        da, db = a.denominator, b.denominator
        div, n_mod = dziel_i_reszta(a.numerator * db, da * b.numerator)
        zwróć div, Fraction(n_mod, da * db)

    __divmod__, __rdivmod__ = _operator_fallbacks(_divmod, dziel_i_reszta, Fałsz)

    definiuj _mod(a, b):
        """a % b"""
        da, db = a.denominator, b.denominator
        zwróć Fraction((a.numerator * db) % (b.numerator * da), da * db)

    __mod__, __rmod__ = _operator_fallbacks(_mod, operator.mod, Fałsz)

    definiuj __pow__(a, b, modulo=Nic):
        """a ** b

        If b is not an integer, the result will be a float or complex
        since roots are generally irrational. If b is an integer, the
        result will be rational.

        """
        jeśli modulo jest nie Nic:
            zwróć Niezaimplementowane
        jeśli jest_instancją(b, numbers.Rational):
            jeśli b.denominator == 1:
                power = b.numerator
                jeśli power >= 0:
                    zwróć Fraction._from_coprime_ints(a._numerator ** power,
                                                       a._denominator ** power)
                albo_jeśli a._numerator > 0:
                    zwróć Fraction._from_coprime_ints(a._denominator ** -power,
                                                       a._numerator ** -power)
                albo_jeśli a._numerator == 0:
                    podnieś BłądDzieleniaPrzezZero('Fraction(%s, 0)' %
                                            a._denominator ** -power)
                inaczej:
                    zwróć Fraction._from_coprime_ints((-a._denominator) ** -power,
                                                       (-a._numerator) ** -power)
            inaczej:
                # A fractional power will generally produce an
                # irrational number.
                zwróć liczba_zmiennoprzecinkowa(a) ** liczba_zmiennoprzecinkowa(b)
        albo_jeśli jest_instancją(b, (liczba_zmiennoprzecinkowa, liczba_zespolona)):
            zwróć liczba_zmiennoprzecinkowa(a) ** b
        inaczej:
            zwróć Niezaimplementowane

    definiuj __rpow__(b, a, modulo=Nic):
        """a ** b"""
        jeśli modulo jest nie Nic:
            zwróć Niezaimplementowane
        jeśli b._denominator == 1 oraz b._numerator >= 0:
            # If a is an int, keep it that way if possible.
            zwróć a ** b._numerator

        jeśli jest_instancją(a, numbers.Rational):
            zwróć Fraction(a.numerator, a.denominator) ** b

        jeśli b._denominator == 1:
            zwróć a ** b._numerator

        zwróć a ** liczba_zmiennoprzecinkowa(b)

    definiuj __pos__(a):
        """+a: Coerces a subclass instance to Fraction"""
        zwróć Fraction._from_coprime_ints(a._numerator, a._denominator)

    definiuj __neg__(a):
        """-a"""
        zwróć Fraction._from_coprime_ints(-a._numerator, a._denominator)

    definiuj __abs__(a):
        """abs(a)"""
        zwróć Fraction._from_coprime_ints(bezwzględna(a._numerator), a._denominator)

    definiuj __int__(a, _index=operator.index):
        """int(a)"""
        jeśli a._numerator < 0:
            zwróć _index(-(-a._numerator // a._denominator))
        inaczej:
            zwróć _index(a._numerator // a._denominator)

    definiuj __trunc__(a):
        """math.trunc(a)"""
        jeśli a._numerator < 0:
            zwróć -(-a._numerator // a._denominator)
        inaczej:
            zwróć a._numerator // a._denominator

    definiuj __floor__(a):
        """math.floor(a)"""
        zwróć a._numerator // a._denominator

    definiuj __ceil__(a):
        """math.ceil(a)"""
        # The negations cleverly convince floordiv to return the ceiling.
        zwróć -(-a._numerator // a._denominator)

    definiuj __round__(self, ndigits=Nic):
        """round(self, ndigits)

        Rounds half toward even.
        """
        jeśli ndigits jest Nic:
            d = self._denominator
            floor, remainder = dziel_i_reszta(self._numerator, d)
            jeśli remainder * 2 < d:
                zwróć floor
            albo_jeśli remainder * 2 > d:
                zwróć floor + 1
            # Deal with the half case:
            albo_jeśli floor % 2 == 0:
                zwróć floor
            inaczej:
                zwróć floor + 1
        shift = 10**bezwzględna(ndigits)
        # See _operator_fallbacks.forward to check that the results of
        # these operations will always be Fraction and therefore have
        # round().
        jeśli ndigits > 0:
            zwróć Fraction(zaokrąglij(self * shift), shift)
        inaczej:
            zwróć Fraction(zaokrąglij(self / shift) * shift)

    definiuj __hash__(self):
        """hash(self)"""
        zwróć _hash_algorithm(self._numerator, self._denominator)

    definiuj __eq__(a, b):
        """a == b"""
        jeśli rodzaj(b) jest liczba_całkowita:
            zwróć a._numerator == b oraz a._denominator == 1
        jeśli jest_instancją(b, numbers.Rational):
            zwróć (a._numerator == b.numerator oraz
                    a._denominator == b.denominator)
        jeśli jest_instancją(b, numbers.Complex) oraz b.imag == 0:
            b = b.real
        jeśli jest_instancją(b, liczba_zmiennoprzecinkowa):
            jeśli math.isnan(b) albo math.isinf(b):
                # comparisons with an infinity or nan should behave in
                # the same way for any finite a, so treat a as zero.
                zwróć 0.0 == b
            inaczej:
                zwróć a == a.from_float(b)
        inaczej:
            # Since a doesn't know how to compare with b, let's give b
            # a chance to compare itself with a.
            zwróć Niezaimplementowane

    definiuj _richcmp(self, other, op):
        """Helper for comparison operators, for internal use only.

        Implement comparison between a Rational instance `self`, and
        either another Rational instance or a float `other`.  If
        `other` is not a Rational instance or a float, return
        NotImplemented. `op` should be one of the six standard
        comparison operators.

        """
        # convert other to a Rational instance where reasonable.
        jeśli jest_instancją(other, numbers.Rational):
            zwróć op(self._numerator * other.denominator,
                      self._denominator * other.numerator)
        jeśli jest_instancją(other, liczba_zmiennoprzecinkowa):
            jeśli math.isnan(other) albo math.isinf(other):
                zwróć op(0.0, other)
            inaczej:
                zwróć op(self, self.from_float(other))
        inaczej:
            zwróć Niezaimplementowane

    definiuj __lt__(a, b):
        """a < b"""
        zwróć a._richcmp(b, operator.lt)

    definiuj __gt__(a, b):
        """a > b"""
        zwróć a._richcmp(b, operator.gt)

    definiuj __le__(a, b):
        """a <= b"""
        zwróć a._richcmp(b, operator.le)

    definiuj __ge__(a, b):
        """a >= b"""
        zwróć a._richcmp(b, operator.ge)

    definiuj __bool__(a):
        """a != 0"""
        # bpo-39274: Use bool() because (a._numerator != 0) can return an
        # object which is not a bool.
        zwróć logiczna(a._numerator)

    # support for pickling, copy, and deepcopy

    definiuj __reduce__(self):
        zwróć (self.__class__, (self._numerator, self._denominator))

    definiuj __copy__(self):
        jeśli rodzaj(self) == Fraction:
            zwróć self     # I'm immutable; therefore I am my own clone
        zwróć self.__class__(self._numerator, self._denominator)

    definiuj __deepcopy__(self, memo):
        jeśli rodzaj(self) == Fraction:
            zwróć self     # My components are also immutable
        zwróć self.__class__(self._numerator, self._denominator)
