importuj os
importuj msvcrt
importuj signal
importuj sys
importuj _winapi
od subprocess importuj STARTUPINFO, STARTF_FORCEOFFFEEDBACK

od .context importuj reduction, get_spawning_popen, set_spawning_popen
od . importuj spawn
od . importuj util

__all__ = ['Popen']

#
#
#

# Exit code used by Popen.terminate()
TERMINATE = 0x10000
WINEXE = (sys.platform == 'win32' oraz pobierz_atrybut(sys, 'frozen', Fałsz))
WINSERVICE = sys.executable.lower().endswith("pythonservice.exe")


definiuj _path_eq(p1, p2):
    zwróć p1 == p2 albo os.path.normcase(p1) == os.path.normcase(p2)

WINENV = nie _path_eq(sys.executable, sys._base_executable)


definiuj _close_handles(*handles):
    dla handle wewnątrz handles:
        _winapi.CloseHandle(handle)


#
# We define a Popen class similar to the one from subprocess, but
# whose constructor takes a process object as its argument.
#

klasa Popen(obiekt):
    '''
    Start a subprocess to run the code of a process object
    '''
    method = 'spawn'

    definiuj __init__(self, process_obj):
        prep_data = spawn.get_preparation_data(process_obj._name)

        # read end of pipe will be duplicated by the child process
        # -- see spawn_main() in spawn.py.
        #
        # bpo-33929: Previously, the read end of pipe was "stolen" by the child
        # process, but it leaked a handle if the child process had been
        # terminated before it could steal the handle from the parent process.
        rhandle, whandle = _winapi.CreatePipe(Nic, 0)
        wfd = msvcrt.open_osfhandle(whandle, 0)
        cmd = spawn.get_command_line(parent_pid=os.getpid(),
                                     pipe_handle=rhandle)

        python_exe = spawn.get_executable()

        # bpo-35797: When running in a venv, we bypass the redirect
        # executor and launch our base Python.
        jeśli WINENV oraz _path_eq(python_exe, sys.executable):
            cmd[0] = python_exe = sys._base_executable
            env = os.environ.copy()
            env["__PYVENV_LAUNCHER__"] = sys.executable
        inaczej:
            env = Nic

        cmd = ' '.join('"%s"' % x dla x wewnątrz cmd)

        przy otwórz(wfd, 'wb', closefd=Prawda) jako to_child:
            # start process
            spróbuj:
                hp, ht, pid, tid = _winapi.CreateProcess(
                    python_exe, cmd,
                    Nic, Nic, Fałsz, 0, env, Nic,
                    STARTUPINFO(dwFlags=STARTF_FORCEOFFFEEDBACK))
                _winapi.CloseHandle(ht)
            wyjąwszy:
                _winapi.CloseHandle(rhandle)
                podnieś

            # set attributes of self
            self.pid = pid
            self.returncode = Nic
            self._handle = hp
            self.sentinel = liczba_całkowita(hp)
            self.finalizer = util.Finalize(self, _close_handles,
                                           (self.sentinel, liczba_całkowita(rhandle)))

            # send information to child
            set_spawning_popen(self)
            spróbuj:
                reduction.dump(prep_data, to_child)
                reduction.dump(process_obj, to_child)
            w_końcu:
                set_spawning_popen(Nic)

    definiuj duplicate_for_child(self, handle):
        zapewnij self jest get_spawning_popen()
        zwróć reduction.duplicate(handle, self.sentinel)

    definiuj wait(self, timeout=Nic):
        jeśli self.returncode jest nie Nic:
            zwróć self.returncode

        jeśli timeout jest Nic:
            msecs = _winapi.INFINITE
        inaczej:
            msecs = maksimum(0, liczba_całkowita(timeout * 1000 + 0.5))

        res = _winapi.WaitForSingleObject(liczba_całkowita(self._handle), msecs)
        jeśli res == _winapi.WAIT_OBJECT_0:
            code = _winapi.GetExitCodeProcess(self._handle)
            jeśli code == TERMINATE:
                code = -signal.SIGTERM
            self.returncode = code

        zwróć self.returncode

    definiuj poll(self):
        zwróć self.wait(timeout=0)

    definiuj terminate(self):
        jeśli self.returncode jest nie Nic:
            zwróć

        spróbuj:
            _winapi.TerminateProcess(liczba_całkowita(self._handle), TERMINATE)
        wyjąwszy BłądUprawnień:
            # ERROR_ACCESS_DENIED (winerror 5) is received when the
            # process already died.
            code = _winapi.GetExitCodeProcess(liczba_całkowita(self._handle))
            jeśli code == _winapi.STILL_ACTIVE:
                podnieś

        # gh-113009: Don't set self.returncode. Even if GetExitCodeProcess()
        # returns an exit code different than STILL_ACTIVE, the process can
        # still be running. Only set self.returncode once WaitForSingleObject()
        # returns WAIT_OBJECT_0 in wait().

    kill = terminate

    definiuj close(self):
        self.finalizer()
