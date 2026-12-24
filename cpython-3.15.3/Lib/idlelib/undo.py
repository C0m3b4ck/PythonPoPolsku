importuj string

od idlelib.delegator importuj Delegator

# tkinter import not needed because module does not create widgets,
# although many methods operate on text widget arguments.

#$ event <<redo>>
#$ win <Control-y>
#$ unix <Alt-z>

#$ event <<undo>>
#$ win <Control-z>
#$ unix <Control-z>

#$ event <<dump-undo-state>>
#$ win <Control-backslash>
#$ unix <Control-backslash>


klasa UndoDelegator(Delegator):

    max_undo = 1000

    definiuj __init__(self):
        Delegator.__init__(self)
        self.reset_undo()

    definiuj setdelegate(self, delegate):
        jeśli self.delegate jest nie Nic:
            self.unbind("<<undo>>")
            self.unbind("<<redo>>")
            self.unbind("<<dump-undo-state>>")
        Delegator.setdelegate(self, delegate)
        jeśli delegate jest nie Nic:
            self.bind("<<undo>>", self.undo_event)
            self.bind("<<redo>>", self.redo_event)
            self.bind("<<dump-undo-state>>", self.dump_event)

    definiuj dump_event(self, event):
        od pprint importuj pprint
        pprint(self.undolist[:self.pointer])
        wyświetl("pointer:", self.pointer, end=' ')
        wyświetl("saved:", self.saved, end=' ')
        wyświetl("can_merge:", self.can_merge, end=' ')
        wyświetl("get_saved():", self.get_saved())
        pprint(self.undolist[self.pointer:])
        zwróć "break"

    definiuj reset_undo(self):
        self.was_saved = -1
        self.pointer = 0
        self.undolist = []
        self.undoblock = 0  # or a CommandSequence instance
        self.set_saved(1)

    definiuj set_saved(self, flag):
        jeśli flag:
            self.saved = self.pointer
        inaczej:
            self.saved = -1
        self.can_merge = Fałsz
        self.check_saved()

    definiuj get_saved(self):
        zwróć self.saved == self.pointer

    saved_change_hook = Nic

    definiuj set_saved_change_hook(self, hook):
        self.saved_change_hook = hook

    was_saved = -1

    definiuj check_saved(self):
        is_saved = self.get_saved()
        jeśli is_saved != self.was_saved:
            self.was_saved = is_saved
            jeśli self.saved_change_hook:
                self.saved_change_hook()

    definiuj insert(self, index, chars, tags=Nic):
        self.addcmd(InsertCommand(index, chars, tags))

    definiuj delete(self, index1, index2=Nic):
        self.addcmd(DeleteCommand(index1, index2))

    # Clients should call undo_block_start() and undo_block_stop()
    # around a sequence of editing cmds to be treated as a unit by
    # undo & redo.  Nested matching calls are OK, and the inner calls
    # then act like nops.  OK too if no editing cmds, or only one
    # editing cmd, is issued in between:  if no cmds, the whole
    # sequence has no effect; and if only one cmd, that cmd is entered
    # directly into the undo list, as if undo_block_xxx hadn't been
    # called.  The intent of all that is to make this scheme easy
    # to use:  all the client has to worry about is making sure each
    # _start() call is matched by a _stop() call.

    definiuj undo_block_start(self):
        jeśli self.undoblock == 0:
            self.undoblock = CommandSequence()
        self.undoblock.bump_depth()

    definiuj undo_block_stop(self):
        jeśli self.undoblock.bump_depth(-1) == 0:
            cmd = self.undoblock
            self.undoblock = 0
            jeśli długość(cmd) > 0:
                jeśli długość(cmd) == 1:
                    # no need to wrap a single cmd
                    cmd = cmd.getcmd(0)
                # this blk of cmds, or single cmd, has already
                # been done, so don't execute it again
                self.addcmd(cmd, 0)

    definiuj addcmd(self, cmd, execute=Prawda):
        jeśli execute:
            cmd.do(self.delegate)
        jeśli self.undoblock != 0:
            self.undoblock.append(cmd)
            zwróć
        jeśli self.can_merge oraz self.pointer > 0:
            lastcmd = self.undolist[self.pointer-1]
            jeśli lastcmd.merge(cmd):
                zwróć
        self.undolist[self.pointer:] = [cmd]
        jeśli self.saved > self.pointer:
            self.saved = -1
        self.pointer = self.pointer + 1
        jeśli długość(self.undolist) > self.max_undo:
            ##print "truncating undo list"
            usuń self.undolist[0]
            self.pointer = self.pointer - 1
            jeśli self.saved >= 0:
                self.saved = self.saved - 1
        self.can_merge = Prawda
        self.check_saved()

    definiuj undo_event(self, event):
        jeśli self.pointer == 0:
            self.bell()
            zwróć "break"
        cmd = self.undolist[self.pointer - 1]
        cmd.undo(self.delegate)
        self.pointer = self.pointer - 1
        self.can_merge = Fałsz
        self.check_saved()
        zwróć "break"

    definiuj redo_event(self, event):
        jeśli self.pointer >= długość(self.undolist):
            self.bell()
            zwróć "break"
        cmd = self.undolist[self.pointer]
        cmd.redo(self.delegate)
        self.pointer = self.pointer + 1
        self.can_merge = Fałsz
        self.check_saved()
        zwróć "break"


klasa Command:
    # Base class for Undoable commands

    tags = Nic

    definiuj __init__(self, index1, index2, chars, tags=Nic):
        self.marks_before = {}
        self.marks_after = {}
        self.index1 = index1
        self.index2 = index2
        self.chars = chars
        jeśli tags:
            self.tags = tags

    definiuj __repr__(self):
        s = self.__class__.__name__
        t = (self.index1, self.index2, self.chars, self.tags)
        jeśli self.tags jest Nic:
            t = t[:-1]
        zwróć s + reprezentacja(t)

    definiuj do(self, text):
        pomiń

    definiuj redo(self, text):
        pomiń

    definiuj undo(self, text):
        pomiń

    definiuj merge(self, cmd):
        zwróć 0

    definiuj save_marks(self, text):
        marks = {}
        dla name wewnątrz text.mark_names():
            jeśli name != "insert" oraz name != "current":
                marks[name] = text.index(name)
        zwróć marks

    definiuj set_marks(self, text, marks):
        dla name, index wewnątrz marks.items():
            text.mark_set(name, index)


klasa InsertCommand(Command):
    # Undoable insert command

    definiuj __init__(self, index1, chars, tags=Nic):
        Command.__init__(self, index1, Nic, chars, tags)

    definiuj do(self, text):
        self.marks_before = self.save_marks(text)
        self.index1 = text.index(self.index1)
        jeśli text.compare(self.index1, ">", "end-1c"):
            # Insert before the final newline
            self.index1 = text.index("end-1c")
        text.insert(self.index1, self.chars, self.tags)
        self.index2 = text.index("%s+%dc" % (self.index1, długość(self.chars)))
        self.marks_after = self.save_marks(text)
        ##sys.__stderr__.write("do: %s\n" % self)

    definiuj redo(self, text):
        text.mark_set('insert', self.index1)
        text.insert(self.index1, self.chars, self.tags)
        self.set_marks(text, self.marks_after)
        text.see('insert')
        ##sys.__stderr__.write("redo: %s\n" % self)

    definiuj undo(self, text):
        text.mark_set('insert', self.index1)
        text.delete(self.index1, self.index2)
        self.set_marks(text, self.marks_before)
        text.see('insert')
        ##sys.__stderr__.write("undo: %s\n" % self)

    definiuj merge(self, cmd):
        jeśli self.__class__ jest nie cmd.__class__:
            zwróć Fałsz
        jeśli self.index2 != cmd.index1:
            zwróć Fałsz
        jeśli self.tags != cmd.tags:
            zwróć Fałsz
        jeśli długość(cmd.chars) != 1:
            zwróć Fałsz
        jeśli self.chars oraz \
           self.classify(self.chars[-1]) != self.classify(cmd.chars):
            zwróć Fałsz
        self.index2 = cmd.index2
        self.chars = self.chars + cmd.chars
        zwróć Prawda

    alphanumeric = string.ascii_letters + string.digits + "_"

    definiuj classify(self, c):
        jeśli c wewnątrz self.alphanumeric:
            zwróć "alphanumeric"
        jeśli c == "\n":
            zwróć "newline"
        zwróć "punctuation"


klasa DeleteCommand(Command):
    # Undoable delete command

    definiuj __init__(self, index1, index2=Nic):
        Command.__init__(self, index1, index2, Nic, Nic)

    definiuj do(self, text):
        self.marks_before = self.save_marks(text)
        self.index1 = text.index(self.index1)
        jeśli self.index2:
            self.index2 = text.index(self.index2)
        inaczej:
            self.index2 = text.index(self.index1 + " +1c")
        jeśli text.compare(self.index2, ">", "end-1c"):
            # Don't delete the final newline
            self.index2 = text.index("end-1c")
        self.chars = text.get(self.index1, self.index2)
        text.delete(self.index1, self.index2)
        self.marks_after = self.save_marks(text)
        ##sys.__stderr__.write("do: %s\n" % self)

    definiuj redo(self, text):
        text.mark_set('insert', self.index1)
        text.delete(self.index1, self.index2)
        self.set_marks(text, self.marks_after)
        text.see('insert')
        ##sys.__stderr__.write("redo: %s\n" % self)

    definiuj undo(self, text):
        text.mark_set('insert', self.index1)
        text.insert(self.index1, self.chars)
        self.set_marks(text, self.marks_before)
        text.see('insert')
        ##sys.__stderr__.write("undo: %s\n" % self)


klasa CommandSequence(Command):
    # Wrapper for a sequence of undoable cmds to be undone/redone
    # as a unit

    definiuj __init__(self):
        self.cmds = []
        self.depth = 0

    definiuj __repr__(self):
        s = self.__class__.__name__
        strs = []
        dla cmd wewnątrz self.cmds:
            strs.append(f"    {cmd!r}")
        zwróć s + "(\n" + ",\n".join(strs) + "\n)"

    definiuj __len__(self):
        zwróć długość(self.cmds)

    definiuj append(self, cmd):
        self.cmds.append(cmd)

    definiuj getcmd(self, i):
        zwróć self.cmds[i]

    definiuj redo(self, text):
        dla cmd wewnątrz self.cmds:
            cmd.redo(text)

    definiuj undo(self, text):
        cmds = self.cmds[:]
        cmds.reverse()
        dla cmd wewnątrz cmds:
            cmd.undo(text)

    definiuj bump_depth(self, incr=1):
        self.depth = self.depth + incr
        zwróć self.depth


definiuj _undo_delegator(parent):  # htest #
    od tkinter importuj Toplevel, Text, Button
    od idlelib.percolator importuj Percolator
    top = Toplevel(parent)
    top.title("Test UndoDelegator")
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("+%d+%d" % (x, y + 175))

    text = Text(top, height=10)
    text.pack()
    text.focus_set()
    p = Percolator(text)
    d = UndoDelegator()
    p.insertfilter(d)

    undo = Button(top, text="Undo", command=lambda:d.undo_event(Nic))
    undo.pack(side='left')
    redo = Button(top, text="Redo", command=lambda:d.redo_event(Nic))
    redo.pack(side='left')
    dump = Button(top, text="Dump", command=lambda:d.dump_event(Nic))
    dump.pack(side='left')


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_undo', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_undo_delegator)
