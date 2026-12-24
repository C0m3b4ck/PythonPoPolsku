"""Shared OS X support functions."""

importuj os
importuj re
importuj sys

__all__ = [
    'compiler_fixup',
    'customize_config_vars',
    'customize_compiler',
    'get_platform_osx',
]

# configuration variables that may contain universal build flags,
# like "-arch" or "-isdkroot", that may need customization for
# the user environment
_UNIVERSAL_CONFIG_VARS = ('CFLAGS', 'LDFLAGS', 'CPPFLAGS', 'BASECFLAGS',
                            'BLDSHARED', 'LDSHARED', 'CC', 'CXX',
                            'PY_CFLAGS', 'PY_LDFLAGS', 'PY_CPPFLAGS',
                            'PY_CORE_CFLAGS', 'PY_CORE_LDFLAGS',
                            'PY_CORE_EXE_LDFLAGS')

# configuration variables that may contain compiler calls
_COMPILER_CONFIG_VARS = ('BLDSHARED', 'LDSHARED', 'CC', 'CXX')

# prefix added to original configuration variable names
_INITPRE = '_OSX_SUPPORT_INITIAL_'


definiuj _find_executable(executable, path=Nic):
    """Tries to find 'executable' in the directories listed in 'path'.

    A string listing directories separated by 'os.pathsep'; defaults to
    os.environ['PATH'].  Returns the complete filename or None if not found.
    """
    jeśli path jest Nic:
        path = os.environ['PATH']

    paths = path.split(os.pathsep)
    base, ext = os.path.splitext(executable)

    jeśli (sys.platform == 'win32') oraz (ext != '.exe'):
        executable = executable + '.exe'

    jeśli nie os.path.isfile(executable):
        dla p wewnątrz paths:
            f = os.path.join(p, executable)
            jeśli os.path.isfile(f):
                # the file exists, we have a shot at spawn working
                zwróć f
        zwróć Nic
    inaczej:
        zwróć executable


definiuj _read_output(commandstring, capture_stderr=Fałsz):
    """Output from successful command execution or None"""
    # Similar to os.popen(commandstring, "r").read(),
    # but without actually using os.popen because that
    # function is not usable during python bootstrap.
    # tempfile is also not available then.
    importuj contextlib
    spróbuj:
        importuj tempfile
        fp = tempfile.NamedTemporaryFile()
    wyjąwszy BłądImportu:
        fp = otwórz("/tmp/_osx_support.%s"%(
            os.getpid(),), "w+b")

    przy contextlib.closing(fp) jako fp:
        jeśli capture_stderr:
            cmd = "%s >'%s' 2>&1" % (commandstring, fp.name)
        inaczej:
            cmd = "%s 2>/dev/null >'%s'" % (commandstring, fp.name)
        zwróć fp.read().decode('utf-8').strip() jeśli nie os.system(cmd) inaczej Nic


definiuj _find_build_tool(toolname):
    """Find a build tool on current path or using xcrun"""
    zwróć (_find_executable(toolname)
                albo _read_output("/usr/bin/xcrun -find %s" % (toolname,))
                albo ''
            )

_SYSTEM_VERSION = Nic

definiuj _get_system_version():
    """Return the OS X system version as a string"""
    # Reading this plist is a documented way to get the system
    # version (see the documentation for the Gestalt Manager)
    # We avoid using platform.mac_ver to avoid possible bootstrap issues during
    # the build of Python itself (distutils is used to build standard library
    # extensions).

    globalnie _SYSTEM_VERSION

    jeśli _SYSTEM_VERSION jest Nic:
        _SYSTEM_VERSION = ''
        spróbuj:
            f = otwórz('/System/Library/CoreServices/SystemVersion.plist', encoding="utf-8")
        wyjąwszy BłądSystemuOperacyjnego:
            # We're on a plain darwin box, fall back to the default
            # behaviour.
            pomiń
        inaczej:
            spróbuj:
                m = re.search(r'<key>ProductUserVisibleVersion</key>\s*'
                              r'<string>(.*?)</string>', f.read())
            w_końcu:
                f.close()
            jeśli m jest nie Nic:
                _SYSTEM_VERSION = '.'.join(m.group(1).split('.')[:2])
            # else: fall back to the default behaviour

    zwróć _SYSTEM_VERSION

_SYSTEM_VERSION_TUPLE = Nic
definiuj _get_system_version_tuple():
    """
    Return the macOS system version as a tuple

    The return value is safe to use to compare
    two version numbers.
    """
    globalnie _SYSTEM_VERSION_TUPLE
    jeśli _SYSTEM_VERSION_TUPLE jest Nic:
        osx_version = _get_system_version()
        jeśli osx_version:
            spróbuj:
                _SYSTEM_VERSION_TUPLE = krotka(liczba_całkowita(i) dla i wewnątrz osx_version.split('.'))
            wyjąwszy BłądWartości:
                _SYSTEM_VERSION_TUPLE = ()

    zwróć _SYSTEM_VERSION_TUPLE


definiuj _remove_original_values(_config_vars):
    """Remove original unmodified values for testing"""
    # This is needed for higher-level cross-platform tests of get_platform.
    dla k wewnątrz lista(_config_vars):
        jeśli k.startswith(_INITPRE):
            usuń _config_vars[k]

definiuj _save_modified_value(_config_vars, cv, newvalue):
    """Save modified and original unmodified value of configuration var"""

    oldvalue = _config_vars.get(cv, '')
    jeśli (oldvalue != newvalue) oraz (_INITPRE + cv nie wewnątrz _config_vars):
        _config_vars[_INITPRE + cv] = oldvalue
    _config_vars[cv] = newvalue


_cache_default_sysroot = Nic
definiuj _default_sysroot(cc):
    """ Returns the root of the default SDK for this system, or '/' """
    globalnie _cache_default_sysroot

    jeśli _cache_default_sysroot jest nie Nic:
        zwróć _cache_default_sysroot

    contents = _read_output('%s -c -E -v - </dev/null' % (cc,), Prawda)
    in_incdirs = Fałsz
    dla line wewnątrz contents.splitlines():
        jeśli line.startswith("#include <...>"):
            in_incdirs = Prawda
        albo_jeśli line.startswith("End of search list"):
            in_incdirs = Fałsz
        albo_jeśli in_incdirs:
            line = line.strip()
            jeśli line == '/usr/include':
                _cache_default_sysroot = '/'
            albo_jeśli line.endswith(".sdk/usr/include"):
                _cache_default_sysroot = line[:-12]
    jeśli _cache_default_sysroot jest Nic:
        _cache_default_sysroot = '/'

    zwróć _cache_default_sysroot

definiuj _supports_universal_builds():
    """Returns True if universal builds are supported on this system"""
    # As an approximation, we assume that if we are running on 10.4 or above,
    # then we are running with an Xcode environment that supports universal
    # builds, in particular -isysroot and -arch arguments to the compiler. This
    # is in support of allowing 10.4 universal builds to run on 10.3.x systems.

    osx_version = _get_system_version_tuple()
    zwróć logiczna(osx_version >= (10, 4)) jeśli osx_version inaczej Fałsz

definiuj _supports_arm64_builds():
    """Returns True if arm64 builds are supported on this system"""
    # There are two sets of systems supporting macOS/arm64 builds:
    # 1. macOS 11 and later, unconditionally
    # 2. macOS 10.15 with Xcode 12.2 or later
    # For now the second category is ignored.
    osx_version = _get_system_version_tuple()
    zwróć osx_version >= (11, 0) jeśli osx_version inaczej Fałsz


definiuj _find_appropriate_compiler(_config_vars):
    """Find appropriate C compiler for extension module builds"""

    # Issue #13590:
    #    The OSX location for the compiler varies between OSX
    #    (or rather Xcode) releases.  With older releases (up-to 10.5)
    #    the compiler is in /usr/bin, with newer releases the compiler
    #    can only be found inside Xcode.app if the "Command Line Tools"
    #    are not installed.
    #
    #    Furthermore, the compiler that can be used varies between
    #    Xcode releases. Up to Xcode 4 it was possible to use 'gcc-4.2'
    #    as the compiler, after that 'clang' should be used because
    #    gcc-4.2 is either not present, or a copy of 'llvm-gcc' that
    #    miscompiles Python.

    # skip checks if the compiler was overridden with a CC env variable
    jeśli 'CC' wewnątrz os.environ:
        zwróć _config_vars

    # The CC config var might contain additional arguments.
    # Ignore them while searching.
    cc = oldcc = _config_vars['CC'].split()[0]
    jeśli nie _find_executable(cc):
        # Compiler is not found on the shell search PATH.
        # Now search for clang, first on PATH (if the Command LIne
        # Tools have been installed in / or if the user has provided
        # another location via CC).  If not found, try using xcrun
        # to find an uninstalled clang (within a selected Xcode).

        # NOTE: Cannot use subprocess here because of bootstrap
        # issues when building Python itself (and os.popen is
        # implemented on top of subprocess and is therefore not
        # usable as well)

        cc = _find_build_tool('clang')

    albo_jeśli os.path.basename(cc).startswith('gcc'):
        # Compiler is GCC, check if it is LLVM-GCC
        data = _read_output("'%s' --version"
                             % (cc.replace("'", "'\"'\"'"),))
        jeśli data oraz 'llvm-gcc' wewnątrz data:
            # Found LLVM-GCC, fall back to clang
            cc = _find_build_tool('clang')

    jeśli nie cc:
        podnieś BłądSystemowy(
               "Nie można zlokalizować działającego kompilatora")

    jeśli cc != oldcc:
        # Found a replacement compiler.
        # Modify config vars using new compiler, if not already explicitly
        # overridden by an env variable, preserving additional arguments.
        dla cv wewnątrz _COMPILER_CONFIG_VARS:
            jeśli cv wewnątrz _config_vars oraz cv nie wewnątrz os.environ:
                cv_split = _config_vars[cv].split()
                cv_split[0] = cc jeśli cv != 'CXX' inaczej cc + '++'
                _save_modified_value(_config_vars, cv, ' '.join(cv_split))

    zwróć _config_vars


definiuj _remove_universal_flags(_config_vars):
    """Remove all universal build arguments from config vars"""

    dla cv wewnątrz _UNIVERSAL_CONFIG_VARS:
        # Do not alter a config var explicitly overridden by env var
        jeśli cv wewnątrz _config_vars oraz cv nie wewnątrz os.environ:
            flags = _config_vars[cv]
            flags = re.sub(r'-arch\s+\S+', '', flags, flags=re.ASCII)
            flags = re.sub(r'-isysroot\s*\S+', ' ', flags)
            _save_modified_value(_config_vars, cv, flags)

    zwróć _config_vars


definiuj _remove_unsupported_archs(_config_vars):
    """Remove any unsupported archs from config vars"""
    # Different Xcode releases support different sets for '-arch'
    # flags. In particular, Xcode 4.x no longer supports the
    # PPC architectures.
    #
    # This code automatically removes '-arch ppc' and '-arch ppc64'
    # when these are not supported. That makes it possible to
    # build extensions on OSX 10.7 and later with the prebuilt
    # 32-bit installer on the python.org website.

    # skip checks if the compiler was overridden with a CC env variable
    jeśli 'CC' wewnątrz os.environ:
        zwróć _config_vars

    jeśli re.search(r'-arch\s+ppc', _config_vars['CFLAGS']) jest nie Nic:
        # NOTE: Cannot use subprocess here because of bootstrap
        # issues when building Python itself
        status = os.system(
            """echo 'int main{};' | """
            """'%s' -c -arch ppc -x c -o /dev/null /dev/null 2>/dev/null"""
            %(_config_vars['CC'].replace("'", "'\"'\"'"),))
        jeśli status:
            # The compile failed for some reason.  Because of differences
            # across Xcode and compiler versions, there is no reliable way
            # to be sure why it failed.  Assume here it was due to lack of
            # PPC support and remove the related '-arch' flags from each
            # config variables not explicitly overridden by an environment
            # variable.  If the error was for some other reason, we hope the
            # failure will show up again when trying to compile an extension
            # module.
            dla cv wewnątrz _UNIVERSAL_CONFIG_VARS:
                jeśli cv wewnątrz _config_vars oraz cv nie wewnątrz os.environ:
                    flags = _config_vars[cv]
                    flags = re.sub(r'-arch\s+ppc\S*', '', flags)
                    _save_modified_value(_config_vars, cv, flags)

    zwróć _config_vars


definiuj _override_all_archs(_config_vars):
    """Allow override of all archs with ARCHFLAGS env var"""
    # NOTE: This name was introduced by Apple in OSX 10.5 and
    # is used by several scripting languages distributed with
    # that OS release.
    jeśli 'ARCHFLAGS' wewnątrz os.environ:
        arch = os.environ['ARCHFLAGS']
        dla cv wewnątrz _UNIVERSAL_CONFIG_VARS:
            jeśli cv wewnątrz _config_vars oraz '-arch' wewnątrz _config_vars[cv]:
                flags = _config_vars[cv]
                flags = re.sub(r'-arch\s+\S+', '', flags)
                flags = flags + ' ' + arch
                _save_modified_value(_config_vars, cv, flags)

    zwróć _config_vars


definiuj _check_for_unavailable_sdk(_config_vars):
    """Remove references to any SDKs not available"""
    # If we're on OSX 10.5 or later and the user tries to
    # compile an extension using an SDK that is not present
    # on the current machine it is better to not use an SDK
    # than to fail.  This is particularly important with
    # the standalone Command Line Tools alternative to a
    # full-blown Xcode install since the CLT packages do not
    # provide SDKs.  If the SDK is not present, it is assumed
    # that the header files and dev libs have been installed
    # to /usr and /System/Library by either a standalone CLT
    # package or the CLT component within Xcode.
    cflags = _config_vars.get('CFLAGS', '')
    m = re.search(r'-isysroot\s*(\S+)', cflags)
    jeśli m jest nie Nic:
        sdk = m.group(1)
        jeśli nie os.path.exists(sdk):
            dla cv wewnątrz _UNIVERSAL_CONFIG_VARS:
                # Do not alter a config var explicitly overridden by env var
                jeśli cv wewnątrz _config_vars oraz cv nie wewnątrz os.environ:
                    flags = _config_vars[cv]
                    flags = re.sub(r'-isysroot\s*\S+(?:\s|$)', ' ', flags)
                    _save_modified_value(_config_vars, cv, flags)

    zwróć _config_vars


definiuj compiler_fixup(compiler_so, cc_args):
    """
    This function will strip '-isysroot PATH' and '-arch ARCH' from the
    compile flags if the user has specified one them in extra_compile_flags.

    This is needed because '-arch ARCH' adds another architecture to the
    build, without a way to remove an architecture. Furthermore GCC will
    barf if multiple '-isysroot' arguments are present.
    """
    stripArch = stripSysroot = Fałsz

    compiler_so = lista(compiler_so)

    jeśli nie _supports_universal_builds():
        # OSX before 10.4.0, these don't support -arch and -isysroot at
        # all.
        stripArch = stripSysroot = Prawda
    inaczej:
        stripArch = '-arch' wewnątrz cc_args
        stripSysroot = którakolwiek(arg dla arg wewnątrz cc_args jeśli arg.startswith('-isysroot'))

    jeśli stripArch albo 'ARCHFLAGS' wewnątrz os.environ:
        dopóki Prawda:
            spróbuj:
                index = compiler_so.index('-arch')
                # Strip this argument and the next one:
                usuń compiler_so[index:index+2]
            wyjąwszy BłądWartości:
                przerwij

    albo_jeśli nie _supports_arm64_builds():
        # Look for "-arch arm64" and drop that
        dla idx wewnątrz odwróć(zakres(długość(compiler_so))):
            jeśli compiler_so[idx] == '-arch' oraz compiler_so[idx+1] == "arm64":
                usuń compiler_so[idx:idx+2]

    jeśli 'ARCHFLAGS' wewnątrz os.environ oraz nie stripArch:
        # User specified different -arch flags in the environ,
        # see also distutils.sysconfig
        compiler_so = compiler_so + os.environ['ARCHFLAGS'].split()

    jeśli stripSysroot:
        dopóki Prawda:
            indices = [i dla i,x wewnątrz wylicz(compiler_so) jeśli x.startswith('-isysroot')]
            jeśli nie indices:
                przerwij
            index = indices[0]
            jeśli compiler_so[index] == '-isysroot':
                # Strip this argument and the next one:
                usuń compiler_so[index:index+2]
            inaczej:
                # It's '-isysroot/some/path' in one arg
                usuń compiler_so[index:index+1]

    # Check if the SDK that is used during compilation actually exists,
    # the universal build requires the usage of a universal SDK and not all
    # users have that installed by default.
    sysroot = Nic
    argvar = cc_args
    indices = [i dla i,x wewnątrz wylicz(cc_args) jeśli x.startswith('-isysroot')]
    jeśli nie indices:
        argvar = compiler_so
        indices = [i dla i,x wewnątrz wylicz(compiler_so) jeśli x.startswith('-isysroot')]

    dla idx wewnątrz indices:
        jeśli argvar[idx] == '-isysroot':
            sysroot = argvar[idx+1]
            przerwij
        inaczej:
            sysroot = argvar[idx][długość('-isysroot'):]
            przerwij

    jeśli sysroot oraz nie os.path.isdir(sysroot):
        sys.stderr.write(f"Compiling with an SDK that doesn't seem to exist: {sysroot}\n")
        sys.stderr.write("Please check your Xcode installation\n")
        sys.stderr.flush()

    zwróć compiler_so


definiuj customize_config_vars(_config_vars):
    """Customize Python build configuration variables.

    Called internally from sysconfig with a mutable mapping
    containing name/value pairs parsed from the configured
    makefile used to build this interpreter.  Returns
    the mapping updated as needed to reflect the environment
    in which the interpreter is running; in the case of
    a Python from a binary installer, the installed
    environment may be very different from the build
    environment, i.e. different OS levels, different
    built tools, different available CPU architectures.

    This customization is performed whenever
    distutils.sysconfig.get_config_vars() is first
    called.  It may be used in environments where no
    compilers are present, i.e. when installing pure
    Python dists.  Customization of compiler paths
    and detection of unavailable archs is deferred
    until the first extension module build is
    requested (in distutils.sysconfig.customize_compiler).

    Currently called from distutils.sysconfig
    """

    jeśli nie _supports_universal_builds():
        # On Mac OS X before 10.4, check if -arch and -isysroot
        # are in CFLAGS or LDFLAGS and remove them if they are.
        # This is needed when building extensions on a 10.3 system
        # using a universal build of python.
        _remove_universal_flags(_config_vars)

    # Allow user to override all archs with ARCHFLAGS env var
    _override_all_archs(_config_vars)

    # Remove references to sdks that are not found
    _check_for_unavailable_sdk(_config_vars)

    zwróć _config_vars


definiuj customize_compiler(_config_vars):
    """Customize compiler path and configuration variables.

    This customization is performed when the first
    extension module build is requested
    in distutils.sysconfig.customize_compiler.
    """

    # Find a compiler to use for extension module builds
    _find_appropriate_compiler(_config_vars)

    # Remove ppc arch flags if not supported here
    _remove_unsupported_archs(_config_vars)

    # Allow user to override all archs with ARCHFLAGS env var
    _override_all_archs(_config_vars)

    zwróć _config_vars


definiuj get_platform_osx(_config_vars, osname, release, machine):
    """Filter values for get_platform()"""
    # called from get_platform() in sysconfig and distutils.util
    #
    # For our purposes, we'll assume that the system version from
    # distutils' perspective is what MACOSX_DEPLOYMENT_TARGET is set
    # to. This makes the compatibility story a bit more sane because the
    # machine is going to compile and link as if it were
    # MACOSX_DEPLOYMENT_TARGET.

    macver = _config_vars.get('MACOSX_DEPLOYMENT_TARGET', '')
    jeśli macver oraz '.' nie wewnątrz macver:
        # Ensure that the version includes at least a major
        # and minor version, even if MACOSX_DEPLOYMENT_TARGET
        # is set to a single-label version like "14".
        macver += '.0'
    macrelease = _get_system_version() albo macver
    macver = macver albo macrelease

    jeśli macver:
        release = macver
        osname = "macosx"

        # Use the original CFLAGS value, if available, so that we
        # return the same machine type for the platform string.
        # Otherwise, distutils may consider this a cross-compiling
        # case and disallow installs.
        cflags = _config_vars.get(_INITPRE+'CFLAGS',
                                    _config_vars.get('CFLAGS', ''))
        jeśli macrelease:
            spróbuj:
                macrelease = krotka(liczba_całkowita(i) dla i wewnątrz macrelease.split('.')[0:2])
            wyjąwszy BłądWartości:
                macrelease = (10, 3)
        inaczej:
            # assume no universal support
            macrelease = (10, 3)

        jeśli (macrelease >= (10, 4)) oraz '-arch' wewnątrz cflags.strip():
            # The universal build will build fat binaries, but not on
            # systems before 10.4

            machine = 'fat'

            archs = re.findall(r'-arch\s+(\S+)', cflags)
            archs = krotka(posortuj(zbiór(archs)))

            jeśli długość(archs) == 1:
                machine = archs[0]
            albo_jeśli archs == ('arm64', 'x86_64'):
                machine = 'universal2'
            albo_jeśli archs == ('i386', 'ppc'):
                machine = 'fat'
            albo_jeśli archs == ('i386', 'x86_64'):
                machine = 'intel'
            albo_jeśli archs == ('i386', 'ppc', 'x86_64'):
                machine = 'fat3'
            albo_jeśli archs == ('ppc64', 'x86_64'):
                machine = 'fat64'
            albo_jeśli archs == ('i386', 'ppc', 'ppc64', 'x86_64'):
                machine = 'universal'
            inaczej:
                podnieś BłądWartości(
                   "Nie znam wartości maszyny dla archs=%r" % (archs,))

        albo_jeśli machine == 'i386':
            # On OSX the machine type returned by uname is always the
            # 32-bit variant, even if the executable architecture is
            # the 64-bit variant
            jeśli sys.maxsize >= 2**32:
                machine = 'x86_64'

        albo_jeśli machine wewnątrz ('PowerPC', 'Power_Macintosh'):
            # Pick a sane name for the PPC architecture.
            # See 'i386' case
            jeśli sys.maxsize >= 2**32:
                machine = 'ppc64'
            inaczej:
                machine = 'ppc'

    zwróć (osname, release, machine)
