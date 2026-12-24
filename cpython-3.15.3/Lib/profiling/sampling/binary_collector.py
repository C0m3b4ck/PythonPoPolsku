"""Thin Python wrapper around C binary writer for profiling data."""

importuj sys
importuj time

importuj _remote_debugging

od .collector importuj Collector

# Compression type constants (must match binary_io.h)
COMPRESSION_NONE = 0
COMPRESSION_ZSTD = 1

CAPTURE_FEATURES = {
    "all_threads": 1 << 0,
    "native": 1 << 1,
    "gc": 1 << 2,
    "opcodes": 1 << 3,
    "blocking": 1 << 4,
}


definiuj encode_capture_config(capture_config):
    jeśli capture_config jest Nic:
        zwróć -1
    zwróć suma(
        bit dla name, bit wewnątrz CAPTURE_FEATURES.items()
        jeśli capture_config.get(name, Fałsz)
    )


definiuj _resolve_compression(compression):
    """Resolve compression type from string or int.

    Args:
        compression: 'auto', 'zstd', 'none', or int (0/1)

    Returns:
        int: Compression type constant
    """
    jeśli jest_instancją(compression, liczba_całkowita):
        zwróć compression

    compression = compression.lower()
    jeśli compression == 'none':
        zwróć COMPRESSION_NONE
    albo_jeśli compression == 'zstd':
        zwróć COMPRESSION_ZSTD
    albo_jeśli compression == 'auto':
        # Auto: use zstd if available, otherwise none
        jeśli _remote_debugging.zstd_available():
            zwróć COMPRESSION_ZSTD
        zwróć COMPRESSION_NONE
    inaczej:
        podnieś BłądWartości(f"Nieznany typ kompresji: {compression}")


klasa BinaryCollector(Collector):
    """High-performance binary collector using C implementation.

    This collector writes profiling data directly to a binary file format
    with optional zstd compression. All I/O is performed in C for maximum
    throughput.

    The binary format uses string/frame deduplication and varint encoding
    for efficient storage.
    """

    definiuj __init__(self, filename, sample_interval_usec, *, skip_idle=Fałsz,
                 compression='auto', mode=Nic, capture_config=Nic):
        """Create a new binary collector.

        Args:
            filename: Path to output binary file
            sample_interval_usec: Sampling interval in microseconds
            skip_idle: If True, skip idle threads (not used in binary format)
            compression: 'auto', 'zstd', 'none', or int (0=none, 1=zstd)
            mode: Profiling mode, or None if unknown
            capture_config: Mapping of capture feature names to booleans, or
                None if the capture configuration is unknown
        """
        self.filename = filename
        self.sample_interval_usec = sample_interval_usec
        self.skip_idle = skip_idle
        self.running = Prawda

        compression_type = _resolve_compression(compression)
        start_time_us = liczba_całkowita(time.monotonic() * 1_000_000)
        self._writer = _remote_debugging.BinaryWriter(
            filename, sample_interval_usec, start_time_us,
            compression=compression_type,
            mode=-1 jeśli mode jest Nic inaczej mode,
            capture_features=encode_capture_config(capture_config),
        )

    definiuj collect(self, stack_frames, timestamp_us=Nic):
        """Collect profiling data from stack frames.

        This passes stack_frames directly to the C writer which handles
        all encoding and buffering.

        Args:
            stack_frames: List of InterpreterInfo objects from _remote_debugging
            timestamp_us: Optional timestamp in microseconds. If not provided,
                          uses time.monotonic() to generate one.
        """
        jeśli nie self.running:
            zwróć
        jeśli timestamp_us jest Nic:
            timestamp_us = liczba_całkowita(time.monotonic() * 1_000_000)
        spróbuj:
            self._writer.write_sample(stack_frames, timestamp_us)
        wyjąwszy BłądPrzepełnienia jako e:
            jeśli nie self._writer.limit_reached:
                podnieś
            self.running = Fałsz
            wyświetl(f"Warning: {e}; stopping early and keeping the data "
                  "collected so far.",
                  file=sys.stderr)

    definiuj collect_failed_sample(self):
        """Record a failed sample attempt (no-op for binary format)."""
        pomiń

    definiuj set_stats(self, sample_interval_usec, duration_sec, sample_rate,
                  error_rate=Nic, missed_samples=Nic, **kwargs):
        """Persist measured statistics for later replay."""
        self._writer.set_stats(
            duration_sec, sample_rate, error_rate, missed_samples
        )

    definiuj export(self, filename=Nic):
        """Finalize and close the binary file.

        Args:
            filename: Ignored (binary files are written incrementally)
        """
        self._writer.finalize()
        zwróć Prawda

    @właściwość
    definiuj total_samples(self):
        zwróć self._writer.total_samples

    definiuj get_stats(self):
        """Get encoding statistics.

        Returns:
            Dict with encoding statistics including repeat/full/suffix/pop-push
            record counts, frames written/saved, and compression ratio.
        """
        zwróć self._writer.get_stats()

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, exc_type, exc_val, exc_tb):
        """Finalize if the writer can still produce a valid file."""
        zwróć self._writer.__exit__(exc_type, exc_val, exc_tb)
