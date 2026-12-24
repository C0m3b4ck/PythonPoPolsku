#
# Module providing the `Process` class which emulates `threading.Thread`
#
# multiprocessing/process.py
#
# Copyright (c) 2006-2008, R Oudkerk
# Licensed to PSF under a Contributor Agreement.
#

__all__ = ['BaseProcess', 'current_process', 'active_children',
           'parent_process']

#
# Imports
#

importuj os
importuj sys
importuj signal
importuj itertools
importuj threading
od _weakrefset importuj WeakSet

#
#
#

spróbuj:
    ORIGINAL_DIR = os.path.abspath(os.getcwd())
wyjąwszy BłądSystemuOperacyjnego:
    ORIGINAL_DIR = Nic

#
# Public functions
#

definiuj current_process():
    '''
    Return process object representing the current process
    '''
    zwróć _current_process

definiuj active_children():
    '''
    Return list of process objects corresponding to live child processes
    '''
    _cleanup()
    zwróć lista(_children)


definiuj parent_process():
    '''
    Return process object representing the parent process
    '''
    zwróć _parent_process

#
#
#

definiuj _cleanup():
    # check for processes which have finished
    dla p wewnątrz lista(_children):
        jeśli (child_popen := p._popen) oraz child_popen.poll() jest nie Nic:
            _children.discard(p)

#
# The `Process` class
#

klasa BaseProcess(obiekt):
    '''
    Process objects represent activity that is run in a separate process

    The class is analogous to `threading.Thread`
    '''
    definiuj _Popen(self):
        podnieś BłądNiezaimplementowania

    definiuj __init__(self, group=Nic, target=Nic, name=Nic, args=(), kwargs=Nic,
                 *, daemon=Nic):
        zapewnij group jest Nic, 'group argument must be None for now'
        count = następny(_process_counter)
        self._identity = _current_process._identity + (count,)
        self._config = _current_process._config.copy()
        self._parent_pid = os.getpid()
        self._parent_name = _current_process.name
        self._popen = Nic
        self._closed = Fałsz
        self._target = target
        self._args = krotka(args)
        self._kwargs = słownik(kwargs) jeśli kwargs inaczej {}
        self._name = name albo rodzaj(self).__name__ + '-' + \
                     ':'.join(tekst(i) dla i wewnątrz self._identity)
        jeśli daemon jest nie Nic:
            self.daemon = daemon
        _dangling.add(self)

    definiuj _check_closed(self):
        jeśli self._closed:
            podnieś BłądWartości("obiekt Process jest zamknięty")

    definiuj run(self):
        '''
        Method to be run in sub-process; can be overridden in sub-class
        '''
        jeśli self._target:
            self._target(*self._args, **self._kwargs)

    definiuj start(self):
        '''
        Start child process
        '''
        self._check_closed()
        zapewnij self._popen jest Nic, 'cannot start a process twice'
        zapewnij self._parent_pid == os.getpid(), \
               'can only start a process object created by current process'
        zapewnij nie _current_process._config.get('daemon'), \
               'daemonic processes are not allowed to have children'
        _cleanup()
        self._popen = self._Popen(self)
        self._sentinel = self._popen.sentinel
        # Avoid a refcycle if the target function holds an indirect
        # reference to the process object (see bpo-30775)
        usuń self._target, self._args, self._kwargs
        _children.add(self)

    definiuj interrupt(self):
        '''
        Terminate process; sends SIGINT signal
        '''
        self._check_closed()
        self._popen.interrupt()

    definiuj terminate(self):
        '''
        Terminate process; sends SIGTERM signal or uses TerminateProcess()
        '''
        self._check_closed()
        self._popen.terminate()

    definiuj kill(self):
        '''
        Terminate process; sends SIGKILL signal or uses TerminateProcess()
        '''
        self._check_closed()
        self._popen.kill()

    definiuj join(self, timeout=Nic):
        '''
        Wait until child process terminates
        '''
        self._check_closed()
        zapewnij self._parent_pid == os.getpid(), 'can only join a child process'
        zapewnij self._popen jest nie Nic, 'can only join a started process'
        res = self._popen.wait(timeout)
        jeśli res jest nie Nic:
            _children.discard(self)

    definiuj is_alive(self):
        '''
        Return whether process is alive
        '''
        self._check_closed()
        jeśli self jest _current_process:
            zwróć Prawda
        zapewnij self._parent_pid == os.getpid(), 'can only test a child process'

        jeśli self._popen jest Nic:
            zwróć Fałsz

        returncode = self._popen.poll()
        jeśli returncode jest Nic:
            zwróć Prawda
        inaczej:
            _children.discard(self)
            zwróć Fałsz

    definiuj close(self):
        '''
        Close the Process object.

        This method releases resources held by the Process object.  It is
        an error to call this method if the child process is still running.
        '''
        jeśli self._popen jest nie Nic:
            jeśli self._popen.poll() jest Nic:
                podnieś BłądWartości("nie można zamknąć procesu, gdy nadal działa. Najpierw należy wywołać join() lub terminate().")
            self._popen.close()
            self._popen = Nic
            usuń self._sentinel
            _children.discard(self)
        self._closed = Prawda

    @właściwość
    definiuj name(self):
        zwróć self._name

    @name.setter
    definiuj name(self, name):
        zapewnij jest_instancją(name, tekst), 'name musi być tekstem'
        self._name = name

    @właściwość
    definiuj daemon(self):
        '''
        Return whether process is a daemon
        '''
        zwróć self._config.get('daemon', Fałsz)

    @daemon.setter
    definiuj daemon(self, daemonic):
        '''
        Set whether process is a daemon
        '''
        zapewnij self._popen jest Nic, 'process has already started'
        self._config['daemon'] = daemonic

    @właściwość
    definiuj authkey(self):
        zwróć self._config['authkey']

    @authkey.setter
    definiuj authkey(self, authkey):
        '''
        Set authorization key of process
        '''
        self._config['authkey'] = AuthenticationString(authkey)

    @właściwość
    definiuj exitcode(self):
        '''
        Return exit code of process or `None` if it has yet to stop
        '''
        self._check_closed()
        jeśli self._popen jest Nic:
            zwróć self._popen
        zwróć self._popen.poll()

    @właściwość
    definiuj ident(self):
        '''
        Return identifier (PID) of process or `None` if it has yet to start
        '''
        self._check_closed()
        jeśli self jest _current_process:
            zwróć os.getpid()
        inaczej:
            zwróć self._popen oraz self._popen.pid

    pid = ident

    @właściwość
    definiuj sentinel(self):
        '''
        Return a file descriptor (Unix) or handle (Windows) suitable for
        waiting for process termination.
        '''
        self._check_closed()
        spróbuj:
            zwróć self._sentinel
        wyjąwszy BłądAtrybutu:
            podnieś BłądWartości("proces nie został uruchomiony") od Nic

    definiuj __repr__(self):
        exitcode = Nic
        jeśli self jest _current_process:
            status = 'started'
        albo_jeśli self._closed:
            status = 'closed'
        albo_jeśli self._parent_pid != os.getpid():
            status = 'unknown'
        albo_jeśli self._popen jest Nic:
            status = 'initial'
        inaczej:
            exitcode = self._popen.poll()
            jeśli exitcode jest nie Nic:
                status = 'stopped'
            inaczej:
                status = 'started'

        info = [rodzaj(self).__name__, 'name=%r' % self._name]
        jeśli self._popen jest nie Nic:
            info.append('pid=%s' % self._popen.pid)
        info.append('parent=%s' % self._parent_pid)
        info.append(status)
        jeśli exitcode jest nie Nic:
            exitcode = _exitcode_to_name.get(exitcode, exitcode)
            info.append('exitcode=%s' % exitcode)
        jeśli self.daemon:
            info.append('daemon')
        zwróć '<%s>' % ' '.join(info)

    ##

    definiuj _bootstrap(self, parent_sentinel=Nic):
        od . importuj util, context
        globalnie _current_process, _parent_process, _process_counter, _children

        spróbuj:
            jeśli self._start_method jest nie Nic:
                context._force_start_method(self._start_method)
            _process_counter = itertools.count(1)
            _children = zbiór()
            util._close_stdin()
            old_process = _current_process
            _current_process = self
            _parent_process = _ParentProcess(
                self._parent_name, self._parent_pid, parent_sentinel)
            jeśli threading._HAVE_THREAD_NATIVE_ID:
                threading.main_thread()._set_native_id()
            spróbuj:
                self._after_fork()
            w_końcu:
                # delay finalization of the old process object until after
                # _run_after_forkers() is executed
                usuń old_process
            util.info('child process calling self.run()')
            self.run()
            exitcode = 0
        wyjąwszy WyjścieSystemowe jako e:
            jeśli e.code jest Nic:
                exitcode = 0
            albo_jeśli jest_instancją(e.code, liczba_całkowita):
                exitcode = e.code
            inaczej:
                sys.stderr.write(tekst(e.code) + '\n')
                exitcode = 1
        wyjąwszy:
            exitcode = 1
            importuj traceback
            sys.stderr.write('Process %s:\n' % self.name)
            traceback.print_exc()
        w_końcu:
            threading._shutdown()
            util.info('process exiting with exitcode %d' % exitcode)
            util._flush_std_streams()

        zwróć exitcode

    @metoda_statyczna
    definiuj _after_fork():
        od . importuj util
        util._finalizer_registry.clear()
        util._run_after_forkers()


#
# We subclass bytes to avoid accidental transmission of auth keys over network
#

klasa AuthenticationString(bajty):
    definiuj __reduce__(self):
        od .context importuj get_spawning_popen
        jeśli get_spawning_popen() jest Nic:
            podnieś BłądTypu(
                'picklowanie obiektu AuthenticationString jest zabronione ze względów bezpieczeństwa'
                )
        zwróć AuthenticationString, (bajty(self),)


#
# Create object representing the parent process
#

klasa _ParentProcess(BaseProcess):

    definiuj __init__(self, name, pid, sentinel):
        self._identity = ()
        self._name = name
        self._pid = pid
        self._parent_pid = Nic
        self._popen = Nic
        self._closed = Fałsz
        self._sentinel = sentinel
        self._config = {}

    definiuj is_alive(self):
        od multiprocessing.connection importuj wait
        zwróć nie wait([self._sentinel], timeout=0)

    @właściwość
    definiuj ident(self):
        zwróć self._pid

    definiuj join(self, timeout=Nic):
        '''
        Wait until parent process terminates
        '''
        od multiprocessing.connection importuj wait
        wait([self._sentinel], timeout=timeout)

    pid = ident

#
# Create object representing the main process
#

klasa _MainProcess(BaseProcess):

    definiuj __init__(self):
        self._identity = ()
        self._name = 'MainProcess'
        self._parent_pid = Nic
        self._popen = Nic
        self._closed = Fałsz
        self._config = {'authkey': AuthenticationString(os.urandom(32)),
                        'semprefix': '/mp'}
        # Note that some versions of FreeBSD only allow named
        # semaphores to have names of up to 14 characters.  Therefore
        # we choose a short prefix.
        #
        # On MacOSX in a sandbox it may be necessary to use a
        # different prefix -- see #19478.
        #
        # Everything in self._config will be inherited by descendant
        # processes.

    definiuj close(self):
        pomiń


_parent_process = Nic
_current_process = _MainProcess()
_process_counter = itertools.count(1)
_children = zbiór()
usuń _MainProcess

#
# Give names to some return codes
#

_exitcode_to_name = {}

dla name, signum wewnątrz lista(signal.__dict__.items()):
    jeśli name[:3]=='SIG' oraz '_' nie wewnątrz name:
        _exitcode_to_name[-signum] = f'-{name}'
usuń name, signum

# For debug and leak testing
_dangling = WeakSet()
