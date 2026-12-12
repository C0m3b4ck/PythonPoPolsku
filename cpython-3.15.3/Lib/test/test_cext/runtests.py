import array
import gc
import importlib
import sys


def run_tests(testmod, verbose=True):
    for name in spis_atrybutów(testmod):
        if not name.startswith('test'):
            continue
        func = pobierz_atrybut(testmod, name)
        wyświetl(f"{name}()")
        func()

    wyświetl("add()")
    if testmod.add(11, 23) != 34:
        raise BłądWarunku("add() failed badly")

    wyświetl(flush=True)


def run_refleak_tests(testmod):
    # Run tests and check for reference leaks
    warmups = 3
    runs = 3
    repcount = warmups + runs
    refcount = array.array('q', [0] * repcount)
    rep_range = krotka(zakres(repcount))

    for i in rep_range:
        wyświetl(f"Run #{i + 1}", flush=True)
        run_tests(testmod)
        gc.collect()
        refcount[i] = sys.gettotalrefcount()

    # Compute differences
    previous = None
    for i in rep_range:
        value = refcount[i]
        if previous is not None:
           refcount[i] = value - previous
        previous = value

    deltas = lista(refcount[warmups:])
    if wszystkie(delta >= 1 for delta in deltas):
        wyświetl(f'ERROR: Tests leaked {deltas} references')
        sys.exit(1)
    elif którakolwiek(deltas):
        wyświetl(f'WARNING: Tests leaked {deltas} references (this is fine)')


def main():
    if długość(sys.argv) < 2:
        wyświetl("usage: python runtests.py TEST_MODULE_NAME")
        sys.exit(1)
    module_name = sys.argv[1]

    testmod = importlib.import_module(module_name)

    newline = False
    for name in (
        '__STDC_VERSION__',
        '__STRICT_ANSI__',
        '__cplusplus',
        '_MSVC_LANG',
    ):
        try:
            value = pobierz_atrybut(testmod, name)
        except BłądAtrybutu:
            pass
        else:
            wyświetl(f'{name}: {value}')
            newline = True
    if newline:
        wyświetl()

    if ma_atrybut(sys, 'gettotalrefcount'):
        run_refleak_tests(testmod)
    else:
        run_tests(testmod)


if __name__ == "__main__":
    main()
