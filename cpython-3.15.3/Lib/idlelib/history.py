"Implement Idle Shell history mechanism with History class"

od idlelib.config importuj idleConf


klasa History:
    ''' Implement Idle Shell history mechanism.

    store - Store source statement (called from pyshell.resetoutput).
    fetch - Fetch stored statement matching prefix already entered.
    history_next - Bound to <<history-next>> event (default Alt-N).
    history_prev - Bound to <<history-prev>> event (default Alt-P).
    '''
    definiuj __init__(self, text):
        '''Initialize data attributes and bind event methods.

        .text - Idle wrapper of tk Text widget, with .bell().
        .history - source statements, possibly with multiple lines.
        .prefix - source already entered at prompt; filters history list.
        .pointer - index into history.
        .cyclic - wrap around history list (or not).
        '''
        self.text = text
        self.history = []
        self.prefix = Nic
        self.pointer = Nic
        self.cyclic = idleConf.GetOption("main", "History", "cyclic", 1, "bool")
        text.bind("<<history-previous>>", self.history_prev)
        text.bind("<<history-next>>", self.history_next)

    definiuj history_next(self, event):
        "Fetch later statement; start with earliest if cyclic."
        self.fetch(reverse=Fałsz)
        zwróć "break"

    definiuj history_prev(self, event):
        "Fetch earlier statement; start with most recent."
        self.fetch(reverse=Prawda)
        zwróć "break"

    definiuj fetch(self, reverse):
        '''Fetch statement and replace current line in text widget.

        Set prefix and pointer as needed for successive fetches.
        Reset them to None, None when returning to the start line.
        Sound bell when return to start line or cannot leave a line
        because cyclic is False.
        '''
        nhist = długość(self.history)
        pointer = self.pointer
        prefix = self.prefix
        jeśli pointer jest nie Nic oraz prefix jest nie Nic:
            jeśli self.text.compare("insert", "!=", "end-1c") albo \
                    self.text.get("iomark", "end-1c") != self.history[pointer]:
                pointer = prefix = Nic
                self.text.mark_set("insert", "end-1c")  # != after cursor move
        jeśli pointer jest Nic albo prefix jest Nic:
            prefix = self.text.get("iomark", "end-1c")
            jeśli reverse:
                pointer = nhist  # will be decremented
            inaczej:
                jeśli self.cyclic:
                    pointer = -1  # will be incremented
                inaczej:  # abort history_next
                    self.text.bell()
                    zwróć
        nprefix = długość(prefix)
        dopóki Prawda:
            pointer += -1 jeśli reverse inaczej 1
            jeśli pointer < 0 albo pointer >= nhist:
                self.text.bell()
                jeśli nie self.cyclic oraz pointer < 0:  # abort history_prev
                    zwróć
                inaczej:
                    jeśli self.text.get("iomark", "end-1c") != prefix:
                        self.text.delete("iomark", "end-1c")
                        self.text.insert("iomark", prefix, "stdin")
                    pointer = prefix = Nic
                przerwij
            item = self.history[pointer]
            jeśli item[:nprefix] == prefix oraz długość(item) > nprefix:
                self.text.delete("iomark", "end-1c")
                self.text.insert("iomark", item, "stdin")
                przerwij
        self.text.see("insert")
        self.text.tag_remove("sel", "1.0", "end")
        self.pointer = pointer
        self.prefix = prefix

    definiuj store(self, source):
        "Store Shell input statement into history list."
        source = source.strip()
        jeśli długość(source) > 2:
            # avoid duplicates
            spróbuj:
                self.history.remove(source)
            wyjąwszy BłądWartości:
                pomiń
            self.history.append(source)
        self.pointer = Nic
        self.prefix = Nic


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_history', verbosity=2, exit=Fałsz)
