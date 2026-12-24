"""A generic class to build line-oriented command interpreters.

Interpreters constructed with this class obey the following conventions:

1. End of file on input is processed as the command 'EOF'.
2. A command is parsed out of each line by collecting the prefix composed
   of characters in the identchars member.
3. A command 'foo' is dispatched to a method 'do_foo()'; the do_ method
   is passed a single argument consisting of the remainder of the line.
4. Typing an empty line repeats the last command.  (Actually, it calls the
   method 'emptyline', which may be overridden in a subclass.)
5. There is a predefined 'help' method.  Given an argument 'topic', it
   calls the command 'help_topic'.  With no arguments, it lists all topics
   with defined help_ functions, broken into up to three topics; documented
   commands, miscellaneous help topics, and undocumented commands.
6. The command '?' is a synonym for 'help'.  The command '!' is a synonym
   for 'shell', if a do_shell method exists.
7. If completion is enabled, completing commands will be done automatically,
   and completing of commands args is done by calling complete_foo() with
   arguments text, line, begidx, endidx.  text is string we are matching
   against, all returned matches must begin with it.  line is the current
   input line (lstripped), begidx and endidx are the beginning and end
   indexes of the text being matched, which could be used to provide
   different completion depending upon which position the argument is in.

The 'default' method may be overridden to intercept commands for which there
is no do_ method.

The 'completedefault' method may be overridden to intercept completions for
commands that have no complete_ method.

The data member 'self.ruler' sets the character used to draw separator lines
in the help messages.  If empty, no ruler line is drawn.  It defaults to "=".

If the value of 'self.intro' is nonempty when the cmdloop method is called,
it is printed out on interpreter startup.  This value may be overridden
via an optional argument to the cmdloop() method.

The data members 'self.doc_header', 'self.misc_header', and
'self.undoc_header' set the headers used for the help function's
listings of documented functions, miscellaneous topics, and undocumented
functions respectively.
"""

importuj sys

__all__ = ["Cmd"]

PROMPT = '(Cmd) '
IDENTCHARS = ('ABCDEFGHIJKLMNOPQRSTUVWXYZ'
              'abcdefghijklmnopqrstuvwxyz'
              '0123456789'
              '_')

klasa Cmd:
    """A simple framework for writing line-oriented command interpreters.

    These are often useful for test harnesses, administrative tools, and
    prototypes that will later be wrapped in a more sophisticated interface.

    A Cmd instance or subclass instance is a line-oriented interpreter
    framework.  There is no good reason to instantiate Cmd itself; rather,
    it's useful as a superclass of an interpreter class you define yourself
    in order to inherit Cmd's methods and encapsulate action methods.

    """
    prompt = PROMPT
    identchars = IDENTCHARS
    ruler = '='
    lastcmd = ''
    intro = Nic
    doc_leader = ""
    doc_header = "Documented commands (type help <topic>):"
    misc_header = "Miscellaneous help topics:"
    undoc_header = "Undocumented commands:"
    nohelp = "*** No help on %s"
    use_rawinput = 1

    definiuj __init__(self, completekey='tab', stdin=Nic, stdout=Nic):
        """Instantiate a line-oriented interpreter framework.

        The optional argument 'completekey' is the readline name of a
        completion key; it defaults to the Tab key. If completekey is
        not None and the readline module is available, command completion
        is done automatically. The optional arguments stdin and stdout
        specify alternate input and output file objects; if not specified,
        sys.stdin and sys.stdout are used.

        """
        jeśli stdin jest nie Nic:
            self.stdin = stdin
        inaczej:
            self.stdin = sys.stdin
        jeśli stdout jest nie Nic:
            self.stdout = stdout
        inaczej:
            self.stdout = sys.stdout
        self.cmdqueue = []
        self.completekey = completekey

    definiuj cmdloop(self, intro=Nic):
        """Repeatedly issue a prompt, accept input, parse an initial prefix
        off the received input, and dispatch to action methods, passing them
        the remainder of the line as argument.

        """

        self.preloop()
        jeśli self.use_rawinput oraz self.completekey:
            spróbuj:
                importuj readline
                self.old_completer = readline.get_completer()
                readline.set_completer(self.complete)
                jeśli readline.backend == "editline":
                    jeśli self.completekey == 'tab':
                        # libedit uses "^I" instead of "tab"
                        command_string = "bind ^I rl_complete"
                    inaczej:
                        command_string = f"bind {self.completekey} rl_complete"
                inaczej:
                    command_string = f"{self.completekey}: complete"
                readline.parse_and_bind(command_string)
            wyjąwszy BłądImportu:
                pomiń
        spróbuj:
            jeśli intro jest nie Nic:
                self.intro = intro
            jeśli self.intro:
                self.stdout.write(tekst(self.intro)+"\n")
            stop = Nic
            dopóki nie stop:
                jeśli self.cmdqueue:
                    line = self.cmdqueue.pop(0)
                inaczej:
                    jeśli self.use_rawinput:
                        spróbuj:
                            line = wprowadź(self.prompt)
                        wyjąwszy BłądKońcaPliku:
                            line = 'EOF'
                    inaczej:
                        self.stdout.write(self.prompt)
                        self.stdout.flush()
                        line = self.stdin.readline()
                        jeśli nie długość(line):
                            line = 'EOF'
                        inaczej:
                            line = line.rstrip('\r\n')
                line = self.precmd(line)
                stop = self.onecmd(line)
                stop = self.postcmd(stop, line)
            self.postloop()
        w_końcu:
            jeśli self.use_rawinput oraz self.completekey:
                spróbuj:
                    importuj readline
                    readline.set_completer(self.old_completer)
                wyjąwszy BłądImportu:
                    pomiń


    definiuj precmd(self, line):
        """Hook method executed just before the command line is
        interpreted, but after the input prompt is generated and issued.

        """
        zwróć line

    definiuj postcmd(self, stop, line):
        """Hook method executed just after a command dispatch is finished."""
        zwróć stop

    definiuj preloop(self):
        """Hook method executed once when the cmdloop() method is called."""
        pomiń

    definiuj postloop(self):
        """Hook method executed once when the cmdloop() method is about to
        return.

        """
        pomiń

    definiuj parseline(self, line):
        """Parse the line into a command name and a string containing
        the arguments.  Returns a tuple containing (command, args, line).
        'command' and 'args' may be None if the line couldn't be parsed.
        """
        line = line.strip()
        jeśli nie line:
            zwróć Nic, Nic, line
        albo_jeśli line[0] == '?':
            line = 'help ' + line[1:]
        albo_jeśli line[0] == '!':
            jeśli ma_atrybut(self, 'do_shell'):
                line = 'shell ' + line[1:]
            inaczej:
                zwróć Nic, Nic, line
        i, n = 0, długość(line)
        dopóki i < n oraz line[i] wewnątrz self.identchars: i = i+1
        cmd, arg = line[:i], line[i:].strip()
        zwróć cmd, arg, line

    definiuj onecmd(self, line):
        """Interpret the argument as though it had been typed in response
        to the prompt.

        This may be overridden, but should not normally need to be;
        see the precmd() and postcmd() methods for useful execution hooks.
        The return value is a flag indicating whether interpretation of
        commands by the interpreter should stop.

        """
        cmd, arg, line = self.parseline(line)
        jeśli nie line:
            zwróć self.emptyline()
        jeśli cmd jest Nic:
            zwróć self.default(line)
        self.lastcmd = line
        jeśli line == 'EOF' :
            self.lastcmd = ''
        jeśli cmd == '':
            zwróć self.default(line)
        inaczej:
            func = pobierz_atrybut(self, 'do_' + cmd, Nic)
            jeśli func jest Nic:
                zwróć self.default(line)
            zwróć func(arg)

    definiuj emptyline(self):
        """Called when an empty line is entered in response to the prompt.

        If this method is not overridden, it repeats the last nonempty
        command entered.

        """
        jeśli self.lastcmd:
            zwróć self.onecmd(self.lastcmd)

    definiuj default(self, line):
        """Called on an input line when the command prefix is not recognized.

        If this method is not overridden, it prints an error message and
        returns.

        """
        self.stdout.write('*** Unknown syntax: %s\n'%line)

    definiuj completedefault(self, *ignored):
        """Method called to complete an input line when no command-specific
        complete_*() method is available.

        By default, it returns an empty list.

        """
        zwróć []

    definiuj completenames(self, text, *ignored):
        dotext = 'do_'+text
        zwróć [a[3:] dla a wewnątrz self.get_names() jeśli a.startswith(dotext)]

    definiuj complete(self, text, state):
        """Return the next possible completion for 'text'.

        If a command has not been entered, then complete against command list.
        Otherwise try to call complete_<command> to get list of completions.
        """
        jeśli state == 0:
            importuj readline
            origline = readline.get_line_buffer()
            line = origline.lstrip()
            stripped = długość(origline) - długość(line)
            begidx = readline.get_begidx() - stripped
            endidx = readline.get_endidx() - stripped
            jeśli begidx>0:
                cmd, args, foo = self.parseline(line)
                jeśli nie cmd:
                    compfunc = self.completedefault
                inaczej:
                    spróbuj:
                        compfunc = pobierz_atrybut(self, 'complete_' + cmd)
                    wyjąwszy BłądAtrybutu:
                        compfunc = self.completedefault
            inaczej:
                compfunc = self.completenames
            self.completion_matches = compfunc(text, line, begidx, endidx)
        spróbuj:
            zwróć self.completion_matches[state]
        wyjąwszy BłądIndeksu:
            zwróć Nic

    definiuj get_names(self):
        # This method used to pull in base class attributes
        # at a time dir() didn't do it yet.
        zwróć spis_atrybutów(self.__class__)

    definiuj complete_help(self, *args):
        commands = zbiór(self.completenames(*args))
        topics = zbiór(a[5:] dla a wewnątrz self.get_names()
                     jeśli a.startswith('help_' + args[0]))
        zwróć lista(commands | topics)

    definiuj do_help(self, arg):
        'List available commands with "help" or detailed help with "help cmd".'
        jeśli arg:
            # XXX check arg syntax
            spróbuj:
                func = pobierz_atrybut(self, 'help_' + arg)
            wyjąwszy BłądAtrybutu:
                od inspect importuj cleandoc

                spróbuj:
                    doc=pobierz_atrybut(self, 'do_' + arg).__doc__
                    doc = cleandoc(doc)
                    jeśli doc:
                        self.stdout.write("%s\n"%tekst(doc))
                        zwróć
                wyjąwszy BłądAtrybutu:
                    pomiń
                self.stdout.write("%s\n"%tekst(self.nohelp % (arg,)))
                zwróć
            func()
        inaczej:
            names = self.get_names()
            cmds_doc = []
            cmds_undoc = []
            topics = zbiór()
            dla name wewnątrz names:
                jeśli name[:5] == 'help_':
                    topics.add(name[5:])
            names.sort()
            # There can be duplicates if routines overridden
            prevname = ''
            dla name wewnątrz names:
                jeśli name[:3] == 'do_':
                    jeśli name == prevname:
                        kontynuuj
                    prevname = name
                    cmd=name[3:]
                    jeśli cmd wewnątrz topics:
                        cmds_doc.append(cmd)
                        topics.remove(cmd)
                    albo_jeśli pobierz_atrybut(self, name).__doc__:
                        cmds_doc.append(cmd)
                    inaczej:
                        cmds_undoc.append(cmd)
            self.stdout.write("%s\n"%tekst(self.doc_leader))
            self.print_topics(self.doc_header,   cmds_doc,   15,80)
            self.print_topics(self.misc_header,  posortuj(topics),15,80)
            self.print_topics(self.undoc_header, cmds_undoc, 15,80)

    definiuj print_topics(self, header, cmds, cmdlen, maxcol):
        jeśli cmds:
            self.stdout.write("%s\n"%tekst(header))
            jeśli self.ruler:
                self.stdout.write("%s\n"%tekst(self.ruler * długość(header)))
            self.columnize(cmds, maxcol-1)
            self.stdout.write("\n")

    definiuj columnize(self, list, displaywidth=80):
        """Display a list of strings as a compact set of columns.

        Each column is only as wide as necessary.
        Columns are separated by two spaces (one was not legible enough).
        """
        jeśli nie list:
            self.stdout.write("<empty>\n")
            zwróć

        nonstrings = [i dla i wewnątrz zakres(długość(list))
                        jeśli nie jest_instancją(list[i], tekst)]
        jeśli nonstrings:
            podnieś BłądTypu("list[i] nie jest tekstem dla i w %s"
                            % ", ".join(przekształć(tekst, nonstrings)))
        size = długość(list)
        jeśli size == 1:
            self.stdout.write('%s\n'%tekst(list[0]))
            zwróć
        # Try every row count from 1 upwards
        dla nrows wewnątrz zakres(1, długość(list)):
            ncols = (size+nrows-1) // nrows
            colwidths = []
            totwidth = -2
            dla col wewnątrz zakres(ncols):
                colwidth = 0
                dla row wewnątrz zakres(nrows):
                    i = row + nrows*col
                    jeśli i >= size:
                        przerwij
                    x = list[i]
                    colwidth = maksimum(colwidth, długość(x))
                colwidths.append(colwidth)
                totwidth += colwidth + 2
                jeśli totwidth > displaywidth:
                    przerwij
            jeśli totwidth <= displaywidth:
                przerwij
        inaczej:
            nrows = długość(list)
            ncols = 1
            colwidths = [0]
        dla row wewnątrz zakres(nrows):
            texts = []
            dla col wewnątrz zakres(ncols):
                i = row + nrows*col
                jeśli i >= size:
                    x = ""
                inaczej:
                    x = list[i]
                texts.append(x)
            dopóki texts oraz nie texts[-1]:
                usuń texts[-1]
            dla col wewnątrz zakres(długość(texts)):
                texts[col] = texts[col].ljust(colwidths[col])
            self.stdout.write("%s\n"%tekst("  ".join(texts)))
