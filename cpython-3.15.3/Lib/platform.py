""" This module tries to retrieve as much platform-identifying data as
    possible. It makes this information available via function APIs.

    If called from the command line, it prints the platform
    information concatenated as single string to stdout. The output
    format is usable as part of a filename.

"""
#    This module is maintained by Marc-Andre Lemburg <mal@egenix.com>.
#    If you find problems, please submit bug reports/patches via the
#    Python issue tracker (https://github.com/python/cpython/issues) and
#    mention "@malemburg".
#
#    Still needed:
#    * support for MS-DOS (PythonDX ?)
#    * support for Amiga and other still unsupported platforms running Python
#    * support for additional Linux distributions
#
#    Many thanks to all those who helped adding platform-specific
#    checks (in no particular order):
#
#      Charles G Waldman, David Arnold, Gordon McMillan, Ben Darnell,
#      Jeff Bauer, Cliff Crawford, Ivan Van Laningham, Josef
#      Betancourt, Randall Hopper, Karl Putland, John Farrell, Greg
#      Andruk, Just van Rossum, Thomas Heller, Mark R. Levinson, Mark
#      Hammond, Bill Tutt, Hans Nowak, Uwe Zessin (OpenVMS support),
#      Colin Kong, Trent Mick, Guido van Rossum, Anthony Baxter, Steve
#      Dower
#
#    History:
#
#    <see checkin messages for history>
#
#    1.0.9 - added invalidate_caches() function to invalidate cached values
#    1.0.8 - changed Windows support to read version from kernel32.dll
#    1.0.7 - added DEV_NULL
#    1.0.6 - added linux_distribution()
#    1.0.5 - fixed Java support to allow running the module on Jython
#    1.0.4 - added IronPython support
#    1.0.3 - added normalization of Windows system name
#    1.0.2 - added more Windows support
#    1.0.1 - reformatted to make doc.py happy
#    1.0.0 - reformatted a bit and checked into Python CVS
#    0.8.0 - added sys.version parser and various new access
#            APIs (python_version(), python_compiler(), etc.)
#    0.7.2 - fixed architecture() to use sizeof(pointer) where available
#    0.7.1 - added support for Caldera OpenLinux
#    0.7.0 - some fixes for WinCE; untabified the source file
#    0.6.2 - support for OpenVMS - requires version 1.5.2-V006 or higher and
#            vms_lib.getsyi() configured
#    0.6.1 - added code to prevent 'uname -p' on platforms which are
#            known not to support it
#    0.6.0 - fixed win32_ver() to hopefully work on Win95,98,NT and Win2k;
#            did some cleanup of the interfaces - some APIs have changed
#    0.5.5 - fixed another type in the MacOS code... should have
#            used more coffee today ;-)
#    0.5.4 - fixed a few typos in the MacOS code
#    0.5.3 - added experimental MacOS support; added better popen()
#            workarounds in _syscmd_ver() -- still not 100% elegant
#            though
#    0.5.2 - fixed uname() to return '' instead of 'unknown' in all
#            return values (the system uname command tends to return
#            'unknown' instead of just leaving the field empty)
#    0.5.1 - included code for slackware dist; added exception handlers
#            to cover up situations where platforms don't have os.popen
#            (e.g. Mac) or fail on socket.gethostname(); fixed libc
#            detection RE
#    0.5.0 - changed the API names referring to system commands to *syscmd*;
#            added java_ver(); made syscmd_ver() a private
#            API (was system_ver() in previous versions) -- use uname()
#            instead; extended the win32_ver() to also return processor
#            type information
#    0.4.0 - added win32_ver() and modified the platform() output for WinXX
#    0.3.4 - fixed a bug in _follow_symlinks()
#    0.3.3 - fixed popen() and "file" command invocation bugs
#    0.3.2 - added architecture() API and support for it in platform()
#    0.3.1 - fixed syscmd_ver() RE to support Windows NT
#    0.3.0 - added system alias support
#    0.2.3 - removed 'wince' again... oh well.
#    0.2.2 - added 'wince' to syscmd_ver() supported platforms
#    0.2.1 - added cache logic and changed the platform string format
#    0.2.0 - changed the API to use functions instead of module globals
#            since some action take too long to be run on module import
#    0.1.0 - first release
#
#    You can always get the latest version of this module at:
#
#             http://www.egenix.com/files/python/platform.py
#
#    If that URL should fail, try contacting the author.

__copyright__ = """
    Copyright (c) 1999-2000, Marc-Andre Lemburg; mailto:mal@lemburg.com
    Copyright (c) 2000-2010, eGenix.com Software GmbH; mailto:info@egenix.com

    Permission to use, copy, modify, and distribute this software and its
    documentation for any purpose and without fee or royalty is hereby granted,
    provided that the above copyright notice appear in all copies and that
    both that copyright notice and this permission notice appear in
    supporting documentation or portions thereof, including modifications,
    that you make.

    EGENIX.COM SOFTWARE GMBH DISCLAIMS ALL WARRANTIES WITH REGARD TO
    THIS SOFTWARE, INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND
    FITNESS, IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL,
    INDIRECT OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING
    FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT,
    NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION
    WITH THE USE OR PERFORMANCE OF THIS SOFTWARE !

"""

importuj collections
importuj os
importuj re
importuj sys
importuj functools
importuj itertools
spróbuj:
    importuj _wmi
wyjąwszy BłądImportu:
    _wmi = Nic

### Globals & Constants

# Helper for comparing two version number strings.
# Based on the description of the PHP's version_compare():
# http://php.net/manual/en/function.version-compare.php

_ver_stages = słownik_stały({
    # any string not found in this dict, will get 0 assigned
    'dev': 10,
    'alpha': 20, 'a': 20,
    'beta': 30, 'b': 30,
    'c': 40,
    'RC': 50, 'rc': 50,
    # number, will get 100 assigned
    'pl': 200, 'p': 200,
})


definiuj _comparable_version(version):
    component_re = re.compile(r'([0-9]+|[._+-])')
    result = []
    dla v wewnątrz component_re.split(version):
        jeśli v nie wewnątrz '._+-':
            spróbuj:
                v = liczba_całkowita(v, 10)
                t = 100
            wyjąwszy BłądWartości:
                t = _ver_stages.get(v, 0)
            result.extend((t, v))
    zwróć result

### Platform specific APIs


definiuj libc_ver(executable=Nic, lib='', version='', chunksize=16384):

    """ Tries to determine the libc version that the file executable
        (which defaults to the Python interpreter) is linked against.

        Returns a tuple of strings (lib,version) which default to the
        given parameters in case the lookup fails.

        Note that the function has intimate knowledge of how different
        libc versions add symbols to the executable and thus is probably
        only usable for executables compiled using gcc.

        The file is read and scanned in chunks of chunksize bytes.

    """
    jeśli nie executable:
        jeśli sys.platform == "emscripten":
            # Emscripten's os.confstr reports that it is glibc, so special case
            # it.
            ver = ".".join(tekst(x) dla x wewnątrz sys._emscripten_info.emscripten_version)
            zwróć ("emscripten", ver)
        spróbuj:
            ver = os.confstr('CS_GNU_LIBC_VERSION')
            # parse 'glibc 2.28' as ('glibc', '2.28')
            parts = ver.split(maxsplit=1)
            jeśli długość(parts) == 2:
                zwróć krotka(parts)
        wyjąwszy (BłądAtrybutu, BłądWartości, BłądSystemuOperacyjnego):
            # os.confstr() or CS_GNU_LIBC_VERSION value not available
            pomiń

        executable = sys.executable

        jeśli nie executable:
            # sys.executable is not set.
            zwróć lib, version

    libc_search = re.compile(br"""
          (__libc_init)
        | (GLIBC_([0-9.]+))
        | (libc(_\w+)?\.so(?:\.(\d[0-9.]*))?)
        | (musl-([0-9.]+))
        | ((?:libc\.|ld-)musl(?:-\w+)?.so(?:\.(\d[0-9.]*))?)
        """,
        re.ASCII | re.VERBOSE)

    V = _comparable_version
    # We use os.path.realpath()
    # here to work around problems with Cygwin not being
    # able to open symlinks for reading
    executable = os.path.realpath(executable)
    ver = Nic
    przy otwórz(executable, 'rb') jako f:
        binary = f.read(chunksize)
        pos = 0
        dopóki pos < długość(binary):
            jeśli b'libc' wewnątrz binary albo b'GLIBC' wewnątrz binary albo b'musl' wewnątrz binary:
                m = libc_search.search(binary, pos)
            inaczej:
                m = Nic
            jeśli nie m albo m.end() == długość(binary):
                chunk = f.read(chunksize)
                jeśli chunk:
                    binary = binary[maksimum(pos, długość(binary) - 1000):] + chunk
                    pos = 0
                    kontynuuj
                jeśli nie m:
                    przerwij
            decoded_groups = [s.decode('latin1') jeśli s jest nie Nic inaczej s
                              dla s wewnątrz m.groups()]
            (libcinit, glibc, glibcversion, so, threads, soversion,
             musl, muslversion, musl_so, musl_sover) = decoded_groups
            jeśli libcinit oraz nie lib:
                lib = 'libc'
            albo_jeśli glibc:
                jeśli lib != 'glibc':
                    lib = 'glibc'
                    ver = glibcversion
                albo_jeśli V(glibcversion) > V(ver):
                    ver = glibcversion
            albo_jeśli so:
                jeśli lib nie wewnątrz ('glibc', 'musl'):
                    lib = 'libc'
                    jeśli soversion oraz (nie ver albo V(soversion) > V(ver)):
                        ver = soversion
                    jeśli threads oraz ver[-długość(threads):] != threads:
                        ver = ver + threads
            albo_jeśli musl:
                lib = 'musl'
                jeśli nie ver albo V(muslversion) > V(ver):
                    ver = muslversion
            albo_jeśli musl_so:
                lib = 'musl'
                jeśli musl_sover oraz (nie ver albo V(musl_sover) > V(ver)):
                    ver = musl_sover
            pos = m.end()
    zwróć lib, version jeśli ver jest Nic inaczej ver

definiuj _norm_version(version, build=''):

    """ Normalize the version and build strings and return a single
        version string using the format major.minor.build (or patchlevel).
    """
    l = version.split('.')
    jeśli build:
        l.append(build)
    spróbuj:
        strings = lista(przekształć(tekst, przekształć(liczba_całkowita, l)))
    wyjąwszy BłądWartości:
        strings = l
    version = '.'.join(strings[:3])
    zwróć version


# Examples of VER command output:
#
#   Windows 2000:  Microsoft Windows 2000 [Version 5.00.2195]
#   Windows XP:    Microsoft Windows XP [Version 5.1.2600]
#   Windows Vista: Microsoft Windows [Version 6.0.6002]
#
# Note that the "Version" string gets localized on different
# Windows versions.

definiuj _syscmd_ver(system='', release='', version='',

               supported_platforms=('win32', 'win16', 'dos')):

    """ Tries to figure out the OS version used and returns
        a tuple (system, release, version).

        It uses the "ver" shell command for this which is known
        to exists on Windows, DOS. XXX Others too ?

        In case this fails, the given parameters are used as
        defaults.

    """
    jeśli sys.platform nie wewnątrz supported_platforms:
        zwróć system, release, version

    # Try some common cmd strings
    importuj subprocess
    dla cmd wewnątrz ('ver', 'command /c ver', 'cmd /c ver'):
        spróbuj:
            info = subprocess.check_output(cmd,
                                           stdin=subprocess.DEVNULL,
                                           stderr=subprocess.DEVNULL,
                                           text=Prawda,
                                           encoding="locale",
                                           shell=Prawda)
        wyjąwszy (BłądSystemuOperacyjnego, subprocess.CalledProcessError):
            kontynuuj
        inaczej:
            przerwij
    inaczej:
        zwróć system, release, version

    ver_output = re.compile(r'(?:([\w ]+) ([\w.]+) '
                         r'.*'
                         r'\[.* ([\d.]+)\])')

    # Parse the output
    info = info.strip()
    m = ver_output.match(info)
    jeśli m jest nie Nic:
        system, release, version = m.groups()
        # Strip trailing dots from version and release
        jeśli release[-1] == '.':
            release = release[:-1]
        jeśli version[-1] == '.':
            version = version[:-1]
        # Normalize the version and build strings (eliminating additional
        # zeros)
        version = _norm_version(version)
    zwróć system, release, version


definiuj _wmi_query(table, *keys):
    globalnie _wmi
    jeśli nie _wmi:
        podnieś BłądSystemuOperacyjnego("nie jest obsługiwane")
    table = {
        "OS": "Win32_OperatingSystem",
        "CPU": "Win32_Processor",
    }[table]
    spróbuj:
        data = _wmi.exec_query("SELECT {} FROM {}".format(
            ",".join(keys),
            table,
        )).split("\0")
    wyjąwszy BłądSystemuOperacyjnego:
        _wmi = Nic
        podnieś BłądSystemuOperacyjnego("nie jest obsługiwane")
    split_data = (i.partition("=") dla i wewnątrz data)
    dict_data = {i[0]: i[2] dla i wewnątrz split_data}
    zwróć (dict_data[k] dla k wewnątrz keys)


_WIN32_CLIENT_RELEASES = [
    ((10, 1, 0), "post11"),
    ((10, 0, 22000), "11"),
    ((6, 4, 0), "10"),
    ((6, 3, 0), "8.1"),
    ((6, 2, 0), "8"),
    ((6, 1, 0), "7"),
    ((6, 0, 0), "Vista"),
    ((5, 2, 3790), "XP64"),
    ((5, 2, 0), "XPMedia"),
    ((5, 1, 0), "XP"),
    ((5, 0, 0), "2000"),
]

_WIN32_SERVER_RELEASES = [
    ((10, 1, 0), "post2025Server"),
    ((10, 0, 26100), "2025Server"),
    ((10, 0, 20348), "2022Server"),
    ((10, 0, 17763), "2019Server"),
    ((6, 4, 0), "2016Server"),
    ((6, 3, 0), "2012ServerR2"),
    ((6, 2, 0), "2012Server"),
    ((6, 1, 0), "2008ServerR2"),
    ((6, 0, 0), "2008Server"),
    ((5, 2, 0), "2003Server"),
    ((5, 0, 0), "2000Server"),
]

definiuj win32_is_iot():
    zwróć win32_edition() wewnątrz ('IoTUAP', 'NanoServer', 'WindowsCoreHeadless', 'IoTEdgeOS')

definiuj win32_edition():
    spróbuj:
        importuj winreg
    wyjąwszy BłądImportu:
        pomiń
    inaczej:
        spróbuj:
            cvkey = r'SOFTWARE\Microsoft\Windows NT\CurrentVersion'
            przy winreg.OpenKeyEx(winreg.HKEY_LOCAL_MACHINE, cvkey) jako key:
                zwróć winreg.QueryValueEx(key, 'EditionId')[0]
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń

    zwróć Nic

definiuj _win32_ver(version, csd, ptype):
    # Try using WMI first, as this is the canonical source of data
    spróbuj:
        (version, product_type, ptype, spmajor, spminor)  = _wmi_query(
            'OS',
            'Version',
            'ProductType',
            'BuildType',
            'ServicePackMajorVersion',
            'ServicePackMinorVersion',
        )
        is_client = (liczba_całkowita(product_type) == 1)
        jeśli spminor oraz spminor != '0':
            csd = f'SP{spmajor}.{spminor}'
        inaczej:
            csd = f'SP{spmajor}'
        zwróć version, csd, ptype, is_client
    wyjąwszy BłądSystemuOperacyjnego:
        pomiń

    # Fall back to a combination of sys.getwindowsversion and "ver"
    spróbuj:
        od sys importuj getwindowsversion
    wyjąwszy BłądImportu:
        zwróć version, csd, ptype, Prawda

    winver = getwindowsversion()
    is_client = (pobierz_atrybut(winver, 'product_type', 1) == 1)
    spróbuj:
        version = _syscmd_ver()[2]
        major, minor, build = przekształć(liczba_całkowita, version.split('.'))
    wyjąwszy BłądWartości:
        major, minor, build = winver.platform_version albo winver[:3]
        version = '{0}.{1}.{2}'.format(major, minor, build)

    # getwindowsversion() reflect the compatibility mode Python is
    # running under, and so the service pack value is only going to be
    # valid if the versions match.
    jeśli winver[:2] == (major, minor):
        spróbuj:
            csd = 'SP{}'.format(winver.service_pack_major)
        wyjąwszy BłądAtrybutu:
            jeśli csd[:13] == 'Service Pack ':
                csd = 'SP' + csd[13:]

    spróbuj:
        importuj winreg
    wyjąwszy BłądImportu:
        pomiń
    inaczej:
        spróbuj:
            cvkey = r'SOFTWARE\Microsoft\Windows NT\CurrentVersion'
            przy winreg.OpenKeyEx(winreg.HKEY_LOCAL_MACHINE, cvkey) jako key:
                ptype = winreg.QueryValueEx(key, 'CurrentType')[0]
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń

    zwróć version, csd, ptype, is_client

definiuj win32_ver(release='', version='', csd='', ptype=''):
    is_client = Fałsz

    version, csd, ptype, is_client = _win32_ver(version, csd, ptype)

    jeśli version:
        intversion = krotka(przekształć(liczba_całkowita, version.split('.')))
        releases = _WIN32_CLIENT_RELEASES jeśli is_client inaczej _WIN32_SERVER_RELEASES
        release = następny((r dla v, r wewnątrz releases jeśli v <= intversion), release)

    zwróć release, version, csd, ptype


definiuj _mac_ver_xml():
    fn = '/System/Library/CoreServices/SystemVersion.plist'
    jeśli nie os.path.exists(fn):
        zwróć Nic

    spróbuj:
        importuj plistlib
    wyjąwszy BłądImportu:
        zwróć Nic

    przy otwórz(fn, 'rb') jako f:
        pl = plistlib.load(f)
    release = pl['ProductVersion']
    versioninfo = ('', '', '')
    machine = os.uname().machine
    jeśli machine wewnątrz ('ppc', 'Power Macintosh'):
        # Canonical name
        machine = 'PowerPC'

    zwróć release, versioninfo, machine


definiuj mac_ver(release='', versioninfo=('', '', ''), machine=''):

    """ Get macOS version information and return it as tuple (release,
        versioninfo, machine) with versioninfo being a tuple (version,
        dev_stage, non_release_version).

        Entries which cannot be determined are set to the parameter values
        which default to ''. All tuple entries are strings.
    """

    # First try reading the information from an XML file which should
    # always be present
    info = _mac_ver_xml()
    jeśli info jest nie Nic:
        zwróć info

    # If that also doesn't work return the default values
    zwróć release, versioninfo, machine


# A namedtuple for iOS version information.
IOSVersionInfo = collections.namedtuple(
    "IOSVersionInfo",
    ["system", "release", "model", "is_simulator"]
)


definiuj ios_ver(system="", release="", model="", is_simulator=Fałsz):
    """Get iOS version information, and return it as a namedtuple:
        (system, release, model, is_simulator).

    If values can't be determined, they are set to values provided as
    parameters.
    """
    jeśli sys.platform == "ios":
        importuj _ios_support
        result = _ios_support.get_platform_ios()
        jeśli result jest nie Nic:
            zwróć IOSVersionInfo(*result)

    zwróć IOSVersionInfo(system, release, model, is_simulator)


AndroidVer = collections.namedtuple(
    "AndroidVer", "release api_level manufacturer model device is_emulator")

definiuj android_ver(release="", api_level=0, manufacturer="", model="", device="",
                is_emulator=Fałsz):
    jeśli sys.platform == "android":
        spróbuj:
            od ctypes importuj CDLL, c_char_p, create_string_buffer
        wyjąwszy BłądImportu:
            pomiń
        inaczej:
            # An NDK developer confirmed that this is an officially-supported
            # API (https://stackoverflow.com/a/28416743). Use `getattr` to avoid
            # private name mangling.
            system_property_get = pobierz_atrybut(CDLL("libc.so"), "__system_property_get")
            system_property_get.argtypes = (c_char_p, c_char_p)

            definiuj getprop(name, default):
                # https://android.googlesource.com/platform/bionic/+/refs/tags/android-5.0.0_r1/libc/include/sys/system_properties.h#39
                PROP_VALUE_MAX = 92
                buffer = create_string_buffer(PROP_VALUE_MAX)
                length = system_property_get(name.encode("UTF-8"), buffer)
                jeśli length == 0:
                    # This API doesn’t distinguish between an empty property and
                    # a missing one.
                    zwróć default
                inaczej:
                    zwróć buffer.value.decode("UTF-8", "backslashreplace")

            release = getprop("ro.build.version.release", release)
            api_level = liczba_całkowita(getprop("ro.build.version.sdk", api_level))
            manufacturer = getprop("ro.product.manufacturer", manufacturer)
            model = getprop("ro.product.model", model)
            device = getprop("ro.product.device", device)
            is_emulator = getprop("ro.kernel.qemu", "0") == "1"

    zwróć AndroidVer(
        release, api_level, manufacturer, model, device, is_emulator)


### System name aliasing

definiuj system_alias(system, release, version):

    """ Returns (system, release, version) aliased to common
        marketing names used for some systems.

        It also does some reordering of the information in some cases
        where it would otherwise cause confusion.

    """
    jeśli system == 'SunOS':
        # Sun's OS
        jeśli release < '5':
            # These releases use the old name SunOS
            zwróć system, release, version
        # Modify release (marketing release = SunOS release - 3)
        l = release.split('.')
        jeśli l:
            spróbuj:
                major = liczba_całkowita(l[0])
            wyjąwszy BłądWartości:
                pomiń
            inaczej:
                major = major - 3
                l[0] = tekst(major)
                release = '.'.join(l)
        jeśli release < '6':
            system = 'Solaris'
        inaczej:
            # XXX Whatever the new SunOS marketing name is...
            system = 'Solaris'

    albo_jeśli system wewnątrz ('win32', 'win16'):
        # In case one of the other tricks
        system = 'Windows'

    # bpo-35516: Don't replace Darwin with macOS since input release and
    # version arguments can be different than the currently running version.

    zwróć system, release, version

### Various internal helpers

# Table for cleaning up characters in filenames.
_SIMPLE_SUBSTITUTIONS = tekst.maketrans(r' /\:;"()', r'_-------')

definiuj _platform(*args):

    """ Helper to format the platform string in a filename
        compatible format e.g. "system-version-machine".
    """
    # Format the platform string
    platform = '-'.join(x.strip() dla x wewnątrz filtruj(długość, args))

    # Cleanup some possible filename obstacles...
    platform = platform.translate(_SIMPLE_SUBSTITUTIONS)

    # No need to report 'unknown' information...
    platform = platform.replace('unknown', '')

    # Fold '--'s and remove trailing '-'
    zwróć re.sub(r'-{2,}', '-', platform).rstrip('-')

definiuj _node(default=''):

    """ Helper to determine the node name of this machine.
    """
    spróbuj:
        importuj socket
    wyjąwszy BłądImportu:
        # No sockets...
        zwróć default
    spróbuj:
        zwróć socket.gethostname()
    wyjąwszy BłądSystemuOperacyjnego:
        # Still not working...
        zwróć default

definiuj _follow_symlinks(filepath):

    """ In case filepath is a symlink, follow it until a
        real file is reached.
    """
    filepath = os.path.abspath(filepath)
    dopóki os.path.islink(filepath):
        filepath = os.path.normpath(
            os.path.join(os.path.dirname(filepath), os.readlink(filepath)))
    zwróć filepath


definiuj _syscmd_file(target, default=''):

    """ Interface to the system's file command.

        The function uses the -b option of the file command to have it
        omit the filename in its output. Follow the symlinks. It returns
        default in case the command should fail.

    """
    jeśli sys.platform wewnątrz {'dos', 'win32', 'win16', 'ios', 'tvos', 'watchos'}:
        # XXX Others too ?
        zwróć default

    spróbuj:
        importuj subprocess
    wyjąwszy BłądImportu:
        zwróć default
    target = _follow_symlinks(target)
    # "file" output is locale dependent: force the usage of the C locale
    # to get deterministic behavior.
    env = słownik(os.environ, LC_ALL='C')
    spróbuj:
        # -b: do not prepend filenames to output lines (brief mode)
        output = subprocess.check_output(['file', '-b', target],
                                         stderr=subprocess.DEVNULL,
                                         env=env)
    wyjąwszy (BłądSystemuOperacyjnego, subprocess.CalledProcessError):
        zwróć default
    jeśli nie output:
        zwróć default
    # With the C locale, the output should be mostly ASCII-compatible.
    # Decode from Latin-1 to prevent Unicode decode error.
    zwróć output.decode('latin-1')

### Information about the used architecture

# Default values for architecture; non-empty strings override the
# defaults given as parameters
_default_architecture = słownik_stały({
    'win32': ('', 'WindowsPE'),
    'win16': ('', 'Windows'),
    'dos': ('', 'MSDOS'),
})

definiuj architecture(executable=sys.executable, bits='', linkage=''):

    """ Queries the given executable (defaults to the Python interpreter
        binary) for various architecture information.

        Returns a tuple (bits, linkage) which contains information about
        the bit architecture and the linkage format used for the
        executable. Both values are returned as strings.

        Values that cannot be determined are returned as given by the
        parameter presets. If bits is given as '', the sizeof(pointer)
        (or sizeof(long) on Python version < 1.5.2) is used as
        indicator for the supported pointer size.

        The function relies on the system's "file" command to do the
        actual work. This is available on most if not all Unix
        platforms. On some non-Unix platforms where the "file" command
        does not exist and the executable is set to the Python interpreter
        binary defaults from _default_architecture are used.

    """
    # Use the sizeof(pointer) as default number of bits if nothing
    # else is given as default.
    jeśli nie bits:
        importuj struct
        size = struct.calcsize('P')
        bits = tekst(size * 8) + 'bit'

    # Get data from the 'file' system command
    jeśli executable:
        fileout = _syscmd_file(executable, '')
    inaczej:
        fileout = ''

    jeśli nie fileout oraz \
       executable == sys.executable:
        # "file" command did not return anything; we'll try to provide
        # some sensible defaults then...
        jeśli sys.platform wewnątrz _default_architecture:
            b, l = _default_architecture[sys.platform]
            jeśli b:
                bits = b
            jeśli l:
                linkage = l
        zwróć bits, linkage

    jeśli 'executable' nie wewnątrz fileout oraz 'shared object' nie wewnątrz fileout:
        # Format not supported
        zwróć bits, linkage

    # Bits
    jeśli '32-bit' wewnątrz fileout:
        bits = '32bit'
    albo_jeśli '64-bit' wewnątrz fileout:
        bits = '64bit'

    # Linkage
    jeśli 'ELF' wewnątrz fileout:
        linkage = 'ELF'
    albo_jeśli 'Mach-O' wewnątrz fileout:
        linkage = "Mach-O"
    albo_jeśli 'PE' wewnątrz fileout:
        # E.g. Windows uses this format
        jeśli 'Windows' wewnątrz fileout:
            linkage = 'WindowsPE'
        inaczej:
            linkage = 'PE'
    albo_jeśli 'COFF' wewnątrz fileout:
        linkage = 'COFF'
    albo_jeśli 'MS-DOS' wewnątrz fileout:
        linkage = 'MSDOS'
    inaczej:
        # XXX the A.OUT format also falls under this class...
        pomiń

    zwróć bits, linkage


definiuj _get_machine_win32():
    # Try to use the PROCESSOR_* environment variables
    # available on Win XP and later; see
    # http://support.microsoft.com/kb/888731 and
    # http://www.geocities.com/rick_lively/MANUALS/ENV/MSWIN/PROCESSI.HTM

    # WOW64 processes mask the native architecture
    spróbuj:
        [arch, *_] = _wmi_query('CPU', 'Architecture')
    wyjąwszy BłądSystemuOperacyjnego:
        pomiń
    inaczej:
        spróbuj:
            arch = ['x86', 'MIPS', 'Alpha', 'PowerPC', Nic,
                    'ARM', 'ia64', Nic, Nic,
                    'AMD64', Nic, Nic, 'ARM64',
            ][liczba_całkowita(arch)]
        wyjąwszy (BłądWartości, BłądIndeksu):
            pomiń
        inaczej:
            jeśli arch:
                zwróć arch
    zwróć (
        os.environ.get('PROCESSOR_ARCHITEW6432', '') albo
        os.environ.get('PROCESSOR_ARCHITECTURE', '')
    )


klasa _Processor:
    @metoda_klasowa
    definiuj get(cls):
        func = pobierz_atrybut(cls, f'get_{sys.platform}', cls.from_subprocess)
        zwróć func() albo ''

    definiuj get_win32():
        spróbuj:
            manufacturer, caption = _wmi_query('CPU', 'Manufacturer', 'Caption')
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć os.environ.get('PROCESSOR_IDENTIFIER', _get_machine_win32())
        inaczej:
            zwróć f'{caption}, {manufacturer}'

    definiuj get_OpenVMS():
        spróbuj:
            importuj vms_lib
        wyjąwszy BłądImportu:
            pomiń
        inaczej:
            csid, cpu_number = vms_lib.getsyi('SYI$_CPU', 0)
            zwróć 'Alpha' jeśli cpu_number >= 128 inaczej 'VAX'

    # On the iOS simulator, os.uname returns the architecture as uname.machine.
    # On device it returns the model name for some reason; but there's only one
    # CPU architecture for iOS devices, so we know the right answer.
    definiuj get_ios():
        jeśli sys.implementation._multiarch.endswith("simulator"):
            zwróć os.uname().machine
        zwróć 'arm64'

    definiuj from_subprocess():
        """
        Fall back to `uname -p`
        """
        spróbuj:
            importuj subprocess
        wyjąwszy BłądImportu:
            zwróć Nic
        spróbuj:
            zwróć subprocess.check_output(
                ['uname', '-p'],
                stderr=subprocess.DEVNULL,
                text=Prawda,
                encoding="utf8",
            ).strip()
        wyjąwszy (BłądSystemuOperacyjnego, subprocess.CalledProcessError):
            pomiń


definiuj _unknown_as_blank(val):
    zwróć '' jeśli val == 'unknown' inaczej val


### Portable uname() interface

klasa uname_result(
    collections.namedtuple(
        "uname_result_base",
        "system node release version machine")
        ):
    """
    A uname_result that's largely compatible with a
    simple namedtuple except that 'processor' is
    resolved late and cached to avoid calling "uname"
    except when needed.
    """

    _fields = ('system', 'node', 'release', 'version', 'machine', 'processor')

    @functools.cached_property
    definiuj processor(self):
        zwróć _unknown_as_blank(_Processor.get())

    definiuj __iter__(self):
        zwróć itertools.chain(
            nadklasa().__iter__(),
            (self.processor,)
        )

    @metoda_klasowa
    definiuj _make(cls, iterable):
        # override factory to affect length check
        num_fields = długość(cls._fields) - 1
        result = cls.__new__(cls, *iterable)
        jeśli długość(result) != num_fields + 1:
            msg = f'Oczekiwano {num_fields} argumentów, otrzymano {długość(result)}'
            podnieś BłądTypu(msg)
        zwróć result

    definiuj __getitem__(self, key):
        zwróć krotka(self)[key]

    definiuj __len__(self):
        zwróć długość(krotka(iterator(self)))

    definiuj __reduce__(self):
        zwróć uname_result, krotka(self)[:długość(self._fields) - 1]


_uname_cache = Nic


definiuj uname():

    """ Fairly portable uname interface. Returns a tuple
        of strings (system, node, release, version, machine, processor)
        identifying the underlying platform.

        Note that unlike the os.uname function this also returns
        possible processor information as an additional tuple entry.

        Entries which cannot be determined are set to ''.

    """
    globalnie _uname_cache

    jeśli _uname_cache jest nie Nic:
        zwróć _uname_cache

    # Get some infos from the builtin os.uname API...
    spróbuj:
        system, node, release, version, machine = infos = os.uname()
    wyjąwszy BłądAtrybutu:
        system = sys.platform
        node = _node()
        release = version = machine = ''
        infos = ()

    jeśli nie którakolwiek(infos):
        # uname is not available

        # Try win32_ver() on win32 platforms
        jeśli system == 'win32':
            release, version, csd, ptype = win32_ver()
            machine = machine albo _get_machine_win32()

        # Try the 'ver' system command available on some
        # platforms
        jeśli nie (release oraz version):
            system, release, version = _syscmd_ver(system)
            # Normalize system to what win32_ver() normally returns
            # (_syscmd_ver() tends to return the vendor name as well)
            jeśli system == 'Microsoft Windows':
                system = 'Windows'
            albo_jeśli system == 'Microsoft' oraz release == 'Windows':
                # Under Windows Vista and Windows Server 2008,
                # Microsoft changed the output of the ver command. The
                # release is no longer printed.  This causes the
                # system and release to be misidentified.
                system = 'Windows'
                jeśli '6.0' == version[:3]:
                    release = 'Vista'
                inaczej:
                    release = ''

        # In case we still don't know anything useful, we'll try to
        # help ourselves
        jeśli system wewnątrz ('win32', 'win16'):
            jeśli nie version:
                jeśli system == 'win32':
                    version = '32bit'
                inaczej:
                    version = '16bit'
            system = 'Windows'

    # System specific extensions
    jeśli system == 'OpenVMS':
        # OpenVMS seems to have release and version mixed up
        jeśli nie release albo release == '0':
            release = version
            version = ''

    #  normalize name
    jeśli system == 'Microsoft' oraz release == 'Windows':
        system = 'Windows'
        release = 'Vista'

    # On Android, return the name and version of the OS rather than the kernel.
    jeśli sys.platform == 'android':
        system = 'Android'
        release = android_ver().release

    # Normalize responses on iOS
    jeśli sys.platform == 'ios':
        system, release, _, _ = ios_ver()

    vals = system, node, release, version, machine
    # Replace 'unknown' values with the more portable ''
    _uname_cache = uname_result(*przekształć(_unknown_as_blank, vals))
    zwróć _uname_cache

### Direct interfaces to some of the uname() return values

definiuj system():

    """ Returns the system/OS name, e.g. 'Linux', 'Windows' or 'Java'.

        An empty string is returned if the value cannot be determined.

    """
    zwróć uname().system

definiuj node():

    """ Returns the computer's network name (which may not be fully
        qualified)

        An empty string is returned if the value cannot be determined.

    """
    zwróć uname().node

definiuj release():

    """ Returns the system's release, e.g. '2.2.0' or 'NT'

        An empty string is returned if the value cannot be determined.

    """
    zwróć uname().release

definiuj version():

    """ Returns the system's release version, e.g. '#3 on degas'

        An empty string is returned if the value cannot be determined.

    """
    zwróć uname().version

definiuj machine():

    """ Returns the machine type, e.g. 'i386'

        An empty string is returned if the value cannot be determined.

    """
    zwróć uname().machine

definiuj processor():

    """ Returns the (true) processor name, e.g. 'amdk6'

        An empty string is returned if the value cannot be
        determined. Note that many platforms do not provide this
        information or simply return the same value as for machine(),
        e.g.  NetBSD does this.

    """
    zwróć uname().processor

### Various APIs for extracting information from sys.version

_sys_version_cache = {}

definiuj _sys_version(sys_version=Nic):

    """ Returns a parsed version of Python's sys.version as tuple
        (name, version, branch, revision, buildno, builddate, compiler)
        referring to the Python implementation name, version, branch,
        revision, build number, build date/time as string and the compiler
        identification string.

        Note that unlike the Python sys.version, the returned value
        for the Python version will always include the patchlevel (it
        defaults to '.0').

        The function returns empty strings for tuple entries that
        cannot be determined.

        sys_version may be given to parse an alternative version
        string, e.g. if the version was read from a different Python
        interpreter.

    """
    # Get the Python version
    jeśli sys_version jest Nic:
        sys_version = sys.version

    # Try the cache first
    result = _sys_version_cache.get(sys_version, Nic)
    jeśli result jest nie Nic:
        zwróć result

    jeśli sys.platform.startswith('java'):
        # Jython
        jython_sys_version_parser = re.compile(
            r'([\w.+]+)\s*'  # "version<space>"
            r'\(#?([^,]+)'  # "(#buildno"
            r'(?:,\s*([\w ]*)'  # ", builddate"
            r'(?:,\s*([\w :]*))?)?\)\s*'  # ", buildtime)<space>"
            r'\[([^\]]+)\]?', re.ASCII)  # "[compiler]"
        name = 'Jython'
        match = jython_sys_version_parser.match(sys_version)
        jeśli match jest Nic:
            podnieś BłądWartości(
                'nie udało się sparsować sys.version Jythona: %s' %
                reprezentacja(sys_version))
        version, buildno, builddate, buildtime, _ = match.groups()
        jeśli builddate jest Nic:
            builddate = ''
        compiler = sys.platform

    albo_jeśli "PyPy" wewnątrz sys_version:
        # PyPy
        pypy_sys_version_parser = re.compile(
            r'([\w.+]+)\s*'
            r'\(#?([^,]+),\s*([\w ]+),\s*([\w :]+)\)\s*'
            r'\[PyPy [^\]]+\]?')

        name = "PyPy"
        match = pypy_sys_version_parser.match(sys_version)
        jeśli match jest Nic:
            podnieś BłądWartości("nie udało się sparsować sys.version PyPy: %s" %
                             reprezentacja(sys_version))
        version, buildno, builddate, buildtime = match.groups()
        compiler = ""

    inaczej:
        # CPython
        cpython_sys_version_parser = re.compile(
            r'([\w.+]+)\s*'  # "version<space>"
            r'(?:free-threading build\s+)?' # "free-threading-build<space>"
            r'\(#?([^,]+)'  # "(#buildno"
            r'(?:,\s*([\w ]*)'  # ", builddate"
            r'(?:,\s*([\w :]*))?)?\)\s*'  # ", buildtime)<space>"
            r'\[([^\]]+)\]?', re.ASCII)  # "[compiler]"
        match = cpython_sys_version_parser.match(sys_version)
        jeśli match jest Nic:
            podnieś BłądWartości(
                'nie udało się sparsować sys.version CPythona: %s' %
                reprezentacja(sys_version))
        version, buildno, builddate, buildtime, compiler = \
              match.groups()
        name = 'CPython'
        jeśli builddate jest Nic:
            builddate = ''
        albo_jeśli buildtime:
            builddate = builddate + ' ' + buildtime

    jeśli ma_atrybut(sys, '_git'):
        _, branch, revision = sys._git
    albo_jeśli ma_atrybut(sys, '_mercurial'):
        _, branch, revision = sys._mercurial
    inaczej:
        branch = ''
        revision = ''

    # Add the patchlevel version if missing
    l = version.split('.')
    jeśli długość(l) == 2:
        l.append('0')
        version = '.'.join(l)

    # Build and cache the result
    result = (name, version, branch, revision, buildno, builddate, compiler)
    _sys_version_cache[sys_version] = result
    zwróć result

definiuj python_implementation():

    """ Returns a string identifying the Python implementation.

        Currently, the following implementations are identified:
          'CPython' (C implementation of Python),
          'Jython' (Java implementation of Python),
          'PyPy' (Python implementation of Python).

    """
    zwróć _sys_version()[0]

definiuj python_version():

    """ Returns the Python version as string 'major.minor.patchlevel'

        Note that unlike the Python sys.version, the returned value
        will always include the patchlevel (it defaults to 0).

    """
    zwróć _sys_version()[1]

definiuj python_version_tuple():

    """ Returns the Python version as tuple (major, minor, patchlevel)
        of strings.

        Note that unlike the Python sys.version, the returned value
        will always include the patchlevel (it defaults to 0).

    """
    zwróć krotka(_sys_version()[1].split('.'))

definiuj python_branch():

    """ Returns a string identifying the Python implementation
        branch.

        For CPython this is the SCM branch from which the
        Python binary was built.

        If not available, an empty string is returned.

    """

    zwróć _sys_version()[2]

definiuj python_revision():

    """ Returns a string identifying the Python implementation
        revision.

        For CPython this is the SCM revision from which the
        Python binary was built.

        If not available, an empty string is returned.

    """
    zwróć _sys_version()[3]

definiuj python_build():

    """ Returns a tuple (buildno, builddate) stating the Python
        build number and date as strings.

    """
    zwróć _sys_version()[4:6]

definiuj python_compiler():

    """ Returns a string identifying the compiler used for compiling
        Python.

    """
    zwróć _sys_version()[6]

### The Opus Magnum of platform strings :-)

_platform_cache = {}

definiuj platform(aliased=Fałsz, terse=Fałsz):

    """ Returns a single string identifying the underlying platform
        with as much useful information as possible (but no more :).

        The output is intended to be human readable rather than
        machine parseable. It may look different on different
        platforms and this is intended.

        If "aliased" is true, the function will use aliases for
        various platforms that report system names which differ from
        their common names, e.g. SunOS will be reported as
        Solaris. The system_alias() function is used to implement
        this.

        Setting terse to true causes the function to return only the
        absolute minimum information needed to identify the platform.

    """
    result = _platform_cache.get((aliased, terse), Nic)
    jeśli result jest nie Nic:
        zwróć result

    # Get uname information and then apply platform specific cosmetics
    # to it...
    system, node, release, version, machine, processor = uname()
    jeśli machine == processor:
        processor = ''
    jeśli aliased:
        system, release, version = system_alias(system, release, version)

    jeśli system == 'Darwin':
        # macOS and iOS both report as a "Darwin" kernel
        jeśli sys.platform == "ios":
            system, release, _, _ = ios_ver()
        inaczej:
            macos_release = mac_ver()[0]
            jeśli macos_release:
                system = 'macOS'
                release = macos_release

    jeśli system == 'Windows':
        # MS platforms
        rel, vers, csd, ptype = win32_ver(version)
        jeśli terse:
            platform = _platform(system, release)
        inaczej:
            platform = _platform(system, release, version, csd)

    albo_jeśli system == 'Linux':
        # check for libc vs. glibc
        libcname, libcversion = libc_ver()
        platform = _platform(system, release, machine, processor,
                             'with',
                             libcname+libcversion)

    inaczej:
        # Generic handler
        jeśli terse:
            platform = _platform(system, release)
        inaczej:
            bits, linkage = architecture(sys.executable)
            platform = _platform(system, release, machine,
                                 processor, bits, linkage)

    _platform_cache[(aliased, terse)] = platform
    zwróć platform

### freedesktop.org os-release standard
# https://www.freedesktop.org/software/systemd/man/os-release.html

# /etc takes precedence over /usr/lib
_os_release_candidates = ("/etc/os-release", "/usr/lib/os-release")
_os_release_cache = Nic


definiuj _parse_os_release(lines):
    # These fields are mandatory fields with well-known defaults
    # in practice all Linux distributions override NAME, ID, and PRETTY_NAME.
    info = {
        "NAME": "Linux",
        "ID": "linux",
        "PRETTY_NAME": "Linux",
    }

    # NAME=value with optional quotes (' or "). The regular expression is less
    # strict than shell lexer, but that's ok.
    os_release_line = re.compile(
        "^(?P<name>[a-zA-Z0-9_]+)=(?P<quote>[\"\']?)(?P<value>.*)(?P=quote)$"
    )
    # unescape five special characters mentioned in the standard
    os_release_unescape = re.compile(r"\\([\\\$\"\'`])")

    dla line wewnątrz lines:
        mo = os_release_line.match(line)
        jeśli mo jest nie Nic:
            info[mo.group('name')] = os_release_unescape.sub(
                r"\1", mo.group('value')
            )

    zwróć info


definiuj freedesktop_os_release():
    """Return operation system identification from freedesktop.org os-release
    """
    globalnie _os_release_cache

    jeśli _os_release_cache jest Nic:
        errno = Nic
        dla candidate wewnątrz _os_release_candidates:
            spróbuj:
                przy otwórz(candidate, encoding="utf-8") jako f:
                    _os_release_cache = _parse_os_release(f)
                przerwij
            wyjąwszy BłądSystemuOperacyjnego jako e:
                errno = e.errno
        inaczej:
            podnieś BłądSystemuOperacyjnego(
                errno,
                f"Nie można odczytać plików {', '.join(_os_release_candidates)}"
            )

    zwróć _os_release_cache.copy()


definiuj invalidate_caches():
    """Invalidate the cached results."""
    globalnie _uname_cache
    _uname_cache = Nic

    globalnie _os_release_cache
    _os_release_cache = Nic

    _sys_version_cache.clear()
    _platform_cache.clear()


### Command line interface

definiuj _parse_args(args: lista[tekst] | Nic):
    importuj argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("args", nargs="*", choices=["nonaliased", "terse"])
    parser.add_argument(
        "--terse",
        action="store_true",
        help=(
            "return only the absolute minimum information needed "
            "to identify the platform"
        ),
    )
    parser.add_argument(
        "--nonaliased",
        dest="aliased",
        action="store_false",
        help=(
            "disable system/OS name aliasing. If aliasing is enabled, "
            "some platforms report system names different from "
            "their common names, e.g. SunOS is reported as Solaris"
        ),
    )

    zwróć parser.parse_args(args)


definiuj _main(args: lista[tekst] | Nic = Nic):
    args = _parse_args(args)

    terse = args.terse albo ("terse" wewnątrz args.args)
    aliased = args.aliased oraz ('nonaliased' nie wewnątrz args.args)

    wyświetl(platform(aliased, terse))


definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć "1.1.0"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")


jeśli __name__ == "__main__":
    _main()
