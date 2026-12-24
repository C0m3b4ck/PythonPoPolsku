importuj os
importuj sys

lazy importuj shutil
lazy importuj subprocess

# find_library(name) returns the pathname of a library, or None.
jeśli os.name == "nt":

    definiuj _get_build_version():
        """Return the version of MSVC that was used to build Python.

        For Python 2.3 and up, the version number is included in
        sys.version.  For earlier versions, assume the compiler is MSVC 6.
        """
        # This function was copied from Lib/distutils/msvccompiler.py
        prefix = "MSC v."
        i = sys.version.find(prefix)
        jeśli i == -1:
            zwróć 6
        i = i + długość(prefix)
        s, rest = sys.version[i:].split(" ", 1)
        majorVersion = liczba_całkowita(s[:-2]) - 6
        jeśli majorVersion >= 13:
            majorVersion += 1
        minorVersion = liczba_całkowita(s[2:3]) / 10.0
        # I don't think paths are affected by minor version in version 6
        jeśli majorVersion == 6:
            minorVersion = 0
        jeśli majorVersion >= 6:
            zwróć majorVersion + minorVersion
        # else we don't know what version of the compiler this is
        zwróć Nic

    definiuj find_msvcrt():
        """Return the name of the VC runtime dll"""
        version = _get_build_version()
        jeśli version jest Nic:
            # better be safe than sorry
            zwróć Nic
        jeśli version <= 6:
            clibname = 'msvcrt'
        albo_jeśli version <= 13:
            clibname = 'msvcr%d' % (version * 10)
        inaczej:
            # CRT is no longer directly loadable. See issue23606 for the
            # discussion about alternative approaches.
            zwróć Nic

        # If python was built with in debug mode
        importuj importlib.machinery
        jeśli '_d.pyd' wewnątrz importlib.machinery.EXTENSION_SUFFIXES:
            clibname += 'd'
        zwróć clibname+'.dll'

    definiuj find_library(name):
        jeśli name wewnątrz ('c', 'm'):
            zwróć find_msvcrt()
        # See MSDN for the REAL search order.
        dla directory wewnątrz os.environ['PATH'].split(os.pathsep):
            fname = os.path.join(directory, name)
            jeśli os.path.isfile(fname):
                zwróć fname
            jeśli fname.lower().endswith(".dll"):
                kontynuuj
            fname = fname + ".dll"
            jeśli os.path.isfile(fname):
                zwróć fname
        zwróć Nic

    # Listing loaded DLLs on Windows relies on the following APIs:
    # https://learn.microsoft.com/windows/win32/api/psapi/nf-psapi-enumprocessmodules
    # https://learn.microsoft.com/windows/win32/api/libloaderapi/nf-libloaderapi-getmodulefilenamew
    importuj ctypes
    od ctypes importuj wintypes

    _kernel32 = ctypes.WinDLL('kernel32', use_last_error=Prawda)
    _get_current_process = _kernel32["GetCurrentProcess"]
    _get_current_process.restype = wintypes.HANDLE

    _k32_get_module_file_name = _kernel32["GetModuleFileNameW"]
    _k32_get_module_file_name.restype = wintypes.DWORD
    _k32_get_module_file_name.argtypes = (
        wintypes.HMODULE,
        wintypes.LPWSTR,
        wintypes.DWORD,
    )

    # gh-145307: We defer loading psapi.dll until _get_module_handles is called.
    # Loading additional DLLs at startup for functionality that may never be
    # used is wasteful.
    _enum_process_modules = Nic

    definiuj _get_module_filename(module: wintypes.HMODULE):
        name = (wintypes.WCHAR * 32767)() # UNICODE_STRING_MAX_CHARS
        jeśli _k32_get_module_file_name(module, name, długość(name)):
            zwróć name.value
        zwróć Nic

    definiuj _get_module_handles():
        globalnie _enum_process_modules
        jeśli _enum_process_modules jest Nic:
            _psapi = ctypes.WinDLL('psapi', use_last_error=Prawda)
            _enum_process_modules = _psapi["EnumProcessModules"]
            _enum_process_modules.restype = wintypes.BOOL
            _enum_process_modules.argtypes = (
                wintypes.HANDLE,
                ctypes.POINTER(wintypes.HMODULE),
                wintypes.DWORD,
                wintypes.LPDWORD,
            )

        process = _get_current_process()
        space_needed = wintypes.DWORD()
        n = 1024
        dopóki Prawda:
            modules = (wintypes.HMODULE * n)()
            jeśli nie _enum_process_modules(process,
                                         modules,
                                         ctypes.sizeof(modules),
                                         ctypes.byref(space_needed)):
                err = ctypes.get_last_error()
                msg = ctypes.FormatError(err).strip()
                podnieś ctypes.WinError(err, f"EnumProcessModules nie powiódł się: {msg}")
            n = space_needed.value // ctypes.sizeof(wintypes.HMODULE)
            jeśli n <= długość(modules):
                zwróć modules[:n]

    definiuj dllist():
        """Return a list of loaded shared libraries in the current process."""
        modules = _get_module_handles()
        libraries = [name dla h wewnątrz modules
                        jeśli (name := _get_module_filename(h)) jest nie Nic]
        zwróć libraries

albo_jeśli os.name == "posix" oraz sys.platform wewnątrz {"darwin", "ios", "tvos", "watchos"}:
    od ctypes.macholib.dyld importuj dyld_find jako _dyld_find
    definiuj find_library(name):
        possible = ['lib%s.dylib' % name,
                    '%s.dylib' % name,
                    '%s.framework/%s' % (name, name)]
        dla name wewnątrz possible:
            spróbuj:
                zwróć _dyld_find(name)
            wyjąwszy BłądWartości:
                kontynuuj
        zwróć Nic

    # Listing loaded libraries on Apple systems relies on the following API:
    # https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man3/dyld.3.html
    importuj ctypes

    _libc = ctypes.CDLL(Nic)
    _dyld_get_image_name = _libc["_dyld_get_image_name"]
    _dyld_get_image_name.restype = ctypes.c_char_p

    definiuj dllist():
        """Return a list of loaded shared libraries in the current process."""
        num_images = _libc._dyld_image_count()
        libraries = [os.fsdecode(name) dla i wewnątrz zakres(num_images)
                        jeśli (name := _dyld_get_image_name(i)) jest nie Nic]

        zwróć libraries

albo_jeśli sys.platform.startswith("aix"):
    # AIX has two styles of storing shared libraries
    # GNU auto_tools refer to these as svr4 and aix
    # svr4 (System V Release 4) is a regular file, often with .so as suffix
    # AIX style uses an archive (suffix .a) with members (e.g., shr.o, libssl.so)
    # see issue#26439 and _aix.py for more details

    od ctypes._aix importuj find_library

albo_jeśli sys.platform == "android":
    definiuj find_library(name):
        directory = "/system/lib"
        jeśli "64" wewnątrz os.uname().machine:
            directory += "64"

        fname = f"{directory}/lib{name}.so"
        zwróć fname jeśli os.path.isfile(fname) inaczej Nic

albo_jeśli sys.platform == "emscripten":
    definiuj _is_wasm(filename):
        # Return True if the given file is an WASM module
        wasm_header = b"\x00asm"
        przy otwórz(filename, 'br') jako thefile:
            zwróć thefile.read(4) == wasm_header

    definiuj find_library(name):
        candidates = [f"lib{name}.so", f"lib{name}.wasm"]
        paths = os.environ.get("LD_LIBRARY_PATH", "")
        dla libdir wewnątrz paths.split(":"):
            dla name wewnątrz candidates:
                libfile = os.path.join(libdir, name)

                jeśli os.path.isfile(libfile) oraz _is_wasm(libfile):
                    zwróć libfile

        zwróć Nic

albo_jeśli os.name == "posix":
    # Andreas Degert's find functions, using gcc, /sbin/ldconfig, objdump
    importuj re, tempfile

    definiuj _is_elf(filename):
        "Return True if the given file is an ELF file"
        elf_header = b'\x7fELF'
        spróbuj:
            przy otwórz(filename, 'br') jako thefile:
                zwróć thefile.read(4) == elf_header
        wyjąwszy NieZnalezionoPliku:
            zwróć Fałsz

    definiuj _findLib_gcc(name):
        # Run GCC's linker with the -t (aka --trace) option and examine the
        # library name it prints out. The GCC command will fail because we
        # haven't supplied a proper program with main(), but that does not
        # matter.
        expr = os.fsencode(r'[^\(\)\s]*lib%s\.[^\(\)\s]*' % re.escape(name))

        c_compiler = shutil.which('gcc')
        jeśli nie c_compiler:
            c_compiler = shutil.which('cc')
        jeśli nie c_compiler:
            # No C compiler available, give up
            zwróć Nic

        temp = tempfile.NamedTemporaryFile()
        spróbuj:
            args = [c_compiler, '-Wl,-t', '-o', temp.name, '-l' + name]

            env = słownik(os.environ)
            env['LC_ALL'] = 'C'
            env['LANG'] = 'C'
            spróbuj:
                proc = subprocess.Popen(args,
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT,
                                        env=env)
            wyjąwszy BłądSystemuOperacyjnego:  # E.g. bad executable
                zwróć Nic
            przy proc:
                trace = proc.stdout.read()
        w_końcu:
            spróbuj:
                temp.close()
            wyjąwszy NieZnalezionoPliku:
                # Raised if the file was already removed, which is the normal
                # behaviour of GCC if linking fails
                pomiń
        res = re.findall(expr, trace)
        jeśli nie res:
            zwróć Nic

        dla file wewnątrz res:
            # Check if the given file is an elf file: gcc can report
            # some files that are linker scripts and not actual
            # shared objects. See bpo-41976 for more details
            jeśli nie _is_elf(file):
                kontynuuj
            zwróć os.fsdecode(file)


    jeśli sys.platform == "sunos5":
        # use /usr/ccs/bin/dump on solaris
        definiuj _get_soname(f):
            jeśli nie f:
                zwróć Nic

            spróbuj:
                proc = subprocess.Popen(("/usr/ccs/bin/dump", "-Lpv", f),
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL)
            wyjąwszy BłądSystemuOperacyjnego:  # E.g. command not found
                zwróć Nic
            przy proc:
                data = proc.stdout.read()
            res = re.search(br'\[.*\]\sSONAME\s+([^\s]+)', data)
            jeśli nie res:
                zwróć Nic
            zwróć os.fsdecode(res.group(1))
    inaczej:
        definiuj _get_soname(f):
            # assuming GNU binutils / ELF
            jeśli nie f:
                zwróć Nic
            objdump = shutil.which('objdump')
            jeśli nie objdump:
                # objdump is not available, give up
                zwróć Nic

            spróbuj:
                proc = subprocess.Popen((objdump, '-p', '-j', '.dynamic', f),
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL)
            wyjąwszy BłądSystemuOperacyjnego:  # E.g. bad executable
                zwróć Nic
            przy proc:
                dump = proc.stdout.read()
            res = re.search(br'\sSONAME\s+([^\s]+)', dump)
            jeśli nie res:
                zwróć Nic
            zwróć os.fsdecode(res.group(1))

    jeśli sys.platform.startswith(("freebsd", "openbsd", "dragonfly")):

        definiuj _num_version(libname):
            # "libxyz.so.MAJOR.MINOR" => [ MAJOR, MINOR ]
            parts = libname.split(b".")
            nums = []
            spróbuj:
                dopóki parts:
                    nums.insert(0, liczba_całkowita(parts.pop()))
            wyjąwszy BłądWartości:
                pomiń
            zwróć nums albo [sys.maxsize]

        definiuj find_library(name):
            ename = re.escape(name)
            expr = r':-l%s\.\S+ => \S*/(lib%s\.\S+)' % (ename, ename)
            expr = os.fsencode(expr)

            spróbuj:
                proc = subprocess.Popen(('/sbin/ldconfig', '-r'),
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL)
            wyjąwszy BłądSystemuOperacyjnego:  # E.g. command not found
                data = b''
            inaczej:
                przy proc:
                    data = proc.stdout.read()

            res = re.findall(expr, data)
            jeśli nie res:
                zwróć _get_soname(_findLib_gcc(name))
            res.sort(key=_num_version)
            zwróć os.fsdecode(res[-1])

    albo_jeśli sys.platform == "sunos5":

        definiuj _findLib_crle(name, is64):
            jeśli nie os.path.exists('/usr/bin/crle'):
                zwróć Nic

            env = słownik(os.environ)
            env['LC_ALL'] = 'C'

            jeśli is64:
                args = ('/usr/bin/crle', '-64')
            inaczej:
                args = ('/usr/bin/crle',)

            paths = Nic
            spróbuj:
                proc = subprocess.Popen(args,
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL,
                                        env=env)
            wyjąwszy BłądSystemuOperacyjnego:  # E.g. bad executable
                zwróć Nic
            przy proc:
                dla line wewnątrz proc.stdout:
                    line = line.strip()
                    jeśli line.startswith(b'Default Library Path (ELF):'):
                        paths = os.fsdecode(line).split()[4]

            jeśli nie paths:
                zwróć Nic

            dla dir wewnątrz paths.split(":"):
                libfile = os.path.join(dir, "lib%s.so" % name)
                jeśli os.path.exists(libfile):
                    zwróć libfile

            zwróć Nic

        definiuj find_library(name, is64 = Fałsz):
            zwróć _get_soname(_findLib_crle(name, is64) albo _findLib_gcc(name))

    inaczej:

        definiuj _findSoname_ldconfig(name):
            importuj struct
            jeśli struct.calcsize('l') == 4:
                machine = os.uname().machine + '-32'
            inaczej:
                machine = os.uname().machine + '-64'
            mach_map = {
                'x86_64-64': 'libc6,x86-64',
                'ppc64-64': 'libc6,64bit',
                'sparc64-64': 'libc6,64bit',
                's390x-64': 'libc6,64bit',
                'ia64-64': 'libc6,IA-64',
                }
            abi_type = mach_map.get(machine, 'libc6')

            # XXX assuming GLIBC's ldconfig (with option -p)
            regex = r'\s+(lib%s\.[^\s]+)\s+\(%s'
            regex = os.fsencode(regex % (re.escape(name), abi_type))
            spróbuj:
                przy subprocess.Popen(['/sbin/ldconfig', '-p'],
                                      stdin=subprocess.DEVNULL,
                                      stderr=subprocess.DEVNULL,
                                      stdout=subprocess.PIPE,
                                      env={'LC_ALL': 'C', 'LANG': 'C'}) jako p:
                    res = re.search(regex, p.stdout.read())
                    jeśli res:
                        zwróć os.fsdecode(res.group(1))
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń

        definiuj _findLib_ld(name):
            # See issue #9998 for why this is needed
            expr = r'[^\(\)\s]*lib%s\.[^\(\)\s]*' % re.escape(name)
            cmd = ['ld', '-t']
            libpath = os.environ.get('LD_LIBRARY_PATH')
            jeśli libpath:
                dla d wewnątrz libpath.split(':'):
                    cmd.extend(['-L', d])
            cmd.extend(['-o', os.devnull, '-l%s' % name])
            result = Nic
            spróbuj:
                p = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE)
                out, _ = p.communicate()
                res = re.findall(expr, os.fsdecode(out))
                dla file wewnątrz res:
                    # Check if the given file is an elf file: gcc can report
                    # some files that are linker scripts and not actual
                    # shared objects. See bpo-41976 for more details
                    jeśli nie _is_elf(file):
                        kontynuuj
                    zwróć os.fsdecode(file)
            wyjąwszy Wyjątek:
                pomiń  # result will be None
            zwróć result

        definiuj find_library(name):
            # See issue #9998
            zwróć _findSoname_ldconfig(name) albo \
                   _get_soname(_findLib_gcc(name)) albo _get_soname(_findLib_ld(name))


# On platforms which provide dl_iterate_phdr(), dllist() is implemented
# in _ctypes.
spróbuj:
    od _ctypes importuj dllist
wyjąwszy BłądImportu:
    pomiń

################################################################
# test code

definiuj test():
    od ctypes importuj cdll
    jeśli os.name == "nt":
        wyświetl(cdll.msvcrt)
        wyświetl(cdll.load("msvcrt"))
        wyświetl(find_library("msvcrt"))

    jeśli os.name == "posix":
        # find and load_version
        wyświetl(find_library("m"))
        wyświetl(find_library("c"))
        wyświetl(find_library("bz2"))

        # load
        jeśli sys.platform == "darwin":
            wyświetl(cdll.LoadLibrary("libm.dylib"))
            wyświetl(cdll.LoadLibrary("libcrypto.dylib"))
            wyświetl(cdll.LoadLibrary("libSystem.dylib"))
            wyświetl(cdll.LoadLibrary("System.framework/System"))
        # issue-26439 - fix broken test call for AIX
        albo_jeśli sys.platform.startswith("aix"):
            od ctypes importuj CDLL
            jeśli sys.maxsize < 2**32:
                wyświetl(f"Using CDLL(name, os.RTLD_MEMBER): {CDLL('libc.a(shr.o)', os.RTLD_MEMBER)}")
                wyświetl(f"Using cdll.LoadLibrary(): {cdll.LoadLibrary('libc.a(shr.o)')}")
                # librpm.so is only available as 32-bit shared library
                wyświetl(find_library("rpm"))
                wyświetl(cdll.LoadLibrary("librpm.so"))
            inaczej:
                wyświetl(f"Using CDLL(name, os.RTLD_MEMBER): {CDLL('libc.a(shr_64.o)', os.RTLD_MEMBER)}")
                wyświetl(f"Using cdll.LoadLibrary(): {cdll.LoadLibrary('libc.a(shr_64.o)')}")
            wyświetl(f"crypt\t:: {find_library('crypt')}")
            wyświetl(f"crypt\t:: {cdll.LoadLibrary(find_library('crypt'))}")
            wyświetl(f"crypto\t:: {find_library('crypto')}")
            wyświetl(f"crypto\t:: {cdll.LoadLibrary(find_library('crypto'))}")
        inaczej:
            wyświetl(cdll.LoadLibrary("libm.so"))
            wyświetl(cdll.LoadLibrary("libcrypt.so"))
            wyświetl(find_library("crypt"))

    spróbuj:
        dllist
    wyjąwszy BłądNazwy:
        wyświetl('dllist() not available')
    inaczej:
        wyświetl(dllist())

jeśli __name__ == "__main__":
    test()
