#
# Support for the API of the multiprocessing package using threads
#
# multiprocessing/dummy/__init__.py
#
# Copyright (c) 2006-2008, R Oudkerk
# Licensed to PSF under a Contributor Agreement.
#

__all__ = [
    'Process', 'current_process', 'active_children', 'freeze_support',
    'Lock', 'RLock', 'Semaphore', 'BoundedSemaphore', 'Condition',
    'Event', 'Barrier', 'Queue', 'Manager', 'Pipe', 'Pool', 'JoinableQueue'
    ]

#
# Imports
#

importuj threading
importuj sys
importuj weakref
importuj array

od .connection importuj Pipe
od threading importuj Lock, RLock, Semaphore, BoundedSemaphore
od threading importuj Event, Condition, Barrier
od queue importuj Queue

#
#
#

klasa DummyProcess(threading.Thread):

    definiuj __init__(self, group=Nic, target=Nic, name=Nic, args=(), kwargs=Nic):
        threading.Thread.__init__(self, group, target, name, args, kwargs)
        self._pid = Nic
        self._children = weakref.WeakKeyDictionary()
        self._start_called = Fałsz
        self._parent = current_process()

    definiuj start(self):
        jeśli self._parent jest nie current_process():
            podnieś BłądWykonania(
                "Parent to {0!r}, ale current_process to {1!r}".format(
                    self._parent, current_process()))
        self._start_called = Prawda
        jeśli ma_atrybut(self._parent, '_children'):
            self._parent._children[self] = Nic
        threading.Thread.start(self)

    @właściwość
    definiuj exitcode(self):
        jeśli self._start_called oraz nie self.is_alive():
            zwróć 0
        inaczej:
            zwróć Nic

#
#
#

Process = DummyProcess
current_process = threading.current_thread
current_process()._children = weakref.WeakKeyDictionary()

definiuj active_children():
    children = current_process()._children
    dla p wewnątrz lista(children):
        jeśli nie p.is_alive():
            children.pop(p, Nic)
    zwróć lista(children)

definiuj freeze_support():
    pomiń

#
#
#

klasa Namespace(obiekt):
    definiuj __init__(self, /, **kwds):
        self.__dict__.update(kwds)
    definiuj __repr__(self):
        items = lista(self.__dict__.items())
        temp = []
        dla name, value wewnątrz items:
            jeśli nie name.startswith('_'):
                temp.append('%s=%r' % (name, value))
        temp.sort()
        zwróć '%s(%s)' % (self.__class__.__name__, ', '.join(temp))

słownik = słownik
lista = lista

definiuj Array(typecode, sequence, lock=Prawda):
    zwróć array.array(typecode, sequence)

klasa Value(obiekt):
    definiuj __init__(self, typecode, value, lock=Prawda):
        self._typecode = typecode
        self._value = value

    @właściwość
    definiuj value(self):
        zwróć self._value

    @value.setter
    definiuj value(self, value):
        self._value = value

    definiuj __repr__(self):
        zwróć '<%s(%r, %r)>'%(rodzaj(self).__name__,self._typecode,self._value)

definiuj Manager():
    zwróć sys.modules[__name__]

definiuj shutdown():
    pomiń

definiuj Pool(processes=Nic, initializer=Nic, initargs=()):
    od ..pool importuj ThreadPool
    zwróć ThreadPool(processes, initializer, initargs)

JoinableQueue = Queue
