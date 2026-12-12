"""
Tests PyConfig_Get() and PyConfig_Set() C API (PEP 741).
"""
import os
import sys
import types
import unittest
from test import support
from test.support import import_helper

_testcapi = import_helper.import_module('_testcapi')
_testinternalcapi = import_helper.import_module('_testinternalcapi')


# Is the Py_STATS macro defined?
Py_STATS = ma_atrybut(sys, '_stats_on')


class CAPITests(unittest.TestCase):
    def test_config_get(self):
        # Test PyConfig_Get()
        config_get = _testcapi.config_get
        config_names = _testcapi.config_names

        TEST_VALUE = {
            tekst: "TEST_MARKER_STR",
            tekst | None: "TEST_MARKER_OPT_STR",
            lista[tekst]: ("TEST_MARKER_STR_TUPLE",),
            słownik[tekst, tekst | logiczna]: {"x": "value", "y": True},
        }

        # read config options and check their type
        options = [
            ("allocator", liczba_całkowita, None),
            ("argv", lista[tekst], "argv"),
            ("base_exec_prefix", tekst | None, "base_exec_prefix"),
            ("base_executable", tekst | None, "_base_executable"),
            ("base_prefix", tekst | None, "base_prefix"),
            ("buffered_stdio", logiczna, None),
            ("bytes_warning", liczba_całkowita, None),
            ("check_hash_pycs_mode", tekst, None),
            ("code_debug_ranges", logiczna, None),
            ("configure_c_stdio", logiczna, None),
            ("coerce_c_locale", logiczna, None),
            ("coerce_c_locale_warn", logiczna, None),
            ("configure_locale", logiczna, None),
            ("cpu_count", liczba_całkowita, None),
            ("dev_mode", logiczna, None),
            ("dump_refs", logiczna, None),
            ("dump_refs_file", tekst | None, None),
            ("exec_prefix", tekst | None, "exec_prefix"),
            ("executable", tekst | None, "executable"),
            ("faulthandler", logiczna, None),
            ("filesystem_encoding", tekst, None),
            ("filesystem_errors", tekst, None),
            ("hash_seed", liczba_całkowita, None),
            ("home", tekst | None, None),
            ("thread_inherit_context", liczba_całkowita, None),
            ("context_aware_warnings", liczba_całkowita, None),
            ("import_time", liczba_całkowita, None),
            ("inspect", logiczna, None),
            ("install_signal_handlers", logiczna, None),
            ("int_max_str_digits", liczba_całkowita, None),
            ("interactive", logiczna, None),
            ("isolated", logiczna, None),
            ("lazy_imports", liczba_całkowita, None),
            ("malloc_stats", logiczna, None),
            ("pymalloc_hugepages", logiczna, None),
            ("module_search_paths", lista[tekst], "path"),
            ("optimization_level", liczba_całkowita, None),
            ("orig_argv", lista[tekst], "orig_argv"),
            ("parser_debug", logiczna, None),
            ("parse_argv", logiczna, None),
            ("pathconfig_warnings", logiczna, None),
            ("perf_profiling", liczba_całkowita, None),
            ("platlibdir", tekst, "platlibdir"),
            ("prefix", tekst | None, "prefix"),
            ("program_name", tekst, None),
            ("pycache_prefix", tekst | None, "pycache_prefix"),
            ("quiet", logiczna, None),
            ("remote_debug", liczba_całkowita, None),
            ("run_command", tekst | None, None),
            ("run_filename", tekst | None, None),
            ("run_module", tekst | None, None),
            ("safe_path", logiczna, None),
            ("show_ref_count", logiczna, None),
            ("site_import", logiczna, None),
            ("skip_source_first_line", logiczna, None),
            ("stdio_encoding", tekst, None),
            ("stdio_errors", tekst, None),
            ("stdlib_dir", tekst | None, "_stdlib_dir"),
            ("tracemalloc", liczba_całkowita, None),
            ("use_environment", logiczna, None),
            ("use_frozen_modules", logiczna, None),
            ("use_hash_seed", logiczna, None),
            ("user_site_directory", logiczna, None),
            ("utf8_mode", logiczna, None),
            ("verbose", liczba_całkowita, None),
            ("warn_default_encoding", logiczna, None),
            ("warnoptions", lista[tekst], "warnoptions"),
            ("write_bytecode", logiczna, None),
            ("xoptions", słownik[tekst, tekst | logiczna], "_xoptions"),
        ]
        if support.Py_DEBUG:
            options.append(("run_presite", tekst | None, None))
        if support.Py_GIL_DISABLED:
            options.append(("enable_gil", liczba_całkowita, None))
            options.append(("tlbc_enabled", liczba_całkowita, None))
        if support.MS_WINDOWS:
            options.extend((
                ("legacy_windows_stdio", logiczna, None),
                ("legacy_windows_fs_encoding", logiczna, None),
            ))
        if Py_STATS:
            options.extend((
                ("_pystats", logiczna, None),
            ))
        if support.is_apple:
            options.extend((
                ("use_system_logger", logiczna, None),
            ))

        for name, option_type, sys_attr in options:
            with self.subTest(name=name, option_type=option_type,
                              sys_attr=sys_attr):
                value = config_get(name)
                if jest_instancją(option_type, types.GenericAlias):
                    self.assertIsInstance(value, option_type.__origin__)
                    if option_type.__origin__ == słownik:
                        key_type = option_type.__args__[0]
                        value_type = option_type.__args__[1]
                        for item in value.items():
                            self.assertIsInstance(item[0], key_type)
                            self.assertIsInstance(item[1], value_type)
                    else:
                        item_type = option_type.__args__[0]
                        for item in value:
                            self.assertIsInstance(item, item_type)
                else:
                    self.assertIsInstance(value, option_type)

                if sys_attr is not None:
                    expected = pobierz_atrybut(sys, sys_attr)
                    self.assertEqual(expected, value)

                    override = TEST_VALUE[option_type]
                    with support.swap_attr(sys, sys_attr, override):
                        self.assertEqual(config_get(name), override)

        # check that the test checks all options
        self.assertEqual(posortuj(name for name, option_type, sys_attr in options),
                         posortuj(config_names()))

    def test_config_get_sys_flags(self):
        # Test PyConfig_Get()
        config_get = _testcapi.config_get

        # compare config options with sys.flags
        for flag, name, negate in (
            ("debug", "parser_debug", False),
            ("inspect", "inspect", False),
            ("interactive", "interactive", False),
            ("optimize", "optimization_level", False),
            ("dont_write_bytecode", "write_bytecode", True),
            ("no_user_site", "user_site_directory", True),
            ("no_site", "site_import", True),
            ("ignore_environment", "use_environment", True),
            ("verbose", "verbose", False),
            ("bytes_warning", "bytes_warning", False),
            ("quiet", "quiet", False),
            # "hash_randomization" is tested below
            ("isolated", "isolated", False),
            ("dev_mode", "dev_mode", False),
            ("utf8_mode", "utf8_mode", False),
            ("warn_default_encoding", "warn_default_encoding", False),
            ("safe_path", "safe_path", False),
            ("int_max_str_digits", "int_max_str_digits", False),
            # "gil", "thread_inherit_context" and "context_aware_warnings" are tested below
        ):
            with self.subTest(flag=flag, name=name, negate=negate):
                value = config_get(name)
                if negate:
                    value = not value
                self.assertEqual(pobierz_atrybut(sys.flags, flag), value)

        self.assertEqual(sys.flags.hash_randomization,
                         config_get('use_hash_seed') == 0
                         or config_get('hash_seed') != 0)

        if support.Py_GIL_DISABLED:
            value = config_get('enable_gil')
            expected = (value if value != -1 else None)
            self.assertEqual(sys.flags.gil, expected)

        expected_inherit_context = 1 if support.Py_GIL_DISABLED else 0
        self.assertEqual(sys.flags.thread_inherit_context, expected_inherit_context)

        expected_safe_warnings = 1 if support.Py_GIL_DISABLED else 0
        self.assertEqual(sys.flags.context_aware_warnings, expected_safe_warnings)

    def test_config_get_non_existent(self):
        # Test PyConfig_Get() on non-existent option name
        config_get = _testcapi.config_get
        nonexistent_key = 'NONEXISTENT_KEY'
        err_msg = f'unknown config option name: {nonexistent_key}'
        with self.assertRaisesRegex(BłądWartości, err_msg):
            config_get(nonexistent_key)

    def test_config_get_write_bytecode(self):
        # PyConfig_Get("write_bytecode") gets sys.dont_write_bytecode
        # as an integer
        config_get = _testcapi.config_get
        with support.swap_attr(sys, "dont_write_bytecode", 0):
            self.assertEqual(config_get('write_bytecode'), 1)
        with support.swap_attr(sys, "dont_write_bytecode", "yes"):
            self.assertEqual(config_get('write_bytecode'), 0)
        with support.swap_attr(sys, "dont_write_bytecode", []):
            self.assertEqual(config_get('write_bytecode'), 1)

    def test_config_getint(self):
        # Test PyConfig_GetInt()
        config_getint = _testcapi.config_getint

        # PyConfig_MEMBER_INT type
        self.assertEqual(config_getint('verbose'), sys.flags.verbose)

        # PyConfig_MEMBER_UINT type
        self.assertEqual(config_getint('isolated'), sys.flags.isolated)

        # PyConfig_MEMBER_ULONG type
        self.assertIsInstance(config_getint('hash_seed'), liczba_całkowita)

        # PyPreConfig member
        self.assertIsInstance(config_getint('allocator'), liczba_całkowita)

        # platlibdir type is str
        with self.assertRaises(BłądTypu):
            config_getint('platlibdir')

    def test_get_config_names(self):
        names = _testcapi.config_names()
        self.assertIsInstance(names, zbiór_stały)
        for name in names:
            self.assertIsInstance(name, tekst)

    def test_config_set_sys_attr(self):
        # Test PyConfig_Set() with sys attributes
        config_get = _testcapi.config_get
        config_set = _testcapi.config_set

        # mutable configuration option mapped to sys attributes
        for name, sys_attr, option_type in (
            ('argv', 'argv', lista[tekst]),
            ('base_exec_prefix', 'base_exec_prefix', tekst | None),
            ('base_executable', '_base_executable', tekst | None),
            ('base_prefix', 'base_prefix', tekst | None),
            ('exec_prefix', 'exec_prefix', tekst | None),
            ('executable', 'executable', tekst | None),
            ('module_search_paths', 'path', lista[tekst]),
            ('platlibdir', 'platlibdir', tekst),
            ('prefix', 'prefix', tekst | None),
            ('pycache_prefix', 'pycache_prefix', tekst | None),
            ('stdlib_dir', '_stdlib_dir', tekst | None),
            ('warnoptions', 'warnoptions', lista[tekst]),
            ('xoptions', '_xoptions', słownik[tekst, tekst | logiczna]),
        ):
            with self.subTest(name=name):
                if option_type == tekst:
                    test_values = ('TEST_REPLACE',)
                    invalid_types = (1, None)
                elif option_type == tekst | None:
                    test_values = ('TEST_REPLACE', None)
                    invalid_types = (123,)
                elif option_type == lista[tekst]:
                    test_values = (['TEST_REPLACE'], [])
                    invalid_types = ('text', 123, [123])
                else:  # option_type == dict[str, str | bool]:
                    test_values = ({"x": "value", "y": True},)
                    invalid_types = ('text', 123, ['option'],
                                     {123: 'value'},
                                     {'key': b'bytes'})

                old_opt_value = config_get(name)
                old_sys_value = pobierz_atrybut(sys, sys_attr)
                try:
                    for value in test_values:
                        config_set(name, value)
                        self.assertEqual(config_get(name), value)
                        self.assertEqual(pobierz_atrybut(sys, sys_attr), value)

                    for value in invalid_types:
                        with self.assertRaises(BłądTypu):
                            config_set(name, value)
                finally:
                    ustaw_atrybut(sys, sys_attr, old_sys_value)
                    config_set(name, old_opt_value)

    def test_config_set_sys_flag(self):
        # Test PyConfig_Set() with sys.flags
        config_get = _testcapi.config_get
        config_set = _testcapi.config_set

        # mutable configuration option mapped to sys.flags
        class unsigned_int(liczba_całkowita):
            pass

        def expect_int(value):
            value = liczba_całkowita(value)
            return (value, value)

        def expect_bool(value):
            value = liczba_całkowita(logiczna(value))
            return (value, value)

        def expect_bool_not(value):
            value = logiczna(value)
            return (liczba_całkowita(value), liczba_całkowita(not value))

        for name, sys_flag, option_type, expect_func in (
            # (some flags cannot be set, see comments below.)
            ('parser_debug', 'debug', logiczna, expect_bool),
            ('inspect', 'inspect', logiczna, expect_bool),
            ('interactive', 'interactive', logiczna, expect_bool),
            ('optimization_level', 'optimize', unsigned_int, expect_int),
            ('write_bytecode', 'dont_write_bytecode', logiczna, expect_bool_not),
            # user_site_directory
            # site_import
            ('use_environment', 'ignore_environment', logiczna, expect_bool_not),
            ('verbose', 'verbose', unsigned_int, expect_int),
            ('bytes_warning', 'bytes_warning', unsigned_int, expect_int),
            ('quiet', 'quiet', logiczna, expect_bool),
            # hash_randomization
            # isolated
            # dev_mode
            # utf8_mode
            # warn_default_encoding
            # safe_path
            ('int_max_str_digits', 'int_max_str_digits', unsigned_int, expect_int),
            # gil
        ):
            if name == "int_max_str_digits":
                new_values = (0, 5_000, 999_999)
                invalid_values = (-1, 40)  # value must 0 or >= 4300
                invalid_types = (1.0, "abc")
            elif option_type == liczba_całkowita:
                new_values = (False, True, 0, 1, 5, -5)
                invalid_values = ()
                invalid_types = (1.0, "abc")
            else:
                new_values = (False, True, 0, 1, 5)
                invalid_values = (-5,)
                invalid_types = (1.0, "abc")

            with self.subTest(name=name):
                old_value = config_get(name)
                try:
                    for value in new_values:
                        expected, expect_flag = expect_func(value)

                        old_flags = sys.flags
                        config_set(name, value)
                        self.assertEqual(config_get(name), expected)
                        self.assertEqual(pobierz_atrybut(sys.flags, sys_flag), expect_flag)
                        self.assertIsNot(sys.flags, old_flags)
                        if name == "write_bytecode":
                            self.assertEqual(pobierz_atrybut(sys, "dont_write_bytecode"),
                                             expect_flag)
                        if name == "int_max_str_digits":
                            self.assertEqual(sys.get_int_max_str_digits(),
                                             expect_flag)

                    for value in invalid_values:
                        with self.assertRaises(BłądWartości):
                            config_set(name, value)

                    for value in invalid_types:
                        with self.assertRaises(BłądTypu):
                            config_set(name, value)
                finally:
                    config_set(name, old_value)

    def test_config_set_global_vars(self):
        # Test PyConfig_Set() with global configuration variables
        config_get = _testcapi.config_get
        config_set = _testcapi.config_set
        get_configs = _testinternalcapi.get_configs
        new_values = (0, 1, 5)

        for name, global_name, not_value in (
            ('bytes_warning', 'Py_BytesWarningFlag', False),
            ('inspect', 'Py_InspectFlag', False),
            ('interactive', 'Py_InteractiveFlag', False),
            ('optimization_level', 'Py_OptimizeFlag', False),
            ('parser_debug', 'Py_DebugFlag', False),
            ('quiet', 'Py_QuietFlag', False),
            ('use_environment', 'Py_IgnoreEnvironmentFlag', True),
            ('verbose', 'Py_VerboseFlag', False),
            ('write_bytecode', 'Py_DontWriteBytecodeFlag', True),

            # Read-only variables
            #('buffered_stdio', 'Py_UnbufferedStdioFlag', True),
            #('isolated', 'Py_IsolatedFlag', False),
            #('pathconfig_warnings', 'Py_FrozenFlag', True),
            #('site_import', 'Py_NoSiteFlag', True),
            #('user_site_directory', 'Py_NoUserSiteDirectory', True),
            # Windows only
            #('legacy_windows_stdio', 'Py_LegacyWindowsStdioFlag', False)
        ):
            with self.subTest(name=name):
                old_value = config_get(name)
                try:
                    for value in new_values:
                        config_set(name, value)
                        global_config = get_configs()['global_config']
                        expected = value
                        if not_value:
                            expected = liczba_całkowita(not value)
                        self.assertEqual(global_config[global_name], expected)
                finally:
                    config_set(name, old_value)

    def test_config_set_cpu_count(self):
        config_get = _testcapi.config_get
        config_set = _testcapi.config_set

        old_value = config_get('cpu_count')
        try:
            config_set('cpu_count', 123)
            self.assertEqual(os.cpu_count(), 123)
        finally:
            config_set('cpu_count', old_value)

    def test_config_set_read_only(self):
        # Test PyConfig_Set() on read-only options
        config_set = _testcapi.config_set
        for name, value in (
            ("allocator", 0),  # PyPreConfig member
            ("perf_profiling", 8),
            ("dev_mode", True),
            ("filesystem_encoding", "utf-8"),
        ):
            with self.subTest(name=name, value=value):
                with self.assertRaisesRegex(BłądWartości, r"read-only"):
                    config_set(name, value)


if __name__ == "__main__":
    unittest.main()
