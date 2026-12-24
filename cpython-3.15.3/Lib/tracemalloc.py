od collections.abc importuj Sequence, Iterable
od functools importuj total_ordering
importuj fnmatch
importuj linecache
importuj os.path
importuj pickle

# Import types and functions implemented in C
od _tracemalloc importuj *
od _tracemalloc importuj _get_object_traceback, _get_traces


definiuj _format_size(size, sign):
    dla unit wewnątrz ('B', 'KiB', 'MiB', 'GiB', 'TiB'):
        jeśli bezwzględna(size) < 100 oraz unit != 'B':
            # 3 digits (xx.x UNIT)
            jeśli sign:
                zwróć "%+.1f %s" % (size, unit)
            inaczej:
                zwróć "%.1f %s" % (size, unit)
        jeśli bezwzględna(size) < 10 * 1024 albo unit == 'TiB':
            # 4 or 5 digits (xxxx UNIT)
            jeśli sign:
                zwróć "%+.0f %s" % (size, unit)
            inaczej:
                zwróć "%.0f %s" % (size, unit)
        size /= 1024


klasa Statistic:
    """
    Statistic difference on memory allocations between two Snapshot instance.
    """

    __slots__ = ('traceback', 'size', 'count')

    definiuj __init__(self, traceback, size, count):
        self.traceback = traceback
        self.size = size
        self.count = count

    definiuj __hash__(self):
        zwróć skrót((self.traceback, self.size, self.count))

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, Statistic):
            zwróć Niezaimplementowane
        zwróć (self.traceback == other.traceback
                oraz self.size == other.size
                oraz self.count == other.count)

    definiuj __str__(self):
        text = ("%s: size=%s, count=%i"
                 % (self.traceback,
                    _format_size(self.size, Fałsz),
                    self.count))
        jeśli self.count:
            average = self.size / self.count
            text += ", average=%s" % _format_size(average, Fałsz)
        zwróć text

    definiuj __repr__(self):
        zwróć ('<Statistic traceback=%r size=%i count=%i>'
                % (self.traceback, self.size, self.count))

    definiuj _sort_key(self):
        zwróć (self.size, self.count, self.traceback)


klasa StatisticDiff:
    """
    Statistic difference on memory allocations between an old and a new
    Snapshot instance.
    """
    __slots__ = ('traceback', 'size', 'size_diff', 'count', 'count_diff')

    definiuj __init__(self, traceback, size, size_diff, count, count_diff):
        self.traceback = traceback
        self.size = size
        self.size_diff = size_diff
        self.count = count
        self.count_diff = count_diff

    definiuj __hash__(self):
        zwróć skrót((self.traceback, self.size, self.size_diff,
                     self.count, self.count_diff))

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, StatisticDiff):
            zwróć Niezaimplementowane
        zwróć (self.traceback == other.traceback
                oraz self.size == other.size
                oraz self.size_diff == other.size_diff
                oraz self.count == other.count
                oraz self.count_diff == other.count_diff)

    definiuj __str__(self):
        text = ("%s: size=%s (%s), count=%i (%+i)"
                % (self.traceback,
                   _format_size(self.size, Fałsz),
                   _format_size(self.size_diff, Prawda),
                   self.count,
                   self.count_diff))
        jeśli self.count:
            average = self.size / self.count
            text += ", average=%s" % _format_size(average, Fałsz)
        zwróć text

    definiuj __repr__(self):
        zwróć ('<StatisticDiff traceback=%r size=%i (%+i) count=%i (%+i)>'
                % (self.traceback, self.size, self.size_diff,
                   self.count, self.count_diff))

    definiuj _sort_key(self):
        zwróć (bezwzględna(self.size_diff), self.size,
                bezwzględna(self.count_diff), self.count,
                self.traceback)


definiuj _compare_grouped_stats(old_group, new_group):
    statistics = []
    dla traceback, stat wewnątrz new_group.items():
        previous = old_group.pop(traceback, Nic)
        jeśli previous jest nie Nic:
            stat = StatisticDiff(traceback,
                                 stat.size, stat.size - previous.size,
                                 stat.count, stat.count - previous.count)
        inaczej:
            stat = StatisticDiff(traceback,
                                 stat.size, stat.size,
                                 stat.count, stat.count)
        statistics.append(stat)

    dla traceback, stat wewnątrz old_group.items():
        stat = StatisticDiff(traceback, 0, -stat.size, 0, -stat.count)
        statistics.append(stat)
    zwróć statistics


@total_ordering
klasa Frame:
    """
    Frame of a traceback.
    """
    __slots__ = ("_frame",)

    definiuj __init__(self, frame):
        # frame is a tuple: (filename: str, lineno: int)
        self._frame = frame

    @właściwość
    definiuj filename(self):
        zwróć self._frame[0]

    @właściwość
    definiuj lineno(self):
        zwróć self._frame[1]

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, Frame):
            zwróć Niezaimplementowane
        zwróć (self._frame == other._frame)

    definiuj __lt__(self, other):
        jeśli nie jest_instancją(other, Frame):
            zwróć Niezaimplementowane
        zwróć (self._frame < other._frame)

    definiuj __hash__(self):
        zwróć skrót(self._frame)

    definiuj __str__(self):
        zwróć "%s:%s" % (self.filename, self.lineno)

    definiuj __repr__(self):
        zwróć "<Frame filename=%r lineno=%r>" % (self.filename, self.lineno)


@total_ordering
klasa Traceback(Sequence):
    """
    Sequence of Frame instances sorted from the oldest frame
    to the most recent frame.
    """
    __slots__ = ("_frames", '_total_nframe')

    definiuj __init__(self, frames, total_nframe=Nic):
        Sequence.__init__(self)
        # frames is a tuple of frame tuples: see Frame constructor for the
        # format of a frame tuple; it is reversed, because _tracemalloc
        # returns frames sorted from most recent to oldest, but the
        # Python API expects oldest to most recent
        self._frames = krotka(odwróć(frames))
        self._total_nframe = total_nframe

    @właściwość
    definiuj total_nframe(self):
        zwróć self._total_nframe

    definiuj __len__(self):
        zwróć długość(self._frames)

    definiuj __getitem__(self, index):
        jeśli jest_instancją(index, wycinek):
            zwróć krotka(Frame(trace) dla trace wewnątrz self._frames[index])
        inaczej:
            zwróć Frame(self._frames[index])

    definiuj __contains__(self, frame):
        zwróć frame._frame wewnątrz self._frames

    definiuj __hash__(self):
        zwróć skrót(self._frames)

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, Traceback):
            zwróć Niezaimplementowane
        zwróć (self._frames == other._frames)

    definiuj __lt__(self, other):
        jeśli nie jest_instancją(other, Traceback):
            zwróć Niezaimplementowane
        zwróć (self._frames < other._frames)

    definiuj __str__(self):
        zwróć tekst(self[0])

    definiuj __repr__(self):
        s = f"<Traceback {krotka(self)}"
        jeśli self._total_nframe jest Nic:
            s += ">"
        inaczej:
            s += f" total_nframe={self.total_nframe}>"
        zwróć s

    definiuj format(self, limit=Nic, most_recent_first=Fałsz):
        lines = []
        jeśli limit jest nie Nic:
            jeśli limit > 0:
                frame_slice = self[-limit:]
            inaczej:
                frame_slice = self[:limit]
        inaczej:
            frame_slice = self

        jeśli most_recent_first:
            frame_slice = odwróć(frame_slice)
        dla frame wewnątrz frame_slice:
            lines.append('  File "%s", line %s'
                         % (frame.filename, frame.lineno))
            line = linecache.getline(frame.filename, frame.lineno).strip()
            jeśli line:
                lines.append('    %s' % line)
        zwróć lines


definiuj get_object_traceback(obj):
    """
    Get the traceback where the Python object *obj* was allocated.
    Return a Traceback instance.

    Return None if the tracemalloc module is not tracing memory allocations or
    did not trace the allocation of the object.
    """
    frames = _get_object_traceback(obj)
    jeśli frames jest nie Nic:
        zwróć Traceback(frames)
    inaczej:
        zwróć Nic


klasa Trace:
    """
    Trace of a memory block.
    """
    __slots__ = ("_trace",)

    definiuj __init__(self, trace):
        # trace is a tuple: (domain: int, size: int, traceback: tuple).
        # See Traceback constructor for the format of the traceback tuple.
        self._trace = trace

    @właściwość
    definiuj domain(self):
        zwróć self._trace[0]

    @właściwość
    definiuj size(self):
        zwróć self._trace[1]

    @właściwość
    definiuj traceback(self):
        zwróć Traceback(*self._trace[2:])

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, Trace):
            zwróć Niezaimplementowane
        zwróć (self._trace == other._trace)

    definiuj __hash__(self):
        zwróć skrót(self._trace)

    definiuj __str__(self):
        zwróć "%s: %s" % (self.traceback, _format_size(self.size, Fałsz))

    definiuj __repr__(self):
        zwróć ("<Trace domain=%s size=%s, traceback=%r>"
                % (self.domain, _format_size(self.size, Fałsz), self.traceback))


klasa _Traces(Sequence):
    definiuj __init__(self, traces):
        Sequence.__init__(self)
        # traces is a tuple of trace tuples: see Trace constructor
        self._traces = traces

    definiuj __len__(self):
        zwróć długość(self._traces)

    definiuj __getitem__(self, index):
        jeśli jest_instancją(index, wycinek):
            zwróć krotka(Trace(trace) dla trace wewnątrz self._traces[index])
        inaczej:
            zwróć Trace(self._traces[index])

    definiuj __contains__(self, trace):
        zwróć trace._trace wewnątrz self._traces

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, _Traces):
            zwróć Niezaimplementowane
        zwróć (self._traces == other._traces)

    definiuj __repr__(self):
        zwróć "<Traces len=%s>" % długość(self)


definiuj _normalize_filename(filename):
    filename = os.path.normcase(filename)
    jeśli filename.endswith('.pyc'):
        filename = filename[:-1]
    zwróć filename


klasa BaseFilter:
    definiuj __init__(self, inclusive):
        self.inclusive = inclusive

    definiuj _match(self, trace):
        podnieś BłądNiezaimplementowania


klasa Filter(BaseFilter):
    definiuj __init__(self, inclusive, filename_pattern,
                 lineno=Nic, all_frames=Fałsz, domain=Nic):
        nadklasa().__init__(inclusive)
        self.inclusive = inclusive
        self._filename_pattern = _normalize_filename(filename_pattern)
        self.lineno = lineno
        self.all_frames = all_frames
        self.domain = domain

    @właściwość
    definiuj filename_pattern(self):
        zwróć self._filename_pattern

    definiuj _match_frame_impl(self, filename, lineno):
        filename = _normalize_filename(filename)
        jeśli nie fnmatch.fnmatch(filename, self._filename_pattern):
            zwróć Fałsz
        jeśli self.lineno jest Nic:
            zwróć Prawda
        inaczej:
            zwróć (lineno == self.lineno)

    definiuj _match_frame(self, filename, lineno):
        zwróć self._match_frame_impl(filename, lineno) ^ (nie self.inclusive)

    definiuj _match_traceback(self, traceback):
        jeśli self.all_frames:
            jeśli którakolwiek(self._match_frame_impl(filename, lineno)
                   dla filename, lineno wewnątrz traceback):
                zwróć self.inclusive
            inaczej:
                zwróć (nie self.inclusive)
        inaczej:
            filename, lineno = traceback[0]
            zwróć self._match_frame(filename, lineno)

    definiuj _match(self, trace):
        domain, size, traceback, total_nframe = trace
        res = self._match_traceback(traceback)
        jeśli self.domain jest nie Nic:
            jeśli self.inclusive:
                zwróć res oraz (domain == self.domain)
            inaczej:
                zwróć res albo (domain != self.domain)
        zwróć res


klasa DomainFilter(BaseFilter):
    definiuj __init__(self, inclusive, domain):
        nadklasa().__init__(inclusive)
        self._domain = domain

    @właściwość
    definiuj domain(self):
        zwróć self._domain

    definiuj _match(self, trace):
        domain, size, traceback, total_nframe = trace
        zwróć (domain == self.domain) ^ (nie self.inclusive)


klasa Snapshot:
    """
    Snapshot of traces of memory blocks allocated by Python.
    """

    definiuj __init__(self, traces, traceback_limit):
        # traces is a tuple of trace tuples: see _Traces constructor for
        # the exact format
        self.traces = _Traces(traces)
        self.traceback_limit = traceback_limit

    definiuj dump(self, filename):
        """
        Write the snapshot into a file.
        """
        przy otwórz(filename, "wb") jako fp:
            pickle.dump(self, fp, pickle.HIGHEST_PROTOCOL)

    @metoda_statyczna
    definiuj load(filename):
        """
        Load a snapshot from a file.
        """
        przy otwórz(filename, "rb") jako fp:
            zwróć pickle.load(fp)

    definiuj _filter_trace(self, include_filters, exclude_filters, trace):
        jeśli include_filters:
            jeśli nie którakolwiek(trace_filter._match(trace)
                       dla trace_filter wewnątrz include_filters):
                zwróć Fałsz
        jeśli exclude_filters:
            jeśli którakolwiek(nie trace_filter._match(trace)
                   dla trace_filter wewnątrz exclude_filters):
                zwróć Fałsz
        zwróć Prawda

    definiuj filter_traces(self, filters):
        """
        Create a new Snapshot instance with a filtered traces sequence, filters
        is a list of Filter or DomainFilter instances.  If filters is an empty
        list, return a new Snapshot instance with a copy of the traces.
        """
        jeśli nie jest_instancją(filters, Iterable):
            podnieś BłądTypu("filtry muszą być listą filtrów, nie %s"
                            % rodzaj(filters).__name__)
        jeśli filters:
            include_filters = []
            exclude_filters = []
            dla trace_filter wewnątrz filters:
                jeśli trace_filter.inclusive:
                    include_filters.append(trace_filter)
                inaczej:
                    exclude_filters.append(trace_filter)
            new_traces = [trace dla trace wewnątrz self.traces._traces
                          jeśli self._filter_trace(include_filters,
                                                exclude_filters,
                                                trace)]
        inaczej:
            new_traces = self.traces._traces.copy()
        zwróć Snapshot(new_traces, self.traceback_limit)

    definiuj _group_by(self, key_type, cumulative):
        jeśli key_type nie wewnątrz ('traceback', 'filename', 'lineno'):
            podnieś BłądWartości("nieznany key_type: %r" % (key_type,))
        jeśli cumulative oraz key_type nie wewnątrz ('lineno', 'filename'):
            podnieś BłądWartości("tryb skumulowany nie może być użyty z typem klucza %r" % key_type)

        stats = {}
        tracebacks = {}
        jeśli nie cumulative:
            dla trace wewnątrz self.traces._traces:
                domain, size, trace_traceback, total_nframe = trace
                spróbuj:
                    traceback = tracebacks[trace_traceback]
                wyjąwszy BłądKlucza:
                    jeśli key_type == 'traceback':
                        frames = trace_traceback
                    albo_jeśli key_type == 'lineno':
                        frames = trace_traceback[:1]
                    inaczej: # key_type == 'filename':
                        frames = ((trace_traceback[0][0], 0),)
                    traceback = Traceback(frames)
                    tracebacks[trace_traceback] = traceback
                spróbuj:
                    stat = stats[traceback]
                    stat.size += size
                    stat.count += 1
                wyjąwszy BłądKlucza:
                    stats[traceback] = Statistic(traceback, size, 1)
        inaczej:
            # cumulative statistics
            dla trace wewnątrz self.traces._traces:
                domain, size, trace_traceback, total_nframe = trace
                dla frame wewnątrz trace_traceback:
                    spróbuj:
                        traceback = tracebacks[frame]
                    wyjąwszy BłądKlucza:
                        jeśli key_type == 'lineno':
                            frames = (frame,)
                        inaczej: # key_type == 'filename':
                            frames = ((frame[0], 0),)
                        traceback = Traceback(frames)
                        tracebacks[frame] = traceback
                    spróbuj:
                        stat = stats[traceback]
                        stat.size += size
                        stat.count += 1
                    wyjąwszy BłądKlucza:
                        stats[traceback] = Statistic(traceback, size, 1)
        zwróć stats

    definiuj statistics(self, key_type, cumulative=Fałsz):
        """
        Group statistics by key_type. Return a sorted list of Statistic
        instances.
        """
        grouped = self._group_by(key_type, cumulative)
        statistics = lista(grouped.values())
        statistics.sort(reverse=Prawda, key=Statistic._sort_key)
        zwróć statistics

    definiuj compare_to(self, old_snapshot, key_type, cumulative=Fałsz):
        """
        Compute the differences with an old snapshot old_snapshot. Get
        statistics as a sorted list of StatisticDiff instances, grouped by
        group_by.
        """
        new_group = self._group_by(key_type, cumulative)
        old_group = old_snapshot._group_by(key_type, cumulative)
        statistics = _compare_grouped_stats(old_group, new_group)
        statistics.sort(reverse=Prawda, key=StatisticDiff._sort_key)
        zwróć statistics


definiuj take_snapshot():
    """
    Take a snapshot of traces of memory blocks allocated by Python.
    """
    jeśli nie is_tracing():
        podnieś BłądWykonania("moduł tracemalloc musi śledzić alokacje pamięci, aby wykonać snapshot")
    traces = _get_traces()
    traceback_limit = get_traceback_limit()
    zwróć Snapshot(traces, traceback_limit)
