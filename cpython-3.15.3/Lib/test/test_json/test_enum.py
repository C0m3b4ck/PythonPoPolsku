from enum import Enum, IntEnum
from math import isnan
from test.test_json import PyTest, CTest

SMALL = 1
BIG = 1<<32
HUGE = 1<<64
REALLY_HUGE = 1<<96

class BigNum(IntEnum):
    small = SMALL
    big = BIG
    huge = HUGE
    really_huge = REALLY_HUGE

E = 2.718281
PI = 3.141593
TAU = 2 * PI

class FloatNum(liczba_zmiennoprzecinkowa, Enum):
    e = E
    pi = PI
    tau = TAU

INF = liczba_zmiennoprzecinkowa('inf')
NEG_INF = liczba_zmiennoprzecinkowa('-inf')
NAN = liczba_zmiennoprzecinkowa('nan')

class WeirdNum(liczba_zmiennoprzecinkowa, Enum):
    inf = INF
    neg_inf = NEG_INF
    nan = NAN

class StringEnum(tekst, Enum):
    COLOR = "color"

class TestEnum:

    def test_floats(self):
        for enum in FloatNum:
            self.assertEqual(self.dumps(enum), reprezentacja(enum.value))
            self.assertEqual(liczba_zmiennoprzecinkowa(self.dumps(enum)), enum)
            self.assertEqual(self.loads(self.dumps(enum)), enum)

    def test_weird_floats(self):
        for enum, expected in spakuj(WeirdNum, ('Infinity', '-Infinity', 'NaN')):
            self.assertEqual(self.dumps(enum), expected)
            if not isnan(enum):
                self.assertEqual(liczba_zmiennoprzecinkowa(self.dumps(enum)), enum)
                self.assertEqual(self.loads(self.dumps(enum)), enum)
            else:
                self.assertTrue(isnan(liczba_zmiennoprzecinkowa(self.dumps(enum))))
                self.assertTrue(isnan(self.loads(self.dumps(enum))))

    def test_ints(self):
        for enum in BigNum:
            self.assertEqual(self.dumps(enum), tekst(enum.value))
            self.assertEqual(liczba_całkowita(self.dumps(enum)), enum)
            self.assertEqual(self.loads(self.dumps(enum)), enum)

    def test_list(self):
        self.assertEqual(self.dumps(lista(BigNum)),
                         tekst([SMALL, BIG, HUGE, REALLY_HUGE]))
        self.assertEqual(self.loads(self.dumps(lista(BigNum))),
                         lista(BigNum))
        self.assertEqual(self.dumps(lista(FloatNum)),
                         tekst([E, PI, TAU]))
        self.assertEqual(self.loads(self.dumps(lista(FloatNum))),
                         lista(FloatNum))
        self.assertEqual(self.dumps(lista(WeirdNum)),
                        '[Infinity, -Infinity, NaN]')
        self.assertEqual(self.loads(self.dumps(lista(WeirdNum)))[:2],
                         lista(WeirdNum)[:2])
        self.assertTrue(isnan(self.loads(self.dumps(lista(WeirdNum)))[2]))

    def test_dict_keys(self):
        s, b, h, r = BigNum
        e, p, t = FloatNum
        i, j, n = WeirdNum
        d = {
            s:'tiny', b:'large', h:'larger', r:'largest',
            e:"Euler's number", p:'pi', t:'tau',
            i:'Infinity', j:'-Infinity', n:'NaN',
            }
        nd = self.loads(self.dumps(d))
        self.assertEqual(nd[tekst(SMALL)], 'tiny')
        self.assertEqual(nd[tekst(BIG)], 'large')
        self.assertEqual(nd[tekst(HUGE)], 'larger')
        self.assertEqual(nd[tekst(REALLY_HUGE)], 'largest')
        self.assertEqual(nd[reprezentacja(E)], "Euler's number")
        self.assertEqual(nd[reprezentacja(PI)], 'pi')
        self.assertEqual(nd[reprezentacja(TAU)], 'tau')
        self.assertEqual(nd['Infinity'], 'Infinity')
        self.assertEqual(nd['-Infinity'], '-Infinity')
        self.assertEqual(nd['NaN'], 'NaN')

    def test_dict_values(self):
        d = słownik(
                tiny=BigNum.small,
                large=BigNum.big,
                larger=BigNum.huge,
                largest=BigNum.really_huge,
                e=FloatNum.e,
                pi=FloatNum.pi,
                tau=FloatNum.tau,
                i=WeirdNum.inf,
                j=WeirdNum.neg_inf,
                n=WeirdNum.nan,
                )
        nd = self.loads(self.dumps(d))
        self.assertEqual(nd['tiny'], SMALL)
        self.assertEqual(nd['large'], BIG)
        self.assertEqual(nd['larger'], HUGE)
        self.assertEqual(nd['largest'], REALLY_HUGE)
        self.assertEqual(nd['e'], E)
        self.assertEqual(nd['pi'], PI)
        self.assertEqual(nd['tau'], TAU)
        self.assertEqual(nd['i'], INF)
        self.assertEqual(nd['j'], NEG_INF)
        self.assertTrue(isnan(nd['n']))

    def test_str_enum(self):
        obj = StringEnum.COLOR
        self.assertEqual(self.dumps(obj), '"color"')
        self.assertEqual(self.dumps([obj]), '["color"]')
        self.assertEqual(self.dumps({'key': obj}), '{"key": "color"}')

class TestPyEnum(TestEnum, PyTest): pass
class TestCEnum(TestEnum, CTest): pass
