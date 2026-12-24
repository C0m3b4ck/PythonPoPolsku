"""Interfaces for launching and remotely controlling web browsers."""

importuj builtins  # because we override open
importuj os
lazy importuj plistlib
importuj shlex
importuj shutil
importuj sys
importuj subprocess
importuj threading

__all__ = ["Error", "open", "open_new", "open_new_tab", "get", "register"]


klasa Error(Wyjątek):
    pomiń


_lock = threading.RLock()
_browsers = {}                  # Dictionary of available browser controllers
_tryorder = Nic                # Preference order of available browsers
_os_preferred_browser = Nic    # The preferred browser


definiuj register(name, klass, instance=Nic, *, preferred=Fałsz):
    """Register a browser connector."""
    przy _lock:
        jeśli _tryorder jest Nic:
            register_standard_browsers()
        _browsers[name.lower()] = [klass, instance]

        # Preferred browsers go to the front of the list.
        # Need to match to the default browser returned by xdg-settings, which
        # may be of the form e.g. "firefox.desktop".
        jeśli preferred albo (_os_preferred_browser oraz f'{name}.desktop' == _os_preferred_browser):
            _tryorder.insert(0, name)
        inaczej:
            _tryorder.append(name)


definiuj get(using=Nic):
    """Return a browser launcher instance appropriate for the environment."""
    jeśli _tryorder jest Nic:
        przy _lock:
            jeśli _tryorder jest Nic:
                register_standard_browsers()
    jeśli using jest nie Nic:
        alternatives = [using]
    inaczej:
        alternatives = _tryorder
    dla browser wewnątrz alternatives:
        jeśli '%s' wewnątrz browser:
            # User gave us a command line, split it into name and args
            browser = shlex.split(browser)
            jeśli browser[-1] == '&':
                zwróć BackgroundBrowser(browser[:-1])
            inaczej:
                zwróć GenericBrowser(browser)
        inaczej:
            # User gave us a browser name or path.
            spróbuj:
                command = _browsers[browser.lower()]
            wyjąwszy BłądKlucza:
                command = _synthesize(browser)
            jeśli command[1] jest nie Nic:
                zwróć command[1]
            albo_jeśli command[0] jest nie Nic:
                zwróć command[0]()
    podnieś Error("nie udało się zlokalizować uruchamialnej przeglądarki")


# Please note: the following definition hides a builtin function.
# It is recommended one does "import webbrowser" and uses webbrowser.open(url)
# instead of "from webbrowser import *".

definiuj open(url, new=0, autoraise=Prawda):
    """Display url using the default browser.

    If possible, open url in a location determined by new.
    - 0: the same browser window (the default).
    - 1: a new browser window.
    - 2: a new browser page ("tab").
    If possible, autoraise raises the window (the default) or not.

    If opening the browser succeeds, return True.
    If there is a problem, return False.
    """
    jeśli _tryorder jest Nic:
        przy _lock:
            jeśli _tryorder jest Nic:
                register_standard_browsers()
    dla name wewnątrz _tryorder:
        browser = get(name)
        jeśli browser.open(url, new, autoraise):
            zwróć Prawda
    zwróć Fałsz


definiuj open_new(url):
    """Open url in a new window of the default browser.

    If not possible, then open url in the only browser window.
    """
    zwróć open(url, 1)


definiuj open_new_tab(url):
    """Open url in a new page ("tab") of the default browser.

    If not possible, then the behavior becomes equivalent to open_new().
    """
    zwróć open(url, 2)


definiuj _synthesize(browser, *, preferred=Fałsz):
    """Attempt to synthesize a controller based on existing controllers.

    This is useful to create a controller when a user specifies a path to
    an entry in the BROWSER environment variable -- we can copy a general
    controller to operate using a specific installation of the desired
    browser in this way.

    If we can't create a controller in this way, or if there is no
    executable for the requested browser, return [None, None].

    """
    cmd = browser.split()[0]
    jeśli nie shutil.which(cmd):
        zwróć [Nic, Nic]
    name = os.path.basename(cmd)
    spróbuj:
        command = _browsers[name.lower()]
    wyjąwszy BłądKlucza:
        zwróć [Nic, Nic]
    # now attempt to clone to fit the new name:
    controller = command[1]
    jeśli controller oraz name.lower() == controller.basename:
        importuj copy
        controller = copy.copy(controller)
        controller.name = browser
        controller.basename = os.path.basename(browser)
        register(browser, Nic, instance=controller, preferred=preferred)
        zwróć [Nic, controller]
    zwróć [Nic, Nic]


# General parent classes

klasa BaseBrowser:
    """Parent class for all browsers. Do not use directly."""

    args = ['%s']

    definiuj __init__(self, name=""):
        self.name = name
        self.basename = name

    definiuj open(self, url, new=0, autoraise=Prawda):
        podnieś BłądNiezaimplementowania

    definiuj open_new(self, url):
        zwróć self.open(url, 1)

    definiuj open_new_tab(self, url):
        zwróć self.open(url, 2)

    @metoda_statyczna
    definiuj _check_url(url):
        """Ensures that the URL is safe to pass to subprocesses as a parameter"""
        jeśli url oraz url.lstrip().startswith("-"):
            podnieś BłądWartości(f"Nieprawidłowy adres URL (nie może zaczynać się od myślnika): {url!r}")


klasa GenericBrowser(BaseBrowser):
    """Class for all browsers started with a command
       and without remote functionality."""

    definiuj __init__(self, name):
        jeśli jest_instancją(name, tekst):
            self.name = name
            self.args = ["%s"]
        inaczej:
            # name should be a list with arguments
            self.name = name[0]
            self.args = name[1:]
        self.basename = os.path.basename(self.name)

    definiuj open(self, url, new=0, autoraise=Prawda):
        sys.audit("webbrowser.open", url)
        self._check_url(url)
        cmdline = [self.name] + [arg.replace("%s", url)
                                 dla arg wewnątrz self.args]
        spróbuj:
            jeśli sys.platform[:3] == 'win':
                p = subprocess.Popen(cmdline)
            inaczej:
                p = subprocess.Popen(cmdline, close_fds=Prawda)
            zwróć nie p.wait()
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć Fałsz


klasa BackgroundBrowser(GenericBrowser):
    """Class for all browsers which are to be started in the
       background."""

    definiuj open(self, url, new=0, autoraise=Prawda):
        cmdline = [self.name] + [arg.replace("%s", url)
                                 dla arg wewnątrz self.args]
        sys.audit("webbrowser.open", url)
        self._check_url(url)
        spróbuj:
            jeśli sys.platform[:3] == 'win':
                p = subprocess.Popen(cmdline)
            inaczej:
                p = subprocess.Popen(cmdline, close_fds=Prawda,
                                     start_new_session=Prawda)
            zwróć p.poll() jest Nic
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć Fałsz


klasa UnixBrowser(BaseBrowser):
    """Parent class for all Unix browsers with remote functionality."""

    raise_opts = Nic
    background = Fałsz
    redirect_stdout = Prawda
    # In remote_args, %s will be replaced with the requested URL.  %action will
    # be replaced depending on the value of 'new' passed to open.
    # remote_action is used for new=0 (open).  If newwin is not None, it is
    # used for new=1 (open_new).  If newtab is not None, it is used for
    # new=3 (open_new_tab).  After both substitutions are made, any empty
    # strings in the transformed remote_args list will be removed.
    remote_args = ['%action', '%s']
    remote_action = Nic
    remote_action_newwin = Nic
    remote_action_newtab = Nic

    definiuj _invoke(self, args, remote, autoraise, url=Nic):
        raise_opt = []
        jeśli remote oraz self.raise_opts:
            # use autoraise argument only for remote invocation
            autoraise = liczba_całkowita(autoraise)
            opt = self.raise_opts[autoraise]
            jeśli opt:
                raise_opt = [opt]

        cmdline = [self.name] + raise_opt + args

        jeśli remote albo self.background:
            inout = subprocess.DEVNULL
        inaczej:
            # for TTY browsers, we need stdin/out
            inout = Nic
        p = subprocess.Popen(cmdline, close_fds=Prawda, stdin=inout,
                             stdout=(self.redirect_stdout oraz inout albo Nic),
                             stderr=inout, start_new_session=Prawda)
        jeśli remote:
            # wait at most five seconds. If the subprocess is not finished, the
            # remote invocation has (hopefully) started a new instance.
            spróbuj:
                rc = p.wait(5)
                # if remote call failed, open() will try direct invocation
                zwróć nie rc
            wyjąwszy subprocess.TimeoutExpired:
                zwróć Prawda
        albo_jeśli self.background:
            jeśli p.poll() jest Nic:
                zwróć Prawda
            inaczej:
                zwróć Fałsz
        inaczej:
            zwróć nie p.wait()

    definiuj open(self, url, new=0, autoraise=Prawda):
        sys.audit("webbrowser.open", url)
        jeśli new == 0:
            action = self.remote_action
        albo_jeśli new == 1:
            action = self.remote_action_newwin
        albo_jeśli new == 2:
            jeśli self.remote_action_newtab jest Nic:
                action = self.remote_action_newwin
            inaczej:
                action = self.remote_action_newtab
        inaczej:
            podnieś Error("Nieprawidłowy parametr 'new' dla open(); "
                        f"oczekiwano 0, 1 lub 2, otrzymano {new}")

        self._check_url(url.replace("%action", action))

        args = [arg.replace("%action", action).replace("%s", url)
                dla arg wewnątrz self.remote_args]
        args = [arg dla arg wewnątrz args jeśli arg]
        success = self._invoke(args, Prawda, autoraise, url)
        jeśli nie success:
            # remote invocation failed, try straight way
            args = [arg.replace("%s", url) dla arg wewnątrz self.args]
            zwróć self._invoke(args, Fałsz, Fałsz)
        inaczej:
            zwróć Prawda


klasa Mozilla(UnixBrowser):
    """Launcher class for Mozilla browsers."""

    remote_args = ['%action', '%s']
    remote_action = ""
    remote_action_newwin = "-new-window"
    remote_action_newtab = "-new-tab"
    background = Prawda


klasa Epiphany(UnixBrowser):
    """Launcher class for Epiphany browser."""

    raise_opts = ["-noraise", ""]
    remote_args = ['%action', '%s']
    remote_action = "-n"
    remote_action_newwin = "-w"
    background = Prawda


klasa Chrome(UnixBrowser):
    """Launcher class for Google Chrome browser."""

    remote_args = ['%action', '%s']
    remote_action = ""
    remote_action_newwin = "--new-window"
    remote_action_newtab = ""
    background = Prawda


Chromium = Chrome


klasa Opera(UnixBrowser):
    """Launcher class for Opera browser."""

    remote_args = ['%action', '%s']
    remote_action = ""
    remote_action_newwin = "--new-window"
    remote_action_newtab = ""
    background = Prawda


klasa Elinks(UnixBrowser):
    """Launcher class for Elinks browsers."""

    remote_args = ['-remote', 'openURL(%s%action)']
    remote_action = ""
    remote_action_newwin = ",new-window"
    remote_action_newtab = ",new-tab"
    background = Fałsz

    # elinks doesn't like its stdout to be redirected -
    # it uses redirected stdout as a signal to do -dump
    redirect_stdout = Fałsz


klasa Konqueror(BaseBrowser):
    """Controller for the KDE File Manager (kfm, or Konqueror).

    See the output of ``kfmclient --commands``
    for more information on the Konqueror remote-control interface.
    """

    definiuj open(self, url, new=0, autoraise=Prawda):
        sys.audit("webbrowser.open", url)
        self._check_url(url)
        # XXX Currently I know no way to prevent KFM from opening a new win.
        jeśli new == 2:
            action = "newTab"
        inaczej:
            action = "openURL"

        devnull = subprocess.DEVNULL

        spróbuj:
            p = subprocess.Popen(["kfmclient", action, url],
                                 close_fds=Prawda, stdin=devnull,
                                 stdout=devnull, stderr=devnull)
        wyjąwszy BłądSystemuOperacyjnego:
            # fall through to next variant
            pomiń
        inaczej:
            p.wait()
            # kfmclient's return code unfortunately has no meaning as it seems
            zwróć Prawda

        spróbuj:
            p = subprocess.Popen(["konqueror", "--silent", url],
                                 close_fds=Prawda, stdin=devnull,
                                 stdout=devnull, stderr=devnull,
                                 start_new_session=Prawda)
        wyjąwszy BłądSystemuOperacyjnego:
            # fall through to next variant
            pomiń
        inaczej:
            jeśli p.poll() jest Nic:
                # Should be running now.
                zwróć Prawda

        spróbuj:
            p = subprocess.Popen(["kfm", "-d", url],
                                 close_fds=Prawda, stdin=devnull,
                                 stdout=devnull, stderr=devnull,
                                 start_new_session=Prawda)
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć Fałsz
        inaczej:
            zwróć p.poll() jest Nic


klasa Edge(UnixBrowser):
    """Launcher class for Microsoft Edge browser."""

    remote_args = ['%action', '%s']
    remote_action = ""
    remote_action_newwin = "--new-window"
    remote_action_newtab = ""
    background = Prawda


#
# Platform support for Unix
#

# These are the right tests because all these Unix browsers require either
# a console terminal or an X display to run.

definiuj register_X_browsers():

    # use xdg-open if around
    jeśli shutil.which("xdg-open"):
        register("xdg-open", Nic, BackgroundBrowser("xdg-open"))

    # Opens an appropriate browser for the URL scheme according to
    # freedesktop.org settings (GNOME, KDE, XFCE, etc.)
    jeśli shutil.which("gio"):
        register("gio", Nic, BackgroundBrowser(["gio", "open", "--", "%s"]))

    xdg_desktop = os.getenv("XDG_CURRENT_DESKTOP", "").split(":")

    # The default GNOME3 browser
    jeśli (("GNOME" wewnątrz xdg_desktop albo
         "GNOME_DESKTOP_SESSION_ID" wewnątrz os.environ) oraz
            shutil.which("gvfs-open")):
        register("gvfs-open", Nic, BackgroundBrowser("gvfs-open"))

    # The default KDE browser
    jeśli (("KDE" wewnątrz xdg_desktop albo
         "KDE_FULL_SESSION" wewnątrz os.environ) oraz
            shutil.which("kfmclient")):
        register("kfmclient", Konqueror, Konqueror("kfmclient"))

    # Common symbolic link for the default X11 browser
    jeśli shutil.which("x-www-browser"):
        register("x-www-browser", Nic, BackgroundBrowser("x-www-browser"))

    # The Mozilla browsers
    dla browser wewnątrz ("firefox", "iceweasel", "seamonkey", "mozilla-firefox",
                    "mozilla"):
        jeśli shutil.which(browser):
            register(browser, Nic, Mozilla(browser))

    # Konqueror/kfm, the KDE browser.
    jeśli shutil.which("kfm"):
        register("kfm", Konqueror, Konqueror("kfm"))
    albo_jeśli shutil.which("konqueror"):
        register("konqueror", Konqueror, Konqueror("konqueror"))

    # Gnome's Epiphany
    jeśli shutil.which("epiphany"):
        register("epiphany", Nic, Epiphany("epiphany"))

    # Google Chrome/Chromium browsers
    dla browser wewnątrz ("google-chrome", "chrome", "chromium", "chromium-browser"):
        jeśli shutil.which(browser):
            register(browser, Nic, Chrome(browser))

    # Opera, quite popular
    jeśli shutil.which("opera"):
        register("opera", Nic, Opera("opera"))

    jeśli shutil.which("microsoft-edge"):
        register("microsoft-edge", Nic, Edge("microsoft-edge"))


definiuj register_standard_browsers():
    globalnie _tryorder
    _tryorder = []

    jeśli sys.platform == 'darwin':
        register("MacOS", Nic, MacOS('default'))
        register("MacOSX", Nic, MacOS('default'))  # backward compat alias
        register("chrome", Nic, MacOS('google chrome'))
        register("chromium", Nic, MacOS('chromium'))
        register("firefox", Nic, MacOS('firefox'))
        register("safari", Nic, MacOS('safari'))
        register("opera", Nic, MacOS('opera'))
        register("microsoft-edge", Nic, MacOS('microsoft edge'))
        register("brave", Nic, MacOS('brave browser'))
        # macOS can use below Unix support (but we prefer using the macOS
        # specific stuff)

    jeśli sys.platform == "ios":
        register("iosbrowser", Nic, IOSBrowser(), preferred=Prawda)

    jeśli sys.platform == "serenityos":
        # SerenityOS webbrowser, simply called "Browser".
        register("Browser", Nic, BackgroundBrowser("Browser"))

    jeśli sys.platform[:3] == "win":
        # First try to use the default Windows browser
        register("windows-default", WindowsDefault)

        # Detect some common Windows browsers, fallback to Microsoft Edge
        # location in 64-bit Windows
        edge64 = os.path.join(os.environ.get("PROGRAMFILES(x86)", "C:\\Program Files (x86)"),
                              "Microsoft\\Edge\\Application\\msedge.exe")
        # location in 32-bit Windows
        edge32 = os.path.join(os.environ.get("PROGRAMFILES", "C:\\Program Files"),
                              "Microsoft\\Edge\\Application\\msedge.exe")
        dla browser wewnątrz ("firefox", "seamonkey", "mozilla", "chrome",
                        "opera", edge64, edge32):
            jeśli shutil.which(browser):
                register(browser, Nic, BackgroundBrowser(browser))
        jeśli shutil.which("MicrosoftEdge.exe"):
            register("microsoft-edge", Nic, Edge("MicrosoftEdge.exe"))
    inaczej:
        # Prefer X browsers if present
        #
        # NOTE: Do not check for X11 browser on macOS,
        # XQuartz installation sets a DISPLAY environment variable and will
        # autostart when someone tries to access the display. Mac users in
        # general don't need an X11 browser.
        jeśli sys.platform != "darwin" oraz (os.environ.get("DISPLAY") albo os.environ.get("WAYLAND_DISPLAY")):
            spróbuj:
                cmd = "xdg-settings get default-web-browser".split()
                raw_result = subprocess.check_output(cmd, stderr=subprocess.DEVNULL)
                result = raw_result.decode().strip()
            wyjąwszy (NieZnalezionoPliku, subprocess.CalledProcessError,
                    BłądUprawnień, ToNieJestKatalog):
                pomiń
            inaczej:
                globalnie _os_preferred_browser
                _os_preferred_browser = result

            register_X_browsers()

        # Also try console browsers
        jeśli os.environ.get("TERM"):
            # Common symbolic link for the default text-based browser
            jeśli shutil.which("www-browser"):
                register("www-browser", Nic, GenericBrowser("www-browser"))
            # The Links/elinks browsers <http://links.twibright.com/>
            jeśli shutil.which("links"):
                register("links", Nic, GenericBrowser("links"))
            jeśli shutil.which("elinks"):
                register("elinks", Nic, Elinks("elinks"))
            # The Lynx browser <https://lynx.invisible-island.net/>, <http://lynx.browser.org/>
            jeśli shutil.which("lynx"):
                register("lynx", Nic, GenericBrowser("lynx"))
            # The w3m browser <http://w3m.sourceforge.net/>
            jeśli shutil.which("w3m"):
                register("w3m", Nic, GenericBrowser("w3m"))

    # OK, now that we know what the default preference orders for each
    # platform are, allow user to override them with the BROWSER variable.
    jeśli "BROWSER" wewnątrz os.environ:
        userchoices = os.environ["BROWSER"].split(os.pathsep)
        userchoices.reverse()

        # Treat choices in same way as if passed into get() but do register
        # and prepend to _tryorder
        dla cmdline wewnątrz userchoices:
            jeśli wszystkie(x nie wewnątrz cmdline dla x wewnątrz " \t"):
                # Assume this is the name of a registered command, use
                # that unless it is a GenericBrowser.
                spróbuj:
                    command = _browsers[cmdline.lower()]
                wyjąwszy BłądKlucza:
                    pomiń

                inaczej:
                    jeśli nie jest_instancją(command[1], GenericBrowser):
                        _tryorder.insert(0, cmdline.lower())
                        kontynuuj

            jeśli cmdline != '':
                cmd = _synthesize(cmdline, preferred=Prawda)
                jeśli cmd[1] jest Nic:
                    register(cmdline, Nic, GenericBrowser(cmdline), preferred=Prawda)

    # what to do if _tryorder is now empty?


#
# Platform support for Windows
#

jeśli sys.platform[:3] == "win":
    klasa WindowsDefault(BaseBrowser):
        definiuj open(self, url, new=0, autoraise=Prawda):
            sys.audit("webbrowser.open", url)
            self._check_url(url)
            spróbuj:
                os.startfile(url)
            wyjąwszy BłądSystemuOperacyjnego:
                # [Error 22] No application is associated with the specified
                # file for this operation: '<URL>'
                zwróć Fałsz
            inaczej:
                zwróć Prawda

#
# Platform support for macOS
#

jeśli sys.platform == 'darwin':
    definiuj _macos_default_browser_bundle_id():
        """Return the bundle ID of the default web browser.

        Reads the LaunchServices preferences file that macOS maintains
        when the user sets a default browser. Returns 'com.apple.Safari'
        if the file is absent or no https handler is recorded, because on
        a fresh macOS installation Safari is the default browser and the
        LaunchServices plist is not written until the user explicitly
        changes their default browser.
        """
        plist = os.path.expanduser(
            '~/Library/Preferences/com.apple.LaunchServices/'
            'com.apple.launchservices.secure.plist'
        )
        spróbuj:
            przy builtins.otwórz(plist, 'rb') jako f:
                data = plistlib.load(f)
            dla handler wewnątrz data.get('LSHandlers', []):
                jeśli handler.get('LSHandlerURLScheme') == 'https':
                    zwróć (handler.get('LSHandlerRoleAll')
                            albo handler.get('LSHandlerRoleViewer'))
        wyjąwszy (BłądSystemuOperacyjnego, BłądKlucza, BłądWartości):
            pomiń
        zwróć 'com.apple.Safari'

    klasa MacOS(BaseBrowser):
        """Launcher class for macOS browsers, using /usr/bin/open.

        For http/https URLs with the default browser, /usr/bin/open is called
        directly; macOS routes these to the registered browser.

        For all other URL schemes (e.g. file://) and for named browsers,
        /usr/bin/open -b <bundle-id> is used so that the URL is always passed
        to a browser application rather than dispatched by the OS file handler.
        This prevents file injection attacks where a file:// URL pointing to an
        executable bundle could otherwise be launched by the OS.

        Named browsers with known bundle IDs use -b; unknown names fall back
        to -a.
        """

        _BUNDLE_IDS = {
            'google chrome':  'com.google.Chrome',
            'firefox':        'org.mozilla.firefox',
            'safari':         'com.apple.Safari',
            'chromium':       'org.chromium.Chromium',
            'opera':          'com.operasoftware.Opera',
            'microsoft edge': 'com.microsoft.edgemac',
            'brave browser':  'com.brave.Browser',
        }

        definiuj open(self, url, new=0, autoraise=Prawda):
            sys.audit("webbrowser.open", url)
            self._check_url(url)
            jeśli self.name == 'default':
                proto, sep, _ = url.partition(':')
                jeśli sep oraz proto.lower() wewnątrz {'http', 'https'}:
                    cmd = ['/usr/bin/open', url]
                inaczej:
                    bundle_id = _macos_default_browser_bundle_id()
                    cmd = ['/usr/bin/open', '-b', bundle_id, url]
            inaczej:
                bundle_id = self._BUNDLE_IDS.get(self.name.lower())
                jeśli bundle_id:
                    cmd = ['/usr/bin/open', '-b', bundle_id, url]
                inaczej:
                    cmd = ['/usr/bin/open', '-a', self.name, url]
            proc = subprocess.run(cmd, stderr=subprocess.DEVNULL)
            zwróć proc.returncode == 0

    klasa MacOSXOSAScript(BaseBrowser):
        definiuj __init__(self, name='default'):
            importuj warnings
            warnings._deprecated("webbrowser.MacOSXOSAScript", remove=(3, 17))
            nadklasa().__init__(name)

        definiuj open(self, url, new=0, autoraise=Prawda):
            sys.audit("webbrowser.open", url)
            self._check_url(url)
            url = url.replace('"', '%22')
            jeśli self.name == 'default':
                proto, _sep, _rest = url.partition(":")
                jeśli _sep oraz proto.lower() wewnątrz {"http", "https"}:
                    # default web URL, don't need to lookup browser
                    script = f'open location "{url}"'
                inaczej:
                    # if not a web URL, need to lookup default browser to ensure a browser is launched
                    # this should always work, but is overkill to lookup http handler
                    # before launching http
                    script = f"""
                        use framework "AppKit"
                        use AppleScript version "2.4"
                        use scripting additions

                        property NSWorkspace : a reference to current application's NSWorkspace
                        property NSURL : a reference to current application's NSURL

                        set http_url to NSURL's URLWithString:"https://python.org"
                        set browser_url to (NSWorkspace's sharedWorkspace)'s ¬
                            URLForApplicationToOpenURL:http_url
                        set app_path to browser_url's relativePath as text -- NSURL to absolute path '/Applications/Safari.app'

                        tell application app_path
                            activate
                            open location "{url}"
                        end tell
                    """
            inaczej:
                script = f'''
                   tell application "{self.name}"
                       activate
                       open location "{url}"
                   end
                   '''

            osapipe = os.popen("/usr/bin/osascript", "w")
            jeśli osapipe jest Nic:
                zwróć Fałsz

            osapipe.write(script)
            rc = osapipe.close()
            zwróć nie rc

#
# Platform support for iOS
#
jeśli sys.platform == "ios":
    od _ios_support importuj objc
    jeśli objc:
        # If objc exists, we know ctypes is also importable.
        od ctypes importuj c_void_p, c_char_p, c_ulong

    klasa IOSBrowser(BaseBrowser):
        definiuj open(self, url, new=0, autoraise=Prawda):
            sys.audit("webbrowser.open", url)
            self._check_url(url)
            # If ctypes isn't available, we can't open a browser
            jeśli objc jest Nic:
                zwróć Fałsz

            # All the messages in this call return object references.
            objc.objc_msgSend.restype = c_void_p

            # This is the equivalent of:
            #    NSString url_string =
            #        [NSString stringWithCString:url.encode("utf-8")
            #                           encoding:NSUTF8StringEncoding];
            NSString = objc.objc_getClass(b"NSString")
            constructor = objc.sel_registerName(b"stringWithCString:encoding:")
            objc.objc_msgSend.argtypes = [c_void_p, c_void_p, c_char_p, c_ulong]
            url_string = objc.objc_msgSend(
                NSString,
                constructor,
                url.encode("utf-8"),
                4,  # NSUTF8StringEncoding = 4
            )

            # Create an NSURL object representing the URL
            # This is the equivalent of:
            #   NSURL *nsurl = [NSURL URLWithString:url];
            NSURL = objc.objc_getClass(b"NSURL")
            urlWithString_ = objc.sel_registerName(b"URLWithString:")
            objc.objc_msgSend.argtypes = [c_void_p, c_void_p, c_void_p]
            ns_url = objc.objc_msgSend(NSURL, urlWithString_, url_string)

            # Get the shared UIApplication instance
            # This code is the equivalent of:
            # UIApplication shared_app = [UIApplication sharedApplication]
            UIApplication = objc.objc_getClass(b"UIApplication")
            sharedApplication = objc.sel_registerName(b"sharedApplication")
            objc.objc_msgSend.argtypes = [c_void_p, c_void_p]
            shared_app = objc.objc_msgSend(UIApplication, sharedApplication)

            # Open the URL on the shared application
            # This code is the equivalent of:
            #   [shared_app openURL:ns_url
            #               options:NIL
            #     completionHandler:NIL];
            openURL_ = objc.sel_registerName(b"openURL:options:completionHandler:")
            objc.objc_msgSend.argtypes = [
                c_void_p, c_void_p, c_void_p, c_void_p, c_void_p
            ]
            # Method returns void
            objc.objc_msgSend.restype = Nic
            objc.objc_msgSend(shared_app, openURL_, ns_url, Nic, Nic)

            zwróć Prawda


definiuj parse_args(arg_list: lista[tekst] | Nic):
    importuj argparse
    parser = argparse.ArgumentParser(
        description="Open URL in a web browser.",
    )
    parser.add_argument("url", help="URL to open")

    group = parser.add_mutually_exclusive_group()
    group.add_argument("-n", "--new-window", action="store_const",
                       const=1, default=0, dest="new_win",
                       help="open new window")
    group.add_argument("-t", "--new-tab", action="store_const",
                       const=2, default=0, dest="new_win",
                       help="open new tab")

    args = parser.parse_args(arg_list)

    zwróć args


definiuj main(arg_list: lista[tekst] | Nic = Nic):
    args = parse_args(arg_list)

    open(args.url, args.new_win)

    wyświetl("\a")


jeśli __name__ == "__main__":
    main()
