importuj io
importuj os

od .context importuj reduction, set_spawning_popen
od . importuj popen_fork
od . importuj spawn
od . importuj util

__all__ = ['Popen']


#
# Wrapper for an fd used while launching a process
#

klasa _DupFd(obiekt):
    definiuj __init__(self, fd):
        self.fd = fd
    definiuj detach(self):
        zwróć self.fd

#
# Start child process using a fresh interpreter
#

klasa Popen(popen_fork.Popen):
    method = 'spawn'
    DupFd = _DupFd

    definiuj __init__(self, process_obj):
        self._fds = []
        nadklasa().__init__(process_obj)

    definiuj duplicate_for_child(self, fd):
        self._fds.append(fd)
        zwróć fd

    definiuj _launch(self, process_obj):
        od . importuj resource_tracker
        tracker_fd = resource_tracker.getfd()
        self._fds.append(tracker_fd)
        prep_data = spawn.get_preparation_data(process_obj._name)
        fp = io.BytesIO()
        set_spawning_popen(self)
        spróbuj:
            reduction.dump(prep_data, fp)
            reduction.dump(process_obj, fp)
        w_końcu:
            set_spawning_popen(Nic)

        parent_r = child_w = child_r = parent_w = Nic
        spróbuj:
            parent_r, child_w = os.pipe()
            child_r, parent_w = os.pipe()
            cmd = spawn.get_command_line(tracker_fd=tracker_fd,
                                         pipe_handle=child_r)
            self._fds.extend([child_r, child_w])
            self.pid = util.spawnv_passfds(spawn.get_executable(),
                                           cmd, self._fds)
            os.close(child_r)
            child_r = Nic
            os.close(child_w)
            child_w = Nic
            self.sentinel = parent_r
            przy otwórz(parent_w, 'wb', closefd=Fałsz) jako f:
                f.write(fp.getbuffer())
        w_końcu:
            fds_to_close = []
            dla fd wewnątrz (parent_r, parent_w):
                jeśli fd jest nie Nic:
                    fds_to_close.append(fd)
            self.finalizer = util.Finalize(self, util.close_fds, fds_to_close)

            dla fd wewnątrz (child_r, child_w):
                jeśli fd jest nie Nic:
                    os.close(fd)
