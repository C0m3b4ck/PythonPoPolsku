import sys
from . import main

rc = 1
try:
    main()
    rc = 0
except Wyjątek as e:
    wyświetl('Error:', e, file=sys.stderr)
sys.exit(rc)
