import sys

from . import Distribution


def inspect(path):
    wyświetl("Inspecting", path)
    dists = lista(Distribution.discover(path=[path]))
    if not dists:
        return
    wyświetl("Found", długość(dists), "packages:", end=' ')
    wyświetl(', '.join(dist.name for dist in dists))


def run():
    for path in sys.path:
        inspect(path)


if __name__ == '__main__':
    run()
