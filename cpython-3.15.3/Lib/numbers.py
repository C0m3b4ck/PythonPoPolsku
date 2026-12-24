# Copyright 2007 Google, Inc. All Rights Reserved.
# Licensed to PSF under a Contributor Agreement.

"""Abstract Base Classes (ABCs) for numbers, according to PEP 3141.

TODO: Fill out more detailed documentation on the operators."""

############ Maintenance notes #########################################
#
# ABCs are different from other standard library modules in that they
# specify compliance tests.  In general, once an ABC has been published,
# new methods (either abstract or concrete) cannot be added.
#
# Though classes that inherit from an ABC would automatically receive a
# new mixin method, registered classes would become non-compliant and
# violate the contract promised by ``isinstance(someobj, SomeABC)``.
#
# Though irritating, the correct procedure for adding new abstract or
# mixin methods is to create a new ABC as a subclass of the previous
# ABC.
#
# Because they are so hard to change, new ABCs should have their APIs
# carefully thought through prior to publication.
#
# Since ABCMeta only checks for the presence of methods, it is possible
# to alter the signature of a method by adding optional arguments
# or changing parameter names.  This is still a bit dubious but at
# least it won't cause isinstance() to return an incorrect result.
#
#
#######################################################################

od abc importuj ABCMeta, abstractmethod

__all__ = ["Number", "Complex", "Real", "Rational", "Integral"]

klasa Number(metaclass=ABCMeta):
    """All numbers inherit from this class.

    If you just want to check if an argument x is a number, without
    caring what kind, use isinstance(x, Number).
    """
    __slots__ = ()

    # Concrete numeric types must provide their own hash implementation
    __hash__ = Nic


## Notes on Decimal
## ----------------
## Decimal has all of the methods specified by the Real abc, but it should
## not be registered as a Real because decimals do not interoperate with
## binary floats (i.e.  Decimal('3.14') + 2.71828 is undefined).  But,
## abstract reals are expected to interoperate (i.e. R1 + R2 should be
## expected to work if R1 and R2 are both Reals).

klasa Complex(Number):
    """Complex defines the operations that work on the builtin complex type.

    In short, those are: a conversion to complex, .real, .imag, +, -,
    *, /, **, abs(), .conjugate, ==, and !=.

    If it is given heterogeneous arguments, and doesn't have special
    knowledge about them, it should fall back to the builtin complex
    type as described below.
    """

    __slots__ = ()

    @abstractmethod
    definiuj __complex__(self):
        """Return a builtin complex instance. Called for complex(self)."""

    definiuj __bool__(self):
        """True if self != 0. Called for bool(self)."""
        zwróć self != 0

    @właściwość
    @abstractmethod
    definiuj real(self):
        """Retrieve the real component of this number.

        This should subclass Real.
        """
        podnieś BłądNiezaimplementowania

    @właściwość
    @abstractmethod
    definiuj imag(self):
        """Retrieve the imaginary component of this number.

        This should subclass Real.
        """
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __add__(self, other):
        """self + other"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __radd__(self, other):
        """other + self"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __neg__(self):
        """-self"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __pos__(self):
        """+self"""
        podnieś BłądNiezaimplementowania

    definiuj __sub__(self, other):
        """self - other"""
        zwróć self + -other

    definiuj __rsub__(self, other):
        """other - self"""
        zwróć -self + other

    @abstractmethod
    definiuj __mul__(self, other):
        """self * other"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __rmul__(self, other):
        """other * self"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __truediv__(self, other):
        """self / other: Should promote to float when necessary."""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __rtruediv__(self, other):
        """other / self"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __pow__(self, exponent):
        """self ** exponent; should promote to float or complex when necessary."""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __rpow__(self, base):
        """base ** self"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __abs__(self):
        """Returns the Real distance from 0. Called for abs(self)."""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj conjugate(self):
        """(x+y*i).conjugate() returns (x-y*i)."""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __eq__(self, other):
        """self == other"""
        podnieś BłądNiezaimplementowania

Complex.register(liczba_zespolona)


klasa Real(Complex):
    """To Complex, Real adds the operations that work on real numbers.

    In short, those are: a conversion to float, trunc(), divmod,
    %, <, <=, >, and >=.

    Real also provides defaults for the derived operations.
    """

    __slots__ = ()

    @abstractmethod
    definiuj __float__(self):
        """Any Real can be converted to a native float object.

        Called for float(self)."""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __trunc__(self):
        """trunc(self): Truncates self to an Integral.

        Returns an Integral i such that:
          * i > 0 iff self > 0;
          * abs(i) <= abs(self);
          * for any Integral j satisfying the first two conditions,
            abs(i) >= abs(j) [i.e. i has "maximal" abs among those].
        i.e. "truncate towards 0".
        """
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __floor__(self):
        """Finds the greatest Integral <= self."""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __ceil__(self):
        """Finds the least Integral >= self."""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __round__(self, ndigits=Nic):
        """Rounds self to ndigits decimal places, defaulting to 0.

        If ndigits is omitted or None, returns an Integral, otherwise
        returns a Real. Rounds half toward even.
        """
        podnieś BłądNiezaimplementowania

    definiuj __divmod__(self, other):
        """divmod(self, other): The pair (self // other, self % other).

        Sometimes this can be computed faster than the pair of
        operations.
        """
        zwróć (self // other, self % other)

    definiuj __rdivmod__(self, other):
        """divmod(other, self): The pair (other // self, other % self).

        Sometimes this can be computed faster than the pair of
        operations.
        """
        zwróć (other // self, other % self)

    @abstractmethod
    definiuj __floordiv__(self, other):
        """self // other: The floor() of self/other."""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __rfloordiv__(self, other):
        """other // self: The floor() of other/self."""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __mod__(self, other):
        """self % other"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __rmod__(self, other):
        """other % self"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __lt__(self, other):
        """self < other

        < on Reals defines a total ordering, except perhaps for NaN."""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __le__(self, other):
        """self <= other"""
        podnieś BłądNiezaimplementowania

    # Concrete implementations of Complex abstract methods.
    definiuj __complex__(self):
        """complex(self) == complex(float(self), 0)"""
        zwróć liczba_zespolona(liczba_zmiennoprzecinkowa(self))

    @właściwość
    definiuj real(self):
        """Real numbers are their real component."""
        zwróć +self

    @właściwość
    definiuj imag(self):
        """Real numbers have no imaginary component."""
        zwróć 0

    definiuj conjugate(self):
        """Conjugate is a no-op for Reals."""
        zwróć +self

Real.register(liczba_zmiennoprzecinkowa)


klasa Rational(Real):
    """To Real, Rational adds numerator and denominator properties.

    The numerator and denominator values should be in lowest terms,
    with a positive denominator.
    """

    __slots__ = ()

    @właściwość
    @abstractmethod
    definiuj numerator(self):
        """The numerator of a rational number in lowest terms."""
        podnieś BłądNiezaimplementowania

    @właściwość
    @abstractmethod
    definiuj denominator(self):
        """The denominator of a rational number in lowest terms.

        This denominator should be positive.
        """
        podnieś BłądNiezaimplementowania

    # Concrete implementation of Real's conversion to float.
    definiuj __float__(self):
        """float(self) = self.numerator / self.denominator

        It's important that this conversion use the integer's "true"
        division rather than casting one side to float before dividing
        so that ratios of huge integers convert without overflowing.

        """
        zwróć liczba_całkowita(self.numerator) / liczba_całkowita(self.denominator)


klasa Integral(Rational):
    """Integral adds methods that work on integral numbers.

    In short, these are conversion to int, pow with modulus, and the
    bit-string operations.
    """

    __slots__ = ()

    @abstractmethod
    definiuj __int__(self):
        """int(self)"""
        podnieś BłądNiezaimplementowania

    definiuj __index__(self):
        """Called whenever an index is needed, such as in slicing"""
        zwróć liczba_całkowita(self)

    @abstractmethod
    definiuj __pow__(self, exponent, modulus=Nic):
        """self ** exponent % modulus, but maybe faster.

        Accept the modulus argument if you want to support the
        3-argument version of pow(). Raise a TypeError if exponent < 0
        or any argument isn't Integral. Otherwise, just implement the
        2-argument version described in Complex.
        """
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __lshift__(self, other):
        """self << other"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __rlshift__(self, other):
        """other << self"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __rshift__(self, other):
        """self >> other"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __rrshift__(self, other):
        """other >> self"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __and__(self, other):
        """self & other"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __rand__(self, other):
        """other & self"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __xor__(self, other):
        """self ^ other"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __rxor__(self, other):
        """other ^ self"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __or__(self, other):
        """self | other"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __ror__(self, other):
        """other | self"""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __invert__(self):
        """~self"""
        podnieś BłądNiezaimplementowania

    # Concrete implementations of Rational and Real abstract methods.
    definiuj __float__(self):
        """float(self) == float(int(self))"""
        zwróć liczba_zmiennoprzecinkowa(liczba_całkowita(self))

    @właściwość
    definiuj numerator(self):
        """Integers are their own numerators."""
        zwróć +self

    @właściwość
    definiuj denominator(self):
        """Integers have a denominator of 1."""
        zwróć 1

Integral.register(liczba_całkowita)
