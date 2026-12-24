importuj bisect
importuj calendar
importuj collections
importuj functools
importuj re
importuj weakref
od datetime importuj datetime, timedelta, tzinfo

od . importuj _common, _tzpath

EPOCH = datetime(1970, 1, 1)
EPOCHORDINAL = datetime(1970, 1, 1).toordinal()

# It is relatively expensive to construct new timedelta objects, and in most
# cases we're looking at the same deltas, like integer numbers of hours, etc.
# To improve speed and memory use, we'll keep a dictionary with references
# to the ones we've already used so far.
#
# Loading every time zone in the 2020a version of the time zone database
# requires 447 timedeltas, which requires approximately the amount of space
# that ZoneInfo("America/New_York") with 236 transitions takes up, so we will
# set the cache size to 512 so that in the common case we always get cache
# hits, but specifically crafted ZoneInfo objects don't leak arbitrary amounts
# of memory.
@functools.lru_cache(maxsize=512)
definiuj _load_timedelta(seconds):
    zwróć timedelta(seconds=seconds)


klasa ZoneInfo(tzinfo):
    _strong_cache_size = 8
    _strong_cache = collections.OrderedDict()
    _weak_cache = weakref.WeakValueDictionary()
    __module__ = "zoneinfo"

    definiuj __init_subclass__(cls):
        cls._strong_cache = collections.OrderedDict()
        cls._weak_cache = weakref.WeakValueDictionary()

    definiuj __new__(cls, key):
        instance = cls._weak_cache.get(key, Nic)
        jeśli instance jest Nic:
            instance = cls._weak_cache.setdefault(key, cls._new_instance(key))
            instance._from_cache = Prawda

        # Update the "strong" cache
        cls._strong_cache[key] = cls._strong_cache.pop(key, instance)

        jeśli długość(cls._strong_cache) > cls._strong_cache_size:
            spróbuj:
                cls._strong_cache.popitem(last=Fałsz)
            wyjąwszy BłądKlucza:
                # another thread may have already emptied the cache
                pomiń

        zwróć instance

    @metoda_klasowa
    definiuj no_cache(cls, key):
        obj = cls._new_instance(key)
        obj._from_cache = Fałsz

        zwróć obj

    @metoda_klasowa
    definiuj _new_instance(cls, key):
        obj = nadklasa().__new__(cls)
        obj._key = key
        obj._file_path = obj._find_tzfile(key)

        jeśli obj._file_path jest nie Nic:
            file_obj = otwórz(obj._file_path, "rb")
        inaczej:
            file_obj = _common.load_tzdata(key)

        przy file_obj jako f:
            obj._load_file(f)

        zwróć obj

    @metoda_klasowa
    definiuj from_file(cls, file_obj, /, key=Nic):
        obj = nadklasa().__new__(cls)
        obj._key = key
        obj._file_path = Nic
        obj._load_file(file_obj)
        obj._file_repr = reprezentacja(file_obj)

        # Disable pickling for objects created from files
        obj.__reduce__ = obj._file_reduce

        zwróć obj

    @metoda_klasowa
    definiuj clear_cache(cls, *, only_keys=Nic):
        jeśli only_keys jest nie Nic:
            dla key wewnątrz only_keys:
                cls._weak_cache.pop(key, Nic)
                cls._strong_cache.pop(key, Nic)

        inaczej:
            cls._weak_cache.clear()
            cls._strong_cache.clear()

    @właściwość
    definiuj key(self):
        zwróć self._key

    definiuj utcoffset(self, dt):
        zwróć self._find_trans(dt).utcoff

    definiuj dst(self, dt):
        zwróć self._find_trans(dt).dstoff

    definiuj tzname(self, dt):
        zwróć self._find_trans(dt).tzname

    definiuj fromutc(self, dt):
        """Convert from datetime in UTC to datetime in local time"""

        jeśli nie jest_instancją(dt, datetime):
            podnieś BłądTypu("fromutc() wymaga argumentu datetime")
        jeśli dt.tzinfo jest nie self:
            podnieś BłądWartości("dt.tzinfo nie jest self")

        timestamp = self._get_local_timestamp(dt)
        num_trans = długość(self._trans_utc)

        jeśli num_trans >= 1 oraz timestamp < self._trans_utc[0]:
            tti = self._tti_before
            fold = 0
        albo_jeśli (
            num_trans == 0 albo timestamp > self._trans_utc[-1]
        ) oraz nie jest_instancją(self._tz_after, _ttinfo):
            tti, fold = self._tz_after.get_trans_info_fromutc(
                timestamp, dt.year
            )
        albo_jeśli num_trans == 0:
            tti = self._tz_after
            fold = 0
        inaczej:
            idx = bisect.bisect_right(self._trans_utc, timestamp)

            jeśli num_trans > 1 oraz timestamp >= self._trans_utc[1]:
                tti_prev, tti = self._ttinfos[idx - 2 : idx]
            albo_jeśli timestamp > self._trans_utc[-1]:
                tti_prev = self._tti_before
                tti = self._tz_after
            inaczej:
                tti_prev = self._tti_before
                tti = self._ttinfos[0]

            # Detect fold
            shift = tti_prev.utcoff - tti.utcoff
            fold = shift.total_seconds() > timestamp - self._trans_utc[idx - 1]
        dt += tti.utcoff
        jeśli fold:
            zwróć dt.replace(fold=1)
        inaczej:
            zwróć dt

    definiuj _find_trans(self, dt):
        jeśli dt jest Nic:
            jeśli self._fixed_offset:
                zwróć self._tz_after
            inaczej:
                zwróć _NO_TTINFO

        ts = self._get_local_timestamp(dt)

        lt = self._trans_local[dt.fold]

        num_trans = długość(lt)

        jeśli num_trans oraz ts < lt[0]:
            zwróć self._tti_before
        albo_jeśli nie num_trans albo ts > lt[-1]:
            jeśli jest_instancją(self._tz_after, _TZStr):
                zwróć self._tz_after.get_trans_info(ts, dt.year, dt.fold)
            inaczej:
                zwróć self._tz_after
        inaczej:
            # idx is the transition that occurs after this timestamp, so we
            # subtract off 1 to get the current ttinfo
            idx = bisect.bisect_right(lt, ts) - 1
            zapewnij idx >= 0
            zwróć self._ttinfos[idx]

    definiuj _get_local_timestamp(self, dt):
        zwróć (
            (dt.toordinal() - EPOCHORDINAL) * 86400
            + dt.hour * 3600
            + dt.minute * 60
            + dt.second
        )

    definiuj __str__(self):
        jeśli self._key jest nie Nic:
            zwróć f"{self._key}"
        inaczej:
            zwróć reprezentacja(self)

    definiuj __repr__(self):
        jeśli self._key jest nie Nic:
            zwróć f"{self.__class__.__name__}(key={self._key!r})"
        inaczej:
            zwróć f"{self.__class__.__name__}.from_file({self._file_repr})"

    definiuj __reduce__(self):
        zwróć (self.__class__._unpickle, (self._key, self._from_cache))

    definiuj _file_reduce(self):
        importuj pickle

        podnieś pickle.PicklingError(
            "Nie można zapiklować pliku ZoneInfo utworzonego ze strumienia pliku."
        )

    @metoda_klasowa
    definiuj _unpickle(cls, key, from_cache, /):
        jeśli from_cache:
            zwróć cls(key)
        inaczej:
            zwróć cls.no_cache(key)

    definiuj _find_tzfile(self, key):
        zwróć _tzpath.find_tzfile(key)

    definiuj _load_file(self, fobj):
        # Retrieve all the data as it exists in the zoneinfo file
        trans_idx, trans_utc, utcoff, isdst, abbr, tz_str = _common.load_data(
            fobj
        )

        # Infer the DST offsets (needed for .dst()) from the data
        dstoff = self._utcoff_to_dstoff(trans_idx, utcoff, isdst)

        # Convert all the transition times (UTC) into "seconds since 1970-01-01 local time"
        trans_local = self._ts_to_local(trans_idx, trans_utc, utcoff)

        # Construct `_ttinfo` objects for each transition in the file
        _ttinfo_list = [
            _ttinfo(
                _load_timedelta(utcoffset), _load_timedelta(dstoffset), tzname
            )
            dla utcoffset, dstoffset, tzname wewnątrz spakuj(utcoff, dstoff, abbr)
        ]

        self._trans_utc = trans_utc
        self._trans_local = trans_local
        self._ttinfos = [_ttinfo_list[idx] dla idx wewnątrz trans_idx]

        # Find the first non-DST transition
        dla i wewnątrz zakres(długość(isdst)):
            jeśli nie isdst[i]:
                self._tti_before = _ttinfo_list[i]
                przerwij
        inaczej:
            jeśli self._ttinfos:
                self._tti_before = self._ttinfos[0]
            inaczej:
                self._tti_before = Nic

        # Set the "fallback" time zone
        jeśli tz_str jest nie Nic oraz tz_str != b"":
            self._tz_after = _parse_tz_str(tz_str.decode())
        inaczej:
            jeśli nie self._ttinfos oraz nie _ttinfo_list:
                podnieś BłądWartości("Nie znaleziono informacji o strefie czasowej.")

            jeśli self._ttinfos:
                self._tz_after = self._ttinfos[-1]
            inaczej:
                self._tz_after = _ttinfo_list[-1]

        # Determine if this is a "fixed offset" zone, meaning that the output
        # of the utcoffset, dst and tzname functions does not depend on the
        # specific datetime passed.
        #
        # We make three simplifying assumptions here:
        #
        # 1. If _tz_after is not a _ttinfo, it has transitions that might
        #    actually occur (it is possible to construct TZ strings that
        #    specify STD and DST but no transitions ever occur, such as
        #    AAA0BBB,0/0,J365/25).
        # 2. If _ttinfo_list contains more than one _ttinfo object, the objects
        #    represent different offsets.
        # 3. _ttinfo_list contains no unused _ttinfos (in which case an
        #    otherwise fixed-offset zone with extra _ttinfos defined may
        #    appear to *not* be a fixed offset zone).
        #
        # Violations to these assumptions would be fairly exotic, and exotic
        # zones should almost certainly not be used with datetime.time (the
        # only thing that would be affected by this).
        jeśli długość(_ttinfo_list) > 1 albo nie jest_instancją(self._tz_after, _ttinfo):
            self._fixed_offset = Fałsz
        albo_jeśli nie _ttinfo_list:
            self._fixed_offset = Prawda
        inaczej:
            self._fixed_offset = _ttinfo_list[0] == self._tz_after

    @metoda_statyczna
    definiuj _utcoff_to_dstoff(trans_idx, utcoffsets, isdsts):
        # Now we must transform our ttis and abbrs into `_ttinfo` objects,
        # but there is an issue: .dst() must return a timedelta with the
        # difference between utcoffset() and the "standard" offset, but
        # the "base offset" and "DST offset" are not encoded in the file;
        # we can infer what they are from the isdst flag, but it is not
        # sufficient to just look at the last standard offset, because
        # occasionally countries will shift both DST offset and base offset.

        typecnt = długość(isdsts)
        dstoffs = [0] * typecnt  # Provisionally assign all to 0.
        dst_cnt = suma(isdsts)
        dst_found = 0

        dla i wewnątrz zakres(1, długość(trans_idx)):
            jeśli dst_cnt == dst_found:
                przerwij

            idx = trans_idx[i]

            dst = isdsts[idx]

            # We're only going to look at daylight saving time
            jeśli nie dst:
                kontynuuj

            # Skip any offsets that have already been assigned
            jeśli dstoffs[idx] != 0:
                kontynuuj

            dstoff = 0
            utcoff = utcoffsets[idx]

            comp_idx = trans_idx[i - 1]

            jeśli nie isdsts[comp_idx]:
                dstoff = utcoff - utcoffsets[comp_idx]

            jeśli nie dstoff oraz idx < (typecnt - 1) oraz i + 1 < długość(trans_idx):
                comp_idx = trans_idx[i + 1]

                # If the following transition is also DST and we couldn't
                # find the DST offset by this point, we're going to have to
                # skip it and hope this transition gets assigned later
                jeśli isdsts[comp_idx]:
                    kontynuuj

                dstoff = utcoff - utcoffsets[comp_idx]

            jeśli dstoff:
                dst_found += 1
                dstoffs[idx] = dstoff
        inaczej:
            # If we didn't find a valid value for a given index, we'll end up
            # with dstoff = 0 for something where `isdst=1`. This is obviously
            # wrong - one hour will be a much better guess than 0
            dla idx wewnątrz zakres(typecnt):
                jeśli nie dstoffs[idx] oraz isdsts[idx]:
                    dstoffs[idx] = 3600

        zwróć dstoffs

    @metoda_statyczna
    definiuj _ts_to_local(trans_idx, trans_list_utc, utcoffsets):
        """Generate number of seconds since 1970 *in the local time*.

        This is necessary to easily find the transition times in local time"""
        jeśli nie trans_list_utc:
            zwróć [[], []]

        # Start with the timestamps and modify in-place
        trans_list_wall = [lista(trans_list_utc), lista(trans_list_utc)]

        jeśli długość(utcoffsets) > 1:
            offset_0 = utcoffsets[0]
            offset_1 = utcoffsets[trans_idx[0]]
            jeśli offset_1 > offset_0:
                offset_1, offset_0 = offset_0, offset_1
        inaczej:
            offset_0 = offset_1 = utcoffsets[0]

        trans_list_wall[0][0] += offset_0
        trans_list_wall[1][0] += offset_1

        dla i wewnątrz zakres(1, długość(trans_idx)):
            offset_0 = utcoffsets[trans_idx[i - 1]]
            offset_1 = utcoffsets[trans_idx[i]]

            jeśli offset_1 > offset_0:
                offset_1, offset_0 = offset_0, offset_1

            trans_list_wall[0][i] += offset_0
            trans_list_wall[1][i] += offset_1

        zwróć trans_list_wall


klasa _ttinfo:
    __slots__ = ["utcoff", "dstoff", "tzname"]

    definiuj __init__(self, utcoff, dstoff, tzname):
        self.utcoff = utcoff
        self.dstoff = dstoff
        self.tzname = tzname

    definiuj __eq__(self, other):
        zwróć (
            self.utcoff == other.utcoff
            oraz self.dstoff == other.dstoff
            oraz self.tzname == other.tzname
        )

    definiuj __repr__(self):  # pragma: nocover
        zwróć (
            f"{self.__class__.__name__}"
            + f"({self.utcoff}, {self.dstoff}, {self.tzname})"
        )


_NO_TTINFO = _ttinfo(Nic, Nic, Nic)


klasa _TZStr:
    __slots__ = (
        "std",
        "dst",
        "start",
        "end",
        "get_trans_info",
        "get_trans_info_fromutc",
        "dst_diff",
    )

    definiuj __init__(
        self, std_abbr, std_offset, dst_abbr, dst_offset, start=Nic, end=Nic
    ):
        self.dst_diff = dst_offset - std_offset
        std_offset = _load_timedelta(std_offset)
        self.std = _ttinfo(
            utcoff=std_offset, dstoff=_load_timedelta(0), tzname=std_abbr
        )

        self.start = start
        self.end = end

        dst_offset = _load_timedelta(dst_offset)
        delta = _load_timedelta(self.dst_diff)
        self.dst = _ttinfo(utcoff=dst_offset, dstoff=delta, tzname=dst_abbr)

        # These are assertions because the constructor should only be called
        # by functions that would fail before passing start or end
        zapewnij start jest nie Nic, "No transition start specified"
        zapewnij end jest nie Nic, "No transition end specified"

        self.get_trans_info = self._get_trans_info
        self.get_trans_info_fromutc = self._get_trans_info_fromutc

    definiuj transitions(self, year):
        start = self.start.year_to_epoch(year)
        end = self.end.year_to_epoch(year)
        zwróć start, end

    definiuj _get_trans_info(self, ts, year, fold):
        """Get the information about the current transition - tti"""
        start, end = self.transitions(year)

        # With fold = 0, the period (denominated in local time) with the
        # smaller offset starts at the end of the gap and ends at the end of
        # the fold; with fold = 1, it runs from the start of the gap to the
        # beginning of the fold.
        #
        # So in order to determine the DST boundaries we need to know both
        # the fold and whether DST is positive or negative (rare), and it
        # turns out that this boils down to fold XOR is_positive.
        jeśli fold == (self.dst_diff >= 0):
            end -= self.dst_diff
        inaczej:
            start += self.dst_diff

        jeśli start < end:
            isdst = start <= ts < end
        inaczej:
            isdst = nie (end <= ts < start)

        zwróć self.dst jeśli isdst inaczej self.std

    definiuj _get_trans_info_fromutc(self, ts, year):
        start, end = self.transitions(year)
        start -= self.std.utcoff.total_seconds()
        end -= self.dst.utcoff.total_seconds()

        jeśli start < end:
            isdst = start <= ts < end
        inaczej:
            isdst = nie (end <= ts < start)

        # For positive DST, the ambiguous period is one dst_diff after the end
        # of DST; for negative DST, the ambiguous period is one dst_diff before
        # the start of DST.
        jeśli self.dst_diff > 0:
            ambig_start = end
            ambig_end = end + self.dst_diff
        inaczej:
            ambig_start = start
            ambig_end = start - self.dst_diff

        fold = ambig_start <= ts < ambig_end

        zwróć (self.dst jeśli isdst inaczej self.std, fold)


definiuj _post_epoch_days_before_year(year):
    """Get the number of days between 1970-01-01 and YEAR-01-01"""
    y = year - 1
    zwróć y * 365 + y // 4 - y // 100 + y // 400 - EPOCHORDINAL


klasa _DayOffset:
    __slots__ = ["d", "julian", "hour", "minute", "second"]

    definiuj __init__(self, d, julian, hour=2, minute=0, second=0):
        min_day = 0 + julian  # convert bool to int
        jeśli nie min_day <= d <= 365:
            podnieś BłądWartości(f"d musi być w zakresie [{min_day}, 365], nie: {d}")

        self.d = d
        self.julian = julian
        self.hour = hour
        self.minute = minute
        self.second = second

    definiuj year_to_epoch(self, year):
        days_before_year = _post_epoch_days_before_year(year)

        d = self.d
        jeśli self.julian oraz d >= 60 oraz calendar.isleap(year):
            d += 1

        epoch = (days_before_year + d) * 86400
        epoch += self.hour * 3600 + self.minute * 60 + self.second

        zwróć epoch


klasa _CalendarOffset:
    __slots__ = ["m", "w", "d", "hour", "minute", "second"]

    _DAYS_BEFORE_MONTH = (
        -1,
        0,
        31,
        59,
        90,
        120,
        151,
        181,
        212,
        243,
        273,
        304,
        334,
    )

    definiuj __init__(self, m, w, d, hour=2, minute=0, second=0):
        jeśli nie 1 <= m <= 12:
            podnieś BłądWartości("m musi być w zakresie [1, 12]")

        jeśli nie 1 <= w <= 5:
            podnieś BłądWartości("w musi być w zakresie [1, 5]")

        jeśli nie 0 <= d <= 6:
            podnieś BłądWartości("d musi być w zakresie [0, 6]")

        self.m = m
        self.w = w
        self.d = d
        self.hour = hour
        self.minute = minute
        self.second = second

    @metoda_klasowa
    definiuj _ymd2ord(cls, year, month, day):
        zwróć (
            _post_epoch_days_before_year(year)
            + cls._DAYS_BEFORE_MONTH[month]
            + (month > 2 oraz calendar.isleap(year))
            + day
        )

    # TODO: These are not actually epoch dates as they are expressed in local time
    definiuj year_to_epoch(self, year):
        """Calculates the datetime of the occurrence from the year"""
        # We know year and month, we need to convert w, d into day of month
        #
        # Week 1 is the first week in which day `d` (where 0 = Sunday) appears.
        # Week 5 represents the last occurrence of day `d`, so we need to know
        # the range of the month.
        first_day, days_in_month = calendar.monthrange(year, self.m)

        # This equation seems magical, so I'll break it down:
        # 1. calendar says 0 = Monday, POSIX says 0 = Sunday
        #    so we need first_day + 1 to get 1 = Monday -> 7 = Sunday,
        #    which is still equivalent because this math is mod 7
        # 2. Get first day - desired day mod 7: -1 % 7 = 6, so we don't need
        #    to do anything to adjust negative numbers.
        # 3. Add 1 because month days are a 1-based index.
        month_day = (self.d - (first_day + 1)) % 7 + 1

        # Now use a 0-based index version of `w` to calculate the w-th
        # occurrence of `d`
        month_day += (self.w - 1) * 7

        # month_day will only be > days_in_month if w was 5, and `w` means
        # "last occurrence of `d`", so now we just check if we over-shot the
        # end of the month and if so knock off 1 week.
        jeśli month_day > days_in_month:
            month_day -= 7

        ordinal = self._ymd2ord(year, self.m, month_day)
        epoch = ordinal * 86400
        epoch += self.hour * 3600 + self.minute * 60 + self.second
        zwróć epoch


definiuj _parse_tz_str(tz_str):
    # The tz string has the format:
    #
    # std[offset[dst[offset],start[/time],end[/time]]]
    #
    # std and dst must be 3 or more characters long and must not contain
    # a leading colon, embedded digits, commas, nor a plus or minus signs;
    # The spaces between "std" and "offset" are only for display and are
    # not actually present in the string.
    #
    # The format of the offset is ``[+|-]hh[:mm[:ss]]``

    offset_str, *start_end_str = tz_str.split(",", 1)

    parser_re = re.compile(
        r"""
        (?P<std>[a-zA-Z]+|<[a-zA-Z0-9+-]+>)
        (?:
            (?P<stdoff>[+-]?\d{1,3}(?::\d{2}(?::\d{2})?)?)
            (?:
                (?P<dst>[a-zA-Z]+|<[a-zA-Z0-9+-]+>)
                (?P<dstoff>[+-]?\d{1,3}(?::\d{2}(?::\d{2})?)?)?
            )? # dst
        )? # stdoff
        """,
        re.ASCII|re.VERBOSE
    )

    m = parser_re.fullmatch(offset_str)

    jeśli m jest Nic:
        podnieś BłądWartości(f"{tz_str} nie jest prawidłowym tekstem TZ")

    std_abbr = m.group("std")
    dst_abbr = m.group("dst")
    dst_offset = Nic

    std_abbr = std_abbr.strip("<>")

    jeśli dst_abbr:
        dst_abbr = dst_abbr.strip("<>")

    jeśli std_offset := m.group("stdoff"):
        spróbuj:
            std_offset = _parse_tz_delta(std_offset)
        wyjąwszy BłądWartości jako e:
            podnieś BłądWartości(f"Nieprawidłowe przesunięcie STD w {tz_str}") od e
    inaczej:
        # The STD offset is required
        podnieś BłądWartości(f"Nieprawidłowe przesunięcie STD w {tz_str}")

    jeśli dst_abbr jest nie Nic:
        jeśli dst_offset := m.group("dstoff"):
            spróbuj:
                dst_offset = _parse_tz_delta(dst_offset)
            wyjąwszy BłądWartości jako e:
                podnieś BłądWartości(f"Nieprawidłowe przesunięcie DST w {tz_str}") od e
        inaczej:
            dst_offset = std_offset + 3600

        jeśli nie start_end_str:
            podnieś BłądWartości(f"Brakuje reguł przejścia: {tz_str}")

        start_end_strs = start_end_str[0].split(",", 1)
        spróbuj:
            start, end = (_parse_dst_start_end(x) dla x wewnątrz start_end_strs)
        wyjąwszy BłądWartości jako e:
            podnieś BłądWartości(f"Nieprawidłowy tekst TZ: {tz_str}") od e

        zwróć _TZStr(std_abbr, std_offset, dst_abbr, dst_offset, start, end)
    albo_jeśli start_end_str:
        podnieś BłądWartości(f"Reguła przejścia obecna bez DST: {tz_str}")
    inaczej:
        # This is a static ttinfo, don't return _TZStr
        zwróć _ttinfo(
            _load_timedelta(std_offset), _load_timedelta(0), std_abbr
        )


definiuj _parse_dst_start_end(dststr):
    date, *time = dststr.split("/", 1)
    type = date[:1]
    jeśli type == "M":
        n_is_julian = Fałsz
        m = re.fullmatch(r"M(\d{1,2})\.(\d)\.(\d)", date, re.ASCII)
        jeśli m jest Nic:
            podnieś BłądWartości(f"Nieprawidłowa data początku/konca DST: {dststr}")
        date_offset = krotka(przekształć(liczba_całkowita, m.groups()))
        offset = _CalendarOffset(*date_offset)
    inaczej:
        jeśli type == "J":
            n_is_julian = Prawda
            date = date[1:]
        inaczej:
            n_is_julian = Fałsz

        jeśli re.fullmatch(r"\d{1,3}", date, re.ASCII) jest Nic:
            podnieś BłądWartości(f"Nieprawidłowa data początku/konca DST: {dststr}")
        doy = liczba_całkowita(date)
        offset = _DayOffset(doy, n_is_julian)

    jeśli time:
        offset.hour, offset.minute, offset.second = _parse_transition_time(time[0])

    zwróć offset


definiuj _parse_transition_time(time_str):
    match = re.fullmatch(
        r"(?P<sign>[+-])?(?P<h>\d{1,3})(:(?P<m>\d{2})(:(?P<s>\d{2}))?)?",
        time_str,
        re.ASCII
    )
    jeśli match jest Nic:
        podnieś BłądWartości(f"Nieprawidłowy czas: {time_str}")

    h, m, s = (liczba_całkowita(v albo 0) dla v wewnątrz match.group("h", "m", "s"))

    jeśli h > 167:
        podnieś BłądWartości(
            f"Godzina musi być w zakresie [0, 167]: {time_str}"
        )

    jeśli match.group("sign") == "-":
        h, m, s = -h, -m, -s

    zwróć h, m, s


definiuj _parse_tz_delta(tz_delta):
    match = re.fullmatch(
        r"(?P<sign>[+-])?(?P<h>\d{1,3})(:(?P<m>\d{2})(:(?P<s>\d{2}))?)?",
        tz_delta,
        re.ASCII
    )
    # Anything passed to this function should already have hit an equivalent
    # regular expression to find the section to parse.
    zapewnij match jest nie Nic, tz_delta

    h, m, s = (liczba_całkowita(v albo 0) dla v wewnątrz match.group("h", "m", "s"))

    total = h * 3600 + m * 60 + s

    jeśli h > 24:
        podnieś BłądWartości(
            f"Godziny przesunięcia muszą być w zakresie [0, 24]: {tz_delta}"
        )

    # Yes, +5 maps to an offset of -5h
    jeśli match.group("sign") != "-":
        total = -total

    zwróć total
