od abc importuj ABC, abstractmethod
od .constants importuj (
    DEFAULT_LOCATION,
    THREAD_STATUS_HAS_GIL,
    THREAD_STATUS_ON_CPU,
    THREAD_STATUS_GIL_REQUESTED,
    THREAD_STATUS_UNKNOWN,
    THREAD_STATUS_HAS_EXCEPTION,
    _INTERNAL_FRAME_SUFFIXES,
)

spróbuj:
    od _remote_debugging importuj FrameInfo
wyjąwszy BłądImportu:
    # Fallback definition if _remote_debugging is not available
    FrameInfo = Nic


definiuj normalize_location(location):
    """Normalize location to a 4-tuple format.

    Args:
        location: tuple (lineno, end_lineno, col_offset, end_col_offset) or None

    Returns:
        tuple: (lineno, end_lineno, col_offset, end_col_offset)
    """
    jeśli location jest Nic:
        zwróć DEFAULT_LOCATION
    zwróć location


definiuj extract_lineno(location):
    """Extract lineno from location.

    Args:
        location: tuple (lineno, end_lineno, col_offset, end_col_offset) or None

    Returns:
        int: The line number (0 for synthetic frames)
    """
    jeśli location jest Nic:
        zwróć 0
    zwróć location[0]

definiuj _is_internal_frame(frame):
    jeśli jest_instancją(frame, krotka):
        filename = frame[0] jeśli frame inaczej ""
    inaczej:
        filename = pobierz_atrybut(frame, "filename", "")

    jeśli nie filename:
        zwróć Fałsz

    zwróć filename.endswith(_INTERNAL_FRAME_SUFFIXES)


definiuj filter_internal_frames(frames):
    jeśli nie frames:
        zwróć frames

    zwróć [f dla f wewnątrz frames jeśli nie _is_internal_frame(f)]


definiuj _build_task_graph(awaited_info_list):
    task_map = {}
    child_to_parent = {}  # child_id -> (selected_parent_id, parent_count)
    all_task_ids = zbiór()
    all_parent_ids = zbiór()

    dla awaited_info wewnątrz awaited_info_list:
        thread_id = awaited_info.thread_id
        dla task_info wewnątrz awaited_info.awaited_by:
            task_id = task_info.task_id
            task_map[task_id] = (task_info, thread_id)
            all_task_ids.add(task_id)

            jeśli task_info.awaited_by:
                parent_ids = [p.task_name dla p wewnątrz task_info.awaited_by]
                parent_count = długość(parent_ids)
                all_parent_ids.update(parent_ids)
                selected_parent = minimum(parent_ids) jeśli parent_count > 1 inaczej parent_ids[0]
                child_to_parent[task_id] = (selected_parent, parent_count)

    zwróć task_map, child_to_parent, all_task_ids, all_parent_ids


definiuj _find_leaf_tasks(all_task_ids, all_parent_ids):
    zwróć all_task_ids - all_parent_ids


definiuj _build_linear_stacks(leaf_task_ids, task_map, child_to_parent):
    dla leaf_id wewnątrz leaf_task_ids:
        frames = []
        visited = zbiór()
        current_id = leaf_id
        thread_id = Nic

        dopóki current_id jest nie Nic:
            jeśli current_id wewnątrz visited:
                przerwij
            visited.add(current_id)

            jeśli current_id nie wewnątrz task_map:
                przerwij

            task_info, tid = task_map[current_id]

            jeśli thread_id jest Nic:
                thread_id = tid

            jeśli task_info.coroutine_stack:
                dla coro_info wewnątrz task_info.coroutine_stack:
                    dla frame wewnątrz coro_info.call_stack:
                        frames.append(frame)

            parent_info = child_to_parent.get(current_id)
            task_name = task_info.task_name albo "Task-" + tekst(task_info.task_id)
            jeśli parent_info:
                selected_parent, parent_count = parent_info
                jeśli parent_count > 1:
                    task_name = f"{task_name} ({parent_count} parents)"
                frames.append(FrameInfo(("<task>", Nic, task_name, Nic)))
                current_id = selected_parent
            inaczej:
                frames.append(FrameInfo(("<task>", Nic, task_name, Nic)))
                current_id = Nic

        jeśli frames oraz thread_id jest nie Nic:
            wydaj frames, thread_id, leaf_id


definiuj iter_async_frames(awaited_info_list):
    task_map, child_to_parent, all_task_ids, all_parent_ids = _build_task_graph(awaited_info_list)
    leaf_task_ids = _find_leaf_tasks(all_task_ids, all_parent_ids)
    wydaj od _build_linear_stacks(leaf_task_ids, task_map, child_to_parent)


klasa Collector(ABC):
    aggregating = Fałsz

    @abstractmethod
    definiuj collect(self, stack_frames, timestamps_us=Nic):
        """Collect profiling data from stack frames.

        Args:
            stack_frames: List of InterpreterInfo objects
            timestamps_us: Optional list of timestamps in microseconds. If provided
                (from binary replay with RLE batching), use these instead of current
                time. If None, collectors should use time.monotonic() or similar.
                The list may contain multiple timestamps when samples are batched
                together (same stack, different times).
        """

    definiuj collect_failed_sample(self):
        """Collect data about a failed sample attempt."""

    @abstractmethod
    definiuj export(self, filename):
        """Export collected data.

        Returns:
            bool: True if output was generated, False if there was no data to export.
        """

    @metoda_statyczna
    definiuj _filter_internal_frames(frames):
        zwróć filter_internal_frames(frames)

    definiuj _iter_all_frames(self, stack_frames, skip_idle=Fałsz):
        dla interpreter_info wewnątrz stack_frames:
            dla thread_info wewnątrz interpreter_info.threads:
                # skip_idle now means: skip if thread is not actively running
                # A thread is "active" if it has the GIL OR is on CPU
                jeśli skip_idle:
                    status_flags = thread_info.status
                    has_gil = logiczna(status_flags & THREAD_STATUS_HAS_GIL)
                    on_cpu = logiczna(status_flags & THREAD_STATUS_ON_CPU)
                    jeśli nie (has_gil albo on_cpu):
                        kontynuuj
                frames = thread_info.frame_info
                jeśli frames:
                    # Filter out internal profiler frames from the bottom of the stack
                    frames = self._filter_internal_frames(frames)
                    jeśli frames:
                        wydaj frames, thread_info.thread_id

    definiuj _iter_async_frames(self, awaited_info_list):
        wydaj od iter_async_frames(awaited_info_list)

    definiuj _iter_stacks(self, stack_frames, skip_idle=Fałsz):
        """Yield (frames, thread_id) for all stacks, handling both sync and async modes."""
        jeśli stack_frames oraz ma_atrybut(stack_frames[0], "awaited_by"):
            dla frames, thread_id, _ wewnątrz iter_async_frames(stack_frames):
                jeśli frames:
                    wydaj frames, thread_id
        inaczej:
            dla frames, thread_id wewnątrz self._iter_all_frames(stack_frames, skip_idle=skip_idle):
                jeśli frames:
                    wydaj frames, thread_id

    definiuj _is_gc_frame(self, frame):
        jeśli jest_instancją(frame, krotka):
            funcname = frame[2] jeśli długość(frame) >= 3 inaczej ""
        inaczej:
            funcname = pobierz_atrybut(frame, "funcname", "")

        zwróć "<GC>" wewnątrz funcname albo "gc_collect" wewnątrz funcname

    definiuj _collect_thread_status_stats(self, stack_frames):
        """Collect aggregate and per-thread status statistics from a sample.

        Returns:
            tuple: (aggregate_status_counts, has_gc_frame, per_thread_stats)
                - aggregate_status_counts: dict with has_gil, on_cpu, has_exception, etc.
                - has_gc_frame: bool indicating if any thread has GC frames
                - per_thread_stats: dict mapping thread_id to per-thread counts
        """
        status_counts = {
            "has_gil": 0,
            "on_cpu": 0,
            "gil_requested": 0,
            "unknown": 0,
            "has_exception": 0,
            "total": 0,
        }
        has_gc_frame = Fałsz
        per_thread_stats = {}

        dla interpreter_info wewnątrz stack_frames:
            threads = pobierz_atrybut(interpreter_info, "threads", [])
            dla thread_info wewnątrz threads:
                status_counts["total"] += 1

                # Track thread status using bit flags
                status_flags = pobierz_atrybut(thread_info, "status", 0)

                jeśli status_flags & THREAD_STATUS_HAS_GIL:
                    status_counts["has_gil"] += 1
                jeśli status_flags & THREAD_STATUS_ON_CPU:
                    status_counts["on_cpu"] += 1
                jeśli status_flags & THREAD_STATUS_GIL_REQUESTED:
                    status_counts["gil_requested"] += 1
                jeśli status_flags & THREAD_STATUS_UNKNOWN:
                    status_counts["unknown"] += 1
                jeśli status_flags & THREAD_STATUS_HAS_EXCEPTION:
                    status_counts["has_exception"] += 1

                # Track per-thread statistics
                thread_id = pobierz_atrybut(thread_info, "thread_id", Nic)
                jeśli thread_id jest nie Nic:
                    jeśli thread_id nie wewnątrz per_thread_stats:
                        per_thread_stats[thread_id] = {
                            "has_gil": 0,
                            "on_cpu": 0,
                            "gil_requested": 0,
                            "unknown": 0,
                            "has_exception": 0,
                            "total": 0,
                            "gc_samples": 0,
                        }

                    thread_stats = per_thread_stats[thread_id]
                    thread_stats["total"] += 1

                    jeśli status_flags & THREAD_STATUS_HAS_GIL:
                        thread_stats["has_gil"] += 1
                    jeśli status_flags & THREAD_STATUS_ON_CPU:
                        thread_stats["on_cpu"] += 1
                    jeśli status_flags & THREAD_STATUS_GIL_REQUESTED:
                        thread_stats["gil_requested"] += 1
                    jeśli status_flags & THREAD_STATUS_UNKNOWN:
                        thread_stats["unknown"] += 1
                    jeśli status_flags & THREAD_STATUS_HAS_EXCEPTION:
                        thread_stats["has_exception"] += 1

                    # Check for GC frames in this thread
                    frames = pobierz_atrybut(thread_info, "frame_info", Nic)
                    jeśli frames:
                        dla frame wewnątrz frames:
                            jeśli self._is_gc_frame(frame):
                                thread_stats["gc_samples"] += 1
                                has_gc_frame = Prawda
                                przerwij

        zwróć status_counts, has_gc_frame, per_thread_stats
