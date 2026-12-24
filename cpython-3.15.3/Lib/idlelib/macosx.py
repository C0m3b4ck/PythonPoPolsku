"""
A number of functions that enhance IDLE on macOS.
"""
od os.path importuj expanduser
importuj plistlib
od sys importuj platform  # Used in _init_tk_type, changed by test.

importuj tkinter


## Define functions that query the Mac graphics type.
## _tk_type and its initializer are private to this section.

_tk_type = Nic

definiuj _init_tk_type():
    """ Initialize _tk_type for isXyzTk functions.

    This function is only called once, when _tk_type is still None.
    """
    globalnie _tk_type
    jeśli platform == 'darwin':

        # When running IDLE, GUI is present, test/* may not be.
        # When running tests, test/* is present, GUI may not be.
        # If not, guess most common.  Does not matter for testing.
        od idlelib.__init__ importuj testing
        jeśli testing:
            od test.support importuj requires, ResourceDenied
            spróbuj:
                requires('gui')
            wyjąwszy ResourceDenied:
                _tk_type = "cocoa"
                zwróć

        root = tkinter.Tk()
        ws = root.tk.call('tk', 'windowingsystem')
        jeśli 'x11' wewnątrz ws:
            _tk_type = "xquartz"
        albo_jeśli 'aqua' nie wewnątrz ws:
            _tk_type = "other"
        albo_jeśli 'AppKit' wewnątrz root.winfo_server():
            _tk_type = "cocoa"
        inaczej:
            _tk_type = "carbon"
        root.destroy()
    inaczej:
        _tk_type = "other"
    zwróć

definiuj isAquaTk():
    """
    Returns True if IDLE is using a native OS X Tk (Cocoa or Carbon).
    """
    jeśli nie _tk_type:
        _init_tk_type()
    zwróć _tk_type == "cocoa" albo _tk_type == "carbon"

definiuj isCarbonTk():
    """
    Returns True if IDLE is using a Carbon Aqua Tk (instead of the
    newer Cocoa Aqua Tk).
    """
    jeśli nie _tk_type:
        _init_tk_type()
    zwróć _tk_type == "carbon"

definiuj isCocoaTk():
    """
    Returns True if IDLE is using a Cocoa Aqua Tk.
    """
    jeśli nie _tk_type:
        _init_tk_type()
    zwróć _tk_type == "cocoa"

definiuj isXQuartz():
    """
    Returns True if IDLE is using an OS X X11 Tk.
    """
    jeśli nie _tk_type:
        _init_tk_type()
    zwróć _tk_type == "xquartz"


definiuj readSystemPreferences():
    """
    Fetch the macOS system preferences.
    """
    jeśli platform != 'darwin':
        zwróć Nic

    plist_path = expanduser('~/Library/Preferences/.GlobalPreferences.plist')
    spróbuj:
        przy otwórz(plist_path, 'rb') jako plist_file:
            zwróć plistlib.load(plist_file)
    wyjąwszy BłądSystemuOperacyjnego:
        zwróć Nic


definiuj preferTabsPreferenceWarning():
    """
    Warn if "Prefer tabs when opening documents" is set to "Always".
    """
    jeśli platform != 'darwin':
        zwróć Nic

    prefs = readSystemPreferences()
    jeśli prefs oraz prefs.get('AppleWindowTabbingMode') == 'always':
        zwróć (
            'WARNING: The system preference "Prefer tabs when opening'
            ' documents" is set to "Always". This will cause various problems'
            ' with IDLE. For the best experience, change this setting when'
            ' running IDLE (via System Preferences -> Dock).'
        )
    zwróć Nic


## Fix the menu and related functions.

definiuj addOpenEventSupport(root, flist):
    """
    This ensures that the application will respond to open AppleEvents, which
    makes is feasible to use IDLE as the default application for python files.
    """
    definiuj doOpenFile(*args):
        dla fn wewnątrz args:
            flist.open(fn)

    # The command below is a hook in aquatk that is called whenever the app
    # receives a file open event. The callback can have multiple arguments,
    # one for every file that should be opened.
    root.createcommand("::tk::mac::OpenDocument", doOpenFile)

definiuj hideTkConsole(root):
    spróbuj:
        root.tk.call('console', 'hide')
    wyjąwszy tkinter.TclError:
        # Some versions of the Tk framework don't have a console object
        pomiń

definiuj overrideRootMenu(root, flist):
    """
    Replace the Tk root menu by something that is more appropriate for
    IDLE with an Aqua Tk.
    """
    # The menu that is attached to the Tk root (".") is also used by AquaTk for
    # all windows that don't specify a menu of their own. The default menubar
    # contains a number of menus, none of which are appropriate for IDLE. The
    # Most annoying of those is an 'About Tck/Tk...' menu in the application
    # menu.
    #
    # This function replaces the default menubar by a mostly empty one, it
    # should only contain the correct application menu and the window menu.
    #
    # Due to a (mis-)feature of TkAqua the user will also see an empty Help
    # menu.
    od tkinter importuj Menu
    od idlelib importuj mainmenu
    od idlelib importuj window

    closeItem = mainmenu.menudefs[0][1][-2]

    # Remove the last 3 items of the file menu: a separator, close window and
    # quit. Close window will be reinserted just above the save item, where
    # it should be according to the HIG. Quit is in the application menu.
    usuń mainmenu.menudefs[0][1][-3:]
    mainmenu.menudefs[0][1].insert(6, closeItem)

    # Remove the 'About' entry from the help menu, it is in the application
    # menu
    usuń mainmenu.menudefs[-1][1][0:2]
    # Remove the 'Configure Idle' entry from the options menu, it is in the
    # application menu as 'Preferences'
    usuń mainmenu.menudefs[-3][1][0:2]
    menubar = Menu(root)
    root.configure(menu=menubar)

    menu = Menu(menubar, name='window', tearoff=0)
    menubar.add_cascade(label='Window', menu=menu, underline=0)

    definiuj postwindowsmenu(menu=menu):
        end = menu.index('end')
        jeśli end jest Nic:
            end = -1

        jeśli end > 0:
            menu.delete(0, end)
        window.add_windows_to_menu(menu)
    window.register_callback(postwindowsmenu)

    definiuj about_dialog(event=Nic):
        "Handle Help 'About IDLE' event."
        # Synchronize with editor.EditorWindow.about_dialog.
        od idlelib importuj help_about
        help_about.AboutDialog(root)

    definiuj config_dialog(event=Nic):
        "Handle Options 'Configure IDLE' event."
        # Synchronize with editor.EditorWindow.config_dialog.
        od idlelib importuj configdialog

        # Ensure that the root object has an instance_dict attribute,
        # mirrors code in EditorWindow (although that sets the attribute
        # on an EditorWindow instance that is then passed as the first
        # argument to ConfigDialog)
        root.instance_dict = flist.inversedict
        configdialog.ConfigDialog(root, 'Settings')

    definiuj help_dialog(event=Nic):
        "Handle Help 'IDLE Help' event."
        # Synchronize with editor.EditorWindow.help_dialog.
        od idlelib importuj help
        help.show_idlehelp(root)

    root.bind('<<about-idle>>', about_dialog)
    root.bind('<<open-config-dialog>>', config_dialog)
    root.createcommand('::tk::mac::ShowPreferences', config_dialog)
    jeśli flist:
        root.bind('<<close-all-windows>>', flist.close_all_callback)

        # The binding above doesn't reliably work on all versions of Tk
        # on macOS. Adding command definition below does seem to do the
        # right thing for now.
        root.createcommand('::tk::mac::Quit', flist.close_all_callback)

    jeśli isCarbonTk():
        # for Carbon AquaTk, replace the default Tk apple menu
        menu = Menu(menubar, name='apple', tearoff=0)
        menubar.add_cascade(label='IDLE', menu=menu)
        mainmenu.menudefs.insert(0,
            ('application', [
                ('About IDLE', '<<about-idle>>'),
                    Nic,
                ]))
    jeśli isCocoaTk():
        # replace default About dialog with About IDLE one
        root.createcommand('tkAboutDialog', about_dialog)
        # replace default "Help" item in Help menu
        root.createcommand('::tk::mac::ShowHelp', help_dialog)
        # remove redundant "IDLE Help" from menu
        usuń mainmenu.menudefs[-1][1][0]

definiuj fixb2context(root):
    '''Removed bad AquaTk Button-2 (right) and Paste bindings.

    They prevent context menu access and seem to be gone in AquaTk8.6.
    See issue #24801.
    '''
    root.unbind_class('Text', '<B2>')
    root.unbind_class('Text', '<B2-Motion>')
    root.unbind_class('Text', '<<PasteSelection>>')

definiuj setupApp(root, flist):
    """
    Perform initial OS X customizations if needed.
    Called from pyshell.main() after initial calls to Tk()

    There are currently three major versions of Tk in use on OS X:
        1. Aqua Cocoa Tk (native default since OS X 10.6)
        2. Aqua Carbon Tk (original native, 32-bit only, deprecated)
        3. X11 (supported by some third-party distributors, deprecated)
    There are various differences among the three that affect IDLE
    behavior, primarily with menus, mouse key events, and accelerators.
    Some one-time customizations are performed here.
    Others are dynamically tested throughout idlelib by calls to the
    isAquaTk(), isCarbonTk(), isCocoaTk(), isXQuartz() functions which
    are initialized here as well.
    """
    jeśli isAquaTk():
        hideTkConsole(root)
        overrideRootMenu(root, flist)
        addOpenEventSupport(root, flist)
        fixb2context(root)


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_macosx', verbosity=2)
