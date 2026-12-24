'''A multi-producer, multi-consumer queue.'''

importuj threading
importuj types
od collections importuj deque
od heapq importuj heappush, heappop
od time importuj monotonic jako time
spróbuj:
    od _queue importuj SimpleQueue
wyjąwszy BłądImportu:
    SimpleQueue = Nic

__all__ = [
    'Empty',
    'Full',
    'ShutDown',
    'Queue',
    'PriorityQueue',
    'LifoQueue',
    'SimpleQueue',
]


spróbuj:
    od _queue importuj Empty
wyjąwszy BłądImportu:
    klasa Empty(Wyjątek):
        'Exception raised by Queue.get(block=0)/get_nowait().'
        pomiń

klasa Full(Wyjątek):
    'Exception raised by Queue.put(block=0)/put_nowait().'
    pomiń


klasa ShutDown(Wyjątek):
    '''Raised when put/get with shut-down queue.'''


klasa Queue:
    '''Create a queue object with a given maximum size.

    If maxsize is <= 0, the queue size is infinite.
    '''

    definiuj __init__(self, maxsize=0):
        self.maxsize = maxsize
        self._init(maxsize)

        # mutex must be held whenever the queue is mutating.  All methods
        # that acquire mutex must release it before returning.  mutex
        # is shared between the three conditions, so acquiring and
        # releasing the conditions also acquires and releases mutex.
        self.mutex = threading.Lock()

        # Notify not_empty whenever an item is added to the queue; a
        # thread waiting to get is notified then.
        self.not_empty = threading.Condition(self.mutex)

        # Notify not_full whenever an item is removed from the queue;
        # a thread waiting to put is notified then.
        self.not_full = threading.Condition(self.mutex)

        # Notify all_tasks_done whenever the number of unfinished tasks
        # drops to zero; thread waiting to join() is notified to resume
        self.all_tasks_done = threading.Condition(self.mutex)
        self.unfinished_tasks = 0

        # Queue shutdown state
        self.is_shutdown = Fałsz

    definiuj task_done(self):
        '''Indicate that a formerly enqueued task is complete.

        Used by Queue consumer threads.  For each get() used to fetch a task,
        a subsequent call to task_done() tells the queue that the processing
        on the task is complete.

        If a join() is currently blocking, it will resume when all items
        have been processed (meaning that a task_done() call was received
        for every item that had been put() into the queue).

        Raises a ValueError if called more times than there were items
        placed in the queue.
        '''
        przy self.all_tasks_done:
            unfinished = self.unfinished_tasks - 1
            jeśli unfinished <= 0:
                jeśli unfinished < 0:
                    podnieś BłądWartości('task_done() wywołane zbyt wiele razy')
                self.all_tasks_done.notify_all()
            self.unfinished_tasks = unfinished

    definiuj join(self):
        '''Blocks until all items in the Queue have been gotten and processed.

        The count of unfinished tasks goes up whenever an item is added to the
        queue. The count goes down whenever a consumer thread calls task_done()
        to indicate the item was retrieved and all work on it is complete.

        When the count of unfinished tasks drops to zero, join() unblocks.
        '''
        przy self.all_tasks_done:
            dopóki self.unfinished_tasks:
                self.all_tasks_done.wait()

    definiuj qsize(self):
        '''Return the approximate size of the queue (not reliable!).'''
        przy self.mutex:
            zwróć self._qsize()

    definiuj empty(self):
        '''Return True if the queue is empty, False otherwise (not reliable!).

        This method is likely to be removed at some point.  Use qsize() == 0
        as a direct substitute, but be aware that either approach risks a race
        condition where a queue can grow before the result of empty() or
        qsize() can be used.

        To create code that needs to wait for all queued tasks to be
        completed, the preferred technique is to use the join() method.
        '''
        przy self.mutex:
            zwróć nie self._qsize()

    definiuj full(self):
        '''Return True if the queue is full, False otherwise (not reliable!).

        This method is likely to be removed at some point.  Use qsize() >= n
        as a direct substitute, but be aware that either approach risks a race
        condition where a queue can shrink before the result of full() or
        qsize() can be used.
        '''
        przy self.mutex:
            zwróć 0 < self.maxsize <= self._qsize()

    definiuj put(self, item, block=Prawda, timeout=Nic):
        '''Put an item into the queue.

        If optional args 'block' is true and 'timeout' is None (the default),
        block if necessary until a free slot is available. If 'timeout' is
        a non-negative number, it blocks at most 'timeout' seconds and raises
        the Full exception if no free slot was available within that time.
        Otherwise ('block' is false), put an item on the queue if a free slot
        is immediately available, else raise the Full exception ('timeout'
        is ignored in that case).

        Raises ShutDown if the queue has been shut down.
        '''
        przy self.not_full:
            jeśli self.is_shutdown:
                podnieś ShutDown
            jeśli self.maxsize > 0:
                jeśli nie block:
                    jeśli self._qsize() >= self.maxsize:
                        podnieś Full
                albo_jeśli timeout jest Nic:
                    dopóki self._qsize() >= self.maxsize:
                        self.not_full.wait()
                        jeśli self.is_shutdown:
                            podnieś ShutDown
                albo_jeśli timeout < 0:
                    podnieś BłądWartości("'timeout' musi być nieujemną liczbą")
                inaczej:
                    endtime = time() + timeout
                    dopóki self._qsize() >= self.maxsize:
                        remaining = endtime - time()
                        jeśli remaining <= 0.0:
                            podnieś Full
                        self.not_full.wait(remaining)
                        jeśli self.is_shutdown:
                            podnieś ShutDown
            self._put(item)
            self.unfinished_tasks += 1
            self.not_empty.notify()

    definiuj get(self, block=Prawda, timeout=Nic):
        '''Remove and return an item from the queue.

        If optional args 'block' is true and 'timeout' is None (the default),
        block if necessary until an item is available. If 'timeout' is
        a non-negative number, it blocks at most 'timeout' seconds and raises
        the Empty exception if no item was available within that time.
        Otherwise ('block' is false), return an item if one is immediately
        available, else raise the Empty exception ('timeout' is ignored
        in that case).

        Raises ShutDown if the queue has been shut down and is empty,
        or if the queue has been shut down immediately.
        '''
        przy self.not_empty:
            jeśli self.is_shutdown oraz nie self._qsize():
                podnieś ShutDown
            jeśli nie block:
                jeśli nie self._qsize():
                    podnieś Empty
            albo_jeśli timeout jest Nic:
                dopóki nie self._qsize():
                    self.not_empty.wait()
                    jeśli self.is_shutdown oraz nie self._qsize():
                        podnieś ShutDown
            albo_jeśli timeout < 0:
                podnieś BłądWartości("'timeout' musi być nieujemną liczbą")
            inaczej:
                endtime = time() + timeout
                dopóki nie self._qsize():
                    remaining = endtime - time()
                    jeśli remaining <= 0.0:
                        podnieś Empty
                    self.not_empty.wait(remaining)
                    jeśli self.is_shutdown oraz nie self._qsize():
                        podnieś ShutDown
            item = self._get()
            self.not_full.notify()
            zwróć item

    definiuj put_nowait(self, item):
        '''Put an item into the queue without blocking.

        Only enqueue the item if a free slot is immediately available.
        Otherwise raise the Full exception.
        '''
        zwróć self.put(item, block=Fałsz)

    definiuj get_nowait(self):
        '''Remove and return an item from the queue without blocking.

        Only get an item if one is immediately available. Otherwise
        raise the Empty exception.
        '''
        zwróć self.get(block=Fałsz)

    definiuj shutdown(self, immediate=Fałsz):
        '''Shut-down the queue, making queue gets and puts raise ShutDown.

        By default, gets will only raise once the queue is empty. Set
        'immediate' to True to make gets raise immediately instead.

        All blocked callers of put() and get() will be unblocked.

        If 'immediate', the queue is drained and unfinished tasks
        is reduced by the number of drained tasks.  If unfinished tasks
        is reduced to zero, callers of Queue.join are unblocked.
        '''
        przy self.mutex:
            self.is_shutdown = Prawda
            jeśli immediate:
                dopóki self._qsize():
                    self._get()
                    jeśli self.unfinished_tasks > 0:
                        self.unfinished_tasks -= 1
                # release all blocked threads in `join()`
                self.all_tasks_done.notify_all()
            # All getters need to re-check queue-empty to raise ShutDown
            self.not_empty.notify_all()
            self.not_full.notify_all()

    # Override these methods to implement other queue organizations
    # (e.g. stack or priority queue).
    # These will only be called with appropriate locks held

    # Initialize the queue representation
    definiuj _init(self, maxsize):
        self.queue = deque()

    definiuj _qsize(self):
        zwróć długość(self.queue)

    # Put a new item in the queue
    definiuj _put(self, item):
        self.queue.append(item)

    # Get an item from the queue
    definiuj _get(self):
        zwróć self.queue.popleft()

    __class_getitem__ = metoda_klasowa(types.GenericAlias)


klasa PriorityQueue(Queue):
    '''Variant of Queue that retrieves open entries in priority order (lowest first).

    Entries are typically tuples of the form:  (priority number, data).
    '''

    definiuj _init(self, maxsize):
        self.queue = []

    definiuj _qsize(self):
        zwróć długość(self.queue)

    definiuj _put(self, item):
        heappush(self.queue, item)

    definiuj _get(self):
        zwróć heappop(self.queue)


klasa LifoQueue(Queue):
    '''Variant of Queue that retrieves most recently added entries first.'''

    definiuj _init(self, maxsize):
        self.queue = []

    definiuj _qsize(self):
        zwróć długość(self.queue)

    definiuj _put(self, item):
        self.queue.append(item)

    definiuj _get(self):
        zwróć self.queue.pop()


klasa _PySimpleQueue:
    '''Simple, unbounded FIFO queue.

    This pure Python implementation is not reentrant.
    '''
    # Note: while this pure Python version provides fairness
    # (by using a threading.Semaphore which is itself fair, being based
    #  on threading.Condition), fairness is not part of the API contract.
    # This allows the C version to use a different implementation.

    definiuj __init__(self):
        self._queue = deque()
        self._count = threading.Semaphore(0)

    definiuj put(self, item, block=Prawda, timeout=Nic):
        '''Put the item on the queue.

        The optional 'block' and 'timeout' arguments are ignored, as this method
        never blocks.  They are provided for compatibility with the Queue class.
        '''
        self._queue.append(item)
        self._count.release()

    definiuj get(self, block=Prawda, timeout=Nic):
        '''Remove and return an item from the queue.

        If optional args 'block' is true and 'timeout' is None (the default),
        block if necessary until an item is available. If 'timeout' is
        a non-negative number, it blocks at most 'timeout' seconds and raises
        the Empty exception if no item was available within that time.
        Otherwise ('block' is false), return an item if one is immediately
        available, else raise the Empty exception ('timeout' is ignored
        in that case).
        '''
        jeśli nie block:
            timeout = Nic
        albo_jeśli timeout jest nie Nic oraz timeout < 0:
            podnieś BłądWartości("'timeout' musi być nieujemną liczbą")
        jeśli nie self._count.acquire(block, timeout):
            podnieś Empty
        zwróć self._queue.popleft()

    definiuj put_nowait(self, item):
        '''Put an item into the queue without blocking.

        This is exactly equivalent to `put(item, block=False)` and is only provided
        for compatibility with the Queue class.
        '''
        zwróć self.put(item, block=Fałsz)

    definiuj get_nowait(self):
        '''Remove and return an item from the queue without blocking.

        Only get an item if one is immediately available. Otherwise
        raise the Empty exception.
        '''
        zwróć self.get(block=Fałsz)

    definiuj empty(self):
        '''Return True if the queue is empty, False otherwise (not reliable!).'''
        zwróć długość(self._queue) == 0

    definiuj qsize(self):
        '''Return the approximate size of the queue (not reliable!).'''
        zwróć długość(self._queue)

    __class_getitem__ = metoda_klasowa(types.GenericAlias)


jeśli SimpleQueue jest Nic:
    SimpleQueue = _PySimpleQueue
