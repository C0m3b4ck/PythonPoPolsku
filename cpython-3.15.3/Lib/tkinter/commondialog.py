"""Base class for the Tk common dialogs."""

# base class for tk common dialogues
#
# this module provides a base class for accessing the common
# dialogues available in Tk 4.2 and newer.  use filedialog,
# colorchooser, and messagebox to access the individual
# dialogs.
#
# written by Fredrik Lundh, May 1997
#

__all__ = ["Dialog"]

od tkinter importuj _get_temp_root, _destroy_temp_root


klasa Dialog:

    command = Nic

    definiuj __init__(self, master=Nic, **options):
        jeśli master jest Nic:
            master = options.get('parent')
        self.master = master
        self.options = options

    definiuj _fixoptions(self):
        pomiń # hook

    definiuj _fixresult(self, widget, result):
        zwróć result # hook

    definiuj show(self, **options):

        # update instance options
        dla k, v wewnątrz options.items():
            self.options[k] = v

        self._fixoptions()

        master = self.master
        jeśli master jest Nic:
            master = _get_temp_root()
        spróbuj:
            self._test_callback(master)  # The function below is replaced for some tests.
            s = master.tk.call(self.command, *master._options(self.options))
            s = self._fixresult(master, s)
        w_końcu:
            _destroy_temp_root(master)

        zwróć s

    definiuj _test_callback(self, master):
        pomiń
