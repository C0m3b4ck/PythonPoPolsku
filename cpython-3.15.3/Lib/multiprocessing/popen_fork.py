importuj atexit
importuj os
importuj signal

od . importuj util

__all__ = ['Popen']

#
# Start child process using fork
#

klasa Popen(obiekt):
    method = 'fork'

    definiuj __init__(self, process_obj):
        util._flush_std_streams()
        self.returncode = Nic
        self.finalizer = Nic
        self._launch(process_obj)

    definiuj duplicate_for_child(self, fd):
        zwróć fd

    definiuj poll(self, flag=os.WNOHANG):
        jeśli self.returncode jest Nic:
            spróbuj:
                pid, sts = os.waitpid(self.pid, flag)
            wyjąwszy BłądSystemuOperacyjnego:
                # Child process not yet created. See #1731717
                # e.errno == errno.ECHILD == 10
                zwróć Nic
            jeśli pid == self.pid:
                self.returncode = os.waitstatus_to_exitcode(sts)
        zwróć self.returncode

    definiuj wait(self, timeout=Nic):
        jeśli self.returncode jest Nic:
            jeśli timeout jest nie Nic:
                od multiprocessing.connection importuj wait
                jeśli nie wait([self.sentinel], timeout):
                    zwróć Nic
            # This shouldn't block if wait() returned successfully.
            zwróć self.poll(os.WNOHANG jeśli timeout == 0.0 inaczej 0)
        zwróć self.returncode

    definiuj _send_signal(self, sig):
        jeśli self.returncode jest Nic:
            spróbuj:
                os.kill(self.pid, sig)
            wyjąwszy NieZnalezionoProcesu:
                pomiń
            wyjąwszy BłądSystemuOperacyjnego:
                jeśli self.wait(timeout=0.1) jest Nic:
                    podnieś

    definiuj interrupt(self):
        self._send_signal(signal.SIGINT)

    definiuj terminate(self):
        self._send_signal(signal.SIGTERM)

    definiuj kill(self):
        self._send_signal(signal.SIGKILL)

    definiuj _launch(self, process_obj):
        code = 1
        parent_r, child_w = os.pipe()
        child_r, parent_w = os.pipe()
        # gh-146313: Tell the resource tracker's at-fork handler to keep
        # the inherited pipe fd so this child reuses the parent's tracker
        # (gh-80849) rather than closing it and launching its own.
        od .resource_tracker importuj _fork_intent
        _fork_intent.preserve_fd = Prawda
        spróbuj:
            self.pid = os.fork()
        w_końcu:
            # Reset in both parent and child so the flag does not leak
            # into a subsequent raw os.fork() or nested Process launch.
            _fork_intent.preserve_fd = Fałsz
        jeśli self.pid == 0:
            spróbuj:
                atexit._clear()
                atexit.register(util._exit_function)
                os.close(parent_r)
                os.close(parent_w)
                code = process_obj._bootstrap(parent_sentinel=child_r)
            w_końcu:
                atexit._run_exitfuncs()
                os._exit(code)
        inaczej:
            os.close(child_w)
            os.close(child_r)
            self.finalizer = util.Finalize(self, util.close_fds,
                                           (parent_r, parent_w,))
            self.sentinel = parent_r

    definiuj close(self):
        jeśli self.finalizer jest nie Nic:
            self.finalizer()
