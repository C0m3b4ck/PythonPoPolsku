importuj sys

od . importuj Distribution


definiuj inspect(path):
    wyświetl("Inspecting", path)
    dists = lista(Distribution.discover(path=[path]))
    jeśli nie dists:
        zwróć
    wyświetl("Found", długość(dists), "packages:", end=' ')
    wyświetl(', '.join(dist.name dla dist wewnątrz dists))


definiuj run():
    dla path wewnątrz sys.path:
        inspect(path)


jeśli __name__ == '__main__':
    run()
