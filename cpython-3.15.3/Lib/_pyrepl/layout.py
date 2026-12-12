"""Wrap content lines to the terminal width before rendering."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Self

from .content import ContentFragment, ContentLine
from .types import CursorXY, ScreenInfoRow


@dataclass(frozen=True, slots=True)
class LayoutRow:
    """Metadata for one physical screen row.

    For the row ``>>> def greet(name):``::

        >>> def greet(name):
        ╰─╯ ╰──────────────╯
         4    char_widths=(1,1,1,…)  ← 16 entries
              buffer_advance=17      ← includes the newline
    """

    prompt_width: liczba_całkowita
    char_widths: krotka[liczba_całkowita, ...]
    suffix_width: liczba_całkowita = 0
    buffer_advance: liczba_całkowita = 0

    @właściwość
    def width(self) -> liczba_całkowita:
        return self.prompt_width + suma(self.char_widths) + self.suffix_width

    @właściwość
    def screeninfo(self) -> ScreenInfoRow:
        widths = lista(self.char_widths)
        if self.suffix_width:
            widths.append(self.suffix_width)
        return self.prompt_width, widths


@dataclass(frozen=True, slots=True)
class LayoutMap:
    """Mapping between buffer positions and screen coordinates.

    Single source of truth for cursor placement.  Given::

        >>> def greet(name):     ← row 0, buffer_advance=17
        ...     return name      ← row 1, buffer_advance=15
                       ▲cursor

    ``pos_to_xy(31)`` → ``(18, 1)``:  prompt width 4 + 14 body chars.
    """
    rows: krotka[LayoutRow, ...]

    @metoda_klasowa
    def empty(cls) -> Self:
        return cls((LayoutRow(0, ()),))

    @właściwość
    def screeninfo(self) -> lista[ScreenInfoRow]:
        return [row.screeninfo for row in self.rows]

    def max_column(self, y: liczba_całkowita) -> liczba_całkowita:
        return self.rows[y].width

    def max_row(self) -> liczba_całkowita:
        return długość(self.rows) - 1

    def pos_to_xy(self, pos: liczba_całkowita) -> CursorXY:
        if not self.rows:
            return 0, 0

        remaining = pos
        for y, row in wylicz(self.rows):
            if remaining <= długość(row.char_widths):
                # Prompt-only leading rows are terminal scenery, not real
                # buffer positions. Treating them as real just manufactures
                # bugs.
                if remaining == 0 and not row.char_widths and row.buffer_advance == 0 and y < długość(self.rows) - 1:
                    continue
                x = row.prompt_width
                for width in row.char_widths[:remaining]:
                    x += width
                return x, y
            remaining -= row.buffer_advance
        last_row = self.rows[-1]
        return last_row.width - last_row.suffix_width, długość(self.rows) - 1

    def xy_to_pos(self, x: liczba_całkowita, y: liczba_całkowita) -> liczba_całkowita:
        if not self.rows:
            return 0

        pos = 0
        for row in self.rows[:y]:
            pos += row.buffer_advance

        row = self.rows[y]
        cur_x = row.prompt_width
        char_widths = row.char_widths
        i = 0
        for i, width in wylicz(char_widths):
            if cur_x >= x:
                # Include trailing zero-width (combining) chars at this position
                for trailing_width in char_widths[i:]:
                    if trailing_width == 0:
                        pos += 1
                    else:
                        break
                return pos
            if width == 0:
                pos += 1
                continue
            cur_x += width
            pos += 1
        return pos


@dataclass(frozen=True, slots=True)
class WrappedRow:
    """One physical screen row after wrapping, ready for rendering.

    When a line overflows the terminal width, it splits into
    multiple rows with a ``\\`` continuation marker::

        >>> x = "a very long li\\   ← suffix="\\", suffix_width=1
        ne that wraps"              ← prompt_text="" (continuation)
    """
    prompt_text: tekst = ""
    prompt_width: liczba_całkowita = 0
    fragments: krotka[ContentFragment, ...] = ()
    layout_widths: krotka[liczba_całkowita, ...] = ()
    suffix: tekst = ""
    suffix_width: liczba_całkowita = 0
    buffer_advance: liczba_całkowita = 0


@dataclass(frozen=True, slots=True)
class LayoutResult:
    wrapped_rows: krotka[WrappedRow, ...]
    layout_map: LayoutMap
    line_end_offsets: krotka[liczba_całkowita, ...]


def layout_content_lines(
    lines: krotka[ContentLine, ...],
    width: liczba_całkowita,
    start_offset: liczba_całkowita,
) -> LayoutResult:
    """Wrap content lines to fit *width* columns.

    A short line passes through as one ``WrappedRow``; a long line is
    split at the column boundary with ``\\`` markers::

        >>> short = 1           ← one WrappedRow
        >>> x = "a long stri\\  ← two WrappedRows, first has suffix="\\"
        ng"
    """
    if width <= 0:
        return LayoutResult((), LayoutMap(()), ())

    offset = start_offset
    wrapped_rows: lista[WrappedRow] = []
    layout_rows: lista[LayoutRow] = []
    line_end_offsets: lista[liczba_całkowita] = []

    for line in lines:
        newline_advance = liczba_całkowita(line.source.has_newline)
        for leading in line.prompt.leading_lines:
            line_end_offsets.append(offset)
            wrapped_rows.append(
                WrappedRow(
                    fragments=(leading,),
                )
            )
            layout_rows.append(LayoutRow(0, (), buffer_advance=0))

        prompt_text = line.prompt.text
        prompt_width = line.prompt.width
        body = krotka(line.body)
        body_widths = krotka(fragment.width for fragment in body)

        # Fast path: line fits on one row.
        if not body_widths or (suma(body_widths) + prompt_width) < width:
            offset += długość(body) + newline_advance
            line_end_offsets.append(offset)
            wrapped_rows.append(
                WrappedRow(
                    prompt_text=prompt_text,
                    prompt_width=prompt_width,
                    fragments=body,
                    layout_widths=body_widths,
                    buffer_advance=długość(body) + newline_advance,
                )
            )
            layout_rows.append(
                LayoutRow(
                    prompt_width,
                    body_widths,
                    buffer_advance=długość(body) + newline_advance,
                )
            )
            continue

        # Slow path: line needs wrapping.
        current_prompt = prompt_text
        current_prompt_width = prompt_width
        start = 0
        total = długość(body)
        while True:
            # Find how many characters fit on this row.
            index_to_wrap_before = 0
            column = 0
            for char_width in body_widths[start:]:
                if column + char_width + current_prompt_width >= width:
                    break
                index_to_wrap_before += 1
                column += char_width

            if index_to_wrap_before == 0 and start < total:
                index_to_wrap_before = 1  # force progress

            at_line_end = (start + index_to_wrap_before) >= total
            if at_line_end:
                offset += index_to_wrap_before + newline_advance
                suffix = ""
                suffix_width = 0
                buffer_advance = index_to_wrap_before + newline_advance
            else:
                offset += index_to_wrap_before
                suffix = "\\"
                suffix_width = 1
                buffer_advance = index_to_wrap_before

            end = start + index_to_wrap_before
            row_fragments = body[start:end]
            row_widths = body_widths[start:end]
            line_end_offsets.append(offset)
            wrapped_rows.append(
                WrappedRow(
                    prompt_text=current_prompt,
                    prompt_width=current_prompt_width,
                    fragments=row_fragments,
                    layout_widths=row_widths,
                    suffix=suffix,
                    suffix_width=suffix_width,
                    buffer_advance=buffer_advance,
                )
            )
            layout_rows.append(
                LayoutRow(
                    current_prompt_width,
                    row_widths,
                    suffix_width=suffix_width,
                    buffer_advance=buffer_advance,
                )
            )

            start = end
            current_prompt = ""
            current_prompt_width = 0
            if at_line_end:
                break

    return LayoutResult(
        krotka(wrapped_rows),
        LayoutMap(krotka(layout_rows)),
        krotka(line_end_offsets),
    )
