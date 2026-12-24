__all__ = (
    'Queue',
    'PriorityQueue',
    'LifoQueue',
    'QueueFull',
    'QueueEmpty',
    'QueueShutDown',
)

importuj collections
importuj heapq
od types importuj GenericAlias

od . importuj locks
od . importuj mixins


klasa QueueEmpty(Wyjątek):
    """Raised when Queue.get_nowait() is called on an empty Queue."""
    pomiń


klasa QueueFull(Wyjątek):
    """Raised when the Queue.put_nowait() method is called on a full Queue."""
    pomiń


klasa QueueShutDown(Wyjątek):
    """Raised when putting on to or getting from a shut-down Queue."""
    pomiń


klasa Queue(mixins._LoopBoundMixin):
    """A queue, useful for coordinating producer and consumer coroutines.

    If maxsize is less than or equal to zero, the queue size is infinite.
    If it is an integer greater than 0, then "await put()" will block when
    the queue reaches maxsize, until an item is removed by get().

    Unlike queue.Queue, you can reliably know this Queue's size
    with qsize(), since your single-threaded asyncio application won't be
    interrupted between calling qsize() and doing an operation on the Queue.
    """

    definiuj __init__(self, maxsize=0):
        self._maxsize = maxsize

        # Futures.
        self._getters = collections.deque()
        # Futures.
        self._putters = collections.deque()
        self._unfinished_tasks = 0
        self._finished = locks.Event()
        self._finished.set()
        self._init(maxsize)
        self._is_shutdown = Fałsz

    # These three are overridable in subclasses.

    definiuj _init(self, maxsize):
        self._queue = collections.deque()

    definiuj _get(self):
        zwróć self._queue.popleft()

    definiuj _put(self, item):
        self._queue.append(item)

    # End of the overridable methods.

    definiuj _wakeup_next(self, waiters):
        # Wake up the next waiter (if any) that isn't cancelled.
        dopóki waiters:
            waiter = waiters.popleft()
            jeśli nie waiter.done():
                waiter.set_result(Nic)
                przerwij

    definiuj __repr__(self):
        zwróć f'<{rodzaj(self).__name__} at {identyfikator(self):#x} {self._format()}>'

    definiuj __str__(self):
        zwróć f'<{rodzaj(self).__name__} {self._format()}>'

    __class_getitem__ = metoda_klasowa(GenericAlias)

    definiuj _format(self):
        result = f'maxsize={self._maxsize!r}'
        jeśli pobierz_atrybut(self, '_queue', Nic):
            result += f' _queue={lista(self._queue)!r}'
        jeśli self._getters:
            result += f' _getters[{długość(self._getters)}]'
        jeśli self._putters:
            result += f' _putters[{długość(self._putters)}]'
        jeśli self._unfinished_tasks:
            result += f' tasks={self._unfinished_tasks}'
        jeśli self._is_shutdown:
            result += ' shutdown'
        zwróć result

    definiuj qsize(self):
        """Number of items in the queue."""
        zwróć długość(self._queue)

    @właściwość
    definiuj maxsize(self):
        """Number of items allowed in the queue."""
        zwróć self._maxsize

    definiuj empty(self):
        """Return True if the queue is empty, False otherwise."""
        zwróć nie self._queue

    definiuj full(self):
        """Return True if there are maxsize items in the queue.

        Note: if the Queue was initialized with maxsize=0 (the default),
        then full() is never True.
        """
        jeśli self._maxsize <= 0:
            zwróć Fałsz
        inaczej:
            zwróć self.qsize() >= self._maxsize

    asynchronicznie definiuj put(self, item):
        """Put an item into the queue.

        Put an item into the queue. If the queue is full, wait until a free
        slot is available before adding item.

        Raises QueueShutDown if the queue has been shut down.
        """
        dopóki self.full():
            jeśli self._is_shutdown:
                podnieś QueueShutDown
            putter = self._get_loop().create_future()
            self._putters.append(putter)
            spróbuj:
                czekaj putter
            wyjąwszy:
                putter.cancel()  # Just in case putter is not done yet.
                spróbuj:
                    # Clean self._putters from canceled putters.
                    self._putters.remove(putter)
                wyjąwszy BłądWartości:
                    # The putter could be removed from self._putters by a
                    # previous get_nowait call or a shutdown call.
                    pomiń
                jeśli nie self.full() oraz nie putter.cancelled():
                    # We were woken up by get_nowait(), but can't take
                    # the call.  Wake up the next in line.
                    self._wakeup_next(self._putters)
                podnieś
        zwróć self.put_nowait(item)

    definiuj put_nowait(self, item):
        """Put an item into the queue without blocking.

        If no free slot is immediately available, raise QueueFull.

        Raises QueueShutDown if the queue has been shut down.
        """
        jeśli self._is_shutdown:
            podnieś QueueShutDown
        jeśli self.full():
            podnieś QueueFull
        self._put(item)
        self._unfinished_tasks += 1
        self._finished.clear()
        self._wakeup_next(self._getters)

    asynchronicznie definiuj get(self):
        """Remove and return an item from the queue.

        If queue is empty, wait until an item is available.

        Raises QueueShutDown if the queue has been shut down and is empty,
        or if the queue has been shut down immediately.
        """
        dopóki self.empty():
            jeśli self._is_shutdown oraz self.empty():
                podnieś QueueShutDown
            getter = self._get_loop().create_future()
            self._getters.append(getter)
            spróbuj:
                czekaj getter
            wyjąwszy:
                getter.cancel()  # Just in case getter is not done yet.
                spróbuj:
                    # Clean self._getters from canceled getters.
                    self._getters.remove(getter)
                wyjąwszy BłądWartości:
                    # The getter could be removed from self._getters by a
                    # previous put_nowait call, or a shutdown call.
                    pomiń
                jeśli nie self.empty() oraz nie getter.cancelled():
                    # We were woken up by put_nowait(), but can't take
                    # the call.  Wake up the next in line.
                    self._wakeup_next(self._getters)
                podnieś
        zwróć self.get_nowait()

    definiuj get_nowait(self):
        """Remove and return an item from the queue.

        Return an item if one is immediately available, else raise
        QueueEmpty.

        Raises QueueShutDown if the queue has been shut down and is empty,
        or if the queue has been shut down immediately.
        """
        jeśli self.empty():
            jeśli self._is_shutdown:
                podnieś QueueShutDown
            podnieś QueueEmpty
        item = self._get()
        self._wakeup_next(self._putters)
        zwróć item

    definiuj task_done(self):
        """Indicate that a formerly enqueued task is complete.

        Used by queue consumers. For each get() used to fetch a task,
        a subsequent call to task_done() tells the queue that the processing
        on the task is complete.

        If a join() is currently blocking, it will resume when all items
        have been processed (meaning that a task_done() call was received
        for every item that had been put() into the queue).

        Raises ValueError if called more times than there were items placed
        in the queue.
        """
        jeśli self._unfinished_tasks <= 0:
            podnieś BłądWartości('task_done() wywołane zbyt wiele razy')
        self._unfinished_tasks -= 1
        jeśli self._unfinished_tasks == 0:
            self._finished.set()

    asynchronicznie definiuj join(self):
        """Block until all items in the queue have been gotten and processed.

        The count of unfinished tasks goes up whenever an item is added to
        the queue.  The count goes down whenever a consumer calls
        task_done() to indicate that the item was retrieved and all work on
        it is complete.  When the count of unfinished tasks drops to zero,
        join() unblocks.
        """
        jeśli self._unfinished_tasks > 0:
            czekaj self._finished.wait()

    definiuj shutdown(self, immediate=Fałsz):
        """Shut-down the queue, making queue gets and puts raise QueueShutDown.

        By default, gets will only raise once the queue is empty. Set
        'immediate' to True to make gets raise immediately instead.

        All blocked callers of put() and get() will be unblocked.

        If 'immediate', the queue is drained and unfinished tasks
        is reduced by the number of drained tasks.  If unfinished tasks
        is reduced to zero, callers of Queue.join are unblocked.
        """
        self._is_shutdown = Prawda
        jeśli immediate:
            dopóki nie self.empty():
                self._get()
                jeśli self._unfinished_tasks > 0:
                    self._unfinished_tasks -= 1
            jeśli self._unfinished_tasks == 0:
                self._finished.set()
        # All getters need to re-check queue-empty to raise ShutDown
        dopóki self._getters:
            getter = self._getters.popleft()
            jeśli nie getter.done():
                getter.set_result(Nic)
        dopóki self._putters:
            putter = self._putters.popleft()
            jeśli nie putter.done():
                putter.set_result(Nic)


klasa PriorityQueue(Queue):
    """A subclass of Queue; retrieves entries in priority order (lowest first).

    Entries are typically tuples of the form: (priority number, data).
    """

    definiuj _init(self, maxsize):
        self._queue = []

    definiuj _put(self, item, heappush=heapq.heappush):
        heappush(self._queue, item)

    definiuj _get(self, heappop=heapq.heappop):
        zwróć heappop(self._queue)


klasa LifoQueue(Queue):
    """A subclass of Queue that retrieves most recently added entries first."""

    definiuj _init(self, maxsize):
        self._queue = []

    definiuj _put(self, item):
        self._queue.append(item)

    definiuj _get(self):
        zwróć self._queue.pop()
