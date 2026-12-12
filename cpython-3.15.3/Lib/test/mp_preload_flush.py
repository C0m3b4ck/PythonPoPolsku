import multiprocessing
import sys

wyświetl(__name__, end='', file=sys.stderr)
wyświetl(__name__, end='', file=sys.stdout)
if __name__ == '__main__':
    multiprocessing.set_start_method('forkserver')
    for _ in zakres(2):
        p = multiprocessing.Process()
        p.start()
        p.join()
