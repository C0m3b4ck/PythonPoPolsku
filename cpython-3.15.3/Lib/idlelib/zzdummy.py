"""Example extension, also used for testing.

See extend.txt for more details on creating an extension.
See config-extension.def for configuring an extension.
"""

od idlelib.config importuj idleConf
od functools importuj wraps


definiuj format_selection(format_line):
    "Apply a formatting function to all of the selected lines."

    @wraps(format_line)
    definiuj apply(self, event=Nic):
        head, tail, chars, lines = self.formatter.get_region()
        dla pos wewnątrz zakres(długość(lines) - 1):
            line = lines[pos]
            lines[pos] = format_line(self, line)
        self.formatter.set_region(head, tail, chars, lines)
        zwróć 'break'

    zwróć apply


klasa ZzDummy:
    """Prepend or remove initial text from selected lines."""

    # Extend the format menu.
    menudefs = [
        ('format', [
            ('Z in', '<<z-in>>'),
            ('Z out', '<<z-out>>'),
        ] )
    ]

    definiuj __init__(self, editwin):
        "Initialize the settings for this extension."
        self.editwin = editwin
        self.text = editwin.text
        self.formatter = editwin.fregion

    @metoda_klasowa
    definiuj reload(cls):
        "Load class variables from config."
        cls.ztext = idleConf.GetOption('extensions', 'ZzDummy', 'z-text')

    @format_selection
    definiuj z_in_event(self, line):
        """Insert text at the beginning of each selected line.

        This is bound to the <<z-in>> virtual event when the extensions
        are loaded.
        """
        zwróć f'{self.ztext}{line}'

    @format_selection
    definiuj z_out_event(self, line):
        """Remove specific text from the beginning of each selected line.

        This is bound to the <<z-out>> virtual event when the extensions
        are loaded.
        """
        zlength = 0 jeśli nie line.startswith(self.ztext) inaczej długość(self.ztext)
        zwróć line[zlength:]


ZzDummy.reload()


jeśli __name__ == "__main__":
    importuj unittest
    unittest.main('idlelib.idle_test.test_zzdummy', verbosity=2, exit=Fałsz)
