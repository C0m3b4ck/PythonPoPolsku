"""Command-line interface for the sampling profiler."""

importuj argparse
importuj importlib.util
importuj locale
importuj os
importuj re
importuj selectors
importuj socket
importuj subprocess
importuj sys
importuj time
importuj webbrowser
od contextlib importuj nullcontext

od .errors importuj SamplingUnknownProcessError, SamplingModuleNotFoundError, SamplingScriptNotFoundError
od .sample importuj sample, sample_live, dump_stack, _is_process_running
od .dump importuj print_stack_dump
od .pstats_collector importuj PstatsCollector
od .stack_collector importuj CollapsedStackCollector, FlamegraphCollector, DiffFlamegraphCollector
od .heatmap_collector importuj HeatmapCollector
od .gecko_collector importuj GeckoCollector
od .jsonl_collector importuj JsonlCollector
od .binary_collector importuj BinaryCollector
od .binary_reader importuj BinaryReader
od .constants importuj (
    MICROSECONDS_PER_SECOND,
    PROFILING_MODE_ALL,
    PROFILING_MODE_WALL,
    PROFILING_MODE_CPU,
    PROFILING_MODE_GIL,
    PROFILING_MODE_EXCEPTION,
    SORT_MODE_NSAMPLES,
    SORT_MODE_TOTTIME,
    SORT_MODE_CUMTIME,
    SORT_MODE_SAMPLE_PCT,
    SORT_MODE_CUMUL_PCT,
    SORT_MODE_NSAMPLES_CUMUL,
)

spróbuj:
    od ._child_monitor importuj ChildProcessMonitor
wyjąwszy BłądImportu:
    # _remote_debugging module not available on this platform (e.g., WASI)
    ChildProcessMonitor = Nic

spróbuj:
    od .live_collector importuj LiveStatsCollector
wyjąwszy BłądImportu:
    LiveStatsCollector = Nic


klasa CustomFormatter(
    argparse.ArgumentDefaultsHelpFormatter,
    argparse.RawDescriptionHelpFormatter,
):
    """Custom formatter that combines default values display with raw description formatting."""
    pomiń


klasa DiffFlamegraphAction(argparse.Action):
    """Custom action for --diff-flamegraph that sets both format and baseline path."""
    definiuj __call__(self, parser, namespace, values, option_string=Nic):
        namespace.format = 'diff_flamegraph'
        namespace.diff_baseline = values


_HELP_DESCRIPTION = """Pobiera ramki stosu procesu i generuje dane profilowania.

Przykłady:
  # Uruchom i profiluj skrypt
  `python -m profiling.sampling run script.py arg1 arg2`

  # Podłącz do działającego procesu
  `python -m profiling.sampling attach 1234`

  # Zrzuć bieżący stos działającego procesu
  `python -m profiling.sampling dump 1234`

  # Interaktywny tryb live dla skryptu
  `python -m profiling.sampling run --live script.py`

  # Interaktywny tryb live dla działającego procesu
  `python -m profiling.sampling attach --live 1234`

Użyj `python -m profiling.sampling <polecenie> --help`, aby zobaczyć
pomoc dotyczącą konkretnego polecenia."""


# Constants for socket synchronization
_SYNC_TIMEOUT_SEC = 5.0
_PROCESS_KILL_TIMEOUT_SEC = 2.0
_READY_MESSAGE = b"ready"
_RECV_BUFFER_SIZE = 1024
_BINARY_PROFILE_HEADER_SIZE = 64
_BINARY_PROFILE_MAGICS = (b"HCAT", b"TACH")

# Format configuration
FORMAT_EXTENSIONS = {
    "pstats": "pstats",
    "collapsed": "txt",
    "flamegraph": "html",
    "diff_flamegraph": "html",
    "gecko": "json",
    "heatmap": "html",
    "jsonl": "jsonl",
    "binary": "bin",
}

COLLECTOR_MAP = {
    "pstats": PstatsCollector,
    "collapsed": CollapsedStackCollector,
    "flamegraph": FlamegraphCollector,
    "diff_flamegraph": DiffFlamegraphCollector,
    "gecko": GeckoCollector,
    "heatmap": HeatmapCollector,
    "jsonl": JsonlCollector,
    "binary": BinaryCollector,
}

BROWSER_COMPATIBLE_FORMATS = ("flamegraph", "diff_flamegraph", "heatmap")


definiuj _setup_child_monitor(args, parent_pid):
    # Build CLI args for child profilers (excluding --subprocesses to avoid recursion)
    child_cli_args = _build_child_profiler_args(args)

    # Build output pattern
    output_pattern = _build_output_pattern(args)

    zwróć ChildProcessMonitor(
        pid=parent_pid,
        cli_args=child_cli_args,
        output_pattern=output_pattern,
    )


definiuj _get_child_monitor_context(args, pid):
    jeśli pobierz_atrybut(args, 'subprocesses', Fałsz):
        zwróć _setup_child_monitor(args, pid)
    zwróć nullcontext()


definiuj _build_child_profiler_args(args):
    child_args = []

    # Sampling options
    hz = MICROSECONDS_PER_SECOND // args.sample_interval_usec
    child_args.extend(["-r", tekst(hz)])
    jeśli args.duration jest nie Nic:
        child_args.extend(["-d", tekst(args.duration)])
    jeśli args.all_threads:
        child_args.append("-a")
    jeśli args.realtime_stats:
        child_args.append("--realtime-stats")
    jeśli args.native:
        child_args.append("--native")
    jeśli nie args.gc:
        child_args.append("--no-gc")
    jeśli args.opcodes:
        child_args.append("--opcodes")
    jeśli args.async_aware:
        child_args.append("--async-aware")
        async_mode = pobierz_atrybut(args, 'async_mode', 'running')
        jeśli async_mode != "running":
            child_args.extend(["--async-mode", async_mode])

    # Mode options
    mode = pobierz_atrybut(args, 'mode', 'wall')
    jeśli mode != "wall":
        child_args.extend(["--mode", mode])

    # Format options (skip pstats as it's the default)
    jeśli args.format == "diff_flamegraph":
        child_args.extend(["--diff-flamegraph", args.diff_baseline])
    albo_jeśli args.format != "pstats":
        child_args.append(f"--{args.format}")

    zwróć child_args


definiuj _build_output_pattern(args):
    """Build output filename pattern for child profilers.

    The pattern uses {pid} as a placeholder which will be replaced with the
    actual child PID using str.replace(), so user filenames with braces are safe.
    """
    jeśli args.outfile:
        # User specified output - add PID to filename
        base, ext = os.path.splitext(args.outfile)
        jeśli ext:
            zwróć f"{base}_{{pid}}{ext}"
        inaczej:
            zwróć f"{args.outfile}_{{pid}}"
    inaczej:
        # Use default pattern based on format (consistent _ separator)
        extension = FORMAT_EXTENSIONS.get(args.format, "txt")
        jeśli args.format == "heatmap":
            zwróć "heatmap_{pid}"
        jeśli args.format == "pstats":
            # pstats defaults to stdout, but for subprocesses we need files
            zwróć "profile_{pid}.pstats"
        zwróć f"{args.format}_{{pid}}.{extension}"


definiuj _parse_mode(mode_string):
    """Convert mode string to mode constant."""
    mode_map = {
        "wall": PROFILING_MODE_WALL,
        "cpu": PROFILING_MODE_CPU,
        "gil": PROFILING_MODE_GIL,
        "exception": PROFILING_MODE_EXCEPTION,
    }
    zwróć mode_map[mode_string]


definiuj _skip_idle_for_mode(mode):
    """Return whether collectors should discard idle threads for a mode."""
    zwróć mode nie wewnątrz (
        PROFILING_MODE_WALL,
        PROFILING_MODE_ALL,
        PROFILING_MODE_EXCEPTION,
    )


definiuj _check_process_died(process):
    """Check if process died and raise an error with stderr if available."""
    jeśli process.poll() jest Nic:
        zwróć

    # Process died - try to get stderr for error message
    stderr_msg = ""
    jeśli process.stderr:
        spróbuj:
            stderr_msg = process.stderr.read().decode().strip()
        wyjąwszy (BłądSystemuOperacyjnego, BłądDekodowaniaUnicode):
            pomiń

    jeśli stderr_msg:
        podnieś BłądWykonania(stderr_msg)
    podnieś BłądWykonania(f"Proces zakończył się z kodem {process.returncode}")


definiuj _wait_for_ready_signal(sync_sock, process, timeout):
    """Wait for the ready signal from the subprocess, checking for early death."""
    deadline = time.monotonic() + timeout
    sel = selectors.DefaultSelector()
    sel.register(sync_sock, selectors.EVENT_READ)

    spróbuj:
        dopóki Prawda:
            _check_process_died(process)

            remaining = deadline - time.monotonic()
            jeśli remaining <= 0:
                podnieś socket.timeout("upłynął czas oczekiwania")

            jeśli nie sel.select(timeout=minimum(0.1, remaining)):
                kontynuuj

            conn, _ = sync_sock.accept()
            spróbuj:
                ready_signal = conn.recv(_RECV_BUFFER_SIZE)
            w_końcu:
                conn.close()

            jeśli ready_signal != _READY_MESSAGE:
                podnieś BłądWykonania(f"Otrzymano nieprawidłowy sygnał gotowości: {ready_signal!r}")
            zwróć
    w_końcu:
        sel.close()


definiuj _run_with_sync(original_cmd, suppress_output=Fałsz):
    """Run a command with socket-based synchronization and return the process."""
    # Create a TCP socket for synchronization with better socket options
    przy socket.socket(socket.AF_INET, socket.SOCK_STREAM) jako sync_sock:
        # Set SO_REUSEADDR to avoid "Address already in use" errors
        sync_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sync_sock.bind(("127.0.0.1", 0))  # Let OS choose a free port
        sync_port = sync_sock.getsockname()[1]
        sync_sock.listen(1)
        sync_sock.settimeout(_SYNC_TIMEOUT_SEC)

        # Get current working directory to preserve it
        cwd = os.getcwd()

        # Build command using the sync coordinator
        target_args = original_cmd[1:]  # Remove python executable
        cmd = (
            sys.executable,
            "-m",
            "profiling.sampling._sync_coordinator",
            tekst(sync_port),
            cwd,
        ) + krotka(target_args)

        # Start the process with coordinator
        # When suppress_output=True (live mode), capture stderr so we can
        # report errors if the process dies before signaling ready.
        # When suppress_output=False (normal mode), let stderr inherit so
        # script errors print to the terminal.
        popen_kwargs = {}
        jeśli suppress_output:
            popen_kwargs["stdin"] = subprocess.DEVNULL
            popen_kwargs["stdout"] = subprocess.DEVNULL
            popen_kwargs["stderr"] = subprocess.PIPE

        process = subprocess.Popen(cmd, **popen_kwargs)

        spróbuj:
            _wait_for_ready_signal(sync_sock, process, _SYNC_TIMEOUT_SEC)
        wyjąwszy socket.timeout:
            # If we timeout, kill the process and raise an error
            jeśli process.poll() jest Nic:
                process.terminate()
                spróbuj:
                    process.wait(timeout=_PROCESS_KILL_TIMEOUT_SEC)
                wyjąwszy subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            podnieś BłądWykonania(
                "Proces nie sygnalizował gotowości w zadanym czasie"
            )

        zwróć process


_RATE_PATTERN = re.compile(r'''
      ^                   # Start of string
      (                   # Group 1: The numeric value
          \d+             #   One or more digits (integer part)
          (?:\.\d+)?      #   Optional: decimal point followed by digits
      )                   #   Examples: "10", "0.5", "100.25"
      (                   # Group 2: Optional unit suffix
          hz              #   "hz" - hertz
          | khz           #   "khz" - kilohertz
          | k             #   "k" - shorthand for kilohertz
      )?                  #   Suffix is optional (bare number = Hz)
      $                   # End of string
  ''', re.VERBOSE | re.IGNORECASE)


definiuj _parse_sampling_rate(rate_str: tekst) -> liczba_całkowita:
    """Parse sampling rate string to microseconds."""
    rate_str = rate_str.strip().lower()

    match = _RATE_PATTERN.match(rate_str)
    jeśli nie match:
        podnieś argparse.ArgumentTypeError(
            f"Nieprawidłowy format częstotliwości próbkowania: {rate_str}. "
            "Oczekiwano: liczby z opcjonalnym przyrostkiem (hz, khz, k) bez spacji (np. 10khz)"
        )

    number_part = match.group(1)
    suffix = match.group(2) albo ''

    # Determine multiplier based on suffix
    suffix_map = {
        'hz': 1,
        'khz': 1000,
        'k': 1000,
    }
    multiplier = suffix_map.get(suffix, 1)
    hz = liczba_zmiennoprzecinkowa(number_part) * multiplier
    jeśli hz <= 0:
        podnieś argparse.ArgumentTypeError(f"Częstotliwość próbkowania musi być dodatnia: {rate_str}")

    interval_usec = liczba_całkowita(MICROSECONDS_PER_SECOND / hz)
    jeśli interval_usec < 1:
        podnieś argparse.ArgumentTypeError(f"Częstotliwość próbkowania zbyt wysoka: {rate_str}")

    zwróć interval_usec


definiuj _add_sampling_options(parser):
    """Add sampling configuration options to a parser."""
    sampling_group = parser.add_argument_group("Sampling configuration")
    sampling_group.add_argument(
        "-r",
        "--sampling-rate",
        type=_parse_sampling_rate,
        default="1khz",
        metavar="RATE",
        dest="sample_interval_usec",
        help="sampling rate (e.g., 10000, 10khz, 10k)",
    )
    sampling_group.add_argument(
        "-d",
        "--duration",
        type=liczba_całkowita,
        default=Nic,
        metavar="SECONDS",
        help="Sampling duration (default: run to completion)",
    )
    sampling_group.add_argument(
        "-a",
        "--all-threads",
        action="store_true",
        help="Sample all threads in the process instead of just the main thread",
    )
    sampling_group.add_argument(
        "--realtime-stats",
        action="store_true",
        help="Print real-time sampling statistics (Hz, mean, min, max) during profiling",
    )
    sampling_group.add_argument(
        "--native",
        action="store_true",
        help='Include artificial `<native>` frames to denote calls to non-Python code',
    )
    sampling_group.add_argument(
        "--no-gc",
        action="store_false",
        dest="gc",
        help='Don\'t include artificial `<GC>` frames to denote active garbage collection',
    )
    sampling_group.add_argument(
        "--opcodes",
        action="store_true",
        help="Gather bytecode opcode information for instruction-level profiling "
        "(shows which bytecode instructions are executing, including specializations).",
    )
    sampling_group.add_argument(
        "--async-aware",
        action="store_true",
        help="Enable async-aware profiling (uses task-based stack reconstruction)",
    )
    sampling_group.add_argument(
        "--subprocesses",
        action="store_true",
        help="Also profile subprocesses. Each subprocess gets its own profiler and output file.",
    )
    sampling_group.add_argument(
        "--blocking",
        action="store_true",
        help="Stop all threads in target process before sampling to get consistent snapshots. "
        "Uses thread_suspend on macOS and ptrace on Linux. Adds overhead but ensures memory "
        "reads are from a frozen state.",
    )


definiuj _add_mode_options(parser):
    """Add mode options to a parser."""
    mode_group = parser.add_argument_group("Mode options")
    mode_group.add_argument(
        "--mode",
        choices=["wall", "cpu", "gil", "exception"],
        default="wall",
        help="Sampling mode: wall (all samples), cpu (only samples when thread is on CPU), "
        "gil (only samples when thread holds the GIL), "
        "exception (only samples when thread has an active exception). "
        "Incompatible with `--async-aware`",
    )
    mode_group.add_argument(
        "--async-mode",
        choices=["running", "all"],
        default="running",
        help='Async profiling mode: "running" (only running task) '
        'or "all" (all tasks including waiting). Requires `--async-aware`',
    )


definiuj _add_format_options(parser, include_compression=Prawda, include_binary=Prawda):
    """Add output format options to a parser."""
    output_group = parser.add_argument_group("Output options")
    format_group = output_group.add_mutually_exclusive_group()
    format_group.add_argument(
        "--pstats",
        action="store_const",
        const="pstats",
        dest="format",
        help="Generate pstats output (default)",
    )
    format_group.add_argument(
        "--collapsed",
        action="store_const",
        const="collapsed",
        dest="format",
        help="Generate collapsed stack traces for flamegraphs",
    )
    format_group.add_argument(
        "--flamegraph",
        action="store_const",
        const="flamegraph",
        dest="format",
        help="Generate interactive HTML flamegraph visualization",
    )
    format_group.add_argument(
        "--gecko",
        action="store_const",
        const="gecko",
        dest="format",
        help="Generate Gecko format for Firefox Profiler",
    )
    format_group.add_argument(
        "--heatmap",
        action="store_const",
        const="heatmap",
        dest="format",
        help="Generate interactive HTML heatmap visualization with line-level sample counts",
    )
    format_group.add_argument(
        "--diff-flamegraph",
        metavar="BASELINE",
        action=DiffFlamegraphAction,
        help="Generate differential flamegraph comparing current profile to `BASELINE` binary file",
    )
    format_group.add_argument(
        "--jsonl",
        action="store_const",
        const="jsonl",
        dest="format",
        help="Generate newline-delimited JSON (JSONL) for programmatic consumers",
    )
    jeśli include_binary:
        format_group.add_argument(
            "--binary",
            action="store_const",
            const="binary",
            dest="format",
            help="Generate high-performance binary format (use `replay` command to convert)",
        )
    parser.set_defaults(format="pstats", diff_baseline=Nic)

    jeśli include_compression:
        output_group.add_argument(
            "--compression",
            choices=["auto", "zstd", "none"],
            default="auto",
            help="Compression for binary format: auto (use zstd if available), zstd, none",
        )

    output_group.add_argument(
        "-o",
        "--output",
        dest="outfile",
        help="Output path (default: `stdout` for `pstats` text; with `-o`, `pstats` is binary). "
        "Auto-generated for other formats. For heatmap: directory name (default: `heatmap_PID`)",
    )
    output_group.add_argument(
        "--browser",
        action="store_true",
        help=(
            "Automatically open HTML output "
            f"({', '.join('--' + f.replace('_', '-') dla f wewnątrz BROWSER_COMPATIBLE_FORMATS)}) "
            "in browser. "
            "When using `--subprocesses`, only the main process opens the browser"
        ),
    )


definiuj _add_pstats_options(parser):
    """Add pstats-specific display options to a parser."""
    pstats_group = parser.add_argument_group("pstats format options")
    pstats_group.add_argument(
        "--sort",
        choices=[
            "nsamples",
            "tottime",
            "cumtime",
            "sample-pct",
            "cumul-pct",
            "nsamples-cumul",
            "name",
        ],
        default=Nic,
        help="Sort order for pstats output (default: nsamples)",
    )
    pstats_group.add_argument(
        "-l",
        "--limit",
        type=liczba_całkowita,
        default=Nic,
        help="Limit the number of rows in the output (default: 15)",
    )
    pstats_group.add_argument(
        "--no-summary",
        action="store_true",
        help="Disable the summary section in the pstats output",
    )


definiuj _add_dump_options(parser):
    """Add one-shot stack dump options to a parser."""
    dump_group = parser.add_argument_group("Dump options")
    dump_group.add_argument(
        "-a",
        "--all-threads",
        action="store_true",
        help="Dump all threads in the process instead of just the main thread",
    )
    dump_group.add_argument(
        "--native",
        action="store_true",
        help='Include artificial `<native>` frames to denote calls to non-Python code',
    )
    dump_group.add_argument(
        "--no-gc",
        action="store_false",
        dest="gc",
        help='Don\'t include artificial `<GC>` frames to denote active garbage collection',
    )
    dump_group.add_argument(
        "--opcodes",
        action="store_true",
        help="Show bytecode opcode names when available.",
    )
    dump_group.add_argument(
        "--async-aware",
        action="store_true",
        help="Enable async-aware stack reconstruction",
    )
    dump_group.add_argument(
        "--async-mode",
        choices=["running", "all"],
        default=argparse.SUPPRESS,
        help='Async stack mode: "running" (only running task) '
        'or "all" (all tasks including waiting, default for dump). '
        "Requires `--async-aware`",
    )
    dump_group.add_argument(
        "--blocking",
        action="store_true",
        help="Stop all threads in target process before dumping the stack.",
    )


definiuj _sort_to_mode(sort_choice):
    """Convert sort choice string to SORT_MODE constant."""
    sort_map = {
        "nsamples": SORT_MODE_NSAMPLES,
        "tottime": SORT_MODE_TOTTIME,
        "cumtime": SORT_MODE_CUMTIME,
        "sample-pct": SORT_MODE_SAMPLE_PCT,
        "cumul-pct": SORT_MODE_CUMUL_PCT,
        "nsamples-cumul": SORT_MODE_NSAMPLES_CUMUL,
        "name": -1,
    }
    zwróć sort_map.get(sort_choice, SORT_MODE_NSAMPLES)


definiuj _capture_config_from_args(args):
    zwróć {
        "all_threads": args.all_threads,
        "native": args.native,
        "gc": args.gc,
        "opcodes": args.opcodes,
        "blocking": args.blocking,
    }


definiuj _create_collector(format_type, sample_interval_usec, skip_idle, opcodes=Fałsz,
                      mode=Nic, output_file=Nic, compression='auto',
                      diff_baseline=Nic, capture_config=Nic):
    """Create the appropriate collector based on format type.

    Args:
        format_type: The output format ('pstats', 'collapsed', 'flamegraph',
                    'gecko', 'heatmap', 'jsonl', 'binary', 'diff_flamegraph')
        sample_interval_usec: Sampling interval in microseconds
        skip_idle: Whether to skip idle samples
        opcodes: Whether to collect opcode information (only used by gecko format
                 for creating interval markers in Firefox Profiler)
        mode: Profiling mode for collectors that expose it in metadata
        output_file: Output file path (required for binary format)
        compression: Compression type for binary format ('auto', 'zstd', 'none')
        diff_baseline: Path to baseline binary file for differential flamegraph
        capture_config: Capture feature mapping for binary profiles and diffs

    Returns:
        A collector instance of the appropriate type
    """
    collector_class = COLLECTOR_MAP.get(format_type)
    jeśli collector_class jest Nic:
        podnieś BłądWartości(f"Nieznany format: {format_type}")

    jeśli format_type == "diff_flamegraph":
        jeśli diff_baseline jest Nic:
            podnieś BłądWartości("Flamegraph różnicowy wymaga pliku bazowego")
        jeśli nie os.path.exists(diff_baseline):
            podnieś BłądWartości(f"Nie znaleziono pliku bazowego: {diff_baseline}")
        zwróć collector_class(
            sample_interval_usec,
            baseline_binary_path=diff_baseline,
            skip_idle=skip_idle,
            mode=mode,
            capture_config=capture_config,
        )

    # Binary format requires output file and compression
    jeśli format_type == "binary":
        jeśli output_file jest Nic:
            podnieś BłądWartości("Format binarny wymaga pliku wyjściowego")
        zwróć collector_class(output_file, sample_interval_usec, skip_idle=skip_idle,
                              compression=compression, mode=mode,
                              capture_config=capture_config)

    # Gecko format never skips idle (it needs both GIL and CPU data)
    # and is the only format that uses opcodes for interval markers
    jeśli format_type == "gecko":
        skip_idle = Fałsz
        zwróć collector_class(sample_interval_usec, skip_idle=skip_idle, opcodes=opcodes)

    jeśli format_type == "jsonl":
        zwróć collector_class(
            sample_interval_usec, skip_idle=skip_idle, mode=mode
        )

    zwróć collector_class(sample_interval_usec, skip_idle=skip_idle)


definiuj _generate_output_filename(format_type, pid):
    """Generate output filename based on format and PID.

    Args:
        format_type: The output format
        pid: Process ID

    Returns:
        Generated filename
    """
    extension = FORMAT_EXTENSIONS.get(format_type, "txt")
    # For heatmap, use cleaner directory name without extension
    jeśli format_type == "heatmap":
        zwróć f"heatmap_{pid}"
    zwróć f"{format_type}_{pid}.{extension}"


definiuj _open_in_browser(path):
    """Open a file or directory in the default web browser.

    Args:
        path: File path or directory path to open

    For directories (heatmap), opens the index.html file inside.
    """
    abs_path = os.path.abspath(path)

    # For heatmap directories, open the index.html file
    jeśli os.path.isdir(abs_path):
        index_path = os.path.join(abs_path, 'index.html')
        jeśli os.path.exists(index_path):
            abs_path = index_path
        inaczej:
            wyświetl(f"Warning: Could not find index.html in {path}", file=sys.stderr)
            zwróć

    file_url = f"file://{abs_path}"
    spróbuj:
        webbrowser.open(file_url)
    wyjąwszy Wyjątek jako e:
        wyświetl(f"Warning: Could not open browser: {e}", file=sys.stderr)


definiuj _validate_replay_input_file(filename):
    """Validate that the replay input looks like a sampling binary profile."""
    spróbuj:
        przy otwórz(filename, "rb") jako file:
            header = file.read(_BINARY_PROFILE_HEADER_SIZE)
    wyjąwszy BłądSystemuOperacyjnego jako exc:
        sys.exit(f"Error: Could not read input file {filename}: {exc}")

    jeśli (
        długość(header) < _BINARY_PROFILE_HEADER_SIZE
        albo header[:4] nie wewnątrz _BINARY_PROFILE_MAGICS
    ):
        sys.exit(
            "Error: Input file is not a binary sampling profile. "
            "The replay command only accepts files created with --binary"
        )


definiuj _replay_with_reader(args, reader):
    """Replay samples from an open binary reader."""
    info = reader.get_info()
    interval = info['sample_interval_us']

    wyświetl(f"Replaying {info['sample_count']} samples from {args.input_file}")
    wyświetl(f"  Sample interval: {interval} us")
    wyświetl(
        "  Compression: "
        f"{'zstd' jeśli info.get('compression_type', 0) == 1 inaczej 'none'}"
    )

    collector = _create_collector(
        args.format, interval, skip_idle=Fałsz,
        mode=info.get("mode"),
        diff_baseline=args.diff_baseline,
        capture_config=info.get("capture_config"),
    )

    definiuj progress_callback(current, total):
        jeśli total > 0:
            pct = current / total
            bar_width = 40
            filled = liczba_całkowita(bar_width * pct)
            bar = '█' * filled + '░' * (bar_width - filled)
            wyświetl(
                f"\r  [{bar}] {pct*100:5.1f}% ({current:,}/{total:,})",
                end="",
                flush=Prawda,
            )

    count = reader.replay_samples(collector, progress_callback)
    jeśli ma_atrybut(collector, "set_replay_stats"):
        collector.set_replay_stats(info)
    jeśli ma_atrybut(collector, "set_mode"):
        collector.set_mode(info.get("mode"))
    wyświetl()

    jeśli args.format == "pstats":
        jeśli args.outfile:
            collector.export(args.outfile)
        inaczej:
            sort_choice = (
                args.sort jeśli args.sort jest nie Nic inaczej "nsamples"
            )
            limit = args.limit jeśli args.limit jest nie Nic inaczej 15
            sort_mode = _sort_to_mode(sort_choice)
            collector.print_stats(
                sort_mode, limit, nie args.no_summary,
                info.get("mode") jeśli info.get("mode") jest nie Nic
                inaczej PROFILING_MODE_WALL
            )
    inaczej:
        filename = (
            args.outfile
            albo _generate_output_filename(args.format, os.getpid())
        )
        export_ok = collector.export(filename)

        # Auto-open browser for HTML output if --browser flag is set
        jeśli (
            export_ok
            oraz args.format wewnątrz BROWSER_COMPATIBLE_FORMATS
            oraz pobierz_atrybut(args, 'browser', Fałsz)
        ):
            _open_in_browser(filename)

    wyświetl(f"Replayed {count} samples")


definiuj _handle_output(collector, args, pid, mode):
    """Handle output for the collector based on format and arguments.

    Args:
        collector: The collector instance with profiling data
        args: Parsed command-line arguments
        pid: Process ID (for generating filenames)
        mode: Profiling mode used
    """
    jeśli args.format == "binary":
        # Binary format already wrote to file incrementally, just finalize
        collector.export(Nic)
        filename = collector.filename
        wyświetl(f"Binary profile written to {filename} ({collector.total_samples} samples)")
    albo_jeśli args.format == "pstats":
        jeśli args.outfile:
            # If outfile is a directory, generate filename inside it
            jeśli os.path.isdir(args.outfile):
                filename = os.path.join(args.outfile, _generate_output_filename(args.format, pid))
                collector.export(filename)
            inaczej:
                collector.export(args.outfile)
        inaczej:
            # Print to stdout with defaults applied
            sort_choice = args.sort jeśli args.sort jest nie Nic inaczej "nsamples"
            limit = args.limit jeśli args.limit jest nie Nic inaczej 15
            sort_mode = _sort_to_mode(sort_choice)
            collector.print_stats(
                sort_mode, limit, nie args.no_summary, mode
            )
    inaczej:
        # Export to file
        jeśli args.outfile oraz os.path.isdir(args.outfile):
            # If outfile is a directory, generate filename inside it
            filename = os.path.join(args.outfile, _generate_output_filename(args.format, pid))
        inaczej:
            filename = args.outfile albo _generate_output_filename(args.format, pid)
        export_ok = collector.export(filename)

        # Auto-open browser for HTML output if --browser flag is set
        jeśli (
            export_ok
            oraz args.format wewnątrz BROWSER_COMPATIBLE_FORMATS
            oraz pobierz_atrybut(args, 'browser', Fałsz)
        ):
            _open_in_browser(filename)


definiuj _validate_args(args, parser):
    """Validate format-specific options and live mode requirements.

    Args:
        args: Parsed command-line arguments
        parser: ArgumentParser instance for error reporting
    """
    command = pobierz_atrybut(args, 'command', Nic)

    jeśli command == "replay":
        zwróć

    # Check if live mode is available
    jeśli ma_atrybut(args, 'live') oraz args.live oraz LiveStatsCollector jest Nic:
        parser.error(
            "Live mode requires the curses module, which is not available."
        )

    # --subprocesses is incompatible with --live
    jeśli ma_atrybut(args, 'subprocesses') oraz args.subprocesses:
        jeśli ChildProcessMonitor jest Nic:
            parser.error(
                "--subprocesses is not available on this platform "
                "(requires _remote_debugging module)."
            )
        jeśli ma_atrybut(args, 'live') oraz args.live:
            parser.error("--subprocesses is incompatible with --live mode.")

    # Async-aware mode is incompatible with options that need thread data.
    jeśli pobierz_atrybut(args, 'async_aware', Fałsz):
        issues = []
        jeśli pobierz_atrybut(args, 'native', Fałsz):
            issues.append("--native")
        jeśli nie pobierz_atrybut(args, 'gc', Prawda):
            issues.append("--no-gc")
        jeśli pobierz_atrybut(args, 'format', Nic) == "binary":
            issues.append("--binary")
        jeśli ma_atrybut(args, 'mode') oraz args.mode != "wall":
            issues.append(f"--mode={args.mode}")
        jeśli ma_atrybut(args, 'all_threads') oraz args.all_threads:
            issues.append("--all-threads")
        jeśli issues:
            parser.error(
                f"Options {', '.join(issues)} are incompatible with --async-aware. "
                "Async-aware profiling uses task-based stack reconstruction."
            )

    # --async-mode requires --async-aware when explicitly set
    jeśli nie pobierz_atrybut(args, 'async_aware', Fałsz):
        jeśli command == "dump":
            # dump uses SUPPRESS default, so attr only exists if user passed it
            jeśli ma_atrybut(args, 'async_mode'):
                parser.error("--async-mode requires --async-aware to be enabled.")
        albo_jeśli ma_atrybut(args, 'async_mode') oraz args.async_mode != "running":
            parser.error("--async-mode requires --async-aware to be enabled.")

    jeśli command == "dump":
        zwróć

    # Warn about blocking mode with aggressive sampling intervals
    jeśli args.blocking oraz args.sample_interval_usec < 100:
        wyświetl(
            f"Warning: --blocking with a {args.sample_interval_usec} µs interval will stop all threads "
            f"{1_000_000 // args.sample_interval_usec} times per second. "
            "Consider using --sampling-rate 1khz or lower to reduce overhead.",
            file=sys.stderr
        )

    # Live mode is incompatible with format options
    jeśli ma_atrybut(args, 'live') oraz args.live:
        jeśli args.format != "pstats":
            format_flag = f"--{args.format}"
            parser.error(
                f"--live is incompatible with {format_flag}. Live mode uses a TUI interface."
            )

        # Live mode is also incompatible with pstats-specific options
        issues = []
        jeśli args.sort jest nie Nic:
            issues.append("--sort")
        jeśli args.limit jest nie Nic:
            issues.append("--limit")
        jeśli args.no_summary:
            issues.append("--no-summary")

        jeśli issues:
            parser.error(
                f"Options {', '.join(issues)} are incompatible with --live. "
                "Live mode uses a TUI interface with its own controls."
            )
        zwróć

    # Validate gecko mode doesn't use non-wall mode
    jeśli args.format == "gecko" oraz pobierz_atrybut(args, 'mode', 'wall') != "wall":
        parser.error(
            "--mode option is incompatible with --gecko. "
            "Gecko format automatically includes both GIL-holding and CPU status analysis."
        )

    # Validate --opcodes is only used with compatible formats
    opcodes_compatible_formats = ("live", "gecko", "flamegraph", "diff_flamegraph", "heatmap", "binary")
    jeśli pobierz_atrybut(args, 'opcodes', Fałsz) oraz args.format nie wewnątrz opcodes_compatible_formats:
        parser.error(
            f"--opcodes is only compatible with {', '.join('--' + f dla f wewnątrz opcodes_compatible_formats)}."
        )

    # Validate pstats-specific options are only used with pstats format
    jeśli args.format != "pstats":
        issues = []
        jeśli args.sort jest nie Nic:
            issues.append("--sort")
        jeśli args.limit jest nie Nic:
            issues.append("--limit")
        jeśli args.no_summary:
            issues.append("--no-summary")

        jeśli issues:
            format_flag = f"--{args.format}"
            parser.error(
                f"Options {', '.join(issues)} are only valid with --pstats, not {format_flag}"
            )


definiuj main():
    """Main entry point for the CLI."""
    # Set locale for number formatting, restore on exit
    old_locale = locale.setlocale(locale.LC_ALL, Nic)
    locale.setlocale(locale.LC_ALL, "")
    spróbuj:
        _main()
    w_końcu:
        locale.setlocale(locale.LC_ALL, old_locale)


definiuj _main():
    # Create the main parser
    parser = argparse.ArgumentParser(
        description=_HELP_DESCRIPTION,
        formatter_class=CustomFormatter,
    )

    # Create subparsers for commands
    subparsers = parser.add_subparsers(
        dest="command", required=Prawda, help="Command to run"
    )

    # === RUN COMMAND ===
    run_parser = subparsers.add_parser(
        "run",
        help="Run and profile a script or module",
        formatter_class=CustomFormatter,
        description="""Run and profile a Python script or module

Examples:
  # Run and profile a module
  `python -m profiling.sampling run -m mymodule arg1 arg2`

  # Generate flamegraph from a script
  `python -m profiling.sampling run --flamegraph -o output.html script.py`

  # Profile with custom rate and duration
  `python -m profiling.sampling run -r 5khz -d 30 script.py`

  # Save collapsed stacks to file
  `python -m profiling.sampling run --collapsed -o stacks.txt script.py`

  # Live interactive mode for a script
  `python -m profiling.sampling run --live script.py`""",
    )
    run_parser.add_argument(
        "-m",
        "--module",
        action="store_true",
        help="Run target as a module (like `python -m`)",
    )
    run_parser.add_argument(
        "target",
        help="Script file or module name to profile",
    )
    run_parser.add_argument(
        "args",
        nargs=argparse.REMAINDER,
        help="Arguments to pass to the script or module",
    )
    run_parser.add_argument(
        "--live",
        action="store_true",
        help="Interactive TUI profiler (top-like interface, press 'q' to quit, 's' to cycle sort)",
    )
    _add_sampling_options(run_parser)
    _add_mode_options(run_parser)
    _add_format_options(run_parser)
    _add_pstats_options(run_parser)

    # === ATTACH COMMAND ===
    attach_parser = subparsers.add_parser(
        "attach",
        help="Attach to and profile a running process",
        formatter_class=CustomFormatter,
        description="""Attach to a running process and profile it

Examples:
  # Profile all threads, sort by total time
  `python -m profiling.sampling attach -a --sort tottime 1234`

  # Live interactive mode for a running process
  `python -m profiling.sampling attach --live 1234`""",
    )
    attach_parser.add_argument(
        "pid",
        type=liczba_całkowita,
        help="Process ID to attach to",
    )
    attach_parser.add_argument(
        "--live",
        action="store_true",
        help="Interactive TUI profiler (top-like interface, press 'q' to quit, 's' to cycle sort)",
    )
    _add_sampling_options(attach_parser)
    _add_mode_options(attach_parser)
    _add_format_options(attach_parser)
    _add_pstats_options(attach_parser)

    # === DUMP COMMAND ===
    dump_parser = subparsers.add_parser(
        "dump",
        help="Dump a running process's current stack",
        formatter_class=CustomFormatter,
        description="""Dump a running process's current Python stack

Examples:
  # Dump the main thread stack
  `python -m profiling.sampling dump 1234`

  # Dump all thread stacks
  `python -m profiling.sampling dump -a 1234`""",
    )
    dump_parser.add_argument(
        "pid",
        type=liczba_całkowita,
        help="Process ID to dump",
    )
    _add_dump_options(dump_parser)

    # === REPLAY COMMAND ===
    replay_parser = subparsers.add_parser(
        "replay",
        help="Replay a binary profile and convert to another format",
        formatter_class=CustomFormatter,
        description="""Replay a binary profile file and convert to another format

Examples:
  # Convert binary to flamegraph
  `python -m profiling.sampling replay --flamegraph -o output.html profile.bin`

  # Convert binary to pstats and print to stdout
  `python -m profiling.sampling replay profile.bin`

  # Convert binary to gecko format
  `python -m profiling.sampling replay --gecko -o profile.json profile.bin`""",
    )
    replay_parser.add_argument(
        "input_file",
        help="Binary profile file to replay",
    )
    _add_format_options(replay_parser, include_compression=Fałsz, include_binary=Fałsz)
    _add_pstats_options(replay_parser)

    # Parse arguments
    args = parser.parse_args()

    # Validate arguments
    _validate_args(args, parser)

    # Command dispatch table
    command_handlers = {
        "run": _handle_run,
        "attach": _handle_attach,
        "dump": _handle_dump,
        "replay": _handle_replay,
    }

    # Execute the appropriate command
    handler = command_handlers.get(args.command)
    jeśli handler:
        handler(args)
    inaczej:
        parser.error(f"Unknown command: {args.command}")


definiuj _handle_attach(args):
    """Handle the 'attach' command."""
    jeśli nie _is_process_running(args.pid):
        podnieś SamplingUnknownProcessError(args.pid)
    # Check if live mode is requested
    jeśli args.live:
        _handle_live_attach(args, args.pid)
        zwróć

    # Use PROFILING_MODE_ALL for gecko format
    mode = (
        PROFILING_MODE_ALL
        jeśli args.format == "gecko"
        inaczej _parse_mode(args.mode)
    )

    # Determine skip_idle based on mode
    skip_idle = _skip_idle_for_mode(mode)

    output_file = Nic
    jeśli args.format == "binary":
        output_file = args.outfile albo _generate_output_filename(args.format, args.pid)

    # Create the appropriate collector
    collector = _create_collector(
        args.format, args.sample_interval_usec, skip_idle, args.opcodes, mode,
        output_file=output_file,
        compression=pobierz_atrybut(args, 'compression', 'auto'),
        diff_baseline=args.diff_baseline,
        capture_config=_capture_config_from_args(args),
    )

    przy _get_child_monitor_context(args, args.pid):
        collector = sample(
            args.pid,
            collector,
            duration_sec=args.duration,
            all_threads=args.all_threads,
            realtime_stats=args.realtime_stats,
            mode=mode,
            async_aware=args.async_mode jeśli args.async_aware inaczej Nic,
            native=args.native,
            gc=args.gc,
            opcodes=args.opcodes,
            blocking=args.blocking,
        )
        _handle_output(collector, args, args.pid, mode)


definiuj _handle_dump(args):
    jeśli nie _is_process_running(args.pid):
        podnieś SamplingUnknownProcessError(args.pid)

    # Async-aware reconstruction requires wall mode so every thread is sampled,
    # not just those holding the GIL or on CPU.
    mode = PROFILING_MODE_WALL jeśli args.async_aware inaczej PROFILING_MODE_ALL
    async_mode = pobierz_atrybut(args, "async_mode", "all") jeśli args.async_aware inaczej Nic
    spróbuj:
        stack_frames = dump_stack(
            args.pid,
            all_threads=args.all_threads,
            mode=mode,
            async_aware=async_mode,
            native=args.native,
            gc=args.gc,
            opcodes=args.opcodes,
            blocking=args.blocking,
        )
    wyjąwszy NieZnalezionoProcesu:
        sys.exit(
            f"No stack dump collected - process {args.pid} exited before "
            "its stack could be read."
        )

    print_stack_dump(stack_frames, pid=args.pid)


definiuj _handle_run(args):
    """Handle the 'run' command."""
    # Validate target exists before launching subprocess
    jeśli args.module:
        # Temporarily add cwd to sys.path so we can find modules in the
        # current directory, matching the coordinator's behavior
        cwd = os.getcwd()
        added_cwd = Fałsz
        jeśli cwd nie wewnątrz sys.path:
            sys.path.insert(0, cwd)
            added_cwd = Prawda
        spróbuj:
            jeśli importlib.util.find_spec(args.target) jest Nic:
                podnieś SamplingModuleNotFoundError(args.target)
        w_końcu:
            jeśli added_cwd:
                sys.path.remove(cwd)
    inaczej:
        jeśli nie os.path.exists(args.target):
            podnieś SamplingScriptNotFoundError(args.target)

    # Check if live mode is requested
    jeśli args.live:
        _handle_live_run(args)
        zwróć

    # Build the command to run
    jeśli args.module:
        cmd = (sys.executable, "-m", args.target, *args.args)
    inaczej:
        cmd = (sys.executable, args.target, *args.args)

    # Run with synchronization
    spróbuj:
        process = _run_with_sync(cmd, suppress_output=Fałsz)
    wyjąwszy BłądWykonania jako e:
        sys.exit(f"Error: {e}")

    # Use PROFILING_MODE_ALL for gecko format
    mode = (
        PROFILING_MODE_ALL
        jeśli args.format == "gecko"
        inaczej _parse_mode(args.mode)
    )

    # Determine skip_idle based on mode
    skip_idle = _skip_idle_for_mode(mode)

    output_file = Nic
    jeśli args.format == "binary":
        output_file = args.outfile albo _generate_output_filename(args.format, process.pid)

    # Create the appropriate collector
    collector = _create_collector(
        args.format, args.sample_interval_usec, skip_idle, args.opcodes, mode,
        output_file=output_file,
        compression=pobierz_atrybut(args, 'compression', 'auto'),
        diff_baseline=args.diff_baseline,
        capture_config=_capture_config_from_args(args),
    )

    przy _get_child_monitor_context(args, process.pid):
        spróbuj:
            collector = sample(
                process.pid,
                collector,
                duration_sec=args.duration,
                all_threads=args.all_threads,
                realtime_stats=args.realtime_stats,
                mode=mode,
                async_aware=args.async_mode jeśli args.async_aware inaczej Nic,
                native=args.native,
                gc=args.gc,
                opcodes=args.opcodes,
                blocking=args.blocking,
            )
            _handle_output(collector, args, process.pid, mode)
        w_końcu:
            # Terminate the main subprocess - child profilers finish when their
            # target processes exit
            jeśli process.poll() jest Nic:
                process.terminate()
                spróbuj:
                    process.wait(timeout=_PROCESS_KILL_TIMEOUT_SEC)
                wyjąwszy subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


definiuj _handle_live_attach(args, pid):
    """Handle live mode for an existing process."""
    mode = _parse_mode(args.mode)

    # Determine skip_idle based on mode
    skip_idle = _skip_idle_for_mode(mode)

    # Create live collector with default settings
    collector = LiveStatsCollector(
        args.sample_interval_usec,
        skip_idle=skip_idle,
        sort_by="tottime",  # Default initial sort
        limit=20,  # Default limit
        pid=pid,
        mode=mode,
        opcodes=args.opcodes,
        async_aware=args.async_mode jeśli args.async_aware inaczej Nic,
    )

    # Sample in live mode
    sample_live(
        pid,
        collector,
        duration_sec=args.duration,
        all_threads=args.all_threads,
        realtime_stats=args.realtime_stats,
        mode=mode,
        async_aware=args.async_mode jeśli args.async_aware inaczej Nic,
        native=args.native,
        gc=args.gc,
        opcodes=args.opcodes,
        blocking=args.blocking,
    )


definiuj _handle_live_run(args):
    """Handle live mode for running a script/module."""
    # Build the command to run
    jeśli args.module:
        cmd = (sys.executable, "-m", args.target, *args.args)
    inaczej:
        cmd = (sys.executable, args.target, *args.args)

    # Run with synchronization, suppressing output for live mode
    spróbuj:
        process = _run_with_sync(cmd, suppress_output=Prawda)
    wyjąwszy BłądWykonania jako e:
        sys.exit(f"Error: {e}")

    mode = _parse_mode(args.mode)

    # Determine skip_idle based on mode
    skip_idle = _skip_idle_for_mode(mode)

    # Create live collector with default settings
    collector = LiveStatsCollector(
        args.sample_interval_usec,
        skip_idle=skip_idle,
        sort_by="tottime",  # Default initial sort
        limit=20,  # Default limit
        pid=process.pid,
        mode=mode,
        opcodes=args.opcodes,
        async_aware=args.async_mode jeśli args.async_aware inaczej Nic,
    )

    # Profile the subprocess in live mode
    spróbuj:
        sample_live(
            process.pid,
            collector,
            duration_sec=args.duration,
            all_threads=args.all_threads,
            realtime_stats=args.realtime_stats,
            mode=mode,
            async_aware=args.async_mode jeśli args.async_aware inaczej Nic,
            native=args.native,
            gc=args.gc,
            opcodes=args.opcodes,
            blocking=args.blocking,
        )
    w_końcu:
        # Clean up the subprocess and get any error output
        returncode = process.poll()
        jeśli returncode jest Nic:
            # Process still running - terminate it
            process.terminate()
            spróbuj:
                process.wait(timeout=_PROCESS_KILL_TIMEOUT_SEC)
            wyjąwszy subprocess.TimeoutExpired:
                process.kill()
        # Ensure process is fully terminated
        process.wait()
        # Read any stderr output (tracebacks, errors, etc.)
        jeśli process.stderr:
            przy process.stderr:
                spróbuj:
                    stderr = process.stderr.read()
                    jeśli stderr:
                        wyświetl(stderr.decode(), file=sys.stderr)
                wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
                    # Ignore errors if pipe is already closed
                    pomiń


definiuj _handle_replay(args):
    """Handle the 'replay' command - convert binary profile to another format."""
    jeśli nie os.path.exists(args.input_file):
        sys.exit(f"Error: Input file not found: {args.input_file}")

    _validate_replay_input_file(args.input_file)

    spróbuj:
        przy BinaryReader(args.input_file) jako reader:
            _replay_with_reader(args, reader)
    wyjąwszy (BłądSystemuOperacyjnego, BłądWartości) jako exc:
        sys.exit(f"Error: {exc}")


jeśli __name__ == "__main__":
    main()
