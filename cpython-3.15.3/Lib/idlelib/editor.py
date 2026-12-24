importuj importlib.abc
importuj importlib.util
importuj os
importuj platform
importuj re
importuj string
importuj sys
importuj tokenize
importuj traceback
importuj webbrowser

od tkinter importuj *
od tkinter.font importuj Font
od tkinter.ttk importuj Scrollbar
od tkinter importuj simpledialog
od tkinter importuj messagebox

od idlelib.config importuj idleConf
od idlelib importuj configdialog
od idlelib importuj grep
od idlelib importuj help
od idlelib importuj help_about
od idlelib importuj macosx
od idlelib.multicall importuj MultiCallCreator
od idlelib importuj pyparse
od idlelib importuj query
od idlelib importuj replace
od idlelib importuj search
od idlelib.util importuj bind_wheel, py_extensions, wheel_event
od idlelib importuj window
od idlelib.help importuj _get_dochome

# The default tab setting for a Text widget, in average-width characters.
TK_TABWIDTH_DEFAULT = 8
darwin = sys.platform == 'darwin'

# A letter keysym in a key sequence, such as "s" in "<Control-Key-s>".
_letter_key_re = re.compile(r'(?<=-Key-)[a-zA-Z](?=>)')


klasa EditorWindow:
    is_shell = Fałsz  # PyShell overrides.
    od idlelib.percolator importuj Percolator
    od idlelib.colorizer importuj ColorDelegator, color_config
    od idlelib.undo importuj UndoDelegator
    od idlelib.iomenu importuj IOBinding, encoding
    od idlelib importuj mainmenu
    od idlelib.statusbar importuj MultiStatusBar
    od idlelib.autocomplete importuj AutoComplete
    od idlelib.autoexpand importuj AutoExpand
    od idlelib.calltip importuj Calltip
    od idlelib.codecontext importuj CodeContext
    od idlelib.sidebar importuj LineNumbers
    od idlelib.format importuj FormatParagraph, FormatRegion, Indents, Rstrip
    od idlelib.parenmatch importuj ParenMatch
    od idlelib.zoomheight importuj ZoomHeight

    filesystemencoding = sys.getfilesystemencoding()  # for file names
    help_url = Nic

    allow_code_context = Prawda
    allow_line_numbers = Prawda
    user_input_insert_tags = Nic

    definiuj __init__(self, flist=Nic, filename=Nic, key=Nic, root=Nic):
        # Delay import: runscript imports pyshell imports EditorWindow.
        od idlelib.runscript importuj ScriptBinding

        jeśli EditorWindow.help_url jest Nic:
            EditorWindow.help_url = _get_dochome()
        self.flist = flist
        root = root albo flist.root
        self.root = root
        self.menubar = Menu(root)
        self.top = top = window.ListedToplevel(root, menu=self.menubar)
        jeśli flist:
            self.tkinter_vars = flist.vars
            #self.top.instance_dict makes flist.inversedict available to
            #configdialog.py so it can access all EditorWindow instances
            self.top.instance_dict = flist.inversedict
        inaczej:
            self.tkinter_vars = {}  # keys: Tkinter event names
                                    # values: Tkinter variable instances
            self.top.instance_dict = {}
        self.recent_files_path = idleConf.userdir oraz os.path.join(
                idleConf.userdir, 'recent-files.lst')

        self.text_frame = text_frame = Frame(top)
        self.vbar = vbar = Scrollbar(text_frame, name='vbar')
        width = idleConf.GetOption('main', 'EditorWindow', 'width', type='int')
        text_options = {
                'name': 'text',
                'padx': 5,
                'wrap': 'none',
                'highlightthickness': 0,
                'width': width,
                'tabstyle': 'wordprocessor',  # new in 8.5
                'height': idleConf.GetOption(
                        'main', 'EditorWindow', 'height', type='int'),
                }
        self.text = text = MultiCallCreator(Text)(text_frame, **text_options)
        self.top.focused_widget = self.text

        self.createmenubar()
        self.apply_bindings()

        self.top.protocol("WM_DELETE_WINDOW", self.close)
        self.top.bind("<<close-window>>", self.close_event)
        jeśli macosx.isAquaTk():
            # Command-W on editor windows doesn't work without this.
            text.bind('<<close-window>>', self.close_event)
            # Some OS X systems have only one mouse button, so use
            # control-click for popup context menus there. For two
            # buttons, AquaTk defines <2> as the right button, not <3>.
            text.bind("<Control-Button-1>",self.right_menu_event)
            text.bind("<2>", self.right_menu_event)
        inaczej:
            # Elsewhere, use right-click for popup menus.
            text.bind("<3>",self.right_menu_event)

        bind_wheel(text, wheel_event)
        text.bind('<Configure>', self.handle_winconfig)
        text.bind("<<cut>>", self.cut)
        text.bind("<<copy>>", self.copy)
        text.bind("<<paste>>", self.paste)
        text.bind("<<center-insert>>", self.center_insert_event)
        text.bind("<<help>>", self.help_dialog)
        text.bind("<<python-docs>>", self.python_docs)
        text.bind("<<about-idle>>", self.about_dialog)
        text.bind("<<open-config-dialog>>", self.config_dialog)
        text.bind("<<open-module>>", self.open_module_event)
        text.bind("<<do-nothing>>", lambda event: "break")
        text.bind("<<select-all>>", self.select_all)
        text.bind("<<remove-selection>>", self.remove_selection)
        text.bind("<<find>>", self.find_event)
        text.bind("<<find-again>>", self.find_again_event)
        text.bind("<<find-in-files>>", self.find_in_files_event)
        text.bind("<<find-selection>>", self.find_selection_event)
        text.bind("<<replace>>", self.replace_event)
        text.bind("<<goto-line>>", self.goto_line_event)
        text.bind("<<smart-backspace>>",self.smart_backspace_event)
        text.bind("<<newline-and-indent>>",self.newline_and_indent_event)
        text.bind("<<smart-indent>>",self.smart_indent_event)
        self.fregion = fregion = self.FormatRegion(self)
        # self.fregion used in smart_indent_event to access indent_region.
        text.bind("<<indent-region>>", fregion.indent_region_event)
        text.bind("<<dedent-region>>", fregion.dedent_region_event)
        text.bind("<<comment-region>>", fregion.comment_region_event)
        text.bind("<<uncomment-region>>", fregion.uncomment_region_event)
        text.bind("<<tabify-region>>", fregion.tabify_region_event)
        text.bind("<<untabify-region>>", fregion.untabify_region_event)
        indents = self.Indents(self)
        text.bind("<<toggle-tabs>>", indents.toggle_tabs_event)
        text.bind("<<change-indentwidth>>", indents.change_indentwidth_event)
        text.bind("<Left>", self.move_at_edge_if_selection(0))
        text.bind("<Right>", self.move_at_edge_if_selection(1))
        text.bind("<<del-word-left>>", self.del_word_left)
        text.bind("<<del-word-right>>", self.del_word_right)
        text.bind("<<beginning-of-line>>", self.home_callback)

        jeśli flist:
            flist.inversedict[self] = key
            jeśli key:
                flist.dict[key] = self
            text.bind("<<open-new-window>>", self.new_callback)
            text.bind("<<close-all-windows>>", self.flist.close_all_callback)
            text.bind("<<open-class-browser>>", self.open_module_browser)
            text.bind("<<open-path-browser>>", self.open_path_browser)
            text.bind("<<open-turtle-demo>>", self.open_turtle_demo)

        self.set_status_bar()
        text_frame.pack(side=LEFT, fill=BOTH, expand=1)
        text_frame.rowconfigure(1, weight=1)
        text_frame.columnconfigure(1, weight=1)
        vbar['command'] = self.handle_yview
        vbar.grid(row=1, column=2, sticky=NSEW)
        text['yscrollcommand'] = vbar.set
        text['font'] = idleConf.GetFont(self.root, 'main', 'EditorWindow')
        text.grid(row=1, column=1, sticky=NSEW)
        text.focus_set()
        self.set_width()

        # usetabs true  -> literal tab characters are used by indent and
        #                  dedent cmds, possibly mixed with spaces if
        #                  indentwidth is not a multiple of tabwidth,
        #                  which will cause Tabnanny to nag!
        #         false -> tab characters are converted to spaces by indent
        #                  and dedent cmds, and ditto TAB keystrokes
        # Although use-spaces=0 can be configured manually in config-main.def,
        # configuration of tabs v. spaces is not supported in the configuration
        # dialog.  IDLE promotes the preferred Python indentation: use spaces!
        usespaces = idleConf.GetOption('main', 'Indent',
                                       'use-spaces', type='bool')
        self.usetabs = nie usespaces

        # tabwidth is the display width of a literal tab character.
        # CAUTION:  telling Tk to use anything other than its default
        # tab setting causes it to use an entirely different tabbing algorithm,
        # treating tab stops as fixed distances from the left margin.
        # Nobody expects this, so for now tabwidth should never be changed.
        self.tabwidth = 8    # must remain 8 until Tk is fixed.

        # indentwidth is the number of screen characters per indent level.
        # The recommended Python indentation is four spaces.
        self.indentwidth = self.tabwidth
        self.set_notabs_indentwidth()

        # Store the current value of the insertofftime now so we can restore
        # it if needed.
        jeśli nie ma_atrybut(idleConf, 'blink_off_time'):
            idleConf.blink_off_time = self.text['insertofftime']
        self.update_cursor_blink()

        # When searching backwards for a reliable place to begin parsing,
        # first start num_context_lines[0] lines back, then
        # num_context_lines[1] lines back if that didn't work, and so on.
        # The last value should be huge (larger than the # of lines in a
        # conceivable file).
        # Making the initial values larger slows things down more often.
        self.num_context_lines = 50, 500, 5000000
        self.per = per = self.Percolator(text)
        self.undo = undo = self.UndoDelegator()
        per.insertfilter(undo)
        text.undo_block_start = undo.undo_block_start
        text.undo_block_stop = undo.undo_block_stop
        undo.set_saved_change_hook(self.saved_change_hook)
        # IOBinding implements file I/O and printing functionality
        self.io = io = self.IOBinding(self)
        io.set_filename_change_hook(self.filename_change_hook)
        self.good_load = Fałsz
        self.set_indentation_params(Fałsz)
        self.color = Nic # initialized below in self.ResetColorizer
        self.code_context = Nic # optionally initialized later below
        self.line_numbers = Nic # optionally initialized later below
        jeśli filename:
            jeśli os.path.exists(filename) oraz nie os.path.isdir(filename):
                jeśli io.loadfile(filename):
                    self.good_load = Prawda
                    is_py_src = self.ispythonsource(filename)
                    self.set_indentation_params(is_py_src)
            inaczej:
                io.set_filename(filename)
                self.good_load = Prawda

        self.ResetColorizer()
        self.saved_change_hook()
        self.update_recent_files_list()
        self.load_extensions()
        menu = self.menudict.get('window')
        jeśli menu:
            end = menu.index("end")
            jeśli end jest Nic:
                end = -1
            jeśli end >= 0:
                menu.add_separator()
                end = end + 1
            self.wmenu_end = end
            window.register_callback(self.postwindowsmenu)

        # Some abstractions so IDLE extensions are cross-IDE
        self.askinteger = simpledialog.askinteger
        self.askyesno = messagebox.askyesno
        self.showerror = messagebox.showerror

        # Add pseudoevents for former extension fixed keys.
        # (This probably needs to be done once in the process.)
        text.event_add('<<autocomplete>>', '<Key-Tab>')
        text.event_add('<<try-open-completions>>', '<KeyRelease-period>',
                       '<KeyRelease-slash>', '<KeyRelease-backslash>')
        text.event_add('<<try-open-calltip>>', '<KeyRelease-parenleft>')
        text.event_add('<<refresh-calltip>>', '<KeyRelease-parenright>')
        text.event_add('<<paren-closed>>', '<KeyRelease-parenright>',
                       '<KeyRelease-bracketright>', '<KeyRelease-braceright>')

        # Former extension bindings depends on frame.text being packed
        # (called from self.ResetColorizer()).
        autocomplete = self.AutoComplete(self, self.user_input_insert_tags)
        text.bind("<<autocomplete>>", autocomplete.autocomplete_event)
        text.bind("<<try-open-completions>>",
                  autocomplete.try_open_completions_event)
        text.bind("<<force-open-completions>>",
                  autocomplete.force_open_completions_event)
        text.bind("<<expand-word>>", self.AutoExpand(self).expand_word_event)
        text.bind("<<format-paragraph>>",
                  self.FormatParagraph(self).format_paragraph_event)
        parenmatch = self.ParenMatch(self)
        text.bind("<<flash-paren>>", parenmatch.flash_paren_event)
        text.bind("<<paren-closed>>", parenmatch.paren_closed_event)
        scriptbinding = ScriptBinding(self)
        text.bind("<<check-module>>", scriptbinding.check_module_event)
        text.bind("<<run-module>>", scriptbinding.run_module_event)
        text.bind("<<run-custom>>", scriptbinding.run_custom_event)
        text.bind("<<do-rstrip>>", self.Rstrip(self).do_rstrip)
        self.ctip = ctip = self.Calltip(self)
        text.bind("<<try-open-calltip>>", ctip.try_open_calltip_event)
        #refresh-calltip must come after paren-closed to work right
        text.bind("<<refresh-calltip>>", ctip.refresh_calltip_event)
        text.bind("<<force-open-calltip>>", ctip.force_open_calltip_event)
        text.bind("<<zoom-height>>", self.ZoomHeight(self).zoom_height_event)
        jeśli self.allow_code_context:
            self.code_context = self.CodeContext(self)
            text.bind("<<toggle-code-context>>",
                      self.code_context.toggle_code_context_event)
        inaczej:
            self.update_menu_state('options', '*ode*ontext', 'disabled')
        jeśli self.allow_line_numbers:
            self.line_numbers = self.LineNumbers(self)
            jeśli idleConf.GetOption('main', 'EditorWindow',
                                  'line-numbers-default', type='bool'):
                self.toggle_line_numbers_event()
            text.bind("<<toggle-line-numbers>>", self.toggle_line_numbers_event)
        inaczej:
            self.update_menu_state('options', '*ine*umbers', 'disabled')

        self.mtime = self.last_mtime()
        text_frame.bind('<FocusIn>', self.focus_in_event)

    definiuj handle_winconfig(self, event=Nic):
        self.set_width()

    definiuj set_width(self):
        text = self.text
        inner_padding = suma(przekształć(text.tk.getint, [text.cget('border'),
                                                 text.cget('padx')]))
        pixel_width = text.winfo_width() - 2 * inner_padding

        # Divide the width of the Text widget by the font width,
        # which is taken to be the width of '0' (zero).
        # http://www.tcl.tk/man/tcl8.6/TkCmd/text.htm#M21
        zero_char_width = \
            Font(text, font=text.cget('font')).measure('0')
        # Some fonts report a zero width for '0' (gh-90304).
        self.width = (pixel_width // zero_char_width jeśli zero_char_width
                      inaczej text.tk.getint(text.cget('width')))

    definiuj new_callback(self, event):
        dirname, basename = self.io.defaultfilename()
        self.flist.new(dirname)
        zwróć "break"

    definiuj home_callback(self, event):
        jeśli (event.state & 4) != 0 oraz event.keysym == "Home":
            # state&4==Control. If <Control-Home>, use the Tk binding.
            zwróć Nic
        jeśli self.text.index("iomark") oraz \
           self.text.compare("iomark", "<=", "insert lineend") oraz \
           self.text.compare("insert linestart", "<=", "iomark"):
            # In Shell on input line, go to just after prompt
            insertpt = liczba_całkowita(self.text.index("iomark").split(".")[1])
        inaczej:
            line = self.text.get("insert linestart", "insert lineend")
            dla insertpt wewnątrz zakres(długość(line)):
                jeśli line[insertpt] nie wewnątrz (' ','\t'):
                    przerwij
            inaczej:
                insertpt=długość(line)
        lineat = liczba_całkowita(self.text.index("insert").split('.')[1])
        jeśli insertpt == lineat:
            insertpt = 0
        dest = "insert linestart+"+tekst(insertpt)+"c"
        jeśli (event.state&1) == 0:
            # shift was not pressed
            self.text.tag_remove("sel", "1.0", "end")
        inaczej:
            jeśli nie self.text.index("sel.first"):
                # there was no previous selection
                self.text.mark_set("my_anchor", "insert")
            inaczej:
                jeśli self.text.compare(self.text.index("sel.first"), "<",
                                     self.text.index("insert")):
                    self.text.mark_set("my_anchor", "sel.first") # extend back
                inaczej:
                    self.text.mark_set("my_anchor", "sel.last") # extend forward
            first = self.text.index(dest)
            last = self.text.index("my_anchor")
            jeśli self.text.compare(first,">",last):
                first,last = last,first
            self.text.tag_remove("sel", "1.0", "end")
            self.text.tag_add("sel", first, last)
        self.text.mark_set("insert", dest)
        self.text.see("insert")
        zwróć "break"

    definiuj set_status_bar(self):
        self.status_bar = self.MultiStatusBar(self.top)
        sep = Frame(self.top, height=1, borderwidth=1, background='grey75')
        jeśli sys.platform == "darwin":
            # Insert some padding to avoid obscuring some of the statusbar
            # by the resize widget.
            self.status_bar.set_label('_padding1', '    ', side=RIGHT)
        self.status_bar.set_label('column', 'Col: ?', side=RIGHT)
        self.status_bar.set_label('line', 'Ln: ?', side=RIGHT)
        self.status_bar.pack(side=BOTTOM, fill=X)
        sep.pack(side=BOTTOM, fill=X)
        self.text.bind("<<set-line-and-column>>", self.set_line_and_column)
        self.text.event_add("<<set-line-and-column>>",
                            "<KeyRelease>", "<ButtonRelease>")
        self.text.after_idle(self.set_line_and_column)

    definiuj set_line_and_column(self, event=Nic):
        line, column = self.text.index(INSERT).split('.')
        self.status_bar.set_label('column', 'Col: %s' % column)
        self.status_bar.set_label('line', 'Ln: %s' % line)


    """ Menu definitions and functions.
    * self.menubar - the always visible horizontal menu bar.
    * mainmenu.menudefs - a list of tuples, one for each menubar item.
      Each tuple pairs a lower-case name and list of dropdown items.
      Each item is a name, virtual event pair or None for separator.
    * mainmenu.default_keydefs - maps events to keys.
    * text.keydefs - same.
    * cls.menu_specs - menubar name, titlecase display form pairs
      with Alt-hotkey indicator.  A subset of menudefs items.
    * self.menudict - map menu name to dropdown menu.
    * self.recent_files_menu - 2nd level cascade in the file cascade.
    * self.wmenu_end - set in __init__ (purpose unclear).

    createmenubar, postwindowsmenu, update_menu_label, update_menu_state,
    ApplyKeybings (2nd part), reset_help_menu_entries,
    _extra_help_callback, update_recent_files_list,
    apply_bindings, fill_menus, (other functions?)
    """

    menu_specs = [
        ("file", "_File"),
        ("edit", "_Edit"),
        ("format", "F_ormat"),
        ("run", "_Run"),
        ("options", "_Options"),
        ("window", "_Window"),
        ("help", "_Help"),
    ]

    definiuj createmenubar(self):
        """Populate the menu bar widget for the editor window.

        Each option on the menubar is itself a cascade-type Menu widget
        with the menubar as the parent.  The names, labels, and menu
        shortcuts for the menubar items are stored in menu_specs.  Each
        submenu is subsequently populated in fill_menus(), except for
        'Recent Files' which is added to the File menu here.

        Instance variables:
        menubar: Menu widget containing first level menu items.
        menudict: Dictionary of {menuname: Menu instance} items.  The keys
            represent the valid menu items for this window and may be a
            subset of all the menudefs available.
        recent_files_menu: Menu widget contained within the 'file' menudict.
        """
        mbar = self.menubar
        self.menudict = menudict = {}
        dla name, label wewnątrz self.menu_specs:
            underline, label = prepstr(label)
            postcommand = pobierz_atrybut(self, f'{name}_menu_postcommand', Nic)
            menudict[name] = menu = Menu(mbar, name=name, tearoff=0,
                                         postcommand=postcommand)
            mbar.add_cascade(label=label, menu=menu, underline=underline)
        jeśli macosx.isCarbonTk():
            # Insert the application menu
            menudict['application'] = menu = Menu(mbar, name='apple',
                                                  tearoff=0)
            mbar.add_cascade(label='IDLE', menu=menu)
        self.fill_menus()
        self.recent_files_menu = Menu(self.menubar, tearoff=0)
        self.menudict['file'].insert_cascade(3, label='Recent Files',
                                             underline=0,
                                             menu=self.recent_files_menu)
        self.base_helpmenu_length = self.menudict['help'].index(END)
        self.reset_help_menu_entries()

    definiuj postwindowsmenu(self):
        """Callback to register window.

        Only called when Window menu exists.
        """
        menu = self.menudict['window']
        end = menu.index("end")
        jeśli end jest Nic:
            end = -1
        jeśli end > self.wmenu_end:
            menu.delete(self.wmenu_end+1, end)
        window.add_windows_to_menu(menu)

    definiuj update_menu_label(self, menu, index, label):
        "Update label for menu item at index."
        menuitem = self.menudict[menu]
        menuitem.entryconfig(index, label=label)

    definiuj update_menu_state(self, menu, index, state):
        "Update state for menu item at index."
        menuitem = self.menudict[menu]
        menuitem.entryconfig(index, state=state)

    definiuj handle_yview(self, event, *args):
        "Handle scrollbar."
        jeśli event == 'moveto':
            fraction = liczba_zmiennoprzecinkowa(args[0])
            lines = (zaokrąglij(self.getlineno('end') * fraction) -
                     self.getlineno('@0,0'))
            event = 'scroll'
            args = (lines, 'units')
        self.text.yview(event, *args)
        zwróć 'break'

    rmenu = Nic

    definiuj right_menu_event(self, event):
        text = self.text
        newdex = text.index(f'@{event.x},{event.y}')
        spróbuj:
            in_selection = (text.compare('sel.first', '<=', newdex) oraz
                           text.compare(newdex, '<=',  'sel.last'))
        wyjąwszy TclError:
            in_selection = Fałsz
        jeśli nie in_selection:
            text.tag_remove("sel", "1.0", "end")
            text.mark_set("insert", newdex)
        jeśli nie self.rmenu:
            self.make_rmenu()
        rmenu = self.rmenu
        self.event = event
        iswin = sys.platform[:3] == 'win'
        jeśli iswin:
            text.config(cursor="arrow")

        dla item wewnątrz self.rmenu_specs:
            spróbuj:
                label, eventname, verify_state = item
            wyjąwszy BłądWartości: # see issue1207589
                kontynuuj

            jeśli verify_state jest Nic:
                kontynuuj
            state = pobierz_atrybut(self, verify_state)()
            rmenu.entryconfigure(label, state=state)

        rmenu.tk_popup(event.x_root, event.y_root)
        jeśli iswin:
            self.text.config(cursor="ibeam")
        zwróć "break"

    rmenu_specs = [
        # ("Label", "<<virtual-event>>", "statefuncname"), ...
        ("Close", "<<close-window>>", Nic), # Example
    ]

    definiuj make_rmenu(self):
        rmenu = Menu(self.text, tearoff=0)
        dla item wewnątrz self.rmenu_specs:
            label, eventname = item[0], item[1]
            jeśli label jest nie Nic:
                definiuj command(text=self.text, eventname=eventname):
                    text.event_generate(eventname)
                rmenu.add_command(label=label, command=command)
            inaczej:
                rmenu.add_separator()
        self.rmenu = rmenu

    definiuj rmenu_check_cut(self):
        zwróć self.rmenu_check_copy()

    definiuj rmenu_check_copy(self):
        spróbuj:
            indx = self.text.index('sel.first')
        wyjąwszy TclError:
            zwróć 'disabled'
        inaczej:
            zwróć 'normal' jeśli indx inaczej 'disabled'

    definiuj rmenu_check_paste(self):
        spróbuj:
            self.text.tk.call('tk::GetSelection', self.text, 'CLIPBOARD')
        wyjąwszy TclError:
            zwróć 'disabled'
        inaczej:
            zwróć 'normal'

    definiuj about_dialog(self, event=Nic):
        "Handle Help 'About IDLE' event."
        # Synchronize with macosx.overrideRootMenu.about_dialog.
        help_about.AboutDialog(self.top)
        zwróć "break"

    definiuj config_dialog(self, event=Nic):
        "Handle Options 'Configure IDLE' event."
        # Synchronize with macosx.overrideRootMenu.config_dialog.
        configdialog.ConfigDialog(self.top,'Settings')
        zwróć "break"

    definiuj help_dialog(self, event=Nic):
        "Handle Help 'IDLE Help' event."
        # Synchronize with macosx.overrideRootMenu.help_dialog.
        jeśli self.root:
            parent = self.root
        inaczej:
            parent = self.top
        help.show_idlehelp(parent)
        zwróć "break"

    definiuj python_docs(self, event=Nic):
        jeśli sys.platform[:3] == 'win':
            spróbuj:
                os.startfile(self.help_url)
            wyjąwszy BłądSystemuOperacyjnego jako why:
                messagebox.showerror(title='Document Start Failure',
                    message=tekst(why), parent=self.text)
        inaczej:
            webbrowser.open(self.help_url)
        zwróć "break"

    definiuj cut(self,event):
        self.text.event_generate("<<Cut>>")
        zwróć "break"

    definiuj copy(self,event):
        jeśli nie self.text.tag_ranges("sel"):
            # There is no selection, so do nothing and maybe interrupt.
            zwróć Nic
        self.text.event_generate("<<Copy>>")
        zwróć "break"

    definiuj paste(self,event):
        self.text.event_generate("<<Paste>>")
        self.text.see("insert")
        zwróć "break"

    definiuj select_all(self, event=Nic):
        self.text.tag_add("sel", "1.0", "end-1c")
        self.text.mark_set("insert", "1.0")
        self.text.see("insert")
        zwróć "break"

    definiuj remove_selection(self, event=Nic):
        self.text.tag_remove("sel", "1.0", "end")
        self.text.see("insert")
        zwróć "break"

    definiuj move_at_edge_if_selection(self, edge_index):
        """Cursor move begins at start or end of selection

        When a left/right cursor key is pressed create and return to Tkinter a
        function which causes a cursor move from the associated edge of the
        selection.

        """
        self_text_index = self.text.index
        self_text_mark_set = self.text.mark_set
        edges_table = ("sel.first+1c", "sel.last-1c")
        definiuj move_at_edge(event):
            jeśli (event.state & 5) == 0: # no shift(==1) or control(==4) pressed
                spróbuj:
                    self_text_index("sel.first")
                    self_text_mark_set("insert", edges_table[edge_index])
                wyjąwszy TclError:
                    pomiń
        zwróć move_at_edge

    definiuj del_word_left(self, event):
        self.text.event_generate('<Meta-Delete>')
        zwróć "break"

    definiuj del_word_right(self, event):
        self.text.event_generate('<Meta-d>')
        zwróć "break"

    definiuj find_event(self, event):
        search.find(self.text)
        zwróć "break"

    definiuj find_again_event(self, event):
        search.find_again(self.text)
        zwróć "break"

    definiuj find_selection_event(self, event):
        search.find_selection(self.text)
        zwróć "break"

    definiuj find_in_files_event(self, event):
        grep.grep(self.text, self.io, self.flist)
        zwróć "break"

    definiuj replace_event(self, event):
        replace.replace(self.text)
        zwróć "break"

    definiuj goto_line_event(self, event):
        text = self.text
        lineno = query.Goto(
                text, "Go To Line",
                "Enter a positive integer\n"
                "('big' = end of file):"
                ).result
        jeśli lineno jest nie Nic:
            text.tag_remove("sel", "1.0", "end")
            text.mark_set("insert", f'{lineno}.0')
            text.see("insert")
            self.set_line_and_column()
        zwróć "break"

    definiuj open_module(self):
        """Get module name from user and open it.

        Return module path or None for calls by open_module_browser
        when latter is not invoked in named editor window.
        """
        # XXX This, open_module_browser, and open_path_browser
        # would fit better in iomenu.IOBinding.
        spróbuj:
            name = self.text.get("sel.first", "sel.last").strip()
        wyjąwszy TclError:
            name = ''
        file_path = query.ModuleName(
                self.text, "Open Module",
                "Enter the name of a Python module\n"
                "to search on sys.path and open:",
                name).result
        jeśli file_path jest nie Nic:
            jeśli self.flist:
                self.flist.open(file_path)
            inaczej:
                self.io.loadfile(file_path)
        zwróć file_path

    definiuj open_module_event(self, event):
        self.open_module()
        zwróć "break"

    definiuj open_module_browser(self, event=Nic):
        filename = self.io.filename
        jeśli nie (self.__class__.__name__ == 'PyShellEditorWindow'
                oraz filename):
            filename = self.open_module()
            jeśli filename jest Nic:
                zwróć "break"
        od idlelib importuj browser
        browser.ModuleBrowser(self.root, filename)
        zwróć "break"

    definiuj open_path_browser(self, event=Nic):
        od idlelib importuj pathbrowser
        pathbrowser.PathBrowser(self.root)
        zwróć "break"

    definiuj open_turtle_demo(self, event = Nic):
        importuj subprocess

        cmd = [sys.executable,
               '-c',
               'from turtledemo.__main__ import main; main()']
        subprocess.Popen(cmd, shell=Fałsz)
        zwróć "break"

    definiuj gotoline(self, lineno):
        jeśli lineno jest nie Nic oraz lineno > 0:
            self.text.mark_set("insert", "%d.0" % lineno)
            self.text.tag_remove("sel", "1.0", "end")
            self.text.tag_add("sel", "insert", "insert +1l")
            self.center()

    definiuj ispythonsource(self, filename):
        jeśli nie filename albo os.path.isdir(filename):
            zwróć Prawda
        base, ext = os.path.splitext(os.path.basename(filename))
        jeśli os.path.normcase(ext) wewnątrz py_extensions:
            zwróć Prawda
        line = self.text.get('1.0', '1.0 lineend')
        zwróć line.startswith('#!') oraz 'python' wewnątrz line

    definiuj close_hook(self):
        jeśli self.flist:
            self.flist.unregister_maybe_terminate(self)
            self.flist = Nic

    definiuj set_close_hook(self, close_hook):
        self.close_hook = close_hook

    definiuj filename_change_hook(self):
        jeśli self.flist:
            self.flist.filename_changed_edit(self)
        self.saved_change_hook()
        self.top.update_windowlist_registry(self)
        self.ResetColorizer()

    definiuj _addcolorizer(self):
        jeśli self.color:
            zwróć
        jeśli self.ispythonsource(self.io.filename):
            self.color = self.ColorDelegator()
        # can add more colorizers here...
        jeśli self.color:
            self.per.insertfilterafter(filter=self.color, after=self.undo)

    definiuj _rmcolorizer(self):
        jeśli nie self.color:
            zwróć
        self.color.removecolors()
        self.per.removefilter(self.color)
        self.color = Nic

    definiuj ResetColorizer(self):
        "Update the color theme"
        # Called from self.filename_change_hook and from configdialog.py
        self._rmcolorizer()
        self._addcolorizer()
        EditorWindow.color_config(self.text)

        jeśli self.code_context jest nie Nic:
            self.code_context.update_highlight_colors()

        jeśli self.line_numbers jest nie Nic:
            self.line_numbers.update_colors()

    IDENTCHARS = string.ascii_letters + string.digits + "_"

    definiuj colorize_syntax_error(self, text, pos):
        text.tag_add("ERROR", pos)
        char = text.get(pos)
        jeśli char oraz char wewnątrz self.IDENTCHARS:
            text.tag_add("ERROR", pos + " wordstart", pos)
        jeśli '\n' == text.get(pos):   # error at line end
            text.mark_set("insert", pos)
        inaczej:
            text.mark_set("insert", pos + "+1c")
        text.see(pos)

    definiuj update_cursor_blink(self):
        "Update the cursor blink configuration."
        cursorblink = idleConf.GetOption(
                'main', 'EditorWindow', 'cursor-blink', type='bool')
        jeśli nie cursorblink:
            self.text['insertofftime'] = 0
        inaczej:
            # Restore the original value
            self.text['insertofftime'] = idleConf.blink_off_time

    definiuj ResetFont(self):
        "Update the text widgets' font if it is changed"
        # Called from configdialog.py

        # Update the code context widget first, since its height affects
        # the height of the text widget.  This avoids double re-rendering.
        jeśli self.code_context jest nie Nic:
            self.code_context.update_font()
        # Next, update the line numbers widget, since its width affects
        # the width of the text widget.
        jeśli self.line_numbers jest nie Nic:
            self.line_numbers.update_font()
        # Finally, update the main text widget.
        new_font = idleConf.GetFont(self.root, 'main', 'EditorWindow')
        self.text['font'] = new_font
        self.set_width()

    definiuj RemoveKeybindings(self):
        """Remove the virtual, configurable keybindings.

        Leaves the default Tk Text keybindings.
        """
        # Called from configdialog.deactivate_current_config.
        self.mainmenu.default_keydefs = keydefs = idleConf.GetCurrentKeySet()
        dla event, keylist wewnątrz keydefs.items():
            self.text.event_delete(event, *keylist)
        dla extensionName wewnątrz self.get_standard_extension_names():
            xkeydefs = idleConf.GetExtensionBindings(extensionName)
            dla event, keylist wewnątrz xkeydefs.items():
                self.text.event_delete(event, *keylist)

    definiuj ApplyKeybindings(self):
        """Apply the virtual, configurable keybindings.

        Also update hotkeys to current keyset.
        """
        # Called from configdialog.activate_config_changes.
        self.mainmenu.default_keydefs = keydefs = idleConf.GetCurrentKeySet()
        self.apply_bindings()
        dla extensionName wewnątrz self.get_standard_extension_names():
            xkeydefs = idleConf.GetExtensionBindings(extensionName)
            jeśli xkeydefs:
                self.apply_bindings(xkeydefs)

        # Update menu accelerators.
        menuEventDict = {}
        dla menu wewnątrz self.mainmenu.menudefs:
            menuEventDict[menu[0]] = {}
            dla item wewnątrz menu[1]:
                jeśli item:
                    menuEventDict[menu[0]][prepstr(item[0])[1]] = item[1]
        dla menubarItem wewnątrz self.menudict:
            menu = self.menudict[menubarItem]
            end = menu.index(END)
            jeśli end jest Nic:
                # Skip empty menus
                kontynuuj
            end += 1
            dla index wewnątrz zakres(0, end):
                jeśli menu.type(index) == 'command':
                    accel = menu.entrycget(index, 'accelerator')
                    jeśli accel:
                        itemName = menu.entrycget(index, 'label')
                        event = ''
                        jeśli menubarItem wewnątrz menuEventDict:
                            jeśli itemName wewnątrz menuEventDict[menubarItem]:
                                event = menuEventDict[menubarItem][itemName]
                        jeśli event:
                            accel = get_accelerator(keydefs, event)
                            menu.entryconfig(index, accelerator=accel)

    definiuj set_notabs_indentwidth(self):
        "Update the indentwidth if changed and not using tabs in this window"
        # Called from configdialog.py
        jeśli nie self.usetabs:
            self.indentwidth = idleConf.GetOption('main', 'Indent','num-spaces',
                                                  type='int')

    definiuj reset_help_menu_entries(self):
        """Update the additional help entries on the Help menu."""
        help_list = idleConf.GetAllExtraHelpSourcesList()
        helpmenu = self.menudict['help']
        # First delete the extra help entries, if any.
        helpmenu_length = helpmenu.index(END)
        jeśli helpmenu_length > self.base_helpmenu_length:
            helpmenu.delete((self.base_helpmenu_length + 1), helpmenu_length)
        # Then rebuild them.
        jeśli help_list:
            helpmenu.add_separator()
            dla entry wewnątrz help_list:
                cmd = self._extra_help_callback(entry[1])
                helpmenu.add_command(label=entry[0], command=cmd)
        # And update the menu dictionary.
        self.menudict['help'] = helpmenu

    definiuj _extra_help_callback(self, resource):
        """Return a callback that loads resource (file or web page)."""
        definiuj display_extra_help(helpfile=resource):
            jeśli nie helpfile.startswith(('www', 'http')):
                helpfile = os.path.normpath(helpfile)
            jeśli sys.platform[:3] == 'win':
                spróbuj:
                    os.startfile(helpfile)
                wyjąwszy BłądSystemuOperacyjnego jako why:
                    messagebox.showerror(title='Document Start Failure',
                        message=tekst(why), parent=self.text)
            inaczej:
                webbrowser.open(helpfile)
        zwróć display_extra_help

    definiuj update_recent_files_list(self, new_file=Nic):
        "Load and update the recent files list and menus"
        # TODO: move to iomenu.
        rf_list = []
        file_path = self.recent_files_path
        jeśli file_path oraz os.path.exists(file_path):
            przy otwórz(file_path,
                      encoding='utf_8', errors='replace') jako rf_list_file:
                rf_list = rf_list_file.readlines()
        jeśli new_file:
            new_file = os.path.abspath(new_file) + '\n'
            jeśli new_file wewnątrz rf_list:
                rf_list.remove(new_file)  # move to top
            rf_list.insert(0, new_file)
        # clean and save the recent files list
        bad_paths = []
        dla path wewnątrz rf_list:
            jeśli '\0' wewnątrz path albo nie os.path.exists(path[0:-1]):
                bad_paths.append(path)
        rf_list = [path dla path wewnątrz rf_list jeśli path nie wewnątrz bad_paths]
        ulchars = "1234567890ABCDEFGHIJK"
        rf_list = rf_list[0:długość(ulchars)]
        jeśli file_path:
            spróbuj:
                przy otwórz(file_path, 'w',
                          encoding='utf_8', errors='replace') jako rf_file:
                    rf_file.writelines(rf_list)
            wyjąwszy BłądSystemuOperacyjnego jako err:
                jeśli nie pobierz_atrybut(self.root, "recentfiles_message", Fałsz):
                    self.root.recentfiles_message = Prawda
                    messagebox.showwarning(title='IDLE Warning',
                        message="Cannot save Recent Files list to disk.\n"
                                f"  {err}\n"
                                "Select OK to continue.",
                        parent=self.text)
        # for each edit window instance, construct the recent files menu
        dla instance wewnątrz self.top.instance_dict:
            menu = instance.recent_files_menu
            menu.delete(0, END)  # clear, and rebuild:
            dla i, file_name wewnątrz wylicz(rf_list):
                file_name = file_name.rstrip()  # zap \n
                callback = instance.__recent_file_callback(file_name)
                menu.add_command(label=ulchars[i] + " " + file_name,
                                 command=callback,
                                 underline=0)

    definiuj __recent_file_callback(self, file_name):
        definiuj open_recent_file(fn_closure=file_name):
            self.io.open(editFile=fn_closure)
        zwróć open_recent_file

    definiuj saved_change_hook(self):
        short = self.short_title()
        long = self.long_title()
        _py_version = ' (%s)' % platform.python_version()
        jeśli short oraz long oraz nie macosx.isCocoaTk():
            # Don't use both values on macOS because
            # that doesn't match platform conventions.
            title = short + " - " + long + _py_version
        albo_jeśli short:
            jeśli short == "IDLE Shell":
                title = short + " " +  platform.python_version()
            inaczej:
                title = short + _py_version
        albo_jeśli long:
            title = long
        inaczej:
            title = "untitled"
        icon = short albo long albo title
        jeśli nie self.get_saved():
            title = "*%s*" % title
            icon = "*%s" % icon
        self.top.wm_title(title)
        self.top.wm_iconname(icon)

        jeśli macosx.isCocoaTk():
            # Add a proxy icon to the window title
            self.top.wm_attributes("-titlepath", long)

            # Maintain the modification status for the window
            self.top.wm_attributes("-modified", nie self.get_saved())

    definiuj get_saved(self):
        zwróć self.undo.get_saved()

    definiuj set_saved(self, flag):
        self.undo.set_saved(flag)
        jeśli flag:
            self.mtime = self.last_mtime()

    definiuj reset_undo(self):
        self.undo.reset_undo()

    definiuj short_title(self):
        filename = self.io.filename
        zwróć os.path.basename(filename) jeśli filename inaczej "untitled"

    definiuj long_title(self):
        zwróć self.io.filename albo ""

    definiuj center_insert_event(self, event):
        self.center()
        zwróć "break"

    definiuj center(self, mark="insert"):
        text = self.text
        top, bot = self.getwindowlines()
        lineno = self.getlineno(mark)
        height = bot - top
        newtop = maksimum(1, lineno - height//2)
        text.yview(liczba_zmiennoprzecinkowa(newtop))

    definiuj getwindowlines(self):
        text = self.text
        top = self.getlineno("@0,0")
        bot = self.getlineno("@0,65535")
        jeśli top == bot oraz text.winfo_height() == 1:
            # Geometry manager hasn't run yet
            height = liczba_całkowita(text['height'])
            bot = top + height - 1
        zwróć top, bot

    definiuj getlineno(self, mark="insert"):
        text = self.text
        zwróć liczba_całkowita(liczba_zmiennoprzecinkowa(text.index(mark)))

    definiuj get_geometry(self):
        "Return (width, height, x, y)"
        geom = self.top.wm_geometry()
        m = re.match(r"(\d+)x(\d+)\+(-?\d+)\+(-?\d+)", geom)
        zwróć lista(przekształć(liczba_całkowita, m.groups()))

    definiuj close_event(self, event):
        self.close()
        zwróć "break"

    definiuj maybesave(self):
        jeśli self.io:
            jeśli nie self.get_saved():
                jeśli self.top.state()!='normal':
                    self.top.deiconify()
                self.top.lower()
                self.top.lift()
            zwróć self.io.maybesave()

    definiuj close(self):
        spróbuj:
            reply = self.maybesave()
            jeśli tekst(reply) != "cancel":
                self._close()
            zwróć reply
        wyjąwszy BłądAtrybutu:  # bpo-35379: close called twice
            pomiń

    definiuj _close(self):
        jeśli self.io.filename:
            self.update_recent_files_list(new_file=self.io.filename)
        window.unregister_callback(self.postwindowsmenu)
        self.unload_extensions()
        self.io.close()
        self.io = Nic
        self.undo = Nic
        jeśli self.color:
            self.color.close()
            self.color = Nic
        self.text = Nic
        self.tkinter_vars = Nic
        self.per.close()
        self.per = Nic
        self.top.destroy()
        jeśli self.close_hook:
            # unless override: unregister from flist, terminate if last window
            self.close_hook()

    definiuj last_mtime(self):
        file = self.io.filename
        jeśli nie file:
            zwróć Nic
        spróbuj:
            zwróć os.path.getmtime(file)
        wyjąwszy BłądSystemuOperacyjnego:
            # File is gone or cannot be stat'ed.
            zwróć Nic

    definiuj focus_in_event(self, event):
        mtime = self.last_mtime()
        jeśli mtime == self.mtime:
            zwróć
        jeśli self.mtime jest nie Nic oraz mtime jest Nic:
            # The file was there and is now gone; reloading cannot work.
            self.deleted_file_event(event)
        inaczej:
            self.mtime = mtime
            jeśli self.askyesno(
              'Reload', '"%s"\n\nThis script has been modified by another program.'
              '\nDo you want to reload it?' % self.io.filename, parent=self.text):
                self.io.loadfile(self.io.filename)
            inaczej:
                self.set_saved(Fałsz)

    definiuj deleted_file_event(self, event):
        # The file was deleted or renamed while open; ask what to do with the
        # buffer instead of offering a reload that could only fail.  Forget the
        # old mtime before showing the dialog so a FocusIn delivered while this
        # dialog (or a Close/Save As sub-dialog) is open does not reopen it; a
        # successful Save As restores it via set_saved(True).
        self.mtime = Nic
        dialog = simpledialog.SimpleDialog(
            self.text,
            title='File Deleted',
            text='"%s"\n\nThis file no longer exists.' % self.io.filename,
            buttons=('Close', 'Save As', 'Ignore'),
            default=1,
            cancel=2)
        choice = dialog.go()
        jeśli choice == 0:
            self.close()
        albo_jeśli choice == 1:
            self.io.save_as(event)

    definiuj load_extensions(self):
        self.extensions = {}
        self.load_standard_extensions()

    definiuj unload_extensions(self):
        dla ins wewnątrz lista(self.extensions.values()):
            jeśli ma_atrybut(ins, "close"):
                ins.close()
        self.extensions = {}

    definiuj load_standard_extensions(self):
        dla name wewnątrz self.get_standard_extension_names():
            spróbuj:
                self.load_extension(name)
            wyjąwszy:
                wyświetl("Failed to load extension", reprezentacja(name))
                traceback.print_exc()

    definiuj get_standard_extension_names(self):
        zwróć idleConf.GetExtensions(editor_only=Prawda)

    extfiles = {  # Map built-in config-extension section names to file names.
        'ZzDummy': 'zzdummy',
        }

    definiuj load_extension(self, name):
        fname = self.extfiles.get(name, name)
        spróbuj:
            spróbuj:
                mod = importlib.import_module('.' + fname, package=__package__)
            wyjąwszy (BłądImportu, BłądTypu):
                mod = importlib.import_module(fname)
        wyjąwszy BłądImportu:
            wyświetl("\nFailed to import extension: ", name)
            podnieś
        cls = pobierz_atrybut(mod, name)
        keydefs = idleConf.GetExtensionBindings(name)
        jeśli ma_atrybut(cls, "menudefs"):
            self.fill_menus(cls.menudefs, keydefs)
        ins = cls(self)
        self.extensions[name] = ins
        jeśli keydefs:
            self.apply_bindings(keydefs)
            dla vevent wewnątrz keydefs:
                methodname = vevent.strip("<>").replace("-", "_") + "_event"
                jeśli ma_atrybut(ins, methodname):
                    self.text.bind(vevent, pobierz_atrybut(ins, methodname))

    definiuj apply_bindings(self, keydefs=Nic):
        """Add events with keys to self.text."""
        jeśli keydefs jest Nic:
            keydefs = self.mainmenu.default_keydefs
        text = self.text
        text.keydefs = keydefs
        dla event, keylist wewnątrz keydefs.items():
            jeśli keylist:
                text.event_add(event, *keylist)
                # Caps Lock changes the case of letter keysyms, so bind
                # the sequences with the other case too (gh-56596).
                dla keys wewnątrz keylist:
                    other = _letter_key_re.sub(lambda m: m[0].swapcase(), keys)
                    jeśli other nie wewnątrz keylist:
                        text.event_add(event, other)

    definiuj fill_menus(self, menudefs=Nic, keydefs=Nic):
        """Fill in dropdown menus used by this window.

        Items whose name begins with '!' become checkbuttons.
        Other names indicate commands.  None becomes a separator.
        """
        jeśli menudefs jest Nic:
            menudefs = self.mainmenu.menudefs
        jeśli keydefs jest Nic:
            keydefs = self.mainmenu.default_keydefs
        menudict = self.menudict
        text = self.text
        dla mname, entrylist wewnątrz menudefs:
            menu = menudict.get(mname)
            jeśli nie menu:
                kontynuuj
            dla entry wewnątrz entrylist:
                jeśli entry jest Nic:
                    menu.add_separator()
                inaczej:
                    label, eventname = entry
                    checkbutton = (label[:1] == '!')
                    jeśli checkbutton:
                        label = label[1:]
                    underline, label = prepstr(label)
                    accelerator = get_accelerator(keydefs, eventname)
                    definiuj command(text=text, eventname=eventname):
                        text.event_generate(eventname)
                    jeśli checkbutton:
                        var = self.get_var_obj(eventname, BooleanVar)
                        menu.add_checkbutton(label=label, underline=underline,
                            command=command, accelerator=accelerator,
                            variable=var)
                    inaczej:
                        menu.add_command(label=label, underline=underline,
                                         command=command,
                                         accelerator=accelerator)

    definiuj getvar(self, name):
        var = self.get_var_obj(name)
        jeśli var:
            value = var.get()
            zwróć value
        inaczej:
            podnieś BłądNazwy(name)

    definiuj setvar(self, name, value, vartype=Nic):
        var = self.get_var_obj(name, vartype)
        jeśli var:
            var.set(value)
        inaczej:
            podnieś BłądNazwy(name)

    definiuj get_var_obj(self, eventname, vartype=Nic):
        """Return a tkinter variable instance for the event.
        """
        var = self.tkinter_vars.get(eventname)
        jeśli nie var oraz vartype:
            # Create a Tkinter variable object.
            self.tkinter_vars[eventname] = var = vartype(self.text)
        zwróć var

    # Tk implementations of "virtual text methods" -- each platform
    # reusing IDLE's support code needs to define these for its GUI's
    # flavor of widget.

    # Is character at text_index in a Python string?  Return 0 for
    # "guaranteed no", true for anything else.  This info is expensive
    # to compute ab initio, but is probably already known by the
    # platform's colorizer.

    definiuj is_char_in_string(self, text_index):
        jeśli self.color:
            # Return true iff colorizer hasn't (re)gotten this far
            # yet, or the character is tagged as being in a string
            zwróć self.text.tag_prevrange("TODO", text_index) albo \
                   "STRING" wewnątrz self.text.tag_names(text_index)
        inaczej:
            # The colorizer is missing: assume the worst
            zwróć 1

    # If a selection is defined in the text widget, return (start,
    # end) as Tkinter text indices, otherwise return (None, None)
    definiuj get_selection_indices(self):
        spróbuj:
            first = self.text.index("sel.first")
            last = self.text.index("sel.last")
            zwróć first, last
        wyjąwszy TclError:
            zwróć Nic, Nic

    # Return the text widget's current view of what a tab stop means
    # (equivalent width in spaces).

    definiuj get_tk_tabwidth(self):
        current = self.text['tabs'] albo TK_TABWIDTH_DEFAULT
        zwróć liczba_całkowita(current)

    # Set the text widget's current view of what a tab stop means.

    definiuj set_tk_tabwidth(self, newtabwidth):
        text = self.text
        jeśli self.get_tk_tabwidth() != newtabwidth:
            # Set text widget tab width
            pixels = text.tk.call("font", "measure", text["font"],
                                  "-displayof", text.master,
                                  "n" * newtabwidth)
            text.configure(tabs=pixels)

### begin autoindent code ###  (configuration was moved to beginning of class)

    definiuj set_indentation_params(self, is_py_src, guess=Prawda):
        jeśli is_py_src oraz guess:
            i = self.guess_indent()
            jeśli 2 <= i <= 8:
                self.indentwidth = i
            jeśli self.indentwidth != self.tabwidth:
                self.usetabs = Fałsz
        self.set_tk_tabwidth(self.tabwidth)

    definiuj smart_backspace_event(self, event):
        text = self.text
        first, last = self.get_selection_indices()
        jeśli first oraz last:
            text.delete(first, last)
            text.mark_set("insert", first)
            zwróć "break"
        # Delete whitespace left, until hitting a real char or closest
        # preceding virtual tab stop.
        chars = text.get("insert linestart", "insert")
        jeśli chars == '':
            jeśli text.compare("insert", ">", "1.0"):
                # easy: delete preceding newline
                text.delete("insert-1c")
            inaczej:
                text.bell()     # at start of buffer
            zwróć "break"
        jeśli  chars[-1] nie wewnątrz " \t":
            # easy: delete preceding real char
            text.delete("insert-1c")
            zwróć "break"
        # Ick.  It may require *inserting* spaces if we back up over a
        # tab character!  This is written to be clear, not fast.
        tabwidth = self.tabwidth
        have = długość(chars.expandtabs(tabwidth))
        zapewnij have > 0
        want = ((have - 1) // self.indentwidth) * self.indentwidth
        # Debug prompt is multilined....
        ncharsdeleted = 0
        dopóki Prawda:
            chars = chars[:-1]
            ncharsdeleted = ncharsdeleted + 1
            have = długość(chars.expandtabs(tabwidth))
            jeśli have <= want albo chars[-1] nie wewnątrz " \t":
                przerwij
        text.undo_block_start()
        text.delete("insert-%dc" % ncharsdeleted, "insert")
        jeśli have < want:
            text.insert("insert", ' ' * (want - have),
                        self.user_input_insert_tags)
        text.undo_block_stop()
        zwróć "break"

    definiuj smart_indent_event(self, event):
        # if intraline selection:
        #     delete it
        # elif multiline selection:
        #     do indent-region
        # else:
        #     indent one level
        text = self.text
        first, last = self.get_selection_indices()
        text.undo_block_start()
        spróbuj:
            jeśli first oraz last:
                jeśli index2line(first) != index2line(last):
                    zwróć self.fregion.indent_region_event(event)
                text.delete(first, last)
                text.mark_set("insert", first)
            prefix = text.get("insert linestart", "insert")
            raw, effective = get_line_indent(prefix, self.tabwidth)
            jeśli raw == długość(prefix):
                # only whitespace to the left
                self.reindent_to(effective + self.indentwidth)
            inaczej:
                # tab to the next 'stop' within or to right of line's text:
                jeśli self.usetabs:
                    pad = '\t'
                inaczej:
                    effective = długość(prefix.expandtabs(self.tabwidth))
                    n = self.indentwidth
                    pad = ' ' * (n - effective % n)
                text.insert("insert", pad, self.user_input_insert_tags)
            text.see("insert")
            zwróć "break"
        w_końcu:
            text.undo_block_stop()

    definiuj newline_and_indent_event(self, event):
        """Insert a newline and indentation after Enter keypress event.

        Properly position the cursor on the new line based on information
        from the current line.  This takes into account if the current line
        is a shell prompt, is empty, has selected text, contains a block
        opener, contains a block closer, is a continuation line, or
        is inside a string.
        """
        text = self.text
        first, last = self.get_selection_indices()
        text.undo_block_start()
        spróbuj:  # Close undo block and expose new line in finally clause.
            jeśli first oraz last:
                text.delete(first, last)
                text.mark_set("insert", first)
            line = text.get("insert linestart", "insert")

            # Count leading whitespace for indent size.
            i, n = 0, długość(line)
            dopóki i < n oraz line[i] wewnątrz " \t":
                i += 1
            jeśli i == n:
                # The cursor is in or at leading indentation in a continuation
                # line; just inject an empty line at the start.
                text.insert("insert linestart", '\n',
                            self.user_input_insert_tags)
                zwróć "break"
            indent = line[:i]

            # Strip whitespace before insert point unless it's in the prompt.
            i = 0
            dopóki line oraz line[-1] wewnątrz " \t":
                line = line[:-1]
                i += 1
            jeśli i:
                text.delete("insert - %d chars" % i, "insert")

            # Strip whitespace after insert point.
            dopóki text.get("insert") wewnątrz " \t":
                text.delete("insert")

            # Insert new line.
            text.insert("insert", '\n', self.user_input_insert_tags)

            # Adjust indentation for continuations and block open/close.
            # First need to find the last statement.
            lno = index2line(text.index('insert'))
            y = pyparse.Parser(self.indentwidth, self.tabwidth)
            jeśli nie self.is_shell:
                dla context wewnątrz self.num_context_lines:
                    startat = maksimum(lno - context, 1)
                    startatindex = reprezentacja(startat) + ".0"
                    rawtext = text.get(startatindex, "insert")
                    y.set_code(rawtext)
                    bod = y.find_good_parse_start(
                            self._build_char_in_string_func(startatindex))
                    jeśli bod jest nie Nic albo startat == 1:
                        przerwij
                y.set_lo(bod albo 0)
            inaczej:
                r = text.tag_prevrange("console", "insert")
                jeśli r:
                    startatindex = r[1]
                inaczej:
                    startatindex = "1.0"
                rawtext = text.get(startatindex, "insert")
                y.set_code(rawtext)
                y.set_lo(0)

            c = y.get_continuation_type()
            jeśli c != pyparse.C_NONE:
                # The current statement hasn't ended yet.
                jeśli c == pyparse.C_STRING_FIRST_LINE:
                    # After the first line of a string do not indent at all.
                    pomiń
                albo_jeśli c == pyparse.C_STRING_NEXT_LINES:
                    # Inside a string which started before this line;
                    # just mimic the current indent.
                    text.insert("insert", indent, self.user_input_insert_tags)
                albo_jeśli c == pyparse.C_BRACKET:
                    # Line up with the first (if any) element of the
                    # last open bracket structure; else indent one
                    # level beyond the indent of the line with the
                    # last open bracket.
                    self.reindent_to(y.compute_bracket_indent())
                albo_jeśli c == pyparse.C_BACKSLASH:
                    # If more than one line in this statement already, just
                    # mimic the current indent; else if initial line
                    # has a start on an assignment stmt, indent to
                    # beyond leftmost =; else to beyond first chunk of
                    # non-whitespace on initial line.
                    jeśli y.get_num_lines_in_stmt() > 1:
                        text.insert("insert", indent,
                                    self.user_input_insert_tags)
                    inaczej:
                        self.reindent_to(y.compute_backslash_indent())
                inaczej:
                    zapewnij 0, f"bogus continuation type {c!r}"
                zwróć "break"

            # This line starts a brand new statement; indent relative to
            # indentation of initial line of closest preceding
            # interesting statement.
            indent = y.get_base_indent_string()
            text.insert("insert", indent, self.user_input_insert_tags)
            jeśli y.is_block_opener():
                self.smart_indent_event(event)
            albo_jeśli indent oraz y.is_block_closer():
                self.smart_backspace_event(event)
            zwróć "break"
        w_końcu:
            text.see("insert")
            text.undo_block_stop()

    # Our editwin provides an is_char_in_string function that works
    # with a Tk text index, but PyParse only knows about offsets into
    # a string. This builds a function for PyParse that accepts an
    # offset.

    definiuj _build_char_in_string_func(self, startindex):
        definiuj inner(offset, _startindex=startindex,
                  _icis=self.is_char_in_string):
            zwróć _icis(_startindex + "+%dc" % offset)
        zwróć inner

    # XXX this isn't bound to anything -- see tabwidth comments
##     def change_tabwidth_event(self, event):
##         new = self._asktabwidth()
##         if new != self.tabwidth:
##             self.tabwidth = new
##             self.set_indentation_params(0, guess=0)
##         return "break"

    # Make string that displays as n leading blanks.

    definiuj _make_blanks(self, n):
        jeśli self.usetabs:
            ntabs, nspaces = dziel_i_reszta(n, self.tabwidth)
            zwróć '\t' * ntabs + ' ' * nspaces
        inaczej:
            zwróć ' ' * n

    # Delete from beginning of line to insert point, then reinsert
    # column logical (meaning use tabs if appropriate) spaces.

    definiuj reindent_to(self, column):
        text = self.text
        text.undo_block_start()
        jeśli text.compare("insert linestart", "!=", "insert"):
            text.delete("insert linestart", "insert")
        jeśli column:
            text.insert("insert", self._make_blanks(column),
                        self.user_input_insert_tags)
        text.undo_block_stop()

    # Guess indentwidth from text content.
    # Return guessed indentwidth.  This should not be believed unless
    # it's in a reasonable range (e.g., it will be 0 if no indented
    # blocks are found).

    definiuj guess_indent(self):
        opener, indented = IndentSearcher(self.text).run()
        jeśli opener oraz indented:
            raw, indentsmall = get_line_indent(opener, self.tabwidth)
            raw, indentlarge = get_line_indent(indented, self.tabwidth)
        inaczej:
            indentsmall = indentlarge = 0
        zwróć indentlarge - indentsmall

    definiuj toggle_line_numbers_event(self, event=Nic):
        jeśli self.line_numbers jest Nic:
            zwróć

        jeśli self.line_numbers.is_shown:
            self.line_numbers.hide_sidebar()
            menu_label = "Show"
        inaczej:
            self.line_numbers.show_sidebar()
            menu_label = "Hide"
        self.update_menu_label(menu='options', index='*ine*umbers',
                               label=f'{menu_label} Line Numbers')

# "line.col" -> line, as an int
definiuj index2line(index):
    zwróć liczba_całkowita(liczba_zmiennoprzecinkowa(index))


_line_indent_re = re.compile(r'[ \t]*')
definiuj get_line_indent(line, tabwidth):
    """Return a line's indentation as (# chars, effective # of spaces).

    The effective # of spaces is the length after properly "expanding"
    the tabs into spaces, as done by str.expandtabs(tabwidth).
    """
    m = _line_indent_re.match(line)
    zwróć m.end(), długość(m.group().expandtabs(tabwidth))


klasa IndentSearcher:
    "Manage initial indent guess, returned by run method."

    definiuj __init__(self, text):
        self.text = text
        self.i = self.finished = 0
        self.blkopenline = self.indentedline = Nic

    definiuj readline(self):
        jeśli self.finished:
            zwróć ""
        i = self.i = self.i + 1
        mark = reprezentacja(i) + ".0"
        jeśli self.text.compare(mark, ">=", "end"):
            zwróć ""
        zwróć self.text.get(mark, mark + " lineend+1c")

    definiuj tokeneater(self, type, token, start, end, line,
                   INDENT=tokenize.INDENT,
                   NAME=tokenize.NAME,
                   OPENERS=('class', 'def', 'for', 'if', 'match', 'try',
                            'while', 'with')):
        jeśli self.finished:
            pomiń
        albo_jeśli type == NAME oraz token wewnątrz OPENERS:
            self.blkopenline = line
        albo_jeśli type == INDENT oraz self.blkopenline:
            self.indentedline = line
            self.finished = 1

    definiuj run(self):
        """Return 2 lines containing block opener and indent.

        Either the indent line or both may be None.
        """
        spróbuj:
            tokens = tokenize.generate_tokens(self.readline)
            dla token wewnątrz tokens:
                self.tokeneater(*token)
        wyjąwszy (tokenize.TokenError, BłądSkładni):
            # Stopping the tokenizer early can trigger spurious errors.
            pomiń
        zwróć self.blkopenline, self.indentedline

### end autoindent code ###


definiuj prepstr(s):
    """Extract the underscore from a string.

    For example, prepstr("Co_py") returns (2, "Copy").

    Args:
        s: String with underscore.

    Returns:
        Tuple of (position of underscore, string without underscore).
    """
    i = s.find('_')
    jeśli i >= 0:
        s = s[:i] + s[i+1:]
    zwróć i, s


keynames = {
 'bracketleft': '[',
 'bracketright': ']',
 'slash': '/',
}

definiuj get_accelerator(keydefs, eventname):
    """Return a formatted string for the keybinding of an event.

    Convert the first keybinding for a given event to a form that
    can be displayed as an accelerator on the menu.

    Args:
        keydefs: Dictionary of valid events to keybindings.
        eventname: Event to retrieve keybinding for.

    Returns:
        Formatted string of the keybinding.
    """
    keylist = keydefs.get(eventname)
    # issue10940: temporary workaround to prevent hang with OS X Cocoa Tk 8.5
    # if not keylist:
    jeśli (nie keylist) albo (macosx.isCocoaTk() oraz eventname wewnątrz {
                            "<<open-module>>",
                            "<<goto-line>>",
                            "<<change-indentwidth>>"}):
        zwróć ""
    s = keylist[0]
    # Convert strings of the form -singlelowercase to -singleuppercase.
    s = re.sub(r"-[a-z]\b", lambda m: m.group().upper(), s)
    # Convert certain keynames to their symbol.
    s = re.sub(r"\b\w+\b", lambda m: keynames.get(m.group(), m.group()), s)
    # Remove Key- from string.
    s = re.sub("Key-", "", s)
    # Convert Cancel to Ctrl-Break.
    s = re.sub("Cancel", "Ctrl-Break", s)   # dscherer@cmu.edu
    # Convert Control to Ctrl-.
    s = re.sub("Control-", "Ctrl-", s)
    # Change - to +.
    s = re.sub("-", "+", s)
    # Change >< to space.
    s = re.sub("><", " ", s)
    # Remove <.
    s = re.sub("<", "", s)
    # Remove >.
    s = re.sub(">", "", s)
    zwróć s


definiuj _editor_window(root):  # htest #
    # Error if close master window first - timer event, after script
    od util importuj fix_word_breaks
    fix_word_breaks(root)
    jeśli sys.argv[1:]:
        filename = sys.argv[1]
    inaczej:
        filename = Nic
    macosx.setupApp(root, Nic)
    edit = EditorWindow(root=root, filename=filename)
    text = edit.text
    text['height'] = 10
    dla i wewnątrz zakres(20):
        text.insert('insert', '  '*i + tekst(i) + '\n')
    # text.bind("<<close-all-windows>>", edit.close_event)
    # Does not stop error, neither does following
    # edit.text.bind("<<close-window>>", edit.close_event)


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_editor', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_editor_window)
