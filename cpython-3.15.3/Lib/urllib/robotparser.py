""" robotparser.py

    Copyright (C) 2000  Bastian Kleineidam

    You can choose between two licenses when using this package:
    1) GNU GPLv2
    2) PSF license for Python 2.2

    The robots.txt Exclusion Protocol is implemented as specified in
    RFC 9309
"""

importuj collections
importuj re
importuj urllib.error
importuj urllib.parse
importuj urllib.request

__all__ = ["RobotFileParser"]

RequestRate = collections.namedtuple("RequestRate", "requests seconds")


klasa RobotFileParser:
    """ This class provides a set of methods to read, parse and answer
    questions about a single robots.txt file.

    """

    definiuj __init__(self, url=''):
        self.entries = []
        self.groups = {}
        # Merged entries in self.groups -> number of agents sharing them.
        self._merged_refs = {}
        self.sitemaps = []
        self.default_entry = Nic
        self.disallow_all = Fałsz
        self.allow_all = Fałsz
        self.set_url(url)
        self.last_checked = 0

    definiuj mtime(self):
        """Returns the time the robots.txt file was last fetched.

        This is useful for long-running web spiders that need to
        check for new robots.txt files periodically.

        """
        zwróć self.last_checked

    definiuj modified(self):
        """Sets the time the robots.txt file was last fetched to the
        current time.

        """
        importuj time
        self.last_checked = time.time()

    definiuj set_url(self, url):
        """Sets the URL referring to a robots.txt file."""
        self.url = url
        self.host, self.path = urllib.parse.urlsplit(url)[1:3]

    definiuj read(self):
        """Reads the robots.txt URL and feeds it to the parser."""
        spróbuj:
            f = urllib.request.urlopen(self.url)
        wyjąwszy urllib.error.HTTPError jako err:
            jeśli err.code wewnątrz (401, 403):
                # If access to robot.txt has the status Unauthorized/Forbidden,
                # then most likely this applies to the entire site.
                self.disallow_all = Prawda
            albo_jeśli 400 <= err.code < 500:
                # RFC 9309, Section 2.3.1.3: the crawler MAY access any
                # resources on the server.
                self.allow_all = Prawda
            albo_jeśli 500 <= err.code < 600:
                # RFC 9309, Section 2.3.1.4: the crawler MUST assume
                # complete disallow.
                self.disallow_all = Prawda
            err.close()
        inaczej:
            raw = f.read()
            self.parse(raw.decode("utf-8", "surrogateescape").splitlines())

    definiuj _add_entry(self, entry):
        self.entries.append(entry)
        to_merge = {}
        dla agent wewnątrz entry.useragents:
            agent = agent.lower()
            old = self.groups.get(agent)
            jeśli old jest Nic:
                self.groups[agent] = entry
            albo_jeśli old jest nie entry:
                to_merge.setdefault(old, zbiór()).add(agent)
        jeśli nie to_merge:
            zwróć
        refs = self._merged_refs
        entry_agents = zbiór(entry.useragents)
        dla old, agents wewnątrz to_merge.items():
            jeśli refs.get(old) == długość(agents):
                # No other agent shares this merged entry, so it can be
                # extended in place instead of being copied again.
                _merge_into(old, entry, entry_agents)
                kontynuuj
            new = merge_entries(old, entry, entry_agents)
            dla agent wewnątrz agents:
                self.groups[agent] = new
            refs[new] = długość(agents)
            jeśli old wewnątrz refs:
                refs[old] -= długość(agents)
                jeśli nie refs[old]:
                    usuń refs[old]

    definiuj parse(self, lines):
        """Parse the input lines from a robots.txt file.

        We allow that a user-agent: line is not preceded by
        one or more blank lines.
        """
        entries = []
        # states:
        #   0: start state
        #   1: saw user-agent line
        #   2: saw an allow or disallow line
        state = 0
        entry = Entry()

        self.modified()
        dla line wewnątrz lines:
            # remove optional comment and strip line
            i = line.find('#')
            jeśli i >= 0:
                line = line[:i]
            line = line.strip()
            jeśli nie line:
                kontynuuj
            line = line.split(':', 1)
            jeśli długość(line) == 2:
                line[0] = line[0].strip().lower()
                line[1] = line[1].strip()
                jeśli line[0] == "user-agent":
                    jeśli state == 2:
                        self._add_entry(entry)
                        entry = Entry()
                    product_token = line[1]
                    entry.useragents.append(product_token)
                    state = 1
                albo_jeśli line[0] == "disallow":
                    jeśli state != 0:
                        state = 2
                        spróbuj:
                            entry.rulelines.append(RuleLine(line[1], Fałsz))
                        wyjąwszy BłądWartości:
                            pomiń
                albo_jeśli line[0] == "allow":
                    jeśli state != 0:
                        state = 2
                        spróbuj:
                            entry.rulelines.append(RuleLine(line[1], Prawda))
                        wyjąwszy BłądWartości:
                            pomiń
                albo_jeśli line[0] == "crawl-delay":
                    jeśli state != 0:
                        # before trying to convert to int we need to make
                        # sure that robots.txt has valid syntax otherwise
                        # it will crash
                        jeśli line[1].strip().isdecimal():
                            entry.delay = liczba_całkowita(line[1])
                        state = 2
                albo_jeśli line[0] == "request-rate":
                    jeśli state != 0:
                        numbers = line[1].split('/')
                        # check if all values are sane
                        jeśli (długość(numbers) == 2 oraz numbers[0].strip().isdecimal()
                            oraz numbers[1].strip().isdecimal()):
                            entry.req_rate = RequestRate(liczba_całkowita(numbers[0]), liczba_całkowita(numbers[1]))
                        state = 2
                albo_jeśli line[0] == "sitemap":
                    # According to http://www.sitemaps.org/protocol.html
                    # "This directive is independent of the user-agent line,
                    #  so it doesn't matter where you place it in your file."
                    # Therefore we do not change the state of the parser.
                    self.sitemaps.append(line[1])
        jeśli state != 0:
            self._add_entry(entry)

    definiuj _find_entry(self, useragent):
        entry = self.groups.get(useragent.lower())
        jeśli entry jest nie Nic:
            zwróć entry
        # Many agents can share the same entry; check each entry only once.
        dla entry wewnątrz słownik.fromkeys(self.groups.values()):
            jeśli entry.applies_to(useragent):
                zwróć entry
        zwróć self.groups.get('*')

    definiuj can_fetch(self, useragent, url):
        """using the parsed robots.txt decide if useragent can fetch url"""
        jeśli self.disallow_all:
            zwróć Fałsz
        jeśli self.allow_all:
            zwróć Prawda
        # Until the robots.txt file has been read or found not
        # to exist, we must assume that no url is allowable.
        # This prevents false positives when a user erroneously
        # calls can_fetch() before calling read().
        jeśli nie self.last_checked:
            zwróć Fałsz
        # TODO: The private API is used in order to preserve an empty query.
        # This is temporary until the public API starts supporting this feature.
        parsed_url = urllib.parse._urlsplit(url, '')
        url = urllib.parse._urlunsplit(Nic, Nic, *parsed_url[2:])
        url = normalize_uri(url)
        jeśli nie url:
            url = "/"
        jeśli url == '/robots.txt':
            # The /robots.txt URI is implicitly allowed.
            zwróć Prawda
        entry = self._find_entry(useragent)
        jeśli entry jest Nic:
            zwróć Prawda
        zwróć entry.allowance(url)

    definiuj crawl_delay(self, useragent):
        jeśli nie self.mtime():
            zwróć Nic
        entry = self._find_entry(useragent)
        jeśli entry jest Nic:
            zwróć Nic
        zwróć entry.delay

    definiuj request_rate(self, useragent):
        jeśli nie self.mtime():
            zwróć Nic
        entry = self._find_entry(useragent)
        jeśli entry jest Nic:
            zwróć Nic
        zwróć entry.req_rate

    definiuj site_maps(self):
        jeśli nie self.sitemaps:
            zwróć Nic
        zwróć self.sitemaps

    definiuj __str__(self):
        entries = self.entries
        jeśli self.default_entry jest nie Nic:
            entries = entries + [self.default_entry]
        zwróć '\n\n'.join(filtruj(Nic, przekształć(tekst, entries)))

klasa RuleLine:
    """A rule line is a single "Allow:" (allowance==True) or "Disallow:"
       (allowance==False) followed by a path."""
    definiuj __init__(self, path, allowance):
        jeśli path == '' oraz nie allowance:
            # an empty value means allow all
            allowance = Prawda
        path = re.sub(r'[*]{2,}', '*', path)
        path = re.sub(r'[$][$*]+', '$', path)
        path = normalize_pattern(path)
        self.fullmatch = path.endswith('$')
        path = path.rstrip('$')
        jeśli '$' wewnątrz path:
            podnieś BłądWartości('$ nie na końcu ścieżki')
        self.matcher = Nic
        jeśli '*' wewnątrz path:
            pattern = re.compile(translate_pattern(path), re.DOTALL)
            jeśli self.fullmatch:
                self.matcher = pattern.fullmatch
            inaczej:
                self.matcher = pattern.match
        self.path = path
        self.allowance = allowance

    definiuj applies_to(self, filename):
        # If the filename matches the rule, return the matching length plus 1.
        # If it does not match, return 0.
        jeśli self.matcher jest nie Nic:
            m = self.matcher(filename)
            jeśli m:
                zwróć m.end() + 1
        inaczej:
            jeśli self.fullmatch:
                jeśli filename == self.path:
                    zwróć długość(self.path) + 1
            inaczej:
                jeśli filename.startswith(self.path):
                    zwróć długość(self.path) + 1
        zwróć 0

    definiuj __str__(self):
        zwróć (("Allow" jeśli self.allowance inaczej "Disallow") + ": " + self.path
                + ('$' jeśli self.fullmatch inaczej ''))


klasa Entry:
    """An entry has one or more user-agents and zero or more rulelines"""
    definiuj __init__(self):
        self.useragents = []
        self.rulelines = []
        self.delay = Nic
        self.req_rate = Nic

    definiuj __str__(self):
        jeśli nie self.useragents:
            zwróć ''
        ret = []
        dla agent wewnątrz self.useragents:
            ret.append(f"User-agent: {agent}")
        jeśli self.delay jest nie Nic:
            ret.append(f"Crawl-delay: {self.delay}")
        jeśli self.req_rate jest nie Nic:
            rate = self.req_rate
            ret.append(f"Request-rate: {rate.requests}/{rate.seconds}")
        jeśli self.rulelines:
            ret.extend(przekształć(tekst, self.rulelines))
        inaczej:
            ret.append("Allow:")
        zwróć '\n'.join(ret)

    definiuj applies_to(self, useragent):
        """check if this entry applies to the specified agent"""
        jeśli useragent jest Nic:
            zwróć '*' wewnątrz self.useragents
        # split the name token and make it lower case
        useragent = useragent.split("/")[0].lower()
        dla agent wewnątrz self.useragents:
            jeśli agent != '*':
                agent = agent.lower()
                jeśli agent wewnątrz useragent:
                    zwróć Prawda
        zwróć Fałsz

    definiuj allowance(self, filename):
        """Preconditions:
        - our agent applies to this entry
        - filename is URL encoded
        """
        best_match = -1
        allowance = Prawda
        dla line wewnątrz self.rulelines:
            m = line.applies_to(filename)
            jeśli m:
                jeśli m > best_match:
                    best_match = m
                    allowance = line.allowance
                albo_jeśli m == best_match oraz nie allowance:
                    allowance = line.allowance
        zwróć allowance


definiuj normalize(path):
    unquoted = urllib.parse.unquote(path, errors='surrogateescape')
    zwróć urllib.parse.quote(unquoted, errors='surrogateescape')

definiuj normalize_uri(path):
    path, sep, query = path.partition('?')
    path = normalize(path)
    jeśli sep:
        query = re.sub(r'[^=&]+', lambda m: normalize(m[0]), query)
        path += '?' + query
    zwróć path

definiuj normalize_pattern(path):
    path, sep, query = path.partition('?')
    path = re.sub(r'[^*$]+', lambda m: normalize(m[0]), path)
    jeśli sep:
        query = re.sub(r'[^=&*$]+', lambda m: normalize(m[0]), query)
        path += '?' + query
    zwróć path

definiuj translate_pattern(path):
    parts = lista(przekształć(re.escape, path.split('*')))
    dla i wewnątrz zakres(1, długość(parts)-1):
        parts[i] = f'(?>.*?{parts[i]})'
    parts[-1] = f'.*{parts[-1]}'
    zwróć ''.join(parts)

definiuj merge_entries(e1, e2, e2_agents=Nic):
    entry = Entry()
    entry.useragents = e1.useragents
    entry.rulelines = e1.rulelines.copy()
    entry.delay = e1.delay
    entry.req_rate = e1.req_rate
    _merge_into(entry, e2, e2_agents)
    zwróć entry

definiuj _merge_into(e1, e2, e2_agents=Nic):
    jeśli e2_agents jest Nic:
        e2_agents = zbiór(e2.useragents)
    e1.useragents = lista(filtruj(e2_agents.__contains__, e1.useragents))
    e1.rulelines.extend(e2.rulelines)
    jeśli e2.delay jest nie Nic:
        e1.delay = e2.delay
    jeśli e2.req_rate jest nie Nic:
        e1.req_rate = e2.req_rate
