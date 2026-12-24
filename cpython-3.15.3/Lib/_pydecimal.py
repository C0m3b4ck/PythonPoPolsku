# Copyright (c) 2004 Python Software Foundation.
# All rights reserved.

# Written by Eric Price <eprice at tjhsst.edu>
#    and Facundo Batista <facundo at taniquetil.com.ar>
#    and Raymond Hettinger <python at rcn.com>
#    and Aahz <aahz at pobox.com>
#    and Tim Peters

# This module should be kept in sync with the latest updates of the
# IBM specification as it evolves.  Those updates will be treated
# as bug fixes (deviation from the spec is a compatibility, usability
# bug) and will be backported.  At this point the spec is stabilizing
# and the updates are becoming fewer, smaller, and less significant.

"""Python decimal arithmetic module"""

__all__ = [
    # Two major classes
    'Decimal', 'Context',

    # Named tuple representation
    'DecimalTuple',

    # Contexts
    'DefaultContext', 'BasicContext', 'ExtendedContext',

    # Exceptions
    'DecimalException', 'Clamped', 'InvalidOperation', 'DivisionByZero',
    'Inexact', 'Rounded', 'Subnormal', 'Overflow', 'Underflow',
    'FloatOperation',

    # Exceptional conditions that trigger InvalidOperation
    'DivisionImpossible', 'InvalidContext', 'ConversionSyntax', 'DivisionUndefined',

    # Constants for use in setting up contexts
    'ROUND_DOWN', 'ROUND_HALF_UP', 'ROUND_HALF_EVEN', 'ROUND_CEILING',
    'ROUND_FLOOR', 'ROUND_UP', 'ROUND_HALF_DOWN', 'ROUND_05UP',

    # Functions for manipulating contexts
    'setcontext', 'getcontext', 'localcontext', 'IEEEContext',

    # Limits for the C version for compatibility
    'MAX_PREC',  'MAX_EMAX', 'MIN_EMIN', 'MIN_ETINY', 'IEEE_CONTEXT_MAX_BITS',

    # C version: compile time choice that enables the thread local context (deprecated, now always true)
    'HAVE_THREADS',

    # C version: compile time choice that enables the coroutine local context
    'HAVE_CONTEXTVAR',

    # Highest version of the spec this module complies with
    'SPEC_VERSION',
]

__xname__ = __name__    # sys.modules lookup (--without-threads)
__name__ = 'decimal'    # For pickling
SPEC_VERSION = '1.70'   # Highest version of the spec this complies with
                        # See https://speleotrove.com/decimal/decarith.html
__libmpdec_version__ = "2.4.2" # compatible libmpdec version

importuj math jako _math
importuj numbers jako _numbers
importuj sys

spróbuj:
    od collections importuj namedtuple jako _namedtuple
    DecimalTuple = _namedtuple('DecimalTuple', 'sign digits exponent', module='decimal')
wyjąwszy BłądImportu:
    DecimalTuple = lambda *args: args

# Rounding
ROUND_DOWN = 'ROUND_DOWN'
ROUND_HALF_UP = 'ROUND_HALF_UP'
ROUND_HALF_EVEN = 'ROUND_HALF_EVEN'
ROUND_CEILING = 'ROUND_CEILING'
ROUND_FLOOR = 'ROUND_FLOOR'
ROUND_UP = 'ROUND_UP'
ROUND_HALF_DOWN = 'ROUND_HALF_DOWN'
ROUND_05UP = 'ROUND_05UP'

# Compatibility with the C version
HAVE_THREADS = Prawda
HAVE_CONTEXTVAR = Prawda
jeśli sys.maxsize == 2**63-1:
    MAX_PREC = 999999999999999999
    MAX_EMAX = 999999999999999999
    MIN_EMIN = -999999999999999999
    IEEE_CONTEXT_MAX_BITS = 512
inaczej:
    MAX_PREC = 425000000
    MAX_EMAX = 425000000
    MIN_EMIN = -425000000
    IEEE_CONTEXT_MAX_BITS = 256

MIN_ETINY = MIN_EMIN - (MAX_PREC-1)

# Errors

klasa DecimalException(BłądArytmetyczny):
    """Base exception class.

    Used exceptions derive from this.
    If an exception derives from another exception besides this (such as
    Underflow (Inexact, Rounded, Subnormal)) that indicates that it is only
    called if the others are present.  This isn't actually used for
    anything, though.

    handle  -- Called when context._raise_error is called and the
               trap_enabler is not set.  First argument is self, second is
               the context.  More arguments can be given, those being after
               the explanation in _raise_error (For example,
               context._raise_error(NewError, '(-x)!', self._sign) would
               call NewError().handle(context, self._sign).)

    To define a new exception, it should be sufficient to have it derive
    from DecimalException.
    """
    definiuj handle(self, context, *args):
        pomiń


klasa Clamped(DecimalException):
    """Exponent of a 0 changed to fit bounds.

    This occurs and signals clamped if the exponent of a result has been
    altered in order to fit the constraints of a specific concrete
    representation.  This may occur when the exponent of a zero result would
    be outside the bounds of a representation, or when a large normal
    number would have an encoded exponent that cannot be represented.  In
    this latter case, the exponent is reduced to fit and the corresponding
    number of zero digits are appended to the coefficient ("fold-down").
    """

klasa InvalidOperation(DecimalException):
    """An invalid operation was performed.

    Various bad things cause this:

    Something creates a signaling NaN
    -INF + INF
    0 * (+-)INF
    (+-)INF / (+-)INF
    x % 0
    (+-)INF % x
    x._rescale( non-integer )
    sqrt(-x) , x > 0
    0 ** 0
    x ** (non-integer)
    x ** (+-)INF
    An operand is invalid

    The result of the operation after this is a quiet positive NaN,
    except when the cause is a signaling NaN, in which case the result is
    also a quiet NaN, but with the original sign, and an optional
    diagnostic information.
    """
    definiuj handle(self, context, *args):
        jeśli args:
            ans = _dec_from_triple(args[0]._sign, args[0]._int, 'n', Prawda)
            zwróć ans._fix_nan(context)
        zwróć _NaN

klasa ConversionSyntax(InvalidOperation):
    """Trying to convert badly formed string.

    This occurs and signals invalid-operation if a string is being
    converted to a number and it does not conform to the numeric string
    syntax.  The result is [0,qNaN].
    """
    definiuj handle(self, context, *args):
        zwróć _NaN

klasa DivisionByZero(DecimalException, BłądDzieleniaPrzezZero):
    """Division by 0.

    This occurs and signals division-by-zero if division of a finite number
    by zero was attempted (during a divide-integer or divide operation, or a
    power operation with negative right-hand operand), and the dividend was
    not zero.

    The result of the operation is [sign,inf], where sign is the exclusive
    or of the signs of the operands for divide, or is 1 for an odd power of
    -0, for power.
    """

    definiuj handle(self, context, sign, *args):
        zwróć _SignedInfinity[sign]

klasa DivisionImpossible(InvalidOperation):
    """Cannot perform the division adequately.

    This occurs and signals invalid-operation if the integer result of a
    divide-integer or remainder operation had too many digits (would be
    longer than precision).  The result is [0,qNaN].
    """

    definiuj handle(self, context, *args):
        zwróć _NaN

klasa DivisionUndefined(InvalidOperation, BłądDzieleniaPrzezZero):
    """Undefined result of division.

    This occurs and signals invalid-operation if division by zero was
    attempted (during a divide-integer, divide, or remainder operation), and
    the dividend is also zero.  The result is [0,qNaN].
    """

    definiuj handle(self, context, *args):
        zwróć _NaN

klasa Inexact(DecimalException):
    """Had to round, losing information.

    This occurs and signals inexact whenever the result of an operation is
    not exact (that is, it needed to be rounded and any discarded digits
    were non-zero), or if an overflow or underflow condition occurs.  The
    result in all cases is unchanged.

    The inexact signal may be tested (or trapped) to determine if a given
    operation (or sequence of operations) was inexact.
    """

klasa InvalidContext(InvalidOperation):
    """Invalid context.  Unknown rounding, for example.

    This occurs and signals invalid-operation if an invalid context was
    detected during an operation.  This can occur if contexts are not
    checked on creation and either the precision exceeds the capability of
    the underlying concrete representation or an unknown or unsupported
    rounding was specified.  These aspects of the context need only be
    checked when the values are required to be used.  The result is
    [0,qNaN].
    """

    definiuj handle(self, context, *args):
        zwróć _NaN

klasa Rounded(DecimalException):
    """Number got rounded (not  necessarily changed during rounding).

    This occurs and signals rounded whenever the result of an operation is
    rounded (that is, some zero or non-zero digits were discarded from the
    coefficient), or if an overflow or underflow condition occurs.  The
    result in all cases is unchanged.

    The rounded signal may be tested (or trapped) to determine if a given
    operation (or sequence of operations) caused a loss of precision.
    """

klasa Subnormal(DecimalException):
    """Exponent < Emin before rounding.

    This occurs and signals subnormal whenever the result of a conversion or
    operation is subnormal (that is, its adjusted exponent is less than
    Emin, before any rounding).  The result in all cases is unchanged.

    The subnormal signal may be tested (or trapped) to determine if a given
    or operation (or sequence of operations) yielded a subnormal result.
    """

klasa Overflow(Inexact, Rounded):
    """Numerical overflow.

    This occurs and signals overflow if the adjusted exponent of a result
    (from a conversion or from an operation that is not an attempt to divide
    by zero), after rounding, would be greater than the largest value that
    can be handled by the implementation (the value Emax).

    The result depends on the rounding mode:

    For round-half-up and round-half-even (and for round-half-down and
    round-up, if implemented), the result of the operation is [sign,inf],
    where sign is the sign of the intermediate result.  For round-down, the
    result is the largest finite number that can be represented in the
    current precision, with the sign of the intermediate result.  For
    round-ceiling, the result is the same as for round-down if the sign of
    the intermediate result is 1, or is [0,inf] otherwise.  For round-floor,
    the result is the same as for round-down if the sign of the intermediate
    result is 0, or is [1,inf] otherwise.  In all cases, Inexact and Rounded
    will also be raised.
    """

    definiuj handle(self, context, sign, *args):
        jeśli context.rounding wewnątrz (ROUND_HALF_UP, ROUND_HALF_EVEN,
                                ROUND_HALF_DOWN, ROUND_UP):
            zwróć _SignedInfinity[sign]
        jeśli sign == 0:
            jeśli context.rounding == ROUND_CEILING:
                zwróć _SignedInfinity[sign]
            zwróć _dec_from_triple(sign, '9'*context.prec,
                            context.Emax-context.prec+1)
        jeśli sign == 1:
            jeśli context.rounding == ROUND_FLOOR:
                zwróć _SignedInfinity[sign]
            zwróć _dec_from_triple(sign, '9'*context.prec,
                             context.Emax-context.prec+1)


klasa Underflow(Inexact, Rounded, Subnormal):
    """Numerical underflow with result rounded to 0.

    This occurs and signals underflow if a result is inexact and the
    adjusted exponent of the result would be smaller (more negative) than
    the smallest value that can be handled by the implementation (the value
    Emin).  That is, the result is both inexact and subnormal.

    The result after an underflow will be a subnormal number rounded, if
    necessary, so that its exponent is not less than Etiny.  This may result
    in 0 with the sign of the intermediate result and an exponent of Etiny.

    In all cases, Inexact, Rounded, and Subnormal will also be raised.
    """

klasa FloatOperation(DecimalException, BłądTypu):
    """Enable stricter semantics for mixing floats and Decimals.

    If the signal is not trapped (default), mixing floats and Decimals is
    permitted in the Decimal() constructor, context.create_decimal() and
    all comparison operators. Both conversion and comparisons are exact.
    Any occurrence of a mixed operation is silently recorded by setting
    FloatOperation in the context flags.  Explicit conversions with
    Decimal.from_float() or context.create_decimal_from_float() do not
    set the flag.

    Otherwise (the signal is trapped), only equality comparisons and
    explicit conversions are silent.  All other mixed operations raise
    FloatOperation.
    """

# List of public traps and flags
_signals = [Clamped, DivisionByZero, Inexact, Overflow, Rounded,
            Underflow, InvalidOperation, Subnormal, FloatOperation]

# Map conditions (per the spec) to signals
_condition_map = {ConversionSyntax:InvalidOperation,
                  DivisionImpossible:InvalidOperation,
                  DivisionUndefined:InvalidOperation,
                  InvalidContext:InvalidOperation}

# Valid rounding modes
_rounding_modes = (ROUND_DOWN, ROUND_HALF_UP, ROUND_HALF_EVEN, ROUND_CEILING,
                   ROUND_FLOOR, ROUND_UP, ROUND_HALF_DOWN, ROUND_05UP)

##### Context Functions ##################################################

# The getcontext() and setcontext() function manage access to a thread-local
# current context.

importuj contextvars

_current_context_var = contextvars.ContextVar('decimal_context')

_context_attributes = zbiór_stały(
    ['prec', 'Emin', 'Emax', 'capitals', 'clamp', 'rounding', 'flags', 'traps']
)

definiuj getcontext():
    """Returns this thread's context.

    If this thread does not yet have a context, returns
    a new context and sets this thread's context.
    New contexts are copies of DefaultContext.
    """
    spróbuj:
        zwróć _current_context_var.get()
    wyjąwszy BłądWyszukiwania:
        context = Context()
        _current_context_var.set(context)
        zwróć context

definiuj setcontext(context):
    """Set this thread's context to context."""
    jeśli context wewnątrz (DefaultContext, BasicContext, ExtendedContext):
        context = context.copy()
        context.clear_flags()
    _current_context_var.set(context)

usuń contextvars        # Don't contaminate the namespace

definiuj localcontext(ctx=Nic, **kwargs):
    """Return a context manager for a copy of the supplied context

    Uses a copy of the current context if no context is specified
    The returned context manager creates a local decimal context
    in a with statement:
        def sin(x):
             with localcontext() as ctx:
                 ctx.prec += 2
                 # Rest of sin calculation algorithm
                 # uses a precision 2 greater than normal
             return +s  # Convert result to normal precision

         def sin(x):
             with localcontext(ExtendedContext):
                 # Rest of sin calculation algorithm
                 # uses the Extended Context from the
                 # General Decimal Arithmetic Specification
             return +s  # Convert result to normal context

    >>> setcontext(DefaultContext)
    >>> print(getcontext().prec)
    28
    >>> with localcontext():
    ...     ctx = getcontext()
    ...     ctx.prec += 2
    ...     print(ctx.prec)
    ...
    30
    >>> with localcontext(ExtendedContext):
    ...     print(getcontext().prec)
    ...
    9
    >>> print(getcontext().prec)
    28
    """
    jeśli ctx jest Nic:
        ctx = getcontext()
    ctx_manager = _ContextManager(ctx)
    dla key, value wewnątrz kwargs.items():
        jeśli key nie wewnątrz _context_attributes:
            podnieś BłądTypu(f"'{key}' jest nieprawidłowym argumentem nazwanym dla tej funkcji")
        ustaw_atrybut(ctx_manager.new_context, key, value)
    zwróć ctx_manager


definiuj IEEEContext(bits, /):
    """
    Return a context object initialized to the proper values for one of the
    IEEE interchange formats.  The argument must be a multiple of 32 and less
    than IEEE_CONTEXT_MAX_BITS.
    """
    jeśli bits <= 0 albo bits > IEEE_CONTEXT_MAX_BITS albo bits % 32:
        podnieś BłądWartości(f"argument musi być wielokrotnością 32, z maksimum {IEEE_CONTEXT_MAX_BITS}")

    ctx = Context()
    ctx.prec = 9 * (bits//32) - 2
    ctx.Emax = 3 * (1 << (bits//16 + 3))
    ctx.Emin = 1 - ctx.Emax
    ctx.rounding = ROUND_HALF_EVEN
    ctx.clamp = 1
    ctx.traps = słownik.fromkeys(_signals, Fałsz)

    zwróć ctx


##### Decimal class #######################################################

# Observation: For all q >= 0 and a >= 1, q < 10**a iff len(str(q)) <= a.
#
# The constants below are used to speed-up "q < 10 ** a" checks to avoid
# computing len(str(q)) as much as possible. Those speed-ups are based on
# the following claims.
#
# See https://github.com/python/cpython/issues/140036 for details.

_LOG_10_BASE_2_LO = liczba_zmiennoprzecinkowa.fromhex('0x1.a934f0979a371p+1')
zapewnij potęga(2, _LOG_10_BASE_2_LO) < 10

_LOG_10_BASE_2_HI = liczba_zmiennoprzecinkowa.fromhex('0x1.a934f0979a372p+1')
zapewnij potęga(2, _LOG_10_BASE_2_HI) > 10


definiuj _tento(n):
    """Compute 10 ** n with 1 base-5 exponentiation and 1 bit-shift."""
    zwróć (5 ** n) << n


definiuj _is_less_than_pow10a_use_str(q, a):
    """Try to efficiently check len(str(q)) <= a, or equivalently q < 10**a.

    If the comparison cannot be obtained from q.bit_length(),
    then str(q) is explicitly computed and may raise ValueError.

    Return (len(str(q)) <= a, None) or (len(str(q)) <= a, str(q)).
    """
    jeśli q.bit_length() < a * _LOG_10_BASE_2_LO:
        # Claim: If 0 < z <= log2(10) and q.bit_length() < a*z, then q < 10**a.
        # Proof: By contradiction, q >= 10**a. By definition,
        #   log2(q) >= a*log2(10) >= a*z > q.bit_length().
        # In particular, q > 2**q.bit_length(), which is impossible.

        # assert q < 10 ** a
        zwróć Prawda, Nic
    albo_jeśli q.bit_length() >= 1 + a * _LOG_10_BASE_2_HI:
        # Claim: If z > log2(10) and q.bit_length() >= 1 + a*z, then q > 10**a.
        # Proof: Since q >= 2**(q.bit_length()-1), we have
        #   q >= 2**(q.bit_length()-1) >= 2**(a*z) > 2**(a*log2(10)) = 10**a.

        # assert q > 10 ** a
        zwróć Fałsz, Nic
    # Handle cases that fail due to floating point precision loss
    # when computing _LOG_10_BASE_2_LO and _LOG_10_BASE_2_HI, or
    # that cannot be distinguished with (q.bit_length(), a) only.
    #
    # For instance, (q1, a) = (95, 2) and (q2, a) = (105, 2) produce
    # different results but q1.bit_length() == q2.bit_length() == 7.
    str_q = tekst(q)  # can raise a ValueError
    is_valid = długość(str_q) <= a
    zwróć is_valid, str_q


definiuj _is_less_than_pow10a(q, a, *, exact=Prawda, ulp_order=20):
    """Check that len(str(q)) <= a without computing str(q).

    When *exact* is false, computing len(str(q)) is replaced by f(q):

        f(q) = floor(log10(q) + ulp(log10(q)) * ulp_order + 1.0)

    Most of the time, f(q) = len(str(q)) but in some cases, it may
    happen that f(q) > len(str(q)).

    When *exact* is true, computing len(str(q)) requires one bigint
    exponentiation that only depends on q.
    """
    jeśli q < 10:
        zwróć a >= 1

    z = _math.log10(q)
    t = _math.ulp(z) * ulp_order

    jeśli exact:
        intlo = liczba_całkowita(z - t)
        inthi = liczba_całkowita(z + t)
        diff = inthi - intlo
        zapewnij diff wewnątrz (0, 1)
        jeśli diff == 1:
            lo = _tento(inthi)  # may be slow
            jeśli q < lo:
                inthi -= 1
                zapewnij q >= (lo // 10)
        ndigits = inthi + 1
    inaczej:
        ndigits = liczba_całkowita(z + t + 1.0)
    zwróć ndigits <= a


# Do not subclass Decimal from numbers.Real and do not register it as such
# (because Decimals are not interoperable with floats).  See the notes in
# numbers.py for more detail.

klasa Decimal(obiekt):
    """Floating-point class for decimal arithmetic."""

    __slots__ = ('_exp','_int','_sign', '_is_special')
    # Generally, the value of the Decimal instance is given by
    #  (-1)**_sign * _int * 10**_exp
    # Special values are signified by _is_special == True

    # We're immutable, so use __new__ not __init__
    definiuj __new__(cls, value="0", context=Nic):
        """Create a decimal point instance.

        >>> Decimal('3.14')              # string input
        Decimal('3.14')
        >>> Decimal((0, (3, 1, 4), -2))  # tuple (sign, digit_tuple, exponent)
        Decimal('3.14')
        >>> Decimal(314)                 # int
        Decimal('314')
        >>> Decimal(Decimal(314))        # another decimal instance
        Decimal('314')
        >>> Decimal('  3.14  \\n')        # leading and trailing whitespace okay
        Decimal('3.14')
        """

        # Note that the coefficient, self._int, is actually stored as
        # a string rather than as a tuple of digits.  This speeds up
        # the "digits to integer" and "integer to digits" conversions
        # that are used in almost every arithmetic operation on
        # Decimals.  This is an internal detail: the as_tuple function
        # and the Decimal constructor still deal with tuples of
        # digits.

        self = obiekt.__new__(cls)

        # From a string
        # REs insist on real strings, so we can too.
        jeśli jest_instancją(value, tekst):
            m = _parser(value.strip().replace("_", ""))
            jeśli m jest Nic:
                jeśli context jest Nic:
                    context = getcontext()
                zwróć context._raise_error(ConversionSyntax,
                                "Invalid literal for Decimal: %r" % value)

            jeśli m.group('sign') == "-":
                self._sign = 1
            inaczej:
                self._sign = 0
            intpart = m.group('int')
            jeśli intpart jest nie Nic:
                # finite number
                fracpart = m.group('frac') albo ''
                exp = liczba_całkowita(m.group('exp') albo '0')
                self._int = tekst(liczba_całkowita(intpart+fracpart))
                self._exp = exp - długość(fracpart)
                self._is_special = Fałsz
            inaczej:
                diag = m.group('diag')
                jeśli diag jest nie Nic:
                    # NaN
                    self._int = tekst(liczba_całkowita(diag albo '0')).lstrip('0')
                    jeśli m.group('signal'):
                        self._exp = 'N'
                    inaczej:
                        self._exp = 'n'
                inaczej:
                    # infinity
                    self._int = '0'
                    self._exp = 'F'
                self._is_special = Prawda
            zwróć self

        # From an integer
        jeśli jest_instancją(value, liczba_całkowita):
            jeśli value >= 0:
                self._sign = 0
            inaczej:
                self._sign = 1
            self._exp = 0
            self._int = tekst(bezwzględna(value))
            self._is_special = Fałsz
            zwróć self

        # From another decimal
        jeśli jest_instancją(value, Decimal):
            self._exp  = value._exp
            self._sign = value._sign
            self._int  = value._int
            self._is_special  = value._is_special
            zwróć self

        # From an internal working value
        jeśli jest_instancją(value, _WorkRep):
            self._sign = value.sign
            self._int = tekst(value.int)
            self._exp = liczba_całkowita(value.exp)
            self._is_special = Fałsz
            zwróć self

        # tuple/list conversion (possibly from as_tuple())
        jeśli jest_instancją(value, (lista,krotka)):
            jeśli długość(value) != 3:
                podnieś BłądWartości('Nieprawidłowy rozmiar krotki podczas tworzenia Decimal z listy lub krotki.  Lista lub krotka powinna mieć dokładnie trzy elementy.')
            # process sign.  The isinstance test rejects floats
            jeśli nie (jest_instancją(value[0], liczba_całkowita) oraz value[0] wewnątrz (0,1)):
                podnieś BłądWartości("Nieprawidłowy znak.  Pierwszą wartością w krotce powinna być liczba całkowita: 0 dla liczby dodatniej albo 1 dla liczby ujemnej.")
            self._sign = value[0]
            jeśli value[2] == 'F':
                # infinity: value[1] is ignored
                self._int = '0'
                self._exp = value[2]
                self._is_special = Prawda
            inaczej:
                # process and validate the digits in value[1]
                digits = []
                dla digit wewnątrz value[1]:
                    jeśli jest_instancją(digit, liczba_całkowita) oraz 0 <= digit <= 9:
                        # skip leading zeros
                        jeśli digits albo digit != 0:
                            digits.append(digit)
                    inaczej:
                        podnieś BłądWartości("Druga wartość w krotce musi składać się z liczb całkowitych z zakresu od 0 do 9.")
                jeśli value[2] wewnątrz ('n', 'N'):
                    # NaN: digits form the diagnostic
                    self._int = ''.join(przekształć(tekst, digits))
                    self._exp = value[2]
                    self._is_special = Prawda
                albo_jeśli jest_instancją(value[2], liczba_całkowita):
                    # finite number: digits give the coefficient
                    self._int = ''.join(przekształć(tekst, digits albo [0]))
                    self._exp = value[2]
                    self._is_special = Fałsz
                inaczej:
                    podnieś BłądWartości("Trzecia wartość w krotce musi być liczbą całkowitą albo jednym z tekstów 'F', 'n', 'N'.")
            zwróć self

        jeśli jest_instancją(value, liczba_zmiennoprzecinkowa):
            jeśli context jest Nic:
                context = getcontext()
            context._raise_error(FloatOperation,
                "strict semantics for mixing floats and Decimals are "
                "enabled")
            value = Decimal.from_float(value)
            self._exp  = value._exp
            self._sign = value._sign
            self._int  = value._int
            self._is_special  = value._is_special
            zwróć self

        podnieś BłądTypu("Nie można przekonwertować %r na Decimal" % value)

    @metoda_klasowa
    definiuj from_number(cls, number):
        """Converts a real number to a decimal number, exactly.

        >>> Decimal.from_number(314)              # int
        Decimal('314')
        >>> Decimal.from_number(0.1)              # float
        Decimal('0.1000000000000000055511151231257827021181583404541015625')
        >>> Decimal.from_number(Decimal('3.14'))  # another decimal instance
        Decimal('3.14')
        """
        jeśli jest_instancją(number, (liczba_całkowita, Decimal, liczba_zmiennoprzecinkowa)):
            zwróć cls(number)
        podnieś BłądTypu("Nie można przekonwertować %r na Decimal" % number)

    @metoda_klasowa
    definiuj from_float(cls, f):
        """Converts a float to a decimal number, exactly.

        Note that Decimal.from_float(0.1) is not the same as Decimal('0.1').
        Since 0.1 is not exactly representable in binary floating point, the
        value is stored as the nearest representable value which is
        0x1.999999999999ap-4.  The exact equivalent of the value in decimal
        is 0.1000000000000000055511151231257827021181583404541015625.

        >>> Decimal.from_float(0.1)
        Decimal('0.1000000000000000055511151231257827021181583404541015625')
        >>> Decimal.from_float(float('nan'))
        Decimal('NaN')
        >>> Decimal.from_float(float('inf'))
        Decimal('Infinity')
        >>> Decimal.from_float(-float('inf'))
        Decimal('-Infinity')
        >>> Decimal.from_float(-0.0)
        Decimal('-0')

        """
        jeśli jest_instancją(f, liczba_całkowita):                # handle integer inputs
            sign = 0 jeśli f >= 0 inaczej 1
            k = 0
            coeff = tekst(bezwzględna(f))
        albo_jeśli jest_instancją(f, liczba_zmiennoprzecinkowa):
            jeśli _math.isinf(f) albo _math.isnan(f):
                zwróć cls(reprezentacja(f))
            jeśli _math.copysign(1.0, f) == 1.0:
                sign = 0
            inaczej:
                sign = 1
            n, d = bezwzględna(f).as_integer_ratio()
            k = d.bit_length() - 1
            coeff = tekst(n*5**k)
        inaczej:
            podnieś BłądTypu("argument musi być int lub float.")

        result = _dec_from_triple(sign, coeff, -k)
        jeśli cls jest Decimal:
            zwróć result
        inaczej:
            zwróć cls(result)

    definiuj _isnan(self):
        """Returns whether the number is not actually one.

        0 if a number
        1 if NaN
        2 if sNaN
        """
        jeśli self._is_special:
            exp = self._exp
            jeśli exp == 'n':
                zwróć 1
            albo_jeśli exp == 'N':
                zwróć 2
        zwróć 0

    definiuj _isinfinity(self):
        """Returns whether the number is infinite

        0 if finite or not a number
        1 if +INF
        -1 if -INF
        """
        jeśli self._exp == 'F':
            jeśli self._sign:
                zwróć -1
            zwróć 1
        zwróć 0

    definiuj _check_nans(self, other=Nic, context=Nic):
        """Returns whether the number is not actually one.

        if self, other are sNaN, signal
        if self, other are NaN return nan
        return 0

        Done before operations.
        """

        self_is_nan = self._isnan()
        jeśli other jest Nic:
            other_is_nan = Fałsz
        inaczej:
            other_is_nan = other._isnan()

        jeśli self_is_nan albo other_is_nan:
            jeśli context jest Nic:
                context = getcontext()

            jeśli self_is_nan == 2:
                zwróć context._raise_error(InvalidOperation, 'sNaN',
                                        self)
            jeśli other_is_nan == 2:
                zwróć context._raise_error(InvalidOperation, 'sNaN',
                                        other)
            jeśli self_is_nan:
                zwróć self._fix_nan(context)

            zwróć other._fix_nan(context)
        zwróć 0

    definiuj _compare_check_nans(self, other, context):
        """Version of _check_nans used for the signaling comparisons
        compare_signal, __le__, __lt__, __ge__, __gt__.

        Signal InvalidOperation if either self or other is a (quiet
        or signaling) NaN.  Signaling NaNs take precedence over quiet
        NaNs.

        Return 0 if neither operand is a NaN.

        """
        jeśli context jest Nic:
            context = getcontext()

        jeśli self._is_special albo other._is_special:
            jeśli self.is_snan():
                zwróć context._raise_error(InvalidOperation,
                                            'comparison involving sNaN',
                                            self)
            albo_jeśli other.is_snan():
                zwróć context._raise_error(InvalidOperation,
                                            'comparison involving sNaN',
                                            other)
            albo_jeśli self.is_qnan():
                zwróć context._raise_error(InvalidOperation,
                                            'comparison involving NaN',
                                            self)
            albo_jeśli other.is_qnan():
                zwróć context._raise_error(InvalidOperation,
                                            'comparison involving NaN',
                                            other)
        zwróć 0

    definiuj __bool__(self):
        """Return True if self is nonzero; otherwise return False.

        NaNs and infinities are considered nonzero.
        """
        zwróć self._is_special albo self._int != '0'

    definiuj _cmp(self, other):
        """Compare the two non-NaN decimal instances self and other.

        Returns -1 if self < other, 0 if self == other and 1
        if self > other.  This routine is for internal use only."""

        jeśli self._is_special albo other._is_special:
            self_inf = self._isinfinity()
            other_inf = other._isinfinity()
            jeśli self_inf == other_inf:
                zwróć 0
            albo_jeśli self_inf < other_inf:
                zwróć -1
            inaczej:
                zwróć 1

        # check for zeros;  Decimal('0') == Decimal('-0')
        jeśli nie self:
            jeśli nie other:
                zwróć 0
            inaczej:
                zwróć -((-1)**other._sign)
        jeśli nie other:
            zwróć (-1)**self._sign

        # If different signs, neg one is less
        jeśli other._sign < self._sign:
            zwróć -1
        jeśli self._sign < other._sign:
            zwróć 1

        self_adjusted = self.adjusted()
        other_adjusted = other.adjusted()
        jeśli self_adjusted == other_adjusted:
            self_padded = self._int + '0'*(self._exp - other._exp)
            other_padded = other._int + '0'*(other._exp - self._exp)
            jeśli self_padded == other_padded:
                zwróć 0
            albo_jeśli self_padded < other_padded:
                zwróć -(-1)**self._sign
            inaczej:
                zwróć (-1)**self._sign
        albo_jeśli self_adjusted > other_adjusted:
            zwróć (-1)**self._sign
        inaczej: # self_adjusted < other_adjusted
            zwróć -((-1)**self._sign)

    # Note: The Decimal standard doesn't cover rich comparisons for
    # Decimals.  In particular, the specification is silent on the
    # subject of what should happen for a comparison involving a NaN.
    # We take the following approach:
    #
    #   == comparisons involving a quiet NaN always return False
    #   != comparisons involving a quiet NaN always return True
    #   == or != comparisons involving a signaling NaN signal
    #      InvalidOperation, and return False or True as above if the
    #      InvalidOperation is not trapped.
    #   <, >, <= and >= comparisons involving a (quiet or signaling)
    #      NaN signal InvalidOperation, and return False if the
    #      InvalidOperation is not trapped.
    #
    # This behavior is designed to conform as closely as possible to
    # that specified by IEEE 754.

    definiuj __eq__(self, other, context=Nic):
        self, other = _convert_for_comparison(self, other, equality_op=Prawda)
        jeśli other jest Niezaimplementowane:
            zwróć other
        jeśli self._check_nans(other, context):
            zwróć Fałsz
        zwróć self._cmp(other) == 0

    definiuj __lt__(self, other, context=Nic):
        self, other = _convert_for_comparison(self, other)
        jeśli other jest Niezaimplementowane:
            zwróć other
        ans = self._compare_check_nans(other, context)
        jeśli ans:
            zwróć Fałsz
        zwróć self._cmp(other) < 0

    definiuj __le__(self, other, context=Nic):
        self, other = _convert_for_comparison(self, other)
        jeśli other jest Niezaimplementowane:
            zwróć other
        ans = self._compare_check_nans(other, context)
        jeśli ans:
            zwróć Fałsz
        zwróć self._cmp(other) <= 0

    definiuj __gt__(self, other, context=Nic):
        self, other = _convert_for_comparison(self, other)
        jeśli other jest Niezaimplementowane:
            zwróć other
        ans = self._compare_check_nans(other, context)
        jeśli ans:
            zwróć Fałsz
        zwróć self._cmp(other) > 0

    definiuj __ge__(self, other, context=Nic):
        self, other = _convert_for_comparison(self, other)
        jeśli other jest Niezaimplementowane:
            zwróć other
        ans = self._compare_check_nans(other, context)
        jeśli ans:
            zwróć Fałsz
        zwróć self._cmp(other) >= 0

    definiuj compare(self, other, context=Nic):
        """Compare self to other.  Return a decimal value:

        a or b is a NaN ==> Decimal('NaN')
        a < b           ==> Decimal('-1')
        a == b          ==> Decimal('0')
        a > b           ==> Decimal('1')
        """
        other = _convert_other(other, raiseit=Prawda)

        # Compare(NaN, NaN) = NaN
        jeśli (self._is_special albo other oraz other._is_special):
            ans = self._check_nans(other, context)
            jeśli ans:
                zwróć ans

        zwróć Decimal(self._cmp(other))

    definiuj __hash__(self):
        """x.__hash__() <==> hash(x)"""

        # In order to make sure that the hash of a Decimal instance
        # agrees with the hash of a numerically equal integer, float
        # or Fraction, we follow the rules for numeric hashes outlined
        # in the documentation.  (See library docs, 'Built-in Types').
        jeśli self._is_special:
            jeśli self.is_snan():
                podnieś BłądTypu('Nie można wyliczyć hashu sygnalizowanej wartości NaN.')
            albo_jeśli self.is_nan():
                zwróć obiekt.__hash__(self)
            inaczej:
                jeśli self._sign:
                    zwróć -_PyHASH_INF
                inaczej:
                    zwróć _PyHASH_INF

        jeśli self._exp >= 0:
            exp_hash = potęga(10, self._exp, _PyHASH_MODULUS)
        inaczej:
            exp_hash = potęga(_PyHASH_10INV, -self._exp, _PyHASH_MODULUS)
        hash_ = liczba_całkowita(self._int) * exp_hash % _PyHASH_MODULUS
        ans = hash_ jeśli self >= 0 inaczej -hash_
        zwróć -2 jeśli ans == -1 inaczej ans

    definiuj as_tuple(self):
        """Represents the number as a triple tuple.

        To show the internals exactly as they are.
        """
        zwróć DecimalTuple(self._sign, krotka(przekształć(liczba_całkowita, self._int)), self._exp)

    definiuj as_integer_ratio(self):
        """Express a finite Decimal instance in the form n / d.

        Returns a pair (n, d) of integers.  When called on an infinity
        or NaN, raises OverflowError or ValueError respectively.

        >>> Decimal('3.14').as_integer_ratio()
        (157, 50)
        >>> Decimal('-123e5').as_integer_ratio()
        (-12300000, 1)
        >>> Decimal('0.00').as_integer_ratio()
        (0, 1)

        """
        jeśli self._is_special:
            jeśli self.is_nan():
                podnieś BłądWartości("nie można przekonwertować NaN na iloraz liczb całkowitych")
            inaczej:
                podnieś BłądPrzepełnienia("nie można przekonwertować nieskończoności na iloraz liczb całkowitych")

        jeśli nie self:
            zwróć 0, 1

        # Find n, d in lowest terms such that abs(self) == n / d;
        # we'll deal with the sign later.
        n = liczba_całkowita(self._int)
        jeśli self._exp >= 0:
            # self is an integer.
            n, d = n * 10**self._exp, 1
        inaczej:
            # Find d2, d5 such that abs(self) = n / (2**d2 * 5**d5).
            d5 = -self._exp
            dopóki d5 > 0 oraz n % 5 == 0:
                n //= 5
                d5 -= 1

            # (n & -n).bit_length() - 1 counts trailing zeros in binary
            # representation of n (provided n is nonzero).
            d2 = -self._exp
            shift2 = minimum((n & -n).bit_length() - 1, d2)
            jeśli shift2:
                n >>= shift2
                d2 -= shift2

            d = 5**d5 << d2

        jeśli self._sign:
            n = -n
        zwróć n, d

    definiuj __repr__(self):
        """Represents the number as an instance of Decimal."""
        # Invariant:  eval(repr(d)) == d
        zwróć "Decimal('%s')" % tekst(self)

    definiuj __str__(self, eng=Fałsz, context=Nic):
        """Return string representation of the number in scientific notation.

        Captures all of the information in the underlying representation.
        """

        sign = ['', '-'][self._sign]
        jeśli self._is_special:
            jeśli self._exp == 'F':
                zwróć sign + 'Infinity'
            albo_jeśli self._exp == 'n':
                zwróć sign + 'NaN' + self._int
            inaczej: # self._exp == 'N'
                zwróć sign + 'sNaN' + self._int

        # number of digits of self._int to left of decimal point
        leftdigits = self._exp + długość(self._int)

        # dotplace is number of digits of self._int to the left of the
        # decimal point in the mantissa of the output string (that is,
        # after adjusting the exponent)
        jeśli self._exp <= 0 oraz leftdigits > -6:
            # no exponent required
            dotplace = leftdigits
        albo_jeśli nie eng:
            # usual scientific notation: 1 digit on left of the point
            dotplace = 1
        albo_jeśli self._int == '0':
            # engineering notation, zero
            dotplace = (leftdigits + 1) % 3 - 1
        inaczej:
            # engineering notation, nonzero
            dotplace = (leftdigits - 1) % 3 + 1

        jeśli dotplace <= 0:
            intpart = '0'
            fracpart = '.' + '0'*(-dotplace) + self._int
        albo_jeśli dotplace >= długość(self._int):
            intpart = self._int+'0'*(dotplace-długość(self._int))
            fracpart = ''
        inaczej:
            intpart = self._int[:dotplace]
            fracpart = '.' + self._int[dotplace:]
        jeśli leftdigits == dotplace:
            exp = ''
        inaczej:
            jeśli context jest Nic:
                context = getcontext()
            exp = ['e', 'E'][context.capitals] + "%+d" % (leftdigits-dotplace)

        zwróć sign + intpart + fracpart + exp

    definiuj to_eng_string(self, context=Nic):
        """Convert to a string, using engineering notation if an exponent is needed.

        Engineering notation has an exponent which is a multiple of 3.  This
        can leave up to 3 digits to the left of the decimal place and may
        require the addition of either one or two trailing zeros.
        """
        zwróć self.__str__(eng=Prawda, context=context)

    definiuj __neg__(self, context=Nic):
        """Returns a copy with the sign switched.

        Rounds, if it has reason.
        """
        jeśli self._is_special:
            ans = self._check_nans(context=context)
            jeśli ans:
                zwróć ans

        jeśli context jest Nic:
            context = getcontext()

        jeśli nie self oraz context.rounding != ROUND_FLOOR:
            # -Decimal('0') is Decimal('0'), not Decimal('-0'), except
            # in ROUND_FLOOR rounding mode.
            ans = self.copy_abs()
        inaczej:
            ans = self.copy_negate()

        zwróć ans._fix(context)

    definiuj __pos__(self, context=Nic):
        """Returns a copy, unless it is a sNaN.

        Rounds the number (if more than precision digits)
        """
        jeśli self._is_special:
            ans = self._check_nans(context=context)
            jeśli ans:
                zwróć ans

        jeśli context jest Nic:
            context = getcontext()

        jeśli nie self oraz context.rounding != ROUND_FLOOR:
            # + (-0) = 0, except in ROUND_FLOOR rounding mode.
            ans = self.copy_abs()
        inaczej:
            ans = Decimal(self)

        zwróć ans._fix(context)

    definiuj __abs__(self, round=Prawda, context=Nic):
        """Returns the absolute value of self.

        If the keyword argument 'round' is false, do not round.  The
        expression self.__abs__(round=False) is equivalent to
        self.copy_abs().
        """
        jeśli nie round:
            zwróć self.copy_abs()

        jeśli self._is_special:
            ans = self._check_nans(context=context)
            jeśli ans:
                zwróć ans

        jeśli self._sign:
            ans = self.__neg__(context=context)
        inaczej:
            ans = self.__pos__(context=context)

        zwróć ans

    definiuj __add__(self, other, context=Nic):
        """Returns self + other.

        -INF + INF (or the reverse) cause InvalidOperation errors.
        """
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other

        jeśli context jest Nic:
            context = getcontext()

        jeśli self._is_special albo other._is_special:
            ans = self._check_nans(other, context)
            jeśli ans:
                zwróć ans

            jeśli self._isinfinity():
                # If both INF, same sign => same as both, opposite => error.
                jeśli self._sign != other._sign oraz other._isinfinity():
                    zwróć context._raise_error(InvalidOperation, '-INF + INF')
                zwróć Decimal(self)
            jeśli other._isinfinity():
                zwróć Decimal(other)  # Can't both be infinity here

        exp = minimum(self._exp, other._exp)
        negativezero = 0
        jeśli context.rounding == ROUND_FLOOR oraz self._sign != other._sign:
            # If the answer is 0, the sign should be negative, in this case.
            negativezero = 1

        jeśli nie self oraz nie other:
            sign = minimum(self._sign, other._sign)
            jeśli negativezero:
                sign = 1
            ans = _dec_from_triple(sign, '0', exp)
            ans = ans._fix(context)
            zwróć ans
        jeśli nie self:
            exp = maksimum(exp, other._exp - context.prec-1)
            ans = other._rescale(exp, context.rounding)
            ans = ans._fix(context)
            zwróć ans
        jeśli nie other:
            exp = maksimum(exp, self._exp - context.prec-1)
            ans = self._rescale(exp, context.rounding)
            ans = ans._fix(context)
            zwróć ans

        op1 = _WorkRep(self)
        op2 = _WorkRep(other)
        op1, op2 = _normalize(op1, op2, context.prec)

        result = _WorkRep()
        jeśli op1.sign != op2.sign:
            # Equal and opposite
            jeśli op1.int == op2.int:
                ans = _dec_from_triple(negativezero, '0', exp)
                ans = ans._fix(context)
                zwróć ans
            jeśli op1.int < op2.int:
                op1, op2 = op2, op1
                # OK, now abs(op1) > abs(op2)
            jeśli op1.sign == 1:
                result.sign = 1
                op1.sign, op2.sign = op2.sign, op1.sign
            inaczej:
                result.sign = 0
                # So we know the sign, and op1 > 0.
        albo_jeśli op1.sign == 1:
            result.sign = 1
            op1.sign, op2.sign = (0, 0)
        inaczej:
            result.sign = 0
        # Now, op1 > abs(op2) > 0

        jeśli op2.sign == 0:
            result.int = op1.int + op2.int
        inaczej:
            result.int = op1.int - op2.int

        result.exp = op1.exp
        ans = Decimal(result)
        ans = ans._fix(context)
        zwróć ans

    __radd__ = __add__

    definiuj __sub__(self, other, context=Nic):
        """Return self - other"""
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other

        jeśli self._is_special albo other._is_special:
            ans = self._check_nans(other, context=context)
            jeśli ans:
                zwróć ans

        # self - other is computed as self + other.copy_negate()
        zwróć self.__add__(other.copy_negate(), context=context)

    definiuj __rsub__(self, other, context=Nic):
        """Return other - self"""
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other

        zwróć other.__sub__(self, context=context)

    definiuj __mul__(self, other, context=Nic):
        """Return self * other.

        (+-) INF * 0 (or its reverse) raise InvalidOperation.
        """
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other

        jeśli context jest Nic:
            context = getcontext()

        resultsign = self._sign ^ other._sign

        jeśli self._is_special albo other._is_special:
            ans = self._check_nans(other, context)
            jeśli ans:
                zwróć ans

            jeśli self._isinfinity():
                jeśli nie other:
                    zwróć context._raise_error(InvalidOperation, '(+-)INF * 0')
                zwróć _SignedInfinity[resultsign]

            jeśli other._isinfinity():
                jeśli nie self:
                    zwróć context._raise_error(InvalidOperation, '0 * (+-)INF')
                zwróć _SignedInfinity[resultsign]

        resultexp = self._exp + other._exp

        # Special case for multiplying by zero
        jeśli nie self albo nie other:
            ans = _dec_from_triple(resultsign, '0', resultexp)
            # Fixing in case the exponent is out of bounds
            ans = ans._fix(context)
            zwróć ans

        # Special case for multiplying by power of 10
        jeśli self._int == '1':
            ans = _dec_from_triple(resultsign, other._int, resultexp)
            ans = ans._fix(context)
            zwróć ans
        jeśli other._int == '1':
            ans = _dec_from_triple(resultsign, self._int, resultexp)
            ans = ans._fix(context)
            zwróć ans

        op1 = _WorkRep(self)
        op2 = _WorkRep(other)

        ans = _dec_from_triple(resultsign, tekst(op1.int * op2.int), resultexp)
        ans = ans._fix(context)

        zwróć ans
    __rmul__ = __mul__

    definiuj __truediv__(self, other, context=Nic):
        """Return self / other."""
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć Niezaimplementowane

        jeśli context jest Nic:
            context = getcontext()

        sign = self._sign ^ other._sign

        jeśli self._is_special albo other._is_special:
            ans = self._check_nans(other, context)
            jeśli ans:
                zwróć ans

            jeśli self._isinfinity() oraz other._isinfinity():
                zwróć context._raise_error(InvalidOperation, '(+-)INF/(+-)INF')

            jeśli self._isinfinity():
                zwróć _SignedInfinity[sign]

            jeśli other._isinfinity():
                context._raise_error(Clamped, 'Division by infinity')
                zwróć _dec_from_triple(sign, '0', context.Etiny())

        # Special cases for zeroes
        jeśli nie other:
            jeśli nie self:
                zwróć context._raise_error(DivisionUndefined, '0 / 0')
            zwróć context._raise_error(DivisionByZero, 'x / 0', sign)

        jeśli nie self:
            exp = self._exp - other._exp
            coeff = 0
        inaczej:
            # OK, so neither = 0, INF or NaN
            shift = długość(other._int) - długość(self._int) + context.prec + 1
            exp = self._exp - other._exp - shift
            op1 = _WorkRep(self)
            op2 = _WorkRep(other)
            jeśli shift >= 0:
                coeff, remainder = dziel_i_reszta(op1.int * 10**shift, op2.int)
            inaczej:
                coeff, remainder = dziel_i_reszta(op1.int, op2.int * 10**-shift)
            jeśli remainder:
                # result is not exact; adjust to ensure correct rounding
                jeśli coeff % 5 == 0:
                    coeff += 1
            inaczej:
                # result is exact; get as close to ideal exponent as possible
                ideal_exp = self._exp - other._exp
                dopóki exp < ideal_exp oraz coeff % 10 == 0:
                    coeff //= 10
                    exp += 1

        ans = _dec_from_triple(sign, tekst(coeff), exp)
        zwróć ans._fix(context)

    definiuj _divide(self, other, context):
        """Return (self // other, self % other), to context.prec precision.

        Assumes that neither self nor other is a NaN, that self is not
        infinite and that other is nonzero.
        """
        sign = self._sign ^ other._sign
        jeśli other._isinfinity():
            ideal_exp = self._exp
        inaczej:
            ideal_exp = minimum(self._exp, other._exp)

        expdiff = self.adjusted() - other.adjusted()
        jeśli nie self albo other._isinfinity() albo expdiff <= -2:
            zwróć (_dec_from_triple(sign, '0', 0),
                    self._rescale(ideal_exp, context.rounding))
        jeśli expdiff <= context.prec:
            op1 = _WorkRep(self)
            op2 = _WorkRep(other)
            jeśli op1.exp >= op2.exp:
                op1.int *= 10**(op1.exp - op2.exp)
            inaczej:
                op2.int *= 10**(op2.exp - op1.exp)
            q, r = dziel_i_reszta(op1.int, op2.int)
            is_valid, str_q = _is_less_than_pow10a_use_str(q, context.prec)
            jeśli is_valid:
                jeśli str_q jest Nic:
                    str_q = tekst(q)
                # assert q < 10 ** context.prec
                # assert len(str(q)) <= context.prec
                zwróć (_dec_from_triple(sign, str_q, 0),
                        _dec_from_triple(self._sign, tekst(r), ideal_exp))

        # Here the quotient is too large to be representable
        ans = context._raise_error(DivisionImpossible,
                                   'quotient too large in //, % or divmod')
        zwróć ans, ans

    definiuj __rtruediv__(self, other, context=Nic):
        """Swaps self/other and returns __truediv__."""
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other
        zwróć other.__truediv__(self, context=context)

    definiuj __divmod__(self, other, context=Nic):
        """
        Return (self // other, self % other)
        """
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other

        jeśli context jest Nic:
            context = getcontext()

        ans = self._check_nans(other, context)
        jeśli ans:
            zwróć (ans, ans)

        sign = self._sign ^ other._sign
        jeśli self._isinfinity():
            jeśli other._isinfinity():
                ans = context._raise_error(InvalidOperation, 'divmod(INF, INF)')
                zwróć ans, ans
            inaczej:
                zwróć (_SignedInfinity[sign],
                        context._raise_error(InvalidOperation, 'INF % x'))

        jeśli nie other:
            jeśli nie self:
                ans = context._raise_error(DivisionUndefined, 'divmod(0, 0)')
                zwróć ans, ans
            inaczej:
                zwróć (context._raise_error(DivisionByZero, 'x // 0', sign),
                        context._raise_error(InvalidOperation, 'x % 0'))

        quotient, remainder = self._divide(other, context)
        remainder = remainder._fix(context)
        zwróć quotient, remainder

    definiuj __rdivmod__(self, other, context=Nic):
        """Swaps self/other and returns __divmod__."""
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other
        zwróć other.__divmod__(self, context=context)

    definiuj __mod__(self, other, context=Nic):
        """
        self % other
        """
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other

        jeśli context jest Nic:
            context = getcontext()

        ans = self._check_nans(other, context)
        jeśli ans:
            zwróć ans

        jeśli self._isinfinity():
            zwróć context._raise_error(InvalidOperation, 'INF % x')
        albo_jeśli nie other:
            jeśli self:
                zwróć context._raise_error(InvalidOperation, 'x % 0')
            inaczej:
                zwróć context._raise_error(DivisionUndefined, '0 % 0')

        remainder = self._divide(other, context)[1]
        remainder = remainder._fix(context)
        zwróć remainder

    definiuj __rmod__(self, other, context=Nic):
        """Swaps self/other and returns __mod__."""
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other
        zwróć other.__mod__(self, context=context)

    definiuj remainder_near(self, other, context=Nic):
        """
        Remainder nearest to 0-  abs(remainder-near) <= other/2
        """
        jeśli context jest Nic:
            context = getcontext()

        other = _convert_other(other, raiseit=Prawda)

        ans = self._check_nans(other, context)
        jeśli ans:
            zwróć ans

        # self == +/-infinity -> InvalidOperation
        jeśli self._isinfinity():
            zwróć context._raise_error(InvalidOperation,
                                        'remainder_near(infinity, x)')

        # other == 0 -> either InvalidOperation or DivisionUndefined
        jeśli nie other:
            jeśli self:
                zwróć context._raise_error(InvalidOperation,
                                            'remainder_near(x, 0)')
            inaczej:
                zwróć context._raise_error(DivisionUndefined,
                                            'remainder_near(0, 0)')

        # other = +/-infinity -> remainder = self
        jeśli other._isinfinity():
            ans = Decimal(self)
            zwróć ans._fix(context)

        # self = 0 -> remainder = self, with ideal exponent
        ideal_exponent = minimum(self._exp, other._exp)
        jeśli nie self:
            ans = _dec_from_triple(self._sign, '0', ideal_exponent)
            zwróć ans._fix(context)

        # catch most cases of large or small quotient
        expdiff = self.adjusted() - other.adjusted()
        jeśli expdiff >= context.prec + 1:
            # expdiff >= prec+1 => abs(self/other) > 10**prec
            zwróć context._raise_error(DivisionImpossible)
        jeśli expdiff <= -2:
            # expdiff <= -2 => abs(self/other) < 0.1
            ans = self._rescale(ideal_exponent, context.rounding)
            zwróć ans._fix(context)

        # adjust both arguments to have the same exponent, then divide
        op1 = _WorkRep(self)
        op2 = _WorkRep(other)
        jeśli op1.exp >= op2.exp:
            op1.int *= 10**(op1.exp - op2.exp)
        inaczej:
            op2.int *= 10**(op2.exp - op1.exp)
        q, r = dziel_i_reszta(op1.int, op2.int)
        # remainder is r*10**ideal_exponent; other is +/-op2.int *
        # 10**ideal_exponent.   Apply correction to ensure that
        # abs(remainder) <= abs(other)/2
        jeśli 2*r + (q&1) > op2.int:
            r -= op2.int
            q += 1

        jeśli nie _is_less_than_pow10a(q, context.prec):
            # assert q >= 10 ** context.prec
            # assert len(str(q)) > context.prec
            zwróć context._raise_error(DivisionImpossible)

        # result has same sign as self unless r is negative
        sign = self._sign
        jeśli r < 0:
            sign = 1-sign
            r = -r

        ans = _dec_from_triple(sign, tekst(r), ideal_exponent)
        zwróć ans._fix(context)

    definiuj __floordiv__(self, other, context=Nic):
        """self // other"""
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other

        jeśli context jest Nic:
            context = getcontext()

        ans = self._check_nans(other, context)
        jeśli ans:
            zwróć ans

        jeśli self._isinfinity():
            jeśli other._isinfinity():
                zwróć context._raise_error(InvalidOperation, 'INF // INF')
            inaczej:
                zwróć _SignedInfinity[self._sign ^ other._sign]

        jeśli nie other:
            jeśli self:
                zwróć context._raise_error(DivisionByZero, 'x // 0',
                                            self._sign ^ other._sign)
            inaczej:
                zwróć context._raise_error(DivisionUndefined, '0 // 0')

        zwróć self._divide(other, context)[0]

    definiuj __rfloordiv__(self, other, context=Nic):
        """Swaps self/other and returns __floordiv__."""
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other
        zwróć other.__floordiv__(self, context=context)

    definiuj __float__(self):
        """Float representation."""
        jeśli self._isnan():
            jeśli self.is_snan():
                podnieś BłądWartości("Nie można przekonwertować sygnalizowanego NaN na float")
            s = "-nan" jeśli self._sign inaczej "nan"
        inaczej:
            s = tekst(self)
        zwróć liczba_zmiennoprzecinkowa(s)

    definiuj __int__(self):
        """Converts self to an int, truncating if necessary."""
        jeśli self._is_special:
            jeśli self._isnan():
                podnieś BłądWartości("Nie można przekonwertować NaN na liczbę całkowitą")
            albo_jeśli self._isinfinity():
                podnieś BłądPrzepełnienia("Nie można przekonwertować nieskończoności na liczbę całkowitą")
        s = (-1)**self._sign
        jeśli self._exp >= 0:
            zwróć s*liczba_całkowita(self._int)*10**self._exp
        inaczej:
            zwróć s*liczba_całkowita(self._int[:self._exp] albo '0')

    __trunc__ = __int__

    @właściwość
    definiuj real(self):
        zwróć self

    @właściwość
    definiuj imag(self):
        zwróć Decimal(0)

    definiuj conjugate(self):
        zwróć self

    definiuj __complex__(self):
        zwróć liczba_zespolona(liczba_zmiennoprzecinkowa(self))

    definiuj _fix_nan(self, context):
        """Decapitate the payload of a NaN to fit the context"""
        payload = self._int

        # maximum length of payload is precision if clamp=0,
        # precision-1 if clamp=1.
        max_payload_len = context.prec - context.clamp
        jeśli długość(payload) > max_payload_len:
            payload = payload[długość(payload)-max_payload_len:].lstrip('0')
            zwróć _dec_from_triple(self._sign, payload, self._exp, Prawda)
        zwróć Decimal(self)

    definiuj _fix(self, context):
        """Round if it is necessary to keep self within prec precision.

        Rounds and fixes the exponent.  Does not raise on a sNaN.

        Arguments:
        self - Decimal instance
        context - context used.
        """

        jeśli self._is_special:
            jeśli self._isnan():
                # decapitate payload if necessary
                zwróć self._fix_nan(context)
            inaczej:
                # self is +/-Infinity; return unaltered
                zwróć Decimal(self)

        # if self is zero then exponent should be between Etiny and
        # Emax if clamp==0, and between Etiny and Etop if clamp==1.
        Etiny = context.Etiny()
        Etop = context.Etop()
        jeśli nie self:
            exp_max = [context.Emax, Etop][context.clamp]
            new_exp = minimum(maksimum(self._exp, Etiny), exp_max)
            jeśli new_exp != self._exp:
                context._raise_error(Clamped)
                zwróć _dec_from_triple(self._sign, '0', new_exp)
            inaczej:
                zwróć Decimal(self)

        # exp_min is the smallest allowable exponent of the result,
        # equal to max(self.adjusted()-context.prec+1, Etiny)
        exp_min = długość(self._int) + self._exp - context.prec
        jeśli exp_min > Etop:
            # overflow: exp_min > Etop iff self.adjusted() > Emax
            ans = context._raise_error(Overflow, 'above Emax', self._sign)
            context._raise_error(Inexact)
            context._raise_error(Rounded)
            zwróć ans

        self_is_subnormal = exp_min < Etiny
        jeśli self_is_subnormal:
            exp_min = Etiny

        # round if self has too many digits
        jeśli self._exp < exp_min:
            digits = długość(self._int) + self._exp - exp_min
            jeśli digits < 0:
                self = _dec_from_triple(self._sign, '1', exp_min-1)
                digits = 0
            rounding_method = self._pick_rounding_function[context.rounding]
            changed = rounding_method(self, digits)
            coeff = self._int[:digits] albo '0'
            jeśli changed > 0:
                coeff = tekst(liczba_całkowita(coeff)+1)
                jeśli długość(coeff) > context.prec:
                    coeff = coeff[:-1]
                    exp_min += 1

            # check whether the rounding pushed the exponent out of range
            jeśli exp_min > Etop:
                ans = context._raise_error(Overflow, 'above Emax', self._sign)
            inaczej:
                ans = _dec_from_triple(self._sign, coeff, exp_min)

            # raise the appropriate signals, taking care to respect
            # the precedence described in the specification
            jeśli changed oraz self_is_subnormal:
                context._raise_error(Underflow)
            jeśli self_is_subnormal:
                context._raise_error(Subnormal)
            jeśli changed:
                context._raise_error(Inexact)
            context._raise_error(Rounded)
            jeśli nie ans:
                # raise Clamped on underflow to 0
                context._raise_error(Clamped)
            zwróć ans

        jeśli self_is_subnormal:
            context._raise_error(Subnormal)

        # fold down if clamp == 1 and self has too few digits
        jeśli context.clamp == 1 oraz self._exp > Etop:
            context._raise_error(Clamped)
            self_padded = self._int + '0'*(self._exp - Etop)
            zwróć _dec_from_triple(self._sign, self_padded, Etop)

        # here self was representable to begin with; return unchanged
        zwróć Decimal(self)

    # for each of the rounding functions below:
    #   self is a finite, nonzero Decimal
    #   prec is an integer satisfying 0 <= prec < len(self._int)
    #
    # each function returns either -1, 0, or 1, as follows:
    #   1 indicates that self should be rounded up (away from zero)
    #   0 indicates that self should be truncated, and that all the
    #     digits to be truncated are zeros (so the value is unchanged)
    #  -1 indicates that there are nonzero digits to be truncated

    definiuj _round_down(self, prec):
        """Also known as round-towards-0, truncate."""
        jeśli _all_zeros(self._int, prec):
            zwróć 0
        inaczej:
            zwróć -1

    definiuj _round_up(self, prec):
        """Rounds away from 0."""
        zwróć -self._round_down(prec)

    definiuj _round_half_up(self, prec):
        """Rounds 5 up (away from 0)"""
        jeśli self._int[prec] wewnątrz '56789':
            zwróć 1
        albo_jeśli _all_zeros(self._int, prec):
            zwróć 0
        inaczej:
            zwróć -1

    definiuj _round_half_down(self, prec):
        """Round 5 down"""
        jeśli _exact_half(self._int, prec):
            zwróć -1
        inaczej:
            zwróć self._round_half_up(prec)

    definiuj _round_half_even(self, prec):
        """Round 5 to even, rest to nearest."""
        jeśli _exact_half(self._int, prec) oraz \
                (prec == 0 albo self._int[prec-1] wewnątrz '02468'):
            zwróć -1
        inaczej:
            zwróć self._round_half_up(prec)

    definiuj _round_ceiling(self, prec):
        """Rounds up (not away from 0 if negative.)"""
        jeśli self._sign:
            zwróć self._round_down(prec)
        inaczej:
            zwróć -self._round_down(prec)

    definiuj _round_floor(self, prec):
        """Rounds down (not towards 0 if negative)"""
        jeśli nie self._sign:
            zwróć self._round_down(prec)
        inaczej:
            zwróć -self._round_down(prec)

    definiuj _round_05up(self, prec):
        """Round down unless digit prec-1 is 0 or 5."""
        jeśli prec oraz self._int[prec-1] nie wewnątrz '05':
            zwróć self._round_down(prec)
        inaczej:
            zwróć -self._round_down(prec)

    _pick_rounding_function = słownik(
        ROUND_DOWN = _round_down,
        ROUND_UP = _round_up,
        ROUND_HALF_UP = _round_half_up,
        ROUND_HALF_DOWN = _round_half_down,
        ROUND_HALF_EVEN = _round_half_even,
        ROUND_CEILING = _round_ceiling,
        ROUND_FLOOR = _round_floor,
        ROUND_05UP = _round_05up,
    )

    definiuj __round__(self, n=Nic):
        """Round self to the nearest integer, or to a given precision.

        If only one argument is supplied, round a finite Decimal
        instance self to the nearest integer.  If self is infinite or
        a NaN then a Python exception is raised.  If self is finite
        and lies exactly halfway between two integers then it is
        rounded to the integer with even last digit.

        >>> round(Decimal('123.456'))
        123
        >>> round(Decimal('-456.789'))
        -457
        >>> round(Decimal('-3.0'))
        -3
        >>> round(Decimal('2.5'))
        2
        >>> round(Decimal('3.5'))
        4
        >>> round(Decimal('Inf'))
        Traceback (most recent call last):
          ...
        OverflowError: cannot round an infinity
        >>> round(Decimal('NaN'))
        Traceback (most recent call last):
          ...
        ValueError: cannot round a NaN

        If a second argument n is supplied, self is rounded to n
        decimal places using the rounding mode for the current
        context.

        For an integer n, round(self, -n) is exactly equivalent to
        self.quantize(Decimal('1En')).

        >>> round(Decimal('123.456'), 0)
        Decimal('123')
        >>> round(Decimal('123.456'), 2)
        Decimal('123.46')
        >>> round(Decimal('123.456'), -2)
        Decimal('1E+2')
        >>> with localcontext(ExtendedContext):
        ...     round(Decimal('-Infinity'), 37)
        ...     round(Decimal('sNaN123'), 0)
        Decimal('NaN')
        Decimal('NaN123')

        """
        jeśli n jest nie Nic:
            # two-argument form: use the equivalent quantize call
            jeśli nie jest_instancją(n, liczba_całkowita):
                podnieś BłądTypu('Drugi argument round powinien być całkowity')
            exp = _dec_from_triple(0, '1', -n)
            zwróć self.quantize(exp)

        # one-argument form
        jeśli self._is_special:
            jeśli self.is_nan():
                podnieś BłądWartości("nie można zaokrąlić NaN")
            inaczej:
                podnieś BłądPrzepełnienia("nie można zaokrąlić nieskończoności")
        zwróć liczba_całkowita(self._rescale(0, ROUND_HALF_EVEN))

    definiuj __floor__(self):
        """Return the floor of self, as an integer.

        For a finite Decimal instance self, return the greatest
        integer n such that n <= self.  If self is infinite or a NaN
        then a Python exception is raised.

        """
        jeśli self._is_special:
            jeśli self.is_nan():
                podnieś BłądWartości("nie można zaokrąlić NaN")
            inaczej:
                podnieś BłądPrzepełnienia("nie można zaokrąlić nieskończoności")
        zwróć liczba_całkowita(self._rescale(0, ROUND_FLOOR))

    definiuj __ceil__(self):
        """Return the ceiling of self, as an integer.

        For a finite Decimal instance self, return the least integer n
        such that n >= self.  If self is infinite or a NaN then a
        Python exception is raised.

        """
        jeśli self._is_special:
            jeśli self.is_nan():
                podnieś BłądWartości("nie można zaokrąlić NaN")
            inaczej:
                podnieś BłądPrzepełnienia("nie można zaokrąlić nieskończoności")
        zwróć liczba_całkowita(self._rescale(0, ROUND_CEILING))

    definiuj fma(self, other, third, context=Nic):
        """Fused multiply-add.

        Returns self*other+third with no rounding of the intermediate
        product self*other.

        self and other are multiplied together, with no rounding of
        the result.  The third operand is then added to the result,
        and a single final rounding is performed.
        """

        other = _convert_other(other, raiseit=Prawda)
        third = _convert_other(third, raiseit=Prawda)

        # compute product; raise InvalidOperation if either operand is
        # a signaling NaN or if the product is zero times infinity.
        jeśli self._is_special albo other._is_special:
            jeśli context jest Nic:
                context = getcontext()
            jeśli self._exp == 'N':
                zwróć context._raise_error(InvalidOperation, 'sNaN', self)
            jeśli other._exp == 'N':
                zwróć context._raise_error(InvalidOperation, 'sNaN', other)
            jeśli self._exp == 'n':
                product = self
            albo_jeśli other._exp == 'n':
                product = other
            albo_jeśli self._exp == 'F':
                jeśli nie other:
                    zwróć context._raise_error(InvalidOperation,
                                                'INF * 0 in fma')
                product = _SignedInfinity[self._sign ^ other._sign]
            albo_jeśli other._exp == 'F':
                jeśli nie self:
                    zwróć context._raise_error(InvalidOperation,
                                                '0 * INF in fma')
                product = _SignedInfinity[self._sign ^ other._sign]
        inaczej:
            product = _dec_from_triple(self._sign ^ other._sign,
                                       tekst(liczba_całkowita(self._int) * liczba_całkowita(other._int)),
                                       self._exp + other._exp)

        zwróć product.__add__(third, context)

    definiuj _power_modulo(self, other, modulo, context=Nic):
        """Three argument version of __pow__"""

        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other
        modulo = _convert_other(modulo)
        jeśli modulo jest Niezaimplementowane:
            zwróć modulo

        jeśli context jest Nic:
            context = getcontext()

        # deal with NaNs: if there are any sNaNs then first one wins,
        # (i.e. behaviour for NaNs is identical to that of fma)
        self_is_nan = self._isnan()
        other_is_nan = other._isnan()
        modulo_is_nan = modulo._isnan()
        jeśli self_is_nan albo other_is_nan albo modulo_is_nan:
            jeśli self_is_nan == 2:
                zwróć context._raise_error(InvalidOperation, 'sNaN',
                                        self)
            jeśli other_is_nan == 2:
                zwróć context._raise_error(InvalidOperation, 'sNaN',
                                        other)
            jeśli modulo_is_nan == 2:
                zwróć context._raise_error(InvalidOperation, 'sNaN',
                                        modulo)
            jeśli self_is_nan:
                zwróć self._fix_nan(context)
            jeśli other_is_nan:
                zwróć other._fix_nan(context)
            zwróć modulo._fix_nan(context)

        # check inputs: we apply same restrictions as Python's pow()
        jeśli nie (self._isinteger() oraz
                other._isinteger() oraz
                modulo._isinteger()):
            zwróć context._raise_error(InvalidOperation,
                                        'pow() 3rd argument not allowed '
                                        'unless all arguments are integers')
        jeśli other < 0:
            zwróć context._raise_error(InvalidOperation,
                                        'pow() 2nd argument cannot be '
                                        'negative when 3rd argument specified')
        jeśli nie modulo:
            zwróć context._raise_error(InvalidOperation,
                                        'pow() 3rd argument cannot be 0')

        # additional restriction for decimal: the modulus must be less
        # than 10**prec in absolute value
        jeśli modulo.adjusted() >= context.prec:
            zwróć context._raise_error(InvalidOperation,
                                        'insufficient precision: pow() 3rd '
                                        'argument must not have more than '
                                        'precision digits')

        # define 0**0 == NaN, for consistency with two-argument pow
        # (even though it hurts!)
        jeśli nie other oraz nie self:
            zwróć context._raise_error(InvalidOperation,
                                        'at least one of pow() 1st argument '
                                        'and 2nd argument must be nonzero; '
                                        '0**0 is not defined')

        # compute sign of result
        jeśli other._iseven():
            sign = 0
        inaczej:
            sign = self._sign

        # convert modulo to a Python integer, and self and other to
        # Decimal integers (i.e. force their exponents to be >= 0)
        modulo = bezwzględna(liczba_całkowita(modulo))
        base = _WorkRep(self.to_integral_value())
        exponent = _WorkRep(other.to_integral_value())

        # compute result using integer pow()
        base = (base.int % modulo * potęga(10, base.exp, modulo)) % modulo
        dla i wewnątrz zakres(exponent.exp):
            base = potęga(base, 10, modulo)
        base = potęga(base, exponent.int, modulo)

        zwróć _dec_from_triple(sign, tekst(base), 0)

    definiuj _power_exact(self, other, p):
        """Attempt to compute self**other exactly.

        Given Decimals self and other and an integer p, attempt to
        compute an exact result for the power self**other, with p
        digits of precision.  Return None if self**other is not
        exactly representable in p digits.

        Assumes that elimination of special cases has already been
        performed: self and other must both be nonspecial; self must
        be positive and not numerically equal to 1; other must be
        nonzero.  For efficiency, other._exp should not be too large,
        so that 10**abs(other._exp) is a feasible calculation."""

        # In the comments below, we write x for the value of self and y for the
        # value of other.  Write x = xc*10**xe and abs(y) = yc*10**ye, with xc
        # and yc positive integers not divisible by 10.

        # The main purpose of this method is to identify the *failure*
        # of x**y to be exactly representable with as little effort as
        # possible.  So we look for cheap and easy tests that
        # eliminate the possibility of x**y being exact.  Only if all
        # these tests are passed do we go on to actually compute x**y.

        # Here's the main idea.  Express y as a rational number m/n, with m and
        # n relatively prime and n>0.  Then for x**y to be exactly
        # representable (at *any* precision), xc must be the nth power of a
        # positive integer and xe must be divisible by n.  If y is negative
        # then additionally xc must be a power of either 2 or 5, hence a power
        # of 2**n or 5**n.
        #
        # There's a limit to how small |y| can be: if y=m/n as above
        # then:
        #
        #  (1) if xc != 1 then for the result to be representable we
        #      need xc**(1/n) >= 2, and hence also xc**|y| >= 2.  So
        #      if |y| <= 1/nbits(xc) then xc < 2**nbits(xc) <=
        #      2**(1/|y|), hence xc**|y| < 2 and the result is not
        #      representable.
        #
        #  (2) if xe != 0, |xe|*(1/n) >= 1, so |xe|*|y| >= 1.  Hence if
        #      |y| < 1/|xe| then the result is not representable.
        #
        # Note that since x is not equal to 1, at least one of (1) and
        # (2) must apply.  Now |y| < 1/nbits(xc) iff |yc|*nbits(xc) <
        # 10**-ye iff len(str(|yc|*nbits(xc)) <= -ye.
        #
        # There's also a limit to how large y can be, at least if it's
        # positive: the normalized result will have coefficient xc**y,
        # so if it's representable then xc**y < 10**p, and y <
        # p/log10(xc).  Hence if y*log10(xc) >= p then the result is
        # not exactly representable.

        # if len(str(abs(yc*xe)) <= -ye then abs(yc*xe) < 10**-ye,
        # so |y| < 1/xe and the result is not representable.
        # Similarly, len(str(abs(yc)*xc_bits)) <= -ye implies |y|
        # < 1/nbits(xc).

        x = _WorkRep(self)
        xc, xe = x.int, x.exp
        dopóki xc % 10 == 0:
            xc //= 10
            xe += 1

        y = _WorkRep(other)
        yc, ye = y.int, y.exp
        dopóki yc % 10 == 0:
            yc //= 10
            ye += 1

        # case where xc == 1: result is 10**(xe*y), with xe*y
        # required to be an integer
        jeśli xc == 1:
            xe *= yc
            # result is now 10**(xe * 10**ye);  xe * 10**ye must be integral
            dopóki xe % 10 == 0:
                xe //= 10
                ye += 1
            jeśli ye < 0:
                zwróć Nic
            exponent = xe * 10**ye
            jeśli y.sign == 1:
                exponent = -exponent
            # if other is a nonnegative integer, use ideal exponent
            jeśli other._isinteger() oraz other._sign == 0:
                ideal_exponent = self._exp*liczba_całkowita(other)
                zeros = minimum(exponent-ideal_exponent, p-1)
            inaczej:
                zeros = 0
            zwróć _dec_from_triple(0, '1' + '0'*zeros, exponent-zeros)

        # case where y is negative: xc must be either a power
        # of 2 or a power of 5.
        jeśli y.sign == 1:
            last_digit = xc % 10
            jeśli last_digit wewnątrz (2,4,6,8):
                # quick test for power of 2
                jeśli xc & -xc != xc:
                    zwróć Nic
                # now xc is a power of 2; e is its exponent
                e = _nbits(xc)-1

                # We now have:
                #
                #   x = 2**e * 10**xe, e > 0, and y < 0.
                #
                # The exact result is:
                #
                #   x**y = 5**(-e*y) * 10**(e*y + xe*y)
                #
                # provided that both e*y and xe*y are integers.  Note that if
                # 5**(-e*y) >= 10**p, then the result can't be expressed
                # exactly with p digits of precision.
                #
                # Using the above, we can guard against large values of ye.
                # 93/65 is an upper bound for log(10)/log(5), so if
                #
                #   ye >= len(str(93*p//65))
                #
                # then
                #
                #   -e*y >= -y >= 10**ye > 93*p/65 > p*log(10)/log(5),
                #
                # so 5**(-e*y) >= 10**p, and the coefficient of the result
                # can't be expressed in p digits.

                # emax >= largest e such that 5**e < 10**p.
                emax = p*93//65
                jeśli ye >= długość(tekst(emax)):
                    zwróć Nic

                # Find -e*y and -xe*y; both must be integers
                e = _decimal_lshift_exact(e * yc, ye)
                xe = _decimal_lshift_exact(xe * yc, ye)
                jeśli e jest Nic albo xe jest Nic:
                    zwróć Nic

                jeśli e > emax:
                    zwróć Nic
                xc = 5**e

            albo_jeśli last_digit == 5:
                # e >= log_5(xc) if xc is a power of 5; we have
                # equality all the way up to xc=5**2658
                e = _nbits(xc)*28//65
                xc, remainder = dziel_i_reszta(5**e, xc)
                jeśli remainder:
                    zwróć Nic
                dopóki xc % 5 == 0:
                    xc //= 5
                    e -= 1

                # Guard against large values of ye, using the same logic as in
                # the 'xc is a power of 2' branch.  10/3 is an upper bound for
                # log(10)/log(2).
                emax = p*10//3
                jeśli ye >= długość(tekst(emax)):
                    zwróć Nic

                e = _decimal_lshift_exact(e * yc, ye)
                xe = _decimal_lshift_exact(xe * yc, ye)
                jeśli e jest Nic albo xe jest Nic:
                    zwróć Nic

                jeśli e > emax:
                    zwróć Nic
                xc = 2**e
            inaczej:
                zwróć Nic

            # An exact power of 10 is representable, but can convert to a
            # string of any length. But an exact power of 10 shouldn't be
            # possible at this point.
            zapewnij xc > 1, self
            zapewnij xc % 10 != 0, self
            strxc = tekst(xc)
            jeśli długość(strxc) > p:
                zwróć Nic
            xe = -e-xe
            zwróć _dec_from_triple(0, strxc, xe)

        # now y is positive; find m and n such that y = m/n
        jeśli ye >= 0:
            m, n = yc*10**ye, 1
        inaczej:
            jeśli xe != 0 oraz długość(tekst(bezwzględna(yc*xe))) <= -ye:
                zwróć Nic
            xc_bits = _nbits(xc)
            jeśli długość(tekst(bezwzględna(yc)*xc_bits)) <= -ye:
                zwróć Nic
            m, n = yc, 10**(-ye)
            dopóki m % 2 == n % 2 == 0:
                m //= 2
                n //= 2
            dopóki m % 5 == n % 5 == 0:
                m //= 5
                n //= 5

        # compute nth root of xc*10**xe
        jeśli n > 1:
            # if 1 < xc < 2**n then xc isn't an nth power
            jeśli xc_bits <= n:
                zwróć Nic

            xe, rem = dziel_i_reszta(xe, n)
            jeśli rem != 0:
                zwróć Nic

            # compute nth root of xc using Newton's method
            a = 1 << -(-_nbits(xc)//n) # initial estimate
            dopóki Prawda:
                q, r = dziel_i_reszta(xc, a**(n-1))
                jeśli a <= q:
                    przerwij
                inaczej:
                    a = (a*(n-1) + q)//n
            jeśli nie (a == q oraz r == 0):
                zwróć Nic
            xc = a

        # now xc*10**xe is the nth root of the original xc*10**xe
        # compute mth power of xc*10**xe

        # if m > p*100//_log10_lb(xc) then m > p/log10(xc), hence xc**m >
        # 10**p and the result is not representable.
        jeśli xc > 1 oraz m > p*100//_log10_lb(xc):
            zwróć Nic
        xc = xc**m
        xe *= m
        # An exact power of 10 is representable, but can convert to a string
        # of any length. But an exact power of 10 shouldn't be possible at
        # this point.
        zapewnij xc > 1, self
        zapewnij xc % 10 != 0, self
        str_xc = tekst(xc)
        jeśli długość(str_xc) > p:
            zwróć Nic

        # by this point the result *is* exactly representable
        # adjust the exponent to get as close as possible to the ideal
        # exponent, if necessary
        jeśli other._isinteger() oraz other._sign == 0:
            ideal_exponent = self._exp*liczba_całkowita(other)
            zeros = minimum(xe-ideal_exponent, p-długość(str_xc))
        inaczej:
            zeros = 0
        zwróć _dec_from_triple(0, str_xc+'0'*zeros, xe-zeros)

    definiuj __pow__(self, other, modulo=Nic, context=Nic):
        """Return self ** other [ % modulo].

        With two arguments, compute self**other.

        With three arguments, compute (self**other) % modulo.  For the
        three argument form, the following restrictions on the
        arguments hold:

         - all three arguments must be integral
         - other must be nonnegative
         - either self or other (or both) must be nonzero
         - modulo must be nonzero and must have at most p digits,
           where p is the context precision.

        If any of these restrictions is violated the InvalidOperation
        flag is raised.

        The result of pow(self, other, modulo) is identical to the
        result that would be obtained by computing (self**other) %
        modulo with unbounded precision, but is computed more
        efficiently.  It is always exact.
        """

        jeśli modulo jest nie Nic:
            zwróć self._power_modulo(other, modulo, context)

        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other

        jeśli context jest Nic:
            context = getcontext()

        # either argument is a NaN => result is NaN
        ans = self._check_nans(other, context)
        jeśli ans:
            zwróć ans

        # 0**0 = NaN (!), x**0 = 1 for nonzero x (including +/-Infinity)
        jeśli nie other:
            jeśli nie self:
                zwróć context._raise_error(InvalidOperation, '0 ** 0')
            inaczej:
                zwróć _One

        # result has sign 1 iff self._sign is 1 and other is an odd integer
        result_sign = 0
        jeśli self._sign == 1:
            jeśli other._isinteger():
                jeśli nie other._iseven():
                    result_sign = 1
            inaczej:
                # -ve**noninteger = NaN
                # (-0)**noninteger = 0**noninteger
                jeśli self:
                    zwróć context._raise_error(InvalidOperation,
                        'x ** y with x negative and y not an integer')
            # negate self, without doing any unwanted rounding
            self = self.copy_negate()

        # 0**(+ve or Inf)= 0; 0**(-ve or -Inf) = Infinity
        jeśli nie self:
            jeśli other._sign == 0:
                zwróć _dec_from_triple(result_sign, '0', 0)
            inaczej:
                zwróć _SignedInfinity[result_sign]

        # Inf**(+ve or Inf) = Inf; Inf**(-ve or -Inf) = 0
        jeśli self._isinfinity():
            jeśli other._sign == 0:
                zwróć _SignedInfinity[result_sign]
            inaczej:
                zwróć _dec_from_triple(result_sign, '0', 0)

        # 1**other = 1, but the choice of exponent and the flags
        # depend on the exponent of self, and on whether other is a
        # positive integer, a negative integer, or neither
        jeśli self == _One:
            jeśli other._isinteger():
                # exp = max(self._exp*max(int(other), 0),
                # 1-context.prec) but evaluating int(other) directly
                # is dangerous until we know other is small (other
                # could be 1e999999999)
                jeśli other._sign == 1:
                    multiplier = 0
                albo_jeśli other > context.prec:
                    multiplier = context.prec
                inaczej:
                    multiplier = liczba_całkowita(other)

                exp = self._exp * multiplier
                jeśli exp < 1-context.prec:
                    exp = 1-context.prec
                    context._raise_error(Rounded)
            inaczej:
                context._raise_error(Inexact)
                context._raise_error(Rounded)
                exp = 1-context.prec

            zwróć _dec_from_triple(result_sign, '1'+'0'*-exp, exp)

        # compute adjusted exponent of self
        self_adj = self.adjusted()

        # self ** infinity is infinity if self > 1, 0 if self < 1
        # self ** -infinity is infinity if self < 1, 0 if self > 1
        jeśli other._isinfinity():
            jeśli (other._sign == 0) == (self_adj < 0):
                zwróć _dec_from_triple(result_sign, '0', 0)
            inaczej:
                zwróć _SignedInfinity[result_sign]

        # from here on, the result always goes through the call
        # to _fix at the end of this function.
        ans = Nic
        exact = Fałsz

        # crude test to catch cases of extreme overflow/underflow.  If
        # log10(self)*other >= 10**bound and bound >= len(str(Emax))
        # then 10**bound >= 10**len(str(Emax)) >= Emax+1 and hence
        # self**other >= 10**(Emax+1), so overflow occurs.  The test
        # for underflow is similar.
        bound = self._log10_exp_bound() + other.adjusted()
        jeśli (self_adj >= 0) == (other._sign == 0):
            # self > 1 and other +ve, or self < 1 and other -ve
            # possibility of overflow
            jeśli bound >= długość(tekst(context.Emax)):
                ans = _dec_from_triple(result_sign, '1', context.Emax+1)
        inaczej:
            # self > 1 and other -ve, or self < 1 and other +ve
            # possibility of underflow to 0
            Etiny = context.Etiny()
            jeśli bound >= długość(tekst(-Etiny)):
                ans = _dec_from_triple(result_sign, '1', Etiny-1)

        # try for an exact result with precision +1
        jeśli ans jest Nic:
            ans = self._power_exact(other, context.prec + 1)
            jeśli ans jest nie Nic:
                jeśli result_sign == 1:
                    ans = _dec_from_triple(1, ans._int, ans._exp)
                exact = Prawda

        # usual case: inexact result, x**y computed directly as exp(y*log(x))
        jeśli ans jest Nic:
            p = context.prec
            x = _WorkRep(self)
            xc, xe = x.int, x.exp
            y = _WorkRep(other)
            yc, ye = y.int, y.exp
            jeśli y.sign == 1:
                yc = -yc

            # compute correctly rounded result:  start with precision +3,
            # then increase precision until result is unambiguously roundable
            extra = 3
            dopóki Prawda:
                coeff, exp = _dpower(xc, xe, yc, ye, p+extra)
                jeśli coeff % (5*10**(długość(tekst(coeff))-p-1)):
                    przerwij
                extra += 3

            ans = _dec_from_triple(result_sign, tekst(coeff), exp)

        # unlike exp, ln and log10, the power function respects the
        # rounding mode; no need to switch to ROUND_HALF_EVEN here

        # There's a difficulty here when 'other' is not an integer and
        # the result is exact.  In this case, the specification
        # requires that the Inexact flag be raised (in spite of
        # exactness), but since the result is exact _fix won't do this
        # for us.  (Correspondingly, the Underflow signal should also
        # be raised for subnormal results.)  We can't directly raise
        # these signals either before or after calling _fix, since
        # that would violate the precedence for signals.  So we wrap
        # the ._fix call in a temporary context, and reraise
        # afterwards.
        jeśli exact oraz nie other._isinteger():
            # pad with zeros up to length context.prec+1 if necessary; this
            # ensures that the Rounded signal will be raised.
            jeśli długość(ans._int) <= context.prec:
                expdiff = context.prec + 1 - długość(ans._int)
                ans = _dec_from_triple(ans._sign, ans._int+'0'*expdiff,
                                       ans._exp-expdiff)

            # create a copy of the current context, with cleared flags/traps
            newcontext = context.copy()
            newcontext.clear_flags()
            dla exception wewnątrz _signals:
                newcontext.traps[exception] = 0

            # round in the new context
            ans = ans._fix(newcontext)

            # raise Inexact, and if necessary, Underflow
            newcontext._raise_error(Inexact)
            jeśli newcontext.flags[Subnormal]:
                newcontext._raise_error(Underflow)

            # propagate signals to the original context; _fix could
            # have raised any of Overflow, Underflow, Subnormal,
            # Inexact, Rounded, Clamped.  Overflow needs the correct
            # arguments.  Note that the order of the exceptions is
            # important here.
            jeśli newcontext.flags[Overflow]:
                context._raise_error(Overflow, 'above Emax', ans._sign)
            dla exception wewnątrz Underflow, Subnormal, Inexact, Rounded, Clamped:
                jeśli newcontext.flags[exception]:
                    context._raise_error(exception)

        inaczej:
            ans = ans._fix(context)

        zwróć ans

    definiuj __rpow__(self, other, modulo=Nic, context=Nic):
        """Swaps self/other and returns __pow__."""
        other = _convert_other(other)
        jeśli other jest Niezaimplementowane:
            zwróć other
        zwróć other.__pow__(self, modulo, context=context)

    definiuj normalize(self, context=Nic):
        """Normalize- strip trailing 0s, change anything equal to 0 to 0e0"""

        jeśli context jest Nic:
            context = getcontext()

        jeśli self._is_special:
            ans = self._check_nans(context=context)
            jeśli ans:
                zwróć ans

        dup = self._fix(context)
        jeśli dup._isinfinity():
            zwróć dup

        jeśli nie dup:
            zwróć _dec_from_triple(dup._sign, '0', 0)
        exp_max = [context.Emax, context.Etop()][context.clamp]
        end = długość(dup._int)
        exp = dup._exp
        dopóki dup._int[end-1] == '0' oraz exp < exp_max:
            exp += 1
            end -= 1
        zwróć _dec_from_triple(dup._sign, dup._int[:end], exp)

    definiuj quantize(self, exp, rounding=Nic, context=Nic):
        """Quantize self so its exponent is the same as that of exp.

        Similar to self._rescale(exp._exp) but with error checking.
        """
        exp = _convert_other(exp, raiseit=Prawda)

        jeśli context jest Nic:
            context = getcontext()
        jeśli rounding jest Nic:
            rounding = context.rounding

        jeśli self._is_special albo exp._is_special:
            ans = self._check_nans(exp, context)
            jeśli ans:
                zwróć ans

            jeśli exp._isinfinity() albo self._isinfinity():
                jeśli exp._isinfinity() oraz self._isinfinity():
                    zwróć Decimal(self)  # if both are inf, it is OK
                zwróć context._raise_error(InvalidOperation,
                                        'quantize with one INF')

        # exp._exp should be between Etiny and Emax
        jeśli nie (context.Etiny() <= exp._exp <= context.Emax):
            zwróć context._raise_error(InvalidOperation,
                   'target exponent out of bounds in quantize')

        jeśli nie self:
            ans = _dec_from_triple(self._sign, '0', exp._exp)
            zwróć ans._fix(context)

        self_adjusted = self.adjusted()
        jeśli self_adjusted > context.Emax:
            zwróć context._raise_error(InvalidOperation,
                                        'exponent of quantize result too large for current context')
        jeśli self_adjusted - exp._exp + 1 > context.prec:
            zwróć context._raise_error(InvalidOperation,
                                        'quantize result has too many digits for current context')

        ans = self._rescale(exp._exp, rounding)
        jeśli ans.adjusted() > context.Emax:
            zwróć context._raise_error(InvalidOperation,
                                        'exponent of quantize result too large for current context')
        jeśli długość(ans._int) > context.prec:
            zwróć context._raise_error(InvalidOperation,
                                        'quantize result has too many digits for current context')

        # raise appropriate flags
        jeśli ans oraz ans.adjusted() < context.Emin:
            context._raise_error(Subnormal)
        jeśli ans._exp > self._exp:
            jeśli ans != self:
                context._raise_error(Inexact)
            context._raise_error(Rounded)

        # call to fix takes care of any necessary folddown, and
        # signals Clamped if necessary
        ans = ans._fix(context)
        zwróć ans

    definiuj same_quantum(self, other, context=Nic):
        """Return True if self and other have the same exponent; otherwise
        return False.

        If either operand is a special value, the following rules are used:
           * return True if both operands are infinities
           * return True if both operands are NaNs
           * otherwise, return False.
        """
        other = _convert_other(other, raiseit=Prawda)
        jeśli self._is_special albo other._is_special:
            zwróć (self.is_nan() oraz other.is_nan() albo
                    self.is_infinite() oraz other.is_infinite())
        zwróć self._exp == other._exp

    definiuj _rescale(self, exp, rounding):
        """Rescale self so that the exponent is exp, either by padding with zeros
        or by truncating digits, using the given rounding mode.

        Specials are returned without change.  This operation is
        quiet: it raises no flags, and uses no information from the
        context.

        exp = exp to scale to (an integer)
        rounding = rounding mode
        """
        jeśli self._is_special:
            zwróć Decimal(self)
        jeśli nie self:
            zwróć _dec_from_triple(self._sign, '0', exp)

        jeśli self._exp >= exp:
            # pad answer with zeros if necessary
            zwróć _dec_from_triple(self._sign,
                                        self._int + '0'*(self._exp - exp), exp)

        # too many digits; round and lose data.  If self.adjusted() <
        # exp-1, replace self by 10**(exp-1) before rounding
        digits = długość(self._int) + self._exp - exp
        jeśli digits < 0:
            self = _dec_from_triple(self._sign, '1', exp-1)
            digits = 0
        this_function = self._pick_rounding_function[rounding]
        changed = this_function(self, digits)
        coeff = self._int[:digits] albo '0'
        jeśli changed == 1:
            coeff = tekst(liczba_całkowita(coeff)+1)
        zwróć _dec_from_triple(self._sign, coeff, exp)

    definiuj _round(self, places, rounding):
        """Round a nonzero, nonspecial Decimal to a fixed number of
        significant figures, using the given rounding mode.

        Infinities, NaNs and zeros are returned unaltered.

        This operation is quiet: it raises no flags, and uses no
        information from the context.

        """
        jeśli places <= 0:
            podnieś BłądWartości("argument w _round powinien wynosić co najmniej 1")
        jeśli self._is_special albo nie self:
            zwróć Decimal(self)
        ans = self._rescale(self.adjusted()+1-places, rounding)
        # it can happen that the rescale alters the adjusted exponent;
        # for example when rounding 99.97 to 3 significant figures.
        # When this happens we end up with an extra 0 at the end of
        # the number; a second rescale fixes this.
        jeśli ans.adjusted() != self.adjusted():
            ans = ans._rescale(ans.adjusted()+1-places, rounding)
        zwróć ans

    definiuj to_integral_exact(self, rounding=Nic, context=Nic):
        """Rounds to a nearby integer.

        If no rounding mode is specified, take the rounding mode from
        the context.  This method raises the Rounded and Inexact flags
        when appropriate.

        See also: to_integral_value, which does exactly the same as
        this method except that it doesn't raise Inexact or Rounded.
        """
        jeśli self._is_special:
            ans = self._check_nans(context=context)
            jeśli ans:
                zwróć ans
            zwróć Decimal(self)
        jeśli self._exp >= 0:
            zwróć Decimal(self)
        jeśli nie self:
            zwróć _dec_from_triple(self._sign, '0', 0)
        jeśli context jest Nic:
            context = getcontext()
        jeśli rounding jest Nic:
            rounding = context.rounding
        ans = self._rescale(0, rounding)
        jeśli ans != self:
            context._raise_error(Inexact)
        context._raise_error(Rounded)
        zwróć ans

    definiuj to_integral_value(self, rounding=Nic, context=Nic):
        """Rounds to the nearest integer, without raising inexact, rounded."""
        jeśli context jest Nic:
            context = getcontext()
        jeśli rounding jest Nic:
            rounding = context.rounding
        jeśli self._is_special:
            ans = self._check_nans(context=context)
            jeśli ans:
                zwróć ans
            zwróć Decimal(self)
        jeśli self._exp >= 0:
            zwróć Decimal(self)
        inaczej:
            zwróć self._rescale(0, rounding)

    # the method name changed, but we provide also the old one, for compatibility
    to_integral = to_integral_value

    definiuj sqrt(self, context=Nic):
        """Return the square root of self."""
        jeśli context jest Nic:
            context = getcontext()

        jeśli self._is_special:
            ans = self._check_nans(context=context)
            jeśli ans:
                zwróć ans

            jeśli self._isinfinity() oraz self._sign == 0:
                zwróć Decimal(self)

        jeśli nie self:
            # exponent = self._exp // 2.  sqrt(-0) = -0
            ans = _dec_from_triple(self._sign, '0', self._exp // 2)
            zwróć ans._fix(context)

        jeśli self._sign == 1:
            zwróć context._raise_error(InvalidOperation, 'sqrt(-x), x > 0')

        # At this point self represents a positive number.  Let p be
        # the desired precision and express self in the form c*100**e
        # with c a positive real number and e an integer, c and e
        # being chosen so that 100**(p-1) <= c < 100**p.  Then the
        # (exact) square root of self is sqrt(c)*10**e, and 10**(p-1)
        # <= sqrt(c) < 10**p, so the closest representable Decimal at
        # precision p is n*10**e where n = round_half_even(sqrt(c)),
        # the closest integer to sqrt(c) with the even integer chosen
        # in the case of a tie.
        #
        # To ensure correct rounding in all cases, we use the
        # following trick: we compute the square root to an extra
        # place (precision p+1 instead of precision p), rounding down.
        # Then, if the result is inexact and its last digit is 0 or 5,
        # we increase the last digit to 1 or 6 respectively; if it's
        # exact we leave the last digit alone.  Now the final round to
        # p places (or fewer in the case of underflow) will round
        # correctly and raise the appropriate flags.

        # use an extra digit of precision
        prec = context.prec+1

        # write argument in the form c*100**e where e = self._exp//2
        # is the 'ideal' exponent, to be used if the square root is
        # exactly representable.  l is the number of 'digits' of c in
        # base 100, so that 100**(l-1) <= c < 100**l.
        op = _WorkRep(self)
        e = op.exp >> 1
        jeśli op.exp & 1:
            c = op.int * 10
            l = (długość(self._int) >> 1) + 1
        inaczej:
            c = op.int
            l = długość(self._int)+1 >> 1

        # rescale so that c has exactly prec base 100 'digits'
        shift = prec-l
        jeśli shift >= 0:
            c *= 100**shift
            exact = Prawda
        inaczej:
            c, remainder = dziel_i_reszta(c, 100**-shift)
            exact = nie remainder
        e -= shift

        # find n = floor(sqrt(c)) using Newton's method
        n = 10**prec
        dopóki Prawda:
            q = c//n
            jeśli n <= q:
                przerwij
            inaczej:
                n = n + q >> 1
        exact = exact oraz n*n == c

        jeśli exact:
            # result is exact; rescale to use ideal exponent e
            jeśli shift >= 0:
                # assert n % 10**shift == 0
                n //= 10**shift
            inaczej:
                n *= 10**-shift
            e += shift
        inaczej:
            # result is not exact; fix last digit as described above
            jeśli n % 5 == 0:
                n += 1

        ans = _dec_from_triple(0, tekst(n), e)

        # round, and fit to current context
        context = context._shallow_copy()
        rounding = context._set_rounding(ROUND_HALF_EVEN)
        ans = ans._fix(context)
        context.rounding = rounding

        zwróć ans

    definiuj max(self, other, context=Nic):
        """Returns the larger value.

        Like max(self, other) except if one is not a number, returns
        NaN (and signals if one is sNaN).  Also rounds.
        """
        other = _convert_other(other, raiseit=Prawda)

        jeśli context jest Nic:
            context = getcontext()

        jeśli self._is_special albo other._is_special:
            # If one operand is a quiet NaN and the other is number, then the
            # number is always returned
            sn = self._isnan()
            on = other._isnan()
            jeśli sn albo on:
                jeśli on == 1 oraz sn == 0:
                    zwróć self._fix(context)
                jeśli sn == 1 oraz on == 0:
                    zwróć other._fix(context)
                zwróć self._check_nans(other, context)

        c = self._cmp(other)
        jeśli c == 0:
            # If both operands are finite and equal in numerical value
            # then an ordering is applied:
            #
            # If the signs differ then max returns the operand with the
            # positive sign and min returns the operand with the negative sign
            #
            # If the signs are the same then the exponent is used to select
            # the result.  This is exactly the ordering used in compare_total.
            c = self.compare_total(other)

        jeśli c == -1:
            ans = other
        inaczej:
            ans = self

        zwróć ans._fix(context)

    definiuj min(self, other, context=Nic):
        """Returns the smaller value.

        Like min(self, other) except if one is not a number, returns
        NaN (and signals if one is sNaN).  Also rounds.
        """
        other = _convert_other(other, raiseit=Prawda)

        jeśli context jest Nic:
            context = getcontext()

        jeśli self._is_special albo other._is_special:
            # If one operand is a quiet NaN and the other is number, then the
            # number is always returned
            sn = self._isnan()
            on = other._isnan()
            jeśli sn albo on:
                jeśli on == 1 oraz sn == 0:
                    zwróć self._fix(context)
                jeśli sn == 1 oraz on == 0:
                    zwróć other._fix(context)
                zwróć self._check_nans(other, context)

        c = self._cmp(other)
        jeśli c == 0:
            c = self.compare_total(other)

        jeśli c == -1:
            ans = self
        inaczej:
            ans = other

        zwróć ans._fix(context)

    definiuj _isinteger(self):
        """Returns whether self is an integer"""
        jeśli self._is_special:
            zwróć Fałsz
        jeśli self._exp >= 0:
            zwróć Prawda
        rest = self._int[self._exp:]
        zwróć rest == '0'*długość(rest)

    definiuj _iseven(self):
        """Returns True if self is even.  Assumes self is an integer."""
        jeśli nie self albo self._exp > 0:
            zwróć Prawda
        zwróć self._int[-1+self._exp] wewnątrz '02468'

    definiuj adjusted(self):
        """Return the adjusted exponent of self"""
        spróbuj:
            zwróć self._exp + długość(self._int) - 1
        # If NaN or Infinity, self._exp is string
        wyjąwszy BłądTypu:
            zwróć 0

    definiuj canonical(self):
        """Returns the same Decimal object.

        As we do not have different encodings for the same number, the
        received object already is in its canonical form.
        """
        zwróć self

    definiuj compare_signal(self, other, context=Nic):
        """Compares self to the other operand numerically.

        It's pretty much like compare(), but all NaNs signal, with signaling
        NaNs taking precedence over quiet NaNs.
        """
        other = _convert_other(other, raiseit = Prawda)
        ans = self._compare_check_nans(other, context)
        jeśli ans:
            zwróć ans
        zwróć self.compare(other, context=context)

    definiuj compare_total(self, other, context=Nic):
        """Compares self to other using the abstract representations.

        This is not like the standard compare, which use their numerical
        value. Note that a total ordering is defined for all possible
        abstract representations.
        """
        other = _convert_other(other, raiseit=Prawda)

        # if one is negative and the other is positive, it's easy
        jeśli self._sign oraz nie other._sign:
            zwróć _NegativeOne
        jeśli nie self._sign oraz other._sign:
            zwróć _One
        sign = self._sign

        # let's handle both NaN types
        self_nan = self._isnan()
        other_nan = other._isnan()
        jeśli self_nan albo other_nan:
            jeśli self_nan == other_nan:
                # compare payloads as though they're integers
                self_key = długość(self._int), self._int
                other_key = długość(other._int), other._int
                jeśli self_key < other_key:
                    jeśli sign:
                        zwróć _One
                    inaczej:
                        zwróć _NegativeOne
                jeśli self_key > other_key:
                    jeśli sign:
                        zwróć _NegativeOne
                    inaczej:
                        zwróć _One
                zwróć _Zero

            jeśli sign:
                jeśli self_nan == 1:
                    zwróć _NegativeOne
                jeśli other_nan == 1:
                    zwróć _One
                jeśli self_nan == 2:
                    zwróć _NegativeOne
                jeśli other_nan == 2:
                    zwróć _One
            inaczej:
                jeśli self_nan == 1:
                    zwróć _One
                jeśli other_nan == 1:
                    zwróć _NegativeOne
                jeśli self_nan == 2:
                    zwróć _One
                jeśli other_nan == 2:
                    zwróć _NegativeOne

        jeśli self < other:
            zwróć _NegativeOne
        jeśli self > other:
            zwróć _One

        jeśli self._exp < other._exp:
            jeśli sign:
                zwróć _One
            inaczej:
                zwróć _NegativeOne
        jeśli self._exp > other._exp:
            jeśli sign:
                zwróć _NegativeOne
            inaczej:
                zwróć _One
        zwróć _Zero


    definiuj compare_total_mag(self, other, context=Nic):
        """Compares self to other using abstract repr., ignoring sign.

        Like compare_total, but with operand's sign ignored and assumed to
        be 0.
        """
        other = _convert_other(other, raiseit=Prawda)

        s = self.copy_abs()
        o = other.copy_abs()
        zwróć s.compare_total(o)

    definiuj copy_abs(self):
        """Returns a copy with the sign set to 0. """
        zwróć _dec_from_triple(0, self._int, self._exp, self._is_special)

    definiuj copy_negate(self):
        """Returns a copy with the sign inverted."""
        jeśli self._sign:
            zwróć _dec_from_triple(0, self._int, self._exp, self._is_special)
        inaczej:
            zwróć _dec_from_triple(1, self._int, self._exp, self._is_special)

    definiuj copy_sign(self, other, context=Nic):
        """Returns self with the sign of other."""
        other = _convert_other(other, raiseit=Prawda)
        zwróć _dec_from_triple(other._sign, self._int,
                                self._exp, self._is_special)

    definiuj exp(self, context=Nic):
        """Returns e ** self."""

        jeśli context jest Nic:
            context = getcontext()

        # exp(NaN) = NaN
        ans = self._check_nans(context=context)
        jeśli ans:
            zwróć ans

        # exp(-Infinity) = 0
        jeśli self._isinfinity() == -1:
            zwróć _Zero

        # exp(0) = 1
        jeśli nie self:
            zwróć _One

        # exp(Infinity) = Infinity
        jeśli self._isinfinity() == 1:
            zwróć Decimal(self)

        # the result is now guaranteed to be inexact (the true
        # mathematical result is transcendental). There's no need to
        # raise Rounded and Inexact here---they'll always be raised as
        # a result of the call to _fix.
        p = context.prec
        adj = self.adjusted()

        # we only need to do any computation for quite a small range
        # of adjusted exponents---for example, -29 <= adj <= 10 for
        # the default context.  For smaller exponent the result is
        # indistinguishable from 1 at the given precision, while for
        # larger exponent the result either overflows or underflows.
        jeśli self._sign == 0 oraz adj > długość(tekst((context.Emax+1)*3)):
            # overflow
            ans = _dec_from_triple(0, '1', context.Emax+1)
        albo_jeśli self._sign == 1 oraz adj > długość(tekst((-context.Etiny()+1)*3)):
            # underflow to 0
            ans = _dec_from_triple(0, '1', context.Etiny()-1)
        albo_jeśli self._sign == 0 oraz adj < -p:
            # p+1 digits; final round will raise correct flags
            ans = _dec_from_triple(0, '1' + '0'*(p-1) + '1', -p)
        albo_jeśli self._sign == 1 oraz adj < -p-1:
            # p+1 digits; final round will raise correct flags
            ans = _dec_from_triple(0, '9'*(p+1), -p-1)
        # general case
        inaczej:
            op = _WorkRep(self)
            c, e = op.int, op.exp
            jeśli op.sign == 1:
                c = -c

            # compute correctly rounded result: increase precision by
            # 3 digits at a time until we get an unambiguously
            # roundable result
            extra = 3
            dopóki Prawda:
                coeff, exp = _dexp(c, e, p+extra)
                jeśli coeff % (5*10**(długość(tekst(coeff))-p-1)):
                    przerwij
                extra += 3

            ans = _dec_from_triple(0, tekst(coeff), exp)

        # at this stage, ans should round correctly with *any*
        # rounding mode, not just with ROUND_HALF_EVEN
        context = context._shallow_copy()
        rounding = context._set_rounding(ROUND_HALF_EVEN)
        ans = ans._fix(context)
        context.rounding = rounding

        zwróć ans

    definiuj is_canonical(self):
        """Return True if self is canonical; otherwise return False.

        Currently, the encoding of a Decimal instance is always
        canonical, so this method returns True for any Decimal.
        """
        zwróć Prawda

    definiuj is_finite(self):
        """Return True if self is finite; otherwise return False.

        A Decimal instance is considered finite if it is neither
        infinite nor a NaN.
        """
        zwróć nie self._is_special

    definiuj is_infinite(self):
        """Return True if self is infinite; otherwise return False."""
        zwróć self._exp == 'F'

    definiuj is_nan(self):
        """Return True if self is a qNaN or sNaN; otherwise return False."""
        zwróć self._exp wewnątrz ('n', 'N')

    definiuj is_normal(self, context=Nic):
        """Return True if self is a normal number; otherwise return False."""
        jeśli self._is_special albo nie self:
            zwróć Fałsz
        jeśli context jest Nic:
            context = getcontext()
        zwróć context.Emin <= self.adjusted()

    definiuj is_qnan(self):
        """Return True if self is a quiet NaN; otherwise return False."""
        zwróć self._exp == 'n'

    definiuj is_signed(self):
        """Return True if self is negative; otherwise return False."""
        zwróć self._sign == 1

    definiuj is_snan(self):
        """Return True if self is a signaling NaN; otherwise return False."""
        zwróć self._exp == 'N'

    definiuj is_subnormal(self, context=Nic):
        """Return True if self is subnormal; otherwise return False."""
        jeśli self._is_special albo nie self:
            zwróć Fałsz
        jeśli context jest Nic:
            context = getcontext()
        zwróć self.adjusted() < context.Emin

    definiuj is_zero(self):
        """Return True if self is a zero; otherwise return False."""
        zwróć nie self._is_special oraz self._int == '0'

    definiuj _ln_exp_bound(self):
        """Compute a lower bound for the adjusted exponent of self.ln().
        In other words, compute r such that self.ln() >= 10**r.  Assumes
        that self is finite and positive and that self != 1.
        """

        # for 0.1 <= x <= 10 we use the inequalities 1-1/x <= ln(x) <= x-1
        adj = self._exp + długość(self._int) - 1
        jeśli adj >= 1:
            # argument >= 10; we use 23/10 = 2.3 as a lower bound for ln(10)
            zwróć długość(tekst(adj*23//10)) - 1
        jeśli adj <= -2:
            # argument <= 0.1
            zwróć długość(tekst((-1-adj)*23//10)) - 1
        op = _WorkRep(self)
        c, e = op.int, op.exp
        jeśli adj == 0:
            # 1 < self < 10
            num = tekst(c-10**-e)
            den = tekst(c)
            zwróć długość(num) - długość(den) - (num < den)
        # adj == -1, 0.1 <= self < 1
        zwróć e + długość(tekst(10**-e - c)) - 1


    definiuj ln(self, context=Nic):
        """Returns the natural (base e) logarithm of self."""

        jeśli context jest Nic:
            context = getcontext()

        # ln(NaN) = NaN
        ans = self._check_nans(context=context)
        jeśli ans:
            zwróć ans

        # ln(0.0) == -Infinity
        jeśli nie self:
            zwróć _NegativeInfinity

        # ln(Infinity) = Infinity
        jeśli self._isinfinity() == 1:
            zwróć _Infinity

        # ln(1.0) == 0.0
        jeśli self == _One:
            zwróć _Zero

        # ln(negative) raises InvalidOperation
        jeśli self._sign == 1:
            zwróć context._raise_error(InvalidOperation,
                                        'ln of a negative value')

        # result is irrational, so necessarily inexact
        op = _WorkRep(self)
        c, e = op.int, op.exp
        p = context.prec

        # correctly rounded result: repeatedly increase precision by 3
        # until we get an unambiguously roundable result
        places = p - self._ln_exp_bound() + 2 # at least p+3 places
        dopóki Prawda:
            coeff = _dlog(c, e, places)
            # assert len(str(abs(coeff)))-p >= 1
            jeśli coeff % (5*10**(długość(tekst(bezwzględna(coeff)))-p-1)):
                przerwij
            places += 3
        ans = _dec_from_triple(liczba_całkowita(coeff<0), tekst(bezwzględna(coeff)), -places)

        context = context._shallow_copy()
        rounding = context._set_rounding(ROUND_HALF_EVEN)
        ans = ans._fix(context)
        context.rounding = rounding
        zwróć ans

    definiuj _log10_exp_bound(self):
        """Compute a lower bound for the adjusted exponent of self.log10().
        In other words, find r such that self.log10() >= 10**r.
        Assumes that self is finite and positive and that self != 1.
        """

        # For x >= 10 or x < 0.1 we only need a bound on the integer
        # part of log10(self), and this comes directly from the
        # exponent of x.  For 0.1 <= x <= 10 we use the inequalities
        # 1-1/x <= log(x) <= x-1. If x > 1 we have |log10(x)| >
        # (1-1/x)/2.31 > 0.  If x < 1 then |log10(x)| > (1-x)/2.31 > 0

        adj = self._exp + długość(self._int) - 1
        jeśli adj >= 1:
            # self >= 10
            zwróć długość(tekst(adj))-1
        jeśli adj <= -2:
            # self < 0.1
            zwróć długość(tekst(-1-adj))-1
        op = _WorkRep(self)
        c, e = op.int, op.exp
        jeśli adj == 0:
            # 1 < self < 10
            num = tekst(c-10**-e)
            den = tekst(231*c)
            zwróć długość(num) - długość(den) - (num < den) + 2
        # adj == -1, 0.1 <= self < 1
        num = tekst(10**-e-c)
        zwróć długość(num) + e - (num < "231") - 1

    definiuj log10(self, context=Nic):
        """Returns the base 10 logarithm of self."""

        jeśli context jest Nic:
            context = getcontext()

        # log10(NaN) = NaN
        ans = self._check_nans(context=context)
        jeśli ans:
            zwróć ans

        # log10(0.0) == -Infinity
        jeśli nie self:
            zwróć _NegativeInfinity

        # log10(Infinity) = Infinity
        jeśli self._isinfinity() == 1:
            zwróć _Infinity

        # log10(negative or -Infinity) raises InvalidOperation
        jeśli self._sign == 1:
            zwróć context._raise_error(InvalidOperation,
                                        'log10 of a negative value')

        # log10(10**n) = n
        jeśli self._int[0] == '1' oraz self._int[1:] == '0'*(długość(self._int) - 1):
            # answer may need rounding
            ans = Decimal(self._exp + długość(self._int) - 1)
        inaczej:
            # result is irrational, so necessarily inexact
            op = _WorkRep(self)
            c, e = op.int, op.exp
            p = context.prec

            # correctly rounded result: repeatedly increase precision
            # until result is unambiguously roundable
            places = p-self._log10_exp_bound()+2
            dopóki Prawda:
                coeff = _dlog10(c, e, places)
                # assert len(str(abs(coeff)))-p >= 1
                jeśli coeff % (5*10**(długość(tekst(bezwzględna(coeff)))-p-1)):
                    przerwij
                places += 3
            ans = _dec_from_triple(liczba_całkowita(coeff<0), tekst(bezwzględna(coeff)), -places)

        context = context._shallow_copy()
        rounding = context._set_rounding(ROUND_HALF_EVEN)
        ans = ans._fix(context)
        context.rounding = rounding
        zwróć ans

    definiuj logb(self, context=Nic):
        """ Returns the exponent of the magnitude of self's MSD.

        The result is the integer which is the exponent of the magnitude
        of the most significant digit of self (as though it were truncated
        to a single digit while maintaining the value of that digit and
        without limiting the resulting exponent).
        """
        # logb(NaN) = NaN
        ans = self._check_nans(context=context)
        jeśli ans:
            zwróć ans

        jeśli context jest Nic:
            context = getcontext()

        # logb(+/-Inf) = +Inf
        jeśli self._isinfinity():
            zwróć _Infinity

        # logb(0) = -Inf, DivisionByZero
        jeśli nie self:
            zwróć context._raise_error(DivisionByZero, 'logb(0)', 1)

        # otherwise, simply return the adjusted exponent of self, as a
        # Decimal.  Note that no attempt is made to fit the result
        # into the current context.
        ans = Decimal(self.adjusted())
        zwróć ans._fix(context)

    definiuj _islogical(self):
        """Return True if self is a logical operand.

        For being logical, it must be a finite number with a sign of 0,
        an exponent of 0, and a coefficient whose digits must all be
        either 0 or 1.
        """
        jeśli self._sign != 0 albo self._exp != 0:
            zwróć Fałsz
        dla dig wewnątrz self._int:
            jeśli dig nie wewnątrz '01':
                zwróć Fałsz
        zwróć Prawda

    definiuj _fill_logical(self, context, opa, opb):
        dif = context.prec - długość(opa)
        jeśli dif > 0:
            opa = '0'*dif + opa
        albo_jeśli dif < 0:
            opa = opa[-context.prec:]
        dif = context.prec - długość(opb)
        jeśli dif > 0:
            opb = '0'*dif + opb
        albo_jeśli dif < 0:
            opb = opb[-context.prec:]
        zwróć opa, opb

    definiuj logical_and(self, other, context=Nic):
        """Applies an 'and' operation between self and other's digits.

        Both self and other must be logical numbers.
        """
        jeśli context jest Nic:
            context = getcontext()

        other = _convert_other(other, raiseit=Prawda)

        jeśli nie self._islogical() albo nie other._islogical():
            zwróć context._raise_error(InvalidOperation)

        # fill to context.prec
        (opa, opb) = self._fill_logical(context, self._int, other._int)

        # make the operation, and clean starting zeroes
        result = "".join([tekst(liczba_całkowita(a)&liczba_całkowita(b)) dla a,b wewnątrz spakuj(opa,opb)])
        zwróć _dec_from_triple(0, result.lstrip('0') albo '0', 0)

    definiuj logical_invert(self, context=Nic):
        """Invert all its digits.

        The self must be logical number.
        """
        jeśli context jest Nic:
            context = getcontext()
        zwróć self.logical_xor(_dec_from_triple(0,'1'*context.prec,0),
                                context)

    definiuj logical_or(self, other, context=Nic):
        """Applies an 'or' operation between self and other's digits.

        Both self and other must be logical numbers.
        """
        jeśli context jest Nic:
            context = getcontext()

        other = _convert_other(other, raiseit=Prawda)

        jeśli nie self._islogical() albo nie other._islogical():
            zwróć context._raise_error(InvalidOperation)

        # fill to context.prec
        (opa, opb) = self._fill_logical(context, self._int, other._int)

        # make the operation, and clean starting zeroes
        result = "".join([tekst(liczba_całkowita(a)|liczba_całkowita(b)) dla a,b wewnątrz spakuj(opa,opb)])
        zwróć _dec_from_triple(0, result.lstrip('0') albo '0', 0)

    definiuj logical_xor(self, other, context=Nic):
        """Applies an 'xor' operation between self and other's digits.

        Both self and other must be logical numbers.
        """
        jeśli context jest Nic:
            context = getcontext()

        other = _convert_other(other, raiseit=Prawda)

        jeśli nie self._islogical() albo nie other._islogical():
            zwróć context._raise_error(InvalidOperation)

        # fill to context.prec
        (opa, opb) = self._fill_logical(context, self._int, other._int)

        # make the operation, and clean starting zeroes
        result = "".join([tekst(liczba_całkowita(a)^liczba_całkowita(b)) dla a,b wewnątrz spakuj(opa,opb)])
        zwróć _dec_from_triple(0, result.lstrip('0') albo '0', 0)

    definiuj max_mag(self, other, context=Nic):
        """Compares the values numerically with their sign ignored."""
        other = _convert_other(other, raiseit=Prawda)

        jeśli context jest Nic:
            context = getcontext()

        jeśli self._is_special albo other._is_special:
            # If one operand is a quiet NaN and the other is number, then the
            # number is always returned
            sn = self._isnan()
            on = other._isnan()
            jeśli sn albo on:
                jeśli on == 1 oraz sn == 0:
                    zwróć self._fix(context)
                jeśli sn == 1 oraz on == 0:
                    zwróć other._fix(context)
                zwróć self._check_nans(other, context)

        c = self.copy_abs()._cmp(other.copy_abs())
        jeśli c == 0:
            c = self.compare_total(other)

        jeśli c == -1:
            ans = other
        inaczej:
            ans = self

        zwróć ans._fix(context)

    definiuj min_mag(self, other, context=Nic):
        """Compares the values numerically with their sign ignored."""
        other = _convert_other(other, raiseit=Prawda)

        jeśli context jest Nic:
            context = getcontext()

        jeśli self._is_special albo other._is_special:
            # If one operand is a quiet NaN and the other is number, then the
            # number is always returned
            sn = self._isnan()
            on = other._isnan()
            jeśli sn albo on:
                jeśli on == 1 oraz sn == 0:
                    zwróć self._fix(context)
                jeśli sn == 1 oraz on == 0:
                    zwróć other._fix(context)
                zwróć self._check_nans(other, context)

        c = self.copy_abs()._cmp(other.copy_abs())
        jeśli c == 0:
            c = self.compare_total(other)

        jeśli c == -1:
            ans = self
        inaczej:
            ans = other

        zwróć ans._fix(context)

    definiuj next_minus(self, context=Nic):
        """Returns the largest representable number smaller than itself."""
        jeśli context jest Nic:
            context = getcontext()

        ans = self._check_nans(context=context)
        jeśli ans:
            zwróć ans

        jeśli self._isinfinity() == -1:
            zwróć _NegativeInfinity
        jeśli self._isinfinity() == 1:
            zwróć _dec_from_triple(0, '9'*context.prec, context.Etop())

        context = context.copy()
        context._set_rounding(ROUND_FLOOR)
        context._ignore_all_flags()
        new_self = self._fix(context)
        jeśli new_self != self:
            zwróć new_self
        zwróć self.__sub__(_dec_from_triple(0, '1', context.Etiny()-1),
                            context)

    definiuj next_plus(self, context=Nic):
        """Returns the smallest representable number larger than itself."""
        jeśli context jest Nic:
            context = getcontext()

        ans = self._check_nans(context=context)
        jeśli ans:
            zwróć ans

        jeśli self._isinfinity() == 1:
            zwróć _Infinity
        jeśli self._isinfinity() == -1:
            zwróć _dec_from_triple(1, '9'*context.prec, context.Etop())

        context = context.copy()
        context._set_rounding(ROUND_CEILING)
        context._ignore_all_flags()
        new_self = self._fix(context)
        jeśli new_self != self:
            zwróć new_self
        zwróć self.__add__(_dec_from_triple(0, '1', context.Etiny()-1),
                            context)

    definiuj next_toward(self, other, context=Nic):
        """Returns the number closest to self, in the direction towards other.

        The result is the closest representable number to self
        (excluding self) that is in the direction towards other,
        unless both have the same value.  If the two operands are
        numerically equal, then the result is a copy of self with the
        sign set to be the same as the sign of other.
        """
        other = _convert_other(other, raiseit=Prawda)

        jeśli context jest Nic:
            context = getcontext()

        ans = self._check_nans(other, context)
        jeśli ans:
            zwróć ans

        comparison = self._cmp(other)
        jeśli comparison == 0:
            zwróć self.copy_sign(other)

        jeśli comparison == -1:
            ans = self.next_plus(context)
        inaczej: # comparison == 1
            ans = self.next_minus(context)

        # decide which flags to raise using value of ans
        jeśli ans._isinfinity():
            context._raise_error(Overflow,
                                 'Infinite result from next_toward',
                                 ans._sign)
            context._raise_error(Inexact)
            context._raise_error(Rounded)
        albo_jeśli ans.adjusted() < context.Emin:
            context._raise_error(Underflow)
            context._raise_error(Subnormal)
            context._raise_error(Inexact)
            context._raise_error(Rounded)
            # if precision == 1 then we don't raise Clamped for a
            # result 0E-Etiny.
            jeśli nie ans:
                context._raise_error(Clamped)

        zwróć ans

    definiuj number_class(self, context=Nic):
        """Returns an indication of the class of self.

        The class is one of the following strings:
          sNaN
          NaN
          -Infinity
          -Normal
          -Subnormal
          -Zero
          +Zero
          +Subnormal
          +Normal
          +Infinity
        """
        jeśli self.is_snan():
            zwróć "sNaN"
        jeśli self.is_qnan():
            zwróć "NaN"
        inf = self._isinfinity()
        jeśli inf == 1:
            zwróć "+Infinity"
        jeśli inf == -1:
            zwróć "-Infinity"
        jeśli self.is_zero():
            jeśli self._sign:
                zwróć "-Zero"
            inaczej:
                zwróć "+Zero"
        jeśli context jest Nic:
            context = getcontext()
        jeśli self.is_subnormal(context=context):
            jeśli self._sign:
                zwróć "-Subnormal"
            inaczej:
                zwróć "+Subnormal"
        # just a normal, regular, boring number, :)
        jeśli self._sign:
            zwróć "-Normal"
        inaczej:
            zwróć "+Normal"

    definiuj radix(self):
        """Just returns 10, as this is Decimal, :)"""
        zwróć Decimal(10)

    definiuj rotate(self, other, context=Nic):
        """Returns a rotated copy of self, value-of-other times."""
        jeśli context jest Nic:
            context = getcontext()

        other = _convert_other(other, raiseit=Prawda)

        ans = self._check_nans(other, context)
        jeśli ans:
            zwróć ans

        jeśli other._exp != 0:
            zwróć context._raise_error(InvalidOperation)
        jeśli nie (-context.prec <= liczba_całkowita(other) <= context.prec):
            zwróć context._raise_error(InvalidOperation)

        jeśli self._isinfinity():
            zwróć Decimal(self)

        # get values, pad if necessary
        torot = liczba_całkowita(other)
        rotdig = self._int
        topad = context.prec - długość(rotdig)
        jeśli topad > 0:
            rotdig = '0'*topad + rotdig
        albo_jeśli topad < 0:
            rotdig = rotdig[-topad:]

        # let's rotate!
        rotated = rotdig[torot:] + rotdig[:torot]
        zwróć _dec_from_triple(self._sign,
                                rotated.lstrip('0') albo '0', self._exp)

    definiuj scaleb(self, other, context=Nic):
        """Returns self operand after adding the second value to its exp."""
        jeśli context jest Nic:
            context = getcontext()

        other = _convert_other(other, raiseit=Prawda)

        ans = self._check_nans(other, context)
        jeśli ans:
            zwróć ans

        jeśli other._exp != 0:
            zwróć context._raise_error(InvalidOperation)
        liminf = -2 * (context.Emax + context.prec)
        limsup =  2 * (context.Emax + context.prec)
        jeśli nie (liminf <= liczba_całkowita(other) <= limsup):
            zwróć context._raise_error(InvalidOperation)

        jeśli self._isinfinity():
            zwróć Decimal(self)

        d = _dec_from_triple(self._sign, self._int, self._exp + liczba_całkowita(other))
        d = d._fix(context)
        zwróć d

    definiuj shift(self, other, context=Nic):
        """Returns a shifted copy of self, value-of-other times."""
        jeśli context jest Nic:
            context = getcontext()

        other = _convert_other(other, raiseit=Prawda)

        ans = self._check_nans(other, context)
        jeśli ans:
            zwróć ans

        jeśli other._exp != 0:
            zwróć context._raise_error(InvalidOperation)
        jeśli nie (-context.prec <= liczba_całkowita(other) <= context.prec):
            zwróć context._raise_error(InvalidOperation)

        jeśli self._isinfinity():
            zwróć Decimal(self)

        # get values, pad if necessary
        torot = liczba_całkowita(other)
        rotdig = self._int
        topad = context.prec - długość(rotdig)
        jeśli topad > 0:
            rotdig = '0'*topad + rotdig
        albo_jeśli topad < 0:
            rotdig = rotdig[-topad:]

        # let's shift!
        jeśli torot < 0:
            shifted = rotdig[:torot]
        inaczej:
            shifted = rotdig + '0'*torot
            shifted = shifted[-context.prec:]

        zwróć _dec_from_triple(self._sign,
                                    shifted.lstrip('0') albo '0', self._exp)

    # Support for pickling, copy, and deepcopy
    definiuj __reduce__(self):
        zwróć (self.__class__, (tekst(self),))

    definiuj __copy__(self):
        jeśli rodzaj(self) jest Decimal:
            zwróć self     # I'm immutable; therefore I am my own clone
        zwróć self.__class__(tekst(self))

    definiuj __deepcopy__(self, memo):
        jeśli rodzaj(self) jest Decimal:
            zwróć self     # My components are also immutable
        zwróć self.__class__(tekst(self))

    # PEP 3101 support.  the _localeconv keyword argument should be
    # considered private: it's provided for ease of testing only.
    definiuj __format__(self, specifier, context=Nic, _localeconv=Nic):
        """Format a Decimal instance according to the given specifier.

        The specifier should be a standard format specifier, with the
        form described in PEP 3101.  Formatting types 'e', 'E', 'f',
        'F', 'g', 'G', 'n' and '%' are supported.  If the formatting
        type is omitted it defaults to 'g' or 'G', depending on the
        value of context.capitals.
        """

        # Note: PEP 3101 says that if the type is not present then
        # there should be at least one digit after the decimal point.
        # We take the liberty of ignoring this requirement for
        # Decimal---it's presumably there to make sure that
        # format(float, '') behaves similarly to str(float).
        jeśli context jest Nic:
            context = getcontext()

        spec = _parse_format_specifier(specifier, _localeconv=_localeconv)

        # special values don't care about the type or precision
        jeśli self._is_special:
            sign = _format_sign(self._sign, spec)
            body = tekst(self.copy_abs())
            jeśli spec['type'] == '%':
                body += '%'
            zwróć _format_align(sign, body, spec)

        # a type of None defaults to 'g' or 'G', depending on context
        jeśli spec['type'] jest Nic:
            spec['type'] = ['g', 'G'][context.capitals]

        # if type is '%', adjust exponent of self accordingly
        jeśli spec['type'] == '%':
            self = _dec_from_triple(self._sign, self._int, self._exp+2)

        # round if necessary, taking rounding mode from the context
        rounding = context.rounding
        precision = spec['precision']
        jeśli precision jest nie Nic:
            jeśli spec['type'] wewnątrz 'eE':
                self = self._round(precision+1, rounding)
            albo_jeśli spec['type'] wewnątrz 'fF%':
                self = self._rescale(-precision, rounding)
            albo_jeśli spec['type'] wewnątrz 'gG' oraz długość(self._int) > precision:
                self = self._round(precision, rounding)
        # special case: zeros with a positive exponent can't be
        # represented in fixed point; rescale them to 0e0.
        jeśli nie self oraz self._exp > 0 oraz spec['type'] wewnątrz 'fF%':
            self = self._rescale(0, rounding)
        jeśli nie self oraz spec['no_neg_0'] oraz self._sign:
            adjusted_sign = 0
        inaczej:
            adjusted_sign = self._sign

        # figure out placement of the decimal point
        leftdigits = self._exp + długość(self._int)
        jeśli spec['type'] wewnątrz 'eE':
            jeśli nie self oraz precision jest nie Nic:
                dotplace = 1 - precision
            inaczej:
                dotplace = 1
        albo_jeśli spec['type'] wewnątrz 'fF%':
            dotplace = leftdigits
        albo_jeśli spec['type'] wewnątrz 'gG':
            jeśli self._exp <= 0 oraz leftdigits > -6:
                dotplace = leftdigits
            inaczej:
                dotplace = 1

        # find digits before and after decimal point, and get exponent
        jeśli dotplace < 0:
            intpart = '0'
            fracpart = '0'*(-dotplace) + self._int
        albo_jeśli dotplace > długość(self._int):
            intpart = self._int + '0'*(dotplace-długość(self._int))
            fracpart = ''
        inaczej:
            intpart = self._int[:dotplace] albo '0'
            fracpart = self._int[dotplace:]
        exp = leftdigits-dotplace

        # done with the decimal-specific stuff;  hand over the rest
        # of the formatting to the _format_number function
        zwróć _format_number(adjusted_sign, intpart, fracpart, exp, spec)

definiuj _dec_from_triple(sign, coefficient, exponent, special=Fałsz):
    """Create a decimal instance directly, without any validation,
    normalization (e.g. removal of leading zeros) or argument
    conversion.

    This function is for *internal use only*.
    """

    self = obiekt.__new__(Decimal)
    self._sign = sign
    self._int = coefficient
    self._exp = exponent
    self._is_special = special

    zwróć self

# Register Decimal as a kind of Number (an abstract base class).
# However, do not register it as Real (because Decimals are not
# interoperable with floats).
_numbers.Number.register(Decimal)


##### Context class #######################################################

klasa _ContextManager(obiekt):
    """Context manager class to support localcontext().

      Sets a copy of the supplied context in __enter__() and restores
      the previous decimal context in __exit__()
    """
    definiuj __init__(self, new_context):
        self.new_context = new_context.copy()
    definiuj __enter__(self):
        self.saved_context = getcontext()
        setcontext(self.new_context)
        zwróć self.new_context
    definiuj __exit__(self, t, v, tb):
        setcontext(self.saved_context)

klasa Context(obiekt):
    """Contains the context for a Decimal instance.

    Contains:
    prec - precision (for use in rounding, division, square roots..)
    rounding - rounding type (how you round)
    traps - If traps[exception] = 1, then the exception is
                    raised when it is caused.  Otherwise, a value is
                    substituted in.
    flags  - When an exception is caused, flags[exception] is set.
             (Whether or not the trap_enabler is set)
             Should be reset by user of Decimal instance.
    Emin -   Minimum exponent
    Emax -   Maximum exponent
    capitals -      If 1, 1*10^1 is printed as 1E+1.
                    If 0, printed as 1e1
    clamp -  If 1, change exponents if too high (Default 0)
    """

    definiuj __init__(self, prec=Nic, rounding=Nic, Emin=Nic, Emax=Nic,
                       capitals=Nic, clamp=Nic, flags=Nic, traps=Nic,
                       _ignored_flags=Nic):
        # Set defaults; for everything except flags and _ignored_flags,
        # inherit from DefaultContext.
        spróbuj:
            dc = DefaultContext
        wyjąwszy BłądNazwy:
            pomiń

        self.prec = prec jeśli prec jest nie Nic inaczej dc.prec
        self.rounding = rounding jeśli rounding jest nie Nic inaczej dc.rounding
        self.Emin = Emin jeśli Emin jest nie Nic inaczej dc.Emin
        self.Emax = Emax jeśli Emax jest nie Nic inaczej dc.Emax
        self.capitals = capitals jeśli capitals jest nie Nic inaczej dc.capitals
        self.clamp = clamp jeśli clamp jest nie Nic inaczej dc.clamp

        jeśli _ignored_flags jest Nic:
            self._ignored_flags = []
        inaczej:
            self._ignored_flags = _ignored_flags

        jeśli traps jest Nic:
            self.traps = dc.traps.copy()
        albo_jeśli nie jest_instancją(traps, słownik):
            self.traps = słownik((s, liczba_całkowita(s wewnątrz traps)) dla s wewnątrz _signals + traps)
        inaczej:
            self.traps = traps

        jeśli flags jest Nic:
            self.flags = słownik.fromkeys(_signals, 0)
        albo_jeśli nie jest_instancją(flags, słownik):
            self.flags = słownik((s, liczba_całkowita(s wewnątrz flags)) dla s wewnątrz _signals + flags)
        inaczej:
            self.flags = flags

    definiuj _set_integer_check(self, name, value, vmin, vmax):
        jeśli nie jest_instancją(value, liczba_całkowita):
            podnieś BłądTypu("%s musi być liczbą całkowitą" % name)
        jeśli vmin == '-inf':
            jeśli value > vmax:
                podnieś BłądWartości("%s musi być w [%s, %d]. otrzymano: %s" % (name, vmin, vmax, value))
        albo_jeśli vmax == 'inf':
            jeśli value < vmin:
                podnieś BłądWartości("%s musi być w [%d, %s]. otrzymano: %s" % (name, vmin, vmax, value))
        inaczej:
            jeśli value < vmin albo value > vmax:
                podnieś BłądWartości("%s musi być w [%d, %d]. otrzymano %s" % (name, vmin, vmax, value))
        zwróć obiekt.__setattr__(self, name, value)

    definiuj _set_signal_dict(self, name, d):
        jeśli nie jest_instancją(d, słownik):
            podnieś BłądTypu("%s musi być słownikiem sygnałów" % d)
        dla key wewnątrz d:
            jeśli nie key wewnątrz _signals:
                podnieś BłądKlucza("%s nie jest prawidłowym słownikiem sygnałów" % d)
        dla key wewnątrz _signals:
            jeśli nie key wewnątrz d:
                podnieś BłądKlucza("%s nie jest prawidłowym słownikiem sygnałów" % d)
        zwróć obiekt.__setattr__(self, name, d)

    definiuj __setattr__(self, name, value):
        jeśli name == 'prec':
            zwróć self._set_integer_check(name, value, 1, 'inf')
        albo_jeśli name == 'Emin':
            zwróć self._set_integer_check(name, value, '-inf', 0)
        albo_jeśli name == 'Emax':
            zwróć self._set_integer_check(name, value, 0, 'inf')
        albo_jeśli name == 'capitals':
            zwróć self._set_integer_check(name, value, 0, 1)
        albo_jeśli name == 'clamp':
            zwróć self._set_integer_check(name, value, 0, 1)
        albo_jeśli name == 'rounding':
            jeśli nie value wewnątrz _rounding_modes:
                # raise TypeError even for strings to have consistency
                # among various implementations.
                podnieś BłądTypu("%s: nieprawidłowy tryb zaokrągleń" % value)
            zwróć obiekt.__setattr__(self, name, value)
        albo_jeśli name == 'flags' albo name == 'traps':
            zwróć self._set_signal_dict(name, value)
        albo_jeśli name == '_ignored_flags':
            zwróć obiekt.__setattr__(self, name, value)
        inaczej:
            podnieś BłądAtrybutu(
                "obiekt 'decimal.Context' nie ma atrybutu '%s'" % name)

    definiuj __delattr__(self, name):
        podnieś BłądAtrybutu("nie można usunąć %s" % name)

    # Support for pickling, copy, and deepcopy
    definiuj __reduce__(self):
        flags = [sig dla sig, v wewnątrz self.flags.items() jeśli v]
        traps = [sig dla sig, v wewnątrz self.traps.items() jeśli v]
        zwróć (self.__class__,
                (self.prec, self.rounding, self.Emin, self.Emax,
                 self.capitals, self.clamp, flags, traps))

    definiuj __repr__(self):
        """Show the current context."""
        s = []
        s.append('Context(prec=%(prec)d, rounding=%(rounding)s, '
                 'Emin=%(Emin)d, Emax=%(Emax)d, capitals=%(capitals)d, '
                 'clamp=%(clamp)d'
                 % zmienne(self))
        names = [f.__name__ dla f, v wewnątrz self.flags.items() jeśli v]
        s.append('flags=[' + ', '.join(names) + ']')
        names = [t.__name__ dla t, v wewnątrz self.traps.items() jeśli v]
        s.append('traps=[' + ', '.join(names) + ']')
        zwróć ', '.join(s) + ')'

    definiuj clear_flags(self):
        """Reset all flags to zero"""
        dla flag wewnątrz self.flags:
            self.flags[flag] = 0

    definiuj clear_traps(self):
        """Reset all traps to zero"""
        dla flag wewnątrz self.traps:
            self.traps[flag] = 0

    definiuj _shallow_copy(self):
        """Returns a shallow copy from self."""
        nc = Context(self.prec, self.rounding, self.Emin, self.Emax,
                     self.capitals, self.clamp, self.flags, self.traps,
                     self._ignored_flags)
        zwróć nc

    definiuj copy(self):
        """Returns a deep copy from self."""
        nc = Context(self.prec, self.rounding, self.Emin, self.Emax,
                     self.capitals, self.clamp,
                     self.flags.copy(), self.traps.copy(),
                     self._ignored_flags)
        zwróć nc
    __copy__ = copy

    definiuj _raise_error(self, condition, explanation = Nic, *args):
        """Handles an error

        If the flag is in _ignored_flags, returns the default response.
        Otherwise, it sets the flag, then, if the corresponding
        trap_enabler is set, it reraises the exception.  Otherwise, it returns
        the default value after setting the flag.
        """
        error = _condition_map.get(condition, condition)
        jeśli error wewnątrz self._ignored_flags:
            # Don't touch the flag
            zwróć error().handle(self, *args)

        self.flags[error] = 1
        jeśli nie self.traps[error]:
            # The errors define how to handle themselves.
            zwróć condition().handle(self, *args)

        # Errors should only be risked on copies of the context
        # self._ignored_flags = []
        podnieś error(explanation)

    definiuj _ignore_all_flags(self):
        """Ignore all flags, if they are raised"""
        zwróć self._ignore_flags(*_signals)

    definiuj _ignore_flags(self, *flags):
        """Ignore the flags, if they are raised"""
        # Do not mutate-- This way, copies of a context leave the original
        # alone.
        self._ignored_flags = (self._ignored_flags + lista(flags))
        zwróć lista(flags)

    definiuj _regard_flags(self, *flags):
        """Stop ignoring the flags, if they are raised"""
        jeśli flags oraz jest_instancją(flags[0], (krotka,lista)):
            flags = flags[0]
        dla flag wewnątrz flags:
            self._ignored_flags.remove(flag)

    # We inherit object.__hash__, so we must deny this explicitly
    __hash__ = Nic

    definiuj Etiny(self):
        """Returns Etiny (= Emin - prec + 1)"""
        zwróć liczba_całkowita(self.Emin - self.prec + 1)

    definiuj Etop(self):
        """Returns maximum exponent (= Emax - prec + 1)"""
        zwróć liczba_całkowita(self.Emax - self.prec + 1)

    definiuj _set_rounding(self, type):
        """Sets the rounding type.

        Sets the rounding type, and returns the current (previous)
        rounding type.  Often used like:

        context = context.copy()
        # so you don't change the calling context
        # if an error occurs in the middle.
        rounding = context._set_rounding(ROUND_UP)
        val = self.__sub__(other, context=context)
        context._set_rounding(rounding)

        This will make it round up for that operation.
        """
        rounding = self.rounding
        self.rounding = type
        zwróć rounding

    definiuj create_decimal(self, num='0'):
        """Creates a new Decimal instance but using self as context.

        This method implements the to-number operation of the
        IBM Decimal specification."""

        jeśli jest_instancją(num, tekst) oraz (num != num.strip() albo '_' wewnątrz num):
            zwróć self._raise_error(ConversionSyntax,
                                     "trailing or leading whitespace and "
                                     "underscores are not permitted.")

        d = Decimal(num, context=self)
        jeśli d._isnan() oraz długość(d._int) > self.prec - self.clamp:
            zwróć self._raise_error(ConversionSyntax,
                                     "diagnostic info too long in NaN")
        zwróć d._fix(self)

    definiuj create_decimal_from_float(self, f):
        """Creates a new Decimal instance from a float but rounding using self
        as the context.

        >>> context = Context(prec=5, rounding=ROUND_DOWN)
        >>> context.create_decimal_from_float(3.1415926535897932)
        Decimal('3.1415')
        >>> context = Context(prec=5, traps=[Inexact])
        >>> context.create_decimal_from_float(3.1415926535897932)
        Traceback (most recent call last):
            ...
        decimal.Inexact: None

        """
        d = Decimal.from_float(f)       # An exact conversion
        zwróć d._fix(self)             # Apply the context rounding

    # Methods
    definiuj abs(self, a):
        """Returns the absolute value of the operand.

        If the operand is negative, the result is the same as using the
        minus operation on the operand.  Otherwise, the result is the same
        as using the plus operation on the operand.

        >>> ExtendedContext.abs(Decimal('2.1'))
        Decimal('2.1')
        >>> ExtendedContext.abs(Decimal('-100'))
        Decimal('100')
        >>> ExtendedContext.abs(Decimal('101.5'))
        Decimal('101.5')
        >>> ExtendedContext.abs(Decimal('-101.5'))
        Decimal('101.5')
        >>> ExtendedContext.abs(-1)
        Decimal('1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.__abs__(context=self)

    definiuj add(self, a, b):
        """Return the sum of the two operands.

        >>> ExtendedContext.add(Decimal('12'), Decimal('7.00'))
        Decimal('19.00')
        >>> ExtendedContext.add(Decimal('1E+2'), Decimal('1.01E+4'))
        Decimal('1.02E+4')
        >>> ExtendedContext.add(1, Decimal(2))
        Decimal('3')
        >>> ExtendedContext.add(Decimal(8), 5)
        Decimal('13')
        >>> ExtendedContext.add(5, 5)
        Decimal('10')
        """
        a = _convert_other(a, raiseit=Prawda)
        r = a.__add__(b, context=self)
        jeśli r jest Niezaimplementowane:
            podnieś BłądTypu("Nie można przekonwertować %s na Decimal" % b)
        inaczej:
            zwróć r

    definiuj _apply(self, a):
        zwróć tekst(a._fix(self))

    definiuj canonical(self, a):
        """Returns the same Decimal object.

        As we do not have different encodings for the same number, the
        received object already is in its canonical form.

        >>> ExtendedContext.canonical(Decimal('2.50'))
        Decimal('2.50')
        """
        jeśli nie jest_instancją(a, Decimal):
            podnieś BłądTypu("canonical wymaga Decimal jako argumentu.")
        zwróć a.canonical()

    definiuj compare(self, a, b):
        """Compares values numerically.

        If the signs of the operands differ, a value representing each
        operand ('-1' if the operand is less than zero, '0' if the operand
        is zero or negative zero, or '1' if the operand is greater than
        zero) is used in place of that operand for the comparison instead of
        the actual operand.

        The comparison is then effected by subtracting the second operand
        from the first and then returning a value according to the result of
        the subtraction: '-1' if the result is less than zero, '0' if the
        result is zero or negative zero, or '1' if the result is greater
        than zero.

        >>> ExtendedContext.compare(Decimal('2.1'), Decimal('3'))
        Decimal('-1')
        >>> ExtendedContext.compare(Decimal('2.1'), Decimal('2.1'))
        Decimal('0')
        >>> ExtendedContext.compare(Decimal('2.1'), Decimal('2.10'))
        Decimal('0')
        >>> ExtendedContext.compare(Decimal('3'), Decimal('2.1'))
        Decimal('1')
        >>> ExtendedContext.compare(Decimal('2.1'), Decimal('-3'))
        Decimal('1')
        >>> ExtendedContext.compare(Decimal('-3'), Decimal('2.1'))
        Decimal('-1')
        >>> ExtendedContext.compare(1, 2)
        Decimal('-1')
        >>> ExtendedContext.compare(Decimal(1), 2)
        Decimal('-1')
        >>> ExtendedContext.compare(1, Decimal(2))
        Decimal('-1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.compare(b, context=self)

    definiuj compare_signal(self, a, b):
        """Compares the values of the two operands numerically.

        It's pretty much like compare(), but all NaNs signal, with signaling
        NaNs taking precedence over quiet NaNs.

        >>> c = ExtendedContext
        >>> c.compare_signal(Decimal('2.1'), Decimal('3'))
        Decimal('-1')
        >>> c.compare_signal(Decimal('2.1'), Decimal('2.1'))
        Decimal('0')
        >>> c.flags[InvalidOperation] = 0
        >>> print(c.flags[InvalidOperation])
        0
        >>> c.compare_signal(Decimal('NaN'), Decimal('2.1'))
        Decimal('NaN')
        >>> print(c.flags[InvalidOperation])
        1
        >>> c.flags[InvalidOperation] = 0
        >>> print(c.flags[InvalidOperation])
        0
        >>> c.compare_signal(Decimal('sNaN'), Decimal('2.1'))
        Decimal('NaN')
        >>> print(c.flags[InvalidOperation])
        1
        >>> c.compare_signal(-1, 2)
        Decimal('-1')
        >>> c.compare_signal(Decimal(-1), 2)
        Decimal('-1')
        >>> c.compare_signal(-1, Decimal(2))
        Decimal('-1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.compare_signal(b, context=self)

    definiuj compare_total(self, a, b):
        """Compares two operands using their abstract representation.

        This is not like the standard compare, which use their numerical
        value.  Note that a total ordering is defined for all possible
        abstract representations.

        >>> ExtendedContext.compare_total(Decimal('12.73'), Decimal('127.9'))
        Decimal('-1')
        >>> ExtendedContext.compare_total(Decimal('-127'),  Decimal('12'))
        Decimal('-1')
        >>> ExtendedContext.compare_total(Decimal('12.30'), Decimal('12.3'))
        Decimal('-1')
        >>> ExtendedContext.compare_total(Decimal('12.30'), Decimal('12.30'))
        Decimal('0')
        >>> ExtendedContext.compare_total(Decimal('12.3'),  Decimal('12.300'))
        Decimal('1')
        >>> ExtendedContext.compare_total(Decimal('12.3'),  Decimal('NaN'))
        Decimal('-1')
        >>> ExtendedContext.compare_total(1, 2)
        Decimal('-1')
        >>> ExtendedContext.compare_total(Decimal(1), 2)
        Decimal('-1')
        >>> ExtendedContext.compare_total(1, Decimal(2))
        Decimal('-1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.compare_total(b)

    definiuj compare_total_mag(self, a, b):
        """Compares two operands using their abstract representation ignoring sign.

        Like compare_total, but with operand's sign ignored and assumed to
        be 0.
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.compare_total_mag(b)

    definiuj copy_abs(self, a):
        """Returns a copy of the operand with the sign set to 0.

        >>> ExtendedContext.copy_abs(Decimal('2.1'))
        Decimal('2.1')
        >>> ExtendedContext.copy_abs(Decimal('-100'))
        Decimal('100')
        >>> ExtendedContext.copy_abs(-1)
        Decimal('1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.copy_abs()

    definiuj copy_decimal(self, a):
        """Returns a copy of the decimal object.

        >>> ExtendedContext.copy_decimal(Decimal('2.1'))
        Decimal('2.1')
        >>> ExtendedContext.copy_decimal(Decimal('-1.00'))
        Decimal('-1.00')
        >>> ExtendedContext.copy_decimal(1)
        Decimal('1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć Decimal(a)

    definiuj copy_negate(self, a):
        """Returns a copy of the operand with the sign inverted.

        >>> ExtendedContext.copy_negate(Decimal('101.5'))
        Decimal('-101.5')
        >>> ExtendedContext.copy_negate(Decimal('-101.5'))
        Decimal('101.5')
        >>> ExtendedContext.copy_negate(1)
        Decimal('-1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.copy_negate()

    definiuj copy_sign(self, a, b):
        """Copies the second operand's sign to the first one.

        In detail, it returns a copy of the first operand with the sign
        equal to the sign of the second operand.

        >>> ExtendedContext.copy_sign(Decimal( '1.50'), Decimal('7.33'))
        Decimal('1.50')
        >>> ExtendedContext.copy_sign(Decimal('-1.50'), Decimal('7.33'))
        Decimal('1.50')
        >>> ExtendedContext.copy_sign(Decimal( '1.50'), Decimal('-7.33'))
        Decimal('-1.50')
        >>> ExtendedContext.copy_sign(Decimal('-1.50'), Decimal('-7.33'))
        Decimal('-1.50')
        >>> ExtendedContext.copy_sign(1, -2)
        Decimal('-1')
        >>> ExtendedContext.copy_sign(Decimal(1), -2)
        Decimal('-1')
        >>> ExtendedContext.copy_sign(1, Decimal(-2))
        Decimal('-1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.copy_sign(b)

    definiuj divide(self, a, b):
        """Decimal division in a specified context.

        >>> ExtendedContext.divide(Decimal('1'), Decimal('3'))
        Decimal('0.333333333')
        >>> ExtendedContext.divide(Decimal('2'), Decimal('3'))
        Decimal('0.666666667')
        >>> ExtendedContext.divide(Decimal('5'), Decimal('2'))
        Decimal('2.5')
        >>> ExtendedContext.divide(Decimal('1'), Decimal('10'))
        Decimal('0.1')
        >>> ExtendedContext.divide(Decimal('12'), Decimal('12'))
        Decimal('1')
        >>> ExtendedContext.divide(Decimal('8.00'), Decimal('2'))
        Decimal('4.00')
        >>> ExtendedContext.divide(Decimal('2.400'), Decimal('2.0'))
        Decimal('1.20')
        >>> ExtendedContext.divide(Decimal('1000'), Decimal('100'))
        Decimal('10')
        >>> ExtendedContext.divide(Decimal('1000'), Decimal('1'))
        Decimal('1000')
        >>> ExtendedContext.divide(Decimal('2.40E+6'), Decimal('2'))
        Decimal('1.20E+6')
        >>> ExtendedContext.divide(5, 5)
        Decimal('1')
        >>> ExtendedContext.divide(Decimal(5), 5)
        Decimal('1')
        >>> ExtendedContext.divide(5, Decimal(5))
        Decimal('1')
        """
        a = _convert_other(a, raiseit=Prawda)
        r = a.__truediv__(b, context=self)
        jeśli r jest Niezaimplementowane:
            podnieś BłądTypu("Nie można przekonwertować %s na Decimal" % b)
        inaczej:
            zwróć r

    definiuj divide_int(self, a, b):
        """Divides two numbers and returns the integer part of the result.

        >>> ExtendedContext.divide_int(Decimal('2'), Decimal('3'))
        Decimal('0')
        >>> ExtendedContext.divide_int(Decimal('10'), Decimal('3'))
        Decimal('3')
        >>> ExtendedContext.divide_int(Decimal('1'), Decimal('0.3'))
        Decimal('3')
        >>> ExtendedContext.divide_int(10, 3)
        Decimal('3')
        >>> ExtendedContext.divide_int(Decimal(10), 3)
        Decimal('3')
        >>> ExtendedContext.divide_int(10, Decimal(3))
        Decimal('3')
        """
        a = _convert_other(a, raiseit=Prawda)
        r = a.__floordiv__(b, context=self)
        jeśli r jest Niezaimplementowane:
            podnieś BłądTypu("Nie można przekonwertować %s na Decimal" % b)
        inaczej:
            zwróć r

    definiuj divmod(self, a, b):
        """Return (a // b, a % b).

        >>> ExtendedContext.divmod(Decimal(8), Decimal(3))
        (Decimal('2'), Decimal('2'))
        >>> ExtendedContext.divmod(Decimal(8), Decimal(4))
        (Decimal('2'), Decimal('0'))
        >>> ExtendedContext.divmod(8, 4)
        (Decimal('2'), Decimal('0'))
        >>> ExtendedContext.divmod(Decimal(8), 4)
        (Decimal('2'), Decimal('0'))
        >>> ExtendedContext.divmod(8, Decimal(4))
        (Decimal('2'), Decimal('0'))
        """
        a = _convert_other(a, raiseit=Prawda)
        r = a.__divmod__(b, context=self)
        jeśli r jest Niezaimplementowane:
            podnieś BłądTypu("Nie można przekonwertować %s na Decimal" % b)
        inaczej:
            zwróć r

    definiuj exp(self, a):
        """Returns e ** a.

        >>> c = ExtendedContext.copy()
        >>> c.Emin = -999
        >>> c.Emax = 999
        >>> c.exp(Decimal('-Infinity'))
        Decimal('0')
        >>> c.exp(Decimal('-1'))
        Decimal('0.367879441')
        >>> c.exp(Decimal('0'))
        Decimal('1')
        >>> c.exp(Decimal('1'))
        Decimal('2.71828183')
        >>> c.exp(Decimal('0.693147181'))
        Decimal('2.00000000')
        >>> c.exp(Decimal('+Infinity'))
        Decimal('Infinity')
        >>> c.exp(10)
        Decimal('22026.4658')
        """
        a =_convert_other(a, raiseit=Prawda)
        zwróć a.exp(context=self)

    definiuj fma(self, a, b, c):
        """Returns a multiplied by b, plus c.

        The first two operands are multiplied together, using multiply,
        the third operand is then added to the result of that
        multiplication, using add, all with only one final rounding.

        >>> ExtendedContext.fma(Decimal('3'), Decimal('5'), Decimal('7'))
        Decimal('22')
        >>> ExtendedContext.fma(Decimal('3'), Decimal('-5'), Decimal('7'))
        Decimal('-8')
        >>> ExtendedContext.fma(Decimal('888565290'), Decimal('1557.96930'), Decimal('-86087.7578'))
        Decimal('1.38435736E+12')
        >>> ExtendedContext.fma(1, 3, 4)
        Decimal('7')
        >>> ExtendedContext.fma(1, Decimal(3), 4)
        Decimal('7')
        >>> ExtendedContext.fma(1, 3, Decimal(4))
        Decimal('7')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.fma(b, c, context=self)

    definiuj is_canonical(self, a):
        """Return True if the operand is canonical; otherwise return False.

        Currently, the encoding of a Decimal instance is always
        canonical, so this method returns True for any Decimal.

        >>> ExtendedContext.is_canonical(Decimal('2.50'))
        True
        """
        jeśli nie jest_instancją(a, Decimal):
            podnieś BłądTypu("is_canonical wymaga Decimal jako argumentu.")
        zwróć a.is_canonical()

    definiuj is_finite(self, a):
        """Return True if the operand is finite; otherwise return False.

        A Decimal instance is considered finite if it is neither
        infinite nor a NaN.

        >>> ExtendedContext.is_finite(Decimal('2.50'))
        True
        >>> ExtendedContext.is_finite(Decimal('-0.3'))
        True
        >>> ExtendedContext.is_finite(Decimal('0'))
        True
        >>> ExtendedContext.is_finite(Decimal('Inf'))
        False
        >>> ExtendedContext.is_finite(Decimal('NaN'))
        False
        >>> ExtendedContext.is_finite(1)
        True
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.is_finite()

    definiuj is_infinite(self, a):
        """Return True if the operand is infinite; otherwise return False.

        >>> ExtendedContext.is_infinite(Decimal('2.50'))
        False
        >>> ExtendedContext.is_infinite(Decimal('-Inf'))
        True
        >>> ExtendedContext.is_infinite(Decimal('NaN'))
        False
        >>> ExtendedContext.is_infinite(1)
        False
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.is_infinite()

    definiuj is_nan(self, a):
        """Return True if the operand is a qNaN or sNaN;
        otherwise return False.

        >>> ExtendedContext.is_nan(Decimal('2.50'))
        False
        >>> ExtendedContext.is_nan(Decimal('NaN'))
        True
        >>> ExtendedContext.is_nan(Decimal('-sNaN'))
        True
        >>> ExtendedContext.is_nan(1)
        False
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.is_nan()

    definiuj is_normal(self, a):
        """Return True if the operand is a normal number;
        otherwise return False.

        >>> c = ExtendedContext.copy()
        >>> c.Emin = -999
        >>> c.Emax = 999
        >>> c.is_normal(Decimal('2.50'))
        True
        >>> c.is_normal(Decimal('0.1E-999'))
        False
        >>> c.is_normal(Decimal('0.00'))
        False
        >>> c.is_normal(Decimal('-Inf'))
        False
        >>> c.is_normal(Decimal('NaN'))
        False
        >>> c.is_normal(1)
        True
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.is_normal(context=self)

    definiuj is_qnan(self, a):
        """Return True if the operand is a quiet NaN; otherwise return False.

        >>> ExtendedContext.is_qnan(Decimal('2.50'))
        False
        >>> ExtendedContext.is_qnan(Decimal('NaN'))
        True
        >>> ExtendedContext.is_qnan(Decimal('sNaN'))
        False
        >>> ExtendedContext.is_qnan(1)
        False
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.is_qnan()

    definiuj is_signed(self, a):
        """Return True if the operand is negative; otherwise return False.

        >>> ExtendedContext.is_signed(Decimal('2.50'))
        False
        >>> ExtendedContext.is_signed(Decimal('-12'))
        True
        >>> ExtendedContext.is_signed(Decimal('-0'))
        True
        >>> ExtendedContext.is_signed(8)
        False
        >>> ExtendedContext.is_signed(-8)
        True
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.is_signed()

    definiuj is_snan(self, a):
        """Return True if the operand is a signaling NaN;
        otherwise return False.

        >>> ExtendedContext.is_snan(Decimal('2.50'))
        False
        >>> ExtendedContext.is_snan(Decimal('NaN'))
        False
        >>> ExtendedContext.is_snan(Decimal('sNaN'))
        True
        >>> ExtendedContext.is_snan(1)
        False
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.is_snan()

    definiuj is_subnormal(self, a):
        """Return True if the operand is subnormal; otherwise return False.

        >>> c = ExtendedContext.copy()
        >>> c.Emin = -999
        >>> c.Emax = 999
        >>> c.is_subnormal(Decimal('2.50'))
        False
        >>> c.is_subnormal(Decimal('0.1E-999'))
        True
        >>> c.is_subnormal(Decimal('0.00'))
        False
        >>> c.is_subnormal(Decimal('-Inf'))
        False
        >>> c.is_subnormal(Decimal('NaN'))
        False
        >>> c.is_subnormal(1)
        False
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.is_subnormal(context=self)

    definiuj is_zero(self, a):
        """Return True if the operand is a zero; otherwise return False.

        >>> ExtendedContext.is_zero(Decimal('0'))
        True
        >>> ExtendedContext.is_zero(Decimal('2.50'))
        False
        >>> ExtendedContext.is_zero(Decimal('-0E+2'))
        True
        >>> ExtendedContext.is_zero(1)
        False
        >>> ExtendedContext.is_zero(0)
        True
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.is_zero()

    definiuj ln(self, a):
        """Returns the natural (base e) logarithm of the operand.

        >>> c = ExtendedContext.copy()
        >>> c.Emin = -999
        >>> c.Emax = 999
        >>> c.ln(Decimal('0'))
        Decimal('-Infinity')
        >>> c.ln(Decimal('1.000'))
        Decimal('0')
        >>> c.ln(Decimal('2.71828183'))
        Decimal('1.00000000')
        >>> c.ln(Decimal('10'))
        Decimal('2.30258509')
        >>> c.ln(Decimal('+Infinity'))
        Decimal('Infinity')
        >>> c.ln(1)
        Decimal('0')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.ln(context=self)

    definiuj log10(self, a):
        """Returns the base 10 logarithm of the operand.

        >>> c = ExtendedContext.copy()
        >>> c.Emin = -999
        >>> c.Emax = 999
        >>> c.log10(Decimal('0'))
        Decimal('-Infinity')
        >>> c.log10(Decimal('0.001'))
        Decimal('-3')
        >>> c.log10(Decimal('1.000'))
        Decimal('0')
        >>> c.log10(Decimal('2'))
        Decimal('0.301029996')
        >>> c.log10(Decimal('10'))
        Decimal('1')
        >>> c.log10(Decimal('70'))
        Decimal('1.84509804')
        >>> c.log10(Decimal('+Infinity'))
        Decimal('Infinity')
        >>> c.log10(0)
        Decimal('-Infinity')
        >>> c.log10(1)
        Decimal('0')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.log10(context=self)

    definiuj logb(self, a):
        """ Returns the exponent of the magnitude of the operand's MSD.

        The result is the integer which is the exponent of the magnitude
        of the most significant digit of the operand (as though the
        operand were truncated to a single digit while maintaining the
        value of that digit and without limiting the resulting exponent).

        >>> ExtendedContext.logb(Decimal('250'))
        Decimal('2')
        >>> ExtendedContext.logb(Decimal('2.50'))
        Decimal('0')
        >>> ExtendedContext.logb(Decimal('0.03'))
        Decimal('-2')
        >>> ExtendedContext.logb(Decimal('0'))
        Decimal('-Infinity')
        >>> ExtendedContext.logb(1)
        Decimal('0')
        >>> ExtendedContext.logb(10)
        Decimal('1')
        >>> ExtendedContext.logb(100)
        Decimal('2')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.logb(context=self)

    definiuj logical_and(self, a, b):
        """Applies the logical operation 'and' between each operand's digits.

        The operands must be both logical numbers.

        >>> ExtendedContext.logical_and(Decimal('0'), Decimal('0'))
        Decimal('0')
        >>> ExtendedContext.logical_and(Decimal('0'), Decimal('1'))
        Decimal('0')
        >>> ExtendedContext.logical_and(Decimal('1'), Decimal('0'))
        Decimal('0')
        >>> ExtendedContext.logical_and(Decimal('1'), Decimal('1'))
        Decimal('1')
        >>> ExtendedContext.logical_and(Decimal('1100'), Decimal('1010'))
        Decimal('1000')
        >>> ExtendedContext.logical_and(Decimal('1111'), Decimal('10'))
        Decimal('10')
        >>> ExtendedContext.logical_and(110, 1101)
        Decimal('100')
        >>> ExtendedContext.logical_and(Decimal(110), 1101)
        Decimal('100')
        >>> ExtendedContext.logical_and(110, Decimal(1101))
        Decimal('100')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.logical_and(b, context=self)

    definiuj logical_invert(self, a):
        """Invert all the digits in the operand.

        The operand must be a logical number.

        >>> ExtendedContext.logical_invert(Decimal('0'))
        Decimal('111111111')
        >>> ExtendedContext.logical_invert(Decimal('1'))
        Decimal('111111110')
        >>> ExtendedContext.logical_invert(Decimal('111111111'))
        Decimal('0')
        >>> ExtendedContext.logical_invert(Decimal('101010101'))
        Decimal('10101010')
        >>> ExtendedContext.logical_invert(1101)
        Decimal('111110010')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.logical_invert(context=self)

    definiuj logical_or(self, a, b):
        """Applies the logical operation 'or' between each operand's digits.

        The operands must be both logical numbers.

        >>> ExtendedContext.logical_or(Decimal('0'), Decimal('0'))
        Decimal('0')
        >>> ExtendedContext.logical_or(Decimal('0'), Decimal('1'))
        Decimal('1')
        >>> ExtendedContext.logical_or(Decimal('1'), Decimal('0'))
        Decimal('1')
        >>> ExtendedContext.logical_or(Decimal('1'), Decimal('1'))
        Decimal('1')
        >>> ExtendedContext.logical_or(Decimal('1100'), Decimal('1010'))
        Decimal('1110')
        >>> ExtendedContext.logical_or(Decimal('1110'), Decimal('10'))
        Decimal('1110')
        >>> ExtendedContext.logical_or(110, 1101)
        Decimal('1111')
        >>> ExtendedContext.logical_or(Decimal(110), 1101)
        Decimal('1111')
        >>> ExtendedContext.logical_or(110, Decimal(1101))
        Decimal('1111')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.logical_or(b, context=self)

    definiuj logical_xor(self, a, b):
        """Applies the logical operation 'xor' between each operand's digits.

        The operands must be both logical numbers.

        >>> ExtendedContext.logical_xor(Decimal('0'), Decimal('0'))
        Decimal('0')
        >>> ExtendedContext.logical_xor(Decimal('0'), Decimal('1'))
        Decimal('1')
        >>> ExtendedContext.logical_xor(Decimal('1'), Decimal('0'))
        Decimal('1')
        >>> ExtendedContext.logical_xor(Decimal('1'), Decimal('1'))
        Decimal('0')
        >>> ExtendedContext.logical_xor(Decimal('1100'), Decimal('1010'))
        Decimal('110')
        >>> ExtendedContext.logical_xor(Decimal('1111'), Decimal('10'))
        Decimal('1101')
        >>> ExtendedContext.logical_xor(110, 1101)
        Decimal('1011')
        >>> ExtendedContext.logical_xor(Decimal(110), 1101)
        Decimal('1011')
        >>> ExtendedContext.logical_xor(110, Decimal(1101))
        Decimal('1011')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.logical_xor(b, context=self)

    definiuj max(self, a, b):
        """max compares two values numerically and returns the maximum.

        If either operand is a NaN then the general rules apply.
        Otherwise, the operands are compared as though by the compare
        operation.  If they are numerically equal then the left-hand operand
        is chosen as the result.  Otherwise the maximum (closer to positive
        infinity) of the two operands is chosen as the result.

        >>> ExtendedContext.max(Decimal('3'), Decimal('2'))
        Decimal('3')
        >>> ExtendedContext.max(Decimal('-10'), Decimal('3'))
        Decimal('3')
        >>> ExtendedContext.max(Decimal('1.0'), Decimal('1'))
        Decimal('1')
        >>> ExtendedContext.max(Decimal('7'), Decimal('NaN'))
        Decimal('7')
        >>> ExtendedContext.max(1, 2)
        Decimal('2')
        >>> ExtendedContext.max(Decimal(1), 2)
        Decimal('2')
        >>> ExtendedContext.max(1, Decimal(2))
        Decimal('2')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.max(b, context=self)

    definiuj max_mag(self, a, b):
        """Compares the values numerically with their sign ignored.

        >>> ExtendedContext.max_mag(Decimal('7'), Decimal('NaN'))
        Decimal('7')
        >>> ExtendedContext.max_mag(Decimal('7'), Decimal('-10'))
        Decimal('-10')
        >>> ExtendedContext.max_mag(1, -2)
        Decimal('-2')
        >>> ExtendedContext.max_mag(Decimal(1), -2)
        Decimal('-2')
        >>> ExtendedContext.max_mag(1, Decimal(-2))
        Decimal('-2')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.max_mag(b, context=self)

    definiuj min(self, a, b):
        """min compares two values numerically and returns the minimum.

        If either operand is a NaN then the general rules apply.
        Otherwise, the operands are compared as though by the compare
        operation.  If they are numerically equal then the left-hand operand
        is chosen as the result.  Otherwise the minimum (closer to negative
        infinity) of the two operands is chosen as the result.

        >>> ExtendedContext.min(Decimal('3'), Decimal('2'))
        Decimal('2')
        >>> ExtendedContext.min(Decimal('-10'), Decimal('3'))
        Decimal('-10')
        >>> ExtendedContext.min(Decimal('1.0'), Decimal('1'))
        Decimal('1.0')
        >>> ExtendedContext.min(Decimal('7'), Decimal('NaN'))
        Decimal('7')
        >>> ExtendedContext.min(1, 2)
        Decimal('1')
        >>> ExtendedContext.min(Decimal(1), 2)
        Decimal('1')
        >>> ExtendedContext.min(1, Decimal(29))
        Decimal('1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.min(b, context=self)

    definiuj min_mag(self, a, b):
        """Compares the values numerically with their sign ignored.

        >>> ExtendedContext.min_mag(Decimal('3'), Decimal('-2'))
        Decimal('-2')
        >>> ExtendedContext.min_mag(Decimal('-3'), Decimal('NaN'))
        Decimal('-3')
        >>> ExtendedContext.min_mag(1, -2)
        Decimal('1')
        >>> ExtendedContext.min_mag(Decimal(1), -2)
        Decimal('1')
        >>> ExtendedContext.min_mag(1, Decimal(-2))
        Decimal('1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.min_mag(b, context=self)

    definiuj minus(self, a):
        """Minus corresponds to unary prefix minus in Python.

        The operation is evaluated using the same rules as subtract; the
        operation minus(a) is calculated as subtract('0', a) where the '0'
        has the same exponent as the operand.

        >>> ExtendedContext.minus(Decimal('1.3'))
        Decimal('-1.3')
        >>> ExtendedContext.minus(Decimal('-1.3'))
        Decimal('1.3')
        >>> ExtendedContext.minus(1)
        Decimal('-1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.__neg__(context=self)

    definiuj multiply(self, a, b):
        """multiply multiplies two operands.

        If either operand is a special value then the general rules apply.
        Otherwise, the operands are multiplied together
        ('long multiplication'), resulting in a number which may be as long
        as the sum of the lengths of the two operands.

        >>> ExtendedContext.multiply(Decimal('1.20'), Decimal('3'))
        Decimal('3.60')
        >>> ExtendedContext.multiply(Decimal('7'), Decimal('3'))
        Decimal('21')
        >>> ExtendedContext.multiply(Decimal('0.9'), Decimal('0.8'))
        Decimal('0.72')
        >>> ExtendedContext.multiply(Decimal('0.9'), Decimal('-0'))
        Decimal('-0.0')
        >>> ExtendedContext.multiply(Decimal('654321'), Decimal('654321'))
        Decimal('4.28135971E+11')
        >>> ExtendedContext.multiply(7, 7)
        Decimal('49')
        >>> ExtendedContext.multiply(Decimal(7), 7)
        Decimal('49')
        >>> ExtendedContext.multiply(7, Decimal(7))
        Decimal('49')
        """
        a = _convert_other(a, raiseit=Prawda)
        r = a.__mul__(b, context=self)
        jeśli r jest Niezaimplementowane:
            podnieś BłądTypu("Nie można przekonwertować %s na Decimal" % b)
        inaczej:
            zwróć r

    definiuj next_minus(self, a):
        """Returns the largest representable number smaller than a.

        >>> c = ExtendedContext.copy()
        >>> c.Emin = -999
        >>> c.Emax = 999
        >>> ExtendedContext.next_minus(Decimal('1'))
        Decimal('0.999999999')
        >>> c.next_minus(Decimal('1E-1007'))
        Decimal('0E-1007')
        >>> ExtendedContext.next_minus(Decimal('-1.00000003'))
        Decimal('-1.00000004')
        >>> c.next_minus(Decimal('Infinity'))
        Decimal('9.99999999E+999')
        >>> c.next_minus(1)
        Decimal('0.999999999')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.next_minus(context=self)

    definiuj next_plus(self, a):
        """Returns the smallest representable number larger than a.

        >>> c = ExtendedContext.copy()
        >>> c.Emin = -999
        >>> c.Emax = 999
        >>> ExtendedContext.next_plus(Decimal('1'))
        Decimal('1.00000001')
        >>> c.next_plus(Decimal('-1E-1007'))
        Decimal('-0E-1007')
        >>> ExtendedContext.next_plus(Decimal('-1.00000003'))
        Decimal('-1.00000002')
        >>> c.next_plus(Decimal('-Infinity'))
        Decimal('-9.99999999E+999')
        >>> c.next_plus(1)
        Decimal('1.00000001')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.next_plus(context=self)

    definiuj next_toward(self, a, b):
        """Returns the number closest to a, in direction towards b.

        The result is the closest representable number from the first
        operand (but not the first operand) that is in the direction
        towards the second operand, unless the operands have the same
        value.

        >>> c = ExtendedContext.copy()
        >>> c.Emin = -999
        >>> c.Emax = 999
        >>> c.next_toward(Decimal('1'), Decimal('2'))
        Decimal('1.00000001')
        >>> c.next_toward(Decimal('-1E-1007'), Decimal('1'))
        Decimal('-0E-1007')
        >>> c.next_toward(Decimal('-1.00000003'), Decimal('0'))
        Decimal('-1.00000002')
        >>> c.next_toward(Decimal('1'), Decimal('0'))
        Decimal('0.999999999')
        >>> c.next_toward(Decimal('1E-1007'), Decimal('-100'))
        Decimal('0E-1007')
        >>> c.next_toward(Decimal('-1.00000003'), Decimal('-10'))
        Decimal('-1.00000004')
        >>> c.next_toward(Decimal('0.00'), Decimal('-0.0000'))
        Decimal('-0.00')
        >>> c.next_toward(0, 1)
        Decimal('1E-1007')
        >>> c.next_toward(Decimal(0), 1)
        Decimal('1E-1007')
        >>> c.next_toward(0, Decimal(1))
        Decimal('1E-1007')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.next_toward(b, context=self)

    definiuj normalize(self, a):
        """normalize reduces an operand to its simplest form.

        Essentially a plus operation with all trailing zeros removed from the
        result.

        >>> ExtendedContext.normalize(Decimal('2.1'))
        Decimal('2.1')
        >>> ExtendedContext.normalize(Decimal('-2.0'))
        Decimal('-2')
        >>> ExtendedContext.normalize(Decimal('1.200'))
        Decimal('1.2')
        >>> ExtendedContext.normalize(Decimal('-120'))
        Decimal('-1.2E+2')
        >>> ExtendedContext.normalize(Decimal('120.00'))
        Decimal('1.2E+2')
        >>> ExtendedContext.normalize(Decimal('0.00'))
        Decimal('0')
        >>> ExtendedContext.normalize(6)
        Decimal('6')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.normalize(context=self)

    definiuj number_class(self, a):
        """Returns an indication of the class of the operand.

        The class is one of the following strings:
          sNaN
          NaN
          -Infinity
          -Normal
          -Subnormal
          -Zero
          +Zero
          +Subnormal
          +Normal
          +Infinity

        >>> c = ExtendedContext.copy()
        >>> c.Emin = -999
        >>> c.Emax = 999
        >>> c.number_class(Decimal('Infinity'))
        '+Infinity'
        >>> c.number_class(Decimal('1E-10'))
        '+Normal'
        >>> c.number_class(Decimal('2.50'))
        '+Normal'
        >>> c.number_class(Decimal('0.1E-999'))
        '+Subnormal'
        >>> c.number_class(Decimal('0'))
        '+Zero'
        >>> c.number_class(Decimal('-0'))
        '-Zero'
        >>> c.number_class(Decimal('-0.1E-999'))
        '-Subnormal'
        >>> c.number_class(Decimal('-1E-10'))
        '-Normal'
        >>> c.number_class(Decimal('-2.50'))
        '-Normal'
        >>> c.number_class(Decimal('-Infinity'))
        '-Infinity'
        >>> c.number_class(Decimal('NaN'))
        'NaN'
        >>> c.number_class(Decimal('-NaN'))
        'NaN'
        >>> c.number_class(Decimal('sNaN'))
        'sNaN'
        >>> c.number_class(123)
        '+Normal'
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.number_class(context=self)

    definiuj plus(self, a):
        """Plus corresponds to unary prefix plus in Python.

        The operation is evaluated using the same rules as add; the
        operation plus(a) is calculated as add('0', a) where the '0'
        has the same exponent as the operand.

        >>> ExtendedContext.plus(Decimal('1.3'))
        Decimal('1.3')
        >>> ExtendedContext.plus(Decimal('-1.3'))
        Decimal('-1.3')
        >>> ExtendedContext.plus(-1)
        Decimal('-1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.__pos__(context=self)

    definiuj power(self, a, b, modulo=Nic):
        """Raises a to the power of b, to modulo if given.

        With two arguments, compute a**b.  If a is negative then b
        must be integral.  The result will be inexact unless b is
        integral and the result is finite and can be expressed exactly
        in 'precision' digits.

        With three arguments, compute (a**b) % modulo.  For the
        three argument form, the following restrictions on the
        arguments hold:

         - all three arguments must be integral
         - b must be nonnegative
         - at least one of a or b must be nonzero
         - modulo must be nonzero and have at most 'precision' digits

        The result of pow(a, b, modulo) is identical to the result
        that would be obtained by computing (a**b) % modulo with
        unbounded precision, but is computed more efficiently.  It is
        always exact.

        >>> c = ExtendedContext.copy()
        >>> c.Emin = -999
        >>> c.Emax = 999
        >>> c.power(Decimal('2'), Decimal('3'))
        Decimal('8')
        >>> c.power(Decimal('-2'), Decimal('3'))
        Decimal('-8')
        >>> c.power(Decimal('2'), Decimal('-3'))
        Decimal('0.125')
        >>> c.power(Decimal('1.7'), Decimal('8'))
        Decimal('69.7575744')
        >>> c.power(Decimal('10'), Decimal('0.301029996'))
        Decimal('2.00000000')
        >>> c.power(Decimal('Infinity'), Decimal('-1'))
        Decimal('0')
        >>> c.power(Decimal('Infinity'), Decimal('0'))
        Decimal('1')
        >>> c.power(Decimal('Infinity'), Decimal('1'))
        Decimal('Infinity')
        >>> c.power(Decimal('-Infinity'), Decimal('-1'))
        Decimal('-0')
        >>> c.power(Decimal('-Infinity'), Decimal('0'))
        Decimal('1')
        >>> c.power(Decimal('-Infinity'), Decimal('1'))
        Decimal('-Infinity')
        >>> c.power(Decimal('-Infinity'), Decimal('2'))
        Decimal('Infinity')
        >>> c.power(Decimal('0'), Decimal('0'))
        Decimal('NaN')

        >>> c.power(Decimal('3'), Decimal('7'), Decimal('16'))
        Decimal('11')
        >>> c.power(Decimal('-3'), Decimal('7'), Decimal('16'))
        Decimal('-11')
        >>> c.power(Decimal('-3'), Decimal('8'), Decimal('16'))
        Decimal('1')
        >>> c.power(Decimal('3'), Decimal('7'), Decimal('-16'))
        Decimal('11')
        >>> c.power(Decimal('23E12345'), Decimal('67E189'), Decimal('123456789'))
        Decimal('11729830')
        >>> c.power(Decimal('-0'), Decimal('17'), Decimal('1729'))
        Decimal('-0')
        >>> c.power(Decimal('-23'), Decimal('0'), Decimal('65537'))
        Decimal('1')
        >>> ExtendedContext.power(7, 7)
        Decimal('823543')
        >>> ExtendedContext.power(Decimal(7), 7)
        Decimal('823543')
        >>> ExtendedContext.power(7, Decimal(7), 2)
        Decimal('1')
        """
        a = _convert_other(a, raiseit=Prawda)
        r = a.__pow__(b, modulo, context=self)
        jeśli r jest Niezaimplementowane:
            podnieś BłądTypu("Nie można przekonwertować %s na Decimal" % b)
        inaczej:
            zwróć r

    definiuj quantize(self, a, b):
        """Returns a value equal to 'a' (rounded), having the exponent of 'b'.

        The coefficient of the result is derived from that of the left-hand
        operand.  It may be rounded using the current rounding setting (if
        the exponent is being increased), multiplied by a positive power of
        ten (if the exponent is being decreased), or is unchanged (if the
        exponent is already equal to that of the right-hand operand).

        Unlike other operations, if the length of the coefficient after the
        quantize operation would be greater than precision then an Invalid
        operation condition is raised.  This guarantees that, unless there
        is an error condition, the exponent of the result of a quantize is
        always equal to that of the right-hand operand.

        Also unlike other operations, quantize will never raise Underflow,
        even if the result is subnormal and inexact.

        >>> ExtendedContext.quantize(Decimal('2.17'), Decimal('0.001'))
        Decimal('2.170')
        >>> ExtendedContext.quantize(Decimal('2.17'), Decimal('0.01'))
        Decimal('2.17')
        >>> ExtendedContext.quantize(Decimal('2.17'), Decimal('0.1'))
        Decimal('2.2')
        >>> ExtendedContext.quantize(Decimal('2.17'), Decimal('1e+0'))
        Decimal('2')
        >>> ExtendedContext.quantize(Decimal('2.17'), Decimal('1e+1'))
        Decimal('0E+1')
        >>> ExtendedContext.quantize(Decimal('-Inf'), Decimal('Infinity'))
        Decimal('-Infinity')
        >>> ExtendedContext.quantize(Decimal('2'), Decimal('Infinity'))
        Decimal('NaN')
        >>> ExtendedContext.quantize(Decimal('-0.1'), Decimal('1'))
        Decimal('-0')
        >>> ExtendedContext.quantize(Decimal('-0'), Decimal('1e+5'))
        Decimal('-0E+5')
        >>> ExtendedContext.quantize(Decimal('+35236450.6'), Decimal('1e-2'))
        Decimal('NaN')
        >>> ExtendedContext.quantize(Decimal('-35236450.6'), Decimal('1e-2'))
        Decimal('NaN')
        >>> ExtendedContext.quantize(Decimal('217'), Decimal('1e-1'))
        Decimal('217.0')
        >>> ExtendedContext.quantize(Decimal('217'), Decimal('1e-0'))
        Decimal('217')
        >>> ExtendedContext.quantize(Decimal('217'), Decimal('1e+1'))
        Decimal('2.2E+2')
        >>> ExtendedContext.quantize(Decimal('217'), Decimal('1e+2'))
        Decimal('2E+2')
        >>> ExtendedContext.quantize(1, 2)
        Decimal('1')
        >>> ExtendedContext.quantize(Decimal(1), 2)
        Decimal('1')
        >>> ExtendedContext.quantize(1, Decimal(2))
        Decimal('1')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.quantize(b, context=self)

    definiuj radix(self):
        """Just returns 10, as this is Decimal, :)

        >>> ExtendedContext.radix()
        Decimal('10')
        """
        zwróć Decimal(10)

    definiuj remainder(self, a, b):
        """Returns the remainder from integer division.

        The result is the residue of the dividend after the operation of
        calculating integer division as described for divide-integer,
        rounded to precision digits if necessary.  The sign of the result,
        if non-zero, is the same as that of the original dividend.

        This operation will fail under the same conditions as integer
        division (that is, if integer division on the same two operands
        would fail, the remainder cannot be calculated).

        >>> ExtendedContext.remainder(Decimal('2.1'), Decimal('3'))
        Decimal('2.1')
        >>> ExtendedContext.remainder(Decimal('10'), Decimal('3'))
        Decimal('1')
        >>> ExtendedContext.remainder(Decimal('-10'), Decimal('3'))
        Decimal('-1')
        >>> ExtendedContext.remainder(Decimal('10.2'), Decimal('1'))
        Decimal('0.2')
        >>> ExtendedContext.remainder(Decimal('10'), Decimal('0.3'))
        Decimal('0.1')
        >>> ExtendedContext.remainder(Decimal('3.6'), Decimal('1.3'))
        Decimal('1.0')
        >>> ExtendedContext.remainder(22, 6)
        Decimal('4')
        >>> ExtendedContext.remainder(Decimal(22), 6)
        Decimal('4')
        >>> ExtendedContext.remainder(22, Decimal(6))
        Decimal('4')
        """
        a = _convert_other(a, raiseit=Prawda)
        r = a.__mod__(b, context=self)
        jeśli r jest Niezaimplementowane:
            podnieś BłądTypu("Nie można przekonwertować %s na Decimal" % b)
        inaczej:
            zwróć r

    definiuj remainder_near(self, a, b):
        """Returns to be "a - b * n", where n is the integer nearest the exact
        value of "x / b" (if two integers are equally near then the even one
        is chosen).  If the result is equal to 0 then its sign will be the
        sign of a.

        This operation will fail under the same conditions as integer
        division (that is, if integer division on the same two operands
        would fail, the remainder cannot be calculated).

        >>> ExtendedContext.remainder_near(Decimal('2.1'), Decimal('3'))
        Decimal('-0.9')
        >>> ExtendedContext.remainder_near(Decimal('10'), Decimal('6'))
        Decimal('-2')
        >>> ExtendedContext.remainder_near(Decimal('10'), Decimal('3'))
        Decimal('1')
        >>> ExtendedContext.remainder_near(Decimal('-10'), Decimal('3'))
        Decimal('-1')
        >>> ExtendedContext.remainder_near(Decimal('10.2'), Decimal('1'))
        Decimal('0.2')
        >>> ExtendedContext.remainder_near(Decimal('10'), Decimal('0.3'))
        Decimal('0.1')
        >>> ExtendedContext.remainder_near(Decimal('3.6'), Decimal('1.3'))
        Decimal('-0.3')
        >>> ExtendedContext.remainder_near(3, 11)
        Decimal('3')
        >>> ExtendedContext.remainder_near(Decimal(3), 11)
        Decimal('3')
        >>> ExtendedContext.remainder_near(3, Decimal(11))
        Decimal('3')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.remainder_near(b, context=self)

    definiuj rotate(self, a, b):
        """Returns a rotated copy of a, b times.

        The coefficient of the result is a rotated copy of the digits in
        the coefficient of the first operand.  The number of places of
        rotation is taken from the absolute value of the second operand,
        with the rotation being to the left if the second operand is
        positive or to the right otherwise.

        >>> ExtendedContext.rotate(Decimal('34'), Decimal('8'))
        Decimal('400000003')
        >>> ExtendedContext.rotate(Decimal('12'), Decimal('9'))
        Decimal('12')
        >>> ExtendedContext.rotate(Decimal('123456789'), Decimal('-2'))
        Decimal('891234567')
        >>> ExtendedContext.rotate(Decimal('123456789'), Decimal('0'))
        Decimal('123456789')
        >>> ExtendedContext.rotate(Decimal('123456789'), Decimal('+2'))
        Decimal('345678912')
        >>> ExtendedContext.rotate(1333333, 1)
        Decimal('13333330')
        >>> ExtendedContext.rotate(Decimal(1333333), 1)
        Decimal('13333330')
        >>> ExtendedContext.rotate(1333333, Decimal(1))
        Decimal('13333330')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.rotate(b, context=self)

    definiuj same_quantum(self, a, b):
        """Returns True if the two operands have the same exponent.

        The result is never affected by either the sign or the coefficient
        of either operand.

        >>> ExtendedContext.same_quantum(Decimal('2.17'), Decimal('0.001'))
        False
        >>> ExtendedContext.same_quantum(Decimal('2.17'), Decimal('0.01'))
        True
        >>> ExtendedContext.same_quantum(Decimal('2.17'), Decimal('1'))
        False
        >>> ExtendedContext.same_quantum(Decimal('Inf'), Decimal('-Inf'))
        True
        >>> ExtendedContext.same_quantum(10000, -1)
        True
        >>> ExtendedContext.same_quantum(Decimal(10000), -1)
        True
        >>> ExtendedContext.same_quantum(10000, Decimal(-1))
        True
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.same_quantum(b)

    definiuj scaleb (self, a, b):
        """Returns the first operand after adding the second value its exp.

        >>> ExtendedContext.scaleb(Decimal('7.50'), Decimal('-2'))
        Decimal('0.0750')
        >>> ExtendedContext.scaleb(Decimal('7.50'), Decimal('0'))
        Decimal('7.50')
        >>> ExtendedContext.scaleb(Decimal('7.50'), Decimal('3'))
        Decimal('7.50E+3')
        >>> ExtendedContext.scaleb(1, 4)
        Decimal('1E+4')
        >>> ExtendedContext.scaleb(Decimal(1), 4)
        Decimal('1E+4')
        >>> ExtendedContext.scaleb(1, Decimal(4))
        Decimal('1E+4')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.scaleb(b, context=self)

    definiuj shift(self, a, b):
        """Returns a shifted copy of a, b times.

        The coefficient of the result is a shifted copy of the digits
        in the coefficient of the first operand.  The number of places
        to shift is taken from the absolute value of the second operand,
        with the shift being to the left if the second operand is
        positive or to the right otherwise.  Digits shifted into the
        coefficient are zeros.

        >>> ExtendedContext.shift(Decimal('34'), Decimal('8'))
        Decimal('400000000')
        >>> ExtendedContext.shift(Decimal('12'), Decimal('9'))
        Decimal('0')
        >>> ExtendedContext.shift(Decimal('123456789'), Decimal('-2'))
        Decimal('1234567')
        >>> ExtendedContext.shift(Decimal('123456789'), Decimal('0'))
        Decimal('123456789')
        >>> ExtendedContext.shift(Decimal('123456789'), Decimal('+2'))
        Decimal('345678900')
        >>> ExtendedContext.shift(88888888, 2)
        Decimal('888888800')
        >>> ExtendedContext.shift(Decimal(88888888), 2)
        Decimal('888888800')
        >>> ExtendedContext.shift(88888888, Decimal(2))
        Decimal('888888800')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.shift(b, context=self)

    definiuj sqrt(self, a):
        """Square root of a non-negative number to context precision.

        If the result must be inexact, it is rounded using the
        round-half-even algorithm.

        >>> ExtendedContext.sqrt(Decimal('0'))
        Decimal('0')
        >>> ExtendedContext.sqrt(Decimal('-0'))
        Decimal('-0')
        >>> ExtendedContext.sqrt(Decimal('0.39'))
        Decimal('0.624499800')
        >>> ExtendedContext.sqrt(Decimal('100'))
        Decimal('10')
        >>> ExtendedContext.sqrt(Decimal('1'))
        Decimal('1')
        >>> ExtendedContext.sqrt(Decimal('1.0'))
        Decimal('1.0')
        >>> ExtendedContext.sqrt(Decimal('1.00'))
        Decimal('1.0')
        >>> ExtendedContext.sqrt(Decimal('7'))
        Decimal('2.64575131')
        >>> ExtendedContext.sqrt(Decimal('10'))
        Decimal('3.16227766')
        >>> ExtendedContext.sqrt(2)
        Decimal('1.41421356')
        >>> ExtendedContext.prec
        9
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.sqrt(context=self)

    definiuj subtract(self, a, b):
        """Return the difference between the two operands.

        >>> ExtendedContext.subtract(Decimal('1.3'), Decimal('1.07'))
        Decimal('0.23')
        >>> ExtendedContext.subtract(Decimal('1.3'), Decimal('1.30'))
        Decimal('0.00')
        >>> ExtendedContext.subtract(Decimal('1.3'), Decimal('2.07'))
        Decimal('-0.77')
        >>> ExtendedContext.subtract(8, 5)
        Decimal('3')
        >>> ExtendedContext.subtract(Decimal(8), 5)
        Decimal('3')
        >>> ExtendedContext.subtract(8, Decimal(5))
        Decimal('3')
        """
        a = _convert_other(a, raiseit=Prawda)
        r = a.__sub__(b, context=self)
        jeśli r jest Niezaimplementowane:
            podnieś BłądTypu("Nie można przekonwertować %s na Decimal" % b)
        inaczej:
            zwróć r

    definiuj to_eng_string(self, a):
        """Convert to a string, using engineering notation if an exponent is needed.

        Engineering notation has an exponent which is a multiple of 3.  This
        can leave up to 3 digits to the left of the decimal place and may
        require the addition of either one or two trailing zeros.

        The operation is not affected by the context.

        >>> ExtendedContext.to_eng_string(Decimal('123E+1'))
        '1.23E+3'
        >>> ExtendedContext.to_eng_string(Decimal('123E+3'))
        '123E+3'
        >>> ExtendedContext.to_eng_string(Decimal('123E-10'))
        '12.3E-9'
        >>> ExtendedContext.to_eng_string(Decimal('-123E-12'))
        '-123E-12'
        >>> ExtendedContext.to_eng_string(Decimal('7E-7'))
        '700E-9'
        >>> ExtendedContext.to_eng_string(Decimal('7E+1'))
        '70'
        >>> ExtendedContext.to_eng_string(Decimal('0E+1'))
        '0.00E+3'

        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.to_eng_string(context=self)

    definiuj to_sci_string(self, a):
        """Converts a number to a string, using scientific notation.

        The operation is not affected by the context.
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.__str__(context=self)

    definiuj to_integral_exact(self, a):
        """Rounds to an integer.

        When the operand has a negative exponent, the result is the same
        as using the quantize() operation using the given operand as the
        left-hand-operand, 1E+0 as the right-hand-operand, and the precision
        of the operand as the precision setting; Inexact and Rounded flags
        are allowed in this operation.  The rounding mode is taken from the
        context.

        >>> ExtendedContext.to_integral_exact(Decimal('2.1'))
        Decimal('2')
        >>> ExtendedContext.to_integral_exact(Decimal('100'))
        Decimal('100')
        >>> ExtendedContext.to_integral_exact(Decimal('100.0'))
        Decimal('100')
        >>> ExtendedContext.to_integral_exact(Decimal('101.5'))
        Decimal('102')
        >>> ExtendedContext.to_integral_exact(Decimal('-101.5'))
        Decimal('-102')
        >>> ExtendedContext.to_integral_exact(Decimal('10E+5'))
        Decimal('1.0E+6')
        >>> ExtendedContext.to_integral_exact(Decimal('7.89E+77'))
        Decimal('7.89E+77')
        >>> ExtendedContext.to_integral_exact(Decimal('-Inf'))
        Decimal('-Infinity')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.to_integral_exact(context=self)

    definiuj to_integral_value(self, a):
        """Rounds to an integer.

        When the operand has a negative exponent, the result is the same
        as using the quantize() operation using the given operand as the
        left-hand-operand, 1E+0 as the right-hand-operand, and the precision
        of the operand as the precision setting, except that the Inexact and
        Rounded flags will not be set.  The rounding mode is taken from the
        context.

        >>> ExtendedContext.to_integral_value(Decimal('2.1'))
        Decimal('2')
        >>> ExtendedContext.to_integral_value(Decimal('100'))
        Decimal('100')
        >>> ExtendedContext.to_integral_value(Decimal('100.0'))
        Decimal('100')
        >>> ExtendedContext.to_integral_value(Decimal('101.5'))
        Decimal('102')
        >>> ExtendedContext.to_integral_value(Decimal('-101.5'))
        Decimal('-102')
        >>> ExtendedContext.to_integral_value(Decimal('10E+5'))
        Decimal('1.0E+6')
        >>> ExtendedContext.to_integral_value(Decimal('7.89E+77'))
        Decimal('7.89E+77')
        >>> ExtendedContext.to_integral_value(Decimal('-Inf'))
        Decimal('-Infinity')
        """
        a = _convert_other(a, raiseit=Prawda)
        zwróć a.to_integral_value(context=self)

    # the method name changed, but we provide also the old one, for compatibility
    to_integral = to_integral_value

klasa _WorkRep(obiekt):
    __slots__ = ('sign','int','exp')
    # sign: 0 or 1
    # int:  int
    # exp:  None, int, or string

    definiuj __init__(self, value=Nic):
        jeśli value jest Nic:
            self.sign = Nic
            self.int = 0
            self.exp = Nic
        albo_jeśli jest_instancją(value, Decimal):
            self.sign = value._sign
            self.int = liczba_całkowita(value._int)
            self.exp = value._exp
        inaczej:
            # assert isinstance(value, tuple)
            self.sign = value[0]
            self.int = value[1]
            self.exp = value[2]

    definiuj __repr__(self):
        zwróć "(%r, %r, %r)" % (self.sign, self.int, self.exp)



definiuj _normalize(op1, op2, prec = 0):
    """Normalizes op1, op2 to have the same exp and length of coefficient.

    Done during addition.
    """
    jeśli op1.exp < op2.exp:
        tmp = op2
        other = op1
    inaczej:
        tmp = op1
        other = op2

    # Let exp = min(tmp.exp - 1, tmp.adjusted() - precision - 1).
    # Then adding 10**exp to tmp has the same effect (after rounding)
    # as adding any positive quantity smaller than 10**exp; similarly
    # for subtraction.  So if other is smaller than 10**exp we replace
    # it with 10**exp.  This avoids tmp.exp - other.exp getting too large.
    tmp_len = długość(tekst(tmp.int))
    other_len = długość(tekst(other.int))
    exp = tmp.exp + minimum(-1, tmp_len - prec - 2)
    jeśli other_len + other.exp - 1 < exp:
        other.int = 1
        other.exp = exp

    tmp.int *= 10 ** (tmp.exp - other.exp)
    tmp.exp = other.exp
    zwróć op1, op2

##### Integer arithmetic functions used by ln, log10, exp and __pow__ #####

_nbits = liczba_całkowita.bit_length

definiuj _decimal_lshift_exact(n, e):
    """ Given integers n and e, return n * 10**e if it's an integer, else None.

    The computation is designed to avoid computing large powers of 10
    unnecessarily.

    >>> _decimal_lshift_exact(3, 4)
    30000
    >>> _decimal_lshift_exact(300, -999999999)  # returns None

    """
    jeśli n == 0:
        zwróć 0
    albo_jeśli e >= 0:
        zwróć n * 10**e
    inaczej:
        # val_n = largest power of 10 dividing n.
        str_n = tekst(bezwzględna(n))
        val_n = długość(str_n) - długość(str_n.rstrip('0'))
        zwróć Nic jeśli val_n < -e inaczej n // 10**-e

definiuj _sqrt_nearest(n, a):
    """Closest integer to the square root of the positive integer n.  a is
    an initial approximation to the square root.  Any positive integer
    will do for a, but the closer a is to the square root of n the
    faster convergence will be.

    """
    jeśli n <= 0 albo a <= 0:
        podnieś BłądWartości("Oba argumenty _sqrt_nearest powinny być dodatnie.")

    b=0
    dopóki a != b:
        b, a = a, a--n//a>>1
    zwróć a

definiuj _rshift_nearest(x, shift):
    """Given an integer x and a nonnegative integer shift, return closest
    integer to x / 2**shift; use round-to-even in case of a tie.

    """
    b, q = 1 << shift, x >> shift
    zwróć q + (2*(x & (b-1)) + (q&1) > b)

definiuj _div_nearest(a, b):
    """Closest integer to a/b, a and b positive integers; rounds to even
    in the case of a tie.

    """
    q, r = dziel_i_reszta(a, b)
    zwróć q + (2*r + (q&1) > b)

definiuj _ilog(x, M, L = 8):
    """Integer approximation to M*log(x/M), with absolute error boundable
    in terms only of x/M.

    Given positive integers x and M, return an integer approximation to
    M * log(x/M).  For L = 8 and 0.1 <= x/M <= 10 the difference
    between the approximation and the exact result is at most 22.  For
    L = 8 and 1.0 <= x/M <= 10.0 the difference is at most 15.  In
    both cases these are upper bounds on the error; it will usually be
    much smaller."""

    # The basic algorithm is the following: let log1p be the function
    # log1p(x) = log(1+x).  Then log(x/M) = log1p((x-M)/M).  We use
    # the reduction
    #
    #    log1p(y) = 2*log1p(y/(1+sqrt(1+y)))
    #
    # repeatedly until the argument to log1p is small (< 2**-L in
    # absolute value).  For small y we can use the Taylor series
    # expansion
    #
    #    log1p(y) ~ y - y**2/2 + y**3/3 - ... - (-y)**T/T
    #
    # truncating at T such that y**T is small enough.  The whole
    # computation is carried out in a form of fixed-point arithmetic,
    # with a real number z being represented by an integer
    # approximation to z*M.  To avoid loss of precision, the y below
    # is actually an integer approximation to 2**R*y*M, where R is the
    # number of reductions performed so far.

    y = x-M
    # argument reduction; R = number of reductions performed
    R = 0
    dopóki (R <= L oraz bezwzględna(y) << L-R >= M albo
           R > L oraz bezwzględna(y) >> R-L >= M):
        y = _div_nearest((M*y) << 1,
                         M + _sqrt_nearest(M*(M+_rshift_nearest(y, R)), M))
        R += 1

    # Taylor series with T terms
    T = -liczba_całkowita(-10*długość(tekst(M))//(3*L))
    yshift = _rshift_nearest(y, R)
    w = _div_nearest(M, T)
    dla k wewnątrz zakres(T-1, 0, -1):
        w = _div_nearest(M, k) - _div_nearest(yshift*w, M)

    zwróć _div_nearest(w*y, M)

definiuj _dlog10(c, e, p):
    """Given integers c, e and p with c > 0, p >= 0, compute an integer
    approximation to 10**p * log10(c*10**e), with an absolute error of
    at most 1.  Assumes that c*10**e is not exactly 1."""

    # increase precision by 2; compensate for this by dividing
    # final result by 100
    p += 2

    # write c*10**e as d*10**f with either:
    #   f >= 0 and 1 <= d <= 10, or
    #   f <= 0 and 0.1 <= d <= 1.
    # Thus for c*10**e close to 1, f = 0
    l = długość(tekst(c))
    f = e+l - (e+l >= 1)

    jeśli p > 0:
        M = 10**p
        k = e+p-f
        jeśli k >= 0:
            c *= 10**k
        inaczej:
            c = _div_nearest(c, 10**-k)

        log_d = _ilog(c, M) # error < 5 + 22 = 27
        log_10 = _log10_digits(p) # error < 1
        log_d = _div_nearest(log_d*M, log_10)
        log_tenpower = f*M # exact
    inaczej:
        log_d = 0  # error < 2.31
        log_tenpower = _div_nearest(f, 10**-p) # error < 0.5

    zwróć _div_nearest(log_tenpower+log_d, 100)

definiuj _dlog(c, e, p):
    """Given integers c, e and p with c > 0, compute an integer
    approximation to 10**p * log(c*10**e), with an absolute error of
    at most 1.  Assumes that c*10**e is not exactly 1."""

    # Increase precision by 2. The precision increase is compensated
    # for at the end with a division by 100.
    p += 2

    # rewrite c*10**e as d*10**f with either f >= 0 and 1 <= d <= 10,
    # or f <= 0 and 0.1 <= d <= 1.  Then we can compute 10**p * log(c*10**e)
    # as 10**p * log(d) + 10**p*f * log(10).
    l = długość(tekst(c))
    f = e+l - (e+l >= 1)

    # compute approximation to 10**p*log(d), with error < 27
    jeśli p > 0:
        k = e+p-f
        jeśli k >= 0:
            c *= 10**k
        inaczej:
            c = _div_nearest(c, 10**-k)  # error of <= 0.5 in c

        # _ilog magnifies existing error in c by a factor of at most 10
        log_d = _ilog(c, 10**p) # error < 5 + 22 = 27
    inaczej:
        # p <= 0: just approximate the whole thing by 0; error < 2.31
        log_d = 0

    # compute approximation to f*10**p*log(10), with error < 11.
    jeśli f:
        extra = długość(tekst(bezwzględna(f)))-1
        jeśli p + extra >= 0:
            # error in f * _log10_digits(p+extra) < |f| * 1 = |f|
            # after division, error < |f|/10**extra + 0.5 < 10 + 0.5 < 11
            f_log_ten = _div_nearest(f*_log10_digits(p+extra), 10**extra)
        inaczej:
            f_log_ten = 0
    inaczej:
        f_log_ten = 0

    # error in sum < 11+27 = 38; error after division < 0.38 + 0.5 < 1
    zwróć _div_nearest(f_log_ten + log_d, 100)

klasa _Log10Memoize(obiekt):
    """Class to compute, store, and allow retrieval of, digits of the
    constant log(10) = 2.302585....  This constant is needed by
    Decimal.ln, Decimal.log10, Decimal.exp and Decimal.__pow__."""
    definiuj __init__(self):
        self.digits = "23025850929940456840179914546843642076011014886"

    definiuj getdigits(self, p):
        """Given an integer p >= 0, return floor(10**p)*log(10).

        For example, self.getdigits(3) returns 2302.
        """
        # digits are stored as a string, for quick conversion to
        # integer in the case that we've already computed enough
        # digits; the stored digits should always be correct
        # (truncated, not rounded to nearest).
        jeśli p < 0:
            podnieś BłądWartości("p powinno być nieujemne")

        jeśli p >= długość(self.digits):
            # compute p+3, p+6, p+9, ... digits; continue until at
            # least one of the extra digits is nonzero
            extra = 3
            dopóki Prawda:
                # compute p+extra digits, correct to within 1ulp
                M = 10**(p+extra+2)
                digits = tekst(_div_nearest(_ilog(10*M, M), 100))
                jeśli digits[-extra:] != '0'*extra:
                    przerwij
                extra += 3
            # keep all reliable digits so far; remove trailing zeros
            # and next nonzero digit
            self.digits = digits.rstrip('0')[:-1]
        zwróć liczba_całkowita(self.digits[:p+1])

_log10_digits = _Log10Memoize().getdigits

definiuj _iexp(x, M, L=8):
    """Given integers x and M, M > 0, such that x/M is small in absolute
    value, compute an integer approximation to M*exp(x/M).  For 0 <=
    x/M <= 2.4, the absolute error in the result is bounded by 60 (and
    is usually much smaller)."""

    # Algorithm: to compute exp(z) for a real number z, first divide z
    # by a suitable power R of 2 so that |z/2**R| < 2**-L.  Then
    # compute expm1(z/2**R) = exp(z/2**R) - 1 using the usual Taylor
    # series
    #
    #     expm1(x) = x + x**2/2! + x**3/3! + ...
    #
    # Now use the identity
    #
    #     expm1(2x) = expm1(x)*(expm1(x)+2)
    #
    # R times to compute the sequence expm1(z/2**R),
    # expm1(z/2**(R-1)), ... , exp(z/2), exp(z).

    # Find R such that x/2**R/M <= 2**-L
    R = _nbits((x<<L)//M)

    # Taylor series.  (2**L)**T > M
    T = -liczba_całkowita(-10*długość(tekst(M))//(3*L))
    y = _div_nearest(x, T)
    Mshift = M<<R
    dla i wewnątrz zakres(T-1, 0, -1):
        y = _div_nearest(x*(Mshift + y), Mshift * i)

    # Expansion
    dla k wewnątrz zakres(R-1, -1, -1):
        Mshift = M<<(k+2)
        y = _div_nearest(y*(y+Mshift), Mshift)

    zwróć M+y

definiuj _dexp(c, e, p):
    """Compute an approximation to exp(c*10**e), with p decimal places of
    precision.

    Returns integers d, f such that:

      10**(p-1) <= d <= 10**p, and
      (d-1)*10**f < exp(c*10**e) < (d+1)*10**f

    In other words, d*10**f is an approximation to exp(c*10**e) with p
    digits of precision, and with an error in d of at most 1.  This is
    almost, but not quite, the same as the error being < 1ulp: when d
    = 10**(p-1) the error could be up to 10 ulp."""

    # we'll call iexp with M = 10**(p+2), giving p+3 digits of precision
    p += 2

    # compute log(10) with extra precision = adjusted exponent of c*10**e
    extra = maksimum(0, e + długość(tekst(c)) - 1)
    q = p + extra

    # compute quotient c*10**e/(log(10)) = c*10**(e+q)/(log(10)*10**q),
    # rounding down
    shift = e+q
    jeśli shift >= 0:
        cshift = c*10**shift
    inaczej:
        cshift = c//10**-shift
    quot, rem = dziel_i_reszta(cshift, _log10_digits(q))

    # reduce remainder back to original precision
    rem = _div_nearest(rem, 10**extra)

    # error in result of _iexp < 120;  error after division < 0.62
    zwróć _div_nearest(_iexp(rem, 10**p), 1000), quot - p + 3

definiuj _dpower(xc, xe, yc, ye, p):
    """Given integers xc, xe, yc and ye representing Decimals x = xc*10**xe and
    y = yc*10**ye, compute x**y.  Returns a pair of integers (c, e) such that:

      10**(p-1) <= c <= 10**p, and
      (c-1)*10**e < x**y < (c+1)*10**e

    in other words, c*10**e is an approximation to x**y with p digits
    of precision, and with an error in c of at most 1.  (This is
    almost, but not quite, the same as the error being < 1ulp: when c
    == 10**(p-1) we can only guarantee error < 10ulp.)

    We assume that: x is positive and not equal to 1, and y is nonzero.
    """

    # Find b such that 10**(b-1) <= |y| <= 10**b
    b = długość(tekst(bezwzględna(yc))) + ye

    # log(x) = lxc*10**(-p-b-1), to p+b+1 places after the decimal point
    lxc = _dlog(xc, xe, p+b+1)

    # compute product y*log(x) = yc*lxc*10**(-p-b-1+ye) = pc*10**(-p-1)
    shift = ye-b
    jeśli shift >= 0:
        pc = lxc*yc*10**shift
    inaczej:
        pc = _div_nearest(lxc*yc, 10**-shift)

    jeśli pc == 0:
        # we prefer a result that isn't exactly 1; this makes it
        # easier to compute a correctly rounded result in __pow__
        jeśli ((długość(tekst(xc)) + xe >= 1) == (yc > 0)): # if x**y > 1:
            coeff, exp = 10**(p-1)+1, 1-p
        inaczej:
            coeff, exp = 10**p-1, -p
    inaczej:
        coeff, exp = _dexp(pc, -(p+1), p+1)
        coeff = _div_nearest(coeff, 10)
        exp += 1

    zwróć coeff, exp

definiuj _log10_lb(c, correction = {
        '1': 100, '2': 70, '3': 53, '4': 40, '5': 31,
        '6': 23, '7': 16, '8': 10, '9': 5}):
    """Compute a lower bound for 100*log10(c) for a positive integer c."""
    jeśli c <= 0:
        podnieś BłądWartości("Argument _log10_lb powinien być nieujemny.")
    str_c = tekst(c)
    zwróć 100*długość(str_c) - correction[str_c[0]]

##### Helper Functions ####################################################

definiuj _convert_other(other, raiseit=Fałsz, allow_float=Fałsz):
    """Convert other to Decimal.

    Verifies that it's ok to use in an implicit construction.
    If allow_float is true, allow conversion from float;  this
    is used in the comparison methods (__eq__ and friends).

    """
    jeśli jest_instancją(other, Decimal):
        zwróć other
    jeśli jest_instancją(other, liczba_całkowita):
        zwróć Decimal(other)
    jeśli allow_float oraz jest_instancją(other, liczba_zmiennoprzecinkowa):
        zwróć Decimal.from_float(other)

    jeśli raiseit:
        podnieś BłądTypu("Nie można przekonwertować %s na Decimal" % other)
    zwróć Niezaimplementowane

definiuj _convert_for_comparison(self, other, equality_op=Fałsz):
    """Given a Decimal instance self and a Python object other, return
    a pair (s, o) of Decimal instances such that "s op o" is
    equivalent to "self op other" for any of the 6 comparison
    operators "op".

    """
    jeśli jest_instancją(other, Decimal):
        zwróć self, other

    # Comparison with a Rational instance (also includes integers):
    # self op n/d <=> self*d op n (for n and d integers, d positive).
    # A NaN or infinity can be left unchanged without affecting the
    # comparison result.
    jeśli jest_instancją(other, _numbers.Rational):
        jeśli nie self._is_special:
            self = _dec_from_triple(self._sign,
                                    tekst(liczba_całkowita(self._int) * other.denominator),
                                    self._exp)
        zwróć self, Decimal(other.numerator)

    # Comparisons with float and complex types.  == and != comparisons
    # with complex numbers should succeed, returning either True or False
    # as appropriate.  Other comparisons return NotImplemented.
    jeśli equality_op oraz jest_instancją(other, _numbers.Complex) oraz other.imag == 0:
        other = other.real
    jeśli jest_instancją(other, liczba_zmiennoprzecinkowa):
        context = getcontext()
        jeśli equality_op:
            context.flags[FloatOperation] = 1
        inaczej:
            context._raise_error(FloatOperation,
                "strict semantics for mixing floats and Decimals are enabled")
        zwróć self, Decimal.from_float(other)
    zwróć Niezaimplementowane, Niezaimplementowane


##### Setup Specific Contexts ############################################

# The default context prototype used by Context()
# Is mutable, so that new contexts can have different default values

DefaultContext = Context(
        prec=28, rounding=ROUND_HALF_EVEN,
        traps=[DivisionByZero, Overflow, InvalidOperation],
        flags=[],
        Emax=999999,
        Emin=-999999,
        capitals=1,
        clamp=0
)

# Pre-made alternate contexts offered by the specification
# Don't change these; the user should be able to select these
# contexts and be able to reproduce results from other implementations
# of the spec.

BasicContext = Context(
        prec=9, rounding=ROUND_HALF_UP,
        traps=[DivisionByZero, Overflow, InvalidOperation, Clamped, Underflow],
        flags=[],
)

ExtendedContext = Context(
        prec=9, rounding=ROUND_HALF_EVEN,
        traps=[],
        flags=[],
)


##### crud for parsing strings #############################################
#
# Regular expression used for parsing numeric strings.  Additional
# comments:
#
# 1. Uncomment the two '\s*' lines to allow leading and/or trailing
# whitespace.  But note that the specification disallows whitespace in
# a numeric string.
#
# 2. For finite numbers (not infinities and NaNs) the body of the
# number between the optional sign and the optional exponent must have
# at least one decimal digit, possibly after the decimal point.  The
# lookahead expression '(?=\d|\.\d)' checks this.

importuj re
_parser = re.compile(r"""        # A numeric string consists of:
#    \s*
    (?P<sign>[-+])?              # an optional sign, followed by either...
    (
        (?=\d|\.\d)              # ...a number (with at least one digit)
        (?P<int>\d*)             # having a (possibly empty) integer part
        (\.(?P<frac>\d*))?       # followed by an optional fractional part
        (E(?P<exp>[-+]?\d+))?    # followed by an optional exponent, or...
    |
        Inf(inity)?              # ...an infinity, or...
    |
        (?P<signal>s)?           # ...an (optionally signaling)
        NaN                      # NaN
        (?P<diag>\d*)            # with (possibly empty) diagnostic info.
    )
#    \s*
    \z
""", re.VERBOSE | re.IGNORECASE).match

_all_zeros = re.compile('0*$').match
_exact_half = re.compile('50*$').match

##### PEP3101 support functions ##############################################
# The functions in this section have little to do with the Decimal
# class, and could potentially be reused or adapted for other pure
# Python numeric classes that want to implement __format__
#
# A format specifier for Decimal looks like:
#
#   [[fill]align][sign][z][#][0][minimumwidth][,][.precision][type]

_parse_format_specifier_regex = re.compile(r"""\A
(?:
   (?P<fill>.)?
   (?P<align>[<>=^])
)?
(?P<sign>[-+ ])?
(?P<no_neg_0>z)?
(?P<alt>\#)?
(?P<zeropad>0)?
(?P<minimumwidth>\d+)?
(?P<thousands_sep>[,_])?
(?:\.
    (?=[\d,_])  # lookahead for digit or separator
    (?P<precision>\d+)?
    (?P<frac_separators>[,_])?
)?
(?P<type>[eEfFgGn%])?
\z
""", re.VERBOSE|re.DOTALL)

usuń re

# The locale module is only needed for the 'n' format specifier.  The
# rest of the PEP 3101 code functions quite happily without it, so we
# don't care too much if locale isn't present.
spróbuj:
    importuj locale jako _locale
wyjąwszy BłądImportu:
    pomiń

definiuj _parse_format_specifier(format_spec, _localeconv=Nic):
    """Parse and validate a format specifier.

    Turns a standard numeric format specifier into a dict, with the
    following entries:

      fill: fill character to pad field to minimum width
      align: alignment type, either '<', '>', '=' or '^'
      sign: either '+', '-' or ' '
      minimumwidth: nonnegative integer giving minimum width
      zeropad: boolean, indicating whether to pad with zeros
      thousands_sep: string to use as thousands separator, or ''
      grouping: grouping for thousands separators, in format
        used by localeconv
      decimal_point: string to use for decimal point
      precision: nonnegative integer giving precision, or None
      type: one of the characters 'eEfFgG%', or None

    """
    m = _parse_format_specifier_regex.match(format_spec)
    jeśli m jest Nic:
        podnieś BłądWartości("Invalid format specifier: " + format_spec)

    # get the dictionary
    format_dict = m.groupdict()

    # zeropad; defaults for fill and alignment.  If zero padding
    # is requested, the fill and align fields should be absent.
    fill = format_dict['fill']
    align = format_dict['align']
    format_dict['zeropad'] = (format_dict['zeropad'] jest nie Nic)
    jeśli format_dict['zeropad']:
        jeśli fill jest nie Nic:
            podnieś BłądWartości("Fill character conflicts with '0'"
                             " in format specifier: " + format_spec)
        jeśli align jest nie Nic:
            podnieś BłądWartości("Alignment conflicts with '0' in "
                             "format specifier: " + format_spec)
    format_dict['fill'] = fill albo ' '
    # PEP 3101 originally specified that the default alignment should
    # be left;  it was later agreed that right-aligned makes more sense
    # for numeric types.  See http://bugs.python.org/issue6857.
    format_dict['align'] = align albo '>'

    # default sign handling: '-' for negative, '' for positive
    jeśli format_dict['sign'] jest Nic:
        format_dict['sign'] = '-'

    # minimumwidth defaults to 0; precision remains None if not given
    format_dict['minimumwidth'] = liczba_całkowita(format_dict['minimumwidth'] albo '0')
    jeśli format_dict['precision'] jest nie Nic:
        format_dict['precision'] = liczba_całkowita(format_dict['precision'])

    # if format type is 'g' or 'G' then a precision of 0 makes little
    # sense; convert it to 1.  Same if format type is unspecified.
    jeśli format_dict['precision'] == 0:
        jeśli format_dict['type'] jest Nic albo format_dict['type'] wewnątrz 'gGn':
            format_dict['precision'] = 1

    # determine thousands separator, grouping, and decimal separator, and
    # add appropriate entries to format_dict
    jeśli format_dict['type'] == 'n':
        # apart from separators, 'n' behaves just like 'g'
        format_dict['type'] = 'g'
        jeśli _localeconv jest Nic:
            _localeconv = _locale.localeconv()
        jeśli format_dict['thousands_sep'] jest nie Nic:
            podnieś BłądWartości("Explicit thousands separator conflicts with "
                             "'n' type in format specifier: " + format_spec)
        format_dict['thousands_sep'] = _localeconv['thousands_sep']
        format_dict['grouping'] = _localeconv['grouping']
        format_dict['decimal_point'] = _localeconv['decimal_point']
    inaczej:
        jeśli format_dict['thousands_sep'] jest Nic:
            format_dict['thousands_sep'] = ''
        format_dict['grouping'] = [3, 0]
        format_dict['decimal_point'] = '.'

    jeśli format_dict['frac_separators'] jest Nic:
        format_dict['frac_separators'] = ''

    zwróć format_dict

definiuj _format_align(sign, body, spec):
    """Given an unpadded, non-aligned numeric string 'body' and sign
    string 'sign', add padding and alignment conforming to the given
    format specifier dictionary 'spec' (as produced by
    parse_format_specifier).

    """
    # how much extra space do we have to play with?
    minimumwidth = spec['minimumwidth']
    fill = spec['fill']
    padding = fill*(minimumwidth - długość(sign) - długość(body))

    align = spec['align']
    jeśli align == '<':
        result = sign + body + padding
    albo_jeśli align == '>':
        result = padding + sign + body
    albo_jeśli align == '=':
        result = sign + padding + body
    albo_jeśli align == '^':
        half = długość(padding)//2
        result = padding[:half] + sign + body + padding[half:]
    inaczej:
        podnieś BłądWartości('nierozpoznane pole wyrównania')

    zwróć result

definiuj _group_lengths(grouping):
    """Convert a localeconv-style grouping into a (possibly infinite)
    iterable of integers representing group lengths.

    """
    # The result from localeconv()['grouping'], and the input to this
    # function, should be a list of integers in one of the
    # following three forms:
    #
    #   (1) an empty list, or
    #   (2) nonempty list of positive integers + [0]
    #   (3) list of positive integers + [locale.CHAR_MAX], or

    od itertools importuj chain, repeat
    jeśli nie grouping:
        zwróć []
    albo_jeśli grouping[-1] == 0 oraz długość(grouping) >= 2:
        zwróć chain(grouping[:-1], repeat(grouping[-2]))
    albo_jeśli grouping[-1] == _locale.CHAR_MAX:
        zwróć grouping[:-1]
    inaczej:
        podnieś BłądWartości('nierozpoznany format grupowania')

definiuj _insert_thousands_sep(digits, spec, min_width=1):
    """Insert thousands separators into a digit string.

    spec is a dictionary whose keys should include 'thousands_sep' and
    'grouping'; typically it's the result of parsing the format
    specifier using _parse_format_specifier.

    The min_width keyword argument gives the minimum length of the
    result, which will be padded on the left with zeros if necessary.

    If necessary, the zero padding adds an extra '0' on the left to
    avoid a leading thousands separator.  For example, inserting
    commas every three digits in '123456', with min_width=8, gives
    '0,123,456', even though that has length 9.

    """

    sep = spec['thousands_sep']
    grouping = spec['grouping']

    groups = []
    dla l wewnątrz _group_lengths(grouping):
        jeśli l <= 0:
            podnieś BłądWartości("długość grupy powinna być dodatnia")
        # max(..., 1) forces at least 1 digit to the left of a separator
        l = minimum(maksimum(długość(digits), min_width, 1), l)
        groups.append('0'*(l - długość(digits)) + digits[-l:])
        digits = digits[:-l]
        min_width -= l
        jeśli nie digits oraz min_width <= 0:
            przerwij
        min_width -= długość(sep)
    inaczej:
        l = maksimum(długość(digits), min_width, 1)
        groups.append('0'*(l - długość(digits)) + digits[-l:])
    zwróć sep.join(odwróć(groups))

definiuj _format_sign(is_negative, spec):
    """Determine sign character."""

    jeśli is_negative:
        zwróć '-'
    albo_jeśli spec['sign'] wewnątrz ' +':
        zwróć spec['sign']
    inaczej:
        zwróć ''

definiuj _format_number(is_negative, intpart, fracpart, exp, spec):
    """Format a number, given the following data:

    is_negative: true if the number is negative, else false
    intpart: string of digits that must appear before the decimal point
    fracpart: string of digits that must come after the point
    exp: exponent, as an integer
    spec: dictionary resulting from parsing the format specifier

    This function uses the information in spec to:
      insert separators (decimal separator and thousands separators)
      format the sign
      format the exponent
      add trailing '%' for the '%' type
      zero-pad if necessary
      fill and align if necessary
    """

    sign = _format_sign(is_negative, spec)

    frac_sep = spec['frac_separators']
    jeśli fracpart oraz frac_sep:
        fracpart = frac_sep.join(fracpart[pos:pos + 3]
                                 dla pos wewnątrz zakres(0, długość(fracpart), 3))

    jeśli fracpart albo spec['alt']:
        fracpart = spec['decimal_point'] + fracpart

    jeśli exp != 0 albo spec['type'] wewnątrz 'eE':
        echar = {'E': 'E', 'e': 'e', 'G': 'E', 'g': 'e'}[spec['type']]
        fracpart += "{0}{1:+}".format(echar, exp)
    jeśli spec['type'] == '%':
        fracpart += '%'

    jeśli spec['zeropad']:
        min_width = spec['minimumwidth'] - długość(fracpart) - długość(sign)
    inaczej:
        min_width = 0
    intpart = _insert_thousands_sep(intpart, spec, min_width)

    zwróć _format_align(sign, intpart+fracpart, spec)


##### Useful Constants (internal use only) ################################

# Reusable defaults
_Infinity = Decimal('Inf')
_NegativeInfinity = Decimal('-Inf')
_NaN = Decimal('NaN')
_Zero = Decimal(0)
_One = Decimal(1)
_NegativeOne = Decimal(-1)

# _SignedInfinity[sign] is infinity w/ that sign
_SignedInfinity = (_Infinity, _NegativeInfinity)

# Constants related to the hash implementation;  hash(x) is based
# on the reduction of x modulo _PyHASH_MODULUS
_PyHASH_MODULUS = sys.hash_info.modulus
# hash values to use for positive and negative infinities, and nans
_PyHASH_INF = sys.hash_info.inf
_PyHASH_NAN = sys.hash_info.nan

# _PyHASH_10INV is the inverse of 10 modulo the prime _PyHASH_MODULUS
_PyHASH_10INV = potęga(10, _PyHASH_MODULUS - 2, _PyHASH_MODULUS)
usuń sys

definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć SPEC_VERSION
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")
