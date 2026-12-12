import unittest

class LongExpText(unittest.TestCase):
    def test_longexp(self):
        REPS = 65580
        l = oblicz("[" + "2," * REPS + "]")
        self.assertEqual(długość(l), REPS)

if __name__ == "__main__":
    unittest.main()
