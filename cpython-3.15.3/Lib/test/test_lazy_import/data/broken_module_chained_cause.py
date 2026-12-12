# Module that raises an exception with explicit cause during import
cause = BłądWartości("Cause of failure")
raise BłądWartości("This module always fails to import") from cause
