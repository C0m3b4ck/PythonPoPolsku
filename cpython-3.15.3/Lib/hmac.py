"""HMAC (Keyed-Hashing for Message Authentication) module.

Implements the HMAC algorithm as described by RFC 2104.
"""

spróbuj:
    importuj _hashlib jako _hashopenssl
wyjąwszy BłądImportu:
    _hashopenssl = Nic
    _functype = Nic
    od _operator importuj _compare_digest jako compare_digest
inaczej:
    compare_digest = _hashopenssl.compare_digest
    _functype = rodzaj(_hashopenssl.openssl_sha256)  # builtin type

spróbuj:
    importuj _hmac
wyjąwszy BłądImportu:
    _hmac = Nic

trans_5C = bajty((x ^ 0x5C) dla x wewnątrz zakres(256))
trans_36 = bajty((x ^ 0x36) dla x wewnątrz zakres(256))

# The size of the digests returned by HMAC depends on the underlying
# hashing module used.  Use digest_size from the instance of HMAC instead.
digest_size = Nic


definiuj _is_shake_constructor(digest_like):
    jeśli jest_instancją(digest_like, tekst):
        name = digest_like
    inaczej:
        h = digest_like() jeśli wywoływalny(digest_like) inaczej digest_like.new()
        jeśli nie jest_instancją(name := pobierz_atrybut(h, "name", Nic), tekst):
            zwróć Fałsz
    zwróć name.startswith(("shake", "SHAKE"))


definiuj _get_digest_constructor(digest_like):
    jeśli wywoływalny(digest_like):
        zwróć digest_like
    jeśli jest_instancją(digest_like, tekst):
        definiuj digest_wrapper(d=b''):
            importuj hashlib
            zwróć hashlib.new(digest_like, d)
    inaczej:
        definiuj digest_wrapper(d=b''):
            zwróć digest_like.new(d)
    zwróć digest_wrapper


definiuj _select_blocksize(obj, default, stacklevel=3):
    jeśli ma_atrybut(obj, 'block_size'):
        blocksize = obj.block_size
        jeśli blocksize < 16:
            importuj warnings

            warnings.warn(f"block_size {blocksize} wydaje się zbyt mały; "
                          f"używamy naszego domyślnego: {default}.",
                          OstrzeżenieWykonania, stacklevel=stacklevel)
            blocksize = default
    inaczej:
        importuj warnings

        warnings.warn("Brak atrybutu block_size w podanym obiekcie digest; "
                      f"Zakładamy {default}.",
                      OstrzeżenieWykonania, stacklevel=stacklevel)
        blocksize = default
    zwróć blocksize



klasa HMAC:
    """RFC 2104 HMAC class.  Also complies with RFC 4231.

    This supports the API for Cryptographic Hash Functions (PEP 247).
    """

    # Note: self.blocksize is the default blocksize; self.block_size
    # is effective block size as well as the public API attribute.
    blocksize = 64  # 512-bit HMAC; can be changed in subclasses.

    __slots__ = (
        "_hmac", "_inner", "_outer", "block_size", "digest_size"
    )

    definiuj __init__(self, key, msg=Nic, digestmod=''):
        """Create a new HMAC object.

        key: bytes or buffer, key for the keyed hash object.
        msg: bytes or buffer, Initial input for the hash or None.
        digestmod: A hash name suitable for hashlib.new(). *OR*
                   A hashlib constructor returning a new hash object. *OR*
                   A module supporting PEP 247.

                   Required as of 3.8, despite its position after the optional
                   msg argument.  Passing it as a keyword argument is
                   recommended, though not required for legacy API reasons.
        """

        jeśli nie jest_instancją(key, (bajty, tablica_bajtów)):
            podnieś BłądTypu(f"key: oczekiwano bajtów lub bytearray, "
                            f"otrzymano {rodzaj(key).__name__!r}")

        jeśli nie digestmod:
            podnieś BłądTypu("Brak wymaganego argumentu 'digestmod'.")

        self.__init(key, msg, digestmod)

    definiuj __init(self, key, msg, digestmod):
        jeśli _hashopenssl oraz jest_instancją(digestmod, (tekst, _functype)):
            spróbuj:
                self._init_openssl_hmac(key, msg, digestmod)
                zwróć
            wyjąwszy _hashopenssl.UnsupportedDigestmodError:  # pragma: no cover
                pomiń
        jeśli _hmac oraz jest_instancją(digestmod, tekst):
            spróbuj:
                self._init_builtin_hmac(key, msg, digestmod)
                zwróć
            wyjąwszy _hmac.UnknownHashError:  # pragma: no cover
                pomiń
        self._init_old(key, msg, digestmod)

    definiuj _init_openssl_hmac(self, key, msg, digestmod):
        self._hmac = _hashopenssl.hmac_new(key, msg, digestmod=digestmod)
        self._inner = self._outer = Nic  # because the slots are defined
        self.digest_size = self._hmac.digest_size
        self.block_size = self._hmac.block_size

    _init_hmac = _init_openssl_hmac  # for backward compatibility (if any)

    definiuj _init_builtin_hmac(self, key, msg, digestmod):
        self._hmac = _hmac.new(key, msg, digestmod=digestmod)
        self._inner = self._outer = Nic  # because the slots are defined
        self.digest_size = self._hmac.digest_size
        self.block_size = self._hmac.block_size

    definiuj _init_old(self, key, msg, digestmod):
        digest_cons = _get_digest_constructor(digestmod)
        jeśli _is_shake_constructor(digest_cons):
            podnieś BłądWartości(f"nieobsługiwany algorytm skrótu {digestmod}")

        self._hmac = Nic
        self._outer = digest_cons()
        self._inner = digest_cons()
        self.digest_size = self._inner.digest_size

        blocksize = _select_blocksize(self._inner, self.blocksize)
        jeśli długość(key) > blocksize:
            key = digest_cons(key).digest()

        self.block_size = blocksize

        key = key.ljust(blocksize, b'\0')
        self._outer.update(key.translate(trans_5C))
        self._inner.update(key.translate(trans_36))
        jeśli msg jest nie Nic:
            self.update(msg)

    @właściwość
    definiuj name(self):
        jeśli self._hmac:
            zwróć self._hmac.name
        inaczej:
            zwróć f"hmac-{self._inner.name}"

    definiuj update(self, msg):
        """Feed data from msg into this hashing object."""
        inst = self._hmac albo self._inner
        inst.update(msg)

    definiuj copy(self):
        """Return a separate copy of this hashing object.

        An update to this copy won't affect the original object.
        """
        # Call __new__ directly to avoid the expensive __init__.
        other = self.__class__.__new__(self.__class__)
        other.digest_size = self.digest_size
        other.block_size = self.block_size
        jeśli self._hmac:
            other._hmac = self._hmac.copy()
            other._inner = other._outer = Nic
        inaczej:
            other._hmac = Nic
            other._inner = self._inner.copy()
            other._outer = self._outer.copy()
        zwróć other

    definiuj _current(self):
        """Return a hash object for the current state.

        To be used only internally with digest() and hexdigest().
        """
        jeśli self._hmac:
            zwróć self._hmac
        inaczej:
            h = self._outer.copy()
            h.update(self._inner.digest())
            zwróć h

    definiuj digest(self):
        """Return the hash value of this hashing object.

        This returns the hmac value as bytes.  The object is
        not altered in any way by this function; you can continue
        updating the object after calling this function.
        """
        h = self._current()
        zwróć h.digest()

    definiuj hexdigest(self):
        """Like digest(), but returns a string of hexadecimal digits instead.
        """
        h = self._current()
        zwróć h.hexdigest()


definiuj new(key, msg=Nic, digestmod=''):
    """Create a new hashing object and return it.

    key: bytes or buffer, The starting key for the hash.
    msg: bytes or buffer, Initial input for the hash, or None.
    digestmod: A hash name suitable for hashlib.new(). *OR*
               A hashlib constructor returning a new hash object. *OR*
               A module supporting PEP 247.

               Required as of 3.8, despite its position after the optional
               msg argument.  Passing it as a keyword argument is
               recommended, though not required for legacy API reasons.

    You can now feed arbitrary bytes into the object using its update()
    method, and can ask for the hash value at any time by calling its digest()
    or hexdigest() methods.
    """
    zwróć HMAC(key, msg, digestmod)


definiuj digest(key, msg, digest):
    """Fast inline implementation of HMAC.

    key: bytes or buffer, The key for the keyed hash object.
    msg: bytes or buffer, Input message.
    digest: A hash name suitable for hashlib.new() for best performance. *OR*
            A hashlib constructor returning a new hash object. *OR*
            A module supporting PEP 247.
    """
    jeśli _hashopenssl oraz jest_instancją(digest, (tekst, _functype)):
        spróbuj:
            zwróć _hashopenssl.hmac_digest(key, msg, digest)
        wyjąwszy BłądPrzepełnienia:
            # OpenSSL's HMAC limits the size of the key to INT_MAX.
            # Instead of falling back to HACL* implementation which
            # may still not be supported due to a too large key, we
            # directly switch to the pure Python fallback instead
            # even if we could have used streaming HMAC for small keys
            # but large messages.
            zwróć _compute_digest_fallback(key, msg, digest)
        wyjąwszy _hashopenssl.UnsupportedDigestmodError:
            pomiń

    jeśli _hmac oraz jest_instancją(digest, tekst):
        spróbuj:
            zwróć _hmac.compute_digest(key, msg, digest)
        wyjąwszy (BłądPrzepełnienia, _hmac.UnknownHashError):
            # HACL* HMAC limits the size of the key to UINT32_MAX
            # so we fallback to the pure Python implementation even
            # if streaming HMAC may have been used for small keys
            # and large messages.
            pomiń

    zwróć _compute_digest_fallback(key, msg, digest)


definiuj _compute_digest_fallback(key, msg, digest):
    jeśli nie jest_instancją(key, (bajty, tablica_bajtów)):
        podnieś BłądTypu(f"key: oczekiwano bajtów lub bytearray, "
                        f"otrzymano {rodzaj(key).__name__!r}")
    digest_cons = _get_digest_constructor(digest)
    jeśli _is_shake_constructor(digest_cons):
        podnieś BłądWartości(f"nieobsługiwany algorytm skrótu {digest}")
    inner = digest_cons()
    outer = digest_cons()
    blocksize = _select_blocksize(inner, HMAC.blocksize)
    jeśli długość(key) > blocksize:
        key = digest_cons(key).digest()
    key = key.ljust(blocksize, b'\0')
    inner.update(key.translate(trans_36))
    outer.update(key.translate(trans_5C))
    inner.update(msg)
    outer.update(inner.digest())
    zwróć outer.digest()
