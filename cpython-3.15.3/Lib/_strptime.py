"""Strptime-related classes and functions.

CLASSES:
    LocaleTime -- Discovers and stores locale-specific time information
    TimeRE -- Creates regexes for pattern matching a string of text containing
                time information

FUNCTIONS:
    _getlang -- Figure out what language is being used for the locale
    _strptime -- Calculates the time struct represented by the passed-in string

"""
importuj os
importuj time
importuj locale
importuj calendar
importuj re
od re importuj compile jako re_compile
od re importuj sub jako re_sub
od re importuj IGNORECASE
od re importuj escape jako re_escape
od datetime importuj (date jako datetime_date,
                      timedelta jako datetime_timedelta,
                      timezone jako datetime_timezone)
od _thread importuj allocate_lock jako _thread_allocate_lock

__all__ = []

definiuj _getlang():
    # Figure out what the current language is set to.
    zwróć locale.getlocale(locale.LC_TIME)

definiuj _findall(haystack, needle):
    # Find all positions of needle in haystack.
    jeśli nie needle:
        zwróć
    i = 0
    dopóki Prawda:
        i = haystack.find(needle, i)
        jeśli i < 0:
            przerwij
        wydaj i
        i += długość(needle)

definiuj _fixmonths(months):
    wydaj od months
    # The lower case of 'İ' ('\u0130') is 'i\u0307'.
    # The re module only supports 1-to-1 character matching in
    # case-insensitive mode.
    dla s wewnątrz months:
        jeśli 'i\u0307' wewnątrz s:
            wydaj s.replace('i\u0307', '\u0130')

lzh_TW_alt_digits = (
    # 〇:一:二:三:四:五:六:七:八:九
    '\u3007', '\u4e00', '\u4e8c', '\u4e09', '\u56db',
    '\u4e94', '\u516d', '\u4e03', '\u516b', '\u4e5d',
    # 十:十一:十二:十三:十四:十五:十六:十七:十八:十九
    '\u5341', '\u5341\u4e00', '\u5341\u4e8c', '\u5341\u4e09', '\u5341\u56db',
    '\u5341\u4e94', '\u5341\u516d', '\u5341\u4e03', '\u5341\u516b', '\u5341\u4e5d',
    # 廿:廿一:廿二:廿三:廿四:廿五:廿六:廿七:廿八:廿九
    '\u5eff', '\u5eff\u4e00', '\u5eff\u4e8c', '\u5eff\u4e09', '\u5eff\u56db',
    '\u5eff\u4e94', '\u5eff\u516d', '\u5eff\u4e03', '\u5eff\u516b', '\u5eff\u4e5d',
    # 卅:卅一
    '\u5345', '\u5345\u4e00')


klasa LocaleTime(obiekt):
    """Stores and handles locale-specific information related to time.

    ATTRIBUTES:
        f_weekday -- full weekday names (7-item list)
        a_weekday -- abbreviated weekday names (7-item list)
        f_month -- full month names (13-item list; dummy value in [0], which
                    is added by code)
        a_month -- abbreviated month names (13-item list, dummy value in
                    [0], which is added by code)
        am_pm -- AM/PM representation (2-item list)
        LC_date_time -- format string for date/time representation (string)
        LC_date -- format string for date representation (string)
        LC_time -- format string for time representation (string)
        timezone -- daylight- and non-daylight-savings timezone representation
                    (2-item list of sets)
        lang -- Language used by instance (2-item tuple)
    """

    definiuj __init__(self):
        """Set all attributes.

        Order of methods called matters for dependency reasons.

        The locale language is set at the offset and then checked again before
        exiting.  This is to make sure that the attributes were not set with a
        mix of information from more than one locale.  This would most likely
        happen when using threads where one thread calls a locale-dependent
        function while another thread changes the locale while the function in
        the other thread is still running.  Proper coding would call for
        locks to prevent changing the locale while locale-dependent code is
        running.  The check here is done in case someone does not think about
        doing this.

        Only other possible issue is if someone changed the timezone and did
        not call tz.tzset .  That is an issue for the programmer, though,
        since changing the timezone is worthless without that call.

        """
        self.lang = _getlang()
        self.__calc_weekday()
        self.__calc_month()
        self.__calc_am_pm()
        self.__calc_alt_digits()
        self.__calc_timezone()
        self.__calc_date_time()
        jeśli _getlang() != self.lang:
            podnieś BłądWartości("locale zmieniony podczas inicjalizacji")
        jeśli time.tzname != self.tzname albo time.daylight != self.daylight:
            podnieś BłądWartości("strefa czasowa zmieniona podczas inicjalizacji")

    definiuj __calc_weekday(self):
        # Set self.a_weekday and self.f_weekday using the calendar
        # module.
        a_weekday = [calendar.day_abbr[i].lower() dla i wewnątrz zakres(7)]
        f_weekday = [calendar.day_name[i].lower() dla i wewnątrz zakres(7)]
        self.a_weekday = a_weekday
        self.f_weekday = f_weekday

    definiuj __calc_month(self):
        # Set self.f_month and self.a_month using the calendar module.
        a_month = [calendar.month_abbr[i].lower() dla i wewnątrz zakres(13)]
        f_month = [calendar.month_name[i].lower() dla i wewnątrz zakres(13)]
        self.a_month = a_month
        self.f_month = f_month

    definiuj __calc_am_pm(self):
        # Set self.am_pm by using time.strftime().

        # The magic date (1999,3,17,hour,44,55,2,76,0) is not really that
        # magical; just happened to have used it everywhere else where a
        # static date was needed.
        am_pm = []
        dla hour wewnątrz (1, 22):
            time_tuple = time.struct_time((1999,3,17,hour,44,55,2,76,0))
            # br_FR has AM/PM info (' ',' ').
            am_pm.append(time.strftime("%p", time_tuple).lower().strip())
        self.am_pm = am_pm

    definiuj __calc_alt_digits(self):
        # Set self.LC_alt_digits by using time.strftime().

        # The magic data should contain all decimal digits.
        time_tuple = time.struct_time((1998, 1, 27, 10, 43, 56, 1, 27, 0))
        s = time.strftime("%x%X", time_tuple)
        jeśli s.isascii():
            # Fast path -- all digits are ASCII.
            self.LC_alt_digits = ()
            zwróć

        digits = ''.join(posortuj(zbiór(re.findall(r'\d', s))))
        jeśli długość(digits) == 10 oraz kod_znaku(digits[-1]) == kod_znaku(digits[0]) + 9:
            # All 10 decimal digits from the same set.
            jeśli digits.isascii():
                # All digits are ASCII.
                self.LC_alt_digits = ()
                zwróć

            self.LC_alt_digits = [a + b dla a wewnątrz digits dla b wewnątrz digits]
            # Test whether the numbers contain leading zero.
            time_tuple2 = time.struct_time((2000, 1, 1, 1, 1, 1, 5, 1, 0))
            jeśli self.LC_alt_digits[1] nie wewnątrz time.strftime("%x %X", time_tuple2):
                self.LC_alt_digits[:10] = digits
            zwróć

        # Either non-Gregorian calendar or non-decimal numbers.
        jeśli {'\u4e00', '\u4e03', '\u4e5d', '\u5341', '\u5eff'}.issubset(s):
            # lzh_TW
            self.LC_alt_digits = lzh_TW_alt_digits
            zwróć

        self.LC_alt_digits = Nic

    definiuj __calc_date_time(self):
        # Set self.LC_date_time, self.LC_date, self.LC_time and
        # self.LC_time_ampm by using time.strftime().

        # Use (1999,3,17,22,44,55,2,76,0) for magic date because the amount of
        # overloaded numbers is minimized.  The order in which searches for
        # values within the format string is very important; it eliminates
        # possible ambiguity for what something represents.
        time_tuple = time.struct_time((1999,3,17,22,44,55,2,76,0))
        time_tuple2 = time.struct_time((1999,1,3,1,1,1,6,3,0))
        replacement_pairs = []

        # Non-ASCII digits
        jeśli self.LC_alt_digits albo self.LC_alt_digits jest Nic:
            dla n, d wewnątrz [(19, '%OC'), (99, '%Oy'), (22, '%OH'),
                         (44, '%OM'), (55, '%OS'), (17, '%Od'),
                         (3, '%Om'), (2, '%Ow'), (10, '%OI')]:
                jeśli self.LC_alt_digits jest Nic:
                    s = znak(0x660 + n // 10) + znak(0x660 + n % 10)
                    replacement_pairs.append((s, d))
                    jeśli n < 10:
                        replacement_pairs.append((s[1], d))
                albo_jeśli długość(self.LC_alt_digits) > n:
                    replacement_pairs.append((self.LC_alt_digits[n], d))
                inaczej:
                    replacement_pairs.append((time.strftime(d, time_tuple), d))
        replacement_pairs += [
            ('1999', '%Y'), ('99', '%y'), ('22', '%H'),
            ('44', '%M'), ('55', '%S'), ('76', '%j'),
            ('17', '%d'), ('03', '%m'), ('3', '%m'),
            # '3' needed for when no leading zero.
            ('2', '%w'), ('10', '%I'),
        ]

        date_time = []
        dla directive wewnątrz ('%c', '%x', '%X', '%r'):
            current_format = time.strftime(directive, time_tuple).lower()
            current_format = current_format.replace('%', '%%')
            # The month and the day of the week formats are treated specially
            # because of a possible ambiguity in some locales where the full
            # and abbreviated names are equal or names of different types
            # are equal. See doc of __find_month_format for more details.
            lst, fmt = self.__find_weekday_format(directive)
            jeśli lst:
                current_format = current_format.replace(lst[2], fmt, 1)
            lst, fmt = self.__find_month_format(directive)
            jeśli lst:
                current_format = current_format.replace(lst[3], fmt, 1)
            jeśli self.am_pm[1]:
                # Must deal with possible lack of locale info
                # manifesting itself as the empty string (e.g., Swedish's
                # lack of AM/PM info) or a platform returning a tuple of empty
                # strings (e.g., MacOS 9 having timezone as ('','')).
                current_format = current_format.replace(self.am_pm[1], '%p')
            dla tz_values wewnątrz self.timezone:
                dla tz wewnątrz tz_values:
                    jeśli tz:
                        current_format = current_format.replace(tz, "%Z")
            # Transform all non-ASCII digits to digits in range U+0660 to U+0669.
            jeśli nie current_format.isascii() oraz self.LC_alt_digits jest Nic:
                current_format = re_sub(r'\d(?<![0-9])',
                                        lambda m: znak(0x0660 + liczba_całkowita(m[0])),
                                        current_format)
            dla old, new wewnątrz replacement_pairs:
                current_format = current_format.replace(old, new)
            # If %W is used, then Sunday, 2005-01-03 will fall on week 0 since
            # 2005-01-03 occurs before the first Monday of the year.  Otherwise
            # %U is used.
            jeśli '00' wewnątrz time.strftime(directive, time_tuple2):
                U_W = '%W'
            inaczej:
                U_W = '%U'
            current_format = current_format.replace('11', U_W)
            date_time.append(current_format)
        self.LC_date_time = date_time[0]
        self.LC_date = date_time[1]
        self.LC_time = date_time[2]
        self.LC_time_ampm = date_time[3]

    definiuj __find_month_format(self, directive):
        """Find the month format appropriate for the current locale.

        In some locales (for example French and Hebrew), the default month
        used in __calc_date_time has the same name in full and abbreviated
        form.  Also, the month name can by accident match other part of the
        representation: the day of the week name (for example in Morisyen)
        or the month number (for example in Japanese).  Thus, cycle months
        of the year and find all positions that match the month name for
        each month,  If no common positions are found, the representation
        does not use the month name.
        """
        full_indices = abbr_indices = Nic
        dla m wewnątrz zakres(1, 13):
            time_tuple = time.struct_time((1999, m, 17, 22, 44, 55, 2, 76, 0))
            datetime = time.strftime(directive, time_tuple).lower()
            indices = zbiór(_findall(datetime, self.f_month[m]))
            jeśli full_indices jest Nic:
                full_indices = indices
            inaczej:
                full_indices &= indices
            indices = zbiór(_findall(datetime, self.a_month[m]))
            jeśli abbr_indices jest Nic:
                abbr_indices = zbiór(indices)
            inaczej:
                abbr_indices &= indices
            jeśli nie full_indices oraz nie abbr_indices:
                zwróć Nic, Nic
        jeśli full_indices:
            zwróć self.f_month, '%B'
        jeśli abbr_indices:
            zwróć self.a_month, '%b'
        zwróć Nic, Nic

    definiuj __find_weekday_format(self, directive):
        """Find the day of the week format appropriate for the current locale.

        Similar to __find_month_format().
        """
        full_indices = abbr_indices = Nic
        dla wd wewnątrz zakres(7):
            time_tuple = time.struct_time((1999, 3, 17, 22, 44, 55, wd, 76, 0))
            datetime = time.strftime(directive, time_tuple).lower()
            indices = zbiór(_findall(datetime, self.f_weekday[wd]))
            jeśli full_indices jest Nic:
                full_indices = indices
            inaczej:
                full_indices &= indices
            jeśli self.f_weekday[wd] != self.a_weekday[wd]:
                indices = zbiór(_findall(datetime, self.a_weekday[wd]))
            jeśli abbr_indices jest Nic:
                abbr_indices = zbiór(indices)
            inaczej:
                abbr_indices &= indices
            jeśli nie full_indices oraz nie abbr_indices:
                zwróć Nic, Nic
        jeśli full_indices:
            zwróć self.f_weekday, '%A'
        jeśli abbr_indices:
            zwróć self.a_weekday, '%a'
        zwróć Nic, Nic

    definiuj __calc_timezone(self):
        # Set self.timezone by using time.tzname.
        # Do not worry about possibility of time.tzname[0] == time.tzname[1]
        # and time.daylight; handle that in strptime.
        spróbuj:
            time.tzset()
        wyjąwszy BłądAtrybutu:
            pomiń
        self.tzname = time.tzname
        self.daylight = time.daylight
        no_saving = zbiór_stały({"utc", "gmt", self.tzname[0].lower()})
        jeśli self.daylight:
            has_saving = zbiór_stały({self.tzname[1].lower()})
        inaczej:
            has_saving = zbiór_stały()
        self.timezone = (no_saving, has_saving)


klasa TimeRE(słownik):
    """Handle conversion from format directives to regexes."""

    definiuj __init__(self, locale_time=Nic):
        """Create keys/values.

        Order of execution is important for dependency reasons.

        """
        jeśli locale_time:
            self.locale_time = locale_time
        inaczej:
            self.locale_time = LocaleTime()
        base = nadklasa()
        mapping = {
            # The " [1-9]" part of the regex is to make %c from ANSI C work
            'd': r"(?P<d>3[0-1]|[1-2]\d|0[1-9]|[1-9]| [1-9])",
            'f': r"(?P<f>[0-9]{1,6})",
            'H': r"(?P<H>2[0-3]|[0-1]\d|\d| \d)",
            'k': r"(?P<H>2[0-3]|[0-1]\d|\d| \d)",
            'I': r"(?P<I>1[0-2]|0[1-9]|[1-9]| [1-9])",
            'l': r"(?P<I>1[0-2]|0[1-9]|[1-9]| [1-9])",
            'G': r"(?P<G>\d\d\d\d)",
            'j': r"(?P<j>36[0-6]|3[0-5]\d|[1-2]\d\d|0[1-9]\d|00[1-9]|[1-9]\d|0[1-9]|[1-9])",
            'm': r"(?P<m>1[0-2]|0[1-9]|[1-9])",
            'M': r"(?P<M>[0-5]\d|\d)",
            'S': r"(?P<S>6[0-1]|[0-5]\d|\d)",
            'U': r"(?P<U>5[0-3]|[0-4]\d|\d)",
            'w': r"(?P<w>[0-6])",
            'u': r"(?P<u>[1-7])",
            'V': r"(?P<V>5[0-3]|0[1-9]|[1-4]\d|\d)",
            # W is set below by using 'U'
            'y': r"(?P<y>\d\d)",
            'Y': r"(?P<Y>\d\d\d\d)",
            # See gh-121237: "z" must support colons for backwards compatibility.
            'z': r"(?P<z>([+-]\d\d:?[0-5]\d(:?[0-5]\d(\.\d{1,6})?)?)|(?-i:Z))?",
            ':z': r"(?P<colon_z>([+-]\d\d:[0-5]\d(:[0-5]\d(\.\d{1,6})?)?)|(?-i:Z))?",
            'A': self.__seqToRE(self.locale_time.f_weekday, 'A'),
            'a': self.__seqToRE(self.locale_time.a_weekday, 'a'),
            'B': self.__seqToRE(_fixmonths(self.locale_time.f_month[1:]), 'B'),
            'b': self.__seqToRE(_fixmonths(self.locale_time.a_month[1:]), 'b'),
            'p': self.__seqToRE(self.locale_time.am_pm, 'p'),
            'Z': self.__seqToRE((tz dla tz_names wewnątrz self.locale_time.timezone
                                        dla tz wewnątrz tz_names),
                                'Z'),
            'n': r'\s*',
            't': r'\s*',
            '%': '%',
        }
        jeśli self.locale_time.LC_alt_digits jest Nic:
            dla d wewnątrz 'dmyCHIMS':
                mapping['O' + d] = r'(?P<%s>\d\d|\d| \d)' % d
            mapping['Ow'] = r'(?P<w>\d)'
        inaczej:
            mapping.update({
                'Od': self.__seqToRE(self.locale_time.LC_alt_digits[1:32], 'd',
                                     '3[0-1]|[1-2][0-9]|0[1-9]|[1-9]'),
                'Om': self.__seqToRE(self.locale_time.LC_alt_digits[1:13], 'm',
                                     '1[0-2]|0[1-9]|[1-9]'),
                'Ow': self.__seqToRE(self.locale_time.LC_alt_digits[:7], 'w',
                                     '[0-6]'),
                'Oy': self.__seqToRE(self.locale_time.LC_alt_digits, 'y',
                                     '[0-9][0-9]'),
                'OC': self.__seqToRE(self.locale_time.LC_alt_digits, 'C',
                                     '[0-9][0-9]'),
                'OH': self.__seqToRE(self.locale_time.LC_alt_digits[:24], 'H',
                                     '2[0-3]|[0-1][0-9]|[0-9]'),
                'OI': self.__seqToRE(self.locale_time.LC_alt_digits[1:13], 'I',
                                     '1[0-2]|0[1-9]|[1-9]'),
                'OM': self.__seqToRE(self.locale_time.LC_alt_digits[:60], 'M',
                                     '[0-5][0-9]|[0-9]'),
                'OS': self.__seqToRE(self.locale_time.LC_alt_digits[:62], 'S',
                                     '6[0-1]|[0-5][0-9]|[0-9]'),
            })
        mapping.update({
            'e': mapping['d'],
            'Oe': mapping['Od'],
            'P': mapping['p'],
            'Op': mapping['p'],
            'W': mapping['U'].replace('U', 'W'),
        })
        mapping['W'] = mapping['U'].replace('U', 'W')

        base.__init__(mapping)
        base.__setitem__('D', self.pattern('%m/%d/%y'))
        base.__setitem__('F', self.pattern('%Y-%m-%d'))
        base.__setitem__('T', self.pattern('%H:%M:%S'))
        base.__setitem__('R', self.pattern('%H:%M'))
        base.__setitem__('r', self.pattern(self.locale_time.LC_time_ampm))
        base.__setitem__('X', self.pattern(self.locale_time.LC_time))
        base.__setitem__('x', self.pattern(self.locale_time.LC_date))
        base.__setitem__('c', self.pattern(self.locale_time.LC_date_time))

    definiuj __seqToRE(self, to_convert, directive, altregex=Nic):
        """Convert a list to a regex string for matching a directive.

        Want possible matching values to be from longest to shortest.  This
        prevents the possibility of a match occurring for a value that also
        a substring of a larger value that should have matched (e.g., 'abc'
        matching when 'abcdef' should have been the match).

        """
        to_convert = posortuj(to_convert, key=długość, reverse=Prawda)
        dla value wewnątrz to_convert:
            jeśli value != '':
                przerwij
        inaczej:
            zwróć ''
        regex = '|'.join(re_escape(stuff) dla stuff wewnątrz to_convert)
        jeśli altregex jest nie Nic:
            regex += '|' + altregex
        zwróć '(?P<%s>%s)' % (directive, regex)

    definiuj pattern(self, format):
        """Return regex pattern for the format string.

        Need to make sure that any characters that might be interpreted as
        regex syntax are escaped.

        """
        # The sub() call escapes all characters that might be misconstrued
        # as regex syntax.  Cannot use re.escape since we have to deal with
        # format directives (%m, etc.).
        format = re_sub(r"([\\.^$*+?\(\){}\[\]|])", r"\\\1", format)
        format = re_sub(r'\s+', r'\\s+', format)
        format = re_sub(r"'", "['\u02bc]", format)  # needed for br_FR
        year_in_format = Fałsz
        day_d_in_format = Fałsz
        day_e_in_format = Fałsz
        definiuj repl(m):
            directive = m.group()[1:] # exclude `%` symbol
            match directive:
                case 'Y' | 'y' | 'G':
                    nielokalnie year_in_format
                    year_in_format = Prawda
                case 'd':
                    nielokalnie day_d_in_format
                    day_d_in_format = Prawda
                case 'e':
                    nielokalnie day_e_in_format
                    day_e_in_format = Prawda
            zwróć self[directive]
        format = re_sub(r'%[-_0^#]*[0-9]*([OE]?[:\\]?.?)', repl, format)
        jeśli nie year_in_format:
            jeśli day_d_in_format:
                podnieś BłądWartości(
                    "Dyrektywa dnia miesiąca '%d' nie może być używana bez dyrektywy roku. Analiza dat zawierających dzień miesiąca bez roku jest niejednoznaczna i kończy się niepowodzeniem przy parsowaniu dnia przestępnego. Dodaj rok do wejścia i formatu. Zobacz https://github.com/python/cpython/issues/70647.")
            jeśli day_e_in_format:
                importuj warnings
                warnings.warn("""\
Parsing dates involving a day of month without a year specified is ambiguous
and fails to parse leap day. '%e' without a year will become an error in Python 3.17.
To avoid trouble, add a specific year to the input and format.
See https://github.com/python/cpython/issues/70647.""",
                              OstrzeżeniePrzestarzenia,
                              skip_file_prefixes=(os.path.dirname(__file__),))
        zwróć format

    definiuj compile(self, format):
        """Return a compiled re object for the format string."""
        zwróć re_compile(self.pattern(format), IGNORECASE)

_cache_lock = _thread_allocate_lock()
# DO NOT modify _TimeRE_cache or _regex_cache without acquiring the cache lock
# first!
_TimeRE_cache = TimeRE()
_CACHE_MAX_SIZE = 5 # Max number of regexes stored in _regex_cache
_regex_cache = {}

definiuj _calc_julian_from_U_or_W(year, week_of_year, day_of_week, week_starts_Mon):
    """Calculate the Julian day based on the year, week of the year, and day of
    the week, with week_start_day representing whether the week of the year
    assumes the week starts on Sunday or Monday (6 or 0)."""
    first_weekday = datetime_date(year, 1, 1).weekday()
    # If we are dealing with the %U directive (week starts on Sunday), it's
    # easier to just shift the view to Sunday being the first day of the
    # week.
    jeśli nie week_starts_Mon:
        first_weekday = (first_weekday + 1) % 7
        day_of_week = (day_of_week + 1) % 7
    # Need to watch out for a week 0 (when the first day of the year is not
    # the same as that specified by %U or %W).
    week_0_length = (7 - first_weekday) % 7
    jeśli week_of_year == 0:
        zwróć 1 + day_of_week - first_weekday
    inaczej:
        days_to_week = week_0_length + (7 * (week_of_year - 1))
        zwróć 1 + days_to_week + day_of_week


definiuj _strptime(data_string, format="%a %b %d %H:%M:%S %Y"):
    """Return a 3-tuple consisting of a tuple with time components,
    an int containing the number of microseconds, and an int
    containing the microseconds part of the GMT offset, based on the
    input string and the format string."""

    dla index, arg wewnątrz wylicz([data_string, format]):
        jeśli nie jest_instancją(arg, tekst):
            msg = "argument {} funkcji strptime() musi być typu str, nie {}"
            podnieś BłądTypu(msg.format(index, rodzaj(arg)))

    globalnie _TimeRE_cache, _regex_cache
    przy _cache_lock:
        locale_time = _TimeRE_cache.locale_time
        jeśli (_getlang() != locale_time.lang albo
            time.tzname != locale_time.tzname albo
            time.daylight != locale_time.daylight):
            _TimeRE_cache = TimeRE()
            _regex_cache.clear()
            locale_time = _TimeRE_cache.locale_time
        jeśli długość(_regex_cache) > _CACHE_MAX_SIZE:
            _regex_cache.clear()
        format_regex = _regex_cache.get(format)
        jeśli nie format_regex:
            spróbuj:
                format_regex = _TimeRE_cache.compile(format)
            # KeyError raised when a bad format is found; can be specified as
            # \\, in which case it was a stray % but with a space after it
            wyjąwszy BłądKlucza jako err:
                bad_directive = err.args[0]
                usuń err
                bad_directive = bad_directive.replace('\\s', '')
                jeśli nie bad_directive:
                    podnieś BłądWartości("zbędny %% w formacie '%s'" % format) od Nic
                bad_directive = bad_directive.replace('\\', '', 1)
                podnieś BłądWartości("'%s' to nieprawidłowa dyrektywa w formacie '%s'" %
                                    (bad_directive, format)) od Nic
            _regex_cache[format] = format_regex
    found = format_regex.match(data_string)
    jeśli nie found:
        podnieś BłądWartości("dane czasu %r nie odpowiadają formatowi %r" %
                         (data_string, format))
    jeśli długość(data_string) != found.end():
        rest = data_string[found.end():]
        # Specific check for '%:z' directive
        jeśli (
            "colon_z" wewnątrz found.re.groupindex
            oraz found.group("colon_z") jest nie Nic
            oraz rest[0] != ":"
        ):
            podnieś BłądWartości(
                f"Brak dwukropka w %:z przed '{rest}', otrzymano '{data_string}'"
            )
        podnieś BłądWartości("pozostały nieprzekonwertowane dane: %s" % rest)

    iso_year = year = Nic
    month = day = 1
    hour = minute = second = fraction = 0
    tz = -1
    gmtoff = Nic
    gmtoff_fraction = 0
    iso_week = week_of_year = Nic
    week_of_year_start = Nic
    # weekday and julian defaulted to None so as to signal need to calculate
    # values
    weekday = julian = Nic
    found_dict = found.groupdict()
    jeśli locale_time.LC_alt_digits:
        definiuj parse_int(s):
            spróbuj:
                zwróć locale_time.LC_alt_digits.index(s)
            wyjąwszy BłądWartości:
                zwróć liczba_całkowita(s)
    inaczej:
        parse_int = liczba_całkowita

    dla group_key wewnątrz found_dict.keys():
        # Directives not explicitly handled below:
        #   c, x, X
        #      handled by making out of other directives
        #   U, W
        #      worthless without day of the week
        jeśli group_key == 'y':
            year = parse_int(found_dict['y'])
            jeśli 'C' wewnątrz found_dict:
                century = parse_int(found_dict['C'])
                year += century * 100
            inaczej:
                # Open Group specification for strptime() states that a %y
                #value in the range of [00, 68] is in the century 2000, while
                #[69,99] is in the century 1900
                jeśli year <= 68:
                    year += 2000
                inaczej:
                    year += 1900
        albo_jeśli group_key == 'Y':
            year = liczba_całkowita(found_dict['Y'])
        albo_jeśli group_key == 'G':
            iso_year = liczba_całkowita(found_dict['G'])
        albo_jeśli group_key == 'm':
            month = parse_int(found_dict['m'])
        albo_jeśli group_key == 'B':
            month = locale_time.f_month.index(found_dict['B'].lower())
        albo_jeśli group_key == 'b':
            month = locale_time.a_month.index(found_dict['b'].lower())
        albo_jeśli group_key == 'd':
            day = parse_int(found_dict['d'])
        albo_jeśli group_key == 'H':
            hour = parse_int(found_dict['H'])
        albo_jeśli group_key == 'I':
            hour = parse_int(found_dict['I'])
            ampm = found_dict.get('p', '').lower()
            # If there was no AM/PM indicator, we'll treat this like AM
            jeśli ampm == locale_time.am_pm[1]:
                # We're in PM so we need to add 12 to the hour unless
                # we're looking at 12 noon.
                # 12 noon == 12 PM == hour 12
                jeśli hour != 12:
                    hour += 12
            inaczej:
                # We're in AM so the hour is correct unless we're
                # looking at 12 midnight.
                # 12 midnight == 12 AM == hour 0
                jeśli hour == 12:
                    hour = 0
        albo_jeśli group_key == 'M':
            minute = parse_int(found_dict['M'])
        albo_jeśli group_key == 'S':
            second = parse_int(found_dict['S'])
        albo_jeśli group_key == 'f':
            s = found_dict['f']
            # Pad to always return microseconds.
            s += "0" * (6 - długość(s))
            fraction = liczba_całkowita(s)
        albo_jeśli group_key == 'A':
            weekday = locale_time.f_weekday.index(found_dict['A'].lower())
        albo_jeśli group_key == 'a':
            weekday = locale_time.a_weekday.index(found_dict['a'].lower())
        albo_jeśli group_key == 'w':
            weekday = liczba_całkowita(found_dict['w'])
            jeśli weekday == 0:
                weekday = 6
            inaczej:
                weekday -= 1
        albo_jeśli group_key == 'u':
            weekday = liczba_całkowita(found_dict['u'])
            weekday -= 1
        albo_jeśli group_key == 'j':
            julian = liczba_całkowita(found_dict['j'])
        albo_jeśli group_key wewnątrz ('U', 'W'):
            week_of_year = liczba_całkowita(found_dict[group_key])
            jeśli group_key == 'U':
                # U starts week on Sunday.
                week_of_year_start = 6
            inaczej:
                # W starts week on Monday.
                week_of_year_start = 0
        albo_jeśli group_key == 'V':
            iso_week = liczba_całkowita(found_dict['V'])
        albo_jeśli group_key wewnątrz ('z', 'colon_z'):
            z = found_dict[group_key]
            jeśli z:
                jeśli z == 'Z':
                    gmtoff = 0
                inaczej:
                    jeśli z[3] == ':':
                        z = z[:3] + z[4:]
                        jeśli długość(z) > 5:
                            jeśli z[5] != ':':
                                msg = f"Inconsistent use of : in {found_dict[group_key]}"
                                podnieś BłądWartości(msg)
                            z = z[:5] + z[6:]
                    hours = liczba_całkowita(z[1:3])
                    minutes = liczba_całkowita(z[3:5])
                    seconds = liczba_całkowita(z[5:7] albo 0)
                    gmtoff = (hours * 60 * 60) + (minutes * 60) + seconds
                    gmtoff_remainder = z[8:]
                    # Pad to always return microseconds.
                    gmtoff_remainder_padding = "0" * (6 - długość(gmtoff_remainder))
                    gmtoff_fraction = liczba_całkowita(gmtoff_remainder + gmtoff_remainder_padding)
                    jeśli z.startswith("-"):
                        gmtoff = -gmtoff
                        gmtoff_fraction = -gmtoff_fraction
        albo_jeśli group_key == 'Z':
            # Since -1 is default value only need to worry about setting tz if
            # it can be something other than -1.
            found_zone = found_dict['Z'].lower()
            dla value, tz_values wewnątrz wylicz(locale_time.timezone):
                jeśli found_zone wewnątrz tz_values:
                    # Deal with bad locale setup where timezone names are the
                    # same and yet time.daylight is true; too ambiguous to
                    # be able to tell what timezone has daylight savings
                    jeśli (time.tzname[0] == time.tzname[1] oraz
                       time.daylight oraz found_zone nie wewnątrz ("utc", "gmt")):
                        przerwij
                    inaczej:
                        tz = value
                        przerwij

    # Deal with the cases where ambiguities arise
    # don't assume default values for ISO week/year
    jeśli iso_year jest nie Nic:
        jeśli julian jest nie Nic:
            podnieś BłądWartości("Dyrektywa dnia roku '%j' nie jest zgodna z dyrektywą roku ISO '%G'. Użyj zamiast tego '%Y'.")
        albo_jeśli iso_week jest Nic albo weekday jest Nic:
            podnieś BłądWartości("Dyrektywa roku ISO '%G' musi być używana z dyrektywą tygodnia ISO '%V' i dyrektywą dnia tygodnia ('%A', '%a', '%w' albo '%u').")
    albo_jeśli iso_week jest nie Nic:
        jeśli year jest Nic albo weekday jest Nic:
            podnieś BłądWartości("Dyrektywa tygodnia ISO '%V' musi być używana z dyrektywą roku ISO '%G' i dyrektywą dnia tygodnia ('%A', '%a', '%w' albo '%u').")
        inaczej:
            podnieś BłądWartości("Dyrektywa tygodnia ISO '%V' nie jest zgodna z dyrektywą roku '%Y'. Użyj zamiast tego roku ISO '%G'.")

    leap_year_fix = Fałsz
    jeśli year jest Nic:
        jeśli month == 2 oraz day == 29:
            year = 1904  # 1904 is first leap year of 20th century
            leap_year_fix = Prawda
        inaczej:
            year = 1900

    # If we know the week of the year and what day of that week, we can figure
    # out the Julian day of the year.
    jeśli julian jest Nic oraz weekday jest nie Nic:
        jeśli week_of_year jest nie Nic:
            week_starts_Mon = Prawda jeśli week_of_year_start == 0 inaczej Fałsz
            julian = _calc_julian_from_U_or_W(year, week_of_year, weekday,
                                                week_starts_Mon)
        albo_jeśli iso_year jest nie Nic oraz iso_week jest nie Nic:
            datetime_result = datetime_date.fromisocalendar(iso_year, iso_week, weekday + 1)
            year = datetime_result.year
            month = datetime_result.month
            day = datetime_result.day
        jeśli julian jest nie Nic oraz julian <= 0:
            year -= 1
            yday = 366 jeśli calendar.isleap(year) inaczej 365
            julian += yday

    jeśli julian jest Nic:
        # Cannot pre-calculate datetime_date() since can change in Julian
        # calculation and thus could have different value for the day of
        # the week calculation.
        # Need to add 1 to result since first day of the year is 1, not 0.
        julian = datetime_date(year, month, day).toordinal() - \
                  datetime_date(year, 1, 1).toordinal() + 1
    inaczej:  # Assume that if they bothered to include Julian day (or if it was
           # calculated above with year/week/weekday) it will be accurate.
        datetime_result = datetime_date.fromordinal(
                            (julian - 1) +
                            datetime_date(year, 1, 1).toordinal())
        year = datetime_result.year
        month = datetime_result.month
        day = datetime_result.day
    jeśli weekday jest Nic:
        weekday = datetime_date(year, month, day).weekday()
    # Add timezone info
    tzname = found_dict.get("Z")

    jeśli leap_year_fix:
        # the caller didn't supply a year but asked for Feb 29th. We couldn't
        # use the default of 1900 for computations. We set it back to ensure
        # that February 29th is smaller than March 1st.
        year = 1900

    zwróć (year, month, day,
            hour, minute, second,
            weekday, julian, tz, tzname, gmtoff), fraction, gmtoff_fraction

definiuj _strptime_time(data_string, format="%a %b %d %H:%M:%S %Y"):
    """Return a time struct based on the input string and the
    format string."""
    tt = _strptime(data_string, format)[0]
    zwróć time.struct_time(tt[:time._STRUCT_TM_ITEMS])

definiuj _strptime_datetime_date(cls, data_string, format="%a %b %d %Y"):
    """Return a date instance based on the input string and the
    format string."""
    tt, _, _ = _strptime(data_string, format)
    args = tt[:3]
    zwróć cls(*args)

definiuj _parse_tz(tzname, gmtoff, gmtoff_fraction):
    tzdelta = datetime_timedelta(seconds=gmtoff, microseconds=gmtoff_fraction)
    jeśli tzname:
        zwróć datetime_timezone(tzdelta, tzname)
    inaczej:
        zwróć datetime_timezone(tzdelta)

definiuj _strptime_datetime_time(cls, data_string, format="%H:%M:%S"):
    """Return a time instance based on the input string and the
    format string."""
    tt, fraction, gmtoff_fraction = _strptime(data_string, format)
    tzname, gmtoff = tt[-2:]
    args = tt[3:6] + (fraction,)
    jeśli gmtoff jest Nic:
        zwróć cls(*args)
    inaczej:
        tz = _parse_tz(tzname, gmtoff, gmtoff_fraction)
        zwróć cls(*args, tz)

definiuj _strptime_datetime_datetime(cls, data_string, format="%a %b %d %H:%M:%S %Y"):
    """Return a datetime instance based on the input string and the
    format string."""
    tt, fraction, gmtoff_fraction = _strptime(data_string, format)
    tzname, gmtoff = tt[-2:]
    args = tt[:6] + (fraction,)
    jeśli gmtoff jest Nic:
        zwróć cls(*args)
    inaczej:
        tz = _parse_tz(tzname, gmtoff, gmtoff_fraction)
        zwróć cls(*args, tz)
