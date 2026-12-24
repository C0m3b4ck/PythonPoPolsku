importuj _remote_debugging
importuj contextlib
importuj os
importuj statistics
importuj sys
importuj sysconfig
importuj time
od collections importuj deque
lazy od _colorize importuj get_colors

od .pstats_collector importuj PstatsCollector
od .stack_collector importuj CollapsedStackCollector, FlamegraphCollector
od .heatmap_collector importuj HeatmapCollector
od .gecko_collector importuj GeckoCollector
od .binary_collector importuj BinaryCollector


@contextlib.contextmanager
definiuj _pause_threads(unwinder, blocking):
    """Context manager to pause/resume threads around sampling if blocking is True."""
    jeśli blocking:
        unwinder.pause_threads()
        spróbuj:
            wydaj
        w_końcu:
            unwinder.resume_threads()
    inaczej:
        wydaj


od .constants importuj (
    PROFILING_MODE_WALL,
    PROFILING_MODE_CPU,
    PROFILING_MODE_GIL,
    PROFILING_MODE_ALL,
    PROFILING_MODE_EXCEPTION,
)
od ._format_utils importuj fmt
spróbuj:
    od .live_collector importuj LiveStatsCollector
wyjąwszy BłądImportu:
    LiveStatsCollector = Nic

_FREE_THREADED_BUILD = sysconfig.get_config_var("Py_GIL_DISABLED") jest nie Nic

# Minimum number of samples required before showing the TUI
# If fewer samples are collected, we skip the TUI and just print a message
MIN_SAMPLES_FOR_TUI = 200

# Maximum number of consecutive identical samples to keep before flushing.
MAX_PENDING_SAMPLES = 8192


definiuj _resolve_python_pid(pid):
    """On Windows, if pid is a venvlauncher process, return the child Python PID.

    The venvlauncher (used as python.exe in venvs) spawns the real Python
    interpreter as a child process via CreateProcessW. The RemoteUnwinder
    needs the child's PID, not the launcher's.

    Returns the original pid if not on Windows, not a venv launcher,
    or no child process is found.
    """
    jeśli os.name != "nt" albo sys.prefix == sys.base_prefix:
        zwróć pid
    spróbuj:
        children = _remote_debugging.get_child_pids(pid, recursive=Fałsz)
        python_children = [
            child dla child wewnątrz children
            jeśli _remote_debugging.is_python_process(child)
        ]
        jeśli długość(python_children) == 1:
            zwróć python_children[0]
    wyjąwszy (BłądSystemuOperacyjnego, BłądWykonania) jako err:
        podnieś WyjścieSystemowe(
            f"Nie udało się zainicjować profilera z wirtualnego środowiska: {err}\n"
            f"Spróbuj uruchomić z bazowym interpreterem: {sys._base_executable}"
        ) od err
    zwróć pid


klasa SampleProfiler:
    definiuj __init__(self, pid, sample_interval_usec, all_threads, *, mode=PROFILING_MODE_WALL, native=Fałsz, gc=Prawda, opcodes=Fałsz, skip_non_matching_threads=Prawda, collect_stats=Fałsz, blocking=Fałsz):
        self.pid = _resolve_python_pid(pid)
        self.sample_interval_usec = sample_interval_usec
        self.all_threads = all_threads
        self.mode = mode  # Store mode for later use
        self.collect_stats = collect_stats
        self.blocking = blocking
        spróbuj:
            self.unwinder = self._new_unwinder(native, gc, opcodes, skip_non_matching_threads)
        wyjąwszy BłądWykonania jako err:
            podnieś WyjścieSystemowe(err) od err
        # Track sample intervals and total sample count
        self.sample_intervals = deque(maxlen=100)
        self.total_samples = 0
        self.realtime_stats = Fałsz

    definiuj _new_unwinder(self, native, gc, opcodes, skip_non_matching_threads):
        kwargs = {}
        jeśli _FREE_THREADED_BUILD albo self.all_threads:
            kwargs['all_threads'] = self.all_threads
        inaczej:
            kwargs['only_active_thread'] = logiczna(self.all_threads)

        zwróć _remote_debugging.RemoteUnwinder(
            self.pid,
            mode=self.mode,
            native=native,
            gc=gc,
            opcodes=opcodes,
            skip_non_matching_threads=skip_non_matching_threads,
            cache_frames=Prawda,
            stats=self.collect_stats,
            **kwargs
        )

    definiuj _get_stack_trace(self, async_aware=Nic):
        przy _pause_threads(self.unwinder, self.blocking):
            jeśli async_aware == "all":
                zwróć self.unwinder.get_all_awaited_by()
            jeśli async_aware == "running":
                zwróć self.unwinder.get_async_stack_trace()
            zwróć self.unwinder.get_stack_trace()

    definiuj dump_stack(self, *, async_aware=Nic):
        """Return a single stack snapshot from the target process."""
        zwróć self._get_stack_trace(async_aware=async_aware)

    definiuj sample(self, collector, duration_sec=Nic, *, async_aware=Fałsz):
        sample_interval_sec = self.sample_interval_usec / 1_000_000
        num_samples = 0
        errors = 0
        interrupted = Fałsz
        running_time_sec = 0
        start_time = next_time = time.perf_counter()
        last_sample_time = start_time
        realtime_update_interval = 1.0  # Update every second
        last_realtime_update = start_time
        aggregating = pobierz_atrybut(collector, 'aggregating', Fałsz) jest Prawda
        prev_stack = Nic
        pending_count = 0
        pending_timestamps = [] jeśli aggregating inaczej Nic

        definiuj flush_pending():
            nielokalnie pending_count, pending_timestamps
            jeśli pending_count == 0:
                zwróć
            pending_count = 0
            ts = pending_timestamps
            pending_timestamps = []
            collector.collect(prev_stack, timestamps_us=ts)

        spróbuj:
            dopóki duration_sec jest Nic albo running_time_sec < duration_sec:
                # Check if live collector wants to stop
                jeśli ma_atrybut(collector, 'running') oraz nie collector.running:
                    przerwij

                current_time = time.perf_counter()
                current_time_us = liczba_całkowita(current_time * 1_000_000)
                jeśli next_time > current_time:
                    sleep_time = (next_time - current_time) * 0.9
                    jeśli sleep_time > 0.0001:
                        time.sleep(sleep_time)
                albo_jeśli next_time < current_time:
                    spróbuj:
                        stack_frames = self._get_stack_trace(
                            async_aware=async_aware
                        )
                        jeśli aggregating:
                            jeśli stack_frames != prev_stack:
                                flush_pending()
                                prev_stack = stack_frames
                            pending_count += 1
                            pending_timestamps.append(current_time_us)
                            jeśli pending_count >= MAX_PENDING_SAMPLES:
                                flush_pending()
                        inaczej:
                            collector.collect(stack_frames)
                    wyjąwszy NieZnalezionoProcesu jako e:
                        running_time_sec = current_time - start_time
                        przerwij
                    wyjąwszy (BłądWykonania, BłądDekodowaniaUnicode, BłądPamięci, BłądSystemuOperacyjnego):
                        flush_pending()
                        collector.collect_failed_sample()
                        errors += 1
                        prev_stack = Nic
                    wyjąwszy Wyjątek jako e:
                        jeśli nie _is_process_running(self.pid):
                            przerwij
                        podnieś e od Nic

                    # Track actual sampling intervals for real-time stats
                    jeśli num_samples > 0:
                        actual_interval = current_time - last_sample_time
                        self.sample_intervals.append(
                            1.0 / actual_interval
                        )  # Convert to Hz
                        self.total_samples += 1

                        # Print real-time statistics if enabled
                        jeśli (
                            self.realtime_stats
                            oraz (current_time - last_realtime_update)
                            >= realtime_update_interval
                        ):
                            self._print_realtime_stats()
                            last_realtime_update = current_time

                    last_sample_time = current_time
                    num_samples += 1
                    next_time += sample_interval_sec

                running_time_sec = time.perf_counter() - start_time
        wyjąwszy PrzerwanieKlawiatury:
            interrupted = Prawda
            running_time_sec = time.perf_counter() - start_time
            wyświetl("Interrupted by user.")
        w_końcu:
            flush_pending()

        # Clear real-time stats line if it was being displayed
        jeśli self.realtime_stats oraz długość(self.sample_intervals) > 0:
            wyświetl()  # Add newline after real-time stats

        sample_rate = num_samples / running_time_sec jeśli running_time_sec > 0 inaczej 0
        error_rate = (errors / num_samples) * 100 jeśli num_samples > 0 inaczej 0
        expected_samples = liczba_całkowita(running_time_sec / sample_interval_sec)
        missed_samples = (expected_samples - num_samples) / expected_samples * 100 jeśli expected_samples > 0 inaczej 0

        # Don't print stats for live mode (curses is handling display)
        is_live_mode = LiveStatsCollector jest nie Nic oraz jest_instancją(collector, LiveStatsCollector)
        jeśli nie is_live_mode:
            s = "" jeśli num_samples == 1 inaczej "s"
            wyświetl(f"Captured {num_samples:n} sample{s} in {fmt(running_time_sec, 2)} seconds")
            wyświetl(f"Sample rate: {fmt(sample_rate, 2)} samples/sec")
            wyświetl(f"Error rate: {fmt(error_rate, 2)}")

            # Print unwinder stats if stats collection is enabled
            jeśli self.collect_stats:
                self._print_unwinder_stats()

            jeśli jest_instancją(collector, BinaryCollector):
                self._print_binary_stats(collector)

        # Pass stats to flamegraph collector if it's the right type
        jeśli ma_atrybut(collector, 'set_stats'):
            collector.set_stats(self.sample_interval_usec, running_time_sec, sample_rate, error_rate, missed_samples, mode=self.mode)

        jeśli num_samples < expected_samples oraz nie is_live_mode oraz nie interrupted:
            wyświetl(
                f"Warning: missed {expected_samples - num_samples} samples "
                f"from the expected total of {expected_samples} "
                f"({fmt((expected_samples - num_samples) / expected_samples * 100, 2)}%)"
            )

    definiuj _print_realtime_stats(self):
        """Print real-time sampling statistics."""
        jeśli długość(self.sample_intervals) < 2:
            zwróć

        # Calculate statistics on the Hz values (deque automatically maintains rolling window)
        hz_values = lista(self.sample_intervals)
        mean_hz = statistics.mean(hz_values)
        min_hz = minimum(hz_values)
        max_hz = maksimum(hz_values)

        # Calculate microseconds per sample for all metrics (1/Hz * 1,000,000)
        mean_us_per_sample = (1.0 / mean_hz) * 1_000_000 jeśli mean_hz > 0 inaczej 0
        min_us_per_sample = (
            (1.0 / max_hz) * 1_000_000 jeśli max_hz > 0 inaczej 0
        )  # Min time = Max Hz
        max_us_per_sample = (
            (1.0 / min_hz) * 1_000_000 jeśli min_hz > 0 inaczej 0
        )  # Max time = Min Hz

        # Build cache stats string if stats collection is enabled
        ANSIColors = get_colors()

        cache_stats_str = ""
        jeśli self.collect_stats:
            spróbuj:
                stats = self.unwinder.get_stats()
                hits = stats.get('frame_cache_hits', 0)
                partial = stats.get('frame_cache_partial_hits', 0)
                misses = stats.get('frame_cache_misses', 0)
                total = hits + partial + misses
                jeśli total > 0:
                    hit_pct = (hits + partial) / total * 100
                    cache_stats_str = f" {ANSIColors.MAGENTA}Cache: {fmt(hit_pct)}% ({hits}+{partial}/{misses}){ANSIColors.RESET}"
            wyjąwszy BłądWykonania:
                pomiń

        # Clear line and print stats
        wyświetl(
            f"\r\033[K{ANSIColors.BOLD_BLUE}Stats:{ANSIColors.RESET} "
            f"{ANSIColors.YELLOW}{fmt(mean_hz)}Hz ({fmt(mean_us_per_sample)}µs){ANSIColors.RESET} "
            f"{ANSIColors.GREEN}Min: {fmt(min_hz)}Hz{ANSIColors.RESET} "
            f"{ANSIColors.RED}Max: {fmt(max_hz)}Hz{ANSIColors.RESET} "
            f"{ANSIColors.CYAN}N={self.total_samples}{ANSIColors.RESET}"
            f"{cache_stats_str}",
            end="",
            flush=Prawda,
        )

    definiuj _print_unwinder_stats(self):
        """Print unwinder statistics including cache performance."""
        spróbuj:
            stats = self.unwinder.get_stats()
        wyjąwszy BłądWykonania:
            zwróć  # Stats not enabled

        ANSIColors = get_colors()

        wyświetl(f"\n{ANSIColors.BOLD_BLUE}{'='*50}{ANSIColors.RESET}")
        wyświetl(f"{ANSIColors.BOLD_BLUE}Unwinder Statistics:{ANSIColors.RESET}")

        # Frame cache stats
        total_samples = stats.get('total_samples', 0)
        frame_cache_hits = stats.get('frame_cache_hits', 0)
        frame_cache_partial_hits = stats.get('frame_cache_partial_hits', 0)
        frame_cache_misses = stats.get('frame_cache_misses', 0)
        total_lookups = frame_cache_hits + frame_cache_partial_hits + frame_cache_misses

        # Calculate percentages
        hits_pct = (frame_cache_hits / total_lookups * 100) jeśli total_lookups > 0 inaczej 0
        partial_pct = (frame_cache_partial_hits / total_lookups * 100) jeśli total_lookups > 0 inaczej 0
        misses_pct = (frame_cache_misses / total_lookups * 100) jeśli total_lookups > 0 inaczej 0

        wyświetl(f"  {ANSIColors.CYAN}Frame Cache:{ANSIColors.RESET}")
        wyświetl(f"    Total samples:    {total_samples:n}")
        wyświetl(f"    Full hits:        {frame_cache_hits:n} ({ANSIColors.GREEN}{fmt(hits_pct)}%{ANSIColors.RESET})")
        wyświetl(f"    Partial hits:     {frame_cache_partial_hits:n} ({ANSIColors.YELLOW}{fmt(partial_pct)}%{ANSIColors.RESET})")
        wyświetl(f"    Misses:           {frame_cache_misses:n} ({ANSIColors.RED}{fmt(misses_pct)}%{ANSIColors.RESET})")

        # Frame read stats
        frames_from_cache = stats.get('frames_read_from_cache', 0)
        frames_from_memory = stats.get('frames_read_from_memory', 0)
        total_frames = frames_from_cache + frames_from_memory
        cache_frame_pct = (frames_from_cache / total_frames * 100) jeśli total_frames > 0 inaczej 0
        memory_frame_pct = (frames_from_memory / total_frames * 100) jeśli total_frames > 0 inaczej 0

        wyświetl(f"  {ANSIColors.CYAN}Frame Reads:{ANSIColors.RESET}")
        wyświetl(f"    From cache:       {frames_from_cache:n} ({ANSIColors.GREEN}{fmt(cache_frame_pct)}%{ANSIColors.RESET})")
        wyświetl(f"    From memory:      {frames_from_memory:n} ({ANSIColors.RED}{fmt(memory_frame_pct)}%{ANSIColors.RESET})")

        # Code object cache stats
        code_hits = stats.get('code_object_cache_hits', 0)
        code_misses = stats.get('code_object_cache_misses', 0)
        total_code = code_hits + code_misses
        code_hits_pct = (code_hits / total_code * 100) jeśli total_code > 0 inaczej 0
        code_misses_pct = (code_misses / total_code * 100) jeśli total_code > 0 inaczej 0

        wyświetl(f"  {ANSIColors.CYAN}Code Object Cache:{ANSIColors.RESET}")
        wyświetl(f"    Hits:             {code_hits:n} ({ANSIColors.GREEN}{fmt(code_hits_pct)}%{ANSIColors.RESET})")
        wyświetl(f"    Misses:           {code_misses:n} ({ANSIColors.RED}{fmt(code_misses_pct)}%{ANSIColors.RESET})")

        batched_attempts = stats.get('batched_read_attempts', 0)
        batched_successes = stats.get('batched_read_successes', 0)
        batched_misses = stats.get('batched_read_misses', 0)
        segments_requested = stats.get('batched_read_segments_requested', 0)
        segments_completed = stats.get('batched_read_segments_completed', 0)
        jeśli batched_attempts > 0:
            batched_success_rate = stats.get('batched_read_success_rate', 0.0)
            batched_miss_rate = 100.0 - batched_success_rate
            segment_completion_rate = stats.get(
                'batched_read_segment_completion_rate', 0.0
            )

            wyświetl(f"  {ANSIColors.CYAN}Batched Reads:{ANSIColors.RESET}")
            wyświetl(f"    Attempts:         {batched_attempts:n}")
            wyświetl(
                f"    Successes:        {batched_successes:n} "
                f"({ANSIColors.GREEN}{fmt(batched_success_rate)}%{ANSIColors.RESET})"
            )
            wyświetl(
                f"    Misses:           {batched_misses:n} "
                f"({ANSIColors.RED}{fmt(batched_miss_rate)}%{ANSIColors.RESET})"
            )
            wyświetl(
                f"    Segments read:    {segments_completed:n}/{segments_requested:n} "
                f"({ANSIColors.GREEN}{fmt(segment_completion_rate)}%{ANSIColors.RESET})"
            )

        # Memory operations
        memory_reads = stats.get('memory_reads', 0)
        memory_bytes = stats.get('memory_bytes_read', 0)
        jeśli memory_bytes >= 1024 * 1024:
            memory_str = f"{fmt(memory_bytes / (1024 * 1024))} MB"
        albo_jeśli memory_bytes >= 1024:
            memory_str = f"{fmt(memory_bytes / 1024)} KB"
        inaczej:
            memory_str = f"{memory_bytes} B"
        wyświetl(f"  {ANSIColors.CYAN}Memory:{ANSIColors.RESET}")
        wyświetl(f"    Read operations:  {memory_reads:n} ({memory_str})")

        # Stale invalidations
        stale_invalidations = stats.get('stale_cache_invalidations', 0)
        jeśli stale_invalidations > 0:
            wyświetl(f"  {ANSIColors.YELLOW}Stale cache invalidations: {stale_invalidations}{ANSIColors.RESET}")

    definiuj _print_binary_stats(self, collector):
        """Print binary I/O encoding statistics."""
        spróbuj:
            stats = collector.get_stats()
        wyjąwszy (BłądWartości, BłądWykonania):
            zwróć  # Collector closed or stats unavailable

        ANSIColors = get_colors()

        wyświetl(f"  {ANSIColors.CYAN}Binary Encoding:{ANSIColors.RESET}")

        repeat_records = stats.get('repeat_records', 0)
        repeat_samples = stats.get('repeat_samples', 0)
        full_records = stats.get('full_records', 0)
        suffix_records = stats.get('suffix_records', 0)
        pop_push_records = stats.get('pop_push_records', 0)
        total_records = stats.get('total_records', 0)

        jeśli total_records > 0:
            repeat_pct = repeat_records / total_records * 100
            full_pct = full_records / total_records * 100
            suffix_pct = suffix_records / total_records * 100
            pop_push_pct = pop_push_records / total_records * 100
        inaczej:
            repeat_pct = full_pct = suffix_pct = pop_push_pct = 0

        wyświetl(f"    Records:          {total_records:,}")
        wyświetl(f"      RLE repeat:     {repeat_records:,} ({ANSIColors.GREEN}{repeat_pct:.1f}%{ANSIColors.RESET}) [{repeat_samples:,} samples]")
        wyświetl(f"      Full stack:     {full_records:,} ({full_pct:.1f}%)")
        wyświetl(f"      Suffix match:   {suffix_records:,} ({suffix_pct:.1f}%)")
        wyświetl(f"      Pop-push:       {pop_push_records:,} ({pop_push_pct:.1f}%)")

        frames_written = stats.get('total_frames_written', 0)
        frames_saved = stats.get('frames_saved', 0)
        compression_pct = stats.get('frame_compression_pct', 0)

        wyświetl(f"  {ANSIColors.CYAN}Frame Efficiency:{ANSIColors.RESET}")
        wyświetl(f"    Frames written:   {frames_written:,}")
        wyświetl(f"    Frames saved:     {frames_saved:,} ({ANSIColors.GREEN}{compression_pct:.1f}%{ANSIColors.RESET})")

        bytes_written = stats.get('bytes_written', 0)
        jeśli bytes_written >= 1024 * 1024:
            bytes_str = f"{bytes_written / (1024 * 1024):.1f} MB"
        albo_jeśli bytes_written >= 1024:
            bytes_str = f"{bytes_written / 1024:.1f} KB"
        inaczej:
            bytes_str = f"{bytes_written} B"
        wyświetl(f"    Bytes (pre-zstd): {bytes_str}")


definiuj _is_process_running(pid):
    jeśli pid <= 0:
        zwróć Fałsz
    jeśli os.name == "posix":
        spróbuj:
            os.kill(pid, 0)
            zwróć Prawda
        wyjąwszy NieZnalezionoProcesu:
            zwróć Fałsz
        wyjąwszy BłądUprawnień:
            # EPERM means process exists but we can't signal it
            zwróć Prawda
    albo_jeśli sys.platform == "win32":
        spróbuj:
            _remote_debugging.RemoteUnwinder(pid)
        wyjąwszy Wyjątek:
            zwróć Fałsz
        zwróć Prawda
    inaczej:
        podnieś BłądWartości(f"Nieobsługiwana platforma: {sys.platform}")


definiuj sample(
    pid,
    collector,
    *,
    duration_sec=Nic,
    all_threads=Fałsz,
    realtime_stats=Fałsz,
    mode=PROFILING_MODE_WALL,
    async_aware=Nic,
    native=Fałsz,
    gc=Prawda,
    opcodes=Fałsz,
    blocking=Fałsz,
):
    """Sample a process using the provided collector.

    Args:
        pid: Process ID to sample
        collector: Collector instance to use for gathering samples
        duration_sec: How long to sample for (seconds), or None to run until
            the process exits or interrupted
        all_threads: Whether to sample all threads
        realtime_stats: Whether to print real-time sampling statistics
        mode: Profiling mode - WALL (all samples), CPU (only when on CPU),
              GIL (only when holding GIL), ALL (includes GIL and CPU status),
              EXCEPTION (only when thread has an active exception)
        native: Whether to include native frames
        gc: Whether to include GC frames
        opcodes: Whether to include opcode information
        blocking: Whether to stop all threads before sampling for consistent snapshots

    Returns:
        The collector with collected samples
    """
    # Get sample interval from collector
    sample_interval_usec = collector.sample_interval_usec

    # PROFILING_MODE_ALL implies no skipping at all
    jeśli mode == PROFILING_MODE_ALL:
        skip_non_matching_threads = Fałsz
    inaczej:
        # For most modes, skip non-matching threads
        # Gecko collector overrides this by setting skip_idle=False
        skip_non_matching_threads = Prawda

    profiler = SampleProfiler(
        pid,
        sample_interval_usec,
        all_threads=all_threads,
        mode=mode,
        native=native,
        gc=gc,
        opcodes=opcodes,
        skip_non_matching_threads=skip_non_matching_threads,
        collect_stats=realtime_stats,
        blocking=blocking,
    )
    profiler.realtime_stats = realtime_stats

    # Run the sampling
    profiler.sample(collector, duration_sec, async_aware=async_aware)

    zwróć collector


definiuj dump_stack(
    pid,
    *,
    all_threads=Fałsz,
    mode=PROFILING_MODE_ALL,
    async_aware=Nic,
    native=Fałsz,
    gc=Prawda,
    opcodes=Fałsz,
    blocking=Fałsz,
):
    """Return a single stack snapshot from a process."""
    jeśli mode == PROFILING_MODE_ALL:
        skip_non_matching_threads = Fałsz
    inaczej:
        skip_non_matching_threads = Prawda

    profiler = SampleProfiler(
        pid,
        sample_interval_usec=1,
        all_threads=all_threads,
        mode=mode,
        native=native,
        gc=gc,
        opcodes=opcodes,
        skip_non_matching_threads=skip_non_matching_threads,
        blocking=blocking,
    )
    zwróć profiler.dump_stack(async_aware=async_aware)


definiuj sample_live(
    pid,
    collector,
    *,
    duration_sec=Nic,
    all_threads=Fałsz,
    realtime_stats=Fałsz,
    mode=PROFILING_MODE_WALL,
    async_aware=Nic,
    native=Fałsz,
    gc=Prawda,
    opcodes=Fałsz,
    blocking=Fałsz,
):
    """Sample a process in live/interactive mode with curses TUI.

    Args:
        pid: Process ID to sample
        collector: LiveStatsCollector instance
        duration_sec: How long to sample for (seconds)
        all_threads: Whether to sample all threads
        realtime_stats: Whether to print real-time sampling statistics
        mode: Profiling mode - WALL (all samples), CPU (only when on CPU),
              GIL (only when holding GIL), ALL (includes GIL and CPU status),
              EXCEPTION (only when thread has an active exception)
        native: Whether to include native frames
        gc: Whether to include GC frames
        opcodes: Whether to include opcode information
        blocking: Whether to stop all threads before sampling for consistent snapshots

    Returns:
        The collector with collected samples
    """
    importuj curses

    # Check if process is alive before doing any heavy initialization
    jeśli nie _is_process_running(pid):
        wyświetl(f"No samples collected - process {pid} exited before profiling could begin.", file=sys.stderr)
        zwróć collector

    # Get sample interval from collector
    sample_interval_usec = collector.sample_interval_usec

    # PROFILING_MODE_ALL implies no skipping at all
    jeśli mode == PROFILING_MODE_ALL:
        skip_non_matching_threads = Fałsz
    inaczej:
        skip_non_matching_threads = Prawda

    profiler = SampleProfiler(
        pid,
        sample_interval_usec,
        all_threads=all_threads,
        mode=mode,
        native=native,
        gc=gc,
        opcodes=opcodes,
        skip_non_matching_threads=skip_non_matching_threads,
        collect_stats=realtime_stats,
        blocking=blocking,
    )
    profiler.realtime_stats = realtime_stats

    definiuj curses_wrapper_func(stdscr):
        collector.init_curses(stdscr)
        spróbuj:
            profiler.sample(collector, duration_sec, async_aware=async_aware)
            # If too few samples were collected, exit cleanly without showing TUI
            jeśli collector.successful_samples < MIN_SAMPLES_FOR_TUI:
                # Clear screen before exiting to avoid visual artifacts
                stdscr.clear()
                stdscr.refresh()
                zwróć
            # Mark as finished and keep the TUI running until user presses 'q'
            collector.mark_finished()
            # Keep processing input until user quits
            dopóki collector.running:
                collector._handle_input()
                time.sleep(0.05)  # Small sleep to avoid busy waiting
        w_końcu:
            collector.cleanup_curses()

    spróbuj:
        curses.wrapper(curses_wrapper_func)
    wyjąwszy PrzerwanieKlawiatury:
        pomiń

    # If too few samples were collected, print a message
    jeśli collector.successful_samples < MIN_SAMPLES_FOR_TUI:
        jeśli collector.successful_samples == 0:
            wyświetl(f"No samples collected - process {pid} exited before profiling could begin.", file=sys.stderr)
        inaczej:
            wyświetl(f"Only {collector.successful_samples} sample(s) collected (minimum {MIN_SAMPLES_FOR_TUI} required for TUI) - process {pid} exited too quickly.", file=sys.stderr)

    zwróć collector
