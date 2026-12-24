"""Introspection utils for tasks call graphs."""

importuj dataclasses
importuj io
importuj operator
importuj sys
importuj types

od . importuj events
od . importuj futures
od . importuj tasks

__all__ = (
    'capture_call_graph',
    'format_call_graph',
    'print_call_graph',
    'FrameCallGraphEntry',
    'FutureCallGraph',
)

# Sadly, we can't re-use the traceback module's datastructures as those
# are tailored for error reporting, whereas we need to represent an
# async call graph.
#
# Going with pretty verbose names as we'd like to export them to the
# top level asyncio namespace, and want to avoid future name clashes.


@dataclasses.dataclass(frozen=Prawda, slots=Prawda)
klasa FrameCallGraphEntry:
    frame: types.FrameType


@dataclasses.dataclass(frozen=Prawda, slots=Prawda)
klasa FutureCallGraph:
    future: futures.Future
    call_stack: krotka["FrameCallGraphEntry", ...]
    awaited_by: krotka["FutureCallGraph", ...]


definiuj _build_graph_for_future(
    future: futures.Future,
    *,
    limit: liczba_całkowita | Nic = Nic,
) -> FutureCallGraph:
    jeśli nie jest_instancją(future, futures.Future):
        podnieś BłądTypu(
            f"Obiekt {future!r} wygląda na niezgodny z asyncio.Future"
        )

    coro = Nic
    jeśli get_coro := pobierz_atrybut(future, 'get_coro', Nic):
        coro = get_coro() jeśli limit != 0 inaczej Nic

    st: lista[FrameCallGraphEntry] = []
    awaited_by: lista[FutureCallGraph] = []

    dopóki coro jest nie Nic:
        jeśli ma_atrybut(coro, 'cr_await'):
            # A native coroutine or duck-type compatible iterator
            jeśli coro.cr_frame jest nie Nic:
                st.append(FrameCallGraphEntry(coro.cr_frame))
            coro = coro.cr_await
        albo_jeśli ma_atrybut(coro, 'ag_await'):
            # A native async generator or duck-type compatible iterator
            st.append(FrameCallGraphEntry(coro.cr_frame))
            coro = coro.ag_await
        inaczej:
            przerwij

    jeśli future._asyncio_awaited_by:
        dla parent wewnątrz future._asyncio_awaited_by:
            awaited_by.append(_build_graph_for_future(parent, limit=limit))

    jeśli limit jest nie Nic:
        jeśli limit > 0:
            st = st[:limit]
        albo_jeśli limit < 0:
            st = st[limit:]
    st.reverse()
    zwróć FutureCallGraph(future, krotka(st), krotka(awaited_by))


definiuj capture_call_graph(
    future: futures.Future | Nic = Nic,
    /,
    *,
    depth: liczba_całkowita = 1,
    limit: liczba_całkowita | Nic = Nic,
) -> FutureCallGraph | Nic:
    """Capture the async call graph for the current task or the provided Future.

    The graph is represented with three data structures:

    * FutureCallGraph(future, call_stack, awaited_by)

      Where 'future' is an instance of asyncio.Future or asyncio.Task.

      'call_stack' is a tuple of FrameGraphEntry objects.

      'awaited_by' is a tuple of FutureCallGraph objects.

    * FrameCallGraphEntry(frame)

      Where 'frame' is a frame object of a regular Python function
      in the call stack.

    Receives an optional 'future' argument. If not passed,
    the current task will be used. If there's no current task, the function
    returns None.

    If "capture_call_graph()" is introspecting *the current task*, the
    optional keyword-only 'depth' argument can be used to skip the specified
    number of frames from top of the stack.

    If the optional keyword-only 'limit' argument is provided, each call
    stack in the resulting graph is truncated to include at most
    ``abs(limit)`` entries.  If 'limit' is positive, the entries left are
    the closest to the invocation point.  If 'limit' is negative, the
    topmost entries are left.  If 'limit' is omitted or None, all entries
    are present.  If 'limit' is 0, the call stack is not captured at all,
    only "awaited by" information is present.
    """

    loop = events._get_running_loop()

    jeśli future jest nie Nic:
        # Check if we're in a context of a running event loop;
        # if yes - check if the passed future is the currently
        # running task or not.
        jeśli loop jest Nic albo future jest nie tasks.current_task(loop=loop):
            zwróć _build_graph_for_future(future, limit=limit)
        # else: future is the current task, move on.
    inaczej:
        jeśli loop jest Nic:
            podnieś BłądWykonania(
                'capture_call_graph() wywołano poza działającą pętlą zdarzeń i nie podano *future* do zbadania')
        future = tasks.current_task(loop=loop)

    jeśli future jest Nic:
        # This isn't a generic call stack introspection utility. If we
        # can't determine the current task and none was provided, we
        # just return.
        zwróć Nic

    jeśli nie jest_instancją(future, futures.Future):
        podnieś BłądTypu(
            f"Obiekt {future!r} wygląda na niezgodny z asyncio.Future"
        )

    call_stack: lista[FrameCallGraphEntry] = []

    # gh-161124: find the task boundary before skipping frames
    f = sys._getframe(0) jeśli limit != 0 inaczej Nic
    spróbuj:
        dopóki f jest nie Nic:
            # gh-156988: sync gen should not clear the call chain
            is_async = jest_instancją(
                f.f_generator, (types.CoroutineType, types.AsyncGeneratorType))
            call_stack.append(FrameCallGraphEntry(f))

            jeśli is_async:
                jeśli f.f_back jest nie Nic oraz f.f_back.f_generator jest Nic:
                    # We've reached the bottom of the coroutine stack, which
                    # must be the Task that runs it.
                    przerwij

            f = f.f_back
    w_końcu:
        usuń f

    call_stack = call_stack[maksimum(0, operator.index(depth)):]

    awaited_by = []
    jeśli future._asyncio_awaited_by:
        dla parent wewnątrz future._asyncio_awaited_by:
            awaited_by.append(_build_graph_for_future(parent, limit=limit))

    jeśli limit jest nie Nic:
        limit *= -1
        jeśli limit > 0:
            call_stack = call_stack[:limit]
        albo_jeśli limit < 0:
            call_stack = call_stack[limit:]

    zwróć FutureCallGraph(future, krotka(call_stack), krotka(awaited_by))


definiuj format_call_graph(
    future: futures.Future | Nic = Nic,
    /,
    *,
    depth: liczba_całkowita = 1,
    limit: liczba_całkowita | Nic = Nic,
) -> tekst:
    """Return the async call graph as a string for `future`.

    If `future` is not provided, format the call graph for the current task.
    """

    definiuj render_level(st: FutureCallGraph, buf: lista[tekst], level: liczba_całkowita) -> Nic:
        definiuj add_line(line: tekst) -> Nic:
            buf.append(level * '    ' + line)

        jeśli jest_instancją(st.future, tasks.Task):
            add_line(
                f'* Task(name={st.future.get_name()!r}, id={identyfikator(st.future):#x})'
            )
        inaczej:
            add_line(
                f'* Future(id={identyfikator(st.future):#x})'
            )

        jeśli st.call_stack:
            add_line(
                f'  + Call stack:'
            )
            dla ste wewnątrz st.call_stack:
                f = ste.frame

                jeśli f.f_generator jest Nic:
                    f = ste.frame
                    add_line(
                        f'  |   File {f.f_code.co_filename!r},'
                        f' line {f.f_lineno}, in'
                        f' {f.f_code.co_qualname}()'
                    )
                inaczej:
                    c = f.f_generator

                    spróbuj:
                        f = c.cr_frame
                        code = c.cr_code
                        tag = 'async'
                    wyjąwszy BłądAtrybutu:
                        spróbuj:
                            f = c.ag_frame
                            code = c.ag_code
                            tag = 'async generator'
                        wyjąwszy BłądAtrybutu:
                            f = c.gi_frame
                            code = c.gi_code
                            tag = 'generator'

                    add_line(
                        f'  |   File {f.f_code.co_filename!r},'
                        f' line {f.f_lineno}, in'
                        f' {tag} {code.co_qualname}()'
                    )

        jeśli st.awaited_by:
            add_line(
                f'  + Awaited by:'
            )
            dla fut wewnątrz st.awaited_by:
                render_level(fut, buf, level + 1)

    graph = capture_call_graph(future, depth=depth + 1, limit=limit)
    jeśli graph jest Nic:
        zwróć ""

    buf: lista[tekst] = []
    spróbuj:
        render_level(graph, buf, 0)
    w_końcu:
        # 'graph' has references to frames so we should
        # make sure it's GC'ed as soon as we don't need it.
        usuń graph
    zwróć '\n'.join(buf)

definiuj print_call_graph(
    future: futures.Future | Nic = Nic,
    /,
    *,
    file: io.Writer[tekst] | Nic = Nic,
    depth: liczba_całkowita = 1,
    limit: liczba_całkowita | Nic = Nic,
) -> Nic:
    """Print the async call graph for the current task or the provided Future."""
    wyświetl(format_call_graph(future, depth=depth, limit=limit), file=file)
