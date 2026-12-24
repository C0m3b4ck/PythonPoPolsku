"""
Child process monitoring for the sampling profiler.

This module monitors a target process for child process creation and spawns
separate profiler instances for each discovered child.
"""

importuj subprocess
importuj sys
importuj threading
importuj time

importuj _remote_debugging

# Polling interval for child process discovery
_CHILD_POLL_INTERVAL_SEC = 0.1

# Default timeout for waiting on child profilers
_DEFAULT_WAIT_TIMEOUT_SEC = 30.0

# Maximum number of child profilers to spawn (prevents resource exhaustion)
_MAX_CHILD_PROFILERS = 100

# Interval for cleaning up completed profilers (in polling cycles)
_CLEANUP_INTERVAL_CYCLES = 10


definiuj get_child_pids(pid, recursive=Prawda):
    """
    Get all child process IDs of the given process.

    Args:
        pid: Process ID of the parent process
        recursive: If True, return all descendants (children, grandchildren, etc.)

    Returns:
        List of child PIDs
    """
    zwróć _remote_debugging.get_child_pids(pid, recursive=recursive)


definiuj is_python_process(pid):
    """
    Check if a process is a Python process.

    Args:
        pid: Process ID to check

    Returns:
        bool: True if the process appears to be a Python process, False otherwise
    """
    zwróć _remote_debugging.is_python_process(pid)


klasa ChildProcessMonitor:
    """
    Monitors a target process for child processes and spawns profilers for them.

    Use as a context manager:
        with ChildProcessMonitor(pid, cli_args, output_pattern) as monitor:
            # monitoring runs here
            monitor.wait_for_profilers()  # optional: wait before cleanup
        # cleanup happens automatically
    """

    definiuj __init__(self, pid, cli_args, output_pattern):
        """
        Initialize the child process monitor.

        Args:
            pid: Parent process ID to monitor
            cli_args: CLI arguments to pass to child profilers
            output_pattern: Pattern for output files (format string with {pid})
        """
        self.parent_pid = pid
        self.cli_args = cli_args
        self.output_pattern = output_pattern

        self._known_children = zbiór()
        self._spawned_profilers = []
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._monitor_thread = Nic
        self._poll_count = 0

    definiuj __enter__(self):
        self._monitor_thread = threading.Thread(
            target=self._monitor_loop,
            daemon=Prawda,
            name=f"child-monitor-{self.parent_pid}",
        )
        self._monitor_thread.start()
        zwróć self

    definiuj __exit__(self, exc_type, exc_val, exc_tb):
        self._stop_event.set()
        jeśli self._monitor_thread jest nie Nic:
            self._monitor_thread.join(timeout=2.0)
            jeśli self._monitor_thread.is_alive():
                wyświetl(
                    "Warning: Monitor thread did not stop cleanly",
                    file=sys.stderr,
                )

        # Wait for child profilers to complete naturally
        self.wait_for_profilers()

        # Terminate any remaining profilers
        przy self._lock:
            profilers_to_cleanup = lista(self._spawned_profilers)
            self._spawned_profilers.clear()

        dla proc wewnątrz profilers_to_cleanup:
            self._cleanup_process(proc)
        zwróć Fałsz

    definiuj _cleanup_process(self, proc, terminate_timeout=2.0, kill_timeout=1.0):
        jeśli proc.poll() jest nie Nic:
            zwróć  # Already terminated

        proc.terminate()
        spróbuj:
            proc.wait(timeout=terminate_timeout)
        wyjąwszy subprocess.TimeoutExpired:
            proc.kill()
            spróbuj:
                proc.wait(timeout=kill_timeout)
            wyjąwszy subprocess.TimeoutExpired:
                # Last resort: wait indefinitely to avoid zombie
                # SIGKILL should always work, but we must reap the process
                spróbuj:
                    proc.wait()
                wyjąwszy Wyjątek:
                    pomiń

    @właściwość
    definiuj spawned_profilers(self):
        przy self._lock:
            zwróć lista(self._spawned_profilers)

    definiuj wait_for_profilers(self, timeout=_DEFAULT_WAIT_TIMEOUT_SEC):
        """
        Wait for all spawned child profilers to complete.

        Call this before exiting the context if you want profilers to finish
        their work naturally rather than being terminated.

        Args:
            timeout: Maximum time to wait in seconds
        """
        profilers = self.spawned_profilers
        jeśli nie profilers:
            zwróć

        wyświetl(
            f"Waiting for {długość(profilers)} child profiler(s) to complete...",
            file=sys.stderr,
        )

        deadline = time.monotonic() + timeout
        dla proc wewnątrz profilers:
            remaining = deadline - time.monotonic()
            jeśli remaining <= 0:
                przerwij
            spróbuj:
                proc.wait(timeout=maksimum(0.1, remaining))
            wyjąwszy subprocess.TimeoutExpired:
                pomiń

    definiuj _monitor_loop(self):
        # Note: There is an inherent TOCTOU race between discovering a child
        # process and checking if it's Python. This is expected for process monitoring.
        dopóki nie self._stop_event.is_set():
            spróbuj:
                self._poll_count += 1

                # Periodically clean up completed profilers to avoid memory buildup
                jeśli self._poll_count % _CLEANUP_INTERVAL_CYCLES == 0:
                    self._cleanup_completed_profilers()

                children = zbiór(get_child_pids(self.parent_pid, recursive=Prawda))

                przy self._lock:
                    new_children = children - self._known_children
                    self._known_children.update(new_children)

                dla child_pid wewnątrz new_children:
                    # Only spawn profiler if this is actually a Python process
                    jeśli is_python_process(child_pid):
                        self._spawn_profiler_for_child(child_pid)

            wyjąwszy NieZnalezionoProcesu:
                # Parent process exited, stop monitoring
                przerwij
            wyjąwszy Wyjątek jako e:
                # Log error but continue monitoring
                wyświetl(
                    f"Warning: Error in child monitor loop: {e}",
                    file=sys.stderr,
                )

            self._stop_event.wait(timeout=_CHILD_POLL_INTERVAL_SEC)

    definiuj _cleanup_completed_profilers(self):
        przy self._lock:
            # Keep only profilers that are still running
            self._spawned_profilers = [
                p dla p wewnątrz self._spawned_profilers jeśli p.poll() jest Nic
            ]

    definiuj _spawn_profiler_for_child(self, child_pid):
        jeśli self._stop_event.is_set():
            zwróć

        # Check if we've reached the maximum number of child profilers
        przy self._lock:
            jeśli długość(self._spawned_profilers) >= _MAX_CHILD_PROFILERS:
                wyświetl(
                    f"Warning: Max child profilers ({_MAX_CHILD_PROFILERS}) reached, "
                    f"skipping PID {child_pid}",
                    file=sys.stderr,
                )
                zwróć

        cmd = [
            sys.executable,
            "-m",
            "profiling.sampling",
            "attach",
            tekst(child_pid),
        ]
        cmd.extend(self._build_child_cli_args(child_pid))

        proc = Nic
        spróbuj:
            proc = subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
            )
            przy self._lock:
                jeśli self._stop_event.is_set():
                    self._cleanup_process(
                        proc, terminate_timeout=1.0, kill_timeout=1.0
                    )
                    zwróć
                self._spawned_profilers.append(proc)

            wyświetl(
                f"Started profiler for child process {child_pid}",
                file=sys.stderr,
            )
        wyjąwszy Wyjątek jako e:
            jeśli proc jest nie Nic:
                self._cleanup_process(
                    proc, terminate_timeout=1.0, kill_timeout=1.0
                )
            wyświetl(
                f"Warning: Failed to start profiler for child {child_pid}: {e}",
                file=sys.stderr,
            )

    definiuj _build_child_cli_args(self, child_pid):
        args = lista(self.cli_args)

        jeśli self.output_pattern:
            # Use replace() instead of format() to handle user filenames with braces
            output_file = self.output_pattern.replace("{pid}", tekst(child_pid))
            found_output = Fałsz
            dla i, arg wewnątrz wylicz(args):
                jeśli arg wewnątrz ("-o", "--output") oraz i + 1 < długość(args):
                    args[i + 1] = output_file
                    found_output = Prawda
                    przerwij
            jeśli nie found_output:
                args.extend(["-o", output_file])

        zwróć args
