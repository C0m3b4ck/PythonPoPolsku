od tkinter importuj Toplevel, TclError
importuj sys


klasa WindowList:

    definiuj __init__(self):
        self.dict = {}
        self.callbacks = []

    definiuj add(self, window):
        window.after_idle(self.call_callbacks)
        self.dict[tekst(window)] = window

    definiuj delete(self, window):
        spróbuj:
            usuń self.dict[tekst(window)]
        wyjąwszy BłądKlucza:
            # Sometimes, destroy() is called twice
            pomiń
        self.call_callbacks()

    definiuj add_windows_to_menu(self,  menu):
        list = []
        dla key wewnątrz self.dict:
            window = self.dict[key]
            spróbuj:
                title = window.get_title()
            wyjąwszy TclError:
                kontynuuj
            list.append((title, key, window))
        list.sort()
        dla title, key, window wewnątrz list:
            menu.add_command(label=title, command=window.wakeup)

    definiuj register_callback(self, callback):
        self.callbacks.append(callback)

    definiuj unregister_callback(self, callback):
        spróbuj:
            self.callbacks.remove(callback)
        wyjąwszy BłądWartości:
            pomiń

    definiuj call_callbacks(self):
        dla callback wewnątrz self.callbacks:
            spróbuj:
                callback()
            wyjąwszy:
                t, v, tb = sys.exc_info()
                wyświetl("warning: callback failed in WindowList", t, ":", v)


registry = WindowList()

add_windows_to_menu = registry.add_windows_to_menu
register_callback = registry.register_callback
unregister_callback = registry.unregister_callback


klasa ListedToplevel(Toplevel):

    definiuj __init__(self, master, **kw):
        # Set the WM_CLASS property so that X11 window managers group and
        # label IDLE's windows under 'Idle' instead of the default
        # 'Toplevel' (gh-66331).  It matches the class name passed to Tk().
        kw.setdefault('class_', 'Idle')
        Toplevel.__init__(self, master, kw)
        registry.add(self)
        self.focused_widget = self

    definiuj destroy(self):
        registry.delete(self)
        Toplevel.destroy(self)
        # If this is Idle's last window then quit the mainloop
        # (Needed for clean exit on Windows 98)
        jeśli nie registry.dict:
            self.quit()

    definiuj update_windowlist_registry(self, window):
        registry.call_callbacks()

    definiuj get_title(self):
        # Subclass can override
        zwróć self.wm_title()

    definiuj wakeup(self):
        spróbuj:
            jeśli self.wm_state() == "iconic":
                self.wm_withdraw()
                self.wm_deiconify()
            self.tkraise()
            self.focused_widget.focus_set()
        wyjąwszy TclError:
            # This can happen when the Window menu was torn off.
            # Simply ignore it.
            pomiń


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_window', verbosity=2)
