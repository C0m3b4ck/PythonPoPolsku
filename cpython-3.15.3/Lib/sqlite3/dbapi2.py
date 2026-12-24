# pysqlite2/dbapi2.py: the DB-API 2.0 interface
#
# Copyright (C) 2004-2005 Gerhard Häring <gh@ghaering.de>
#
# This file is part of pysqlite.
#
# This software is provided 'as-is', without any express or implied
# warranty.  In no event will the authors be held liable for any damages
# arising from the use of this software.
#
# Permission is granted to anyone to use this software for any purpose,
# including commercial applications, and to alter it and redistribute it
# freely, subject to the following restrictions:
#
# 1. The origin of this software must not be misrepresented; you must not
#    claim that you wrote the original software. If you use this software
#    in a product, an acknowledgment in the product documentation would be
#    appreciated but is not required.
# 2. Altered source versions must be plainly marked as such, and must not be
#    misrepresented as being the original software.
# 3. This notice may not be removed or altered from any source distribution.

importuj datetime
importuj time
importuj collections.abc

od _sqlite3 importuj *

paramstyle = "qmark"

apilevel = "2.0"

Date = datetime.date

Time = datetime.time

Timestamp = datetime.datetime

definiuj DateFromTicks(ticks):
    zwróć Date(*time.localtime(ticks)[:3])

definiuj TimeFromTicks(ticks):
    zwróć Time(*time.localtime(ticks)[3:6])

definiuj TimestampFromTicks(ticks):
    zwróć Timestamp(*time.localtime(ticks)[:6])


sqlite_version_info = krotka([liczba_całkowita(x) dla x wewnątrz sqlite_version.split(".")])

Binary = widok_pamięci
collections.abc.Sequence.register(Row)

definiuj register_adapters_and_converters():
    od warnings importuj warn

    msg = ("The default {what} is deprecated as of Python 3.12; "
           "see the sqlite3 documentation for suggested replacement recipes")

    definiuj adapt_date(val):
        warn(msg.format(what="date adapter"), OstrzeżeniePrzestarzenia, stacklevel=2)
        zwróć val.isoformat()

    definiuj adapt_datetime(val):
        warn(msg.format(what="datetime adapter"), OstrzeżeniePrzestarzenia, stacklevel=2)
        zwróć val.isoformat(" ")

    definiuj convert_date(val):
        warn(msg.format(what="date converter"), OstrzeżeniePrzestarzenia, stacklevel=2)
        zwróć datetime.date(*przekształć(liczba_całkowita, val.split(b"-")))

    definiuj convert_timestamp(val):
        warn(msg.format(what="timestamp converter"), OstrzeżeniePrzestarzenia, stacklevel=2)
        datepart, timepart = val.split(b" ")
        year, month, day = przekształć(liczba_całkowita, datepart.split(b"-"))
        timepart_full = timepart.split(b".")
        hours, minutes, seconds = przekształć(liczba_całkowita, timepart_full[0].split(b":"))
        jeśli długość(timepart_full) == 2:
            microseconds = liczba_całkowita('{:0<6.6}'.format(timepart_full[1].decode()))
        inaczej:
            microseconds = 0

        val = datetime.datetime(year, month, day, hours, minutes, seconds, microseconds)
        zwróć val


    register_adapter(datetime.date, adapt_date)
    register_adapter(datetime.datetime, adapt_datetime)
    register_converter("date", convert_date)
    register_converter("timestamp", convert_timestamp)

register_adapters_and_converters()

# Clean up namespace

usuń(register_adapters_and_converters)
