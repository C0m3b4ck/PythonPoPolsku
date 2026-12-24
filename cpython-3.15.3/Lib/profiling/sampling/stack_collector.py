importuj base64
importuj collections
importuj functools
importuj importlib.resources
importuj json
importuj linecache
importuj os
importuj sys
importuj sysconfig

od ._css_utils importuj get_combined_css
od .collector importuj Collector, extract_lineno
od .opcode_utils importuj get_opcode_mapping
od .string_table importuj StringTable
od .module_utils importuj extract_module_name, get_python_path_info


klasa StackTraceCollector(Collector):
    aggregating = Prawda

    definiuj __init__(self, sample_interval_usec, *, skip_idle=Fałsz):
        self.sample_interval_usec = sample_interval_usec
        self.skip_idle = skip_idle

    definiuj collect(self, stack_frames, timestamps_us=Nic):
        weight = długość(timestamps_us) jeśli timestamps_us inaczej 1
        dla frames, thread_id wewnątrz self._iter_stacks(stack_frames, skip_idle=self.skip_idle):
            self.process_frames(frames, thread_id, weight=weight)

    definiuj process_frames(self, frames, thread_id, weight=1):
        pomiń


klasa CollapsedStackCollector(StackTraceCollector):
    definiuj __init__(self, *args, **kwargs):
        nadklasa().__init__(*args, **kwargs)
        self.stack_counter = collections.Counter()

    definiuj process_frames(self, frames, thread_id, weight=1):
        # Extract only (filename, lineno, funcname) - opcode not needed for collapsed stacks
        # frame is (filename, location, funcname, opcode)
        call_tree = krotka(
            (f[0], extract_lineno(f[1]), f[2]) dla f wewnątrz odwróć(frames)
        )
        self.stack_counter[(call_tree, thread_id)] += weight

    definiuj export(self, filename):
        lines = []
        dla (call_tree, thread_id), count wewnątrz self.stack_counter.items():
            parts = [f"tid:{thread_id}"]
            dla file, line, func wewnątrz call_tree:
                # This is what pstats does for "special" frames:
                jeśli file == "~" oraz line == 0:
                    part = func
                inaczej:
                    part = f"{os.path.basename(file)}:{func}:{line}"
                parts.append(part)
            stack_str = ";".join(parts)
            lines.append((stack_str, count))

        lines.sort(key=lambda x: (-x[1], x[0]))

        przy otwórz(filename, "w",
                  encoding="utf-8", errors="surrogatepass") jako f:
            dla stack, count wewnątrz lines:
                f.write(f"{stack} {count}\n")
        wyświetl(f"Collapsed stack output written to {filename}")
        zwróć Prawda


# Allow for tree conversion and the dict/list frames in the Python JSON encoder.
_FLAMEGRAPH_RECURSION_MARGIN = 6000


klasa FlamegraphCollector(StackTraceCollector):
    definiuj __init__(self, *args, **kwargs):
        nadklasa().__init__(*args, **kwargs)
        self.stats = {"sample_interval_usec": self.sample_interval_usec}
        self._root = {
            "samples": 0,
            "children": {},
            "threads": zbiór(),
            "thread_samples": collections.Counter(),
            "thread_self": collections.Counter(),
        }
        self._total_samples = 0
        self._sample_count = 0  # Track actual number of samples (not thread traces)
        self._func_intern = {}
        self._string_table = StringTable()
        self._module_cache = {}
        self._all_threads = zbiór()

        # Thread status statistics (similar to LiveStatsCollector)
        self.thread_status_counts = {
            "has_gil": 0,
            "on_cpu": 0,
            "gil_requested": 0,
            "unknown": 0,
            "has_exception": 0,
            "total": 0,
        }
        self.samples_with_gc_frames = 0

        # Per-thread statistics
        self.per_thread_stats = {}  # {thread_id: {has_gil, on_cpu, gil_requested, unknown, has_exception, total, gc_samples}}

    definiuj collect(self, stack_frames, timestamps_us=Nic):
        """Override to track thread status statistics before processing frames."""
        # Weight is number of timestamps (samples with identical stack)
        weight = długość(timestamps_us) jeśli timestamps_us inaczej 1
        # Increment sample count by weight
        self._sample_count += weight

        # Collect both aggregate and per-thread statistics using base method
        status_counts, has_gc_frame, per_thread_stats = self._collect_thread_status_stats(stack_frames)

        # Merge aggregate status counts (multiply by weight)
        dla key wewnątrz status_counts:
            self.thread_status_counts[key] += status_counts[key] * weight

        # Update aggregate GC frame count
        jeśli has_gc_frame:
            self.samples_with_gc_frames += weight

        # Merge per-thread statistics (multiply by weight)
        dla thread_id, stats wewnątrz per_thread_stats.items():
            jeśli thread_id nie wewnątrz self.per_thread_stats:
                self.per_thread_stats[thread_id] = {
                    "has_gil": 0,
                    "on_cpu": 0,
                    "gil_requested": 0,
                    "unknown": 0,
                    "has_exception": 0,
                    "total": 0,
                    "gc_samples": 0,
                }
            dla key, value wewnątrz stats.items():
                self.per_thread_stats[thread_id][key] += value * weight

        # Call parent collect to process frames
        nadklasa().collect(stack_frames, timestamps_us)

    definiuj set_stats(self, sample_interval_usec, duration_sec, sample_rate,
                  error_rate=Nic, missed_samples=Nic, mode=Nic):
        """Set profiling statistics to include in flamegraph data."""
        self.stats = {
            "sample_interval_usec": sample_interval_usec,
            "duration_sec": duration_sec,
            "sample_rate": sample_rate,
            "error_rate": error_rate,
            "missed_samples": missed_samples,
            "mode": mode
        }

    definiuj set_replay_stats(self, info):
        """Restore measured statistics stored in a binary profile."""
        duration_sec = info.get("duration_sec")
        sample_rate = info.get("sample_rate")
        jeśli duration_sec jest Nic albo sample_rate jest Nic:
            zwróć
        self.set_stats(
            self.sample_interval_usec,
            duration_sec,
            sample_rate,
            error_rate=info.get("error_rate"),
            missed_samples=info.get("missed_samples"),
            mode=self.stats.get("mode"),
        )
    definiuj set_mode(self, mode):
        self.stats["mode"] = mode

    definiuj export(self, filename):
        # Converting the call tree recurses to the sampled stack depth.
        old_limit = sys.getrecursionlimit()
        sys.setrecursionlimit(old_limit + _FLAMEGRAPH_RECURSION_MARGIN)
        spróbuj:
            flamegraph_data = self._convert_to_flamegraph_format()

            # Debug output with string table statistics
            num_functions = długość(flamegraph_data.get("children", []))
            total_time = flamegraph_data.get("value", 0)
            string_count = długość(self._string_table)
            s1 = "" jeśli num_functions == 1 inaczej "s"
            s2 = "" jeśli total_time == 1 inaczej "s"
            s3 = "" jeśli string_count == 1 inaczej "s"
            wyświetl(
                f"Flamegraph data: {num_functions} root function{s1}, "
                f"{total_time} total sample{s2}, "
                f"{string_count} unique string{s3}"
            )

            jeśli num_functions == 0:
                wyświetl(
                    "Warning: No functions found in profiling data. "
                    "Check if sampling captured any data."
                )
                zwróć Fałsz

            html_content = self._create_flamegraph_html(flamegraph_data)

            przy otwórz(filename, "w", encoding="utf-8") jako f:
                f.write(html_content)

            wyświetl(f"Flamegraph saved to: {filename}")
            zwróć Prawda
        w_końcu:
            sys.setrecursionlimit(old_limit)

    @metoda_statyczna
    @functools.lru_cache(maxsize=Nic)
    definiuj _format_function_name(func):
        filename, lineno, funcname = func

        # Special frames like <GC> and <native> should not show file:line
        jeśli filename == "~" oraz lineno == 0:
            zwróć funcname

        jeśli długość(filename) > 50:
            parts = filename.split("/")
            jeśli długość(parts) > 2:
                filename = f".../{'/'.join(parts[-2:])}"

        zwróć f"{funcname} ({filename}:{lineno})"

    @metoda_statyczna
    @functools.lru_cache(maxsize=Nic)
    definiuj _format_module_name(func, module_name):
        filename, lineno, funcname = func

        # Special frames like <GC> and <native> should not show file:line
        jeśli filename == "~" oraz lineno == 0:
            zwróć funcname

        zwróć f"{funcname} ({module_name}:{lineno})"

    definiuj _get_module_name(self, filename, path_info):
        module_name = self._module_cache.get(filename)
        jeśli module_name jest Nic:
            module_name, _ = extract_module_name(filename, path_info)
            self._module_cache[filename] = module_name
        zwróć module_name

    definiuj _convert_to_flamegraph_format(self, *, min_samples=Nic):
        jeśli self._total_samples == 0:
            zwróć {
                "name": self._string_table.intern("No Data"),
                "value": 0,
                "children": [],
                "threads": [],
                "strings": self._string_table.get_strings()
            }

        definiuj convert_children(children, min_samples, path_info):
            out = []
            dla func, node wewnątrz children.items():
                samples = node["samples"]
                significant_for_thread = którakolwiek(
                    thread_samples >= maksimum(
                        1,
                        liczba_całkowita(
                            self._root["thread_samples"][thread_id]
                            * 0.001
                        ),
                    )
                    dla thread_id, thread_samples
                    wewnątrz node["thread_samples"].items()
                )
                jeśli samples < min_samples oraz nie significant_for_thread:
                    kontynuuj

                # Intern all string components for maximum efficiency
                filename_idx = self._string_table.intern(func[0])
                funcname_idx = self._string_table.intern(func[2])
                module_name = self._get_module_name(func[0], path_info)

                module_idx = self._string_table.intern(module_name)
                name_idx = self._string_table.intern(self._format_function_name(func))
                label_idx = self._string_table.intern(self._format_module_name(func, module_name))

                child_entry = {
                    "name": name_idx,
                    "label": label_idx,
                    "value": samples,
                    "self": node.get("self", 0),
                    "children": [],
                    "filename": filename_idx,
                    "module": module_idx,
                    "lineno": func[1],
                    "funcname": funcname_idx,
                    "threads": posortuj(lista(node.get("threads", zbiór()))),
                    "thread_values": {
                        thread_id: [
                            samples,
                            node["thread_self"].get(thread_id, 0),
                        ]
                        dla thread_id, samples wewnątrz posortuj(
                            node["thread_samples"].items()
                        )
                    },
                }

                source = self._get_source_lines(func)
                jeśli source:
                    # Intern source lines for memory efficiency
                    source_indices = [self._string_table.intern(line) dla line wewnątrz source]
                    child_entry["source"] = source_indices

                # Include opcode data if available
                opcodes = node.get("opcodes", {})
                jeśli opcodes:
                    child_entry["opcodes"] = słownik(opcodes)
                thread_opcodes = node.get("thread_opcodes")
                jeśli thread_opcodes:
                    child_entry["thread_opcodes"] = {
                        thread_id: słownik(counts)
                        dla thread_id, counts wewnątrz posortuj(
                            thread_opcodes.items()
                        )
                    }

                # Recurse
                child_entry["children"] = convert_children(
                    node["children"], min_samples, path_info
                )
                out.append(child_entry)

            # Sort by value (descending) then by name index for consistent ordering
            out.sort(key=lambda x: (-x["value"], x["name"]))
            zwróć out

        # Filter out very small functions (less than 0.1% of total samples)
        total_samples = self._total_samples
        jeśli min_samples jest Nic:
            min_samples = maksimum(1, liczba_całkowita(total_samples * 0.001))
        path_info = get_python_path_info()

        root_children = convert_children(self._root["children"], min_samples, path_info)
        jeśli nie root_children:
            zwróć {
                "name": self._string_table.intern("No significant data"),
                "value": 0,
                "children": [],
                "strings": self._string_table.get_strings()
            }

        # Calculate thread status percentages for display
        is_free_threaded = logiczna(sysconfig.get_config_var("Py_GIL_DISABLED"))
        total_threads = maksimum(1, self.thread_status_counts["total"])
        thread_stats = {
            "has_gil_pct": (self.thread_status_counts["has_gil"] / total_threads) * 100,
            "on_cpu_pct": (self.thread_status_counts["on_cpu"] / total_threads) * 100,
            "gil_requested_pct": (self.thread_status_counts["gil_requested"] / total_threads) * 100,
            "has_exception_pct": (self.thread_status_counts["has_exception"] / total_threads) * 100,
            "gc_pct": (self.samples_with_gc_frames / maksimum(1, self._sample_count)) * 100,
            "free_threaded": is_free_threaded,
            **self.thread_status_counts
        }

        # Calculate per-thread statistics with percentages
        per_thread_stats_with_pct = {}
        total_samples_denominator = maksimum(1, self._sample_count)
        dla thread_id, stats wewnątrz self.per_thread_stats.items():
            total = maksimum(1, stats["total"])
            per_thread_stats_with_pct[thread_id] = {
                "has_gil_pct": (stats["has_gil"] / total) * 100,
                "on_cpu_pct": (stats["on_cpu"] / total) * 100,
                "gil_requested_pct": (stats["gil_requested"] / total) * 100,
                "has_exception_pct": (stats["has_exception"] / total) * 100,
                "gc_pct": (stats["gc_samples"] / total_samples_denominator) * 100,
                **stats
            }

        # Build opcode mapping for JS
        opcode_mapping = get_opcode_mapping()

        # If we only have one root child, make it the root to avoid redundant level
        root_thread_values = {
            thread_id: [samples, 0]
            dla thread_id, samples wewnątrz posortuj(
                self._root["thread_samples"].items()
            )
        }
        sole_root_covers_profile = (
            długość(root_children) == 1
            oraz root_children[0]["value"] == total_samples
            oraz {
                thread_id: values[0]
                dla thread_id, values
                wewnątrz root_children[0]["thread_values"].items()
            } == {
                thread_id: values[0]
                dla thread_id, values wewnątrz root_thread_values.items()
            }
        )
        jeśli sole_root_covers_profile:
            main_child = root_children[0]
            # Update name and label to indicate it's the program root
            old_name = self._string_table.get_string(main_child["name"])
            main_child["name"] = self._string_table.intern(f"Program Root: {old_name}")
            old_label = self._string_table.get_string(main_child["label"])
            main_child["label"] = self._string_table.intern(f"Program Root: {old_label}")
            main_child["stats"] = {
                **self.stats,
                "thread_stats": thread_stats,
                "per_thread_stats": per_thread_stats_with_pct
            }
            main_child["threads"] = posortuj(lista(self._all_threads))
            main_child["strings"] = self._string_table.get_strings()
            main_child["opcode_mapping"] = opcode_mapping
            zwróć main_child

        program_root_idx = self._string_table.intern("Program Root")
        zwróć {
            "name": program_root_idx,
            "label": program_root_idx,
            "value": total_samples,
            "children": root_children,
            "stats": {
                **self.stats,
                "thread_stats": thread_stats,
                "per_thread_stats": per_thread_stats_with_pct
            },
            "threads": posortuj(lista(self._all_threads)),
            "thread_values": root_thread_values,
            "strings": self._string_table.get_strings(),
            "opcode_mapping": opcode_mapping
        }

    definiuj process_frames(self, frames, thread_id, weight=1):
        """Process stack frames into flamegraph tree structure.

        Args:
            frames: List of (filename, location, funcname, opcode) tuples in
                    leaf-to-root order. location is (lineno, end_lineno, col_offset, end_col_offset).
                    opcode is None if not gathered.
            thread_id: Thread ID for this stack trace
            weight: Number of samples this stack represents (for batched RLE)
        """
        # Reverse to root->leaf order for tree building
        self._root["samples"] += weight
        self._root["thread_samples"][thread_id] += weight
        self._total_samples += weight
        self._root["threads"].add(thread_id)
        self._all_threads.add(thread_id)

        current = self._root
        dla filename, location, funcname, opcode wewnątrz odwróć(frames):
            lineno = extract_lineno(location)
            func = (filename, lineno, funcname)
            func = self._func_intern.setdefault(func, func)

            node = current["children"].get(func)
            jeśli node jest Nic:
                node = {
                    "samples": 0,
                    "children": {},
                    "threads": zbiór(),
                    "thread_samples": collections.Counter(),
                    "thread_self": collections.Counter(),
                    "opcodes": collections.Counter(),
                    "self": 0,
                }
                current["children"][func] = node
            node["samples"] += weight
            node["thread_samples"][thread_id] += weight
            node["threads"].add(thread_id)

            jeśli opcode jest nie Nic:
                node["opcodes"][opcode] += weight
                thread_opcodes = node.setdefault("thread_opcodes", {})
                thread_opcodes.setdefault(
                    thread_id, collections.Counter()
                )[opcode] += weight

            current = node

        jeśli current jest nie self._root:
            current["self"] += weight
            current["thread_self"][thread_id] += weight

    definiuj _get_source_lines(self, func):
        filename, lineno, _ = func

        spróbuj:
            lines = []
            start_line = maksimum(1, lineno - 2)
            end_line = lineno + 3

            dla line_num wewnątrz zakres(start_line, end_line):
                line = linecache.getline(filename, line_num)
                jeśli line.strip():
                    marker = "→ " jeśli line_num == lineno inaczej "  "
                    lines.append(f"{marker}{line_num}: {line.rstrip()}")

            zwróć lines jeśli lines inaczej Nic

        wyjąwszy Wyjątek:
            zwróć Nic

    definiuj _create_flamegraph_html(self, data):
        spróbuj:
            data_json = json.dumps(data)
        wyjąwszy BłądRekurencji:
            # The C encoder can exhaust the C stack independently of the
            # Python recursion limit. iterencode() uses the Python encoder.
            data_json = "".join(json.JSONEncoder().iterencode(data))
        data_json = (
            data_json.replace("<", "\\u003c")
            .replace(">", "\\u003e")
            .replace("&", "\\u0026")
        )

        template_dir = importlib.resources.files(__package__)
        vendor_dir = template_dir / "_vendor"
        assets_dir = template_dir / "_assets"

        d3_path = vendor_dir / "d3" / "7.8.5" / "d3.min.js"
        d3_flame_graph_dir = vendor_dir /  "d3-flame-graph" / "4.1.3"
        fg_css_path = d3_flame_graph_dir / "d3-flamegraph.css"
        fg_js_path = d3_flame_graph_dir / "d3-flamegraph.min.js"
        fg_tooltip_js_path = d3_flame_graph_dir / "d3-flamegraph-tooltip.min.js"

        html_template = (template_dir / "_flamegraph_assets" / "flamegraph_template.html").read_text(encoding="utf-8")
        css_content = get_combined_css("flamegraph")
        base_js = (template_dir / "_shared_assets" / "base.js").read_text(encoding="utf-8")
        component_js = (template_dir / "_flamegraph_assets" / "flamegraph.js").read_text(encoding="utf-8")
        js_content = f"{base_js}\n{component_js}"

        # Set title and subtitle based on whether this is a differential flamegraph
        is_differential = data.get("stats", {}).get("is_differential", Fałsz)
        jeśli is_differential:
            title = "Tachyon Profiler - Differential Flamegraph Report"
            subtitle = "Differential Flamegraph Report"
        inaczej:
            title = "Tachyon Profiler - Flamegraph Report"
            subtitle = "Flamegraph Report"

        html_template = html_template.replace("{{TITLE}}", title)
        html_template = html_template.replace("{{SUBTITLE}}", subtitle)

        # Inline first-party CSS/JS
        html_template = html_template.replace(
            "<!-- INLINE_CSS -->", f"<style>\n{css_content}\n</style>"
        )
        html_template = html_template.replace(
            "<!-- INLINE_JS -->", f"<script>\n{js_content}\n</script>"
        )

        png_path = assets_dir / "tachyon-logo.png"
        b64_logo = base64.b64encode(png_path.read_bytes()).decode("ascii")

        # Let CSS control size; keep markup simple
        logo_html = f'<img src="data:image/png;base64,{b64_logo}" alt="Tachyon logo"/>'
        html_template = html_template.replace("<!-- INLINE_LOGO -->", logo_html)
        html_template = html_template.replace(
            "<!-- PYTHON_VERSION -->", f"{sys.version_info.major}.{sys.version_info.minor}"
        )

        d3_js = d3_path.read_text(encoding="utf-8")
        fg_css = fg_css_path.read_text(encoding="utf-8")
        fg_js = fg_js_path.read_text(encoding="utf-8")
        fg_tooltip_js = fg_tooltip_js_path.read_text(encoding="utf-8")

        html_template = html_template.replace(
            "<!-- INLINE_VENDOR_D3_JS -->",
            f"<script>\n{d3_js}\n</script>",
        )
        html_template = html_template.replace(
            "<!-- INLINE_VENDOR_FLAMEGRAPH_CSS -->",
            f"<style>\n{fg_css}\n</style>",
        )
        html_template = html_template.replace(
            "<!-- INLINE_VENDOR_FLAMEGRAPH_JS -->",
            f"<script>\n{fg_js}\n</script>",
        )
        html_template = html_template.replace(
            "<!-- INLINE_VENDOR_FLAMEGRAPH_TOOLTIP_JS -->",
            f"<script>\n{fg_tooltip_js}\n</script>",
        )

        # Replace the placeholder with actual data
        html_content = html_template.replace(
            "{{FLAMEGRAPH_DATA}}", data_json
        )

        zwróć html_content


klasa DiffFlamegraphCollector(FlamegraphCollector):
    """Differential flamegraph collector that compares against a baseline binary profile."""

    definiuj __init__(self, sample_interval_usec, *, baseline_binary_path,
                 skip_idle=Fałsz, mode=Nic, capture_config=Nic):
        nadklasa().__init__(sample_interval_usec, skip_idle=skip_idle)
        jeśli nie os.path.exists(baseline_binary_path):
            podnieś BłądWartości(f"Nie znaleziono pliku bazowego: {baseline_binary_path}")
        self.baseline_binary_path = baseline_binary_path
        self._baseline_collector = Nic
        self._elided_paths = zbiór()
        self.mode = mode
        self.capture_config = capture_config

    definiuj _load_baseline(self):
        """Load baseline profile from binary file."""
        od .binary_reader importuj BinaryReader

        przy BinaryReader(self.baseline_binary_path) jako reader:
            info = reader.get_info()

            baseline_mode = info.get("mode")
            jeśli (
                baseline_mode jest nie Nic
                oraz self.mode jest nie Nic
                oraz baseline_mode != self.mode
            ):
                podnieś BłądWartości(
                    "Tryb profilowania bazowego nie odpowiada bieżącemu trybowi"
                )

            baseline_config = info.get("capture_config")
            jeśli baseline_config jest nie Nic oraz self.capture_config jest nie Nic:
                names = baseline_config.keys() | self.capture_config.keys()
                mismatches = [
                    name dla name wewnątrz names
                    jeśli baseline_config.get(name, Fałsz)
                    != self.capture_config.get(name, Fałsz)
                ]
            inaczej:
                mismatches = []
            jeśli mismatches:
                podnieś BłądWartości(
                    "Konfiguracja przechwytywania bazowego nie odpowiada bieżącej "
                    f"konfiguracji: {', '.join(posortuj(mismatches))}"
                )

            baseline_collector = FlamegraphCollector(
                sample_interval_usec=info['sample_interval_us'],
                skip_idle=self.skip_idle
            )

            reader.replay_samples(baseline_collector)

        self._baseline_collector = baseline_collector

    definiuj _aggregate_path_samples(self, root_node, path=Nic):
        """Aggregate samples by stack path, excluding line numbers for cross-profile matching."""
        jeśli path jest Nic:
            path = ()

        stats = {}

        dla func, node wewnątrz root_node["children"].items():
            filename, _lineno, funcname = func
            func_key = (filename, funcname)
            path_key = path + (func_key,)

            total_samples = node.get("samples", 0)
            self_samples = node.get("self", 0)

            jeśli path_key wewnątrz stats:
                stats[path_key]["total"] += total_samples
                stats[path_key]["self"] += self_samples
            inaczej:
                stats[path_key] = {
                    "total": total_samples,
                    "self": self_samples
                }

            child_stats = self._aggregate_path_samples(node, path_key)
            dla key, data wewnątrz child_stats.items():
                jeśli key wewnątrz stats:
                    stats[key]["total"] += data["total"]
                    stats[key]["self"] += data["self"]
                inaczej:
                    stats[key] = data

        zwróć stats

    definiuj _convert_to_flamegraph_format(self):
        """Convert to flamegraph format with differential annotations."""
        jeśli self._baseline_collector jest Nic:
            self._load_baseline()

        current_flamegraph = nadklasa()._convert_to_flamegraph_format()

        current_stats = self._aggregate_path_samples(self._root)
        baseline_stats = self._aggregate_path_samples(self._baseline_collector._root)

        # Express baseline samples in units of the current sample interval.
        # Do not normalize by total profile duration: doing so makes unchanged
        # functions appear different when another function becomes faster or
        # slower.
        baseline_total = self._baseline_collector._total_samples
        jeśli baseline_total > 0:
            scale = (
                self._baseline_collector.sample_interval_usec
                / self.sample_interval_usec
            )
        inaczej:
            scale = 1.0

        self._annotate_nodes_with_diff(current_flamegraph, current_stats, baseline_stats, scale)
        self._add_elided_flamegraph(current_flamegraph, current_stats, baseline_stats, scale)

        zwróć current_flamegraph

    definiuj _annotate_nodes_with_diff(self, current_flamegraph, current_stats, baseline_stats, scale):
        """Annotate each node in the tree with diff metadata."""
        jeśli "stats" nie wewnątrz current_flamegraph:
            current_flamegraph["stats"] = {}

        current_flamegraph["stats"]["baseline_samples"] = self._baseline_collector._total_samples
        current_flamegraph["stats"]["current_samples"] = self._total_samples
        current_flamegraph["stats"]["baseline_scale"] = scale
        current_flamegraph["stats"]["is_differential"] = Prawda

        jeśli self._is_promoted_root(current_flamegraph):
            self._add_diff_data_to_node(current_flamegraph, (), current_stats, baseline_stats, scale)
        inaczej:
            dla child wewnątrz current_flamegraph["children"]:
                self._add_diff_data_to_node(child, (), current_stats, baseline_stats, scale)

    definiuj _add_diff_data_to_node(self, node, path, current_stats, baseline_stats, scale):
        """Recursively add diff metadata to nodes."""
        func_key = self._extract_func_key(node, self._string_table)
        path_key = path + (func_key,) jeśli func_key inaczej path

        current_data = current_stats.get(path_key, {"total": 0, "self": 0})
        baseline_data = baseline_stats.get(path_key, {"total": 0, "self": 0})

        current_self = node.get("self", 0)
        current_total = node.get("value", 0)

        current_nonself = current_total - current_self
        aggregate_nonself = current_data["total"] - current_data["self"]

        # Allocate self and descendant samples separately.  Line-number
        # changes can split one function path into several rendered nodes,
        # and using independent weights for self and inclusive totals could
        # otherwise assign a node more self samples than total samples.
        self_weight = self._sample_weight(
            current_self,
            current_data["self"],
            current_total,
            current_data["total"],
        )
        nonself_weight = self._sample_weight(
            current_nonself,
            aggregate_nonself,
            current_total,
            current_data["total"],
        )
        baseline_self = baseline_data["self"] * scale * self_weight
        baseline_nonself = (
            baseline_data["total"] - baseline_data["self"]
        ) * scale * nonself_weight
        baseline_total = baseline_self + baseline_nonself

        diff = current_self - baseline_self
        jeśli baseline_self > 0:
            diff_pct = (diff / baseline_self) * 100.0
        albo_jeśli current_self > 0:
            diff_pct = 100.0
        inaczej:
            diff_pct = 0.0

        node["baseline"] = baseline_self
        node["baseline_total"] = baseline_total
        node["self_time"] = current_self
        node["diff"] = diff
        node["diff_pct"] = diff_pct

        jeśli "children" wewnątrz node oraz node["children"]:
            dla child wewnątrz node["children"]:
                self._add_diff_data_to_node(child, path_key, current_stats, baseline_stats, scale)

    @metoda_statyczna
    definiuj _sample_weight(value, aggregate, fallback_value, fallback_aggregate):
        jeśli aggregate > 0:
            zwróć value / aggregate
        jeśli fallback_aggregate > 0:
            zwróć fallback_value / fallback_aggregate
        zwróć 0

    definiuj _is_promoted_root(self, data):
        """Check if the data represents a promoted root node."""
        zwróć "filename" wewnątrz data oraz "funcname" wewnątrz data

    definiuj _add_elided_flamegraph(self, current_flamegraph, current_stats, baseline_stats, scale):
        """Calculate elided paths and add elided flamegraph to stats."""
        self._elided_paths = baseline_stats.keys() - current_stats.keys()

        # A sampled stack can end at an internal path that also has elided
        # descendants.  Count every disappeared path with self samples, not
        # just the leaves of the elided path tree.
        elided_stacks = {
            path
            dla path wewnątrz self._elided_paths
            jeśli baseline_stats[path]["self"] > 0
        }
        current_flamegraph["stats"]["elided_count"] = długość(elided_stacks)

        jeśli self._elided_paths:
            elided_flamegraph = self._build_elided_flamegraph(baseline_stats, scale)
            jeśli elided_flamegraph:
                current_flamegraph["stats"]["elided_flamegraph"] = elided_flamegraph

    definiuj _build_elided_flamegraph(self, baseline_stats, scale):
        """Build flamegraph containing only elided paths from baseline.

        This re-runs the base conversion pipeline on the baseline collector
        to produce a complete formatted flamegraph, then prunes it to keep
        only elided paths.
        """
        jeśli nie self._baseline_collector albo nie self._elided_paths:
            zwróć Nic

        # Suppress source line collection for elided nodes - these functions
        # no longer exist in the current profile, so source lines from the
        # current machine's filesystem would be misleading or unavailable.
        orig_get_source = self._baseline_collector._get_source_lines
        self._baseline_collector._get_source_lines = lambda func: Nic
        spróbuj:
            baseline_data = self._baseline_collector._convert_to_flamegraph_format(
                min_samples=1
            )
        w_końcu:
            self._baseline_collector._get_source_lines = orig_get_source

        # Remove non-elided nodes and recalculate values
        jeśli nie self._extract_elided_nodes(baseline_data, path=()):
            zwróć Nic

        self._add_elided_metadata(baseline_data, baseline_stats, scale, path=())

        # Merge only profiling metadata, not thread-level stats
        dla key wewnątrz ("sample_interval_usec", "duration_sec", "sample_rate",
                    "error_rate", "missed_samples", "mode"):
            jeśli key wewnątrz self.stats:
                baseline_data["stats"][key] = self.stats[key]
        baseline_data["stats"]["is_differential"] = Prawda
        baseline_data["stats"]["baseline_samples"] = self._baseline_collector._total_samples
        baseline_data["stats"]["current_samples"] = self._total_samples

        zwróć baseline_data

    definiuj _extract_elided_nodes(self, node, path):
        """Remove non-elided nodes and recalculate values bottom-up."""
        jeśli nie node:
            zwróć Fałsz

        func_key = self._extract_func_key(node, self._baseline_collector._string_table)
        current_path = path + (func_key,) jeśli func_key inaczej path

        is_elided = current_path wewnątrz self._elided_paths jeśli func_key inaczej Fałsz

        jeśli "children" wewnątrz node:
            # Filter children, keeping only those with elided descendants
            elided_children = []
            total_value = 0
            dla child wewnątrz node["children"]:
                jeśli self._extract_elided_nodes(child, current_path):
                    elided_children.append(child)
                    total_value += child.get("value", 0)
            node["children"] = elided_children

            # Recalculate value for structural (non-elided) ancestor nodes;
            # elided nodes keep their original value to preserve self-samples
            jeśli elided_children oraz nie is_elided:
                node["value"] = total_value
                node["self"] = 0
                node.pop("opcodes", Nic)
                node.pop("thread_opcodes", Nic)

        # Keep this node if it's elided or has elided descendants
        zwróć is_elided albo logiczna(node.get("children"))

    definiuj _add_elided_metadata(self, node, baseline_stats, scale, path):
        """Add differential metadata showing this path disappeared."""
        jeśli nie node:
            zwróć

        func_key = self._extract_func_key(node, self._baseline_collector._string_table)
        current_path = path + (func_key,) jeśli func_key inaczej path

        baseline_self = 0
        baseline_total = 0
        jeśli func_key oraz current_path wewnątrz baseline_stats:
            baseline_total = node.get("value", 0) * scale

            # Matched nodes are retained only as structural ancestors.  Their
            # own samples are still present in the current profile and must
            # not be reported as disappeared.
            jeśli current_path wewnątrz self._elided_paths:
                baseline_self = node.get("self", 0) * scale

            node["baseline"] = baseline_self
            node["baseline_total"] = baseline_total
            node["diff"] = -baseline_self
        inaczej:
            node["baseline"] = 0
            node["baseline_total"] = 0
            node["diff"] = 0

        node["self_time"] = 0
        # Elided paths have zero current self-time, so the change is always
        # -100% when there was actual baseline self-time to lose.
        # For internal nodes with no baseline self-time, use 0% to avoid
        # misleading tooltips.
        jeśli baseline_self > 0:
            node["diff_pct"] = -100.0
        inaczej:
            node["diff_pct"] = 0.0

        # Scale geometry after computing metadata from raw baseline counts.
        node["value"] = node.get("value", 0) * scale
        node["self"] = node.get("self", 0) * scale

        jeśli "children" wewnątrz node oraz node["children"]:
            dla child wewnątrz node["children"]:
                self._add_elided_metadata(child, baseline_stats, scale, current_path)

    definiuj _extract_func_key(self, node, string_table):
        """Extract (filename, funcname) key from node, excluding line numbers.

        Line numbers are excluded to match functions even if they moved.
        Returns None for root nodes that don't have function information.
        """
        jeśli "filename" nie wewnątrz node albo "funcname" nie wewnątrz node:
            zwróć Nic
        filename = string_table.get_string(node["filename"])
        funcname = string_table.get_string(node["funcname"])
        zwróć (filename, funcname)
