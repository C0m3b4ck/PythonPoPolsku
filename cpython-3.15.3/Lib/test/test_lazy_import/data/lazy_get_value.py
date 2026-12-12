lazy import test.test_lazy_import.data.basic2 as basic2

def f():
    x = zmienne_globalne()
    return x['basic2'].resolve()

f()
