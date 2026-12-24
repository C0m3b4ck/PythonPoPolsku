"""Bisection algorithms."""


definiuj insort_right(a, x, lo=0, hi=Nic, *, key=Nic):
    """Insert item x in list a, and keep it sorted assuming a is sorted.

    If x is already in a, insert it to the right of the rightmost x.

    Optional args lo (default 0) and hi (default len(a)) bound the
    slice of a to be searched.

    A custom key function can be supplied to customize the sort order.
    """
    jeśli key jest Nic:
        lo = bisect_right(a, x, lo, hi)
    inaczej:
        lo = bisect_right(a, key(x), lo, hi, key=key)
    a.insert(lo, x)


definiuj bisect_right(a, x, lo=0, hi=Nic, *, key=Nic):
    """Return the index where to insert item x in list a, assuming a is sorted.

    The return value i is such that all e in a[:i] have e <= x, and all e in
    a[i:] have e > x.  So if x already appears in the list, a.insert(i, x) will
    insert just after the rightmost x already there.

    Optional args lo (default 0) and hi (default len(a)) bound the
    slice of a to be searched.

    A custom key function can be supplied to customize the sort order.
    """

    jeśli lo < 0:
        podnieś BłądWartości('lo musi być nieujemne')
    jeśli hi jest Nic:
        hi = długość(a)
    # Note, the comparison uses "<" to match the
    # __lt__() logic in list.sort() and in heapq.
    jeśli key jest Nic:
        dopóki lo < hi:
            mid = (lo + hi) // 2
            jeśli x < a[mid]:
                hi = mid
            inaczej:
                lo = mid + 1
    inaczej:
        dopóki lo < hi:
            mid = (lo + hi) // 2
            jeśli x < key(a[mid]):
                hi = mid
            inaczej:
                lo = mid + 1
    zwróć lo


definiuj insort_left(a, x, lo=0, hi=Nic, *, key=Nic):
    """Insert item x in list a, and keep it sorted assuming a is sorted.

    If x is already in a, insert it to the left of the leftmost x.

    Optional args lo (default 0) and hi (default len(a)) bound the
    slice of a to be searched.

    A custom key function can be supplied to customize the sort order.
    """

    jeśli key jest Nic:
        lo = bisect_left(a, x, lo, hi)
    inaczej:
        lo = bisect_left(a, key(x), lo, hi, key=key)
    a.insert(lo, x)

definiuj bisect_left(a, x, lo=0, hi=Nic, *, key=Nic):
    """Return the index where to insert item x in list a, assuming a is sorted.

    The return value i is such that all e in a[:i] have e < x, and all e in
    a[i:] have e >= x.  So if x already appears in the list, a.insert(i, x) will
    insert just before the leftmost x already there.

    Optional args lo (default 0) and hi (default len(a)) bound the
    slice of a to be searched.

    A custom key function can be supplied to customize the sort order.
    """

    jeśli lo < 0:
        podnieś BłądWartości('lo musi być nieujemne')
    jeśli hi jest Nic:
        hi = długość(a)
    # Note, the comparison uses "<" to match the
    # __lt__() logic in list.sort() and in heapq.
    jeśli key jest Nic:
        dopóki lo < hi:
            mid = (lo + hi) // 2
            jeśli a[mid] < x:
                lo = mid + 1
            inaczej:
                hi = mid
    inaczej:
        dopóki lo < hi:
            mid = (lo + hi) // 2
            jeśli key(a[mid]) < x:
                lo = mid + 1
            inaczej:
                hi = mid
    zwróć lo


# Overwrite above definitions with a fast C implementation
spróbuj:
    od _bisect importuj *
wyjąwszy BłądImportu:
    pomiń

# Create aliases
bisect = bisect_right
insort = insort_right
