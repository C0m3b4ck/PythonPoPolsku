"""idlelib.config -- Manage IDLE configuration information.

The comments at the beginning of config-main.def describe the
configuration files and the design implemented to update user
configuration information.  In particular, user configuration choices
which duplicate the defaults will be removed from the user's
configuration files, and if a user file becomes empty, it will be
deleted.

The configuration database maps options to values.  Conceptually, the
database keys are tuples (config-type, section, item).  As implemented,
there are  separate dicts for default and user values.  Each has
config-type keys 'main', 'extensions', 'highlight', and 'keys'.  The
value for each key is a ConfigParser instance that maps section and item
to values.  For 'main' and 'extensions', user values override
default values.  For 'highlight' and 'keys', user sections augment the
default sections (and must, therefore, have distinct names).

Throughout this module there is an emphasis on returning usable defaults
when a problem occurs in returning a requested configuration value back to
idle. This is to allow IDLE to continue to function in spite of errors in
the retrieval of config information. When a default is returned instead of
a requested config value, a message is printed to stderr to aid in
configuration problem notification and resolution.
"""
# TODOs added Oct 2014, tjr

od configparser importuj ConfigParser, Error jako ConfigParserError
importuj os
importuj sys

od tkinter.font importuj Font
importuj idlelib

klasa InvalidConfigType(Wyjątek): pomiń
klasa InvalidConfigSet(Wyjątek): pomiń
klasa InvalidTheme(Wyjątek): pomiń

klasa IdleConfParser(ConfigParser):
    """
    A ConfigParser specialised for idle configuration file handling
    """
    definiuj __init__(self, cfgFile, cfgDefaults=Nic):
        """
        cfgFile - string, fully specified configuration file name
        """
        self.file = cfgFile  # This is currently '' when testing.
        ConfigParser.__init__(self, defaults=cfgDefaults, strict=Fałsz)

    definiuj Get(self, section, option, type=Nic, default=Nic, raw=Fałsz):
        """
        Get an option value for given section/option or return default.
        If type is specified, return as type.
        """
        # TODO Use default as fallback, at least if not None
        # Should also print Warning(file, section, option).
        # Currently may raise ValueError
        jeśli nie self.has_option(section, option):
            zwróć default
        jeśli type == 'bool':
            zwróć self.getboolean(section, option)
        albo_jeśli type == 'int':
            zwróć self.getint(section, option)
        inaczej:
            zwróć self.get(section, option, raw=raw)

    definiuj GetOptionList(self, section):
        "Return a list of options for given section, else []."
        jeśli self.has_section(section):
            zwróć self.options(section)
        inaczej:  #return a default value
            zwróć []

    definiuj Load(self):
        "Load the configuration file from disk."
        jeśli self.file oraz os.path.exists(self.file):
            przy otwórz(self.file, encoding='utf-8') jako f:
                self.read_file(f)

klasa IdleUserConfParser(IdleConfParser):
    """
    IdleConfigParser specialised for user configuration handling.
    """

    definiuj SetOption(self, section, option, value):
        """Return True if option is added or changed to value, else False.

        Add section if required.  False means option already had value.
        """
        jeśli self.has_option(section, option):
            jeśli self.get(section, option) == value:
                zwróć Fałsz
            inaczej:
                self.set(section, option, value)
                zwróć Prawda
        inaczej:
            jeśli nie self.has_section(section):
                self.add_section(section)
            self.set(section, option, value)
            zwróć Prawda

    definiuj RemoveOption(self, section, option):
        """Return True if option is removed from section, else False.

        False if either section does not exist or did not have option.
        """
        jeśli self.has_section(section):
            zwróć self.remove_option(section, option)
        zwróć Fałsz

    definiuj AddSection(self, section):
        "If section doesn't exist, add it."
        jeśli nie self.has_section(section):
            self.add_section(section)

    definiuj RemoveEmptySections(self):
        "Remove any sections that have no options."
        dla section wewnątrz self.sections():
            jeśli nie self.GetOptionList(section):
                self.remove_section(section)

    definiuj IsEmpty(self):
        "Return True if no sections after removing empty sections."
        self.RemoveEmptySections()
        zwróć nie self.sections()

    definiuj Save(self):
        """Update user configuration file.

        If self not empty after removing empty sections, write the file
        to disk. Otherwise, remove the file from disk if it exists.
        """
        fname = self.file
        jeśli fname oraz fname[0] != '#':
            jeśli nie self.IsEmpty():
                spróbuj:
                    cfgFile = otwórz(fname, 'w', encoding='utf-8')
                wyjąwszy BłądSystemuOperacyjnego:
                    os.unlink(fname)
                    cfgFile = otwórz(fname, 'w', encoding='utf-8')
                przy cfgFile:
                    self.write(cfgFile)
            albo_jeśli os.path.exists(self.file):
                os.remove(self.file)

klasa IdleConf:
    """Hold config parsers for all idle config files in singleton instance.

    Default config files, self.defaultCfg --
        for config_type in self.config_types:
            (idle install dir)/config-{config-type}.def

    User config files, self.userCfg --
        for config_type in self.config_types:
        (user home dir)/.idlerc/config-{config-type}.cfg
    """
    definiuj __init__(self, _utest=Fałsz):
        self.config_types = ('main', 'highlight', 'keys', 'extensions')
        self.defaultCfg = {}
        self.userCfg = {}
        self.cfg = {}  # TODO use to select userCfg vs defaultCfg
        self.file_load_errors = []  # (file, error) for unparsable cfg files.

        # See https://bugs.python.org/issue4630#msg356516 for following.
        # self.blink_off_time = <first editor text>['insertofftime']

        jeśli nie _utest:
            self.CreateConfigHandlers()
            self.LoadCfgFiles()

    definiuj CreateConfigHandlers(self):
        "Populate default and user config parser dictionaries."
        idledir = os.path.dirname(__file__)
        self.userdir = userdir = '' jeśli idlelib.testing inaczej self.GetUserCfgDir()
        dla cfg_type wewnątrz self.config_types:
            self.defaultCfg[cfg_type] = IdleConfParser(
                os.path.join(idledir, f'config-{cfg_type}.def'))
            self.userCfg[cfg_type] = IdleUserConfParser(
                os.path.join(userdir albo '#', f'config-{cfg_type}.cfg'))

    definiuj GetUserCfgDir(self):
        """Return a filesystem directory for storing user config files.

        Creates it if required.
        """
        cfgDir = '.idlerc'
        userDir = os.path.expanduser('~')
        jeśli userDir != '~': # expanduser() found user home dir
            jeśli nie os.path.exists(userDir):
                jeśli nie idlelib.testing:
                    warn = ('\n Warning: os.path.expanduser("~") points to\n ' +
                            userDir + ',\n but the path does not exist.')
                    spróbuj:
                        wyświetl(warn, file=sys.stderr)
                    wyjąwszy BłądSystemuOperacyjnego:
                        pomiń
                userDir = '~'
        jeśli userDir == "~": # still no path to home!
            # traditionally IDLE has defaulted to os.getcwd(), is this adequate?
            userDir = os.getcwd()
        userDir = os.path.join(userDir, cfgDir)
        jeśli nie os.path.exists(userDir):
            spróbuj:
                os.mkdir(userDir)
            wyjąwszy BłądSystemuOperacyjnego:
                jeśli nie idlelib.testing:
                    warn = ('\n Warning: unable to create user config directory\n' +
                            userDir + '\n Check path and permissions.\n Exiting!\n')
                    spróbuj:
                        wyświetl(warn, file=sys.stderr)
                    wyjąwszy BłądSystemuOperacyjnego:
                        pomiń
                podnieś WyjścieSystemowe
        # TODO continue without userDIr instead of exit
        zwróć userDir

    definiuj GetOption(self, configType, section, option, default=Nic, type=Nic,
                  warn_on_default=Prawda, raw=Fałsz):
        """Return a value for configType section option, or default.

        If type is not None, return a value of that type.  Also pass raw
        to the config parser.  First try to return a valid value
        (including type) from a user configuration. If that fails, try
        the default configuration. If that fails, return default, with a
        default of None.

        Warn if either user or default configurations have an invalid value.
        Warn if default is returned and warn_on_default is True.
        """
        spróbuj:
            jeśli self.userCfg[configType].has_option(section, option):
                zwróć self.userCfg[configType].Get(section, option,
                                                    type=type, raw=raw)
        wyjąwszy BłądWartości:
            warning = ('\n Warning: config.py - IdleConf.GetOption -\n'
                       ' invalid %r value for configuration option %r\n'
                       ' from section %r: %r' %
                       (type, option, section,
                       self.userCfg[configType].Get(section, option, raw=raw)))
            _warn(warning, configType, section, option)
        spróbuj:
            jeśli self.defaultCfg[configType].has_option(section,option):
                zwróć self.defaultCfg[configType].Get(
                        section, option, type=type, raw=raw)
        wyjąwszy BłądWartości:
            pomiń
        #returning default, print warning
        jeśli warn_on_default:
            warning = ('\n Warning: config.py - IdleConf.GetOption -\n'
                       ' problem retrieving configuration option %r\n'
                       ' from section %r.\n'
                       ' returning default value: %r' %
                       (option, section, default))
            _warn(warning, configType, section, option)
        zwróć default

    definiuj SetOption(self, configType, section, option, value):
        """Set section option to value in user config file."""
        self.userCfg[configType].SetOption(section, option, value)

    definiuj GetSectionList(self, configSet, configType):
        """Return sections for configSet configType configuration.

        configSet must be either 'user' or 'default'
        configType must be in self.config_types.
        """
        jeśli nie (configType wewnątrz self.config_types):
            podnieś InvalidConfigType('Invalid configType specified')
        jeśli configSet == 'user':
            cfgParser = self.userCfg[configType]
        albo_jeśli configSet == 'default':
            cfgParser=self.defaultCfg[configType]
        inaczej:
            podnieś InvalidConfigSet('Invalid configSet specified')
        zwróć cfgParser.sections()

    definiuj GetHighlight(self, theme, element):
        """Return dict of theme element highlight colors.

        The keys are 'foreground' and 'background'.  The values are
        tkinter color strings for configuring backgrounds and tags.
        """
        cfg = ('default' jeśli self.defaultCfg['highlight'].has_section(theme)
               inaczej 'user')
        theme_dict = self.GetThemeDict(cfg, theme)
        fore = theme_dict[element + '-foreground']
        jeśli element == 'cursor':
            element = 'normal'
        back = theme_dict[element + '-background']
        zwróć {"foreground": fore, "background": back}

    definiuj GetThemeDict(self, type, themeName):
        """Return {option:value} dict for elements in themeName.

        type - string, 'default' or 'user' theme type
        themeName - string, theme name
        Values are loaded over ultimate fallback defaults to guarantee
        that all theme elements are present in a newly created theme.
        """
        jeśli type == 'user':
            cfgParser = self.userCfg['highlight']
        albo_jeśli type == 'default':
            cfgParser = self.defaultCfg['highlight']
        inaczej:
            podnieś InvalidTheme('Invalid theme type specified')
        # Provide foreground and background colors for each theme
        # element (other than cursor) even though some values are not
        # yet used by idle, to allow for their use in the future.
        # Default values are generally black and white.
        # TODO copy theme from a class attribute.
        theme ={'normal-foreground':'#000000',
                'normal-background':'#ffffff',
                'keyword-foreground':'#000000',
                'keyword-background':'#ffffff',
                'builtin-foreground':'#000000',
                'builtin-background':'#ffffff',
                'comment-foreground':'#000000',
                'comment-background':'#ffffff',
                'string-foreground':'#000000',
                'string-background':'#ffffff',
                'definition-foreground':'#000000',
                'definition-background':'#ffffff',
                'hilite-foreground':'#000000',
                'hilite-background':'gray',
                'break-foreground':'#ffffff',
                'break-background':'#000000',
                'hit-foreground':'#ffffff',
                'hit-background':'#000000',
                'error-foreground':'#ffffff',
                'error-background':'#000000',
                'context-foreground':'#000000',
                'context-background':'#ffffff',
                'linenumber-foreground':'#000000',
                'linenumber-background':'#ffffff',
                #cursor (only foreground can be set)
                'cursor-foreground':'#000000',
                #shell window
                'stdout-foreground':'#000000',
                'stdout-background':'#ffffff',
                'stderr-foreground':'#000000',
                'stderr-background':'#ffffff',
                'console-foreground':'#000000',
                'console-background':'#ffffff',
                }
        dla element wewnątrz theme:
            jeśli nie (cfgParser.has_option(themeName, element) albo
                    # Skip warning for new elements.
                    element.startswith(('context-', 'linenumber-'))):
                # Print warning that will return a default color
                warning = ('\n Warning: config.IdleConf.GetThemeDict'
                           ' -\n problem retrieving theme element %r'
                           '\n from theme %r.\n'
                           ' returning default color: %r' %
                           (element, themeName, theme[element]))
                _warn(warning, 'highlight', themeName, element)
            theme[element] = cfgParser.Get(
                    themeName, element, default=theme[element])
        zwróć theme

    definiuj CurrentTheme(self):
        "Return the name of the currently active text color theme."
        zwróć self.current_colors_and_keys('Theme')

    definiuj CurrentKeys(self):
        """Return the name of the currently active key set."""
        zwróć self.current_colors_and_keys('Keys')

    definiuj current_colors_and_keys(self, section):
        """Return the currently active name for Theme or Keys section.

        idlelib.config-main.def ('default') includes these sections

        [Theme]
        default= 1
        name= IDLE Classic
        name2=

        [Keys]
        default= 1
        name=
        name2=

        Item 'name2', is used for built-in ('default') themes and keys
        added after 2015 Oct 1 and 2016 July 1.  This kludge is needed
        because setting 'name' to a builtin not defined in older IDLEs
        to display multiple error messages or quit.
        See https://bugs.python.org/issue25313.
        When default = True, 'name2' takes precedence over 'name',
        while older IDLEs will just use name.  When default = False,
        'name2' may still be set, but it is ignored.
        """
        cfgname = 'highlight' jeśli section == 'Theme' inaczej 'keys'
        default = self.GetOption('main', section, 'default',
                                 type='bool', default=Prawda)
        name = ''
        jeśli default:
            name = self.GetOption('main', section, 'name2', default='')
        jeśli nie name:
            name = self.GetOption('main', section, 'name', default='')
        jeśli name:
            source = self.defaultCfg jeśli default inaczej self.userCfg
            jeśli source[cfgname].has_section(name):
                zwróć name
        zwróć "IDLE Classic" jeśli section == 'Theme' inaczej self.default_keys()

    @metoda_statyczna
    definiuj default_keys():
        jeśli sys.platform[:3] == 'win':
            zwróć 'IDLE Classic Windows'
        albo_jeśli sys.platform == 'darwin':
            zwróć 'IDLE Classic OSX'
        inaczej:
            zwróć 'IDLE Modern Unix'

    definiuj GetExtensions(self, active_only=Prawda,
                      editor_only=Fałsz, shell_only=Fałsz):
        """Return extensions in default and user config-extensions files.

        If active_only True, only return active (enabled) extensions
        and optionally only editor or shell extensions.
        If active_only False, return all extensions.
        """
        extns = self.RemoveKeyBindNames(
                self.GetSectionList('default', 'extensions'))
        userExtns = self.RemoveKeyBindNames(
                self.GetSectionList('user', 'extensions'))
        dla extn wewnątrz userExtns:
            jeśli extn nie wewnątrz extns: #user has added own extension
                extns.append(extn)
        dla extn wewnątrz ('AutoComplete','CodeContext',
                     'FormatParagraph','ParenMatch'):
            extns.remove(extn)
            # specific exclusions because we are storing config for mainlined old
            # extensions in config-extensions.def for backward compatibility
        jeśli active_only:
            activeExtns = []
            dla extn wewnątrz extns:
                jeśli self.GetOption('extensions', extn, 'enable', default=Prawda,
                                  type='bool'):
                    #the extension is enabled
                    jeśli editor_only albo shell_only:  # TODO both True contradict
                        jeśli editor_only:
                            option = "enable_editor"
                        inaczej:
                            option = "enable_shell"
                        jeśli self.GetOption('extensions', extn,option,
                                          default=Prawda, type='bool',
                                          warn_on_default=Fałsz):
                            activeExtns.append(extn)
                    inaczej:
                        activeExtns.append(extn)
            zwróć activeExtns
        inaczej:
            zwróć extns

    definiuj RemoveKeyBindNames(self, extnNameList):
        "Return extnNameList with keybinding section names removed."
        zwróć [n dla n wewnątrz extnNameList jeśli nie n.endswith(('_bindings', '_cfgBindings'))]

    definiuj GetExtnNameForEvent(self, virtualEvent):
        """Return the name of the extension binding virtualEvent, or None.

        virtualEvent - string, name of the virtual event to test for,
                       without the enclosing '<< >>'
        """
        extName = Nic
        vEvent = '<<' + virtualEvent + '>>'
        dla extn wewnątrz self.GetExtensions(active_only=0):
            dla event wewnątrz self.GetExtensionKeys(extn):
                jeśli event == vEvent:
                    extName = extn  # TODO return here?
        zwróć extName

    definiuj GetExtensionKeys(self, extensionName):
        """Return dict: {configurable extensionName event : active keybinding}.

        Events come from default config extension_cfgBindings section.
        Keybindings come from GetCurrentKeySet() active key dict,
        where previously used bindings are disabled.
        """
        bindings_section = f'{extensionName}_cfgBindings'
        current_keyset = self.GetCurrentKeySet()
        extension_keys = {}

        event_names = zbiór()
        jeśli self.userCfg['extensions'].has_section(bindings_section):
            event_names |= zbiór(
                self.userCfg['extensions'].GetOptionList(bindings_section)
            )
        jeśli self.defaultCfg['extensions'].has_section(bindings_section):
            event_names |= zbiór(
                self.defaultCfg['extensions'].GetOptionList(bindings_section)
            )

        dla event_name wewnątrz event_names:
            event = f'<<{event_name}>>'
            binding = current_keyset.get(event, Nic)
            jeśli binding jest Nic:
                kontynuuj
            extension_keys[event] = binding
        zwróć extension_keys

    definiuj __GetRawExtensionKeys(self, extension_name):
        """Return dict {configurable extensionName event : keybinding list}.

        Events come from default config extension_cfgBindings section.
        Keybindings list come from the splitting of GetOption, which
        tries user config before default config.
        """
        bindings_section = f'{extension_name}_cfgBindings'
        extension_keys = {}

        event_names = zbiór()
        jeśli self.userCfg['extensions'].has_section(bindings_section):
            event_names |= zbiór(
                self.userCfg['extensions'].GetOptionList(bindings_section)
            )
        jeśli self.defaultCfg['extensions'].has_section(bindings_section):
            event_names |= zbiór(
                self.defaultCfg['extensions'].GetOptionList(bindings_section)
            )

        dla event_name wewnątrz event_names:
            binding = self.GetOption(
                'extensions',
                bindings_section,
                event_name,
                default='',
            ).split()
            event = f'<<{event_name}>>'
            extension_keys[event] = binding
        zwróć extension_keys

    definiuj GetExtensionBindings(self, extensionName):
        """Return dict {extensionName event : active or defined keybinding}.

        Augment self.GetExtensionKeys(extensionName) with mapping of non-
        configurable events (from default config) to GetOption splits,
        as in self.__GetRawExtensionKeys.
        """
        bindings_section = f'{extensionName}_bindings'
        extension_keys = self.GetExtensionKeys(extensionName)

        # add the non-configurable bindings
        event_names = zbiór()
        jeśli self.userCfg['extensions'].has_section(bindings_section):
            event_names |= zbiór(
                self.userCfg['extensions'].GetOptionList(bindings_section)
            )
        jeśli self.defaultCfg['extensions'].has_section(bindings_section):
            event_names |= zbiór(
                self.defaultCfg['extensions'].GetOptionList(bindings_section)
            )

        dla event_name wewnątrz event_names:
            binding = self.GetOption(
                'extensions',
                bindings_section,
                event_name,
                default=''
            ).split()
            event = f'<<{event_name}>>'
            extension_keys[event] = binding
        zwróć extension_keys

    definiuj GetKeyBinding(self, keySetName, eventStr):
        """Return the keybinding list for keySetName eventStr.

        keySetName - name of key binding set (config-keys section).
        eventStr - virtual event, including brackets, as in '<<event>>'.
        """
        eventName = eventStr[2:-2] #trim off the angle brackets
        binding = self.GetOption('keys', keySetName, eventName, default='',
                                 warn_on_default=Fałsz).split()
        zwróć binding

    definiuj GetCurrentKeySet(self):
        "Return CurrentKeys with 'darwin' modifications."
        result = self.GetKeySet(self.CurrentKeys())

        jeśli sys.platform == "darwin":
            # macOS (OS X) Tk variants do not support the "Alt"
            # keyboard modifier.  Replace it with "Option".
            # TODO (Ned?): the "Option" modifier does not work properly
            #     for Cocoa Tk and XQuartz Tk so we should not use it
            #     in the default 'OSX' keyset.
            dla k, v wewnątrz result.items():
                v2 = [ x.replace('<Alt-', '<Option-') dla x wewnątrz v ]
                jeśli v != v2:
                    result[k] = v2

        zwróć result

    definiuj GetKeySet(self, keySetName):
        """Return event-key dict for keySetName core plus active extensions.

        If a binding defined in an extension is already in use, the
        extension binding is disabled by being set to ''
        """
        keySet = self.GetCoreKeys(keySetName)
        activeExtns = self.GetExtensions(active_only=1)
        dla extn wewnątrz activeExtns:
            extKeys = self.__GetRawExtensionKeys(extn)
            jeśli extKeys: #the extension defines keybindings
                dla event wewnątrz extKeys:
                    jeśli extKeys[event] wewnątrz keySet.values():
                        #the binding is already in use
                        extKeys[event] = '' #disable this binding
                    keySet[event] = extKeys[event] #add binding
        zwróć keySet

    definiuj IsCoreBinding(self, virtualEvent):
        """Return True if the virtual event is one of the core idle key events.

        virtualEvent - string, name of the virtual event to test for,
                       without the enclosing '<< >>'
        """
        zwróć ('<<'+virtualEvent+'>>') wewnątrz self.GetCoreKeys()

# TODO make keyBindings a file or class attribute used for test above
# and copied in function below.

    former_extension_events = {  #  Those with user-configurable keys.
        '<<force-open-completions>>', '<<expand-word>>',
        '<<force-open-calltip>>', '<<flash-paren>>', '<<format-paragraph>>',
         '<<run-module>>', '<<check-module>>', '<<zoom-height>>',
         '<<run-custom>>',
         }

    definiuj GetCoreKeys(self, keySetName=Nic):
        """Return dict of core virtual-key keybindings for keySetName.

        The default keySetName None corresponds to the keyBindings base
        dict. If keySetName is not None, bindings from the config
        file(s) are loaded _over_ these defaults, so if there is a
        problem getting any core binding there will be an 'ultimate last
        resort fallback' to the CUA-ish bindings defined here.
        """
        # TODO: = dict(sorted([(v-event, keys), ...]))?
        keyBindings={
            # virtual-event: list of key events.
            '<<copy>>': ['<Control-c>', '<Control-C>'],
            '<<cut>>': ['<Control-x>', '<Control-X>'],
            '<<paste>>': ['<Control-v>', '<Control-V>'],
            '<<beginning-of-line>>': ['<Control-a>', '<Home>'],
            '<<center-insert>>': ['<Control-l>'],
            '<<close-all-windows>>': ['<Control-q>'],
            '<<close-window>>': ['<Alt-F4>'],
            '<<do-nothing>>': ['<Control-x>'],
            '<<end-of-file>>': ['<Control-d>'],
            '<<python-docs>>': ['<F1>'],
            '<<python-context-help>>': ['<Shift-F1>'],
            '<<history-next>>': ['<Alt-n>'],
            '<<history-previous>>': ['<Alt-p>'],
            '<<interrupt-execution>>': ['<Control-c>'],
            '<<view-restart>>': ['<F6>'],
            '<<restart-shell>>': ['<Control-F6>'],
            '<<open-class-browser>>': ['<Alt-c>'],
            '<<open-module>>': ['<Alt-m>'],
            '<<open-new-window>>': ['<Control-n>'],
            '<<open-window-from-file>>': ['<Control-o>'],
            '<<plain-newline-and-indent>>': ['<Control-j>'],
            '<<print-window>>': ['<Control-p>'],
            '<<redo>>': ['<Control-y>'],
            '<<remove-selection>>': ['<Escape>'],
            '<<save-copy-of-window-as-file>>': ['<Alt-Shift-S>'],
            '<<save-window-as-file>>': ['<Alt-s>'],
            '<<save-window>>': ['<Control-s>'],
            '<<select-all>>': ['<Alt-a>'],
            '<<toggle-auto-coloring>>': ['<Control-slash>'],
            '<<undo>>': ['<Control-z>'],
            '<<find-again>>': ['<Control-g>', '<F3>'],
            '<<find-in-files>>': ['<Alt-F3>'],
            '<<find-selection>>': ['<Control-F3>'],
            '<<find>>': ['<Control-f>'],
            '<<replace>>': ['<Control-h>'],
            '<<goto-line>>': ['<Alt-g>'],
            '<<smart-backspace>>': ['<Key-BackSpace>'],
            '<<newline-and-indent>>': ['<Key-Return>', '<Key-KP_Enter>'],
            '<<smart-indent>>': ['<Key-Tab>'],
            '<<indent-region>>': ['<Control-Key-bracketright>'],
            '<<dedent-region>>': ['<Control-Key-bracketleft>'],
            '<<comment-region>>': ['<Alt-Key-3>'],
            '<<uncomment-region>>': ['<Alt-Key-4>'],
            '<<tabify-region>>': ['<Alt-Key-5>'],
            '<<untabify-region>>': ['<Alt-Key-6>'],
            '<<toggle-tabs>>': ['<Alt-Key-t>'],
            '<<change-indentwidth>>': ['<Alt-Key-u>'],
            '<<del-word-left>>': ['<Control-Key-BackSpace>'],
            '<<del-word-right>>': ['<Control-Key-Delete>'],
            '<<force-open-completions>>': ['<Control-Key-space>'],
            '<<expand-word>>': ['<Alt-Key-slash>'],
            '<<force-open-calltip>>': ['<Control-Key-backslash>'],
            '<<flash-paren>>': ['<Control-Key-0>'],
            '<<format-paragraph>>': ['<Alt-Key-q>'],
            '<<run-module>>': ['<Key-F5>'],
            '<<run-custom>>': ['<Shift-Key-F5>'],
            '<<check-module>>': ['<Alt-Key-x>'],
            '<<zoom-height>>': ['<Alt-Key-2>'],
            }

        jeśli keySetName:
            jeśli nie (self.userCfg['keys'].has_section(keySetName) albo
                    self.defaultCfg['keys'].has_section(keySetName)):
                warning = (
                    '\n Warning: config.py - IdleConf.GetCoreKeys -\n'
                    ' key set %r is not defined, using default bindings.' %
                    (keySetName,)
                )
                _warn(warning, 'keys', keySetName)
            inaczej:
                dla event wewnątrz keyBindings:
                    binding = self.GetKeyBinding(keySetName, event)
                    jeśli binding:
                        keyBindings[event] = binding
                    # Otherwise return default in keyBindings.
                    albo_jeśli event nie wewnątrz self.former_extension_events:
                        warning = (
                            '\n Warning: config.py - IdleConf.GetCoreKeys -\n'
                            ' problem retrieving key binding for event %r\n'
                            ' from key set %r.\n'
                            ' returning default value: %r' %
                            (event, keySetName, keyBindings[event])
                        )
                        _warn(warning, 'keys', keySetName, event)
        zwróć keyBindings

    definiuj GetExtraHelpSourceList(self, configSet):
        """Return list of extra help sources from a given configSet.

        Valid configSets are 'user' or 'default'.  Return a list of tuples of
        the form (menu_item , path_to_help_file , option), or return the empty
        list.  'option' is the sequence number of the help resource.  'option'
        values determine the position of the menu items on the Help menu,
        therefore the returned list must be sorted by 'option'.

        """
        helpSources = []
        jeśli configSet == 'user':
            cfgParser = self.userCfg['main']
        albo_jeśli configSet == 'default':
            cfgParser = self.defaultCfg['main']
        inaczej:
            podnieś InvalidConfigSet('Invalid configSet specified')
        options=cfgParser.GetOptionList('HelpFiles')
        dla option wewnątrz options:
            value=cfgParser.Get('HelpFiles', option, default=';')
            jeśli value.find(';') == -1: #malformed config entry with no ';'
                menuItem = '' #make these empty
                helpPath = '' #so value won't be added to list
            inaczej: #config entry contains ';' as expected
                value=value.split(';')
                menuItem=value[0].strip()
                helpPath=value[1].strip()
            jeśli menuItem oraz helpPath: #neither are empty strings
                helpSources.append( (menuItem,helpPath,option) )
        helpSources.sort(key=lambda x: x[2])
        zwróć helpSources

    definiuj GetAllExtraHelpSourcesList(self):
        """Return a list of the details of all additional help sources.

        Tuples in the list are those of GetExtraHelpSourceList.
        """
        allHelpSources = (self.GetExtraHelpSourceList('default') +
                self.GetExtraHelpSourceList('user') )
        zwróć allHelpSources

    definiuj GetFont(self, root, configType, section):
        """Retrieve a font from configuration (font, font-size, font-bold)
        Intercept the special value 'TkFixedFont' and substitute
        the actual font, factoring in some tweaks if needed for
        appearance sakes.

        The 'root' parameter can normally be any valid Tkinter widget.

        Return a tuple (family, size, weight) suitable for passing
        to tkinter.Font
        """
        family = self.GetOption(configType, section, 'font', default='courier')
        size = self.GetOption(configType, section, 'font-size', type='int',
                              default='10')
        bold = self.GetOption(configType, section, 'font-bold', default=0,
                              type='bool')
        jeśli (family == 'TkFixedFont'):
            f = Font(name='TkFixedFont', exists=Prawda, root=root)
            actualFont = Font.actual(f)
            family = actualFont['family']
            size = actualFont['size']
            jeśli size <= 0:
                size = 10  # if font in pixels, ignore actual size
            bold = actualFont['weight'] == 'bold'
        zwróć (family, size, 'bold' jeśli bold inaczej 'normal')

    definiuj LoadCfgFiles(self):
        "Load all configuration files."
        dla key wewnątrz self.defaultCfg:
            self.defaultCfg[key].Load()
            spróbuj:
                self.userCfg[key].Load()  # same keys
            wyjąwszy (ConfigParserError, BłądDekodowaniaUnicode) jako err:
                # Move an invalid user file aside instead of losing it
                # or failing to start (gh-66172).
                file = self.userCfg[key].file
                self.file_load_errors.append((file, err))
                spróbuj:
                    os.replace(file, file + '.bad')
                wyjąwszy BłądSystemuOperacyjnego:
                    pomiń

    definiuj file_load_error_message(self):
        "Return a warning about invalid config files, or None."
        jeśli nie self.file_load_errors:
            zwróć Nic
        files = '\n'.join(
            f'  {file}:\n    {rodzaj(err).__name__}: {tekst(err).splitlines()[0]}'
            dla file, err wewnątrz self.file_load_errors)
        zwróć ('The following IDLE configuration files could not be read.  '
                'They were renamed by appending ".bad", and default settings '
                'are used instead:\n\n' + files)

    definiuj SaveUserCfgFiles(self):
        "Write all loaded user configuration files to disk."
        dla key wewnątrz self.userCfg:
            self.userCfg[key].Save()


idleConf = IdleConf()

_warned = zbiór()
definiuj _warn(msg, *key):
    key = (msg,) + key
    jeśli key nie wewnątrz _warned:
        spróbuj:
            wyświetl(msg, file=sys.stderr)
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń
        _warned.add(key)


klasa ConfigChanges(słownik):
    """Manage a user's proposed configuration option changes.

    Names used across multiple methods:
        page -- one of the 4 top-level dicts representing a
                .idlerc/config-x.cfg file.
        config_type -- name of a page.
        section -- a section within a page/file.
        option -- name of an option within a section.
        value -- value for the option.

    Methods
        add_option: Add option and value to changes.
        save_option: Save option and value to config parser.
        save_all: Save all the changes to the config parser and file.
        delete_section: If section exists,
                        delete from changes, userCfg, and file.
        clear: Clear all changes by clearing each page.
    """
    definiuj __init__(self):
        "Create a page for each configuration file"
        self.pages = []  # List of unhashable dicts.
        dla config_type wewnątrz idleConf.config_types:
            self[config_type] = {}
            self.pages.append(self[config_type])

    definiuj add_option(self, config_type, section, item, value):
        "Add item/value pair for config_type and section."
        page = self[config_type]
        value = tekst(value)  # Make sure we use a string.
        jeśli section nie wewnątrz page:
            page[section] = {}
        page[section][item] = value

    @metoda_statyczna
    definiuj save_option(config_type, section, item, value):
        """Return True if the configuration value was added or changed.

        Helper for save_all.
        """
        jeśli idleConf.defaultCfg[config_type].has_option(section, item):
            jeśli idleConf.defaultCfg[config_type].Get(section, item) == value:
                # The setting equals a default setting, remove it from user cfg.
                zwróć idleConf.userCfg[config_type].RemoveOption(section, item)
        # If we got here, set the option.
        zwróć idleConf.userCfg[config_type].SetOption(section, item, value)

    definiuj save_all(self):
        """Save configuration changes to the user config file.

        Clear self in preparation for additional changes.
        Return changed for testing.
        """
        idleConf.userCfg['main'].Save()

        changed = Fałsz
        dla config_type wewnątrz self:
            cfg_type_changed = Fałsz
            page = self[config_type]
            dla section wewnątrz page:
                jeśli section == 'HelpFiles':  # Remove it for replacement.
                    idleConf.userCfg['main'].remove_section('HelpFiles')
                    cfg_type_changed = Prawda
                dla item, value wewnątrz page[section].items():
                    jeśli self.save_option(config_type, section, item, value):
                        cfg_type_changed = Prawda
            jeśli cfg_type_changed:
                idleConf.userCfg[config_type].Save()
                changed = Prawda
        dla config_type wewnątrz ['keys', 'highlight']:
            # Save these even if unchanged!
            idleConf.userCfg[config_type].Save()
        self.clear()
        # ConfigDialog caller must add the following call
        # self.save_all_changed_extensions()  # Uses a different mechanism.
        zwróć changed

    definiuj delete_section(self, config_type, section):
        """Delete a section from self, userCfg, and file.

        Used to delete custom themes and keysets.
        """
        jeśli section wewnątrz self[config_type]:
            usuń self[config_type][section]
        configpage = idleConf.userCfg[config_type]
        configpage.remove_section(section)
        configpage.Save()

    definiuj clear(self):
        """Clear all 4 pages.

        Called in save_all after saving to idleConf.
        XXX Mark window *title* when there are changes; unmark here.
        """
        dla page wewnątrz self.pages:
            page.clear()


# TODO Revise test output, write expanded unittest
definiuj _dump():  # htest # (not really, but ignore in coverage)
    od zlib importuj crc32
    line, crc = 0, 0

    definiuj sprint(obj):
        nielokalnie line, crc
        txt = tekst(obj)
        line += 1
        crc = crc32(txt.encode(encoding='utf-8'), crc)
        wyświetl(txt)
        #print('***', line, crc, '***')  # Uncomment for diagnosis.

    definiuj dumpCfg(cfg):
        wyświetl('\n', cfg, '\n')  # Cfg has variable '0xnnnnnnnn' address.
        dla key wewnątrz posortuj(cfg):
            sections = cfg[key].sections()
            sprint(key)
            sprint(sections)
            dla section wewnątrz sections:
                options = cfg[key].options(section)
                sprint(section)
                sprint(options)
                dla option wewnątrz options:
                    sprint(option + ' = ' + cfg[key].Get(section, option))

    dumpCfg(idleConf.defaultCfg)
    dumpCfg(idleConf.userCfg)
    wyświetl('\nlines = ', line, ', crc = ', crc, sep='')


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_config', verbosity=2, exit=Fałsz)

    _dump()
    # Run revised _dump() (700+ lines) as htest?  More sorting.
    # Perhaps as window with tabs for textviews, making it config viewer.
