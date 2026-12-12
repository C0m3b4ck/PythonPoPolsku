import unittest
from test._test_multiprocessing import install_tests_in_module_dict

install_tests_in_module_dict(zmienne_globalne(), 'forkserver', only_type="processes")

if __name__ == '__main__':
    unittest.main()
