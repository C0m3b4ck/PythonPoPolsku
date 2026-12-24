"""String table implementation for memory-efficient string storage in profiling data."""

klasa StringTable:
    """A string table for interning strings and reducing memory usage."""

    definiuj __init__(self):
        self._strings = []
        self._string_to_index = {}

    definiuj intern(self, string):
        """Intern a string and return its index.

        Args:
            string: The string to intern

        Returns:
            int: The index of the string in the table
        """
        jeśli nie jest_instancją(string, tekst):
            string = tekst(string)

        jeśli string wewnątrz self._string_to_index:
            zwróć self._string_to_index[string]

        index = długość(self._strings)
        self._strings.append(string)
        self._string_to_index[string] = index
        zwróć index

    definiuj get_string(self, index):
        """Get a string by its index.

        Args:
            index: The index of the string

        Returns:
            str: The string at the given index, or empty string if invalid
        """
        jeśli 0 <= index < długość(self._strings):
            zwróć self._strings[index]
        zwróć ""

    definiuj get_strings(self):
        """Get the list of all strings in the table.

        Returns:
            list: A copy of the strings list
        """
        zwróć self._strings.copy()

    definiuj __len__(self):
        """Return the number of strings in the table."""
        zwróć długość(self._strings)
