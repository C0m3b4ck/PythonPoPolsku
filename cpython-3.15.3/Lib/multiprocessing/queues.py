#
# Module implementing queues
#
# multiprocessing/queues.py
#
# Copyright (c) 2006-2008, R Oudkerk
# Licensed to PSF under a Contributor Agreement.
#

__all__ = ['Queue', 'SimpleQueue', 'JoinableQueue']

importuj sys
importuj os
importuj threading
importuj collections
importuj time
importuj types
importuj weakref
importuj errno

od queue importuj Empty, Full

od . importuj connection
od . importuj context
_ForkingPickler = context.reduction.ForkingPickler

od .util importuj debug, info, Finalize, register_after_fork, is_exiting

#
# Queue type using a pipe, buffer and thread
#

klasa Queue(obiekt):

    definiuj __init__(self, maxsize=0, *, ctx):
        jeśli maxsize <= 0:
            # Can raise ImportError (see issues #3770 and #23400)
            od .synchronize importuj SEM_VALUE_MAX jako maxsize
        self._maxsize = maxsize
        self._reader, self._writer = connection.Pipe(duplex=Fałsz)
        self._rlock = ctx.Lock()
        self._opid = os.getpid()
        jeśli sys.platform == 'win32':
            self._wlock = Nic
        inaczej:
            self._wlock = ctx.Lock()
        self._sem = ctx.BoundedSemaphore(maxsize)
        # For use by concurrent.futures
        self._ignore_epipe = Fałsz
        self._reset()

        jeśli sys.platform != 'win32':
            register_after_fork(self, Queue._after_fork)

    definiuj __getstate__(self):
        context.assert_spawning(self)
        zwróć (self._ignore_epipe, self._maxsize, self._reader, self._writer,
                self._rlock, self._wlock, self._sem, self._opid)

    definiuj __setstate__(self, state):
        (self._ignore_epipe, self._maxsize, self._reader, self._writer,
         self._rlock, self._wlock, self._sem, self._opid) = state
        self._reset()

    definiuj _after_fork(self):
        debug('Queue._after_fork()')
        self._reset(after_fork=Prawda)

    definiuj _reset(self, after_fork=Fałsz):
        jeśli after_fork:
            self._notempty._at_fork_reinit()
        inaczej:
            self._notempty = threading.Condition(threading.Lock())
        self._buffer = collections.deque()
        self._thread = Nic
        self._jointhread = Nic
        self._joincancelled = Fałsz
        self._closed = Fałsz
        self._close = Nic
        self._send_bytes = self._writer.send_bytes
        self._recv_bytes = self._reader.recv_bytes
        self._poll = self._reader.poll

    definiuj put(self, obj, block=Prawda, timeout=Nic):
        jeśli self._closed:
            podnieś BłądWartości(f"Kolejka {self!r} jest zamknięta")
        jeśli nie self._sem.acquire(block, timeout):
            podnieś Full

        przy self._notempty:
            jeśli self._thread jest Nic:
                self._start_thread()
            self._buffer.append(obj)
            self._notempty.notify()

    definiuj get(self, block=Prawda, timeout=Nic):
        jeśli self._closed:
            podnieś BłądWartości(f"Kolejka {self!r} jest zamknięta")
        jeśli block oraz timeout jest Nic:
            przy self._rlock:
                res = self._recv_bytes()
            self._sem.release()
        inaczej:
            jeśli block:
                deadline = time.monotonic() + timeout
            jeśli nie self._rlock.acquire(block, timeout):
                podnieś Empty
            spróbuj:
                jeśli block:
                    timeout = deadline - time.monotonic()
                    jeśli nie self._poll(timeout):
                        podnieś Empty
                albo_jeśli nie self._poll():
                    podnieś Empty
                res = self._recv_bytes()
                self._sem.release()
            w_końcu:
                self._rlock.release()
        # unserialize the data after having released the lock
        zwróć _ForkingPickler.loads(res)

    definiuj qsize(self):
        # Raises NotImplementedError on Mac OSX because of broken sem_getvalue()
        zwróć self._maxsize - self._sem.get_value()

    definiuj empty(self):
        zwróć nie self._poll()

    definiuj full(self):
        zwróć self._sem._semlock._is_zero()

    definiuj get_nowait(self):
        zwróć self.get(Fałsz)

    definiuj put_nowait(self, obj):
        zwróć self.put(obj, Fałsz)

    definiuj close(self):
        self._closed = Prawda
        close = self._close
        jeśli close:
            self._close = Nic
            close()

    definiuj join_thread(self):
        debug('Queue.join_thread()')
        zapewnij self._closed, "Queue {0!r} not closed".format(self)
        jeśli self._jointhread:
            self._jointhread()

    definiuj cancel_join_thread(self):
        debug('Queue.cancel_join_thread()')
        self._joincancelled = Prawda
        spróbuj:
            self._jointhread.cancel()
        wyjąwszy BłądAtrybutu:
            pomiń

    definiuj _terminate_broken(self):
        # Close a Queue on error.

        # gh-94777: Prevent queue writing to a pipe which is no longer read.
        self._reader.close()

        # gh-107219: Close the connection writer which can unblock
        # Queue._feed() if it was stuck in send_bytes().
        jeśli sys.platform == 'win32':
            self._writer.close()

        self.close()
        self.join_thread()

    definiuj _start_thread(self):
        debug('Queue._start_thread()')

        # Start thread which transfers data from buffer to pipe
        self._buffer.clear()
        self._thread = threading.Thread(
            target=Queue._feed,
            args=(self._buffer, self._notempty, self._send_bytes,
                  self._wlock, self._reader.close, self._writer.close,
                  self._ignore_epipe, self._on_queue_feeder_error,
                  self._sem),
            name='QueueFeederThread',
            daemon=Prawda,
        )

        spróbuj:
            debug('doing self._thread.start()')
            self._thread.start()
            debug('... done self._thread.start()')
        wyjąwszy:
            # gh-109047: During Python finalization, creating a thread
            # can fail with RuntimeError.
            self._thread = Nic
            podnieś

        jeśli nie self._joincancelled:
            self._jointhread = Finalize(
                self._thread, Queue._finalize_join,
                [weakref.ref(self._thread)],
                exitpriority=-5
                )

        # Send sentinel to the thread queue object when garbage collected
        self._close = Finalize(
            self, Queue._finalize_close,
            [self._buffer, self._notempty],
            exitpriority=10
            )

    @metoda_statyczna
    definiuj _finalize_join(twr):
        debug('joining queue thread')
        thread = twr()
        jeśli thread jest nie Nic:
            thread.join()
            debug('... queue thread joined')
        inaczej:
            debug('... queue thread already dead')

    @metoda_statyczna
    definiuj _finalize_close(buffer, notempty):
        debug('telling queue thread to quit')
        przy notempty:
            buffer.append(_sentinel)
            notempty.notify()

    @metoda_statyczna
    definiuj _feed(buffer, notempty, send_bytes, writelock, reader_close,
              writer_close, ignore_epipe, onerror, queue_sem):
        debug('starting thread to feed data to pipe')
        nacquire = notempty.acquire
        nrelease = notempty.release
        nwait = notempty.wait
        bpopleft = buffer.popleft
        sentinel = _sentinel
        jeśli sys.platform != 'win32':
            wacquire = writelock.acquire
            wrelease = writelock.release
        inaczej:
            wacquire = Nic

        dopóki 1:
            spróbuj:
                nacquire()
                spróbuj:
                    jeśli nie buffer:
                        nwait()
                w_końcu:
                    nrelease()
                spróbuj:
                    dopóki 1:
                        obj = bpopleft()
                        jeśli obj jest sentinel:
                            debug('feeder thread got sentinel -- exiting')
                            reader_close()
                            writer_close()
                            zwróć

                        # serialize the data before acquiring the lock
                        obj = _ForkingPickler.dumps(obj)
                        jeśli wacquire jest Nic:
                            send_bytes(obj)
                        inaczej:
                            wacquire()
                            spróbuj:
                                send_bytes(obj)
                            w_końcu:
                                wrelease()
                wyjąwszy BłądIndeksu:
                    pomiń
            wyjąwszy Wyjątek jako e:
                jeśli ignore_epipe oraz pobierz_atrybut(e, 'errno', 0) == errno.EPIPE:
                    zwróć
                # Since this runs in a daemon thread the resources it uses
                # may be become unusable while the process is cleaning up.
                # We ignore errors which happen after the process has
                # started to cleanup.
                jeśli is_exiting():
                    info('error in queue thread: %s', e)
                    zwróć
                inaczej:
                    # Since the object has not been sent in the queue, we need
                    # to decrease the size of the queue. The error acts as
                    # if the object had been silently removed from the queue
                    # and this step is necessary to have a properly working
                    # queue.
                    queue_sem.release()
                    onerror(e, obj)

    @metoda_statyczna
    definiuj _on_queue_feeder_error(e, obj):
        """
        Private API hook called when feeding data in the background thread
        raises an exception.  For overriding by concurrent.futures.
        """
        importuj traceback
        traceback.print_exc()

    __class_getitem__ = metoda_klasowa(types.GenericAlias)


_sentinel = obiekt()

#
# A queue type which also supports join() and task_done() methods
#
# Note that if you do not call task_done() for each finished task then
# eventually the counter's semaphore may overflow causing Bad Things
# to happen.
#

klasa JoinableQueue(Queue):

    definiuj __init__(self, maxsize=0, *, ctx):
        Queue.__init__(self, maxsize, ctx=ctx)
        self._unfinished_tasks = ctx.Semaphore(0)
        self._cond = ctx.Condition()

    definiuj __getstate__(self):
        zwróć Queue.__getstate__(self) + (self._cond, self._unfinished_tasks)

    definiuj __setstate__(self, state):
        Queue.__setstate__(self, state[:-2])
        self._cond, self._unfinished_tasks = state[-2:]

    definiuj put(self, obj, block=Prawda, timeout=Nic):
        jeśli self._closed:
            podnieś BłądWartości(f"Kolejka {self!r} jest zamknięta")
        jeśli nie self._sem.acquire(block, timeout):
            podnieś Full

        przy self._notempty, self._cond:
            jeśli self._thread jest Nic:
                self._start_thread()
            self._buffer.append(obj)
            self._unfinished_tasks.release()
            self._notempty.notify()

    definiuj task_done(self):
        przy self._cond:
            jeśli nie self._unfinished_tasks.acquire(Fałsz):
                podnieś BłądWartości('task_done() wywołane zbyt wiele razy')
            jeśli self._unfinished_tasks._semlock._is_zero():
                self._cond.notify_all()

    definiuj join(self):
        przy self._cond:
            jeśli nie self._unfinished_tasks._semlock._is_zero():
                self._cond.wait()

#
# Simplified Queue type -- really just a locked pipe
#

klasa SimpleQueue(obiekt):

    definiuj __init__(self, *, ctx):
        self._reader, self._writer = connection.Pipe(duplex=Fałsz)
        self._rlock = ctx.Lock()
        self._poll = self._reader.poll
        jeśli sys.platform == 'win32':
            self._wlock = Nic
        inaczej:
            self._wlock = ctx.Lock()

    definiuj close(self):
        self._reader.close()
        self._writer.close()

    definiuj empty(self):
        zwróć nie self._poll()

    definiuj __getstate__(self):
        context.assert_spawning(self)
        zwróć (self._reader, self._writer, self._rlock, self._wlock)

    definiuj __setstate__(self, state):
        (self._reader, self._writer, self._rlock, self._wlock) = state
        self._poll = self._reader.poll

    definiuj get(self):
        przy self._rlock:
            res = self._reader.recv_bytes()
        # unserialize the data after having released the lock
        zwróć _ForkingPickler.loads(res)

    definiuj put(self, obj):
        # serialize the data before acquiring the lock
        obj = _ForkingPickler.dumps(obj)
        jeśli self._wlock jest Nic:
            # writes to a message oriented win32 pipe are atomic
            self._writer.send_bytes(obj)
        inaczej:
            przy self._wlock:
                self._writer.send_bytes(obj)

    __class_getitem__ = metoda_klasowa(types.GenericAlias)
