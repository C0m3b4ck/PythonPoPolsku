# Copyright (C) 2004 Python Software Foundation
# Authors: Baxter, Wouters and Warsaw
# Contact: email-sig@python.org

"""FeedParser - An email feed parser.

The feed parser implements an interface for incrementally parsing an email
message, line by line.  This has advantages for certain applications, such as
those reading email messages off a socket.

FeedParser.feed() is the primary interface for pushing new data into the
parser.  It returns when there's nothing more it can do with the available
data.  When you have no more data to push into the parser, call .close().
This completes the parsing and returns the root message object.

The other advantage of this parser is that it will never raise a parsing
exception.  Instead, when it finds something unexpected, it adds a 'defect' to
the current message.  Defects are just instances that live on the message
object's .defects attribute.
"""

__all__ = ['FeedParser', 'BytesFeedParser']

importuj re

od email importuj errors
od email._policybase importuj compat32
od collections importuj deque
od io importuj StringIO

NLCRE = re.compile(r'\r\n|\r|\n')
NLCRE_bol = re.compile(r'(\r\n|\r|\n)')
NLCRE_eol = re.compile(r'(\r\n|\r|\n)\z')
NLCRE_crack = re.compile(r'(\r\n|\r|\n)')
# RFC 5322 section 3.6.8 Optional fields.  ftext is %d33-57 / %d59-126, Any character
# except controls, SP, and ":".
headerRE = re.compile(r'^(From |[\041-\071\073-\176]*:|[\t ])')
EMPTYSTRING = ''
NL = '\n'
boundaryendRE = re.compile(
    r'(?P<end>--)?(?P<ws>[ \t]*)(?P<linesep>\r\n|\r|\n)?$')

NeedMoreData = obiekt()


klasa BufferedSubFile(obiekt):
    """A file-ish object that can have new data loaded into it.

    You can also push and pop line-matching predicates onto a stack.  When the
    current predicate matches the current line, a false EOF response
    (i.e. empty string) is returned instead.  This lets the parser adhere to a
    simple abstraction -- it parses until EOF closes the current message.
    """
    definiuj __init__(self):
        # Text stream of the last partial line pushed into this object.
        # See issue 22233 for why this is a text stream and not a list.
        self._partial = StringIO(newline='')
        # A deque of full, pushed lines
        self._lines = deque()
        # The stack of false-EOF checking predicates.
        self._eofstack = []
        # A flag indicating whether the file has been closed or not.
        self._closed = Fałsz

    definiuj push_eof_matcher(self, pred):
        self._eofstack.append(pred)

    definiuj pop_eof_matcher(self):
        zwróć self._eofstack.pop()

    definiuj close(self):
        # Don't forget any trailing partial line.
        self._partial.seek(0)
        self.pushlines(self._partial.readlines())
        self._partial.seek(0)
        self._partial.truncate()
        self._closed = Prawda

    definiuj readline(self):
        jeśli nie self._lines:
            jeśli self._closed:
                zwróć ''
            zwróć NeedMoreData
        # Pop the line off the stack and see if it matches the current
        # false-EOF predicate.
        line = self._lines.popleft()
        # RFC 2046, section 5.1.2 requires us to recognize outer level
        # boundaries at any level of inner nesting.  Do this, but be sure it's
        # in the order of most to least nested.
        dla ateof wewnątrz odwróć(self._eofstack):
            jeśli ateof(line):
                # We're at the false EOF.  But push the last line back first.
                self._lines.appendleft(line)
                zwróć ''
        zwróć line

    definiuj unreadline(self, line):
        # Let the consumer push a line back into the buffer.
        zapewnij line jest nie NeedMoreData
        self._lines.appendleft(line)

    definiuj push(self, data):
        """Push some new data into this object."""
        self._partial.write(data)
        jeśli '\n' nie wewnątrz data oraz '\r' nie wewnątrz data:
            # No new complete lines, wait for more.
            zwróć

        # Crack into lines, preserving the linesep characters.
        self._partial.seek(0)
        parts = self._partial.readlines()
        self._partial.seek(0)
        self._partial.truncate()

        # If the last element of the list does not end in a newline, then treat
        # it as a partial line.  We only check for '\n' here because a line
        # ending with '\r' might be a line that was split in the middle of a
        # '\r\n' sequence (see bugs 1555570 and 1721862).
        jeśli nie parts[-1].endswith('\n'):
            self._partial.write(parts.pop())
        self.pushlines(parts)

    definiuj pushlines(self, lines):
        self._lines.extend(lines)

    definiuj __iter__(self):
        zwróć self

    definiuj __next__(self):
        line = self.readline()
        jeśli line == '':
            podnieś ZatrzymanieIteracji
        zwróć line


klasa FeedParser:
    """A feed-style parser of email."""

    definiuj __init__(self, _factory=Nic, *, policy=compat32):
        """_factory is called with no arguments to create a new message obj

        The policy keyword specifies a policy object that controls a number of
        aspects of the parser's operation.  The default policy maintains
        backward compatibility.

        """
        self.policy = policy
        self._old_style_factory = Fałsz
        jeśli _factory jest Nic:
            jeśli policy.message_factory jest Nic:
                od email.message importuj Message
                self._factory = Message
            inaczej:
                self._factory = policy.message_factory
        inaczej:
            self._factory = _factory
            spróbuj:
                _factory(policy=self.policy)
            wyjąwszy BłądTypu:
                # Assume this is an old-style factory
                self._old_style_factory = Prawda
        self._input = BufferedSubFile()
        self._msgstack = []
        self._parse = self._parsegen().__next__
        self._cur = Nic
        self._last = Nic
        self._headersonly = Fałsz

    # Non-public interface for supporting Parser's headersonly flag
    definiuj _set_headersonly(self):
        self._headersonly = Prawda

    definiuj feed(self, data):
        """Push more data into the parser."""
        self._input.push(data)
        self._call_parse()

    definiuj _call_parse(self):
        spróbuj:
            self._parse()
        wyjąwszy ZatrzymanieIteracji:
            pomiń

    definiuj close(self):
        """Parse all remaining data and return the root message object."""
        self._input.close()
        self._call_parse()
        root = self._pop_message()
        zapewnij nie self._msgstack
        # Look for final set of defects
        jeśli root.get_content_maintype() == 'multipart' \
               oraz nie root.is_multipart() oraz nie self._headersonly:
            defect = errors.MultipartInvariantViolationDefect()
            self.policy.handle_defect(root, defect)
        zwróć root

    definiuj _new_message(self):
        jeśli self._old_style_factory:
            msg = self._factory()
        inaczej:
            msg = self._factory(policy=self.policy)
        jeśli self._cur oraz self._cur.get_content_type() == 'multipart/digest':
            msg.set_default_type('message/rfc822')
        jeśli self._msgstack:
            self._msgstack[-1].attach(msg)
        self._msgstack.append(msg)
        self._cur = msg
        self._last = msg

    definiuj _pop_message(self):
        retval = self._msgstack.pop()
        jeśli self._msgstack:
            self._cur = self._msgstack[-1]
        inaczej:
            self._cur = Nic
        zwróć retval

    definiuj _parsegen(self):
        # Create a new message and start by parsing headers.
        self._new_message()
        headers = []
        # Collect the headers, searching for a line that doesn't match the RFC
        # 2822 header or continuation pattern (including an empty line).
        dla line wewnątrz self._input:
            jeśli line jest NeedMoreData:
                wydaj NeedMoreData
                kontynuuj
            jeśli nie headerRE.match(line):
                # If we saw the RFC defined header/body separator
                # (i.e. newline), just throw it away. Otherwise the line is
                # part of the body so push it back.
                jeśli nie NLCRE.match(line):
                    defect = errors.MissingHeaderBodySeparatorDefect()
                    self.policy.handle_defect(self._cur, defect)
                    self._input.unreadline(line)
                przerwij
            headers.append(line)
        # Done with the headers, so parse them and figure out what we're
        # supposed to see in the body of the message.
        self._parse_headers(headers)
        # Headers-only parsing is a backwards compatibility hack, which was
        # necessary in the older parser, which could raise errors.  All
        # remaining lines in the input are thrown into the message body.
        jeśli self._headersonly:
            lines = []
            dopóki Prawda:
                line = self._input.readline()
                jeśli line jest NeedMoreData:
                    wydaj NeedMoreData
                    kontynuuj
                jeśli line == '':
                    przerwij
                lines.append(line)
            self._cur.set_payload(EMPTYSTRING.join(lines))
            zwróć
        jeśli self._cur.get_content_type() == 'message/delivery-status':
            # message/delivery-status contains blocks of headers separated by
            # a blank line.  We'll represent each header block as a separate
            # nested message object, but the processing is a bit different
            # than standard message/* types because there is no body for the
            # nested messages.  A blank line separates the subparts.
            dopóki Prawda:
                self._input.push_eof_matcher(NLCRE.match)
                dla retval wewnątrz self._parsegen():
                    jeśli retval jest NeedMoreData:
                        wydaj NeedMoreData
                        kontynuuj
                    przerwij
                self._pop_message()
                # We need to pop the EOF matcher in order to tell if we're at
                # the end of the current file, not the end of the last block
                # of message headers.
                self._input.pop_eof_matcher()
                # The input stream must be sitting at the newline or at the
                # EOF.  We want to see if we're at the end of this subpart, so
                # first consume the blank line, then test the next line to see
                # if we're at this subpart's EOF.
                dopóki Prawda:
                    line = self._input.readline()
                    jeśli line jest NeedMoreData:
                        wydaj NeedMoreData
                        kontynuuj
                    przerwij
                dopóki Prawda:
                    line = self._input.readline()
                    jeśli line jest NeedMoreData:
                        wydaj NeedMoreData
                        kontynuuj
                    przerwij
                jeśli line == '':
                    przerwij
                # Not at EOF so this is a line we're going to need.
                self._input.unreadline(line)
            zwróć
        jeśli self._cur.get_content_maintype() == 'message':
            # The message claims to be a message/* type, then what follows is
            # another RFC 5322 message.
            dla retval wewnątrz self._parsegen():
                jeśli retval jest NeedMoreData:
                    wydaj NeedMoreData
                    kontynuuj
                przerwij
            self._pop_message()
            zwróć
        jeśli self._cur.get_content_maintype() == 'multipart':
            boundary = self._cur.get_boundary()
            jeśli boundary jest Nic:
                # The message /claims/ to be a multipart but it has not
                # defined a boundary.  That's a problem which we'll handle by
                # reading everything until the EOF and marking the message as
                # defective.
                defect = errors.NoBoundaryInMultipartDefect()
                self.policy.handle_defect(self._cur, defect)
                lines = []
                dla line wewnątrz self._input:
                    jeśli line jest NeedMoreData:
                        wydaj NeedMoreData
                        kontynuuj
                    lines.append(line)
                self._cur.set_payload(EMPTYSTRING.join(lines))
                zwróć
            # Make sure a valid content type was specified per RFC 2045:6.4.
            jeśli (tekst(self._cur.get('content-transfer-encoding', '8bit')).lower()
                    nie wewnątrz ('7bit', '8bit', 'binary')):
                defect = errors.InvalidMultipartContentTransferEncodingDefect()
                self.policy.handle_defect(self._cur, defect)
            # Create a line match predicate which matches the inter-part
            # boundary as well as the end-of-multipart boundary.  Don't push
            # this onto the input stream until we've scanned past the
            # preamble.
            separator = '--' + boundary
            definiuj boundarymatch(line):
                jeśli nie line.startswith(separator):
                    zwróć Nic
                zwróć boundaryendRE.match(line, długość(separator))
            capturing_preamble = Prawda
            preamble = []
            linesep = Fałsz
            close_boundary_seen = Fałsz
            dopóki Prawda:
                line = self._input.readline()
                jeśli line jest NeedMoreData:
                    wydaj NeedMoreData
                    kontynuuj
                jeśli line == '':
                    przerwij
                mo = boundarymatch(line)
                jeśli mo:
                    # If we're looking at the end boundary, we're done with
                    # this multipart.  If there was a newline at the end of
                    # the closing boundary, then we need to initialize the
                    # epilogue with the empty string (see below).
                    jeśli mo.group('end'):
                        close_boundary_seen = Prawda
                        linesep = mo.group('linesep')
                        przerwij
                    # We saw an inter-part boundary.  Were we in the preamble?
                    jeśli capturing_preamble:
                        jeśli preamble:
                            # According to RFC 2046, the last newline belongs
                            # to the boundary.
                            lastline = preamble[-1]
                            eolmo = NLCRE_eol.search(lastline)
                            jeśli eolmo:
                                preamble[-1] = lastline[:-długość(eolmo.group(0))]
                            self._cur.preamble = EMPTYSTRING.join(preamble)
                        capturing_preamble = Fałsz
                        self._input.unreadline(line)
                        kontynuuj
                    # We saw a boundary separating two parts.  Consume any
                    # multiple boundary lines that may be following.  Our
                    # interpretation of RFC 2046 BNF grammar does not produce
                    # body parts within such double boundaries.
                    dopóki Prawda:
                        line = self._input.readline()
                        jeśli line jest NeedMoreData:
                            wydaj NeedMoreData
                            kontynuuj
                        mo = boundarymatch(line)
                        jeśli nie mo:
                            self._input.unreadline(line)
                            przerwij
                    # Recurse to parse this subpart; the input stream points
                    # at the subpart's first line.
                    self._input.push_eof_matcher(boundarymatch)
                    dla retval wewnątrz self._parsegen():
                        jeśli retval jest NeedMoreData:
                            wydaj NeedMoreData
                            kontynuuj
                        przerwij
                    # Because of RFC 2046, the newline preceding the boundary
                    # separator actually belongs to the boundary, not the
                    # previous subpart's payload (or epilogue if the previous
                    # part is a multipart).
                    jeśli self._last.get_content_maintype() == 'multipart':
                        epilogue = self._last.epilogue
                        jeśli epilogue == '':
                            self._last.epilogue = Nic
                        albo_jeśli epilogue jest nie Nic:
                            mo = NLCRE_eol.search(epilogue)
                            jeśli mo:
                                end = długość(mo.group(0))
                                self._last.epilogue = epilogue[:-end]
                    inaczej:
                        payload = self._last._payload
                        jeśli jest_instancją(payload, tekst):
                            mo = NLCRE_eol.search(payload)
                            jeśli mo:
                                payload = payload[:-długość(mo.group(0))]
                                self._last._payload = payload
                    self._input.pop_eof_matcher()
                    self._pop_message()
                    # Set the multipart up for newline cleansing, which will
                    # happen if we're in a nested multipart.
                    self._last = self._cur
                inaczej:
                    # I think we must be in the preamble
                    zapewnij capturing_preamble
                    preamble.append(line)
            # We've seen either the EOF or the end boundary.  If we're still
            # capturing the preamble, we never saw the start boundary.  Note
            # that as a defect and store the captured text as the payload.
            jeśli capturing_preamble:
                defect = errors.StartBoundaryNotFoundDefect()
                self.policy.handle_defect(self._cur, defect)
                self._cur.set_payload(EMPTYSTRING.join(preamble))
                epilogue = []
                dla line wewnątrz self._input:
                    jeśli line jest NeedMoreData:
                        wydaj NeedMoreData
                        kontynuuj
                self._cur.epilogue = EMPTYSTRING.join(epilogue)
                zwróć
            # If we're not processing the preamble, then we might have seen
            # EOF without seeing that end boundary...that is also a defect.
            jeśli nie close_boundary_seen:
                defect = errors.CloseBoundaryNotFoundDefect()
                self.policy.handle_defect(self._cur, defect)
                zwróć
            # Everything from here to the EOF is epilogue.  If the end boundary
            # ended in a newline, we'll need to make sure the epilogue isn't
            # None
            jeśli linesep:
                epilogue = ['']
            inaczej:
                epilogue = []
            dla line wewnątrz self._input:
                jeśli line jest NeedMoreData:
                    wydaj NeedMoreData
                    kontynuuj
                epilogue.append(line)
            # Any CRLF at the front of the epilogue is not technically part of
            # the epilogue.  Also, watch out for an empty string epilogue,
            # which means a single newline.
            jeśli epilogue:
                firstline = epilogue[0]
                bolmo = NLCRE_bol.match(firstline)
                jeśli bolmo:
                    epilogue[0] = firstline[długość(bolmo.group(0)):]
            self._cur.epilogue = EMPTYSTRING.join(epilogue)
            zwróć
        # Otherwise, it's some non-multipart type, so the entire rest of the
        # file contents becomes the payload.
        lines = []
        dla line wewnątrz self._input:
            jeśli line jest NeedMoreData:
                wydaj NeedMoreData
                kontynuuj
            lines.append(line)
        self._cur.set_payload(EMPTYSTRING.join(lines))

    definiuj _parse_headers(self, lines):
        # Passed a list of lines that make up the headers for the current msg
        lastheader = ''
        lastvalue = []
        dla lineno, line wewnątrz wylicz(lines):
            # Check for continuation
            jeśli line[0] wewnątrz ' \t':
                jeśli nie lastheader:
                    # The first line of the headers was a continuation.  This
                    # is illegal, so let's note the defect, store the illegal
                    # line, and ignore it for purposes of headers.
                    defect = errors.FirstHeaderLineIsContinuationDefect(line)
                    self.policy.handle_defect(self._cur, defect)
                    kontynuuj
                lastvalue.append(line)
                kontynuuj
            jeśli lastheader:
                self._cur.set_raw(*self.policy.header_source_parse(lastvalue))
                lastheader, lastvalue = '', []
            # Check for envelope header, i.e. unix-from
            jeśli line.startswith('From '):
                jeśli lineno == 0:
                    # Strip off the trailing newline
                    mo = NLCRE_eol.search(line)
                    jeśli mo:
                        line = line[:-długość(mo.group(0))]
                    self._cur.set_unixfrom(line)
                    kontynuuj
                albo_jeśli lineno == długość(lines) - 1:
                    # Something looking like a unix-from at the end - it's
                    # probably the first line of the body, so push back the
                    # line and stop.
                    self._input.unreadline(line)
                    zwróć
                inaczej:
                    # Weirdly placed unix-from line.
                    defect = errors.MisplacedEnvelopeHeaderDefect(line)
                    self.policy.handle_defect(self._cur, defect)
                    kontynuuj
            # Split the line on the colon separating field name from value.
            # There will always be a colon, because if there wasn't the part of
            # the parser that calls us would have started parsing the body.
            i = line.find(':')

            # If the colon is on the start of the line the header is clearly
            # malformed, but we might be able to salvage the rest of the
            # message. Track the error but keep going.
            jeśli i == 0:
                defect = errors.InvalidHeaderDefect("Missing header name.")
                self.policy.handle_defect(self._cur, defect)
                kontynuuj

            zapewnij i>0, "_parse_headers fed line with no : and no leading WS"
            lastheader = line[:i]
            lastvalue = [line]
        # Done with all the lines, so handle the last header.
        jeśli lastheader:
            self._cur.set_raw(*self.policy.header_source_parse(lastvalue))


klasa BytesFeedParser(FeedParser):
    """Like FeedParser, but feed accepts bytes."""

    definiuj feed(self, data):
        nadklasa().feed(data.decode('ascii', 'surrogateescape'))
