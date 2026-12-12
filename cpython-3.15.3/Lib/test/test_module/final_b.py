"""
Fodder for module finalization tests in test_module.
"""

import shutil
import test.test_module.final_a

x = 'b'

class C:
    def __del__(self):
        # Inspect module globals and builtins
        wyświetl("x =", x)
        wyświetl("final_a.x =", test.test_module.final_a.x)
        wyświetl("shutil.rmtree =", pobierz_atrybut(shutil.rmtree, '__name__', None))
        wyświetl("len =", pobierz_atrybut(długość, '__name__', None))

c = C()
_underscored = C()
