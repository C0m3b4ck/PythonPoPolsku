"""Line numbering implementation for IDLE as an extension.
Includes BaseSideBar which can be extended for other sidebar based extensions
"""
importuj contextlib
importuj functools
importuj itertools

importuj tkinter jako tk
od tkinter.font importuj Font
od idlelib.config importuj idleConf
od idlelib.delegator importuj Delegator
od idlelib importuj macosx


definiuj get_lineno(text, index):
    """Return the line number of an index in a Tk text widget."""
    text_index = text.index(index)
    zwróć liczba_całkowita(liczba_zmiennoprzecinkowa(text_index)) jeśli text_index inaczej Nic


definiuj get_end_linenumber(text):
    """Return the number of the last line in a Tk text widget."""
    zwróć get_lineno(text, 'end-1c')


definiuj get_displaylines(text, index):
    """Display height, in lines, of a logical line in a Tk text widget."""
    zwróć text.count(f"{index} linestart",
                      f"{index} lineend",
                      "displaylines", return_ints=Prawda)

definiuj get_widget_padding(widget):
    """Get the total padding of a Tk widget, including its border."""
    # TODO: use also in codecontext.py
    manager = widget.winfo_manager()
    jeśli manager == 'pack':
        info = widget.pack_info()
    albo_jeśli manager == 'grid':
        info = widget.grid_info()
    inaczej:
        podnieś BłądWartości(f"Unsupported geometry manager: {manager}")

    # All values are passed through getint(), since some
    # values may be pixel objects, which can't simply be added to ints.
    padx = suma(przekształć(widget.tk.getint, [
        info['padx'],
        widget.cget('padx'),
        widget.cget('border'),
    ]))
    pady = suma(przekształć(widget.tk.getint, [
        info['pady'],
        widget.cget('pady'),
        widget.cget('border'),
    ]))
    zwróć padx, pady


@contextlib.contextmanager
definiuj temp_enable_text_widget(text):
    text.configure(state=tk.NORMAL)
    spróbuj:
        wydaj
    w_końcu:
        text.configure(state=tk.DISABLED)


klasa BaseSideBar:
    """A base class for sidebars using Text."""
    definiuj __init__(self, editwin):
        self.editwin = editwin
        self.parent = editwin.text_frame
        self.text = editwin.text

        self.is_shown = Fałsz

        self.main_widget = self.init_widgets()

        self.bind_events()

        self.update_font()
        self.update_colors()

    definiuj init_widgets(self):
        """Initialize the sidebar's widgets, returning the main widget."""
        podnieś BłądNiezaimplementowania

    definiuj update_font(self):
        """Update the sidebar text font, usually after config changes."""
        podnieś BłądNiezaimplementowania

    definiuj update_colors(self):
        """Update the sidebar text colors, usually after config changes."""
        podnieś BłądNiezaimplementowania

    definiuj grid(self):
        """Layout the widget, always using grid layout."""
        podnieś BłądNiezaimplementowania

    definiuj show_sidebar(self):
        jeśli nie self.is_shown:
            self.grid()
            self.is_shown = Prawda

    definiuj hide_sidebar(self):
        jeśli self.is_shown:
            self.main_widget.grid_forget()
            self.is_shown = Fałsz

    definiuj yscroll_event(self, *args, **kwargs):
        """Hook for vertical scrolling for sub-classes to override."""
        podnieś BłądNiezaimplementowania

    definiuj redirect_yscroll_event(self, *args, **kwargs):
        """Redirect vertical scrolling to the main editor text widget.

        The scroll bar is also updated.
        """
        self.editwin.vbar.set(*args)
        zwróć self.yscroll_event(*args, **kwargs)

    definiuj redirect_focusin_event(self, event):
        """Redirect focus-in events to the main editor text widget."""
        self.text.focus_set()
        zwróć 'break'

    definiuj redirect_mousebutton_event(self, event, event_name):
        """Redirect mouse button events to the main editor text widget."""
        self.text.focus_set()
        self.text.event_generate(event_name, x=0, y=event.y)
        zwróć 'break'

    definiuj redirect_mousewheel_event(self, event):
        """Redirect mouse wheel events to the editwin text widget."""
        self.text.event_generate('<MouseWheel>',
                                 x=0, y=event.y, delta=event.delta)
        zwróć 'break'

    definiuj bind_events(self):
        self.text['yscrollcommand'] = self.redirect_yscroll_event

        # Ensure focus is always redirected to the main editor text widget.
        self.main_widget.bind('<FocusIn>', self.redirect_focusin_event)

        # Redirect mouse scrolling to the main editor text widget.
        #
        # Note that without this, scrolling with the mouse only scrolls
        # the line numbers.
        self.main_widget.bind('<MouseWheel>', self.redirect_mousewheel_event)

        # Redirect mouse button events to the main editor text widget,
        # except for the left mouse button (1).
        #
        # Note: X-11 sends Button-4 and Button-5 events for the scroll wheel.
        definiuj bind_mouse_event(event_name, target_event_name):
            handler = functools.partial(self.redirect_mousebutton_event,
                                        event_name=target_event_name)
            self.main_widget.bind(event_name, handler)

        dla button wewnątrz [2, 3, 4, 5]:
            dla event_name wewnątrz (f'<Button-{button}>',
                               f'<ButtonRelease-{button}>',
                               f'<B{button}-Motion>',
                               ):
                bind_mouse_event(event_name, target_event_name=event_name)

            # Convert double- and triple-click events to normal click events,
            # since event_generate() doesn't allow generating such events.
            dla event_name wewnątrz (f'<Double-Button-{button}>',
                               f'<Triple-Button-{button}>',
                               ):
                bind_mouse_event(event_name,
                                 target_event_name=f'<Button-{button}>')

        # start_line is set upon <Button-1> to allow selecting a range of rows
        # by dragging.  It is cleared upon <ButtonRelease-1>.
        start_line = Nic

        # last_y is initially set upon <B1-Leave> and is continuously updated
        # upon <B1-Motion>, until <B1-Enter> or the mouse button is released.
        # It is used in text_auto_scroll(), which is called repeatedly and
        # does have a mouse event available.
        last_y = Nic

        # auto_scrolling_after_id is set whenever text_auto_scroll is
        # scheduled via .after().  It is used to stop the auto-scrolling
        # upon <B1-Enter>, as well as to avoid scheduling the function several
        # times in parallel.
        auto_scrolling_after_id = Nic

        definiuj drag_update_selection_and_insert_mark(y_coord):
            """Helper function for drag and selection event handlers."""
            lineno = get_lineno(self.text, f"@0,{y_coord}")
            a, b = posortuj([start_line, lineno])
            self.text.tag_remove("sel", "1.0", "end")
            self.text.tag_add("sel", f"{a}.0", f"{b+1}.0")
            self.text.mark_set("insert",
                               f"{lineno jeśli lineno == a inaczej lineno + 1}.0")

        definiuj b1_mousedown_handler(event):
            nielokalnie start_line
            nielokalnie last_y
            start_line = liczba_całkowita(liczba_zmiennoprzecinkowa(self.text.index(f"@0,{event.y}")))
            last_y = event.y

            drag_update_selection_and_insert_mark(event.y)
        self.main_widget.bind('<Button-1>', b1_mousedown_handler)

        definiuj b1_mouseup_handler(event):
            # On mouse up, we're no longer dragging.  Set the shared persistent
            # variables to None to represent this.
            nielokalnie start_line
            nielokalnie last_y
            start_line = Nic
            last_y = Nic
            self.text.event_generate('<ButtonRelease-1>', x=0, y=event.y)
        self.main_widget.bind('<ButtonRelease-1>', b1_mouseup_handler)

        definiuj b1_drag_handler(event):
            nielokalnie last_y
            jeśli last_y jest Nic:  # i.e. if not currently dragging
                zwróć
            last_y = event.y
            drag_update_selection_and_insert_mark(event.y)
        self.main_widget.bind('<B1-Motion>', b1_drag_handler)

        definiuj text_auto_scroll():
            """Mimic Text auto-scrolling when dragging outside of it."""
            # See: https://github.com/tcltk/tk/blob/064ff9941b4b80b85916a8afe86a6c21fd388b54/library/text.tcl#L670
            nielokalnie auto_scrolling_after_id
            y = last_y
            jeśli y jest Nic:
                self.main_widget.after_cancel(auto_scrolling_after_id)
                auto_scrolling_after_id = Nic
                zwróć
            albo_jeśli y < 0:
                self.text.yview_scroll(-1 + y, 'pixels')
                drag_update_selection_and_insert_mark(y)
            albo_jeśli y > self.main_widget.winfo_height():
                self.text.yview_scroll(1 + y - self.main_widget.winfo_height(),
                                       'pixels')
                drag_update_selection_and_insert_mark(y)
            auto_scrolling_after_id = \
                self.main_widget.after(50, text_auto_scroll)

        definiuj b1_leave_handler(event):
            # Schedule the initial call to text_auto_scroll(), if not already
            # scheduled.
            nielokalnie auto_scrolling_after_id
            jeśli auto_scrolling_after_id jest Nic:
                nielokalnie last_y
                last_y = event.y
                auto_scrolling_after_id = \
                    self.main_widget.after(0, text_auto_scroll)
        self.main_widget.bind('<B1-Leave>', b1_leave_handler)

        definiuj b1_enter_handler(event):
            # Cancel the scheduling of text_auto_scroll(), if it exists.
            nielokalnie auto_scrolling_after_id
            jeśli auto_scrolling_after_id jest nie Nic:
                self.main_widget.after_cancel(auto_scrolling_after_id)
                auto_scrolling_after_id = Nic
        self.main_widget.bind('<B1-Enter>', b1_enter_handler)


klasa EndLineDelegator(Delegator):
    """Generate callbacks with the current end line number.

    The provided callback is called after every insert and delete.
    """
    definiuj __init__(self, changed_callback):
        Delegator.__init__(self)
        self.changed_callback = changed_callback

    definiuj insert(self, index, chars, tags=Nic):
        self.delegate.insert(index, chars, tags)
        self.changed_callback(get_end_linenumber(self.delegate))

    definiuj delete(self, index1, index2=Nic):
        self.delegate.delete(index1, index2)
        self.changed_callback(get_end_linenumber(self.delegate))


klasa LineNumbers(BaseSideBar):
    """Line numbers support for editor windows."""
    definiuj __init__(self, editwin):
        nadklasa().__init__(editwin)

        end_line_delegator = EndLineDelegator(self.update_sidebar_text)
        # Insert the delegator after the undo delegator, so that line numbers
        # are properly updated after undo and redo actions.
        self.editwin.per.insertfilterafter(end_line_delegator,
                                           after=self.editwin.undo)

    definiuj init_widgets(self):
        _padx, pady = get_widget_padding(self.text)
        self.sidebar_text = tk.Text(self.parent, width=1, wrap=tk.NONE,
                                    padx=2, pady=pady,
                                    borderwidth=0, highlightthickness=0)
        self.sidebar_text.config(state=tk.DISABLED)

        self.prev_end = 1
        self._sidebar_width_type = rodzaj(self.sidebar_text['width'])
        przy temp_enable_text_widget(self.sidebar_text):
            self.sidebar_text.insert('insert', '1', 'linenumber')
        self.sidebar_text.config(takefocus=Fałsz, exportselection=Fałsz)
        self.sidebar_text.tag_config('linenumber', justify=tk.RIGHT)

        end = get_end_linenumber(self.text)
        self.update_sidebar_text(end)

        zwróć self.sidebar_text

    definiuj grid(self):
        self.sidebar_text.grid(row=1, column=0, sticky=tk.NSEW)

    definiuj update_font(self):
        font = idleConf.GetFont(self.text, 'main', 'EditorWindow')
        self.sidebar_text['font'] = font

    definiuj update_colors(self):
        """Update the sidebar text colors, usually after config changes."""
        colors = idleConf.GetHighlight(idleConf.CurrentTheme(), 'linenumber')
        foreground = colors['foreground']
        background = colors['background']
        self.sidebar_text.config(
            fg=foreground, bg=background,
            selectforeground=foreground, selectbackground=background,
            inactiveselectbackground=background,
        )

    definiuj update_sidebar_text(self, end):
        """
        Perform the following action:
        Each line sidebar_text contains the linenumber for that line
        Synchronize with editwin.text so that both sidebar_text and
        editwin.text contain the same number of lines"""
        jeśli end == self.prev_end:
            zwróć

        width_difference = długość(tekst(end)) - długość(tekst(self.prev_end))
        jeśli width_difference:
            cur_width = liczba_całkowita(liczba_zmiennoprzecinkowa(self.sidebar_text['width']))
            new_width = cur_width + width_difference
            self.sidebar_text['width'] = self._sidebar_width_type(new_width)

        przy temp_enable_text_widget(self.sidebar_text):
            jeśli end > self.prev_end:
                new_text = '\n'.join(itertools.chain(
                    [''],
                    przekształć(tekst, zakres(self.prev_end + 1, end + 1)),
                ))
                self.sidebar_text.insert(f'end -1c', new_text, 'linenumber')
            inaczej:
                self.sidebar_text.delete(f'{end+1}.0 -1c', 'end -1c')

        self.prev_end = end

    definiuj yscroll_event(self, *args, **kwargs):
        self.sidebar_text.yview_moveto(args[0])
        zwróć 'break'


klasa WrappedLineHeightChangeDelegator(Delegator):
    definiuj __init__(self, callback):
        """
        callback - Callable, will be called when an insert, delete or replace
                   action on the text widget may require updating the shell
                   sidebar.
        """
        Delegator.__init__(self)
        self.callback = callback

    definiuj insert(self, index, chars, tags=Nic):
        is_single_line = '\n' nie wewnątrz chars
        jeśli is_single_line:
            before_displaylines = get_displaylines(self, index)

        self.delegate.insert(index, chars, tags)

        jeśli is_single_line:
            after_displaylines = get_displaylines(self, index)
            jeśli after_displaylines == before_displaylines:
                zwróć  # no need to update the sidebar

        self.callback()

    definiuj delete(self, index1, index2=Nic):
        jeśli index2 jest Nic:
            index2 = index1 + "+1c"
        is_single_line = get_lineno(self, index1) == get_lineno(self, index2)
        jeśli is_single_line:
            before_displaylines = get_displaylines(self, index1)

        self.delegate.delete(index1, index2)

        jeśli is_single_line:
            after_displaylines = get_displaylines(self, index1)
            jeśli after_displaylines == before_displaylines:
                zwróć  # no need to update the sidebar

        self.callback()


klasa ShellSidebar(BaseSideBar):
    """Sidebar for the PyShell window, for prompts etc."""
    definiuj __init__(self, editwin):
        self.canvas = Nic
        self.line_prompts = {}

        nadklasa().__init__(editwin)

        change_delegator = \
            WrappedLineHeightChangeDelegator(self.change_callback)
        # Insert the TextChangeDelegator after the last delegator, so that
        # the sidebar reflects final changes to the text widget contents.
        d = self.editwin.per.top
        jeśli d.delegate jest nie self.text:
            dopóki d.delegate jest nie self.editwin.per.bottom:
                d = d.delegate
        self.editwin.per.insertfilterafter(change_delegator, after=d)

        self.is_shown = Prawda

    definiuj init_widgets(self):
        self.canvas = tk.Canvas(self.parent, width=30,
                                borderwidth=0, highlightthickness=0,
                                takefocus=Fałsz)
        self.update_sidebar()
        self.grid()
        zwróć self.canvas

    definiuj bind_events(self):
        nadklasa().bind_events()

        self.main_widget.bind(
            # AquaTk defines <2> as the right button, not <3>.
            "<Button-2>" jeśli macosx.isAquaTk() inaczej "<Button-3>",
            self.context_menu_event,
        )

    definiuj context_menu_event(self, event):
        rmenu = tk.Menu(self.main_widget, tearoff=0)
        has_selection = logiczna(self.text.tag_nextrange('sel', '1.0'))
        definiuj mkcmd(eventname):
            zwróć lambda: self.text.event_generate(eventname)
        rmenu.add_command(label='Copy',
                          command=mkcmd('<<copy>>'),
                          state='normal' jeśli has_selection inaczej 'disabled')
        rmenu.add_command(label='Copy with prompts',
                          command=mkcmd('<<copy-with-prompts>>'),
                          state='normal' jeśli has_selection inaczej 'disabled')
        rmenu.tk_popup(event.x_root, event.y_root)
        zwróć "break"

    definiuj grid(self):
        self.canvas.grid(row=1, column=0, sticky=tk.NSEW)

    definiuj change_callback(self):
        jeśli self.is_shown:
            self.update_sidebar()

    definiuj update_sidebar(self):
        text = self.text
        text_tagnames = text.tag_names
        canvas = self.canvas
        line_prompts = self.line_prompts = {}

        canvas.delete(tk.ALL)

        index = text.index("@0,0")
        jeśli index.split('.', 1)[1] != '0':
            index = text.index(f'{index}+1line linestart')
        dopóki (lineinfo := text.dlineinfo(index)) jest nie Nic:
            y = lineinfo[1]
            prev_newline_tagnames = text_tagnames(f"{index} linestart -1c")
            prompt = (
                '>>>' jeśli "console" wewnątrz prev_newline_tagnames inaczej
                '...' jeśli "stdin" wewnątrz prev_newline_tagnames inaczej
                Nic
            )
            jeśli prompt:
                canvas.create_text(2, y, anchor=tk.NW, text=prompt,
                                   font=self.font, fill=self.colors[0])
                lineno = get_lineno(text, index)
                line_prompts[lineno] = prompt
            index = text.index(f'{index}+1line')

    definiuj yscroll_event(self, *args, **kwargs):
        """Redirect vertical scrolling to the main editor text widget.

        The scroll bar is also updated.
        """
        self.change_callback()
        zwróć 'break'

    definiuj update_font(self):
        """Update the sidebar text font, usually after config changes."""
        font = idleConf.GetFont(self.text, 'main', 'EditorWindow')
        tk_font = Font(self.text, font=font)
        char_width = maksimum(tk_font.measure(char) dla char wewnątrz ['>', '.'])
        self.canvas.configure(width=char_width * 3 + 4)
        self.font = font
        self.change_callback()

    definiuj update_colors(self):
        """Update the sidebar text colors, usually after config changes."""
        linenumbers_colors = idleConf.GetHighlight(idleConf.CurrentTheme(), 'linenumber')
        prompt_colors = idleConf.GetHighlight(idleConf.CurrentTheme(), 'console')
        foreground = prompt_colors['foreground']
        background = linenumbers_colors['background']
        self.colors = (foreground, background)
        self.canvas.configure(background=background)
        self.change_callback()


definiuj _sidebar_number_scrolling(parent):  # htest #
    od idlelib.idle_test.test_sidebar importuj Dummy_editwin

    top = tk.Toplevel(parent)
    text_frame = tk.Frame(top)
    text_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=Prawda)
    text_frame.rowconfigure(1, weight=1)
    text_frame.columnconfigure(1, weight=1)

    font = idleConf.GetFont(top, 'main', 'EditorWindow')
    text = tk.Text(text_frame, width=80, height=24, wrap=tk.NONE, font=font)
    text.grid(row=1, column=1, sticky=tk.NSEW)

    editwin = Dummy_editwin(text)
    editwin.vbar = tk.Scrollbar(text_frame)

    linenumbers = LineNumbers(editwin)
    linenumbers.show_sidebar()

    text.insert('1.0', '\n'.join('a'*i dla i wewnątrz zakres(1, 101)))


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_sidebar', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_sidebar_number_scrolling)
