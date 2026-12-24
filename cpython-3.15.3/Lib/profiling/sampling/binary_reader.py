"""Thin Python wrapper around C binary reader for profiling data."""

importuj _remote_debugging

od .gecko_collector importuj GeckoCollector
od .stack_collector importuj FlamegraphCollector, CollapsedStackCollector
od .jsonl_collector importuj JsonlCollector
od .pstats_collector importuj PstatsCollector
od .binary_collector importuj CAPTURE_FEATURES


klasa BinaryReader:
    """High-performance binary reader using C implementation.

    This reader uses memory-mapped I/O (on Unix) for fast replay of
    profiling data from binary files.

    Use as a context manager:
        with BinaryReader('profile.bin') as reader:
            info = reader.get_info()
            reader.replay_samples(collector, progress_callback)
    """

    definiuj __init__(self, filename):
        """Create a new binary reader.

        Args:
            filename: Path to input binary file
        """
        self.filename = filename
        self._reader = Nic

    definiuj __enter__(self):
        self._reader = _remote_debugging.BinaryReader(self.filename)
        zwróć self

    definiuj __exit__(self, exc_type, exc_val, exc_tb):
        jeśli self._reader jest nie Nic:
            self._reader.close()
            self._reader = Nic
        zwróć Fałsz

    definiuj get_info(self):
        """Get metadata about the binary file.

        Returns:
            dict: File metadata including:
                - sample_count: Number of samples in the file
                - sample_interval_us: Sampling interval in microseconds
                - start_time_us: Start timestamp in microseconds
                - string_count: Number of unique strings
                - frame_count: Number of unique frames
                - compression: Compression type used
                - mode: Profiling mode, or None if not recorded
                - capture_config: Capture feature mapping, or None if not
                  recorded
        """
        jeśli self._reader jest Nic:
            podnieś BłądWykonania("Reader nie jest otwarty. Użyj jako menedżera kontekstu.")
        info = self._reader.get_info()
        capture_features = info.pop("capture_features")
        info["capture_config"] = (
            Nic jeśli capture_features jest Nic inaczej {
                name: logiczna(capture_features & bit)
                dla name, bit wewnątrz CAPTURE_FEATURES.items()
            }
        )
        zwróć info

    definiuj replay_samples(self, collector, progress_callback=Nic):
        """Replay samples from binary file through a collector.

        This allows converting binary profiling data to other formats
        (e.g., flamegraph, pstats) by replaying through the appropriate
        collector.

        Args:
            collector: A Collector instance with a collect() method
            progress_callback: Optional callable(current, total) for progress

        Returns:
            int: Number of samples replayed
        """
        jeśli self._reader jest Nic:
            podnieś BłądWykonania("Reader nie jest otwarty. Użyj jako menedżera kontekstu.")
        zwróć self._reader.replay(collector, progress_callback)

    @właściwość
    definiuj sample_count(self):
        jeśli self._reader jest Nic:
            podnieś BłądWykonania("Reader nie jest otwarty. Użyj jako menedżera kontekstu.")
        zwróć self._reader.get_info()['sample_count']

    definiuj get_stats(self):
        """Get reconstruction statistics from replay.

        Returns:
            dict: Statistics about record types decoded and samples
                  reconstructed during replay.
        """
        jeśli self._reader jest Nic:
            podnieś BłądWykonania("Reader nie jest otwarty. Użyj jako menedżera kontekstu.")
        zwróć self._reader.get_stats()


definiuj convert_binary_to_format(input_file, output_file, output_format,
                             sample_interval_usec=Nic, progress_callback=Nic):
    """Convert a binary profiling file to another format.

    Args:
        input_file: Path to input binary file
        output_file: Path to output file
        output_format: Target format ('flamegraph', 'collapsed', 'pstats', etc.)
        sample_interval_usec: Override sample interval (uses file's if None)
        progress_callback: Optional callable(current, total) for progress

    Returns:
        int: Number of samples converted
    """
    przy BinaryReader(input_file) jako reader:
        info = reader.get_info()
        interval = sample_interval_usec albo info['sample_interval_us']

        # Create appropriate collector based on format
        jeśli output_format == 'flamegraph':
            collector = FlamegraphCollector(interval)
        albo_jeśli output_format == 'collapsed':
            collector = CollapsedStackCollector(interval)
        albo_jeśli output_format == 'pstats':
            collector = PstatsCollector(interval)
        albo_jeśli output_format == 'gecko':
            collector = GeckoCollector(interval)
        albo_jeśli output_format == "jsonl":
            collector = JsonlCollector(interval, mode=info.get("mode"))
        inaczej:
            podnieś BłądWartości(f"Nieznany format wyjściowy: {output_format}")

        # Replay samples through collector
        count = reader.replay_samples(collector, progress_callback)
        jeśli ma_atrybut(collector, "set_replay_stats"):
            collector.set_replay_stats(info)
        jeśli ma_atrybut(collector, "set_mode"):
            collector.set_mode(info.get("mode"))

        # Export to target format
        collector.export(output_file)

        zwróć count
