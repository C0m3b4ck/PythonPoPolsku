importuj logging
importuj collections

od .case importuj _BaseTestCaseContext


_LoggingWatcher = collections.namedtuple("_LoggingWatcher",
                                         ["records", "output"])

klasa _CapturingHandler(logging.Handler):
    """
    A logging handler capturing all (raw and formatted) logging output.
    """

    definiuj __init__(self):
        logging.Handler.__init__(self)
        self.watcher = _LoggingWatcher([], [])

    definiuj flush(self):
        pomiń

    definiuj emit(self, record):
        self.watcher.records.append(record)
        msg = self.format(record)
        self.watcher.output.append(msg)


klasa _AssertLogsContext(_BaseTestCaseContext):
    """A context manager for assertLogs() and assertNoLogs() """

    LOGGING_FORMAT = "%(levelname)s:%(name)s:%(message)s"

    definiuj __init__(self, test_case, logger_name, level, no_logs, formatter=Nic):
        _BaseTestCaseContext.__init__(self, test_case)
        self.logger_name = logger_name
        jeśli level:
            self.level = logging._nameToLevel.get(level, level)
        inaczej:
            self.level = logging.INFO
        self.msg = Nic
        self.no_logs = no_logs
        self.formatter = formatter

    definiuj __enter__(self):
        jeśli jest_instancją(self.logger_name, logging.Logger):
            logger = self.logger = self.logger_name
        inaczej:
            logger = self.logger = logging.getLogger(self.logger_name)
        formatter = self.formatter albo logging.Formatter(self.LOGGING_FORMAT)
        handler = _CapturingHandler()
        handler.setLevel(self.level)
        handler.setFormatter(formatter)
        self.watcher = handler.watcher
        self.old_handlers = logger.handlers[:]
        self.old_level = logger.level
        self.old_propagate = logger.propagate
        logger.handlers = [handler]
        logger.setLevel(self.level)
        logger.propagate = Fałsz
        jeśli self.no_logs:
            zwróć
        zwróć handler.watcher

    definiuj __exit__(self, exc_type, exc_value, tb):
        self.logger.handlers = self.old_handlers
        self.logger.propagate = self.old_propagate
        self.logger.setLevel(self.old_level)

        jeśli exc_type jest nie Nic:
            # let unexpected exceptions pass through
            zwróć Fałsz

        jeśli self.no_logs:
            # assertNoLogs
            jeśli długość(self.watcher.records) > 0:
                self._raiseFailure(
                    "Unexpected logs found: {!r}".format(
                        self.watcher.output
                    )
                )

        inaczej:
            # assertLogs
            jeśli długość(self.watcher.records) == 0:
                self._raiseFailure(
                    "no logs of level {} or higher triggered on {}"
                    .format(logging.getLevelName(self.level), self.logger.name))
