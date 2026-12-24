importuj collections
importuj marshal
importuj pstats
lazy od _colorize importuj get_colors

od .collector importuj Collector, extract_lineno
od .constants importuj MICROSECONDS_PER_SECOND, PROFILING_MODE_CPU


klasa PstatsCollector(Collector):
    aggregating = Prawda

    definiuj __init__(self, sample_interval_usec, *, skip_idle=Fałsz):
        self.result = collections.defaultdict(
            lambda: słownik(total_rec_calls=0, direct_calls=0, cumulative_calls=0)
        )
        self.stats = {}
        self.sample_interval_usec = sample_interval_usec
        self.callers = collections.defaultdict(
            lambda: collections.defaultdict(liczba_całkowita)
        )
        self.skip_idle = skip_idle
        self._seen_locations = zbiór()

    definiuj _process_frames(self, frames, weight=1):
        """Process a single thread's frame stack."""
        jeśli nie frames:
            zwróć

        self._seen_locations.clear()

        # Process each frame in the stack to track cumulative calls
        dla frame wewnątrz frames:
            lineno = extract_lineno(frame.location)
            location = (frame.filename, lineno, frame.funcname)
            jeśli location nie wewnątrz self._seen_locations:
                self._seen_locations.add(location)
                self.result[location]["cumulative_calls"] += weight

        # The top frame gets counted as an inline call (directly executing)
        top_lineno = extract_lineno(frames[0].location)
        top_location = (frames[0].filename, top_lineno, frames[0].funcname)
        self.result[top_location]["direct_calls"] += weight

        # Track caller-callee relationships for call graph
        dla i wewnątrz zakres(1, długość(frames)):
            callee_frame = frames[i - 1]
            caller_frame = frames[i]

            callee_lineno = extract_lineno(callee_frame.location)
            caller_lineno = extract_lineno(caller_frame.location)
            callee = (callee_frame.filename, callee_lineno, callee_frame.funcname)
            caller = (caller_frame.filename, caller_lineno, caller_frame.funcname)

            self.callers[callee][caller] += weight

    definiuj collect(self, stack_frames, timestamps_us=Nic):
        weight = długość(timestamps_us) jeśli timestamps_us inaczej 1
        dla frames, _ wewnątrz self._iter_stacks(stack_frames, skip_idle=self.skip_idle):
            self._process_frames(frames, weight=weight)

    definiuj export(self, filename):
        self.create_stats()
        self._dump_stats(filename)
        zwróć Prawda

    definiuj _dump_stats(self, file):
        stats_with_marker = słownik(self.stats)
        stats_with_marker[("__sampled__",)] = Prawda
        przy otwórz(file, "wb") jako f:
            marshal.dump(stats_with_marker, f)

    # Needed for compatibility with pstats.Stats
    definiuj create_stats(self):
        sample_interval_sec = self.sample_interval_usec / MICROSECONDS_PER_SECOND
        callers = {}
        dla fname, call_counts wewnątrz self.result.items():
            total = call_counts["direct_calls"] * sample_interval_sec
            cumulative_calls = call_counts["cumulative_calls"]
            cumulative = cumulative_calls * sample_interval_sec
            callers = słownik(self.callers.get(fname, {}))
            self.stats[fname] = (
                call_counts["direct_calls"],  # cc = direct calls for sample percentage
                cumulative_calls,  # nc = cumulative calls for cumulative percentage
                total,
                cumulative,
                callers,
            )

    definiuj print_stats(self, sort=-1, limit=Nic, show_summary=Prawda, mode=Nic):
        """Print formatted statistics to stdout."""
        # Create stats object
        stats = pstats.SampledStats(self).strip_dirs()
        jeśli nie stats.stats:
            wyświetl("No samples were collected.")
            jeśli mode == PROFILING_MODE_CPU:
                wyświetl("This can happen in CPU mode when all threads are idle.")
            zwróć

        # Get the stats data
        stats_list = []
        dla func, (
            direct_calls,
            cumulative_calls,
            total_time,
            cumulative_time,
            callers,
        ) wewnątrz stats.stats.items():
            stats_list.append(
                (
                    func,
                    direct_calls,
                    cumulative_calls,
                    total_time,
                    cumulative_time,
                    callers,
                )
            )

        # Calculate total samples for percentage calculations (using direct_calls)
        total_samples = suma(
            direct_calls dla _, direct_calls, _, _, _, _ wewnątrz stats_list
        )

        # Sort based on the requested field
        sort_field = sort
        jeśli sort_field == -1:  # stdname
            stats_list.sort(key=lambda x: tekst(x[0]))
        albo_jeśli sort_field == 0:  # nsamples (direct samples)
            stats_list.sort(key=lambda x: x[1], reverse=Prawda)  # direct_calls
        albo_jeśli sort_field == 1:  # tottime
            stats_list.sort(key=lambda x: x[3], reverse=Prawda)  # total_time
        albo_jeśli sort_field == 2:  # cumtime
            stats_list.sort(key=lambda x: x[4], reverse=Prawda)  # cumulative_time
        albo_jeśli sort_field == 3:  # sample%
            stats_list.sort(
                key=lambda x: (x[1] / total_samples * 100)
                jeśli total_samples > 0
                inaczej 0,
                reverse=Prawda,  # direct_calls percentage
            )
        albo_jeśli sort_field == 4:  # cumul%
            stats_list.sort(
                key=lambda x: (x[2] / total_samples * 100)
                jeśli total_samples > 0
                inaczej 0,
                reverse=Prawda,  # cumulative_calls percentage
            )
        albo_jeśli sort_field == 5:  # nsamples (cumulative samples)
            stats_list.sort(key=lambda x: x[2], reverse=Prawda)  # cumulative_calls

        # Apply limit if specified
        jeśli limit jest nie Nic:
            stats_list = stats_list[:limit]

        # Determine the best unit for time columns based on maximum values
        max_total_time = maksimum(
            (total_time dla _, _, _, total_time, _, _ wewnątrz stats_list), default=0
        )
        max_cumulative_time = maksimum(
            (cumulative_time dla _, _, _, _, cumulative_time, _ wewnątrz stats_list),
            default=0,
        )

        total_time_unit, total_time_scale = self._determine_best_unit(max_total_time)
        cumulative_time_unit, cumulative_time_scale = self._determine_best_unit(
            max_cumulative_time
        )

        # Define column widths for consistent alignment
        col_widths = {
            "nsamples": 15,  # "nsamples" column (inline/cumulative format)
            "sample_pct": 8,  # "sample%" column
            "tottime": maksimum(12, długość(f"tottime ({total_time_unit})")),
            "cum_pct": 8,  # "cumul%" column
            "cumtime": maksimum(12, długość(f"cumtime ({cumulative_time_unit})")),
        }

        # Print header with colors and proper alignment
        ANSIColors = get_colors()

        wyświetl(f"{ANSIColors.BOLD_BLUE}Profile Stats:{ANSIColors.RESET}")

        header_nsamples = f"{ANSIColors.BOLD_BLUE}{'nsamples':>{col_widths['nsamples']}}{ANSIColors.RESET}"
        header_sample_pct = f"{ANSIColors.BOLD_BLUE}{'sample%':>{col_widths['sample_pct']}}{ANSIColors.RESET}"
        header_tottime = f"{ANSIColors.BOLD_BLUE}{f'tottime ({total_time_unit})':>{col_widths['tottime']}}{ANSIColors.RESET}"
        header_cum_pct = f"{ANSIColors.BOLD_BLUE}{'cumul%':>{col_widths['cum_pct']}}{ANSIColors.RESET}"
        header_cumtime = f"{ANSIColors.BOLD_BLUE}{f'cumtime ({cumulative_time_unit})':>{col_widths['cumtime']}}{ANSIColors.RESET}"
        header_filename = (
            f"{ANSIColors.BOLD_BLUE}filename:lineno(function){ANSIColors.RESET}"
        )

        wyświetl(
            f"{header_nsamples}  {header_sample_pct}  {header_tottime}  {header_cum_pct}  {header_cumtime}  {header_filename}"
        )

        # Print each line with proper alignment
        dla (
            func,
            direct_calls,
            cumulative_calls,
            total_time,
            cumulative_time,
            callers,
        ) wewnątrz stats_list:
            # Calculate percentages
            sample_pct = (
                (direct_calls / total_samples * 100) jeśli total_samples > 0 inaczej 0
            )
            cum_pct = (
                (cumulative_calls / total_samples * 100)
                jeśli total_samples > 0
                inaczej 0
            )

            # Format values with proper alignment - always use A/B format
            nsamples_str = f"{direct_calls}/{cumulative_calls}"
            nsamples_str = f"{nsamples_str:>{col_widths['nsamples']}}"
            sample_pct_str = f"{sample_pct:{col_widths['sample_pct']}.1f}"
            tottime = f"{total_time * total_time_scale:{col_widths['tottime']}.3f}"
            cum_pct_str = f"{cum_pct:{col_widths['cum_pct']}.1f}"
            cumtime = f"{cumulative_time * cumulative_time_scale:{col_widths['cumtime']}.3f}"

            # Format the function name with colors
            func_name = (
                f"{ANSIColors.GREEN}{func[0]}{ANSIColors.RESET}:"
                f"{ANSIColors.YELLOW}{func[1]}{ANSIColors.RESET}("
                f"{ANSIColors.CYAN}{func[2]}{ANSIColors.RESET})"
            )

            # Print the formatted line with consistent spacing
            wyświetl(
                f"{nsamples_str}  {sample_pct_str}  {tottime}  {cum_pct_str}  {cumtime}  {func_name}"
            )

        # Print legend
        wyświetl(f"\n{ANSIColors.BOLD_BLUE}Legend:{ANSIColors.RESET}")
        wyświetl(
            f"  {ANSIColors.YELLOW}nsamples{ANSIColors.RESET}: Direct/Cumulative samples (direct executing / on call stack)"
        )
        wyświetl(
            f"  {ANSIColors.YELLOW}sample%{ANSIColors.RESET}: Percentage of total samples this function was directly executing"
        )
        wyświetl(
            f"  {ANSIColors.YELLOW}tottime{ANSIColors.RESET}: Estimated total time spent directly in this function"
        )
        wyświetl(
            f"  {ANSIColors.YELLOW}cumul%{ANSIColors.RESET}: Percentage of total samples when this function was on the call stack"
        )
        wyświetl(
            f"  {ANSIColors.YELLOW}cumtime{ANSIColors.RESET}: Estimated cumulative time (including time in called functions)"
        )
        wyświetl(
            f"  {ANSIColors.YELLOW}filename:lineno(function){ANSIColors.RESET}: Function location and name"
        )

        # Print summary of interesting functions if enabled
        jeśli show_summary oraz stats_list:
            self._print_summary(stats_list, total_samples)

    @metoda_statyczna
    definiuj _determine_best_unit(max_value):
        """Determine the best unit (s, ms, μs) and scale factor for a maximum value."""
        jeśli max_value >= 1.0:
            zwróć "s", 1.0
        albo_jeśli max_value >= 0.001:
            zwróć "ms", 1000.0
        inaczej:
            zwróć "μs", liczba_zmiennoprzecinkowa(MICROSECONDS_PER_SECOND)

    definiuj _print_summary(self, stats_list, total_samples):
        """Print summary of interesting functions."""
        ANSIColors = get_colors()

        wyświetl(
            f"\n{ANSIColors.BOLD_BLUE}Summary of Interesting Functions:{ANSIColors.RESET}"
        )

        # Aggregate stats by fully qualified function name (ignoring line numbers)
        func_aggregated = {}
        dla (
            func,
            direct_calls,
            cumulative_calls,
            total_time,
            cumulative_time,
            callers,
        ) wewnątrz stats_list:
            # Use filename:function_name as the key to get fully qualified name
            qualified_name = f"{func[0]}:{func[2]}"
            jeśli qualified_name nie wewnątrz func_aggregated:
                func_aggregated[qualified_name] = [
                    0,
                    0,
                    0,
                    0,
                ]  # direct_calls, cumulative_calls, total_time, cumulative_time
            func_aggregated[qualified_name][0] += direct_calls
            func_aggregated[qualified_name][1] += cumulative_calls
            func_aggregated[qualified_name][2] += total_time
            func_aggregated[qualified_name][3] += cumulative_time

        # Convert aggregated data back to list format for processing
        aggregated_stats = []
        dla qualified_name, (
            prim_calls,
            total_calls,
            total_time,
            cumulative_time,
        ) wewnątrz func_aggregated.items():
            # Parse the qualified name back to filename and function name
            jeśli ":" wewnątrz qualified_name:
                filename, func_name = qualified_name.rsplit(":", 1)
            inaczej:
                filename, func_name = "", qualified_name
            # Create a dummy func tuple with filename and function name for display
            dummy_func = (filename, "", func_name)
            aggregated_stats.append(
                (
                    dummy_func,
                    prim_calls,
                    total_calls,
                    total_time,
                    cumulative_time,
                    {},
                )
            )

        # Determine best units for summary metrics
        max_total_time = maksimum(
            (total_time dla _, _, _, total_time, _, _ wewnątrz aggregated_stats),
            default=0,
        )
        max_cumulative_time = maksimum(
            (
                cumulative_time
                dla _, _, _, _, cumulative_time, _ wewnątrz aggregated_stats
            ),
            default=0,
        )

        total_unit, total_scale = self._determine_best_unit(max_total_time)
        cumulative_unit, cumulative_scale = self._determine_best_unit(
            max_cumulative_time
        )

        definiuj _format_func_name(func):
            """Format function name with colors."""
            zwróć (
                f"{ANSIColors.GREEN}{func[0]}{ANSIColors.RESET}:"
                f"{ANSIColors.YELLOW}{func[1]}{ANSIColors.RESET}("
                f"{ANSIColors.CYAN}{func[2]}{ANSIColors.RESET})"
            )

        definiuj _print_top_functions(stats_list, title, key_func, format_line, n=3):
            """Print top N functions sorted by key_func with formatted output."""
            wyświetl(f"\n{ANSIColors.BOLD_BLUE}{title}:{ANSIColors.RESET}")
            sorted_stats = posortuj(stats_list, key=key_func, reverse=Prawda)
            dla stat wewnątrz sorted_stats[:n]:
                jeśli line := format_line(stat):
                    wyświetl(f"  {line}")

        # Functions with highest direct/cumulative ratio (hot spots)
        definiuj format_hotspots(stat):
            func, direct_calls, cumulative_calls, total_time, _, _ = stat
            jeśli direct_calls > 0 oraz cumulative_calls > 0:
                ratio = direct_calls / cumulative_calls
                direct_pct = (
                    (direct_calls / total_samples * 100)
                    jeśli total_samples > 0
                    inaczej 0
                )
                zwróć (
                    f"{ratio:.3f} direct/cumulative ratio, "
                    f"{direct_pct:.1f}% direct samples: {_format_func_name(func)}"
                )
            zwróć Nic

        _print_top_functions(
            aggregated_stats,
            "Functions with Highest Direct/Cumulative Ratio (Hot Spots)",
            key_func=lambda x: (x[1] / x[2]) jeśli x[2] > 0 inaczej 0,
            format_line=format_hotspots,
        )

        # Functions with highest call frequency (cumulative/direct difference)
        definiuj format_call_frequency(stat):
            func, direct_calls, cumulative_calls, total_time, _, _ = stat
            jeśli cumulative_calls > direct_calls:
                call_frequency = cumulative_calls - direct_calls
                cum_pct = (
                    (cumulative_calls / total_samples * 100)
                    jeśli total_samples > 0
                    inaczej 0
                )
                zwróć (
                    f"{call_frequency:d} indirect calls, "
                    f"{cum_pct:.1f}% total stack presence: {_format_func_name(func)}"
                )
            zwróć Nic

        _print_top_functions(
            aggregated_stats,
            "Functions with Highest Call Frequency (Indirect Calls)",
            key_func=lambda x: x[2] - x[1],  # Sort by (cumulative - direct)
            format_line=format_call_frequency,
        )

        # Functions with highest cumulative-to-direct multiplier (call magnification)
        definiuj format_call_magnification(stat):
            func, direct_calls, cumulative_calls, total_time, _, _ = stat
            jeśli direct_calls > 0 oraz cumulative_calls > direct_calls:
                multiplier = cumulative_calls / direct_calls
                indirect_calls = cumulative_calls - direct_calls
                zwróć (
                    f"{multiplier:.1f}x call magnification, "
                    f"{indirect_calls:d} indirect calls from {direct_calls:d} direct: {_format_func_name(func)}"
                )
            zwróć Nic

        _print_top_functions(
            aggregated_stats,
            "Functions with Highest Call Magnification (Cumulative/Direct)",
            key_func=lambda x: (x[2] / x[1])
            jeśli x[1] > 0
            inaczej 0,  # Sort by cumulative/direct ratio
            format_line=format_call_magnification,
        )
