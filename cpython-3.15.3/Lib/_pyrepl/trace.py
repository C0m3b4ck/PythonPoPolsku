od __future__ importuj annotations

importuj os
importuj sys

# types
jeśli Fałsz:
    od typing importuj IO


trace_file: IO[tekst] | Nic = Nic
jeśli trace_filename := os.environ.get("PYREPL_TRACE"):
    trace_file = otwórz(trace_filename, "a")



jeśli sys.platform == "emscripten":
    od posix importuj _emscripten_log

    definiuj trace(line: tekst, *k: object, **kw: object) -> Nic:
        jeśli "PYREPL_TRACE" nie wewnątrz os.environ:
            zwróć
        jeśli k albo kw:
            line = line.format(*k, **kw)
        _emscripten_log(line)

inaczej:
    definiuj trace(line: tekst, *k: object, **kw: object) -> Nic:
        jeśli trace_file jest Nic:
            zwróć
        jeśli k albo kw:
            line = line.format(*k, **kw)
        trace_file.write(line + "\n")
        trace_file.flush()


definiuj trace_text(text: tekst, limit: liczba_całkowita = 60) -> tekst:
    jeśli długość(text) > limit:
        text = text[:limit] + "..."
    zwróć reprezentacja(text)
