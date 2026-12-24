importuj linecache
importuj reprlib
importuj traceback

od . importuj base_futures
od . importuj coroutines


definiuj _task_repr_info(task):
    info = base_futures._future_repr_info(task)

    jeśli task.cancelling() oraz nie task.done():
        # replace status
        info[0] = 'cancelling'

    info.insert(1, 'name=%r' % task.get_name())

    jeśli task._fut_waiter jest nie Nic:
        info.insert(2, f'wait_for={task._fut_waiter!r}')

    jeśli task._coro:
        coro = coroutines._format_coroutine(task._coro)
        info.insert(2, f'coro=<{coro}>')

    zwróć info


@reprlib.recursive_repr()
definiuj _task_repr(task):
    info = ' '.join(_task_repr_info(task))
    zwróć f'<{task.__class__.__name__} {info}>'


definiuj _task_get_stack(task, limit):
    frames = []
    jeśli ma_atrybut(task._coro, 'cr_frame'):
        # case 1: 'async def' coroutines
        f = task._coro.cr_frame
    albo_jeśli ma_atrybut(task._coro, 'gi_frame'):
        # case 2: legacy coroutines
        f = task._coro.gi_frame
    albo_jeśli ma_atrybut(task._coro, 'ag_frame'):
        # case 3: async generators
        f = task._coro.ag_frame
    inaczej:
        # case 4: unknown objects
        f = Nic
    jeśli f jest nie Nic:
        dopóki f jest nie Nic:
            jeśli limit jest nie Nic:
                jeśli limit <= 0:
                    przerwij
                limit -= 1
            frames.append(f)
            f = f.f_back
        frames.reverse()
    albo_jeśli task._exception jest nie Nic:
        tb = task._exception.__traceback__
        dopóki tb jest nie Nic:
            jeśli limit jest nie Nic:
                jeśli limit <= 0:
                    przerwij
                limit -= 1
            frames.append(tb.tb_frame)
            tb = tb.tb_next
    zwróć frames


definiuj _task_print_stack(task, limit, file):
    exc = task._exception
    tb = exc.__traceback__ jeśli exc jest nie Nic inaczej Nic
    extracted_list = []
    checked = zbiór()
    dla f wewnątrz task.get_stack(limit=limit):
        jeśli tb jest nie Nic:
            lineno = tb.tb_lineno
            tb = tb.tb_next
        inaczej:
            lineno = f.f_lineno
        co = f.f_code
        filename = co.co_filename
        name = co.co_name
        jeśli filename nie wewnątrz checked:
            checked.add(filename)
            linecache.checkcache(filename)
        line = linecache.getline(filename, lineno, f.f_globals)
        extracted_list.append((filename, lineno, name, line))

    jeśli nie extracted_list:
        wyświetl(f'No stack for {task!r}', file=file)
    albo_jeśli exc jest nie Nic:
        wyświetl(f'Traceback for {task!r} (most recent call last):', file=file)
    inaczej:
        wyświetl(f'Stack for {task!r} (most recent call last):', file=file)

    traceback.print_list(extracted_list, file=file)
    jeśli exc jest nie Nic:
        dla line wewnątrz traceback.format_exception_only(exc.__class__, exc):
            wyświetl(line, file=file, end='')
