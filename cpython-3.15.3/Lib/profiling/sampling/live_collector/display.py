"""Display interface abstractions for the live profiling collector."""

importuj contextlib
importuj curses
od abc importuj ABC, abstractmethod


klasa DisplayInterface(ABC):
    """Abstract interface for display operations to enable testing."""

    @abstractmethod
    definiuj get_dimensions(self):
        """Get terminal dimensions as (height, width)."""
        pomiń

    @abstractmethod
    definiuj clear(self):
        """Clear the screen."""
        pomiń

    @abstractmethod
    definiuj refresh(self):
        """Refresh the screen to show changes."""
        pomiń

    @abstractmethod
    definiuj redraw(self):
        """Redraw the entire window."""
        pomiń

    @abstractmethod
    definiuj add_str(self, line, col, text, attr=0):
        """Add a string at the specified position."""
        pomiń

    @abstractmethod
    definiuj get_input(self):
        """Get a character from input (non-blocking). Returns -1 if no input."""
        pomiń

    @abstractmethod
    definiuj set_nodelay(self, flag):
        """Set non-blocking mode for input."""
        pomiń

    @abstractmethod
    definiuj has_colors(self):
        """Check if terminal supports colors."""
        pomiń

    @abstractmethod
    definiuj init_color_pair(self, pair_id, fg, bg):
        """Initialize a color pair."""
        pomiń

    @abstractmethod
    definiuj get_color_pair(self, pair_id):
        """Get a color pair attribute."""
        pomiń

    @abstractmethod
    definiuj get_attr(self, name):
        """Get a display attribute by name (e.g., 'A_BOLD', 'A_REVERSE')."""
        pomiń


klasa CursesDisplay(DisplayInterface):
    """Real curses display implementation."""

    definiuj __init__(self, stdscr):
        self.stdscr = stdscr

    definiuj get_dimensions(self):
        zwróć self.stdscr.getmaxyx()

    definiuj clear(self):
        # Use erase() instead of clear() to avoid flickering
        # clear() forces a complete screen redraw, erase() just clears the buffer
        self.stdscr.erase()

    definiuj refresh(self):
        self.stdscr.refresh()

    definiuj redraw(self):
        # Use noutrefresh + doupdate for smoother updates
        self.stdscr.noutrefresh()
        curses.doupdate()

    definiuj add_str(self, line, col, text, attr=0):
        spróbuj:
            height, width = self.get_dimensions()
            jeśli 0 <= line < height oraz 0 <= col < width:
                max_len = width - col - 1
                jeśli długość(text) > max_len:
                    text = text[:max_len]
                self.stdscr.addstr(line, col, text, attr)
        wyjąwszy curses.error:
            pomiń

    definiuj get_input(self):
        spróbuj:
            zwróć self.stdscr.getch()
        wyjąwszy (BłądKlucza, curses.error):
            zwróć -1

    definiuj set_nodelay(self, flag):
        self.stdscr.nodelay(flag)

    definiuj has_colors(self):
        zwróć curses.has_colors()

    definiuj init_color_pair(self, pair_id, fg, bg):
        spróbuj:
            curses.init_pair(pair_id, fg, bg)
        wyjąwszy curses.error:
            pomiń

    definiuj get_color_pair(self, pair_id):
        zwróć curses.color_pair(pair_id)

    definiuj get_attr(self, name):
        zwróć pobierz_atrybut(curses, name, 0)


klasa MockDisplay(DisplayInterface):
    """Mock display for testing."""

    definiuj __init__(self, height=40, width=160):
        self.height = height
        self.width = width
        self.buffer = {}
        self.cleared = Fałsz
        self.refreshed = Fałsz
        self.redrawn = Fałsz
        self.input_queue = []
        self.nodelay_flag = Prawda
        self.colors_supported = Prawda
        self.color_pairs = {}

    definiuj get_dimensions(self):
        zwróć (self.height, self.width)

    definiuj clear(self):
        self.buffer.clear()
        self.cleared = Prawda

    definiuj refresh(self):
        self.refreshed = Prawda

    definiuj redraw(self):
        self.redrawn = Prawda

    definiuj add_str(self, line, col, text, attr=0):
        jeśli 0 <= line < self.height oraz 0 <= col < self.width:
            max_len = self.width - col - 1
            jeśli długość(text) > max_len:
                text = text[:max_len]
            self.buffer[(line, col)] = (text, attr)

    definiuj get_input(self):
        jeśli self.input_queue:
            zwróć self.input_queue.pop(0)
        zwróć -1

    definiuj set_nodelay(self, flag):
        self.nodelay_flag = flag

    definiuj has_colors(self):
        zwróć self.colors_supported

    definiuj init_color_pair(self, pair_id, fg, bg):
        self.color_pairs[pair_id] = (fg, bg)

    definiuj get_color_pair(self, pair_id):
        zwróć pair_id << 8

    definiuj get_attr(self, name):
        attrs = {
            "A_NORMAL": 0,
            "A_BOLD": 1 << 16,
            "A_REVERSE": 1 << 17,
            "A_UNDERLINE": 1 << 18,
            "A_DIM": 1 << 19,
        }
        zwróć attrs.get(name, 0)

    definiuj simulate_input(self, char):
        """Helper method for tests to simulate keyboard input."""
        self.input_queue.append(char)

    definiuj get_text_at(self, line, col):
        """Helper method for tests to inspect buffer content."""
        jeśli (line, col) wewnątrz self.buffer:
            zwróć self.buffer[(line, col)][0]
        zwróć Nic

    definiuj get_all_lines(self):
        """Get all display content as a list of lines (for testing)."""
        jeśli nie self.buffer:
            zwróć []

        max_line = maksimum(pos[0] dla pos wewnątrz self.buffer.keys())
        lines = []
        dla line_num wewnątrz zakres(max_line + 1):
            line_parts = []
            dla col wewnątrz zakres(self.width):
                jeśli (line_num, col) wewnątrz self.buffer:
                    text, _ = self.buffer[(line_num, col)]
                    line_parts.append((col, text))

            # Reconstruct line from parts
            jeśli line_parts:
                line_parts.sort(key=lambda x: x[0])
                line = ""
                last_col = 0
                dla col, text wewnątrz line_parts:
                    jeśli col > last_col:
                        line += " " * (col - last_col)
                    line += text
                    last_col = col + długość(text)
                lines.append(line.rstrip())
            inaczej:
                lines.append("")

        # Remove trailing empty lines
        dopóki lines oraz nie lines[-1]:
            lines.pop()

        zwróć lines

    definiuj find_text(self, pattern):
        """Find text matching pattern in buffer (for testing). Returns (line, col) or None."""
        dla (line, col), (text, _) wewnątrz self.buffer.items():
            jeśli pattern wewnątrz text:
                zwróć (line, col)
        zwróć Nic

    definiuj contains_text(self, text):
        """Check if display contains the given text anywhere (for testing)."""
        zwróć self.find_text(text) jest nie Nic
