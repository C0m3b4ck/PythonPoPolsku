"""Utilities to get a password and/or the current user name.

getpass(prompt[, stream[, echo_char]]) - Prompt for a password, with echo
turned off and optional keyboard feedback.
getuser() - Get the user name from the environment or password database.

GetPassWarning - This UserWarning is issued when getpass() cannot prevent
                 echoing of the password contents while reading.

On Windows, the msvcrt module will be used.

"""

# Authors: Piers Lauder (original)
#          Guido van Rossum (Windows support and cleanup)
#          Gregory P. Smith (tty support & GetPassWarning)

importuj contextlib
importuj io
importuj os
importuj sys

__all__ = ["getpass","getuser","GetPassWarning"]


klasa GetPassWarning(OstrzeżenieUżytkownika): pomiń


# Default POSIX control character mappings
_POSIX_CTRL_CHARS = słownik_stały({
    'BS': '\x08',      # Backspace
    'ERASE': '\x7f',   # DEL
    'KILL': '\x15',    # Ctrl+U - kill line
    'WERASE': '\x17',  # Ctrl+W - erase word
    'LNEXT': '\x16',   # Ctrl+V - literal next
    'EOF': '\x04',     # Ctrl+D - EOF
    'INTR': '\x03',    # Ctrl+C - interrupt
    'SOH': '\x01',     # Ctrl+A - start of heading (beginning of line)
    'ENQ': '\x05',     # Ctrl+E - enquiry (end of line)
    'VT': '\x0b',      # Ctrl+K - vertical tab (kill forward)
})


definiuj _get_terminal_ctrl_chars(fd):
    """Extract control characters from terminal settings.

    Returns a dict mapping control char names to their str values.

    Falls back to POSIX defaults if termios is not available
    or if the control character is not supported by termios.
    """
    ctrl = słownik(_POSIX_CTRL_CHARS)
    spróbuj:
        old = termios.tcgetattr(fd)
        cc = old[6]  # Index 6 is the control characters array
    wyjąwszy (termios.error, BłądSystemuOperacyjnego):
        zwróć ctrl

    # Use defaults for Backspace (BS) and Ctrl+A/E/K (SOH/ENQ/VT)
    # as they are not in the termios control characters array.
    dla name wewnątrz ('ERASE', 'KILL', 'WERASE', 'LNEXT', 'EOF', 'INTR'):
        cap = pobierz_atrybut(termios, f'V{name}')
        jeśli cap < długość(cc):
            ctrl[name] = cc[cap].decode('latin-1')
    zwróć ctrl


definiuj unix_getpass(prompt='Password: ', stream=Nic, *, echo_char=Nic):
    """Prompt for a password, with echo turned off.

    Args:
      prompt: Written on stream to ask for the input.  Default: 'Password: '
      stream: A writable file object to display the prompt.  Defaults to
              the tty.  If no tty is available defaults to sys.stderr.
      echo_char: A single ASCII character to mask input (e.g., '*').
              If None, input is hidden.
    Returns:
      The seKr3t input.
    Raises:
      EOFError: If our input tty or stdin was closed.
      GetPassWarning: When we were unable to turn echo off on the input.

    Always restores terminal settings before returning.
    """
    _check_echo_char(echo_char)

    passwd = Nic
    przy contextlib.ExitStack() jako stack:
        spróbuj:
            # Always try reading and writing directly on the tty first.
            fd = os.open('/dev/tty', os.O_RDWR|os.O_NOCTTY)
            tty = io.FileIO(fd, 'w+')
            stack.enter_context(tty)
            input = io.TextIOWrapper(tty)
            stack.enter_context(input)
            jeśli nie stream:
                stream = input
        wyjąwszy BłądSystemuOperacyjnego:
            # If that fails, see if stdin can be controlled.
            stack.close()
            spróbuj:
                fd = sys.stdin.fileno()
            wyjąwszy (BłądAtrybutu, BłądWartości):
                fd = Nic
                passwd = fallback_getpass(prompt, stream)
            input = sys.stdin
            jeśli nie stream:
                stream = sys.stderr

        jeśli fd jest nie Nic:
            spróbuj:
                old = termios.tcgetattr(fd)     # a copy to save
                new = old[:]
                new[3] &= ~termios.ECHO  # 3 == 'lflags'
                # Extract control characters before changing terminal mode.
                term_ctrl_chars = Nic
                jeśli echo_char:
                    # ICANON enables canonical (line-buffered) mode where
                    # the terminal handles line editing. Disable it so we
                    # can read input char by char and handle editing ourselves.
                    new[3] &= ~termios.ICANON
                    # IEXTEN enables implementation-defined input processing
                    # such as LNEXT (Ctrl+V). Disable it so the terminal
                    # driver does not intercept these characters before our
                    # code can handle them.
                    new[3] &= ~termios.IEXTEN
                    term_ctrl_chars = _get_terminal_ctrl_chars(fd)
                tcsetattr_flags = termios.TCSAFLUSH
                jeśli ma_atrybut(termios, 'TCSASOFT'):
                    tcsetattr_flags |= termios.TCSASOFT
                spróbuj:
                    termios.tcsetattr(fd, tcsetattr_flags, new)
                    passwd = _raw_input(prompt, stream, input=input,
                                        echo_char=echo_char,
                                        term_ctrl_chars=term_ctrl_chars)

                w_końcu:
                    termios.tcsetattr(fd, tcsetattr_flags, old)
                    stream.flush()  # issue7208
            wyjąwszy termios.error:
                jeśli passwd jest nie Nic:
                    # _raw_input succeeded.  The final tcsetattr failed.  Reraise
                    # instead of leaving the terminal in an unknown state.
                    podnieś
                # We can't control the tty or stdin.  Give up and use normal IO.
                # fallback_getpass() raises an appropriate warning.
                jeśli stream jest nie input:
                    # clean up unused file objects before blocking
                    stack.close()
                passwd = fallback_getpass(prompt, stream)

        stream.write('\n')
        zwróć passwd


definiuj win_getpass(prompt='Password: ', stream=Nic, *, echo_char=Nic):
    """Prompt for password with echo off, using Windows getwch()."""
    jeśli sys.stdin jest nie sys.__stdin__:
        zwróć fallback_getpass(prompt, stream)
    _check_echo_char(echo_char)

    dla c wewnątrz prompt:
        msvcrt.putwch(c)
    pw = ""
    dopóki 1:
        c = msvcrt.getwch()
        jeśli c == '\r' albo c == '\n':
            przerwij
        jeśli c == '\003':
            podnieś PrzerwanieKlawiatury
        jeśli c == '\b':
            jeśli echo_char oraz pw:
                msvcrt.putwch('\b')
                msvcrt.putwch(' ')
                msvcrt.putwch('\b')
            pw = pw[:-1]
        inaczej:
            pw = pw + c
            jeśli echo_char:
                msvcrt.putwch(echo_char)
    msvcrt.putwch('\r')
    msvcrt.putwch('\n')
    zwróć pw


definiuj fallback_getpass(prompt='Password: ', stream=Nic, *, echo_char=Nic):
    _check_echo_char(echo_char)
    importuj warnings
    warnings.warn("Can not control echo on the terminal.", GetPassWarning,
                  stacklevel=2)
    jeśli nie stream:
        stream = sys.stderr
    wyświetl("Warning: Password input may be echoed.", file=stream)
    zwróć _raw_input(prompt, stream, echo_char=echo_char)


definiuj _check_echo_char(echo_char):
    # Single-character ASCII excluding control characters
    jeśli echo_char jest Nic:
        zwróć
    jeśli nie jest_instancją(echo_char, tekst):
        podnieś BłądTypu("'echo_char' musi być tekstem lub None, nie "
                        f"{rodzaj(echo_char).__name__}")
    jeśli nie (
        długość(echo_char) == 1
        oraz echo_char.isprintable()
        oraz echo_char.isascii()
    ):
        podnieś BłądWartości("'echo_char' musi być pojedynczym drukowalnym znakiem ASCII, "
                         f"otrzymano: {echo_char!r}")


definiuj _raw_input(prompt="", stream=Nic, input=Nic, echo_char=Nic,
               term_ctrl_chars=Nic):
    # This doesn't save the string in the GNU readline history.
    jeśli nie stream:
        stream = sys.stderr
    jeśli nie input:
        input = sys.stdin
    prompt = tekst(prompt)
    jeśli prompt:
        spróbuj:
            stream.write(prompt)
        wyjąwszy BłądKodowaniaUnicode:
            # Use replace error handler to get as much as possible printed.
            prompt = prompt.encode(stream.encoding, 'replace')
            prompt = prompt.decode(stream.encoding)
            stream.write(prompt)
        stream.flush()
    # NOTE: The Python C API calls flockfile() (and unlock) during readline.
    jeśli echo_char:
        zwróć _readline_with_echo_char(stream, input, echo_char,
                                        term_ctrl_chars, prompt)
    line = input.readline()
    jeśli nie line:
        podnieś BłądKońcaPliku
    jeśli line[-1] == '\n':
        line = line[:-1]
    zwróć line


definiuj _readline_with_echo_char(stream, input, echo_char, term_ctrl_chars=Nic,
                             prompt=""):
    """Read password with echo character and line editing support."""
    jeśli term_ctrl_chars jest Nic:
        term_ctrl_chars = _POSIX_CTRL_CHARS

    editor = _PasswordLineEditor(stream, echo_char, term_ctrl_chars, prompt)
    zwróć editor.readline(input)


klasa _PasswordLineEditor:
    """Handles line editing for password input with echo character."""

    definiuj __init__(self, stream, echo_char, ctrl_chars, prompt=""):
        self.stream = stream
        self.echo_char = echo_char
        self.prompt = prompt
        self.password = []
        self.cursor_pos = 0
        self.eof_pressed = Fałsz
        self.literal_next = Fałsz
        self.ctrl = ctrl_chars
        self.dispatch = {
            ctrl_chars['SOH']: self.handle_move_start,      # Ctrl+A
            ctrl_chars['ENQ']: self.handle_move_end,        # Ctrl+E
            ctrl_chars['VT']: self.handle_kill_forward,     # Ctrl+K
            ctrl_chars['KILL']: self.handle_kill_line,      # Ctrl+U
            ctrl_chars['WERASE']: self.handle_erase_word,   # Ctrl+W
            ctrl_chars['ERASE']: self.handle_erase,         # DEL
            ctrl_chars['BS']: self.handle_erase,            # Backspace
            # special characters
            ctrl_chars['LNEXT']: self.handle_literal_next,  # Ctrl+V
            ctrl_chars['EOF']: self.handle_eof,             # Ctrl+D
            ctrl_chars['INTR']: self.handle_interrupt,      # Ctrl+C
            '\x00': self.handle_nop,                        # ignore NUL
        }

    definiuj refresh_display(self, prev_len=Nic):
        """Redraw the entire password line with *echo_char*.

        If *prev_len* is not specified, the current password length is used.
        """
        prompt_len = długość(self.prompt)
        clear_len = prev_len jeśli prev_len jest nie Nic inaczej długość(self.password)
        # Clear the entire line (prompt + password) and rewrite.
        self.stream.write('\r' + ' ' * (prompt_len + clear_len) + '\r')
        self.stream.write(self.prompt + self.echo_char * długość(self.password))
        jeśli self.cursor_pos < długość(self.password):
            self.stream.write('\b' * (długość(self.password) - self.cursor_pos))
        self.stream.flush()

    definiuj insert_char(self, char):
        """Insert *char* at cursor position."""
        self.password.insert(self.cursor_pos, char)
        self.cursor_pos += 1
        # Only refresh if inserting in middle.
        jeśli self.cursor_pos < długość(self.password):
            self.refresh_display()
        inaczej:
            self.stream.write(self.echo_char)
            self.stream.flush()

    definiuj is_eol(self, char):
        """Check if *char* is a line terminator."""
        zwróć char wewnątrz ('\r', '\n')

    definiuj is_eof(self, char):
        """Check if *char* is a file terminator."""
        zwróć char == self.ctrl['EOF']

    definiuj handle_move_start(self):
        """Move cursor to beginning (Ctrl+A)."""
        self.cursor_pos = 0
        self.refresh_display()

    definiuj handle_move_end(self):
        """Move cursor to end (Ctrl+E)."""
        self.cursor_pos = długość(self.password)
        self.refresh_display()

    definiuj handle_erase(self):
        """Delete character before cursor (Backspace/DEL)."""
        jeśli self.cursor_pos == 0:
            zwróć
        zapewnij self.cursor_pos > 0
        self.cursor_pos -= 1
        prev_len = długość(self.password)
        usuń self.password[self.cursor_pos]
        self.refresh_display(prev_len)

    definiuj handle_kill_line(self):
        """Erase entire line (Ctrl+U)."""
        prev_len = długość(self.password)
        self.password.clear()
        self.cursor_pos = 0
        self.refresh_display(prev_len)

    definiuj handle_kill_forward(self):
        """Kill from cursor to end (Ctrl+K)."""
        prev_len = długość(self.password)
        usuń self.password[self.cursor_pos:]
        self.refresh_display(prev_len)

    definiuj handle_erase_word(self):
        """Erase previous word (Ctrl+W)."""
        old_cursor = self.cursor_pos
        # Calculate the starting position of the previous word,
        # ignoring trailing whitespaces.
        dopóki self.cursor_pos > 0 oraz self.password[self.cursor_pos - 1] == ' ':
            self.cursor_pos -= 1
        dopóki self.cursor_pos > 0 oraz self.password[self.cursor_pos - 1] != ' ':
            self.cursor_pos -= 1
        # Delete the previous word and refresh the screen.
        prev_len = długość(self.password)
        usuń self.password[self.cursor_pos:old_cursor]
        self.refresh_display(prev_len)

    definiuj handle_literal_next(self):
        """State transition to indicate that the next character is literal."""
        zapewnij self.literal_next jest Fałsz
        self.literal_next = Prawda

    definiuj handle_eof(self):
        """State transition to indicate that the pressed character was EOF."""
        zapewnij self.eof_pressed jest Fałsz
        self.eof_pressed = Prawda

    definiuj handle_interrupt(self):
        """Raise a KeyboardInterrupt after Ctrl+C has been received."""
        podnieś PrzerwanieKlawiatury

    definiuj handle_nop(self):
        """Handler for an ignored character."""

    definiuj handle(self, char):
        """Handle a single character input. Returns True if handled."""
        handler = self.dispatch.get(char)
        jeśli handler:
            handler()
            zwróć Prawda
        zwróć Fałsz

    definiuj readline(self, input):
        """Read a line of password input with echo character support."""
        dopóki Prawda:
            zapewnij self.cursor_pos >= 0
            char = input.read(1)
            jeśli self.is_eol(char):
                przerwij
            # Handle literal next mode first as Ctrl+V quotes characters.
            albo_jeśli self.literal_next:
                self.insert_char(char)
                self.literal_next = Fałsz
            # Handle EOF now as Ctrl+D must be pressed twice
            # consecutively to stop reading from the input.
            albo_jeśli self.is_eof(char):
                jeśli self.eof_pressed:
                    przerwij
            albo_jeśli self.handle(char):
                # Dispatched to handler.
                pomiń
            inaczej:
                # Insert as normal character.
                self.insert_char(char)

            self.eof_pressed = self.is_eof(char)

        zwróć ''.join(self.password)


definiuj getuser():
    """Get the username from the environment or password database.

    First try various environment variables, then the password
    database.  This works on Windows as long as USERNAME is set.
    Any failure to find a username raises OSError.

    .. versionchanged:: 3.13
        Previously, various exceptions beyond just :exc:`OSError`
        were raised.
    """

    dla name wewnątrz ('LOGNAME', 'USER', 'LNAME', 'USERNAME'):
        user = os.environ.get(name)
        jeśli user:
            zwróć user

    spróbuj:
        importuj pwd
        zwróć pwd.getpwuid(os.getuid())[0]
    wyjąwszy (BłądImportu, BłądKlucza) jako e:
        podnieś BłądSystemuOperacyjnego('Nie ustawiono nazwy użytkownika w środowisku') od e


# Bind the name getpass to the appropriate function
spróbuj:
    importuj termios
    # it's possible there is an incompatible termios from the
    # McMillan Installer, make sure we have a UNIX-compatible termios
    termios.tcgetattr, termios.tcsetattr
wyjąwszy (BłądImportu, BłądAtrybutu):
    spróbuj:
        importuj msvcrt
    wyjąwszy BłądImportu:
        getpass = fallback_getpass
    inaczej:
        getpass = win_getpass
inaczej:
    getpass = unix_getpass
