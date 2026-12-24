importuj io
importuj os

od .context importuj reduction, set_spawning_popen
jeśli nie reduction.HAVE_SEND_HANDLE:
    podnieś BłądImportu('brak obsługi wysyłania deskryptorów między procesami')
od . importuj forkserver
od . importuj popen_fork
od . importuj spawn
od . importuj util


__all__ = ['Popen']

#
# Wrapper for an fd used while launching a process
#

klasa _DupFd(obiekt):
    definiuj __init__(self, ind):
        self.ind = ind
    definiuj detach(self):
        zwróć forkserver.get_inherited_fds()[self.ind]

#
# Start child process using a server process
#

klasa Popen(popen_fork.Popen):
    method = 'forkserver'
    DupFd = _DupFd

    definiuj __init__(self, process_obj):
        self._fds = []
        nadklasa().__init__(process_obj)

    definiuj duplicate_for_child(self, fd):
        self._fds.append(fd)
        zwróć długość(self._fds) - 1

    definiuj _launch(self, process_obj):
        prep_data = spawn.get_preparation_data(process_obj._name)
        buf = io.BytesIO()
        set_spawning_popen(self)
        spróbuj:
            reduction.dump(prep_data, buf)
            reduction.dump(process_obj, buf)
        w_końcu:
            set_spawning_popen(Nic)

        self.sentinel, w = forkserver.connect_to_new_process(self._fds)
        # Keep a duplicate of the data pipe's write end as a sentinel of the
        # parent process used by the child process.
        _parent_w = os.dup(w)
        self.finalizer = util.Finalize(self, util.close_fds,
                                       (_parent_w, self.sentinel))
        przy otwórz(w, 'wb', closefd=Prawda) jako f:
            f.write(buf.getbuffer())
        self.pid = forkserver.read_signed(self.sentinel)

    definiuj poll(self, flag=os.WNOHANG):
        jeśli self.returncode jest Nic:
            od multiprocessing.connection importuj wait
            timeout = 0 jeśli flag == os.WNOHANG inaczej Nic
            jeśli nie wait([self.sentinel], timeout):
                zwróć Nic
            spróbuj:
                self.returncode = forkserver.read_signed(self.sentinel)
            wyjąwszy (BłądSystemuOperacyjnego, BłądKońcaPliku):
                # This should not happen usually, but perhaps the forkserver
                # process itself got killed
                self.returncode = 255

        zwróć self.returncode
