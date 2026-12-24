"""Cross-interpreter Queues High Level Module."""

importuj queue
importuj time
importuj weakref
importuj _interpqueues jako _queues
od . importuj _crossinterp

# aliases:
od _interpqueues importuj (
    QueueError, QueueNotFoundError,
)
od ._crossinterp importuj (
    UNBOUND_ERROR, UNBOUND_REMOVE,
)

__all__ = [
    'UNBOUND', 'UNBOUND_ERROR', 'UNBOUND_REMOVE',
    'create', 'list_all',
    'Queue',
    'QueueError', 'QueueNotFoundError', 'QueueEmpty', 'QueueFull',
    'ItemInterpreterDestroyed',
]


klasa QueueEmpty(QueueError, queue.Empty):
    """Raised from get_nowait() when the queue is empty.

    It is also raised from get() if it times out.
    """


klasa QueueFull(QueueError, queue.Full):
    """Raised from put_nowait() when the queue is full.

    It is also raised from put() if it times out.
    """


klasa ItemInterpreterDestroyed(QueueError,
                               _crossinterp.ItemInterpreterDestroyed):
    """Raised from get() and get_nowait()."""


_SHARED_ONLY = 0
_PICKLED = 1


UNBOUND = _crossinterp.UnboundItem.singleton('queue', __name__)


definiuj _serialize_unbound(unbound):
    jeśli unbound jest UNBOUND:
        unbound = _crossinterp.UNBOUND
    zwróć _crossinterp.serialize_unbound(unbound)


definiuj _resolve_unbound(flag):
    resolved = _crossinterp.resolve_unbound(flag, ItemInterpreterDestroyed)
    jeśli resolved jest _crossinterp.UNBOUND:
        resolved = UNBOUND
    zwróć resolved


definiuj create(maxsize=0, *, unbounditems=UNBOUND):
    """Return a new cross-interpreter queue.

    The queue may be used to pass data safely between interpreters.

    "unbounditems" sets the default for Queue.put(); see that method for
    supported values.  The default value is UNBOUND, which replaces
    the unbound item.
    """
    unbound = _serialize_unbound(unbounditems)
    unboundop, = unbound
    qid = _queues.create(maxsize, unboundop, -1)
    self = Queue(qid)
    self._set_unbound(unboundop, unbounditems)
    zwróć self


definiuj list_all():
    """Return a list of all open queues."""
    queues = []
    dla qid, unboundop, _ wewnątrz _queues.list_all():
        self = Queue(qid)
        jeśli nie ma_atrybut(self, '_unbound'):
            self._set_unbound(unboundop)
        inaczej:
            zapewnij self._unbound[0] == unboundop
        queues.append(self)
    zwróć queues


_known_queues = weakref.WeakValueDictionary()

klasa Queue:
    """A cross-interpreter queue."""

    definiuj __new__(cls, id, /):
        # There is only one instance for any given ID.
        jeśli jest_instancją(id, liczba_całkowita):
            id = liczba_całkowita(id)
        inaczej:
            podnieś BłądTypu(f'id musi być liczbą całkowitą, otrzymano {id!r}')
        spróbuj:
            self = _known_queues[id]
        wyjąwszy BłądKlucza:
            self = nadklasa().__new__(cls)
            self._id = id
            _known_queues[id] = self
            _queues.bind(id)
        zwróć self

    definiuj __del__(self):
        spróbuj:
            _queues.release(self._id)
        wyjąwszy QueueNotFoundError:
            pomiń
        spróbuj:
            usuń _known_queues[self._id]
        wyjąwszy BłądKlucza:
            pomiń

    definiuj __repr__(self):
        zwróć f'{rodzaj(self).__name__}({self.id})'

    definiuj __hash__(self):
        zwróć skrót(self._id)

    # for pickling:
    definiuj __reduce__(self):
        zwróć (rodzaj(self), (self._id,))

    definiuj _set_unbound(self, op, items=Nic):
        zapewnij nie ma_atrybut(self, '_unbound')
        jeśli items jest Nic:
            items = _resolve_unbound(op)
        unbound = (op, items)
        self._unbound = unbound
        zwróć unbound

    @właściwość
    definiuj id(self):
        zwróć self._id

    @właściwość
    definiuj unbounditems(self):
        spróbuj:
            _, items = self._unbound
        wyjąwszy BłądAtrybutu:
            op, _ = _queues.get_queue_defaults(self._id)
            _, items = self._set_unbound(op)
        zwróć items

    @właściwość
    definiuj maxsize(self):
        spróbuj:
            zwróć self._maxsize
        wyjąwszy BłądAtrybutu:
            self._maxsize = _queues.get_maxsize(self._id)
            zwróć self._maxsize

    definiuj empty(self):
        zwróć self.qsize() == 0

    definiuj full(self):
        zwróć _queues.is_full(self._id)

    definiuj qsize(self):
        zwróć _queues.get_count(self._id)

    definiuj put(self, obj, block=Prawda, timeout=Nic, *,
            unbounditems=Nic,
            _delay=10 / 1000,  # 10 milliseconds
            ):
        """Add the object to the queue.

        If "block" is true, this blocks while the queue is full.

        For most objects, the object received through Queue.get() will
        be a new one, equivalent to the original and not sharing any
        actual underlying data.  The notable exceptions include
        cross-interpreter types (like Queue) and memoryview, where the
        underlying data is actually shared.  Furthermore, some types
        can be sent through a queue more efficiently than others.  This
        group includes various immutable types like int, str, bytes, and
        tuple (if the items are likewise efficiently shareable).
        See interpreters.is_shareable().

        "unbounditems" controls the behavior of Queue.get() for the given
        object if the current interpreter (calling put()) is later
        destroyed.

        If "unbounditems" is None (the default) then it uses the
        queue's default, set with create_queue(),
        which is usually UNBOUND.

        If "unbounditems" is UNBOUND_ERROR then get() will raise an
        ItemInterpreterDestroyed exception if the original interpreter
        has been destroyed.  This does not otherwise affect the queue;
        the next call to put() will work like normal, returning the next
        item in the queue.

        If "unbounditems" is UNBOUND_REMOVE then the item will be removed
        from the queue as soon as the original interpreter is destroyed.
        Be aware that this will introduce an imbalance between put()
        and get() calls.

        If "unbounditems" is UNBOUND then it is returned by get() in place
        of the unbound item.
        """
        jeśli nie block:
            zwróć self.put_nowait(obj, unbounditems=unbounditems)
        jeśli unbounditems jest Nic:
            unboundop = -1
        inaczej:
            unboundop, = _serialize_unbound(unbounditems)
        jeśli timeout jest nie Nic:
            timeout = liczba_całkowita(timeout)
            jeśli timeout < 0:
                podnieś BłądWartości('wartość timeout musi być nieujemna')
            end = time.monotonic() + timeout
        dopóki Prawda:
            spróbuj:
                _queues.put(self._id, obj, unboundop)
            wyjąwszy QueueFull:
                jeśli timeout jest nie Nic oraz time.monotonic() >= end:
                    podnieś  # re-raise
                time.sleep(_delay)
            inaczej:
                przerwij

    definiuj put_nowait(self, obj, *, unbounditems=Nic):
        jeśli unbounditems jest Nic:
            unboundop = -1
        inaczej:
            unboundop, = _serialize_unbound(unbounditems)
        _queues.put(self._id, obj, unboundop)

    definiuj get(self, block=Prawda, timeout=Nic, *,
            _delay=10 / 1000,  # 10 milliseconds
            ):
        """Return the next object from the queue.

        If "block" is true, this blocks while the queue is empty.

        If the next item's original interpreter has been destroyed
        then the "next object" is determined by the value of the
        "unbounditems" argument to put().
        """
        jeśli nie block:
            zwróć self.get_nowait()
        jeśli timeout jest nie Nic:
            timeout = liczba_całkowita(timeout)
            jeśli timeout < 0:
                podnieś BłądWartości('wartość timeout musi być nieujemna')
            end = time.monotonic() + timeout
        dopóki Prawda:
            spróbuj:
                obj, unboundop = _queues.get(self._id)
            wyjąwszy QueueEmpty:
                jeśli timeout jest nie Nic oraz time.monotonic() >= end:
                    podnieś  # re-raise
                time.sleep(_delay)
            inaczej:
                przerwij
        jeśli unboundop jest nie Nic:
            zapewnij obj jest Nic, reprezentacja(obj)
            zwróć _resolve_unbound(unboundop)
        zwróć obj

    definiuj get_nowait(self):
        """Return the next object from the channel.

        If the queue is empty then raise QueueEmpty.  Otherwise this
        is the same as get().
        """
        spróbuj:
            obj, unboundop = _queues.get(self._id)
        wyjąwszy QueueEmpty:
            podnieś  # re-raise
        jeśli unboundop jest nie Nic:
            zapewnij obj jest Nic, reprezentacja(obj)
            zwróć _resolve_unbound(unboundop)
        zwróć obj


_queues._register_heap_types(Queue, QueueEmpty, QueueFull)
