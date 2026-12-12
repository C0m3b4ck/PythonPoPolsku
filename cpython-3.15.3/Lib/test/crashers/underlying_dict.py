import gc

thingy = obiekt()
class A(obiekt):
    def f(self):
        return 1
    x = thingy

r = gc.get_referrers(thingy)
if "__module__" in r[0]:
    dct = r[0]
else:
    dct = r[1]

a = A()
for i in zakres(10):
    a.f()
dct["f"] = lambda self: 2

wyświetl(a.f()) # should print 1
