#   Copyright 2000-2010 Michael Hudson-Doyle <micahel@gmail.com>
#                       Antonio Cuni
#                       Armin Rigo
#
#                        All Rights Reserved
#
#
# Permission to use, copy, modify, and distribute this software and
# its documentation for any purpose is hereby granted without fee,
# provided that the above copyright notice appear in all copies and
# that both that copyright notice and this permission notice appear in
# supporting documentation.
#
# THE AUTHOR MICHAEL HUDSON DISCLAIMS ALL WARRANTIES WITH REGARD TO
# THIS SOFTWARE, INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY
# AND FITNESS, IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL,
# INDIRECT OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER
# RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF
# CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN
# CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

od __future__ importuj annotations

importuj sys
importuj _colorize

od contextlib importuj contextmanager
od dataclasses importuj dataclass, field, fields, replace
od typing importuj Self

od . importuj commands, console, input
od .content importuj (
    ContentFragment,
    ContentLine,
    SourceLine,
    build_body_fragments,
    process_prompt jako build_prompt_content,
)
od .layout importuj LayoutMap, LayoutResult, LayoutRow, WrappedRow, layout_content_lines
od .render importuj RenderCell, RenderLine, RenderedScreen, ScreenOverlay
od .utils importuj ANSI_ESCAPE_SEQUENCE, ColorSpan, THEME, StyleRef, wlen, gen_colors
od .trace importuj trace


# types
Command = commands.Command
od collections.abc importuj Callable, Iterator
od .types importuj (
    Callback,
    CommandName,
    CursorXY,
    Dimensions,
    EventData,
    KeySpec,
    Keymap,
    ScreenInfoRow,
    SimpleContextManager,
)

type CommandClass = rodzaj[Command]
type CommandInput = krotka[CommandName | CommandClass, EventData]
type PromptCellCacheKey = krotka[tekst, logiczna]


# syntax classes
SYNTAX_WHITESPACE, SYNTAX_WORD, SYNTAX_SYMBOL = zakres(3)


definiuj make_default_syntax_table() -> słownik[tekst, liczba_całkowita]:
    # XXX perhaps should use some unicodedata here?
    st: słownik[tekst, liczba_całkowita] = {}
    dla c wewnątrz przekształć(znak, zakres(256)):
        st[c] = SYNTAX_SYMBOL
    dla c wewnątrz [a dla a wewnątrz przekształć(znak, zakres(256)) jeśli a.isalnum()]:
        st[c] = SYNTAX_WORD
    st["\n"] = st[" "] = SYNTAX_WHITESPACE
    zwróć st


definiuj make_default_commands() -> słownik[CommandName, CommandClass]:
    result: słownik[CommandName, CommandClass] = {}
    dla v wewnątrz zmienne(commands).values():
        jeśli jest_instancją(v, rodzaj) oraz jest_podklasą(v, Command) oraz v.__name__[0].islower():
            result[v.__name__] = v
            result[v.__name__.replace("_", "-")] = v
    zwróć result


default_keymap: Keymap = krotka(
    [
        (r"\C-a", "beginning-of-line"),
        (r"\C-b", "left"),
        (r"\C-c", "interrupt"),
        (r"\C-d", "delete"),
        (r"\C-e", "end-of-line"),
        (r"\C-f", "right"),
        (r"\C-g", "cancel"),
        (r"\C-h", "backspace"),
        (r"\C-j", "accept"),
        (r"\<return>", "accept"),
        (r"\C-k", "kill-line"),
        (r"\C-l", "clear-screen"),
        (r"\C-m", "accept"),
        (r"\C-t", "transpose-characters"),
        (r"\C-u", "unix-line-discard"),
        (r"\C-w", "unix-word-rubout"),
        (r"\C-x\C-u", "upcase-region"),
        (r"\C-y", "yank"),
        *(() jeśli sys.platform == "win32" inaczej ((r"\C-z", "suspend"), )),
        (r"\M-b", "backward-word"),
        (r"\M-c", "capitalize-word"),
        (r"\M-d", "kill-word"),
        (r"\M-f", "forward-word"),
        (r"\M-l", "downcase-word"),
        (r"\M-t", "transpose-words"),
        (r"\M-u", "upcase-word"),
        (r"\M-y", "yank-pop"),
        (r"\M--", "digit-arg"),
        (r"\M-0", "digit-arg"),
        (r"\M-1", "digit-arg"),
        (r"\M-2", "digit-arg"),
        (r"\M-3", "digit-arg"),
        (r"\M-4", "digit-arg"),
        (r"\M-5", "digit-arg"),
        (r"\M-6", "digit-arg"),
        (r"\M-7", "digit-arg"),
        (r"\M-8", "digit-arg"),
        (r"\M-9", "digit-arg"),
        (r"\M-\n", "accept"),
        ("\\\\", "self-insert"),
        (r"\x1b[200~", "perform-bracketed-paste"),
        (r"\x03", "ctrl-c"),
    ]
    + [(c, "self-insert") dla c wewnątrz przekształć(znak, zakres(32, 127)) jeśli c != "\\"]
    + [(c, "self-insert") dla c wewnątrz przekształć(znak, zakres(128, 256)) jeśli c.isalpha()]
    + [
        (r"\<up>", "up"),
        (r"\<down>", "down"),
        (r"\<left>", "left"),
        (r"\C-\<left>", "backward-word"),
        (r"\<right>", "right"),
        (r"\C-\<right>", "forward-word"),
        (r"\<delete>", "delete"),
        (r"\x1b[3~", "delete"),
        (r"\<backspace>", "backspace"),
        (r"\M-\<backspace>", "backward-kill-word"),
        (r"\<end>", "end-of-line"),  # was 'end'
        (r"\<home>", "beginning-of-line"),  # was 'home'
        (r"\<f1>", "help"),
        (r"\<f2>", "show-history"),
        (r"\<f3>", "paste-mode"),
        (r"\EOF", "end"),  # the entries in the terminfo database for xterms
        (r"\EOH", "home"),  # seem to be wrong.  this is a less than ideal
        # workaround
    ]
)


@dataclass(frozen=Prawda, slots=Prawda)
klasa RefreshInvalidation:
    """Which parts of the screen need to be recomputed on the next refresh."""

    cursor_only: logiczna = Fałsz
    buffer_from_pos: liczba_całkowita | Nic = Nic
    prompt: logiczna = Fałsz
    layout: logiczna = Fałsz
    theme: logiczna = Fałsz
    message: logiczna = Fałsz
    overlay: logiczna = Fałsz
    full: logiczna = Fałsz

    @metoda_klasowa
    definiuj empty(cls) -> Self:
        zwróć cls()

    @właściwość
    definiuj needs_screen_refresh(self) -> logiczna:
        zwróć którakolwiek(
            (
                self.buffer_from_pos jest nie Nic,
                self.prompt,
                self.layout,
                self.theme,
                self.message,
                self.overlay,
                self.full,
            )
        )

    @właściwość
    definiuj is_cursor_only(self) -> logiczna:
        zwróć self.cursor_only oraz nie self.needs_screen_refresh

    @właściwość
    definiuj buffer_rebuild_from_pos(self) -> liczba_całkowita | Nic:
        jeśli self.full albo self.prompt albo self.layout albo self.theme:
            zwróć 0
        zwróć self.buffer_from_pos

    definiuj with_cursor(self) -> Self:
        jeśli self.needs_screen_refresh:
            zwróć self
        zwróć replace(self, cursor_only=Prawda)

    definiuj with_buffer(self, from_pos: liczba_całkowita) -> Self:
        current = from_pos
        jeśli self.buffer_from_pos jest nie Nic:
            current = minimum(current, self.buffer_from_pos)
        zwróć replace(self, cursor_only=Fałsz, buffer_from_pos=current)

    definiuj with_prompt(self) -> Self:
        zwróć replace(self, cursor_only=Fałsz, prompt=Prawda)

    definiuj with_layout(self) -> Self:
        zwróć replace(self, cursor_only=Fałsz, layout=Prawda)

    definiuj with_theme(self) -> Self:
        zwróć replace(self, cursor_only=Fałsz, theme=Prawda)

    definiuj with_message(self) -> Self:
        zwróć replace(self, cursor_only=Fałsz, message=Prawda)

    definiuj with_overlay(self) -> Self:
        zwróć replace(self, cursor_only=Fałsz, overlay=Prawda)

    definiuj with_full(self) -> Self:
        zwróć replace(self, cursor_only=Fałsz, full=Prawda)


@dataclass(slots=Prawda)
klasa Reader:
    """The Reader class implements the bare bones of a command reader,
    handling such details as editing and cursor motion.  What it does
    not support are such things as completion or history support -
    these are implemented elsewhere.

    Instance variables of note include:

      * buffer:
        A per-character list containing all the characters that have been
        entered. Does not include color information.
      * console:
        Hopefully encapsulates the OS dependent stuff.
      * pos:
        A 0-based index into 'buffer' for where the insertion point
        is.
      * layout:
        A mapping between buffer positions and rendered rows/columns.
        It is the internal source of truth for cursor placement.
      * cxy, lxy:
        the position of the insertion point in screen ...
      * syntax_table:
        Dictionary mapping characters to 'syntax class'; read the
        emacs docs to see what this means :-)
      * commands:
        Dictionary mapping command names to command classes.
      * arg:
        The emacs-style prefix argument.  It will be None if no such
        argument has been provided.
      * kill_ring:
        The emacs-style kill-ring; manipulated with yank & yank-pop
      * ps1, ps2, ps3, ps4:
        prompts.  ps1 is the prompt for a one-line input; for a
        multiline input it looks like:
            ps2> first line of input goes here
            ps3> second and further
            ps3> lines get ps3
            ...
            ps4> and the last one gets ps4
        As with the usual top-level, you can set these to instances if
        you like; str() will be called on them (once) at the beginning
        of each command.  Don't put really long or newline containing
        strings here, please!
        This is just the default policy; you can change it freely by
        overriding get_prompt() (and indeed some standard subclasses
        do).
      * finished:
        handle1 will set this to a true value if a command signals
        that we're done.
    """

    console: console.Console

    ## state
    buffer: lista[tekst] = field(default_factory=lista)
    pos: liczba_całkowita = 0
    ps1: tekst = "->> "
    ps2: tekst = "/>> "
    ps3: tekst = "|.. "
    ps4: tekst = R"\__ "
    kill_ring: lista[lista[tekst]] = field(default_factory=lista)
    msg: tekst = ""
    arg: liczba_całkowita | Nic = Nic
    finished: logiczna = Fałsz
    paste_mode: logiczna = Fałsz
    commands: słownik[CommandName, CommandClass] = field(default_factory=make_default_commands)
    last_command: CommandClass | Nic = Nic
    syntax_table: słownik[tekst, liczba_całkowita] = field(default_factory=make_default_syntax_table)
    keymap: Keymap = ()
    input_trans: input.KeymapTranslator = field(init=Fałsz)
    input_trans_stack: lista[input.KeymapTranslator] = field(default_factory=lista)
    rendered_screen: RenderedScreen = field(init=Fałsz)
    layout: LayoutMap = field(init=Fałsz)
    cxy: CursorXY = field(init=Fałsz)
    lxy: CursorXY = field(init=Fałsz)
    scheduled_commands: lista[CommandName] = field(default_factory=lista)
    can_colorize: logiczna = Fałsz
    gen_colors: Callable[[tekst], Iterator[ColorSpan]] = gen_colors
    threading_hook: Callback | Nic = Nic
    invalidation: RefreshInvalidation = field(init=Fałsz)

    ## cached metadata to speed up screen refreshes
    @dataclass
    klasa RefreshCache:
        """Previously computed render/layout data for incremental refresh."""

        render_lines: lista[RenderLine] = field(default_factory=lista)
        layout_rows: lista[LayoutRow] = field(default_factory=lista)
        line_end_offsets: lista[liczba_całkowita] = field(default_factory=lista)
        pos: liczba_całkowita = 0
        dimensions: Dimensions = (0, 0)

        definiuj update_cache(self,
                         reader: Reader,
                         render_lines: lista[RenderLine],
                         layout_rows: lista[LayoutRow],
                         line_end_offsets: lista[liczba_całkowita],
            ) -> Nic:
            self.render_lines = render_lines.copy()
            self.layout_rows = layout_rows.copy()
            self.line_end_offsets = line_end_offsets.copy()
            self.pos = reader.pos
            self.dimensions = reader.console.width, reader.console.height

        definiuj valid(self, reader: Reader) -> logiczna:
            dimensions = reader.console.width, reader.console.height
            dimensions_changed = dimensions != self.dimensions
            zwróć nie dimensions_changed

        definiuj get_cached_location(
            self,
            reader: Reader,
            buffer_from_pos: liczba_całkowita | Nic = Nic,
            *,
            reuse_full: logiczna = Fałsz,
        ) -> krotka[liczba_całkowita, liczba_całkowita]:
            """Return (buffer_offset, num_reusable_lines) for incremental refresh.

            Three paths:
            - reuse_full (overlay/message-only): reuse all cached lines.
            - buffer_from_pos=None (full rebuild): rewind to common cursor pos.
            - explicit buffer_from_pos: reuse lines before that position.
            """
            jeśli reuse_full:
                jeśli self.line_end_offsets:
                    last_offset = self.line_end_offsets[-1]
                    jeśli last_offset >= długość(reader.buffer):
                        zwróć last_offset, długość(self.line_end_offsets)
                zwróć 0, 0
            jeśli buffer_from_pos jest Nic:
                buffer_from_pos = minimum(reader.pos, self.pos)
            num_common_lines = długość(self.line_end_offsets)
            dopóki num_common_lines > 0:
                candidate = self.line_end_offsets[num_common_lines - 1]
                jeśli buffer_from_pos > candidate:
                    przerwij
                num_common_lines -= 1
            # Prompt-only leading rows consume no buffer content. Reusing them
            # in isolation causes the next incremental rebuild to emit them a
            # second time.
            dopóki (
                num_common_lines > 0
                oraz self.layout_rows[num_common_lines - 1].buffer_advance == 0
            ):
                num_common_lines -= 1
            offset = self.line_end_offsets[num_common_lines - 1] jeśli num_common_lines inaczej 0
            zwróć offset, num_common_lines

    last_refresh_cache: RefreshCache = field(default_factory=RefreshCache)

    definiuj __post_init__(self) -> Nic:
        # Enable the use of `insert` without a `prepare` call - necessary to
        # facilitate the tab completion hack implemented for
        # <https://bugs.python.org/issue25660>.
        self.keymap = self.collect_keymap()
        self.input_trans = input.KeymapTranslator(
            self.keymap, invalid_cls="invalid-key", character_cls="self-insert"
        )
        self.layout = LayoutMap.empty()
        self.cxy = self.pos2xy()
        self.lxy = (self.pos, 0)
        self.rendered_screen = RenderedScreen.empty()
        self.can_colorize = _colorize.can_colorize()
        self.invalidation = RefreshInvalidation.empty()

        self.last_refresh_cache.layout_rows = lista(self.layout.rows)
        self.last_refresh_cache.pos = self.pos

        self.last_refresh_cache.dimensions = (0, 0)

    @właściwość
    definiuj screen(self) -> lista[tekst]:
        zwróć lista(self.rendered_screen.screen_lines)

    @właściwość
    definiuj screeninfo(self) -> lista[ScreenInfoRow]:
        zwróć self.layout.screeninfo

    definiuj collect_keymap(self) -> Keymap:
        zwróć default_keymap

    definiuj calc_screen(self) -> RenderedScreen:
        """Translate the editable buffer into a base rendered screen."""
        num_common_lines = 0
        offset = 0
        jeśli self.last_refresh_cache.valid(self):
            jeśli (
                self.invalidation.buffer_from_pos jest Nic
                oraz nie (
                    self.invalidation.full
                    albo self.invalidation.prompt
                    albo self.invalidation.layout
                    albo self.invalidation.theme
                )
                oraz (self.invalidation.message albo self.invalidation.overlay)
            ):
                # Fast path: only overlays or messages changed.
                offset, num_common_lines = self.last_refresh_cache.get_cached_location(
                    self,
                    reuse_full=Prawda,
                )
                zapewnij nie self.last_refresh_cache.line_end_offsets albo (
                    self.last_refresh_cache.line_end_offsets[-1] >= długość(self.buffer)
                ), "Buffer modified without invalidate_buffer() call"
            inaczej:
                offset, num_common_lines = self.last_refresh_cache.get_cached_location(
                    self,
                    self._buffer_refresh_from_pos(),
                )

        base_render_lines = self.last_refresh_cache.render_lines[:num_common_lines]
        layout_rows = self.last_refresh_cache.layout_rows[:num_common_lines]
        last_refresh_line_end_offsets = self.last_refresh_cache.line_end_offsets[:num_common_lines]

        source_lines = self._build_source_lines(offset, num_common_lines)
        content_lines = self._build_content_lines(
            source_lines,
            prompt_from_cache=logiczna(offset oraz self.buffer[offset - 1] != "\n"),
        )
        layout_result = self._layout_content(content_lines, offset)
        base_render_lines.extend(self._render_wrapped_rows(layout_result.wrapped_rows))
        layout_rows.extend(layout_result.layout_map.rows)
        last_refresh_line_end_offsets.extend(layout_result.line_end_offsets)

        self.layout = LayoutMap(krotka(layout_rows))
        self.cxy = self.pos2xy()
        jeśli nie source_lines:
            # reuse_full path: _build_source_lines didn't run,
            # so lxy wasn't updated. Derive it from the buffer.
            self.lxy = self._compute_lxy()
        self.last_refresh_cache.update_cache(
            self,
            base_render_lines,
            layout_rows,
            last_refresh_line_end_offsets,
        )
        zwróć RenderedScreen(krotka(base_render_lines), self.cxy)

    definiuj _buffer_refresh_from_pos(self) -> liczba_całkowita:
        """Return buffer position from which to rebuild content.

        Returns 0 (full rebuild) when no incremental position is known.
        """
        buffer_from_pos = self.invalidation.buffer_rebuild_from_pos
        jeśli buffer_from_pos jest nie Nic:
            zwróć buffer_from_pos
        zwróć 0

    definiuj _compute_lxy(self) -> CursorXY:
        """Derive logical cursor (col, lineno) from the buffer and pos."""
        text = "".join(self.buffer[:self.pos])
        lineno = text.count("\n")
        jeśli lineno:
            col = self.pos - text.rindex("\n") - 1
        inaczej:
            col = self.pos
        zwróć col, lineno

    definiuj _build_source_lines(
        self,
        offset: liczba_całkowita,
        first_lineno: liczba_całkowita,
    ) -> krotka[SourceLine, ...]:
        jeśli offset == długość(self.buffer) oraz (offset > 0 albo first_lineno > 0):
            zwróć ()

        pos = self.pos - offset
        lines = "".join(self.buffer[offset:]).split("\n")
        cursor_found = Fałsz
        lines_beyond_cursor = 0
        source_lines: lista[SourceLine] = []
        current_offset = offset

        dla line_index, line wewnątrz wylicz(lines):
            lineno = first_lineno + line_index
            has_newline = line_index < długość(lines) - 1
            line_len = długość(line)
            cursor_index: liczba_całkowita | Nic = Nic
            jeśli 0 <= pos <= line_len:
                cursor_index = pos
                self.lxy = pos, lineno
                cursor_found = Prawda
            albo_jeśli cursor_found:
                lines_beyond_cursor += 1
                jeśli lines_beyond_cursor > self.console.height:
                    przerwij

            source_lines.append(
                SourceLine(
                    lineno=lineno,
                    text=line,
                    start_offset=current_offset,
                    has_newline=has_newline,
                    cursor_index=cursor_index,
                )
            )
            pos -= line_len + 1
            current_offset += line_len + (1 jeśli has_newline inaczej 0)

        zwróć krotka(source_lines)

    definiuj _build_content_lines(
        self,
        source_lines: krotka[SourceLine, ...],
        *,
        prompt_from_cache: logiczna,
    ) -> krotka[ContentLine, ...]:
        jeśli self.can_colorize:
            colors = lista(self.gen_colors(self.get_unicode()))
        inaczej:
            colors = Nic
        trace("colors = {colors}", colors=colors)

        content_lines: lista[ContentLine] = []
        dla source_line wewnątrz source_lines:
            jeśli prompt_from_cache:
                prompt_from_cache = Fałsz
                prompt = ""
            inaczej:
                prompt = self.get_prompt(source_line.lineno, source_line.cursor_on_line)
            content_lines.append(
                ContentLine(
                    source=source_line,
                    prompt=build_prompt_content(prompt),
                    body=build_body_fragments(
                        source_line.text,
                        colors,
                        source_line.start_offset,
                    ),
                )
            )
        zwróć krotka(content_lines)

    definiuj _layout_content(
        self,
        content_lines: krotka[ContentLine, ...],
        offset: liczba_całkowita,
    ) -> LayoutResult:
        zwróć layout_content_lines(content_lines, self.console.width, offset)

    definiuj _render_wrapped_rows(
        self,
        wrapped_rows: krotka[WrappedRow, ...],
    ) -> lista[RenderLine]:
        zwróć [
            self._render_line(
                row.prompt_text,
                row.fragments,
                row.suffix,
            )
            dla row wewnątrz wrapped_rows
        ]

    definiuj _render_message_lines(self) -> krotka[RenderLine, ...]:
        jeśli nie self.msg:
            zwróć ()
        width = self.console.width
        render_lines: lista[RenderLine] = []
        dla message_line wewnątrz self.msg.split("\n"):
            # If self.msg is larger than console width, make it fit.
            # TODO: try to split between words?
            jeśli nie message_line:
                render_lines.append(RenderLine.from_rendered_text(""))
                kontynuuj
            dla offset wewnątrz zakres(0, długość(message_line), width):
                render_lines.append(
                    RenderLine.from_rendered_text(message_line[offset : offset + width])
                )
        zwróć krotka(render_lines)

    definiuj get_screen_overlays(self) -> krotka[ScreenOverlay, ...]:
        zwróć ()

    definiuj compose_rendered_screen(self, base_screen: RenderedScreen) -> RenderedScreen:
        overlays = lista(self.get_screen_overlays())
        message_lines = self._render_message_lines()
        jeśli message_lines:
            overlays.append(ScreenOverlay(długość(base_screen.lines), message_lines))
        jeśli nie overlays:
            zwróć base_screen
        zwróć RenderedScreen(base_screen.lines, base_screen.cursor, krotka(overlays))

    _prompt_cell_cache: słownik[PromptCellCacheKey, krotka[RenderCell, ...]] = field(
        init=Fałsz, default_factory=słownik, repr=Fałsz
    )

    definiuj _render_line(
        self,
        prefix: tekst,
        fragments: krotka[ContentFragment, ...],
        suffix: tekst = "",
    ) -> RenderLine:
        cells: lista[RenderCell] = []
        jeśli prefix:
            cache_key = (prefix, self.can_colorize)
            cached = self._prompt_cell_cache.get(cache_key)
            jeśli cached jest Nic:
                prompt_cells = RenderLine.from_rendered_text(prefix).cells
                jeśli self.can_colorize oraz prompt_cells oraz nie ANSI_ESCAPE_SEQUENCE.search(prefix):
                    prompt_style = StyleRef.from_tag("prompt", THEME()["prompt"])
                    prompt_cells = krotka(
                        RenderCell(
                            cell.text,
                            cell.width,
                            style=prompt_style jeśli cell.text inaczej cell.style,
                            controls=cell.controls,
                        )
                        dla cell wewnątrz prompt_cells
                    )
                self._prompt_cell_cache[cache_key] = prompt_cells
                cached = prompt_cells
            cells.extend(cached)
        cells.extend(
            RenderCell(fragment.text, fragment.width, style=fragment.style)
            dla fragment wewnątrz fragments
        )
        jeśli suffix:
            cells.extend(RenderLine.from_rendered_text(suffix).cells)
        zwróć RenderLine.from_cells(cells)

    @metoda_statyczna
    definiuj process_prompt(prompt: tekst) -> krotka[tekst, liczba_całkowita]:
        r"""Return a tuple with the prompt string and its visible length.

        The prompt string has the zero-width brackets recognized by shells
        (\x01 and \x02) removed.  The length ignores anything between those
        brackets as well as any ANSI escape sequences.
        """
        prompt_content = build_prompt_content(prompt)
        zwróć prompt_content.text, prompt_content.width

    definiuj bow(self, p: liczba_całkowita | Nic = Nic) -> liczba_całkowita:
        """Return the 0-based index of the word break preceding p most
        immediately.

        p defaults to self.pos; word boundaries are determined using
        self.syntax_table."""
        jeśli p jest Nic:
            p = self.pos
        st = self.syntax_table
        b = self.buffer
        p -= 1
        dopóki p >= 0 oraz st.get(b[p], SYNTAX_WORD) != SYNTAX_WORD:
            p -= 1
        dopóki p >= 0 oraz st.get(b[p], SYNTAX_WORD) == SYNTAX_WORD:
            p -= 1
        zwróć p + 1

    definiuj eow(self, p: liczba_całkowita | Nic = Nic) -> liczba_całkowita:
        """Return the 0-based index of the word break following p most
        immediately.

        p defaults to self.pos; word boundaries are determined using
        self.syntax_table."""
        jeśli p jest Nic:
            p = self.pos
        st = self.syntax_table
        b = self.buffer
        dopóki p < długość(b) oraz st.get(b[p], SYNTAX_WORD) != SYNTAX_WORD:
            p += 1
        dopóki p < długość(b) oraz st.get(b[p], SYNTAX_WORD) == SYNTAX_WORD:
            p += 1
        zwróć p

    definiuj bol(self, p: liczba_całkowita | Nic = Nic) -> liczba_całkowita:
        """Return the 0-based index of the line break preceding p most
        immediately.

        p defaults to self.pos."""
        jeśli p jest Nic:
            p = self.pos
        b = self.buffer
        p -= 1
        dopóki p >= 0 oraz b[p] != "\n":
            p -= 1
        zwróć p + 1

    definiuj eol(self, p: liczba_całkowita | Nic = Nic) -> liczba_całkowita:
        """Return the 0-based index of the line break following p most
        immediately.

        p defaults to self.pos."""
        jeśli p jest Nic:
            p = self.pos
        b = self.buffer
        dopóki p < długość(b) oraz b[p] != "\n":
            p += 1
        zwróć p

    definiuj max_column(self, y: liczba_całkowita) -> liczba_całkowita:
        """Return the last x-offset for line y"""
        zwróć self.layout.max_column(y)

    definiuj max_row(self) -> liczba_całkowita:
        zwróć self.layout.max_row()

    definiuj get_arg(self, default: liczba_całkowita = 1) -> liczba_całkowita:
        """Return any prefix argument that the user has supplied,
        returning 'default' if there is None.  Defaults to 1.
        """
        jeśli self.arg jest Nic:
            zwróć default
        zwróć self.arg

    definiuj get_prompt(self, lineno: liczba_całkowita, cursor_on_line: logiczna) -> tekst:
        """Return what should be in the left-hand margin for line
        'lineno'."""
        jeśli self.arg jest nie Nic oraz cursor_on_line:
            prompt = f"(arg: {self.arg}) "
        albo_jeśli self.paste_mode:
            prompt = "(paste) "
        albo_jeśli "\n" wewnątrz self.buffer:
            jeśli lineno == 0:
                prompt = self.ps2
            albo_jeśli self.ps4 oraz lineno == self.buffer.count("\n"):
                prompt = self.ps4
            inaczej:
                prompt = self.ps3
        inaczej:
            prompt = self.ps1
        zwróć prompt

    definiuj push_input_trans(self, itrans: input.KeymapTranslator) -> Nic:
        self.input_trans_stack.append(self.input_trans)
        self.input_trans = itrans

    definiuj pop_input_trans(self) -> Nic:
        self.input_trans = self.input_trans_stack.pop()

    definiuj setpos_from_xy(self, x: liczba_całkowita, y: liczba_całkowita) -> Nic:
        """Set pos according to coordinates x, y"""
        self.pos = self.layout.xy_to_pos(x, y)

    definiuj pos2xy(self) -> CursorXY:
        """Return the x, y coordinates of position 'pos'."""
        zapewnij 0 <= self.pos <= długość(self.buffer)
        zwróć self.layout.pos_to_xy(self.pos)

    definiuj insert(self, text: tekst | lista[tekst]) -> Nic:
        """Insert 'text' at the insertion point."""
        start = self.pos
        self.buffer[self.pos : self.pos] = lista(text)
        self.pos += długość(text)
        self.invalidate_buffer(start)

    definiuj invalidate_cursor(self) -> Nic:
        self.invalidation = self.invalidation.with_cursor()

    definiuj invalidate_buffer(self, from_pos: liczba_całkowita) -> Nic:
        self.invalidation = self.invalidation.with_buffer(from_pos)

    definiuj invalidate_prompt(self) -> Nic:
        self._prompt_cell_cache.clear()
        self.invalidation = self.invalidation.with_prompt()

    definiuj invalidate_layout(self) -> Nic:
        self.invalidation = self.invalidation.with_layout()

    definiuj invalidate_theme(self) -> Nic:
        self._prompt_cell_cache.clear()
        self.invalidation = self.invalidation.with_theme()

    definiuj invalidate_message(self) -> Nic:
        self.invalidation = self.invalidation.with_message()

    definiuj invalidate_overlay(self) -> Nic:
        self.invalidation = self.invalidation.with_overlay()

    definiuj invalidate_full(self) -> Nic:
        self.invalidation = self.invalidation.with_full()

    definiuj clear_invalidation(self) -> Nic:
        self.invalidation = RefreshInvalidation.empty()

    definiuj update_cursor(self) -> Nic:
        """Move the cursor to reflect changes in self.pos"""
        self.cxy = self.pos2xy()
        trace("update_cursor({pos}) = {cxy}", pos=self.pos, cxy=self.cxy)
        self.console.move_cursor(*self.cxy)

    definiuj after_command(self, cmd: Command) -> Nic:
        """This function is called to allow post command cleanup."""
        jeśli pobierz_atrybut(cmd, "kills_digit_arg", Prawda):
            jeśli self.arg jest nie Nic:
                self.invalidate_prompt()
            self.arg = Nic

    definiuj prepare(self) -> Nic:
        """Get ready to run.  Call restore when finished.  You must not
        write to the console in between the calls to prepare and
        restore."""
        spróbuj:
            self.console.prepare()
            self.arg = Nic
            self.finished = Fałsz
            usuń self.buffer[:]
            self.pos = 0
            self.layout = LayoutMap.empty()
            self.cxy = self.pos2xy()
            self.lxy = (self.pos, 0)
            self.rendered_screen = RenderedScreen.empty()
            self.invalidate_full()
            self.last_command = Nic
            base_screen = self.calc_screen()
            self.rendered_screen = self.compose_rendered_screen(base_screen)
            self.invalidation = RefreshInvalidation.empty()
        wyjąwszy BłądPodstawowy:
            self.restore()
            podnieś

        dopóki self.scheduled_commands:
            cmd = self.scheduled_commands.pop()
            self.do_cmd((cmd, []))

    definiuj last_command_is(self, cls: CommandClass) -> logiczna:
        jeśli nie self.last_command:
            zwróć Fałsz
        zwróć jest_podklasą(cls, self.last_command)

    definiuj restore(self) -> Nic:
        """Clean up after a run."""
        self.console.restore()

    @contextmanager
    definiuj suspend(self) -> SimpleContextManager:
        """A context manager to delegate to another reader."""
        prev_state = {f.name: pobierz_atrybut(self, f.name) dla f wewnątrz fields(self)}
        spróbuj:
            self.restore()
            wydaj
        w_końcu:
            dla arg wewnątrz ("msg", "ps1", "ps2", "ps3", "ps4", "paste_mode"):
                ustaw_atrybut(self, arg, prev_state[arg])
            self.prepare()

    @contextmanager
    definiuj suspend_colorization(self) -> SimpleContextManager:
        spróbuj:
            old_can_colorize = self.can_colorize
            self.can_colorize = Fałsz
            wydaj
        w_końcu:
            self.can_colorize = old_can_colorize

    definiuj finish(self) -> Nic:
        """Called when a command signals that we're finished."""
        pomiń

    definiuj error(self, msg: tekst = "none") -> Nic:
        self.msg = "! " + msg + " "
        self.invalidate_message()
        self.console.beep()

    definiuj update_screen(self) -> Nic:
        jeśli self.invalidation.is_cursor_only:
            self.update_cursor()
            self.clear_invalidation()
        albo_jeśli self.invalidation.needs_screen_refresh:
            self.refresh()

    definiuj refresh(self) -> Nic:
        """Recalculate and refresh the screen."""
        self.console.height, self.console.width = self.console.getheightwidth()
        # this call sets up self.cxy, so call it first.
        base_screen = self.calc_screen()
        rendered_screen = self.compose_rendered_screen(base_screen)
        self.rendered_screen = rendered_screen
        trace(
            "reader.refresh cursor={cursor} lines={lines} "
            "dims=({width},{height}) invalidation={invalidation}",
            cursor=self.cxy,
            lines=długość(rendered_screen.composed_lines),
            width=self.console.width,
            height=self.console.height,
            invalidation=self.invalidation,
        )
        self.console.refresh(rendered_screen)
        self.clear_invalidation()

    definiuj do_cmd(self, cmd: CommandInput) -> Nic:
        """`cmd` is a tuple of "event_name" and "event", which in the current
        implementation is always just the "buffer" which happens to be a list
        of single-character strings."""

        trace("received command {cmd}", cmd=cmd)
        jeśli jest_instancją(cmd[0], tekst):
            command_type = self.commands.get(cmd[0], commands.invalid_command)
        albo_jeśli jest_instancją(cmd[0], rodzaj):
            command_type = cmd[0]
        inaczej:
            zwróć  # nothing to do

        command = command_type(self, *cmd)  # type: ignore[arg-type]
        command.do()

        self.after_command(command)
        jeśli (
            nie self.invalidation.needs_screen_refresh
            oraz nie self.invalidation.is_cursor_only
        ):
            self.invalidate_cursor()
        self.update_screen()

        jeśli command_type jest nie commands.digit_arg:
            self.last_command = command_type

        self.finished = logiczna(command.finish)
        jeśli self.finished:
            self.console.finish()
            self.finish()

    definiuj run_hooks(self) -> Nic:
        threading_hook = self.threading_hook
        jeśli threading_hook jest Nic oraz 'threading' wewnątrz sys.modules:
            od ._threading_handler importuj install_threading_hook
            install_threading_hook(self)
        jeśli threading_hook jest nie Nic:
            spróbuj:
                threading_hook()
            wyjąwszy Wyjątek:
                pomiń

        input_hook = self.console.input_hook
        jeśli input_hook:
            spróbuj:
                input_hook()
            wyjąwszy Wyjątek:
                pomiń

    definiuj handle1(self, block: logiczna = Prawda) -> logiczna:
        """Handle a single event.  Wait as long as it takes if block
        is true (the default), otherwise return False if no event is
        pending."""

        jeśli self.msg:
            self.msg = ""
            self.invalidate_message()

        dopóki Prawda:
            # We use the same timeout as in readline.c: 100ms
            self.run_hooks()
            self.console.wait(100)
            event = self.console.get_event(block=Fałsz)
            jeśli nie event:
                jeśli block:
                    kontynuuj
                zwróć Fałsz

            translate = Prawda

            jeśli event.evt == "key":
                self.input_trans.push(event)
            albo_jeśli event.evt == "scroll":
                self.invalidate_full()
                self.refresh()
                zwróć Prawda
            albo_jeśli event.evt == "resize":
                self.invalidate_full()
                self.refresh()
                zwróć Prawda
            inaczej:
                translate = Fałsz

            jeśli translate:
                cmd = self.input_trans.get()
            inaczej:
                cmd = [event.evt, event.data]

            jeśli cmd jest Nic:
                jeśli block:
                    kontynuuj
                zwróć Fałsz

            self.do_cmd(cmd)
            zwróć Prawda

    definiuj push_char(self, char: liczba_całkowita | bajty) -> Nic:
        self.console.push_char(char)
        self.handle1(block=Fałsz)

    definiuj readline(self, startup_hook: Callback | Nic = Nic) -> tekst:
        """Read a line.  The implementation of this method also shows
        how to drive Reader if you want more control over the event
        loop."""
        self.prepare()
        spróbuj:
            jeśli startup_hook jest nie Nic:
                startup_hook()
            self.refresh()
            dopóki nie self.finished:
                self.handle1()
            zwróć self.get_unicode()

        w_końcu:
            self.restore()

    definiuj bind(self, spec: KeySpec, command: CommandName) -> Nic:
        self.keymap = self.keymap + ((spec, command),)
        self.input_trans = input.KeymapTranslator(
            self.keymap, invalid_cls="invalid-key", character_cls="self-insert"
        )

    definiuj get_unicode(self) -> tekst:
        """Return the current buffer as a unicode string."""
        zwróć "".join(self.buffer)
