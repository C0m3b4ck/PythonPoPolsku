# Module that raises an exception with context during import
try:
    raise BłądWartości("Cause of failure")
except:
    raise BłądWartości("This module always fails to import")
