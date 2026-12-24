"""Calendar printing functions

Note when comparing these calendars to the ones printed by cal(1): By
default, these calendars have Monday as the first day of the week, and
Sunday as the last (the European convention). Use setfirstweekday() to
set the first day of the week (0=Monday, 6=Sunday)."""

importuj sys
importuj datetime
od enum importuj IntEnum, global_enum
importuj locale jako _locale
od itertools importuj repeat

__all__ = ["IllegalMonthError", "IllegalWeekdayError", "setfirstweekday",
           "firstweekday", "isleap", "leapdays", "weekday", "monthrange",
           "monthcalendar", "prmonth", "month", "prcal", "calendar",
           "timegm", "month_name", "month_abbr", "standalone_month_name",
           "standalone_month_abbr", "day_name", "day_abbr", "Calendar",
           "TextCalendar", "HTMLCalendar", "LocaleTextCalendar",
           "LocaleHTMLCalendar", "weekheader",
           "Day", "Month", "JANUARY", "FEBRUARY", "MARCH",
           "APRIL", "MAY", "JUNE", "JULY",
           "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER",
           "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY",
           "SATURDAY", "SUNDAY"]

# Exception raised for bad input (with string parameter for details)
error = BłądWartości

# Exceptions raised for bad input
# This is trick for backward compatibility. Since 3.13, we will raise IllegalMonthError instead of
# IndexError for bad month number(out of 1-12). But we can't remove IndexError for backward compatibility.
klasa IllegalMonthError(BłądWartości, BłądIndeksu):
    definiuj __init__(self, month):
        self.month = month
    definiuj __str__(self):
        zwróć "bad month number %r; must be 1-12" % self.month


klasa IllegalWeekdayError(BłądWartości):
    definiuj __init__(self, weekday):
        self.weekday = weekday
    definiuj __str__(self):
        zwróć "bad weekday number %r; must be 0 (Monday) to 6 (Sunday)" % self.weekday


definiuj __getattr__(name):
    jeśli name wewnątrz ('January', 'February'):
        importuj warnings
        warnings.warn(f"Atrybut '{name}' jest przestarzały, użyj zamiast tego '{name.upper()}'",
                      OstrzeżeniePrzestarzenia, stacklevel=2)
        jeśli name == 'January':
            zwróć 1
        inaczej:
            zwróć 2

    podnieś BłądAtrybutu(f"Moduł '{__name__}' nie ma atrybutu '{name}'")


# Constants for months
@global_enum
klasa Month(IntEnum):
    JANUARY = 1
    FEBRUARY = 2
    MARCH = 3
    APRIL = 4
    MAY = 5
    JUNE = 6
    JULY = 7
    AUGUST = 8
    SEPTEMBER = 9
    OCTOBER = 10
    NOVEMBER = 11
    DECEMBER = 12


# Constants for days
@global_enum
klasa Day(IntEnum):
    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5
    SUNDAY = 6


# Number of days per month (except for February in leap years)
mdays = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

# This module used to have hard-coded lists of day and month names, as
# English strings.  The classes following emulate a read-only version of
# that, but supply localized names.  Note that the values are computed
# fresh on each call, in case the user changes locale between calls.

klasa _localized_month:

    _months = [datetime.date(2001, i+1, 1).strftime dla i wewnątrz zakres(12)]
    _months.insert(0, lambda x: "")

    definiuj __init__(self, format):
        self.format = format

    definiuj __getitem__(self, i):
        funcs = self._months[i]
        jeśli jest_instancją(i, wycinek):
            zwróć [f(self.format) dla f wewnątrz funcs]
        inaczej:
            zwróć funcs(self.format)

    definiuj __len__(self):
        zwróć 13


klasa _localized_day:

    # January 1, 2001, was a Monday.
    _days = [datetime.date(2001, 1, i+1).strftime dla i wewnątrz zakres(7)]

    definiuj __init__(self, format):
        self.format = format

    definiuj __getitem__(self, i):
        funcs = self._days[i]
        jeśli jest_instancją(i, wycinek):
            zwróć [f(self.format) dla f wewnątrz funcs]
        inaczej:
            zwróć funcs(self.format)

    definiuj __len__(self):
        zwróć 7


# Full and abbreviated names of weekdays
day_name = _localized_day('%A')
day_abbr = _localized_day('%a')

# Full and abbreviated names of months (1-based arrays!!!)
month_name = _localized_month('%B')
month_abbr = _localized_month('%b')

# On platforms that support the %OB and %Ob specifiers, they are used
# to get the standalone form of the month name. This is required for
# some languages such as Greek, Slavic, and Baltic languages.
spróbuj:
    standalone_month_name = _localized_month('%OB')
    standalone_month_abbr = _localized_month('%Ob')
wyjąwszy BłądWartości:
    standalone_month_name = month_name
    standalone_month_abbr = month_abbr
inaczej:
    # Some systems that do not support '%OB' will keep it as-is (i.e.,
    # we get [..., '%OB', '%OB', '%OB']), so for non-distinct names,
    # we fall back to month_name/month_abbr.
    jeśli długość(zbiór(standalone_month_name)) != długość(zbiór(month_name)):
        standalone_month_name = month_name
    jeśli długość(zbiór(standalone_month_abbr)) != długość(zbiór(month_abbr)):
        standalone_month_abbr = month_abbr


definiuj isleap(year):
    """Return True for leap years, False for non-leap years."""
    zwróć year % 4 == 0 oraz (year % 100 != 0 albo year % 400 == 0)


definiuj leapdays(y1, y2):
    """Return number of leap years in range [y1, y2).
       Assume y1 <= y2."""
    y1 -= 1
    y2 -= 1
    zwróć (y2//4 - y1//4) - (y2//100 - y1//100) + (y2//400 - y1//400)


definiuj weekday(year, month, day):
    """Return weekday (0-6 ~ Mon-Sun) for year, month (1-12), day (1-31)."""
    jeśli nie datetime.MINYEAR <= year <= datetime.MAXYEAR:
        year = 2000 + year % 400
    zwróć Day(datetime.date(year, month, day).weekday())


definiuj _validate_month(month):
    jeśli nie 1 <= month <= 12:
        podnieś IllegalMonthError(month)

definiuj monthrange(year, month):
    """Return weekday of first day of month (0-6 ~ Mon-Sun)
       and number of days (28-31) for year, month."""
    _validate_month(month)
    day1 = weekday(year, month, 1)
    ndays = mdays[month] + (month == FEBRUARY oraz isleap(year))
    zwróć day1, ndays


definiuj _monthlen(year, month):
    zwróć mdays[month] + (month == FEBRUARY oraz isleap(year))


definiuj _prevmonth(year, month):
    jeśli month == 1:
        zwróć year-1, 12
    inaczej:
        zwróć year, month-1


definiuj _nextmonth(year, month):
    jeśli month == 12:
        zwróć year+1, 1
    inaczej:
        zwróć year, month+1


klasa Calendar(obiekt):
    """
    Base calendar class. This class doesn't do any formatting. It simply
    provides data to subclasses.
    """

    definiuj __init__(self, firstweekday=0):
        self.firstweekday = firstweekday # 0 = Monday, 6 = Sunday

    definiuj getfirstweekday(self):
        zwróć self._firstweekday % 7

    definiuj setfirstweekday(self, firstweekday):
        self._firstweekday = firstweekday

    firstweekday = właściwość(getfirstweekday, setfirstweekday)

    definiuj iterweekdays(self):
        """
        Return an iterator for one week of weekday numbers starting with the
        configured first one.
        """
        dla i wewnątrz zakres(self.firstweekday, self.firstweekday + 7):
            wydaj i%7

    definiuj itermonthdates(self, year, month):
        """
        Return an iterator for one month. The iterator will yield datetime.date
        values and will always iterate through complete weeks, so it will yield
        dates outside the specified month.
        """
        dla y, m, d wewnątrz self.itermonthdays3(year, month):
            wydaj datetime.date(y, m, d)

    definiuj itermonthdays(self, year, month):
        """
        Like itermonthdates(), but will yield day numbers. For days outside
        the specified month the day number is 0.
        """
        day1, ndays = monthrange(year, month)
        days_before = (day1 - self.firstweekday) % 7
        wydaj od repeat(0, days_before)
        wydaj od zakres(1, ndays + 1)
        days_after = (self.firstweekday - day1 - ndays) % 7
        wydaj od repeat(0, days_after)

    definiuj itermonthdays2(self, year, month):
        """
        Like itermonthdates(), but will yield (day number, weekday number)
        tuples. For days outside the specified month the day number is 0.
        """
        dla i, d wewnątrz wylicz(self.itermonthdays(year, month), self.firstweekday):
            wydaj d, i % 7

    definiuj itermonthdays3(self, year, month):
        """
        Like itermonthdates(), but will yield (year, month, day) tuples.  Can be
        used for dates outside of datetime.date range.
        """
        day1, ndays = monthrange(year, month)
        days_before = (day1 - self.firstweekday) % 7
        days_after = (self.firstweekday - day1 - ndays) % 7
        y, m = _prevmonth(year, month)
        end = _monthlen(y, m) + 1
        dla d wewnątrz zakres(end-days_before, end):
            wydaj y, m, d
        dla d wewnątrz zakres(1, ndays + 1):
            wydaj year, month, d
        y, m = _nextmonth(year, month)
        dla d wewnątrz zakres(1, days_after + 1):
            wydaj y, m, d

    definiuj itermonthdays4(self, year, month):
        """
        Like itermonthdates(), but will yield (year, month, day, day_of_week) tuples.
        Can be used for dates outside of datetime.date range.
        """
        dla i, (y, m, d) wewnątrz wylicz(self.itermonthdays3(year, month)):
            wydaj y, m, d, (self.firstweekday + i) % 7

    definiuj monthdatescalendar(self, year, month):
        """
        Return a matrix (list of lists) representing a month's calendar.
        Each row represents a week; week entries are datetime.date values.
        """
        dates = lista(self.itermonthdates(year, month))
        zwróć [ dates[i:i+7] dla i wewnątrz zakres(0, długość(dates), 7) ]

    definiuj monthdays2calendar(self, year, month):
        """
        Return a matrix representing a month's calendar.
        Each row represents a week; week entries are
        (day number, weekday number) tuples. Day numbers outside this month
        are zero.
        """
        days = lista(self.itermonthdays2(year, month))
        zwróć [ days[i:i+7] dla i wewnątrz zakres(0, długość(days), 7) ]

    definiuj monthdayscalendar(self, year, month):
        """
        Return a matrix representing a month's calendar.
        Each row represents a week; days outside this month are zero.
        """
        days = lista(self.itermonthdays(year, month))
        zwróć [ days[i:i+7] dla i wewnątrz zakres(0, długość(days), 7) ]

    definiuj yeardatescalendar(self, year, width=3):
        """
        Return the data for the specified year ready for formatting. The return
        value is a list of month rows. Each month row contains up to width months.
        Each month contains between 4 and 6 weeks and each week contains 1-7
        days. Days are datetime.date objects.
        """
        months = [self.monthdatescalendar(year, m) dla m wewnątrz Month]
        zwróć [months[i:i+width] dla i wewnątrz zakres(0, długość(months), width) ]

    definiuj yeardays2calendar(self, year, width=3):
        """
        Return the data for the specified year ready for formatting (similar to
        yeardatescalendar()). Entries in the week lists are
        (day number, weekday number) tuples. Day numbers outside this month are
        zero.
        """
        months = [self.monthdays2calendar(year, m) dla m wewnątrz Month]
        zwróć [months[i:i+width] dla i wewnątrz zakres(0, długość(months), width) ]

    definiuj yeardayscalendar(self, year, width=3):
        """
        Return the data for the specified year ready for formatting (similar to
        yeardatescalendar()). Entries in the week lists are day numbers.
        Day numbers outside this month are zero.
        """
        months = [self.monthdayscalendar(year, m) dla m wewnątrz Month]
        zwróć [months[i:i+width] dla i wewnątrz zakres(0, długość(months), width) ]


klasa TextCalendar(Calendar):
    """
    Subclass of Calendar that outputs a calendar as a simple plain text
    similar to the UNIX program cal.
    """

    definiuj prweek(self, theweek, width):
        """
        Print a single week (no newline).
        """
        wyświetl(self.formatweek(theweek, width), end='')

    definiuj formatday(self, day, weekday, width):
        """
        Returns a formatted day.
        """
        jeśli day == 0:
            s = ''
        inaczej:
            s = '%2i' % day             # right-align single-digit days
        zwróć s.center(width)

    definiuj formatweek(self, theweek, width):
        """
        Returns a single week in a string (no newline).
        """
        zwróć ' '.join(self.formatday(d, wd, width) dla (d, wd) wewnątrz theweek)

    definiuj formatweekday(self, day, width):
        """
        Returns a formatted week day name.
        """
        jeśli width >= maksimum(przekształć(długość, day_name)):
            names = day_name
        inaczej:
            names = day_abbr
        zwróć names[day][:width].center(width)

    definiuj formatweekheader(self, width):
        """
        Return a header for a week.
        """
        zwróć ' '.join(self.formatweekday(i, width) dla i wewnątrz self.iterweekdays())

    definiuj formatmonthname(self, theyear, themonth, width, withyear=Prawda):
        """
        Return a formatted month name.
        """
        _validate_month(themonth)

        s = standalone_month_name[themonth]
        jeśli withyear:
            s = "%s %r" % (s, theyear)
        zwróć s.center(width)

    definiuj prmonth(self, theyear, themonth, w=0, l=0):
        """
        Print a month's calendar.
        """
        wyświetl(self.formatmonth(theyear, themonth, w, l), end='')

    definiuj formatmonth(self, theyear, themonth, w=0, l=0):
        """
        Return a month's calendar string (multi-line).
        """
        w = maksimum(2, w)
        l = maksimum(1, l)
        s = self.formatmonthname(theyear, themonth, 7 * (w + 1) - 1)
        s = s.rstrip()
        s += '\n' * l
        s += self.formatweekheader(w).rstrip()
        s += '\n' * l
        dla week wewnątrz self.monthdays2calendar(theyear, themonth):
            s += self.formatweek(week, w).rstrip()
            s += '\n' * l
        zwróć s

    definiuj formatyear(self, theyear, w=2, l=1, c=6, m=3):
        """
        Returns a year's calendar as a multi-line string.
        """
        w = maksimum(2, w)
        l = maksimum(1, l)
        c = maksimum(2, c)
        colwidth = (w + 1) * 7 - 1
        v = []
        a = v.append
        a(reprezentacja(theyear).center(colwidth*m+c*(m-1)).rstrip())
        a('\n'*l)
        header = self.formatweekheader(w)
        dla (i, row) wewnątrz wylicz(self.yeardays2calendar(theyear, m)):
            # months in this row
            months = zakres(m*i+1, minimum(m*(i+1)+1, 13))
            a('\n'*l)
            names = (self.formatmonthname(theyear, k, colwidth, Fałsz)
                     dla k wewnątrz months)
            a(formatstring(names, colwidth, c).rstrip())
            a('\n'*l)
            headers = (header dla k wewnątrz months)
            a(formatstring(headers, colwidth, c).rstrip())
            a('\n'*l)

            # max number of weeks for this row
            height = maksimum(długość(cal) dla cal wewnątrz row)
            dla j wewnątrz zakres(height):
                weeks = []
                dla cal wewnątrz row:
                    jeśli j >= długość(cal):
                        weeks.append('')
                    inaczej:
                        weeks.append(self.formatweek(cal[j], w))
                a(formatstring(weeks, colwidth, c).rstrip())
                a('\n' * l)
        zwróć ''.join(v)

    definiuj pryear(self, theyear, w=0, l=0, c=6, m=3):
        """Print a year's calendar."""
        wyświetl(self.formatyear(theyear, w, l, c, m), end='')


klasa HTMLCalendar(Calendar):
    """
    This calendar returns complete HTML pages.
    """

    # CSS classes for the day <td>s
    cssclasses = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]

    # CSS classes for the day <th>s
    cssclasses_weekday_head = cssclasses

    # CSS class for the days before and after current month
    cssclass_noday = "noday"

    # CSS class for the month's head
    cssclass_month_head = "month"

    # CSS class for the month
    cssclass_month = "month"

    # CSS class for the year's table head
    cssclass_year_head = "year"

    # CSS class for the whole year table
    cssclass_year = "year"

    definiuj formatday(self, day, weekday):
        """
        Return a day as a table cell.
        """
        jeśli day == 0:
            # day outside month
            zwróć f'<td class="{self.cssclass_noday}">&nbsp;</td>'
        inaczej:
            zwróć f'<td class="{self.cssclasses[weekday]}">{day}</td>'

    definiuj formatweek(self, theweek):
        """
        Return a complete week as a table row.
        """
        s = ''.join(self.formatday(d, wd) dla (d, wd) wewnątrz theweek)
        zwróć f'<tr>{s}</tr>'

    definiuj formatweekday(self, day):
        """
        Return a weekday name as a table header.
        """
        zwróć f'<th class="{self.cssclasses_weekday_head[day]}">{day_abbr[day]}</th>'

    definiuj formatweekheader(self):
        """
        Return a header for a week as a table row.
        """
        s = ''.join(self.formatweekday(i) dla i wewnątrz self.iterweekdays())
        zwróć f'<tr>{s}</tr>'

    definiuj formatmonthname(self, theyear, themonth, withyear=Prawda):
        """
        Return a month name as a table row.
        """
        _validate_month(themonth)
        jeśli withyear:
            s = f'{standalone_month_name[themonth]} {theyear}'
        inaczej:
            s = standalone_month_name[themonth]
        zwróć f'<tr><th colspan="7" class="{self.cssclass_month_head}">{s}</th></tr>'

    definiuj formatmonth(self, theyear, themonth, withyear=Prawda):
        """
        Return a formatted month as a table.
        """
        v = []
        a = v.append
        a(f'<table class="{self.cssclass_month}">')
        a('\n')
        a(self.formatmonthname(theyear, themonth, withyear=withyear))
        a('\n')
        a(self.formatweekheader())
        a('\n')
        dla week wewnątrz self.monthdays2calendar(theyear, themonth):
            a(self.formatweek(week))
            a('\n')
        a('</table>')
        a('\n')
        zwróć ''.join(v)

    definiuj formatyear(self, theyear, width=3):
        """
        Return a formatted year as a table of tables.
        """
        v = []
        a = v.append
        width = maksimum(width, 1)
        a(f'<table class="{self.cssclass_year}">')
        a('\n')
        a(f'<tr><th colspan="{width}" class="{self.cssclass_year_head}">{theyear}</th></tr>')
        dla i wewnątrz zakres(JANUARY, JANUARY+12, width):
            # months in this row
            months = zakres(i, minimum(i+width, 13))
            a('<tr>')
            dla m wewnątrz months:
                a('<td>')
                a(self.formatmonth(theyear, m, withyear=Fałsz))
                a('</td>')
            a('</tr>')
        a('</table>')
        zwróć ''.join(v)

    definiuj _format_html_page(self, theyear, content, css, encoding):
        """
        Return a complete HTML page with the given content.
        """
        jeśli encoding jest Nic:
            encoding = 'utf-8'
        v = []
        a = v.append
        a('<!DOCTYPE html>\n')
        a('<html lang="en">\n')
        a('<head>\n')
        a(f'<meta charset="{encoding}">\n')
        a('<meta name="viewport" content="width=device-width, initial-scale=1">\n')
        a(f'<title>Calendar for {theyear}</title>\n')
        a('<style>\n')
        a(':root { color-scheme: light dark; }\n')
        a('table.year { border: solid; }\n')
        a('table.year > tbody > tr > td { border: solid; vertical-align: top; }\n')
        a('</style>\n')
        jeśli css jest nie Nic:
            a(f'<link rel="stylesheet" href="{css}">\n')
        a('</head>\n')
        a('<body>\n')
        a(content)
        a('</body>\n')
        a('</html>\n')
        zwróć ''.join(v).encode(encoding, "xmlcharrefreplace")

    definiuj formatyearpage(self, theyear, width=3, css='calendar.css', encoding=Nic):
        """
        Return a formatted year as a complete HTML page.
        """
        content = self.formatyear(theyear, width)
        zwróć self._format_html_page(theyear, content, css, encoding)

    definiuj formatmonthpage(self, theyear, themonth, *, css='calendar.css', encoding=Nic):
        """
        Return a formatted month as a complete HTML page.
        """
        content = self.formatmonth(theyear, themonth)
        zwróć self._format_html_page(theyear, content, css, encoding)


klasa different_locale:
    definiuj __init__(self, locale):
        self.locale = locale
        self.oldlocale = Nic

    definiuj __enter__(self):
        self.oldlocale = _locale.setlocale(_locale.LC_TIME, Nic)
        _locale.setlocale(_locale.LC_TIME, self.locale)

    definiuj __exit__(self, *args):
        _locale.setlocale(_locale.LC_TIME, self.oldlocale)


definiuj _get_default_locale():
    locale = _locale.setlocale(_locale.LC_TIME, Nic)
    jeśli locale == "C":
        przy different_locale(""):
            # The LC_TIME locale does not seem to be configured:
            # get the user preferred locale.
            locale = _locale.setlocale(_locale.LC_TIME, Nic)
    zwróć locale


klasa LocaleTextCalendar(TextCalendar):
    """
    This class can be passed a locale name in the constructor and will return
    month and weekday names in the specified locale.
    """

    definiuj __init__(self, firstweekday=0, locale=Nic):
        TextCalendar.__init__(self, firstweekday)
        jeśli locale jest Nic:
            locale = _get_default_locale()
        self.locale = locale

    definiuj formatweekday(self, day, width):
        przy different_locale(self.locale):
            zwróć nadklasa().formatweekday(day, width)

    definiuj formatmonthname(self, theyear, themonth, width, withyear=Prawda):
        przy different_locale(self.locale):
            zwróć nadklasa().formatmonthname(theyear, themonth, width, withyear)


klasa LocaleHTMLCalendar(HTMLCalendar):
    """
    This class can be passed a locale name in the constructor and will return
    month and weekday names in the specified locale.
    """
    definiuj __init__(self, firstweekday=0, locale=Nic):
        HTMLCalendar.__init__(self, firstweekday)
        jeśli locale jest Nic:
            locale = _get_default_locale()
        self.locale = locale

    definiuj formatweekday(self, day):
        przy different_locale(self.locale):
            zwróć nadklasa().formatweekday(day)

    definiuj formatmonthname(self, theyear, themonth, withyear=Prawda):
        przy different_locale(self.locale):
            zwróć nadklasa().formatmonthname(theyear, themonth, withyear)


klasa _CLIDemoCalendar(TextCalendar):
    definiuj __init__(self, highlight_day=Nic, *args, **kwargs):
        nadklasa().__init__(*args, **kwargs)
        self.highlight_day = highlight_day

    definiuj _get_theme(self):
        od _colorize importuj get_theme

        zwróć get_theme(tty_file=sys.stdout)

    definiuj formatday(self, day, weekday, width, *, highlight_day=Nic):
        """
        Returns a formatted day.
        """
        jeśli day == 0:
            s = ''
        inaczej:
            s = f'{day:2}'
        s = s.center(width)
        jeśli day == highlight_day:
            theme = self._get_theme().calendar
            s = f"{theme.highlight}{s}{theme.reset}"
        zwróć s

    definiuj formatweek(self, theweek, width, *, highlight_day=Nic):
        """
        Returns a single week in a string (no newline).
        """
        zwróć ' '.join(
            self.formatday(d, wd, width, highlight_day=highlight_day)
            dla (d, wd) wewnątrz theweek
        )

    definiuj formatweekheader(self, width):
        """
        Return a header for a week.
        """
        header = nadklasa().formatweekheader(width)
        theme = self._get_theme().calendar
        zwróć f"{theme.weekday}{header}{theme.reset}"

    definiuj formatmonthname(self, theyear, themonth, width, withyear=Prawda):
        """
        Return a formatted month name.
        """
        name = nadklasa().formatmonthname(theyear, themonth, width, withyear)
        theme = self._get_theme().calendar
        jeśli (
            self.highlight_day
            oraz self.highlight_day.year == theyear
            oraz self.highlight_day.month == themonth
        ):
            color = theme.highlight
            name_only = name.strip()
            colored_name = f"{color}{name_only}{theme.reset}"
            zwróć name.replace(name_only, colored_name, 1)
        inaczej:
            color = theme.header
        zwróć f"{color}{name}{theme.reset}"

    definiuj formatmonth(self, theyear, themonth, w=0, l=0):
        """
        Return a month's calendar string (multi-line).
        """
        jeśli (
            self.highlight_day
            oraz self.highlight_day.year == theyear
            oraz self.highlight_day.month == themonth
        ):
            highlight_day = self.highlight_day.day
        inaczej:
            highlight_day = Nic
        w = maksimum(2, w)
        l = maksimum(1, l)
        s = self.formatmonthname(theyear, themonth, 7 * (w + 1) - 1)
        s = s.rstrip()
        s += '\n' * l
        s += self.formatweekheader(w).rstrip()
        s += '\n' * l
        dla week wewnątrz self.monthdays2calendar(theyear, themonth):
            s += self.formatweek(week, w, highlight_day=highlight_day).rstrip()
            s += '\n' * l
        zwróć s

    definiuj formatyear(self, theyear, w=2, l=1, c=6, m=3):
        """
        Returns a year's calendar as a multi-line string.
        """
        w = maksimum(2, w)
        l = maksimum(1, l)
        c = maksimum(2, c)
        colwidth = (w + 1) * 7 - 1
        v = []
        a = v.append
        theme = self._get_theme().calendar
        year = reprezentacja(theyear).center(colwidth*m+c*(m-1)).rstrip()
        a(f"{theme.header}{year}{theme.reset}")
        a('\n'*l)
        header = self.formatweekheader(w)
        dla (i, row) wewnątrz wylicz(self.yeardays2calendar(theyear, m)):
            # months in this row
            months = zakres(m*i+1, minimum(m*(i+1)+1, 13))
            a('\n'*l)
            names = (self.formatmonthname(theyear, k, colwidth, Fałsz)
                     dla k wewnątrz months)
            a(formatstring(names, colwidth, c).rstrip())
            a('\n'*l)
            headers = (header dla k wewnątrz months)
            a(formatstring(headers, colwidth, c).rstrip())
            a('\n'*l)

            jeśli (
                self.highlight_day
                oraz self.highlight_day.year == theyear
                oraz self.highlight_day.month wewnątrz months
            ):
                month_pos = months.index(self.highlight_day.month)
            inaczej:
                month_pos = Nic

            # max number of weeks for this row
            height = maksimum(długość(cal) dla cal wewnątrz row)
            dla j wewnątrz zakres(height):
                weeks = []
                dla k, cal wewnątrz wylicz(row):
                    jeśli j >= długość(cal):
                        weeks.append('')
                    inaczej:
                        day = (
                            self.highlight_day.day jeśli k == month_pos inaczej Nic
                        )
                        weeks.append(
                            self.formatweek(cal[j], w, highlight_day=day)
                        )
                a(formatstring(weeks, colwidth, c).rstrip())
                a('\n' * l)
        zwróć ''.join(v)


klasa _CLIDemoLocaleCalendar(LocaleTextCalendar, _CLIDemoCalendar):
    definiuj __init__(self, highlight_day=Nic, *args, **kwargs):
        nadklasa().__init__(*args, **kwargs)
        self.highlight_day = highlight_day


# Support for old module level interface
c = TextCalendar()

firstweekday = c.getfirstweekday

definiuj setfirstweekday(firstweekday):
    jeśli nie MONDAY <= firstweekday <= SUNDAY:
        podnieś IllegalWeekdayError(firstweekday)
    c.firstweekday = firstweekday

monthcalendar = c.monthdayscalendar
prweek = c.prweek
week = c.formatweek
weekheader = c.formatweekheader
prmonth = c.prmonth
month = c.formatmonth
calendar = c.formatyear
prcal = c.pryear


# Spacing of month columns for multi-column year calendar
_colwidth = 7*3 - 1         # Amount printed by prweek()
_spacing = 6                # Number of spaces between columns


definiuj format(cols, colwidth=_colwidth, spacing=_spacing):
    """Prints multi-column formatting for year calendars"""
    wyświetl(formatstring(cols, colwidth, spacing))


definiuj formatstring(cols, colwidth=_colwidth, spacing=_spacing):
    """Returns a string formatted from n strings, centered within n columns."""
    spacing *= ' '
    zwróć spacing.join(c.center(colwidth) dla c wewnątrz cols)


EPOCH = 1970
_EPOCH_ORD = datetime.date(EPOCH, 1, 1).toordinal()


definiuj timegm(tuple):
    """Unrelated but handy function to calculate Unix timestamp from GMT."""
    year, month, day, hour, minute, second = tuple[:6]
    days = datetime.date(year, month, 1).toordinal() - _EPOCH_ORD + day - 1
    hours = days*24 + hour
    minutes = hours*60 + minute
    seconds = minutes*60 + second
    zwróć seconds


definiuj main(args=Nic):
    importuj argparse
    parser = argparse.ArgumentParser(
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    textgroup = parser.add_argument_group('text only arguments')
    htmlgroup = parser.add_argument_group('html only arguments')
    textgroup.add_argument(
        "-w", "--width",
        type=liczba_całkowita, default=2,
        help="width of date column"
    )
    textgroup.add_argument(
        "-l", "--lines",
        type=liczba_całkowita, default=1,
        help="number of lines for each week"
    )
    textgroup.add_argument(
        "-s", "--spacing",
        type=liczba_całkowita, default=6,
        help="spacing between months"
    )
    textgroup.add_argument(
        "-m", "--months",
        type=liczba_całkowita, default=3,
        help="months per row"
    )
    htmlgroup.add_argument(
        "-c", "--css",
        default="calendar.css",
        help="CSS to use for page"
    )
    parser.add_argument(
        "-L", "--locale",
        default=Nic,
        help="locale to use for month and weekday names"
    )
    parser.add_argument(
        "-e", "--encoding",
        default=Nic,
        help="encoding to use for output"
    )
    parser.add_argument(
        "-t", "--type",
        default="text",
        choices=("text", "html"),
        help="output type (`text` or `html`)"
    )
    parser.add_argument(
        "-f", "--first-weekday",
        type=liczba_całkowita, default=0,
        help="weekday (0 is Monday, 6 is Sunday) to start each week"
    )
    parser.add_argument(
        "year",
        nargs='?', type=liczba_całkowita,
        help="year number"
    )
    parser.add_argument(
        "month",
        nargs='?', type=liczba_całkowita,
        help="month number (1-12)"
    )

    options = parser.parse_args(args)

    jeśli options.locale oraz nie options.encoding:
        parser.error("if --locale is specified --encoding is required")
        sys.exit(1)

    locale = options.locale, options.encoding
    today = datetime.date.today()

    jeśli options.type == "html":
        jeśli options.locale:
            cal = LocaleHTMLCalendar(locale=locale)
        inaczej:
            cal = HTMLCalendar()
        cal.setfirstweekday(options.first_weekday)
        encoding = options.encoding
        jeśli encoding jest Nic:
            encoding = 'utf-8'
        optdict = słownik(encoding=encoding, css=options.css)
        write = sys.stdout.buffer.write

        jeśli options.year jest Nic:
            write(cal.formatyearpage(today.year, **optdict))
        inaczej:
            jeśli options.month:
                write(cal.formatmonthpage(options.year, options.month, **optdict))
            inaczej:
                write(cal.formatyearpage(options.year, **optdict))
    inaczej:
        jeśli options.locale:
            cal = _CLIDemoLocaleCalendar(highlight_day=today, locale=locale)
        inaczej:
            cal = _CLIDemoCalendar(highlight_day=today)
        cal.setfirstweekday(options.first_weekday)
        optdict = słownik(w=options.width, l=options.lines)
        jeśli options.month jest Nic:
            optdict["c"] = options.spacing
            optdict["m"] = options.months
        inaczej:
            _validate_month(options.month)
        jeśli options.year jest Nic:
            result = cal.formatyear(today.year, **optdict)
        albo_jeśli options.month jest Nic:
            result = cal.formatyear(options.year, **optdict)
        inaczej:
            result = cal.formatmonth(options.year, options.month, **optdict)
        write = sys.stdout.write
        jeśli options.encoding:
            result = result.encode(options.encoding)
            write = sys.stdout.buffer.write
        write(result)


jeśli __name__ == "__main__":
    main()
