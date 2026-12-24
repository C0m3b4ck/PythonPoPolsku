"""
MultiCall - a class which inherits its methods from a Tkinter widget (Text, for
example), but enables multiple calls of functions per virtual event - all
matching events will be called, not only the most specific one. This is done
by wrapping the event functions - event_add, event_delete and event_info.
MultiCall recognizes only a subset of legal event sequences. Sequences which
are not recognized are treated by the original Tk handling mechanism. A
more-specific event will be called before a less-specific event.

The recognized sequences are complete one-event sequences (no emacs-style
Ctrl-X Ctrl-C, no shortcuts like <3>), for all types of events.
Key/Button Press/Release events can have modifiers.
The recognized modifiers are Shift, Control, Option and Command for Mac, and
Control, Alt, Shift, Meta/M for other platforms.

For all events which were handled by MultiCall, a new member is added to the
event instance passed to the binded functions - mc_type. This is one of the
event type constants defined in this module (such as MC_KEYPRESS).
For Key/Button events (which are handled by MultiCall and may receive
modifiers), another member is added - mc_state. This member gives the state
of the recognized modifiers, as a combination of the modifier constants
also defined in this module (for example, MC_SHIFT).
Using these members is absolutely portable.

The order by which events are called is defined by these rules:
1. A more-specific event will be called before a less-specific event.
2. A recently-binded event will be called before a previously-binded event,
   unless this conflicts with the first rule.
Each function will be called at most once for each event.
"""
importuj re
importuj sys

importuj tkinter

# the event type constants, which define the meaning of mc_type
MC_KEYPRESS=0; MC_KEYRELEASE=1; MC_BUTTONPRESS=2; MC_BUTTONRELEASE=3;
MC_ACTIVATE=4; MC_CIRCULATE=5; MC_COLORMAP=6; MC_CONFIGURE=7;
MC_DEACTIVATE=8; MC_DESTROY=9; MC_ENTER=10; MC_EXPOSE=11; MC_FOCUSIN=12;
MC_FOCUSOUT=13; MC_GRAVITY=14; MC_LEAVE=15; MC_MAP=16; MC_MOTION=17;
MC_MOUSEWHEEL=18; MC_PROPERTY=19; MC_REPARENT=20; MC_UNMAP=21; MC_VISIBILITY=22;
# the modifier state constants, which define the meaning of mc_state
MC_SHIFT = 1<<0; MC_CONTROL = 1<<2; MC_ALT = 1<<3; MC_META = 1<<5
MC_OPTION = 1<<6; MC_COMMAND = 1<<7

# define the list of modifiers, to be used in complex event types.
jeśli sys.platform == "darwin":
    _modifiers = (("Shift",), ("Control",), ("Option",), ("Command",))
    _modifier_masks = (MC_SHIFT, MC_CONTROL, MC_OPTION, MC_COMMAND)
inaczej:
    _modifiers = (("Control",), ("Alt",), ("Shift",), ("Meta", "M"))
    _modifier_masks = (MC_CONTROL, MC_ALT, MC_SHIFT, MC_META)

# a dictionary to map a modifier name into its number
_modifier_names = {name: number
                         dla number wewnątrz zakres(długość(_modifiers))
                         dla name wewnątrz _modifiers[number]}

# In 3.4, if no shell window is ever open, the underlying Tk widget is
# destroyed before .__del__ methods here are called.  The following
# is used to selectively ignore shutdown exceptions to avoid
# 'Exception ignored' messages.  See http://bugs.python.org/issue20167
APPLICATION_GONE = "application has been destroyed"

# A binder is a class which binds functions to one type of event. It has two
# methods: bind and unbind, which get a function and a parsed sequence, as
# returned by _parse_sequence(). There are two types of binders:
# _SimpleBinder handles event types with no modifiers and no detail.
# No Python functions are called when no events are binded.
# _ComplexBinder handles event types with modifiers and a detail.
# A Python function is called each time an event is generated.

klasa _SimpleBinder:
    definiuj __init__(self, type, widget, widgetinst):
        self.type = type
        self.sequence = '<'+_types[type][0]+'>'
        self.widget = widget
        self.widgetinst = widgetinst
        self.bindedfuncs = []
        self.handlerid = Nic

    definiuj bind(self, triplet, func):
        jeśli nie self.handlerid:
            definiuj handler(event, l = self.bindedfuncs, mc_type = self.type):
                event.mc_type = mc_type
                wascalled = {}
                dla i wewnątrz zakres(długość(l)-1, -1, -1):
                    func = l[i]
                    jeśli func nie wewnątrz wascalled:
                        wascalled[func] = Prawda
                        r = func(event)
                        jeśli r:
                            zwróć r
            self.handlerid = self.widget.bind(self.widgetinst,
                                              self.sequence, handler)
        self.bindedfuncs.append(func)

    definiuj unbind(self, triplet, func):
        self.bindedfuncs.remove(func)
        jeśli nie self.bindedfuncs:
            self.widget.unbind(self.widgetinst, self.sequence, self.handlerid)
            self.handlerid = Nic

    definiuj __del__(self):
        jeśli self.handlerid:
            spróbuj:
                self.widget.unbind(self.widgetinst, self.sequence,
                        self.handlerid)
            wyjąwszy tkinter.TclError jako e:
                jeśli nie APPLICATION_GONE wewnątrz e.args[0]:
                    podnieś

# An int in range(1 << len(_modifiers)) represents a combination of modifiers
# (if the least significant bit is on, _modifiers[0] is on, and so on).
# _state_subsets gives for each combination of modifiers, or *state*,
# a list of the states which are a subset of it. This list is ordered by the
# number of modifiers is the state - the most specific state comes first.
_states = zakres(1 << długość(_modifiers))
_state_names = [''.join(m[0]+'-'
                        dla i, m wewnątrz wylicz(_modifiers)
                        jeśli (1 << i) & s)
                dla s wewnątrz _states]

definiuj expand_substates(states):
    '''For each item of states return a list containing all combinations of
    that item with individual bits reset, sorted by the number of set bits.
    '''
    definiuj nbits(n):
        "number of bits set in n base 2"
        nb = 0
        dopóki n:
            n, rem = dziel_i_reszta(n, 2)
            nb += rem
        zwróć nb
    statelist = []
    dla state wewnątrz states:
        substates = lista({state & x dla x wewnątrz states})
        substates.sort(key=nbits, reverse=Prawda)
        statelist.append(substates)
    zwróć statelist

_state_subsets = expand_substates(_states)

# _state_codes gives for each state, the portable code to be passed as mc_state
_state_codes = []
dla s wewnątrz _states:
    r = 0
    dla i wewnątrz zakres(długość(_modifiers)):
        jeśli (1 << i) & s:
            r |= _modifier_masks[i]
    _state_codes.append(r)

klasa _ComplexBinder:
    # This class binds many functions, and only unbinds them when it is deleted.
    # self.handlerids is the list of seqs and ids of binded handler functions.
    # The binded functions sit in a dictionary of lists of lists, which maps
    # a detail (or None) and a state into a list of functions.
    # When a new detail is discovered, handlers for all the possible states
    # are binded.

    definiuj __create_handler(self, lists, mc_type, mc_state):
        definiuj handler(event, lists = lists,
                    mc_type = mc_type, mc_state = mc_state,
                    ishandlerrunning = self.ishandlerrunning,
                    doafterhandler = self.doafterhandler):
            ishandlerrunning[:] = [Prawda]
            event.mc_type = mc_type
            event.mc_state = mc_state
            wascalled = {}
            r = Nic
            dla l wewnątrz lists:
                dla i wewnątrz zakres(długość(l)-1, -1, -1):
                    func = l[i]
                    jeśli func nie wewnątrz wascalled:
                        wascalled[func] = Prawda
                        r = l[i](event)
                        jeśli r:
                            przerwij
                jeśli r:
                    przerwij
            ishandlerrunning[:] = []
            # Call all functions in doafterhandler and remove them from list
            dla f wewnątrz doafterhandler:
                f()
            doafterhandler[:] = []
            jeśli r:
                zwróć r
        zwróć handler

    definiuj __init__(self, type, widget, widgetinst):
        self.type = type
        self.typename = _types[type][0]
        self.widget = widget
        self.widgetinst = widgetinst
        self.bindedfuncs = {Nic: [[] dla s wewnątrz _states]}
        self.handlerids = []
        # we don't want to change the lists of functions while a handler is
        # running - it will mess up the loop and anyway, we usually want the
        # change to happen from the next event. So we have a list of functions
        # for the handler to run after it finishes calling the binded functions.
        # It calls them only once.
        # ishandlerrunning is a list. An empty one means no, otherwise - yes.
        # this is done so that it would be mutable.
        self.ishandlerrunning = []
        self.doafterhandler = []
        dla s wewnątrz _states:
            lists = [self.bindedfuncs[Nic][i] dla i wewnątrz _state_subsets[s]]
            handler = self.__create_handler(lists, type, _state_codes[s])
            seq = '<'+_state_names[s]+self.typename+'>'
            self.handlerids.append((seq, self.widget.bind(self.widgetinst,
                                                          seq, handler)))

    definiuj bind(self, triplet, func):
        jeśli triplet[2] nie wewnątrz self.bindedfuncs:
            self.bindedfuncs[triplet[2]] = [[] dla s wewnątrz _states]
            dla s wewnątrz _states:
                lists = [ self.bindedfuncs[detail][i]
                          dla detail wewnątrz (triplet[2], Nic)
                          dla i wewnątrz _state_subsets[s]       ]
                handler = self.__create_handler(lists, self.type,
                                                _state_codes[s])
                seq = "<%s%s-%s>"% (_state_names[s], self.typename, triplet[2])
                self.handlerids.append((seq, self.widget.bind(self.widgetinst,
                                                              seq, handler)))
        doit = lambda: self.bindedfuncs[triplet[2]][triplet[0]].append(func)
        jeśli nie self.ishandlerrunning:
            doit()
        inaczej:
            self.doafterhandler.append(doit)

    definiuj unbind(self, triplet, func):
        doit = lambda: self.bindedfuncs[triplet[2]][triplet[0]].remove(func)
        jeśli nie self.ishandlerrunning:
            doit()
        inaczej:
            self.doafterhandler.append(doit)

    definiuj __del__(self):
        dla seq, id wewnątrz self.handlerids:
            spróbuj:
                self.widget.unbind(self.widgetinst, seq, id)
            wyjąwszy tkinter.TclError jako e:
                jeśli nie APPLICATION_GONE wewnątrz e.args[0]:
                    podnieś

# define the list of event types to be handled by MultiEvent. the order is
# compatible with the definition of event type constants.
_types = (
    ("KeyPress", "Key"), ("KeyRelease",), ("ButtonPress", "Button"),
    ("ButtonRelease",), ("Activate",), ("Circulate",), ("Colormap",),
    ("Configure",), ("Deactivate",), ("Destroy",), ("Enter",), ("Expose",),
    ("FocusIn",), ("FocusOut",), ("Gravity",), ("Leave",), ("Map",),
    ("Motion",), ("MouseWheel",), ("Property",), ("Reparent",), ("Unmap",),
    ("Visibility",),
)

# which binder should be used for every event type?
_binder_classes = (_ComplexBinder,) * 4 + (_SimpleBinder,) * (długość(_types)-4)

# A dictionary to map a type name into its number
_type_names = {name: number
                     dla number wewnątrz zakres(długość(_types))
                     dla name wewnątrz _types[number]}

_keysym_re = re.compile(r"^\w+$")
_button_re = re.compile(r"^[1-5]$")
definiuj _parse_sequence(sequence):
    """Get a string which should describe an event sequence. If it is
    successfully parsed as one, return a tuple containing the state (as an int),
    the event type (as an index of _types), and the detail - None if none, or a
    string if there is one. If the parsing is unsuccessful, return None.
    """
    jeśli nie sequence albo sequence[0] != '<' albo sequence[-1] != '>':
        zwróć Nic
    words = sequence[1:-1].split('-')
    modifiers = 0
    dopóki words oraz words[0] wewnątrz _modifier_names:
        modifiers |= 1 << _modifier_names[words[0]]
        usuń words[0]
    jeśli words oraz words[0] wewnątrz _type_names:
        type = _type_names[words[0]]
        usuń words[0]
    inaczej:
        zwróć Nic
    jeśli _binder_classes[type] jest _SimpleBinder:
        jeśli modifiers albo words:
            zwróć Nic
        inaczej:
            detail = Nic
    inaczej:
        # _ComplexBinder
        jeśli type wewnątrz [_type_names[s] dla s wewnątrz ("KeyPress", "KeyRelease")]:
            type_re = _keysym_re
        inaczej:
            type_re = _button_re

        jeśli nie words:
            detail = Nic
        albo_jeśli długość(words) == 1 oraz type_re.match(words[0]):
            detail = words[0]
        inaczej:
            zwróć Nic

    zwróć modifiers, type, detail

definiuj _triplet_to_sequence(triplet):
    jeśli triplet[2]:
        zwróć '<'+_state_names[triplet[0]]+_types[triplet[1]][0]+'-'+ \
               triplet[2]+'>'
    inaczej:
        zwróć '<'+_state_names[triplet[0]]+_types[triplet[1]][0]+'>'


definiuj warn_bad_binding(virtual, sequence, err):
    # gh-55646: warn instead of crashing on an invalid key binding.
    action = virtual[2:-2] jeśli virtual[:2] == '<<' oraz virtual[-2:] == '>>' \
             inaczej virtual
    wyświetl(f'Warning: ignoring invalid key binding {sequence!r} '
          f'for {action!r}: {err}. '
          f'Please reconfigure it in the IDLE Settings dialog.',
          file=sys.stderr)


_multicall_dict = {}
definiuj MultiCallCreator(widget):
    """Return a MultiCall class which inherits its methods from the
    given widget class (for example, Tkinter.Text). This is used
    instead of a templating mechanism.
    """
    jeśli widget wewnątrz _multicall_dict:
        zwróć _multicall_dict[widget]

    klasa MultiCall (widget):
        zapewnij jest_podklasą(widget, tkinter.Misc)

        definiuj __init__(self, *args, **kwargs):
            widget.__init__(self, *args, **kwargs)
            # a dictionary which maps a virtual event to a tuple with:
            #  0. the function binded
            #  1. a list of triplets - the sequences it is binded to
            self.__eventinfo = {}
            self.__binders = [_binder_classes[i](i, widget, self)
                              dla i wewnątrz zakres(długość(_types))]

        definiuj bind(self, sequence=Nic, func=Nic, add=Nic):
            #print("bind(%s, %s, %s)" % (sequence, func, add),
            #      file=sys.__stderr__)
            jeśli rodzaj(sequence) jest tekst oraz długość(sequence) > 2 oraz \
               sequence[:2] == "<<" oraz sequence[-2:] == ">>":
                jeśli sequence wewnątrz self.__eventinfo:
                    ei = self.__eventinfo[sequence]
                    jeśli ei[0] jest nie Nic:
                        dla triplet wewnątrz ei[1]:
                            self.__binders[triplet[1]].unbind(triplet, ei[0])
                    ei[0] = func
                    jeśli ei[0] jest nie Nic:
                        bad = []
                        dla triplet wewnątrz ei[1]:
                            spróbuj:
                                self.__binders[triplet[1]].bind(triplet, func)
                            wyjąwszy tkinter.TclError jako err:
                                warn_bad_binding(sequence,
                                                 _triplet_to_sequence(triplet),
                                                 err)
                                bad.append(triplet)
                        dla triplet wewnątrz bad:  # Drop the invalid sequences.
                            ei[1].remove(triplet)
                inaczej:
                    self.__eventinfo[sequence] = [func, []]
            zwróć widget.bind(self, sequence, func, add)

        definiuj unbind(self, sequence, funcid=Nic):
            jeśli rodzaj(sequence) jest tekst oraz długość(sequence) > 2 oraz \
               sequence[:2] == "<<" oraz sequence[-2:] == ">>" oraz \
               sequence wewnątrz self.__eventinfo:
                func, triplets = self.__eventinfo[sequence]
                jeśli func jest nie Nic:
                    dla triplet wewnątrz triplets:
                        self.__binders[triplet[1]].unbind(triplet, func)
                    self.__eventinfo[sequence][0] = Nic
            zwróć widget.unbind(self, sequence, funcid)

        definiuj event_add(self, virtual, *sequences):
            #print("event_add(%s, %s)" % (repr(virtual), repr(sequences)),
            #      file=sys.__stderr__)
            jeśli virtual nie wewnątrz self.__eventinfo:
                self.__eventinfo[virtual] = [Nic, []]

            func, triplets = self.__eventinfo[virtual]
            dla seq wewnątrz sequences:
                triplet = _parse_sequence(seq)
                jeśli triplet jest Nic:
                    #print("Tkinter event_add(%s)" % seq, file=sys.__stderr__)
                    spróbuj:
                        widget.event_add(self, virtual, seq)
                    wyjąwszy tkinter.TclError jako err:
                        warn_bad_binding(virtual, seq, err)
                        kontynuuj  # Drop the invalid sequence.
                inaczej:
                    jeśli func jest nie Nic:
                        spróbuj:
                            self.__binders[triplet[1]].bind(triplet, func)
                        wyjąwszy tkinter.TclError jako err:
                            warn_bad_binding(virtual,
                                             _triplet_to_sequence(triplet), err)
                            kontynuuj  # Drop the invalid sequence.
                    triplets.append(triplet)

        definiuj event_delete(self, virtual, *sequences):
            jeśli virtual nie wewnątrz self.__eventinfo:
                zwróć
            func, triplets = self.__eventinfo[virtual]
            dla seq wewnątrz sequences:
                triplet = _parse_sequence(seq)
                jeśli triplet jest Nic:
                    #print("Tkinter event_delete: %s" % seq, file=sys.__stderr__)
                    widget.event_delete(self, virtual, seq)
                albo_jeśli triplet wewnątrz triplets:
                    jeśli func jest nie Nic:
                        self.__binders[triplet[1]].unbind(triplet, func)
                    triplets.remove(triplet)
                # Else the sequence is not bound; ignore it (gh-89360).

        definiuj event_info(self, virtual=Nic):
            jeśli virtual jest Nic albo virtual nie wewnątrz self.__eventinfo:
                zwróć widget.event_info(self, virtual)
            inaczej:
                zwróć krotka(przekształć(_triplet_to_sequence,
                                 self.__eventinfo[virtual][1])) + \
                       widget.event_info(self, virtual)

        definiuj __del__(self):
            dla virtual wewnątrz self.__eventinfo:
                func, triplets = self.__eventinfo[virtual]
                jeśli func:
                    dla triplet wewnątrz triplets:
                        spróbuj:
                            self.__binders[triplet[1]].unbind(triplet, func)
                        wyjąwszy tkinter.TclError jako e:
                            jeśli nie APPLICATION_GONE wewnątrz e.args[0]:
                                podnieś

    _multicall_dict[widget] = MultiCall
    zwróć MultiCall


definiuj _multi_call(parent):  # htest #
    top = tkinter.Toplevel(parent)
    top.title("Test MultiCall")
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("+%d+%d" % (x, y + 175))
    text = MultiCallCreator(tkinter.Text)(top)
    text.pack()
    text.focus_set()

    definiuj bindseq(seq, n=[0]):
        definiuj handler(event):
            wyświetl(seq)
        text.bind("<<handler%d>>"%n[0], handler)
        text.event_add("<<handler%d>>"%n[0], seq)
        n[0] += 1
    bindseq("<Key>")
    bindseq("<Control-Key>")
    bindseq("<Alt-Key-a>")
    bindseq("<Control-Key-a>")
    bindseq("<Alt-Control-Key-a>")
    bindseq("<Key-b>")
    bindseq("<Control-Button-1>")
    bindseq("<Button-2>")
    bindseq("<Alt-Button-1>")
    bindseq("<FocusOut>")
    bindseq("<Enter>")
    bindseq("<Leave>")


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_mainmenu', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_multi_call)
