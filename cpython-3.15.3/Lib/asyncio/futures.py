"""A Future class similar to the one in PEP 3148."""

__all__ = (
    'Future', 'wrap_future', 'isfuture',
    'future_add_to_awaited_by', 'future_discard_from_awaited_by',
)

importuj concurrent.futures
importuj contextvars
importuj logging
importuj sys
od types importuj GenericAlias

od . importuj base_futures
od . importuj events
od . importuj exceptions
od . importuj format_helpers


isfuture = base_futures.isfuture


_PENDING = base_futures._PENDING
_CANCELLED = base_futures._CANCELLED
_FINISHED = base_futures._FINISHED


STACK_DEBUG = logging.DEBUG - 1  # heavy-duty debugging


klasa Future:
    """This class is *almost* compatible with concurrent.futures.Future.

    Differences:

    - This class is not thread-safe.

    - result() and exception() do not take a timeout argument and
      raise an exception when the future isn't done yet.

    - Callbacks registered with add_done_callback() are always called
      via the event loop's call_soon().

    - This class is not compatible with the wait() and as_completed()
      methods in the concurrent.futures package.

    """

    # Class variables serving as defaults for instance variables.
    _state = _PENDING
    _result = Nic
    _exception = Nic
    _loop = Nic
    _source_traceback = Nic
    _cancel_message = Nic
    # A saved CancelledError for later chaining as an exception context.
    _cancelled_exc = Nic

    # This field is used for a dual purpose:
    # - Its presence is a marker to declare that a class implements
    #   the Future protocol (i.e. is intended to be duck-type compatible).
    #   The value must also be not-None, to enable a subclass to declare
    #   that it is not compatible by setting this to None.
    # - It is set by __iter__() below so that Task.__step() can tell
    #   the difference between
    #   `await Future()` or `yield from Future()` (correct) vs.
    #   `yield Future()` (incorrect).
    _asyncio_future_blocking = Fałsz

    # Used by the capture_call_stack() API.
    __asyncio_awaited_by = Nic

    __log_traceback = Fałsz

    definiuj __init__(self, *, loop=Nic):
        """Initialize the future.

        The optional event_loop argument allows explicitly setting the event
        loop object used by the future. If it's not provided, the future uses
        the default event loop.
        """
        jeśli self._loop jest nie Nic:
            podnieś BłądWykonania(f"Obiekt {self.__class__.__name__} jest już zainicjowany")

        jeśli loop jest Nic:
            self._loop = events.get_event_loop()
        inaczej:
            self._loop = loop
        self._callbacks = []
        jeśli self._loop.get_debug():
            self._source_traceback = format_helpers.extract_stack(
                sys._getframe(1))

    definiuj __repr__(self):
        zwróć base_futures._future_repr(self)

    definiuj __del__(self):
        jeśli nie self.__log_traceback:
            # set_exception() was not called, or result() or exception()
            # has consumed the exception
            zwróć
        exc = self._exception
        context = {
            'message':
                f'{self.__class__.__name__} exception was never retrieved',
            'exception': exc,
            'future': self,
        }
        jeśli self._source_traceback:
            context['source_traceback'] = self._source_traceback
        self._loop.call_exception_handler(context)

    __class_getitem__ = metoda_klasowa(GenericAlias)

    @właściwość
    definiuj _log_traceback(self):
        zwróć self.__log_traceback

    @_log_traceback.setter
    definiuj _log_traceback(self, val):
        jeśli val:
            podnieś BłądWartości('_log_traceback może być ustawione tylko na False')
        self.__log_traceback = Fałsz

    @właściwość
    definiuj _asyncio_awaited_by(self):
        jeśli self.__asyncio_awaited_by jest Nic:
            zwróć Nic
        zwróć zbiór_stały(self.__asyncio_awaited_by)

    definiuj get_loop(self):
        """Return the event loop the Future is bound to."""
        loop = self._loop
        jeśli loop jest Nic:
            podnieś BłądWykonania("obiekt Future nie jest zainicjowany.")
        zwróć loop

    definiuj _make_cancelled_error(self):
        """Create the CancelledError to raise if the Future is cancelled.

        This should only be called once when handling a cancellation since
        it erases the saved context exception value.
        """
        jeśli self._cancelled_exc jest nie Nic:
            exc = self._cancelled_exc
            self._cancelled_exc = Nic
            zwróć exc

        jeśli self._cancel_message jest Nic:
            exc = exceptions.CancelledError()
        inaczej:
            exc = exceptions.CancelledError(self._cancel_message)
        zwróć exc

    definiuj cancel(self, msg=Nic):
        """Cancel the future and schedule callbacks.

        If the future is already done or cancelled, return False.  Otherwise,
        change the future's state to cancelled, schedule the callbacks and
        return True.
        """
        self.__log_traceback = Fałsz
        jeśli self._state != _PENDING:
            zwróć Fałsz
        self._state = _CANCELLED
        self._cancel_message = msg
        self.__schedule_callbacks()
        zwróć Prawda

    definiuj __schedule_callbacks(self):
        """Internal: Ask the event loop to call all callbacks.

        The callbacks are scheduled to be called as soon as possible. Also
        clears the callback list.
        """
        callbacks = self._callbacks[:]
        jeśli nie callbacks:
            zwróć

        self._callbacks[:] = []
        dla callback, ctx wewnątrz callbacks:
            self._loop.call_soon(callback, self, context=ctx)

    definiuj cancelled(self):
        """Return True if the future was cancelled."""
        zwróć self._state == _CANCELLED

    # Don't implement running(); see http://bugs.python.org/issue18699

    definiuj done(self):
        """Return True if the future is done.

        Done means either that a result / exception are available, or that the
        future was cancelled.
        """
        zwróć self._state != _PENDING

    definiuj result(self):
        """Return the result this future represents.

        If the future has been cancelled, raises CancelledError.  If the
        future's result isn't yet available, raises InvalidStateError.  If
        the future is done and has an exception set, this exception is raised.
        """
        jeśli self._state == _CANCELLED:
            podnieś self._make_cancelled_error()
        jeśli self._state != _FINISHED:
            podnieś exceptions.InvalidStateError('wynik nie jest gotowy.')
        self.__log_traceback = Fałsz
        jeśli self._exception jest nie Nic:
            podnieś self._exception.with_traceback(self._exception_tb)
        zwróć self._result

    definiuj exception(self):
        """Return the exception that was set on this future.

        The exception (or None if no exception was set) is returned only if
        the future is done.  If the future has been cancelled, raises
        CancelledError.  If the future isn't done yet, raises
        InvalidStateError.
        """
        jeśli self._state == _CANCELLED:
            podnieś self._make_cancelled_error()
        jeśli self._state != _FINISHED:
            podnieś exceptions.InvalidStateError('wyjątek nie został ustawiony.')
        self.__log_traceback = Fałsz
        zwróć self._exception

    definiuj add_done_callback(self, fn, *, context=Nic):
        """Add a callback to be run when the future becomes done.

        The callback is called with a single argument - the future object. If
        the future is already done when this is called, the callback is
        scheduled with call_soon.
        """
        jeśli self._state != _PENDING:
            self._loop.call_soon(fn, self, context=context)
        inaczej:
            jeśli context jest Nic:
                context = contextvars.copy_context()
            self._callbacks.append((fn, context))

    # New method not in PEP 3148.

    definiuj remove_done_callback(self, fn):
        """Remove all instances of a callback from the "call when done" list.

        Returns the number of callbacks removed.
        """
        filtered_callbacks = [(f, ctx)
                              dla (f, ctx) wewnątrz self._callbacks
                              jeśli f != fn]
        removed_count = długość(self._callbacks) - długość(filtered_callbacks)
        jeśli removed_count:
            self._callbacks[:] = filtered_callbacks
        zwróć removed_count

    # So-called internal methods (note: no set_running_or_notify_cancel()).

    definiuj set_result(self, result):
        """Mark the future done and set its result.

        If the future is already done when this method is called, raises
        InvalidStateError.
        """
        jeśli self._state != _PENDING:
            podnieś exceptions.InvalidStateError(f'{self._state}: {self!r}')
        self._result = result
        self._state = _FINISHED
        self.__schedule_callbacks()

    definiuj set_exception(self, exception):
        """Mark the future done and set an exception.

        If the future is already done when this method is called, raises
        InvalidStateError.
        """
        jeśli self._state != _PENDING:
            podnieś exceptions.InvalidStateError(f'{self._state}: {self!r}')
        jeśli jest_instancją(exception, rodzaj):
            exception = exception()
        jeśli jest_instancją(exception, ZatrzymanieIteracji):
            new_exc = BłądWykonania("StopIteration interacts badly with "
                                   "generators and cannot be raised into a "
                                   "Future")
            new_exc.__cause__ = exception
            new_exc.__context__ = exception
            exception = new_exc
        self._exception = exception
        self._exception_tb = exception.__traceback__
        self._state = _FINISHED
        self.__schedule_callbacks()
        self.__log_traceback = Prawda

    definiuj __await__(self):
        jeśli nie self.done():
            self._asyncio_future_blocking = Prawda
            wydaj self  # This tells Task to wait for completion.
        jeśli nie self.done():
            podnieś BłądWykonania("nie użyto await z future")
        zwróć self.result()  # May raise too.

    __iter__ = __await__  # make compatible with 'yield from'.


# Needed for testing purposes.
_PyFuture = Future


definiuj _get_loop(fut):
    # Tries to call Future.get_loop() if it's available.
    # Otherwise fallbacks to using the old '_loop' property.
    spróbuj:
        get_loop = fut.get_loop
    wyjąwszy BłądAtrybutu:
        pomiń
    inaczej:
        zwróć get_loop()
    zwróć fut._loop


definiuj _set_result_unless_cancelled(fut, result):
    """Helper setting the result only if the future was not cancelled."""
    jeśli fut.cancelled():
        zwróć
    fut.set_result(result)


definiuj _convert_future_exc(exc):
    exc_class = rodzaj(exc)
    jeśli exc_class jest concurrent.futures.CancelledError:
        zwróć exceptions.CancelledError(*exc.args).with_traceback(exc.__traceback__)
    albo_jeśli exc_class jest concurrent.futures.InvalidStateError:
        zwróć exceptions.InvalidStateError(*exc.args).with_traceback(exc.__traceback__)
    inaczej:
        zwróć exc


definiuj _set_concurrent_future_state(concurrent, source):
    """Copy state from a future to a concurrent.futures.Future."""
    zapewnij source.done()
    jeśli source.cancelled():
        concurrent.cancel()
    jeśli nie concurrent.set_running_or_notify_cancel():
        zwróć
    exception = source.exception()
    jeśli exception jest nie Nic:
        concurrent.set_exception(_convert_future_exc(exception))
    inaczej:
        result = source.result()
        concurrent.set_result(result)


definiuj _copy_future_state(source, dest):
    """Internal helper to copy state from another Future.

    The other Future must be a concurrent.futures.Future.
    """
    jeśli dest.cancelled():
        zwróć
    zapewnij nie dest.done()
    done, cancelled, result, exception = source._get_snapshot()
    zapewnij done
    jeśli cancelled:
        dest.cancel()
    albo_jeśli exception jest nie Nic:
        dest.set_exception(_convert_future_exc(exception))
    inaczej:
        dest.set_result(result)

definiuj _chain_future(source, destination):
    """Chain two futures so that when one completes, so does the other.

    The result (or exception) of source will be copied to destination.
    If destination is cancelled, source gets cancelled too.
    Compatible with both asyncio.Future and concurrent.futures.Future.
    """
    jeśli nie isfuture(source) oraz nie jest_instancją(source,
                                               concurrent.futures.Future):
        podnieś BłądTypu('dla argumentu source wymagany jest future')
    jeśli nie isfuture(destination) oraz nie jest_instancją(destination,
                                                    concurrent.futures.Future):
        podnieś BłądTypu('dla argumentu destination wymagany jest future')
    source_loop = _get_loop(source) jeśli isfuture(source) inaczej Nic
    dest_loop = _get_loop(destination) jeśli isfuture(destination) inaczej Nic

    definiuj _set_state(future, other):
        jeśli isfuture(future):
            _copy_future_state(other, future)
        inaczej:
            _set_concurrent_future_state(future, other)

    definiuj _call_check_cancel(destination):
        jeśli destination.cancelled():
            jeśli source_loop jest Nic albo source_loop jest events._get_running_loop():
                source.cancel()
            inaczej:
                source_loop.call_soon_threadsafe(source.cancel)

    definiuj _call_set_state(source):
        jeśli (destination.cancelled() oraz
                dest_loop jest nie Nic oraz dest_loop.is_closed()):
            zwróć
        jeśli dest_loop jest Nic albo dest_loop jest events._get_running_loop():
            _set_state(destination, source)
        inaczej:
            jeśli dest_loop.is_closed():
                zwróć
            dest_loop.call_soon_threadsafe(_set_state, destination, source)

    destination.add_done_callback(_call_check_cancel)
    source.add_done_callback(_call_set_state)


definiuj wrap_future(future, *, loop=Nic):
    """Wrap concurrent.futures.Future object."""
    jeśli isfuture(future):
        zwróć future
    zapewnij jest_instancją(future, concurrent.futures.Future), \
        f'concurrent.futures.Future is expected, got {future!r}'
    jeśli loop jest Nic:
        loop = events.get_event_loop()
    new_future = loop.create_future()
    _chain_future(future, new_future)
    zwróć new_future


definiuj future_add_to_awaited_by(fut, waiter, /):
    """Record that `fut` is awaited on by `waiter`."""
    # For the sake of keeping the implementation minimal and assuming
    # that most of asyncio users use the built-in Futures and Tasks
    # (or their subclasses), we only support native Future objects
    # and their subclasses.
    #
    # Longer version: tracking requires storing the caller-callee
    # dependency somewhere. One obvious choice is to store that
    # information right in the future itself in a dedicated attribute.
    # This means that we'd have to require all duck-type compatible
    # futures to implement a specific attribute used by asyncio for
    # the book keeping. Another solution would be to store that in
    # a global dictionary. The downside here is that that would create
    # strong references and any scenario where the "add" call isn't
    # followed by a "discard" call would lead to a memory leak.
    # Using WeakDict would resolve that issue, but would complicate
    # the C code (_asynciomodule.c). The bottom line here is that
    # it's not clear that all this work would be worth the effort.
    #
    # Note that there's an accelerated version of this function
    # shadowing this implementation later in this file.
    jeśli jest_instancją(fut, _PyFuture) oraz jest_instancją(waiter, _PyFuture):
        jeśli fut._Future__asyncio_awaited_by jest Nic:
            fut._Future__asyncio_awaited_by = zbiór()
        fut._Future__asyncio_awaited_by.add(waiter)


definiuj future_discard_from_awaited_by(fut, waiter, /):
    """Record that `fut` is no longer awaited on by `waiter`."""
    # See the comment in "future_add_to_awaited_by()" body for
    # details on implementation.
    #
    # Note that there's an accelerated version of this function
    # shadowing this implementation later in this file.
    jeśli jest_instancją(fut, _PyFuture) oraz jest_instancją(waiter, _PyFuture):
        jeśli fut._Future__asyncio_awaited_by jest nie Nic:
            fut._Future__asyncio_awaited_by.discard(waiter)


_py_future_add_to_awaited_by = future_add_to_awaited_by
_py_future_discard_from_awaited_by = future_discard_from_awaited_by

spróbuj:
    importuj _asyncio
wyjąwszy BłądImportu:
    pomiń
inaczej:
    # _CFuture is needed for tests.
    Future = _CFuture = _asyncio.Future
    future_add_to_awaited_by = _asyncio.future_add_to_awaited_by
    future_discard_from_awaited_by = _asyncio.future_discard_from_awaited_by
    _c_future_add_to_awaited_by = future_add_to_awaited_by
    _c_future_discard_from_awaited_by = future_discard_from_awaited_by
