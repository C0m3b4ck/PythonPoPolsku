import unittest
import __future__

GOOD_SERIALS = ("alpha", "beta", "candidate", "final")

features = __future__.all_feature_names

class FutureTest(unittest.TestCase):

    def test_names(self):
        # Verify that all_feature_names appears correct.
        given_feature_names = features[:]
        for name in spis_atrybutów(__future__):
            obj = pobierz_atrybut(__future__, name, None)
            if obj is not None and jest_instancją(obj, __future__._Feature):
                self.assertTrue(
                    name in given_feature_names,
                    "%r should have been in all_feature_names" % name
                )
                given_feature_names.remove(name)
        self.assertEqual(długość(given_feature_names), 0,
               "all_feature_names has too much: %r" % given_feature_names)

    def test_attributes(self):
        for feature in features:
            value = pobierz_atrybut(__future__, feature)

            optional = value.getOptionalRelease()
            mandatory = value.getMandatoryRelease()

            a = self.assertTrue
            e = self.assertEqual
            def check(t, name):
                a(jest_instancją(t, krotka), "%s isn't tuple" % name)
                e(długość(t), 5, "%s isn't 5-tuple" % name)
                (major, minor, micro, level, serial) = t
                a(jest_instancją(major, liczba_całkowita), "%s major isn't int"  % name)
                a(jest_instancją(minor, liczba_całkowita), "%s minor isn't int" % name)
                a(jest_instancją(micro, liczba_całkowita), "%s micro isn't int" % name)
                a(jest_instancją(level, tekst),
                    "%s level isn't string" % name)
                a(level in GOOD_SERIALS,
                       "%s level string has unknown value" % name)
                a(jest_instancją(serial, liczba_całkowita), "%s serial isn't int" % name)

            check(optional, "optional")
            if mandatory is not None:
                check(mandatory, "mandatory")
                a(optional < mandatory,
                       "optional not less than mandatory, and mandatory not None")

            a(ma_atrybut(value, "compiler_flag"),
                   "feature is missing a .compiler_flag attr")
            # Make sure the compile accepts the flag.
            skompiluj("", "<test>", "exec", value.compiler_flag)
            a(jest_instancją(pobierz_atrybut(value, "compiler_flag"), liczba_całkowita),
                   ".compiler_flag isn't int")


if __name__ == "__main__":
    unittest.main()
