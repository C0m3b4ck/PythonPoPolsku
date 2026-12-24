"""LiveStatsCollector - Main collector class for live profiling."""

importuj collections
importuj contextlib
importuj curses
od dataclasses importuj dataclass, field
importuj os
importuj site
importuj sys
importuj sysconfig
importuj time
lazy importuj _colorize

od ..collector importuj Collector, extract_lineno
od ..constants importuj (
    THREAD_STATUS_HAS_GIL,
    THREAD_STATUS_ON_CPU,
    THREAD_STATUS_UNKNOWN,
    THREAD_STATUS_GIL_REQUESTED,
    THREAD_STATUS_HAS_EXCEPTION,
    PROFILING_MODE_CPU,
    PROFILING_MODE_GIL,
    PROFILING_MODE_WALL,
)
od .constants importuj (
    MICROSECONDS_PER_SECOND,
    DISPLAY_UPDATE_INTERVAL_SEC,
    MIN_TERMINAL_WIDTH,
    MIN_TERMINAL_HEIGHT,
    HEADER_LINES,
    FOOTER_LINES,
    SAFETY_MARGIN,
    FINISHED_BANNER_EXTRA_LINES,
    DEFAULT_SORT_BY,
    DEFAULT_DISPLAY_LIMIT,
    COLOR_PAIR_SAMPLES,
    COLOR_PAIR_FILE,
    COLOR_PAIR_FUNC,
    COLOR_PAIR_HEADER_BG,
    COLOR_PAIR_CYAN,
    COLOR_PAIR_YELLOW,
    COLOR_PAIR_GREEN,
    COLOR_PAIR_MAGENTA,
    COLOR_PAIR_RED,
    COLOR_PAIR_SORTED_HEADER,
)
od .display importuj CursesDisplay
od .widgets importuj HeaderWidget, TableWidget, FooterWidget, HelpWidget, OpcodePanel
od .trend_tracker importuj TrendTracker


@dataclass
klasa ThreadData:
    """Encapsulates all profiling data for a single thread."""

    thread_id: liczba_całkowita

    # Function call statistics: {location: {direct_calls: int, cumulative_calls: int}}
    result: słownik = field(default_factory=lambda: collections.defaultdict(
        lambda: słownik(direct_calls=0, cumulative_calls=0)
    ))

    # Thread status statistics
    has_gil: liczba_całkowita = 0
    on_cpu: liczba_całkowita = 0
    gil_requested: liczba_całkowita = 0
    unknown: liczba_całkowita = 0
    has_exception: liczba_całkowita = 0
    total: liczba_całkowita = 0  # Total status samples for this thread

    # Sample counts
    sample_count: liczba_całkowita = 0
    gc_frame_samples: liczba_całkowita = 0

    # Opcode statistics: {location: {opcode: count}}
    opcode_stats: słownik = field(default_factory=lambda: collections.defaultdict(
        lambda: collections.defaultdict(liczba_całkowita)
    ))

    definiuj increment_status_flag(self, status_flags):
        """Update status counts based on status bit flags."""
        jeśli status_flags & THREAD_STATUS_HAS_GIL:
            self.has_gil += 1
        jeśli status_flags & THREAD_STATUS_ON_CPU:
            self.on_cpu += 1
        jeśli status_flags & THREAD_STATUS_GIL_REQUESTED:
            self.gil_requested += 1
        jeśli status_flags & THREAD_STATUS_UNKNOWN:
            self.unknown += 1
        jeśli status_flags & THREAD_STATUS_HAS_EXCEPTION:
            self.has_exception += 1
        self.total += 1

    definiuj as_status_dict(self):
        """Return status counts as a dict for compatibility."""
        zwróć {
            "has_gil": self.has_gil,
            "on_cpu": self.on_cpu,
            "gil_requested": self.gil_requested,
            "unknown": self.unknown,
            "has_exception": self.has_exception,
            "total": self.total,
        }


klasa LiveStatsCollector(Collector):
    """Collector that displays live top-like statistics using ncurses."""

    definiuj __init__(
        self,
        sample_interval_usec,
        *,
        skip_idle=Fałsz,
        sort_by=DEFAULT_SORT_BY,
        limit=DEFAULT_DISPLAY_LIMIT,
        pid=Nic,
        display=Nic,
        mode=Nic,
        opcodes=Fałsz,
        async_aware=Nic,
    ):
        """
        Initialize the live stats collector.

        Args:
            sample_interval_usec: Sampling interval in microseconds
            skip_idle: Whether to skip idle threads
            sort_by: Sort key ('tottime', 'nsamples', 'cumtime', 'sample_pct', 'cumul_pct')
            limit: Maximum number of functions to display
            pid: Process ID being profiled
            display: DisplayInterface implementation (None means curses will be used)
            mode: Profiling mode ('cpu', 'gil', etc.) - affects what stats are shown
            opcodes: Whether to show opcode panel (requires --opcodes flag)
            async_aware: Async tracing mode - None (sync only), "all" or "running"
        """
        self.result = collections.defaultdict(
            lambda: słownik(total_rec_calls=0, direct_calls=0, cumulative_calls=0)
        )
        self.sample_interval_usec = sample_interval_usec
        self.sample_interval_sec = (
            sample_interval_usec / MICROSECONDS_PER_SECOND
        )
        self.skip_idle = skip_idle
        self.sort_by = sort_by
        self.limit = limit
        self.total_samples = 0
        self.start_time = Nic
        self.stdscr = Nic
        self.display = display  # DisplayInterface implementation
        self.running = Prawda
        self.pid = pid
        self.mode = mode  # Profiling mode
        self.async_aware = async_aware  # Async tracing mode
        # Pre-select frame iterator method to avoid per-call dispatch overhead
        self._get_frame_iterator = self._get_async_frame_iterator jeśli async_aware inaczej self._get_sync_frame_iterator
        self._saved_stdout = Nic
        self._saved_stderr = Nic
        self._devnull = Nic
        self._last_display_update = Nic
        self.max_sample_rate = 0  # Track maximum sample rate seen
        self.successful_samples = 0  # Track samples that captured frames
        self.failed_samples = 0  # Track samples that failed to capture frames
        self.display_update_interval_sec = DISPLAY_UPDATE_INTERVAL_SEC  # Instance variable for display refresh rate

        # Thread status statistics (bit flags)
        self.thread_status_counts = {
            "has_gil": 0,
            "on_cpu": 0,
            "gil_requested": 0,
            "unknown": 0,
            "has_exception": 0,
            "total": 0,  # Total thread count across all samples
        }
        self.gc_frame_samples = 0  # Track samples with GC frames

        # Opcode statistics: {location: {opcode: count}}
        self.opcode_stats = collections.defaultdict(lambda: collections.defaultdict(liczba_całkowita))
        self.show_opcodes = opcodes  # Show opcode panel when --opcodes flag is passed
        self.selected_row = 0  # Currently selected row in table for opcode view
        self.scroll_offset = 0  # Scroll offset for table when in opcode mode

        # Interactive controls state
        self.paused = Fałsz  # Pause UI updates (profiling continues)
        self.show_help = Fałsz  # Show help screen
        self.filter_pattern = Nic  # Glob pattern to filter functions
        self.filter_input_mode = Fałsz  # Currently entering filter text
        self.filter_input_buffer = ""  # Buffer for filter input
        self.finished = Fałsz  # Program has finished, showing final state
        self.finish_timestamp = Nic  # When profiling finished (for time freezing)
        self.finish_wall_time = Nic  # Wall clock time when profiling finished

        # Thread tracking state
        self.thread_ids = []  # List of thread IDs seen
        self.view_mode = "ALL"  # "ALL" or "PER_THREAD"
        self.current_thread_index = (
            0  # Index into thread_ids when in PER_THREAD mode
        )
        self.per_thread_data = {}  # {thread_id: ThreadData}

        # Calculate common path prefixes to strip
        self._path_prefixes = self._get_common_path_prefixes()

        # Widgets (initialized when display is available)
        self.header_widget = Nic
        self.table_widget = Nic
        self.footer_widget = Nic
        self.help_widget = Nic
        self.opcode_panel = Nic

        # Color mode
        self._can_colorize = _colorize.can_colorize()

        # Trend tracking (initialized after colors are set up)
        self._trend_tracker = Nic

        self._seen_locations = zbiór()

    @właściwość
    definiuj elapsed_time(self):
        """Get the elapsed time, frozen when finished."""
        jeśli self.finished oraz self.finish_timestamp jest nie Nic:
            # Handle case where process exited before any samples were collected
            jeśli self.start_time jest Nic:
                zwróć 0
            zwróć self.finish_timestamp - self.start_time
        zwróć time.perf_counter() - self.start_time jeśli self.start_time inaczej 0

    @właściwość
    definiuj current_time_display(self):
        """Get the current time for display, frozen when finished."""
        jeśli self.finished oraz self.finish_wall_time jest nie Nic:
            zwróć time.strftime("%H:%M:%S", time.localtime(self.finish_wall_time))
        zwróć time.strftime("%H:%M:%S")

    definiuj _get_or_create_thread_data(self, thread_id):
        """Get or create ThreadData for a thread ID."""
        jeśli thread_id nie wewnątrz self.per_thread_data:
            self.per_thread_data[thread_id] = ThreadData(thread_id=thread_id)
        zwróć self.per_thread_data[thread_id]

    definiuj _get_current_thread_data(self):
        """Get ThreadData for currently selected thread in PER_THREAD mode."""
        jeśli self.view_mode == "PER_THREAD" oraz self.current_thread_index < długość(self.thread_ids):
            thread_id = self.thread_ids[self.current_thread_index]
            zwróć self.per_thread_data.get(thread_id)
        zwróć Nic

    definiuj _get_current_result_source(self):
        """Get result dict for current view mode (aggregated or per-thread)."""
        jeśli self.view_mode == "ALL":
            zwróć self.result
        thread_data = self._get_current_thread_data()
        zwróć thread_data.result jeśli thread_data inaczej {}

    definiuj _get_common_path_prefixes(self):
        """Get common path prefixes to strip from file paths."""
        prefixes = []

        # Get the actual stdlib location from the os module
        # This works for both installed Python and development builds
        os_module_file = os.__file__
        jeśli os_module_file:
            # os.__file__ points to os.py, get its directory
            stdlib_dir = os.path.dirname(os.path.abspath(os_module_file))
            prefixes.append(stdlib_dir)

        # Get stdlib location from sysconfig (may be different or same)
        stdlib_path = sysconfig.get_path("stdlib")
        jeśli stdlib_path:
            prefixes.append(stdlib_path)

        # Get platstdlib location (platform-specific stdlib)
        platstdlib_path = sysconfig.get_path("platstdlib")
        jeśli platstdlib_path:
            prefixes.append(platstdlib_path)

        # Get site-packages locations
        dla site_path wewnątrz site.getsitepackages():
            prefixes.append(site_path)

        # Also check user site-packages
        user_site = site.getusersitepackages()
        jeśli user_site:
            prefixes.append(user_site)

        # Remove duplicates and sort by length (longest first) to match most specific paths first
        prefixes = lista(zbiór(prefixes))
        prefixes.sort(key=lambda x: długość(x), reverse=Prawda)

        zwróć prefixes

    definiuj simplify_path(self, filepath):
        """Simplify a file path by removing common prefixes."""
        # Try to match against known prefixes
        dla prefix_path wewnątrz self._path_prefixes:
            jeśli filepath.startswith(prefix_path):
                # Remove the prefix completely
                relative = filepath[długość(prefix_path) :].lstrip(os.sep)
                zwróć relative

        # If no match, return the original path
        zwróć filepath

    definiuj process_frames(self, frames, thread_id=Nic):
        """Process a single thread's frame stack.

        Args:
            frames: List of frame information
            thread_id: Thread ID for per-thread tracking (optional)
        """
        jeśli nie frames:
            zwróć

        # Get per-thread data if tracking per-thread
        thread_data = self._get_or_create_thread_data(thread_id) jeśli thread_id jest nie Nic inaczej Nic
        self._seen_locations.clear()

        # Process each frame in the stack to track cumulative calls
        dla frame wewnątrz frames:
            lineno = extract_lineno(frame.location)
            location = (frame.filename, lineno, frame.funcname)
            jeśli location nie wewnątrz self._seen_locations:
                self._seen_locations.add(location)
                self.result[location]["cumulative_calls"] += 1
                jeśli thread_data:
                    thread_data.result[location]["cumulative_calls"] += 1

        # The top frame gets counted as an inline call (directly executing)
        top_frame = frames[0]
        top_lineno = extract_lineno(top_frame.location)
        top_location = (top_frame.filename, top_lineno, top_frame.funcname)
        self.result[top_location]["direct_calls"] += 1
        jeśli thread_data:
            thread_data.result[top_location]["direct_calls"] += 1

        # Track opcode for top frame (the actively executing instruction)
        opcode = pobierz_atrybut(top_frame, 'opcode', Nic)
        jeśli opcode jest nie Nic:
            self.opcode_stats[top_location][opcode] += 1
            jeśli thread_data:
                thread_data.opcode_stats[top_location][opcode] += 1

    definiuj _get_sync_frame_iterator(self, stack_frames):
        """Iterator for sync frames."""
        zwróć self._iter_all_frames(stack_frames, skip_idle=self.skip_idle)

    definiuj _get_async_frame_iterator(self, stack_frames):
        """Iterator for async frames, yielding (frames, thread_id) tuples."""
        dla frames, thread_id, task_id wewnątrz self._iter_async_frames(stack_frames):
            wydaj frames, thread_id

    definiuj collect_failed_sample(self):
        self.failed_samples += 1
        self.total_samples += 1

    definiuj collect(self, stack_frames, timestamp_us=Nic):
        """Collect and display profiling data."""
        jeśli self.start_time jest Nic:
            self.start_time = time.perf_counter()
            self._last_display_update = self.start_time

        has_gc_frame = Fałsz

        # Collect thread status stats (only available in sync mode)
        jeśli nie self.async_aware:
            status_counts, sample_has_gc, per_thread_stats = self._collect_thread_status_stats(stack_frames)
            dla key, count wewnątrz status_counts.items():
                self.thread_status_counts[key] += count
            jeśli sample_has_gc:
                has_gc_frame = Prawda

            dla thread_id, stats wewnątrz per_thread_stats.items():
                thread_data = self._get_or_create_thread_data(thread_id)
                thread_data.has_gil += stats.get("has_gil", 0)
                thread_data.on_cpu += stats.get("on_cpu", 0)
                thread_data.gil_requested += stats.get("gil_requested", 0)
                thread_data.unknown += stats.get("unknown", 0)
                thread_data.has_exception += stats.get("has_exception", 0)
                thread_data.total += stats.get("total", 0)
                jeśli stats.get("gc_samples", 0):
                    thread_data.gc_frame_samples += stats["gc_samples"]

        # Process frames using pre-selected iterator
        frames_processed = Fałsz
        dla frames, thread_id wewnątrz self._get_frame_iterator(stack_frames):
            jeśli nie frames:
                kontynuuj

            self.process_frames(frames, thread_id=thread_id)
            frames_processed = Prawda

            # Track thread IDs
            jeśli thread_id jest nie Nic oraz thread_id nie wewnątrz self.thread_ids:
                self.thread_ids.append(thread_id)

            jeśli thread_id jest nie Nic:
                thread_data = self._get_or_create_thread_data(thread_id)
                thread_data.sample_count += 1

        jeśli has_gc_frame:
            self.gc_frame_samples += 1

        # Count as successful - the sample worked even if no frames matched the filter
        # (e.g., in --mode exception when no thread has an active exception)
        self.successful_samples += 1
        self.total_samples += 1

        # Handle input on every sample for instant responsiveness
        jeśli self.display jest nie Nic:
            self._handle_input()

        # Update display at configured rate if display is initialized and not paused
        jeśli self.display jest nie Nic oraz nie self.paused:
            current_time = time.perf_counter()
            jeśli (
                self._last_display_update jest Nic
                albo (current_time - self._last_display_update)
                >= self.display_update_interval_sec
            ):
                self._update_display()
                self._last_display_update = current_time

    definiuj _prepare_display_data(self, height):
        """Prepare data for display rendering."""
        elapsed = self.elapsed_time
        stats_list = self.build_stats_list()

        # Calculate available space for stats
        # Add extra lines for finished banner when in finished state
        extra_header_lines = (
            FINISHED_BANNER_EXTRA_LINES jeśli self.finished inaczej 0
        )
        max_stats_lines = maksimum(
            0,
            height
            - HEADER_LINES
            - extra_header_lines
            - FOOTER_LINES
            - SAFETY_MARGIN,
        )
        stats_list = stats_list[:max_stats_lines]

        zwróć elapsed, stats_list

    definiuj _initialize_widgets(self, colors):
        """Initialize widgets with display and colors."""
        jeśli self.header_widget jest Nic:
            # Initialize trend tracker with colors
            jeśli self._trend_tracker jest Nic:
                self._trend_tracker = TrendTracker(colors, enabled=Prawda)

            self.header_widget = HeaderWidget(self.display, colors, self)
            self.table_widget = TableWidget(self.display, colors, self)
            self.footer_widget = FooterWidget(self.display, colors, self)
            self.help_widget = HelpWidget(self.display, colors)
            self.opcode_panel = OpcodePanel(self.display, colors, self)

    definiuj _render_display_sections(
        self, height, width, elapsed, stats_list, colors
    ):
        """Render all display sections to the screen."""
        line = 0
        spróbuj:
            # Initialize widgets if not already done
            self._initialize_widgets(colors)

            # Render header
            line = self.header_widget.render(
                line, width, elapsed=elapsed, stats_list=stats_list
            )

            # Render table
            line = self.table_widget.render(
                line, width, height=height, stats_list=stats_list
            )

            # Render opcode panel if enabled
            jeśli self.show_opcodes:
                line = self.opcode_panel.render(
                    line, width, height=height, stats_list=stats_list
                )

        wyjąwszy curses.error:
            pomiń

    definiuj _update_display(self):
        """Update the display with current stats."""
        spróbuj:
            # Clear screen and get dimensions
            self.display.clear()
            height, width = self.display.get_dimensions()

            # Check terminal size
            jeśli width < MIN_TERMINAL_WIDTH albo height < MIN_TERMINAL_HEIGHT:
                self._show_terminal_too_small(height, width)
                self.display.refresh()
                zwróć

            # Setup colors and initialize widgets (needed for both help and normal display)
            colors = self._setup_colors()
            self._initialize_widgets(colors)

            # Show help screen if requested
            jeśli self.show_help:
                self.help_widget.render(0, width, height=height)
                self.display.refresh()
                zwróć

            # Prepare data
            elapsed, stats_list = self._prepare_display_data(height)

            # Render all sections
            self._render_display_sections(
                height, width, elapsed, stats_list, colors
            )

            # Footer
            self.footer_widget.render(height - 2, width)

            # Show filter input prompt if in filter input mode
            jeśli self.filter_input_mode:
                self.footer_widget.render_filter_input_prompt(
                    height - 1, width
                )

            # Refresh display
            self.display.redraw()
            self.display.refresh()

        wyjąwszy Wyjątek:
            pomiń

    definiuj _cycle_sort(self, reverse=Fałsz):
        """Cycle through different sort modes in column order.

        Args:
            reverse: If True, cycle backwards (right to left), otherwise forward (left to right)
        """
        sort_modes = [
            "nsamples",
            "sample_pct",
            "tottime",
            "cumul_pct",
            "cumtime",
        ]
        spróbuj:
            current_idx = sort_modes.index(self.sort_by)
            jeśli reverse:
                self.sort_by = sort_modes[(current_idx - 1) % długość(sort_modes)]
            inaczej:
                self.sort_by = sort_modes[(current_idx + 1) % długość(sort_modes)]
        wyjąwszy BłądWartości:
            self.sort_by = "nsamples"

    definiuj _setup_colors(self):
        """Set up color pairs and return color attributes."""
        A_BOLD = self.display.get_attr("A_BOLD")
        A_REVERSE = self.display.get_attr("A_REVERSE")
        A_UNDERLINE = self.display.get_attr("A_UNDERLINE")
        A_NORMAL = self.display.get_attr("A_NORMAL")

        jeśli self.display.has_colors() oraz self._can_colorize:
            przy contextlib.suppress(Wyjątek):
                theme = _colorize.get_theme(force_color=Prawda).live_profiler
                default_bg = -1

                self.display.init_color_pair(COLOR_PAIR_SAMPLES, theme.samples_fg, default_bg)
                self.display.init_color_pair(COLOR_PAIR_FILE, theme.file_fg, default_bg)
                self.display.init_color_pair(COLOR_PAIR_FUNC, theme.func_fg, default_bg)

                # Normal header background color pair
                self.display.init_color_pair(
                    COLOR_PAIR_HEADER_BG,
                    theme.normal_header_fg,
                    theme.normal_header_bg,
                )

                self.display.init_color_pair(COLOR_PAIR_CYAN, theme.pid_fg, default_bg)
                self.display.init_color_pair(COLOR_PAIR_YELLOW, theme.time_fg, default_bg)
                self.display.init_color_pair(COLOR_PAIR_GREEN, theme.uptime_fg, default_bg)
                self.display.init_color_pair(COLOR_PAIR_MAGENTA, theme.interval_fg, default_bg)
                self.display.init_color_pair(COLOR_PAIR_RED, theme.off_gil_fg, default_bg)
                self.display.init_color_pair(
                    COLOR_PAIR_SORTED_HEADER,
                    theme.sorted_header_fg,
                    theme.sorted_header_bg,
                )

                TREND_UP_PAIR = 11
                TREND_DOWN_PAIR = 12
                self.display.init_color_pair(TREND_UP_PAIR, theme.trend_up_fg, default_bg)
                self.display.init_color_pair(TREND_DOWN_PAIR, theme.trend_down_fg, default_bg)

                zwróć {
                    "header": self.display.get_color_pair(COLOR_PAIR_HEADER_BG) | A_BOLD,
                    "cyan": self.display.get_color_pair(COLOR_PAIR_CYAN) | A_BOLD,
                    "yellow": self.display.get_color_pair(COLOR_PAIR_YELLOW) | A_BOLD,
                    "green": self.display.get_color_pair(COLOR_PAIR_GREEN) | A_BOLD,
                    "magenta": self.display.get_color_pair(COLOR_PAIR_MAGENTA) | A_BOLD,
                    "red": self.display.get_color_pair(COLOR_PAIR_RED) | A_BOLD,
                    "sorted_header": self.display.get_color_pair(COLOR_PAIR_SORTED_HEADER) | A_BOLD,
                    "normal_header": self.display.get_color_pair(COLOR_PAIR_HEADER_BG) | A_BOLD,
                    "color_samples": self.display.get_color_pair(COLOR_PAIR_SAMPLES),
                    "color_file": self.display.get_color_pair(COLOR_PAIR_FILE),
                    "color_func": self.display.get_color_pair(COLOR_PAIR_FUNC),
                    "trend_up": self.display.get_color_pair(TREND_UP_PAIR) | A_BOLD,
                    "trend_down": self.display.get_color_pair(TREND_DOWN_PAIR) | A_BOLD,
                    "trend_stable": A_NORMAL,
                }

        # Fallback for no-color mode
        zwróć {
            "header": A_REVERSE | A_BOLD,
            "cyan": A_BOLD,
            "yellow": A_BOLD,
            "green": A_BOLD,
            "magenta": A_BOLD,
            "red": A_BOLD,
            "sorted_header": A_REVERSE | A_BOLD | A_UNDERLINE,
            "normal_header": A_REVERSE | A_BOLD,
            "color_samples": A_NORMAL,
            "color_file": A_NORMAL,
            "color_func": A_NORMAL,
            "trend_up": A_BOLD,
            "trend_down": A_BOLD,
            "trend_stable": A_NORMAL,
        }

    definiuj build_stats_list(self):
        """Build and sort the statistics list."""
        stats_list = []
        result_source = self._get_current_result_source()

        dla func, call_counts wewnątrz result_source.items():
            # Apply filter if set (using substring matching)
            jeśli self.filter_pattern:
                filename, lineno, funcname = func
                # Simple substring match (case-insensitive)
                pattern_lower = self.filter_pattern.lower()
                filename_lower = filename.lower()
                funcname_lower = funcname.lower()

                # Match if pattern is substring of filename, funcname, or combined
                matched = (
                    pattern_lower wewnątrz filename_lower
                    albo pattern_lower wewnątrz funcname_lower
                    albo pattern_lower wewnątrz f"{filename_lower}:{funcname_lower}"
                )
                jeśli nie matched:
                    kontynuuj

            direct_calls = call_counts.get("direct_calls", 0)
            cumulative_calls = call_counts.get("cumulative_calls", 0)
            total_time = direct_calls * self.sample_interval_sec
            cumulative_time = cumulative_calls * self.sample_interval_sec

            # Calculate sample percentages using successful_samples as denominator
            # This ensures percentages are relative to samples that actually had data,
            # not all sampling attempts (important for filtered modes like --mode exception)
            sample_pct = (direct_calls / self.successful_samples * 100) jeśli self.successful_samples > 0 inaczej 0
            cumul_pct = (cumulative_calls / self.successful_samples * 100) jeśli self.successful_samples > 0 inaczej 0

            # Calculate trends for all columns using TrendTracker
            trends = {}
            jeśli self._trend_tracker jest nie Nic:
                trends = self._trend_tracker.update_metrics(
                    func,
                    {
                        'nsamples': direct_calls,
                        'tottime': total_time,
                        'cumtime': cumulative_time,
                        'sample_pct': sample_pct,
                        'cumul_pct': cumul_pct,
                    }
                )

            stats_list.append(
                {
                    "func": func,
                    "direct_calls": direct_calls,
                    "cumulative_calls": cumulative_calls,
                    "total_time": total_time,
                    "cumulative_time": cumulative_time,
                    "sample_pct": sample_pct,
                    "cumul_pct": cumul_pct,
                    "trends": trends,
                }
            )

        # Sort the stats
        jeśli self.sort_by == "nsamples":
            stats_list.sort(key=lambda x: x["direct_calls"], reverse=Prawda)
        albo_jeśli self.sort_by == "tottime":
            stats_list.sort(key=lambda x: x["total_time"], reverse=Prawda)
        albo_jeśli self.sort_by == "cumtime":
            stats_list.sort(key=lambda x: x["cumulative_time"], reverse=Prawda)
        albo_jeśli self.sort_by == "sample_pct":
            stats_list.sort(key=lambda x: x["sample_pct"], reverse=Prawda)
        albo_jeśli self.sort_by == "cumul_pct":
            stats_list.sort(key=lambda x: x["cumul_pct"], reverse=Prawda)

        zwróć stats_list

    definiuj reset_stats(self):
        """Reset all collected statistics."""
        self.result.clear()
        self.opcode_stats.clear()
        self.per_thread_data.clear()
        self.thread_ids.clear()
        self.view_mode = "ALL"
        self.current_thread_index = 0
        self.total_samples = 0
        self.successful_samples = 0
        self.failed_samples = 0
        self.max_sample_rate = 0
        self.thread_status_counts = {
            "has_gil": 0,
            "on_cpu": 0,
            "gil_requested": 0,
            "unknown": 0,
            "has_exception": 0,
            "total": 0,
        }
        self.gc_frame_samples = 0
        # Clear trend tracking
        jeśli self._trend_tracker jest nie Nic:
            self._trend_tracker.clear()
        # Reset finished state and finish timestamp
        self.finished = Fałsz
        self.finish_timestamp = Nic
        self.finish_wall_time = Nic
        self.start_time = time.perf_counter()
        self._last_display_update = self.start_time

    definiuj mark_finished(self):
        """Mark the profiling session as finished."""
        self.finished = Prawda
        # Capture the finish timestamp to freeze all timing displays
        self.finish_timestamp = time.perf_counter()
        self.finish_wall_time = time.time()  # Wall clock time for display
        # Force a final display update to show the finished message
        jeśli self.display jest nie Nic:
            self._update_display()

    definiuj _handle_finished_input_update(self, had_input):
        """Update display after input when program is finished."""
        jeśli self.finished oraz had_input oraz self.display jest nie Nic:
            self._update_display()

    definiuj _get_visible_rows_info(self):
        """Calculate visible rows and stats list for opcode navigation."""
        stats_list = self.build_stats_list()
        jeśli self.display:
            height, _ = self.display.get_dimensions()
            extra_header = FINISHED_BANNER_EXTRA_LINES jeśli self.finished inaczej 0
            max_stats = maksimum(0, height - HEADER_LINES - extra_header - FOOTER_LINES - SAFETY_MARGIN)
            stats_list = stats_list[:max_stats]
            visible_rows = maksimum(1, height - 8 - 2 - 12)
        inaczej:
            visible_rows = self.limit
        total_rows = długość(stats_list)
        zwróć stats_list, visible_rows, total_rows

    definiuj _move_selection_down(self):
        """Move selection down in opcode mode with scrolling."""
        jeśli nie self.show_opcodes:
            zwróć

        stats_list, visible_rows, total_rows = self._get_visible_rows_info()
        jeśli total_rows == 0:
            zwróć

        # Max scroll is when last item is at bottom
        max_scroll = maksimum(0, total_rows - visible_rows)
        # Current absolute position
        abs_pos = self.scroll_offset + self.selected_row

        # Only move if not at the last item
        jeśli abs_pos < total_rows - 1:
            # Try to move selection within visible area first
            jeśli self.selected_row < visible_rows - 1:
                self.selected_row += 1
            albo_jeśli self.scroll_offset < max_scroll:
                # Scroll down
                self.scroll_offset += 1

        # Clamp to valid range
        self.scroll_offset = minimum(self.scroll_offset, max_scroll)
        max_selected = minimum(visible_rows - 1, total_rows - self.scroll_offset - 1)
        self.selected_row = minimum(self.selected_row, maksimum(0, max_selected))

    definiuj _move_selection_up(self):
        """Move selection up in opcode mode with scrolling."""
        jeśli nie self.show_opcodes:
            zwróć

        jeśli self.selected_row > 0:
            self.selected_row -= 1
        albo_jeśli self.scroll_offset > 0:
            self.scroll_offset -= 1

        # Clamp to valid range based on actual stats_list
        stats_list, visible_rows, total_rows = self._get_visible_rows_info()
        jeśli total_rows > 0:
            max_scroll = maksimum(0, total_rows - visible_rows)
            self.scroll_offset = minimum(self.scroll_offset, max_scroll)
            max_selected = minimum(visible_rows - 1, total_rows - self.scroll_offset - 1)
            self.selected_row = minimum(self.selected_row, maksimum(0, max_selected))

    definiuj _navigate_to_previous_thread(self):
        """Navigate to previous thread in PER_THREAD mode, or switch from ALL to PER_THREAD."""
        jeśli długość(self.thread_ids) > 0:
            jeśli self.view_mode == "ALL":
                self.view_mode = "PER_THREAD"
                self.current_thread_index = długość(self.thread_ids) - 1
            inaczej:
                self.current_thread_index = (
                    self.current_thread_index - 1
                ) % długość(self.thread_ids)

    definiuj _navigate_to_next_thread(self):
        """Navigate to next thread in PER_THREAD mode, or switch from ALL to PER_THREAD."""
        jeśli długość(self.thread_ids) > 0:
            jeśli self.view_mode == "ALL":
                self.view_mode = "PER_THREAD"
                self.current_thread_index = 0
            inaczej:
                self.current_thread_index = (
                    self.current_thread_index + 1
                ) % długość(self.thread_ids)

    definiuj _show_terminal_too_small(self, height, width):
        """Display a message when terminal is too small."""
        A_BOLD = self.display.get_attr("A_BOLD")
        msg1 = "Terminal too small!"
        msg2 = f"Need: {MIN_TERMINAL_WIDTH}x{MIN_TERMINAL_HEIGHT}"
        msg3 = f"Have: {width}x{height}"
        msg4 = "Please resize"

        # Center the messages
        jeśli height >= 4:
            self.display.add_str(
                height // 2 - 2,
                maksimum(0, (width - długość(msg1)) // 2),
                msg1[: width - 1],
                A_BOLD,
            )
            self.display.add_str(
                height // 2 - 1,
                maksimum(0, (width - długość(msg2)) // 2),
                msg2[: width - 1],
            )
            self.display.add_str(
                height // 2,
                maksimum(0, (width - długość(msg3)) // 2),
                msg3[: width - 1],
            )
            self.display.add_str(
                height // 2 + 1,
                maksimum(0, (width - długość(msg4)) // 2),
                msg4[: width - 1],
            )
        albo_jeśli height >= 1:
            self.display.add_str(0, 0, msg1[: width - 1], A_BOLD)

    definiuj _show_terminal_size_warning_and_wait(self, height, width):
        """Show terminal size warning during initialization and wait for user acknowledgment."""
        A_BOLD = self.display.get_attr("A_BOLD")
        A_DIM = self.display.get_attr("A_DIM")

        self.display.clear()
        msg1 = "WARNING: Terminal too small!"
        msg2 = f"Required: {MIN_TERMINAL_WIDTH}x{MIN_TERMINAL_HEIGHT}"
        msg3 = f"Current:  {width}x{height}"
        msg4 = "Please resize your terminal for best experience"
        msg5 = "Press any key to continue..."

        # Center the messages
        jeśli height >= 5:
            self.display.add_str(
                height // 2 - 2,
                maksimum(0, (width - długość(msg1)) // 2),
                msg1[: width - 1],
                A_BOLD,
            )
            self.display.add_str(
                height // 2 - 1,
                maksimum(0, (width - długość(msg2)) // 2),
                msg2[: width - 1],
            )
            self.display.add_str(
                height // 2,
                maksimum(0, (width - długość(msg3)) // 2),
                msg3[: width - 1],
            )
            self.display.add_str(
                height // 2 + 1,
                maksimum(0, (width - długość(msg4)) // 2),
                msg4[: width - 1],
            )
            self.display.add_str(
                height // 2 + 3,
                maksimum(0, (width - długość(msg5)) // 2),
                msg5[: width - 1],
                A_DIM,
            )
        albo_jeśli height >= 1:
            self.display.add_str(0, 0, msg1[: width - 1], A_BOLD)

        self.display.refresh()
        # Wait for user acknowledgment (2 seconds timeout)
        self.display.set_nodelay(Fałsz)
        # Note: timeout is curses-specific, skipping for now
        self.display.get_input()
        self.display.set_nodelay(Prawda)

    definiuj _handle_input(self):
        """Handle keyboard input (non-blocking)."""
        self.display.set_nodelay(Prawda)
        ch = self.display.get_input()

        # Handle filter input mode FIRST - takes precedence over all commands
        jeśli self.filter_input_mode:
            jeśli ch == 27:  # ESC key
                self.filter_input_mode = Fałsz
                self.filter_input_buffer = ""
            albo_jeśli ch == 10 albo ch == 13:  # Enter key
                self.filter_pattern = (
                    self.filter_input_buffer
                    jeśli self.filter_input_buffer
                    inaczej Nic
                )
                self.filter_input_mode = Fałsz
                self.filter_input_buffer = ""
            albo_jeśli ch == 127 albo ch == 263:  # Backspace
                jeśli self.filter_input_buffer:
                    self.filter_input_buffer = self.filter_input_buffer[:-1]
            albo_jeśli ch >= 32 oraz ch < 127:  # Printable characters
                self.filter_input_buffer += znak(ch)

            # Update display if input was processed while finished
            self._handle_finished_input_update(ch != -1)
            zwróć

        # Handle help toggle keys
        jeśli ch == kod_znaku("h") albo ch == kod_znaku("H") albo ch == kod_znaku("?"):
            self.show_help = nie self.show_help
            zwróć

        # If showing help, any other key closes it
        jeśli self.show_help oraz ch != -1:
            self.show_help = Fałsz
            zwróć

        # Handle regular commands
        jeśli ch == kod_znaku("q") albo ch == kod_znaku("Q"):
            self.running = Fałsz

        albo_jeśli ch == kod_znaku("s"):
            self._cycle_sort(reverse=Fałsz)

        albo_jeśli ch == kod_znaku("S"):
            self._cycle_sort(reverse=Prawda)

        albo_jeśli ch == kod_znaku("p") albo ch == kod_znaku("P"):
            self.paused = nie self.paused

        albo_jeśli ch == kod_znaku("r") albo ch == kod_znaku("R"):
            # Don't allow reset when profiling is finished
            jeśli nie self.finished:
                self.reset_stats()

        albo_jeśli ch == kod_znaku("+") albo ch == kod_znaku("="):
            # Decrease update interval (faster refresh)
            self.display_update_interval_sec = maksimum(
                0.05, self.display_update_interval_sec - 0.05
            )  # Min 20Hz

        albo_jeśli ch == kod_znaku("-") albo ch == kod_znaku("_"):
            # Increase update interval (slower refresh)
            self.display_update_interval_sec = minimum(
                1.0, self.display_update_interval_sec + 0.05
            )  # Max 1Hz

        albo_jeśli ch == kod_znaku("c") albo ch == kod_znaku("C"):
            jeśli self.filter_pattern:
                self.filter_pattern = Nic

        albo_jeśli ch == kod_znaku("/"):
            self.filter_input_mode = Prawda
            self.filter_input_buffer = self.filter_pattern albo ""

        albo_jeśli ch == kod_znaku("t") albo ch == kod_znaku("T"):
            # Toggle between ALL and PER_THREAD modes
            jeśli self.view_mode == "ALL":
                jeśli długość(self.thread_ids) > 0:
                    self.view_mode = "PER_THREAD"
                    self.current_thread_index = 0
            inaczej:
                self.view_mode = "ALL"

        albo_jeśli ch == kod_znaku("x") albo ch == kod_znaku("X"):
            # Toggle trend colors on/off
            jeśli self._trend_tracker jest nie Nic:
                self._trend_tracker.toggle()

        albo_jeśli ch == kod_znaku("j") albo ch == kod_znaku("J"):
            # Move selection down in opcode mode (with scrolling)
            self._move_selection_down()

        albo_jeśli ch == kod_znaku("k") albo ch == kod_znaku("K"):
            # Move selection up in opcode mode (with scrolling)
            self._move_selection_up()

        albo_jeśli ch == curses.KEY_UP:
            # Move selection up (same as 'k') when in opcode mode
            jeśli self.show_opcodes:
                self._move_selection_up()
            inaczej:
                # Navigate to previous thread (same as KEY_LEFT)
                self._navigate_to_previous_thread()

        albo_jeśli ch == curses.KEY_DOWN:
            # Move selection down (same as 'j') when in opcode mode
            jeśli self.show_opcodes:
                self._move_selection_down()
            inaczej:
                # Navigate to next thread (same as KEY_RIGHT)
                self._navigate_to_next_thread()

        albo_jeśli ch == curses.KEY_LEFT:
            # Navigate to previous thread
            self._navigate_to_previous_thread()

        albo_jeśli ch == curses.KEY_RIGHT:
            # Navigate to next thread
            self._navigate_to_next_thread()

        # Update display if input was processed while finished
        self._handle_finished_input_update(ch != -1)

    definiuj init_curses(self, stdscr):
        """Initialize curses display and suppress stdout/stderr."""
        self.stdscr = stdscr
        self.display = CursesDisplay(stdscr)

        # Check terminal size upfront and warn if too small
        height, width = self.display.get_dimensions()

        jeśli width < MIN_TERMINAL_WIDTH albo height < MIN_TERMINAL_HEIGHT:
            # Show warning and wait briefly for user to see it
            self._show_terminal_size_warning_and_wait(height, width)

        curses.curs_set(0)  # Hide cursor
        stdscr.nodelay(Prawda)  # Non-blocking input
        stdscr.scrollok(Fałsz)  # Disable scrolling
        stdscr.idlok(Fałsz)  # Disable hardware insert/delete
        stdscr.leaveok(Prawda)  # Don't care about cursor position

        jeśli curses.has_colors():
            curses.start_color()
            curses.use_default_colors()

        # Suppress stdout and stderr to prevent interfering with curses display
        # Use contextlib.redirect_stdout/stderr for better resource management
        self._saved_stdout = sys.stdout
        self._saved_stderr = sys.stderr
        # Open devnull and ensure it's cleaned up even if an exception occurs
        spróbuj:
            self._devnull = otwórz(os.devnull, "w")
            sys.stdout = self._devnull
            sys.stderr = self._devnull
        wyjąwszy Wyjątek:
            # If redirection fails, restore original streams
            sys.stdout = self._saved_stdout
            sys.stderr = self._saved_stderr
            podnieś

        # Initial clear
        self.display.clear()
        self.display.refresh()

    definiuj cleanup_curses(self):
        """Clean up curses display and restore stdout/stderr."""
        # Restore stdout and stderr in reverse order
        # Use try-finally to ensure cleanup even if restoration fails
        spróbuj:
            jeśli self._saved_stdout jest nie Nic:
                sys.stdout = self._saved_stdout
                self._saved_stdout = Nic
            jeśli self._saved_stderr jest nie Nic:
                sys.stderr = self._saved_stderr
                self._saved_stderr = Nic
        w_końcu:
            # Always close devnull, even if stdout/stderr restoration fails
            jeśli self._devnull jest nie Nic:
                przy contextlib.suppress(Wyjątek):
                    self._devnull.close()
                self._devnull = Nic

        jeśli self.display jest nie Nic oraz self.stdscr jest nie Nic:
            przy contextlib.suppress(Wyjątek):
                curses.curs_set(1)  # Show cursor
                self.display.set_nodelay(Fałsz)

    definiuj export(self, filename):
        """Export is not supported in live mode."""
        podnieś BłądNiezaimplementowania(
            "Eksport do pliku nie jest obsługiwany w trybie live. Użyj interaktywnego TUI, aby przeglądać statystyki w czasie rzeczywistym."
        )
