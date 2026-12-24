od __future__ importuj annotations

importuj io
importuj os
importuj re
importuj sys


# types
jeśli Fałsz:
    od typing importuj Protocol
    klasa Pager(Protocol):
        definiuj __call__(self, text: tekst, title: tekst = "") -> Nic:
            ...


definiuj get_pager() -> Pager:
    """Decide what method to use for paging through text."""
    jeśli nie ma_atrybut(sys.stdin, "isatty"):
        zwróć plain_pager
    jeśli nie ma_atrybut(sys.stdout, "isatty"):
        zwróć plain_pager
    jeśli nie sys.stdin.isatty() albo nie sys.stdout.isatty():
        zwróć plain_pager
    jeśli sys.platform == "emscripten":
        zwróć plain_pager
    use_pager = os.environ.get('MANPAGER') albo os.environ.get('PAGER')
    jeśli use_pager:
        jeśli sys.platform == 'win32': # pipes completely broken in Windows
            zwróć lambda text, title='': tempfile_pager(plain(text), use_pager)
        albo_jeśli os.environ.get('TERM') wewnątrz ('dumb', 'emacs'):
            zwróć lambda text, title='': pipe_pager(plain(text), use_pager, title)
        inaczej:
            zwróć lambda text, title='': pipe_pager(text, use_pager, title)
    jeśli os.environ.get('TERM') wewnątrz ('dumb', 'emacs'):
        zwróć plain_pager
    jeśli sys.platform == 'win32':
        zwróć lambda text, title='': tempfile_pager(plain(text), 'more <')
    jeśli ma_atrybut(os, 'system') oraz os.system('(pager) 2>/dev/null') == 0:
        zwróć lambda text, title='': pipe_pager(text, 'pager', title)
    jeśli ma_atrybut(os, 'system') oraz os.system('(less -V) >/dev/null 2>&1') == 0:
        zwróć lambda text, title='': pipe_pager(text, 'less', title)

    importuj tempfile
    (fd, filename) = tempfile.mkstemp()
    os.close(fd)
    spróbuj:
        jeśli ma_atrybut(os, 'system') oraz os.system('more "%s"' % filename) == 0:
            zwróć lambda text, title='': pipe_pager(text, 'more', title)
        inaczej:
            zwróć tty_pager
    w_końcu:
        os.unlink(filename)


definiuj escape_stdout(text: tekst) -> tekst:
    # Escape non-encodable characters to avoid encoding errors later
    encoding = pobierz_atrybut(sys.stdout, 'encoding', Nic) albo 'utf-8'
    zwróć text.encode(encoding, 'backslashreplace').decode(encoding)


definiuj escape_less(s: tekst) -> tekst:
    zwróć re.sub(r'([?:.%\\])', r'\\\1', s)


definiuj plain(text: tekst) -> tekst:
    """Remove boldface formatting from text."""
    zwróć re.sub('.\b', '', text)


definiuj tty_pager(text: tekst, title: tekst = '') -> Nic:
    """Page through text on a text terminal."""
    lines = plain(escape_stdout(text)).split('\n')
    has_tty = Fałsz
    spróbuj:
        importuj tty
        importuj termios
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        tty.setcbreak(fd)
        has_tty = Prawda

        definiuj getchar() -> tekst:
            zwróć sys.stdin.read(1)

    wyjąwszy (BłądImportu, BłądAtrybutu, io.UnsupportedOperation):
        definiuj getchar() -> tekst:
            zwróć sys.stdin.readline()[:-1][:1]

    spróbuj:
        spróbuj:
            h = liczba_całkowita(os.environ.get('LINES', 0))
        wyjąwszy BłądWartości:
            h = 0
        jeśli h <= 1:
            h = 25
        r = inc = h - 1
        sys.stdout.write('\n'.join(lines[:inc]) + '\n')
        dopóki lines[r:]:
            sys.stdout.write('-- more --')
            sys.stdout.flush()
            c = getchar()

            jeśli c wewnątrz ('q', 'Q'):
                sys.stdout.write('\r          \r')
                przerwij
            albo_jeśli c wewnątrz ('\r', '\n'):
                sys.stdout.write('\r          \r' + lines[r] + '\n')
                r = r + 1
                kontynuuj
            jeśli c wewnątrz ('b', 'B', '\x1b'):
                r = r - inc - inc
                jeśli r < 0: r = 0
            sys.stdout.write('\n' + '\n'.join(lines[r:r+inc]) + '\n')
            r = r + inc

    w_końcu:
        jeśli has_tty:
            termios.tcsetattr(fd, termios.TCSAFLUSH, old)


definiuj plain_pager(text: tekst, title: tekst = '') -> Nic:
    """Simply print unformatted text.  This is the ultimate fallback."""
    sys.stdout.write(plain(escape_stdout(text)))


definiuj pipe_pager(text: tekst, cmd: tekst, title: tekst = '') -> Nic:
    """Page through text by feeding it to another program."""
    importuj subprocess
    env = os.environ.copy()
    jeśli title:
        title += ' '
    esc_title = escape_less(title)
    prompt_string = (
        f' {esc_title}' +
        '?ltline %lt?L/%L.'
        ':byte %bB?s/%s.'
        '.'
        '?e (END):?pB %pB\\%..'
        ' (press h for help or q to quit)')
    env['LESS'] = '-RcmPm{0}$PM{0}$'.format(prompt_string)
    proc = subprocess.Popen(cmd, shell=Prawda, stdin=subprocess.PIPE,
                            errors='backslashreplace', env=env)
    zapewnij proc.stdin jest nie Nic
    spróbuj:
        przy proc.stdin jako pipe:
            spróbuj:
                pipe.write(text)
            wyjąwszy PrzerwanieKlawiatury:
                # We've hereby abandoned whatever text hasn't been written,
                # but the pager is still in control of the terminal.
                pomiń
    wyjąwszy BłądSystemuOperacyjnego:
        pomiń # Ignore broken pipes caused by quitting the pager program.
    dopóki Prawda:
        spróbuj:
            proc.wait()
            przerwij
        wyjąwszy PrzerwanieKlawiatury:
            # Ignore ctl-c like the pager itself does.  Otherwise the pager is
            # left running and the terminal is in raw mode and unusable.
            pomiń


definiuj tempfile_pager(text: tekst, cmd: tekst, title: tekst = '') -> Nic:
    """Page through text by invoking a program on a temporary file."""
    importuj tempfile
    przy tempfile.TemporaryDirectory() jako tempdir:
        filename = os.path.join(tempdir, 'pydoc.out')
        przy otwórz(filename, 'w', errors='backslashreplace',
                  encoding=os.device_encoding(0) jeśli
                  sys.platform == 'win32' inaczej Nic
                  ) jako file:
            file.write(text)
        os.system(cmd + ' "' + filename + '"')
